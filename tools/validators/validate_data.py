#!/usr/bin/env python3
"""Validate every schema-covered JSON file under data/ and enforce cross-file integrity.

Three layers:
  1. SCHEMA   - each file class is validated against its own schema (registry below).
  2. LINKS    - cross-file rules JSON Schema cannot express: the card <-> art identity
                link is bidirectional, art cards point at files that exist, a typo'd
                piece path is not silently treated as literal prompt text, source paths
                name unique prompts, physique shape matches the card's sex, ids are unique.
  3. COVERAGE - prints which areas are enforced and which are known, tracked debt.

Gameplay cards (data/cards) and art direction (data/art) are separate pipelines with
separate schemas; they meet ONLY at the cardId link and the card's art asset references.

Usage:  python tools/validators/validate_data.py        # exit 1 on any error
"""
import collections
import hashlib
import json
import pathlib
import re
import sys

from jsonschema import Draft7Validator, validators

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "generators"))
import art_layout  # noqa: E402
import base_sets  # noqa: E402
import gen_prompt  # noqa: E402
import scene_tables  # noqa: E402
import source_naming  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import likeness_library.metadata as likeness_metadata  # noqa: E402

SCHEMAS = ROOT / "data/schemas"
ART_SCHEMAS = ROOT / "data/art/_schema"


_TEXT = {}


def load(path):
    """Parsed JSON of a file. The text is cached by (volume, file id, mtime, size), so a file read twice, or hard-linked into the self-test's copies, is read from disk once;
    parsing stays per call, so a caller may modify what it gets. A source path a base set expands (tools/generators/base_sets.py) reads that card."""
    p = pathlib.Path(path)
    if not p.exists() and p.is_absolute() and p.is_relative_to(ROOT):
        return base_sets.read(ROOT, p)
    st = p.stat()
    key = (st.st_dev, st.st_ino, st.st_mtime_ns, st.st_size) if st.st_ino else None
    text = _TEXT.get(key) if key else None
    if text is None:
        text = p.read_text(encoding="utf-8-sig")
        if key:
            _TEXT[key] = text
    data = json.loads(text)
    if isinstance(data, dict) and data.get("extends") and p.is_absolute() and p.is_relative_to(ROOT / "data/art/_sets"):
        try:
            return base_sets.resolve(ROOT, p, data)
        except ValueError:
            return data  # an unresolvable base recipe; check_art_cards reports it, the other checks keep running
    return data


_ROOT_PREFIX = ROOT.as_posix() + "/"


def rel(path):
    text = pathlib.Path(path).as_posix()
    if text.startswith(_ROOT_PREFIX):
        return text[len(_ROOT_PREFIX):]
    return pathlib.Path(path).relative_to(ROOT).as_posix()


def rglob(pattern):
    """Files matching a glob below ROOT; a data/art/_sets pattern also matches the cards base sets expand, and never a set file."""
    found = set(ROOT.glob(pattern))
    if pattern.startswith("data/art/_sets/"):
        found = {p for p in found if not base_sets.is_set_file(p)}
        found.update(p for p in base_sets.paths(ROOT) if glob_match(rel(p), pattern))
    return sorted(found)


def glob_match(path, pattern):
    """A posix path against a glob with ** (any folders, or none), * and ?."""
    regex = ""
    for part in re.split(r"(\*\*/|\*|\?)", pattern):
        regex += {"**/": "(?:[^/]+/)*", "*": "[^/]*", "?": "[^/]"}.get(part, re.escape(part))
    return re.fullmatch(regex, path) is not None


# -- registry: (label, files, schema) -----------------------------------------------
def card_files():
    out = []
    for p in rglob("data/cards/sovereign-dawn/**/*.json"):
        if "element-lists" in p.parts:
            continue
        out.append(p)
    return out


def art_piece_files():
    out = []
    for p in rglob("data/art/**/*.json"):
        parts = p.relative_to(ROOT / "data/art").parts
        if parts == ("likeness-library.json",):
            continue  # operational identity metadata, validated with its own schema below
        if parts == ("likeness-engine-policy.json",):
            continue  # shared likeness engine policy, validated with its own schema below
        if parts[0] in ("_schema", "_sets", "_base_sets", "_kits", "_settings", "likeness-centering", "elements"):
            continue
        if parts[0] == "heroes" and (len(parts) == 3 or (len(parts) == 4 and parts[2] in art_layout.divisions(parts[1]))):
            continue  # identity, not a piece
        if parts[0] == "dragons" and len(parts) <= 3:
            continue  # a dragon identity (dragons/<group>/<slug>.json); the pieces below it (companion frames) are checked as pieces
        if parts[0] == "pets":
            continue  # pet identities, not pieces
        if parts[0] in ("brand", "cards"):
            continue  # brand and card-art identities, not pieces
        if parts[0] == "themes" and parts[-1] == "theme.json":
            continue  # theme manifest, not a piece
        out.append(p)
    return out


def hero_identity_files():
    out = list(rglob("data/art/heroes/*/*.json"))
    for group, divs in art_layout.divisions().items():
        for div in divs:
            out += rglob(f"data/art/heroes/{group}/{div}/*.json")
    return sorted(out)


REGISTRY = [
    ("gameplay cards", card_files, SCHEMAS / "codex-schema.json"),
    ("art hero identities", hero_identity_files, ART_SCHEMAS / "hero-identity.schema.json"),
    ("art dragon identities", lambda: rglob("data/art/dragons/*/*.json"), ART_SCHEMAS / "dragon-identity.schema.json"),
    ("art pet identities", lambda: rglob("data/art/pets/**/*.json"), ART_SCHEMAS / "pet-identity.schema.json"),
    ("art brand identities", lambda: rglob("data/art/brand/*.json"), ART_SCHEMAS / "brand-identity.schema.json"),
    ("art card-art identities", lambda: rglob("data/art/cards/*.json"), ART_SCHEMAS / "cardart-identity.schema.json"),
    ("art elements", lambda: rglob("data/art/elements/*.json"), ART_SCHEMAS / "element.schema.json"),
    ("art pieces", art_piece_files, ART_SCHEMAS / "art-piece.schema.json"),
    ("art themes", lambda: rglob("data/art/themes/**/theme.json"), ART_SCHEMAS / "theme.schema.json"),
    ("art assembly cards", lambda: rglob("data/art/_sets/**/*.json"), ART_SCHEMAS / "art-card.schema.json"),
    ("art set heroes", lambda: sorted(ROOT.glob(f"data/art/_sets/**/{base_sets.HERO_FILE}")), ART_SCHEMAS / "set-hero.schema.json"),
    ("likeness library metadata", lambda: [ROOT / "data/art/likeness-library.json"], ART_SCHEMAS / "likeness-library.schema.json"),
    ("likeness engine policy", lambda: [ROOT / "data/art/likeness-engine-policy.json"], ART_SCHEMAS / "likeness-engine-policy.schema.json"),
]

# Known, tracked debt: files with no schema that actually fits them yet.
# (area, glob, reason) -- shown in the coverage report so the gap is visible, not hidden.
PENDING = [
    ("products/packs", "data/products/packs/*.json", "pack-schema.json predates current pack data (0/16 match); rewrite schema or data"),
    ("products/boxes", "data/products/boxes/*.json", "no schema fits current box files"),
    ("products/rewards", "data/products/rewards/*.json", "reward-schema.json predates current data"),
    ("decks/starter", "data/decks/starter/*.json", "starter-deck-schema.json predates current data"),
    ("manifests", "data/manifests/*.json", "no manifest schema yet"),
    ("collection", "data/collection/*.json", "no collection schema yet"),
    ("card element-lists", "data/cards/sovereign-dawn/element-lists/**/*.json", "id-list helper files; no schema yet"),
]


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, msg):
        self.warnings.append(msg)


def check_schemas_valid(report):
    for p in sorted(SCHEMAS.glob("*.json")) + sorted(ART_SCHEMAS.glob("*.schema.json")):
        s = load(p)
        try:
            validators.validator_for(s, default=Draft7Validator).check_schema(s)
        except Exception as e:  # noqa: BLE001 - report any schema defect
            report.error(rel(p), f"not a valid JSON Schema: {str(e).splitlines()[0]}")


def check_instances(report, counts):
    for label, getter, schema_path in REGISTRY:
        schema = load(schema_path)
        validator = validators.validator_for(schema, default=Draft7Validator)(schema)
        files = getter()
        counts[label] = len(files)
        for f in files:
            try:
                data = load(f)
            except Exception as e:  # noqa: BLE001
                report.error(rel(f), f"invalid JSON: {e}")
                continue
            if label == "gameplay cards" and not (isinstance(data, dict) and "cardId" in data):
                report.error(rel(f), "expected a card object with cardId")
                continue
            for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
                loc = "/".join(str(x) for x in err.absolute_path) or "<root>"
                report.error(rel(f), f"[{schema_path.name}] {loc}: {err.message[:160]}")


def check_likeness_library_references(report):
    """Validate references between stable person, photo, and action records."""
    path = ROOT / "data/art/likeness-library.json"
    try:
        data = load(path)
    except (OSError, ValueError):
        return  # The JSON/schema error is reported by check_instances.
    schema_path = ART_SCHEMAS / "likeness-library.schema.json"
    schema = load(schema_path)
    if not Draft7Validator(schema).is_valid(data):
        return  # The schema error is reported by check_instances.
    for error in likeness_metadata.validation_errors(data):
        report.error(rel(path), error)


def check_likeness_centering(report):
    """Each fixed centering reference must match its file name, shape and recorded vectorSha256."""
    for path in rglob("data/art/likeness-centering/*.json"):
        try:
            data = load(path)
        except (OSError, ValueError) as exc:
            report.error(rel(path), f"unreadable centering reference: {exc}")
            continue
        vector = data.get("vector")
        if data.get("schemaVersion") != 1 or data.get("version") != path.stem or not data.get("modelId"):
            report.error(rel(path), "centering reference needs schemaVersion 1, a modelId and a version matching its file name")
        elif not isinstance(vector, list) or len(vector) != data.get("dimensions") or not all(
            isinstance(value, (int, float)) and not isinstance(value, bool) for value in vector
        ):
            report.error(rel(path), "centering reference vector must be a numeric list of length dimensions")
        elif hashlib.sha256(
            json.dumps([float(value) for value in vector], separators=(",", ":")).encode("utf-8")
        ).hexdigest() != data.get("vectorSha256"):
            report.error(rel(path), "centering reference vectorSha256 does not match its vector (references are never edited)")


def check_card_art_links(report):
    cards = {}
    for f in card_files():
        d = load(f)
        if not isinstance(d, dict) or "cardId" not in d:
            continue
        if d["cardId"] in cards:
            report.error(rel(f), f"duplicate cardId {d['cardId']} (also {rel(cards[d['cardId']][0])})")
        cards[d["cardId"]] = (f, d)

    numbers = collections.defaultdict(list)
    for cid, (f, d) in cards.items():
        numbers[d.get("collectionNumber")].append(cid)
    for num, cids in numbers.items():
        if num and len(cids) > 1:
            report.error("data/cards", f"collectionNumber {num} used by {len(cids)} cards: {', '.join(sorted(cids))}")

    # identity -> card
    identity_of = {}
    identity_files = hero_identity_files() + rglob("data/art/dragons/*/*.json")
    for f in identity_files:
        d = load(f)
        cid = d.get("cardId")
        if cid is None:
            continue  # testBed heroes are schema-checked; they have no card by design
        if cid not in cards:
            report.error(rel(f), f"cardId {cid} has no card under data/cards/")
            continue
        if cid in identity_of:
            report.error(rel(f), f"cardId {cid} is also claimed by {identity_of[cid]}")
        identity_of[cid] = rel(f)
        back = cards[cid][1].get("art", {}).get("artIdentity")
        if back != rel(f):
            report.error(rel(f), f"card {cid} art.artIdentity is {back!r}, expected {rel(f)!r} (link must be bidirectional)")
        card = cards[cid][1]
        if "art" in d and "physique" in d["art"]:
            is_female_shape = "bust" in d["art"]["physique"]
            if card.get("sex") == "Female" and not is_female_shape:
                report.error(rel(f), f"card {cid} is Female but physique uses the male shape (chest/waist)")
            if card.get("sex") == "Male" and is_female_shape:
                report.error(rel(f), f"card {cid} is Male but physique uses the female shape (bust/hips)")

    # card -> identity
    for cid, (f, d) in cards.items():
        ref = d.get("art", {}).get("artIdentity")
        if ref is None:
            continue
        target = ROOT / ref
        if not target.exists():
            report.error(rel(f), f"art.artIdentity {ref} does not exist")
        elif load(target).get("cardId") != cid:
            report.error(rel(f), f"art.artIdentity {ref} does not link back to {cid}")
    return cards, identity_of


def looks_like_path(value):
    return value.startswith("data/art/") or value.lower().endswith(".json")


def check_art_cards(report, art_sources):
    stages = load(ART_SCHEMAS / "stages.json")
    known_folders = {f for fs in stages["classes"].values() for f in fs}
    for f in rglob("data/art/_sets/**/*.json"):
        where = rel(f)
        group = f.relative_to(ROOT / "data/art/_sets").parts[0]
        set_parts = f.relative_to(ROOT / "data/art/_sets").parts
        division = set_parts[1] if len(set_parts) > 2 and set_parts[1] in art_layout.divisions(group) else None
        lead = 3 if division else 2  # folders before the phase folders: <group>/[<division>/]<slug>
        if art_layout.divisions(group) and division is None:
            report.error(where, f"group {group} files its cards below a division folder ({', '.join(art_layout.divisions(group))}), see _settings/groups.json")
        d = load(f)
        if d.get("extends"):
            try:
                base_sets.resolve(ROOT, f, d)
            except ValueError as error:  # e.g. a card extending a base recipe outside any set-file hero
                report.error(where, str(error))
                continue
        if "output" in d:
            report.error(where, "art cards have no 'output': the folder and file name decide the prompt")
        if d.get("artId") != f.stem:
            report.error(where, f"artId must equal the file name ({f.stem})")
        if "poseSource" in d and art_sources is not None:
            try:
                source_naming.resolve_art_source(d["poseSource"], art_sources)
            except ValueError as error:
                report.error(where, f"poseSource: {error}")
        for key in ("heroArt", "template"):
            if key in d and not (ROOT / d[key]).exists():
                report.error(where, f"{key} {d[key]} does not exist")
        refs = []
        if "component" in d:
            refs.append(("component", d["component"]))
        for slot, val in d.get("components", {}).items():
            refs.append((f"components.{slot}", val))
        for slot, val in refs:
            if val.startswith("+"):
                continue
            # The generator treats a non-existent .json path as LITERAL prompt text, so a typo
            # would silently put a file path into the prompt. Catch it here instead.
            if looks_like_path(val) and not (ROOT / val).exists():
                report.error(where, f"{slot} looks like a path but {val} does not exist (would be rendered as literal text)")
        # Realm rule: a scene's background folder must match its realm (default: fantasy), so a
        # modern or studio background can never slip into canon art without an explicit opt-in.
        bg = d.get("components", {}).get("background", "")
        if bg.startswith("data/art/") and "/backgrounds/" in bg and d["stage"] == "scene":
            parts = bg.split("/")
            bg_realm = parts[parts.index("backgrounds") + 1]
            group_realm = load(ROOT / "data/art/_settings/studio.json").get("realmByGroup", {}).get(pathlib.PurePosixPath(rel(f)).parts[3] if len(pathlib.PurePosixPath(rel(f)).parts) > 3 else "")
            realm_ref = d.get("components", {}).get("realm") or group_realm or "data/art/realms/fantasy.json"
            realm_piece = load(ROOT / realm_ref) if (ROOT / realm_ref).exists() else {}
            realm = realm_piece.get("backgroundRealm") or pathlib.PurePosixPath(realm_ref).stem
            if bg_realm != realm:
                report.error(where, f"scene realm is '{realm}' but background {bg} is under backgrounds/{bg_realm}/ "
                                    f"(set components.realm to match, or pick a {realm} background)")
        # Staged vs complete scenes: a staged scene expects a pre-rendered stage image, so it must say
        # so in its name (and use the staged template); every other scene must be complete from the A-pose.
        if d["stage"] == "scene":
            slug = set_parts[lead - 1]
            if not (d["artId"].startswith(slug + "-") and "-scene-" in d["artId"]):
                report.error(where, f"scene artId must look like '<hero-folder>-scene-<name>' (got {d['artId']})")
            is_staged_tpl = pathlib.PurePosixPath(d["template"]).name.startswith("scene-staged-")
            if ("-staged-" in d["artId"]) != is_staged_tpl:
                report.error(where, "staged scenes must use a scene-staged-* template AND have '-staged-' in the artId; "
                                    "complete scenes must have neither")
        # The card file's folders are its phase and family, both decided by the card (tools/generators/art_layout.py);
        # the path then names its prompt, workflows and render prefix (tools/generators/source_naming.py).
        # Those folders are a required prefix; extra source-owned subfolders below them only extend the prefix.
        want = art_layout.card_dirs(d, group, ROOT)
        extra = list(set_parts[lead + len(want):-1]) if want is not None else []
        if want is not None and list(set_parts[lead:lead + len(want)]) != want:
            report.error(where, f"card file must sit in {'/'.join(want) or '(slug root)'}/ or a subfolder of it (the phase and family come from the card, see tools/generators/art_layout.py)")
        elif any(re.match(r"\d+[a-z]?_", part) for part in extra):
            report.error(where, f"extra subfolder under {'/'.join(want)}/ must not look like a phase folder (<n>_Name): {'/'.join(extra)}")
        folder = stages["cardStageToFolder"].get(d["stage"], d["stage"])
        if folder not in known_folders:
            report.error(where, f"stage folder '{folder}' is in no class (studio or scene) in _schema/stages.json")


def check_source_names(report):
    """Validate source identity and return the art stem lookup for reference checks."""
    try:
        return source_naming.art_source_paths(source_naming.scan(ROOT))
    except ValueError as error:
        report.error("source names", str(error))
        return None


ALPHA_POSE_SUFFIX = re.compile(r"-(3qg|3qr|ar|a|crouch)$")


def check_alpha_groups(report):
    """Each 1_Alpha folder holds one pose group: a source and its pose variants (poseSource), so every
    outfit or study gets its own workspace folder. A source equal to another's pose (silk-crouch of silk) joins it."""
    folders = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in rglob("data/art/_sets/**/1_Alpha/**/*.json"):
        folders[f.parent][load(f).get("poseSource") or f.stem].append(f.stem)
    for folder, groups in sorted(folders.items()):
        for base in list(groups):
            parent = ALPHA_POSE_SUFFIX.sub("", base)
            if parent != base and parent in groups:
                groups[parent].extend(groups.pop(base))
        if len(groups) > 1:
            report.error(rel(folder), f"holds {len(groups)} pose groups ({', '.join(sorted(groups))}); "
                                      "give each source and its pose variants their own subfolder")


def check_variants(report, cards):
    """card.art.variants <-> art cards with a finish: both directions, unique codes, naming."""
    finishes = load(ART_SCHEMAS / "finishes.json")["finishes"]
    listed = {}
    for cid, (f, d) in cards.items():
        ident = d.get("art", {}).get("artIdentity")
        seen = set()
        for v in d.get("art", {}).get("variants", []):
            fin, ac = v.get("finish"), v.get("artCard", "")
            if fin not in finishes:
                report.error(rel(f), f"variant finish {fin!r} is not in _schema/finishes.json")
                continue
            if fin in seen:
                report.error(rel(f), f"card {cid} lists the {fin} variant twice")
            seen.add(fin)
            if not (ROOT / ac).exists():
                report.error(rel(f), f"variant {fin} artCard {ac} does not exist")
                continue
            art = load(ROOT / ac)
            listed[ac] = (cid, fin)
            if art.get("finish") != fin:
                report.error(rel(f), f"variant {fin} artCard {ac} must set \"finish\": \"{fin}\" (link must be bidirectional)")
            if art.get("heroArt") != ident:
                report.error(rel(f), f"variant {fin} artCard {ac} belongs to {art.get('heroArt')}, not this card's art identity")
            if art.get("stage") != "scene":
                report.error(rel(f), f"variant {fin} artCard {ac} must be a scene card")
    for f in rglob("data/art/_sets/**/*.json"):
        d = load(f)
        fin = d.get("finish")
        aid = d.get("artId", "")
        suffix_fin = next((k for k in finishes if aid.endswith("-" + k)), None)
        if fin and fin not in finishes:
            report.error(rel(f), f"finish {fin!r} is not in _schema/finishes.json")
        elif fin and listed.get(rel(f), (None, None))[1] != fin:
            report.error(rel(f), f"art card has finish {fin!r} but its hero's card does not list it under art.variants")
        if suffix_fin and fin != suffix_fin:
            report.error(rel(f), f"artId ends in -{suffix_fin} so it must set \"finish\": \"{suffix_fin}\"")


def check_kits(report):
    """data/art/_kits: every piece or card a sister's studio kit names must exist."""
    def paths(v):
        if isinstance(v, str):
            if v.startswith(("wardrobe/", "heroes/", "backgrounds/", "motion/", "data/art/")):
                yield v
        elif isinstance(v, list):
            for x in v:
                yield from paths(x)
        elif isinstance(v, dict):
            for x in v.values():
                yield from paths(x)
    for f in rglob("data/art/_kits/**/*.json"):
        d, where = load(f), rel(f)
        for key in (("hero", "slug", "group") if f.parent.name == "_kits" else ()):
            if key not in d:
                report.error(where, f"kit is missing '{key}'")
        for ref in paths({k: v for k, v in d.items() if k != "motions" or v != "all"}):
            full = ref if ref.startswith("data/art/") else "data/art/" + ref
            if not (ROOT / (full if full.endswith(".json") else full + ".json")).exists():
                report.error(where, f"kit names {ref}, which does not exist")


def check_pets(report):
    """A pet and its angel point at each other (profile.pet <-> bondedTo), and every angel with a profile has a pet."""
    for f in rglob("data/art/pets/**/*.json"):
        d, where = load(f), rel(f)
        hero = d.get("bondedTo")
        if not hero or not (ROOT / hero).exists():
            report.error(where, f"bondedTo {hero} does not exist")
        elif load(ROOT / hero).get("profile", {}).get("pet") != where:
            report.error(where, f"{hero} profile.pet does not point back at this pet (link must be bidirectional)")
    for f in hero_identity_files():
        pet = load(f).get("profile", {}).get("pet")
        if pet and not (ROOT / pet).exists():
            report.error(rel(f), f"profile.pet {pet} does not exist")


def check_animation_cards(report, art_sources):
    """data/animation/_sets cards: every file they name exists, and every action and transition is usable."""
    def exists(where, what, path):
        if not (ROOT / path).exists():
            report.error(where, f"{what} {path} does not exist")
    def action(where, item):
        if isinstance(item, str):
            return
        if item.get("sequence"):
            exists(where, "sequence", item["sequence"])
            if (ROOT / item["sequence"]).exists():
                for inner in load(item["sequence"]).get("actions", []):
                    action(where, inner)
            return
        for key in ("motion", "scene"):
            ref = item.get(key)
            if ref and ref.endswith(".json"):
                exists(where, f"action {key}", ref)
        if not any(k in item for k in ("motion", "scene", "beat")):
            report.error(where, f"action {item} needs a motion, a scene or a beat")
        if "seconds" in item and not (isinstance(item["seconds"], (int, float)) and item["seconds"] > 0):
            report.error(where, f"action seconds must be a positive number (got {item['seconds']!r})")
        tr = item.get("transition")
        if tr and re.fullmatch(r"[a-z-]+", tr):
            exists(where, "transition", f"data/animation/transitions/{tr}.json")
        for other in item.get("with", []):
            action(where, other)
    for f in rglob("data/animation/_sets/**/*.json"):
        d, where = load(f), rel(f)
        for key in ("animId", "name", "heroArt", "look", "actions", "template"):
            if key not in d:
                report.error(where, f"animation card is missing '{key}'")
        if d.get("animId") != f.stem:
            report.error(where, f"animId must equal the file name ({f.stem})")
        if "output" in d:
            report.error(where, "animation cards have no 'output': the folder and file name decide the prompt")
        if "image" in d.get("source", {}):
            report.error(where, "animation cards have no 'source.image': the image to animate is chosen in the workflow")
        group, division, slug, dirs, _file = art_layout.split_under(f.relative_to(ROOT / "data/animation/_sets").parts)
        if dirs[:1] != ["7_Video"] or not f.stem.startswith(slug + "-video-"):
            report.error(where, f"animation card must sit at <slug>/7_Video/<family>/{slug}-video-<name>.json")
        source = d.get("source", {})
        if "artCard" in source and art_sources is not None:
            try:
                art_card = source_naming.resolve_art_source(source["artCard"], art_sources)
            except ValueError as error:
                report.error(where, f"source.artCard: {error}")
            else:
                target = source_naming.parse(art_card)
                if (target.group, target.division, target.folder) != (group, division, slug):
                    report.error(where, f"source.artCard {source['artCard']} belongs to another hero folder than {group}/{slug}")
        for key in ("heroArt", "look", "template"):
            if key in d:
                exists(where, key, d[key])
        if str(d.get("camera", "")).endswith(".json"):
            exists(where, "camera", d["camera"])
        policies = d.get("customPolicies", {})
        if not isinstance(policies, dict) or any(
                not isinstance(k, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", k)
                or not isinstance(v, str) or not v for k, v in policies.items()):
            report.error(where, "customPolicies must map lowercase targets to nonempty policy paths or literals")
        else:
            for target, ref in policies.items():
                if ref.lower().endswith(".json"):
                    exists(where, f"custom policy {target}", ref)
                    if (ROOT / ref).is_file():
                        piece = load(ROOT / ref)
                        if piece.get("kind") != "custom-policy" or piece.get("target") != target or "video" not in piece.get("compatibleStages", []):
                            report.error(where, f"custom policy {ref} must target {target} and support video")
                        if piece.get("negatives"):
                            report.error(where, f"custom policy {ref} has negatives, but MiniMax video has no negative prompt widget")
        anchors = d.get("customAnchors", {})
        if not isinstance(anchors, dict) or any(
                not isinstance(k, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", k)
                or not isinstance(v, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", v)
                for k, v in anchors.items()):
            report.error(where, "customAnchors must map lowercase targets to lowercase template tokens")
        elif isinstance(policies, dict):
            for target in anchors:
                if target not in policies:
                    report.error(where, f"customAnchors.{target} has no selected policy")
        if not d.get("actions"):
            report.error(where, "animation card needs at least one action")
        for item in d.get("actions", []):
            action(where, item)
        if "transition" in d and re.fullmatch(r"[a-z-]+", d["transition"]):
            exists(where, "transition", f"data/animation/transitions/{d['transition']}.json")


def check_piece_refs(report):
    for f in rglob("data/art/**/backgrounds/**/*.json"):
        parts = f.relative_to(ROOT / "data/art").parts
        realm_dir = parts[parts.index("backgrounds") + 1]
        if realm_dir not in ("fantasy", "modern", "studio", "genre") or len(parts) <= parts.index("backgrounds") + 2:
            report.error(rel(f), "backgrounds must live under fantasy/, modern/, studio/ or genre/ (that folder is the realm)")
    # Core wardrobe and theme pieces: the id is the path, so a move can never leave a stale id behind.
    for f in rglob("data/art/wardrobe/**/*.json") + rglob("data/art/themes/**/*.json") + rglob("data/art/cosmetics/**/*.json"):
        if f.name == "theme.json":
            continue
        expected = f.relative_to(ROOT / "data/art").with_suffix("").as_posix()
        actual = load(f).get("id")
        if actual != expected:
            report.error(rel(f), f"id {actual!r} must equal its path {expected!r}")
    # Themes sit one level down in a group folder (themes/<group>/<theme>/theme.json) so the list stays browsable.
    for group in rglob("data/art/themes/*"):
        if not group.is_dir():
            continue
        if (group / "theme.json").exists():
            report.error(rel(group / "theme.json"), "a theme must sit inside a group folder: themes/<group>/<theme>/")
        for f in group.iterdir():
            if f.is_dir() and not (f / "theme.json").exists():
                report.error(rel(f), "theme folder has no theme.json")
            elif f.is_dir() and load(f / "theme.json").get("id") != f"themes/{group.name}/{f.name}":
                report.error(rel(f / "theme.json"), f"id must be 'themes/{group.name}/{f.name}'")
    for f in art_piece_files():
        d = load(f)
        inc = d.get("includes")
        if inc:
            if d.get("description") or d.get("extends"):
                report.error(rel(f), "a set (includes) takes its description from the pieces it includes: no description and no extends of its own")
            for ref in inc:
                target = ROOT / ref
                if not target.exists():
                    report.error(rel(f), f"includes {ref}, which does not exist")
                    continue
                t = load(target)
                if t.get("kind") != d.get("kind"):
                    report.error(rel(f), f"includes {ref} of kind {t.get('kind')!r}, but this set is kind {d.get('kind')!r}")
                if ref == rel(f) or rel(f) in (t.get("includes") or []):
                    report.error(rel(f), f"includes {ref}, which includes it back")
        base = d.get("extends")
        if base:
            chain, cur, broken = [rel(f)], base, False
            custom = d.get("kind") == "custom-policy"
            while cur:
                if not (ROOT / cur).exists():
                    report.error(rel(f), f"extends {cur}, which does not exist")
                    broken = True
                    break
                if cur in chain:
                    report.error(rel(f), f"extends forms a cycle: {' -> '.join(chain + [cur])}")
                    broken = True
                    break
                chain.append(cur)
                parent = load(ROOT / cur)
                # A custom policy may reuse any piece's description; custom_policy_problems rejects other content.
                if parent.get("kind") != d.get("kind") and not custom:
                    report.error(rel(f), f"extends {cur} of kind {parent.get('kind')!r}, but this piece is kind {d.get('kind')!r}")
                cur = parent.get("extends")
            if custom and not broken:
                try:
                    problems = gen_prompt.custom_policy_problems(gen_prompt.load_piece(f))
                except SystemExit as error:
                    problems = [str(error)]
                for problem in problems:
                    report.error(rel(f), problem)
            texts, supplied, own = [], {}, {}
            for step in reversed(chain):
                piece = d if step == chain[0] else load(ROOT / step)
                ref = piece.get("varsFrom")
                if ref:
                    if not (ROOT / ref).exists():
                        report.error(rel(f), f"varsFrom {ref} does not exist")
                    elif load(ROOT / ref).get("kind") != "design":
                        report.error(rel(f), f"varsFrom {ref} is not a kind 'design' piece")
                    else:
                        supplied.update(load(ROOT / ref).get("vars") or {})
                supplied.update(piece.get("vars") or {})
                own.update(piece.get("vars") or {})
                texts += [x for k, v in piece.items() if k not in ("notes", "name", "id") for x in ([v] if isinstance(v, str) else v if isinstance(v, list) else []) if isinstance(x, str)]
            wanted = set(re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", "\n".join(texts)))
            if wanted - set(supplied):
                report.error(rel(f), f"slot(s) {', '.join(sorted(wanted - set(supplied)))} of its base are not filled; add them to \"vars\" or its varsFrom design")
            if set(own) - wanted:
                report.error(rel(f), f"vars {', '.join(sorted(set(own) - wanted))} fill no [[SLOT]] in the base")
        elif d.get("vars") and d.get("kind") != "design":
            report.error(rel(f), "vars only make sense in a piece that extends a frame")
        elif any(isinstance(v, str) and "{{BASE}}" in v for v in d.values()):
            report.error(rel(f), "{{BASE}} is only meaningful in a piece that extends another")
        for field in ("defaultGaze", "defaultExpression"):
            val = d.get(field)
            if isinstance(val, str) and looks_like_path(val) and not (ROOT / val).exists():
                report.error(rel(f), f"{field} {val} does not exist")
    for f in hero_identity_files():
        ref = load(f).get("art", {}).get("palette", {}).get("hairStyleComponent")
        pal = load(f).get("art", {}).get("palette", {})
        du = load(f).get("art", {}).get("defaultUnderlayer")
        if du and not (ROOT / du).exists():
            report.error(rel(f), f"defaultUnderlayer {du} does not exist")
        df = load(f).get("art", {}).get("defaultFootwear")
        if df and not (ROOT / df).exists():
            report.error(rel(f), f"defaultFootwear {df} does not exist")
        ds = load(f).get("art", {}).get("defaultSheen")
        if ds and not (ROOT / ds).exists():
            report.error(rel(f), f"defaultSheen {ds} does not exist")
        for key in ("defaultBaseLayer", "defaultBareBase"):
            piece = load(f).get("art", {}).get(key)
            if piece and not (ROOT / piece).exists():
                report.error(rel(f), f"{key} {piece} does not exist")
        if "hairHighlights" in pal:
            if not (ROOT / pal["hairHighlights"]).exists():
                report.error(rel(f), f"hairHighlights {pal['hairHighlights']} does not exist")
            if "hairHighlightColor" not in pal:
                report.error(rel(f), "hairHighlights needs hairHighlightColor")
        if ref and not (ROOT / ref).exists():
            report.error(rel(f), f"hairStyleComponent {ref} does not exist")

    # A sister's dragon companion comes from her Elder Dragon's definition: the piece extends the dragon's companion frame (data/art/dragons/...) and only says where the dragon is,
    # and a scene card names that piece instead of typing the dragon again (tools/art/dragon_companions.py does the conversion).
    for f in rglob("data/art/heroes/drakn-sisters/*/companion/*.json"):
        if not str(load(f).get("extends", "")).startswith("data/art/dragons/"):
            report.error(rel(f), "a sister's companion piece must extend her Elder Dragon's companion frame (data/art/dragons/elder-dragons/<slug>/companion/...); see tools/art/dragon_companions.py")
    for f in rglob("data/art/_sets/drakn-sisters/**/*.json"):
        slot = load(f).get("components", {}).get("companion")
        if isinstance(slot, str) and not slot.endswith(".json"):
            report.error(rel(f), "a sister scene must name her dragon companion as a piece, not type the dragon in the card (see tools/art/dragon_companions.py)")

def coverage(report, counts, cards, identity_of):
    print("COVERAGE")
    for label, n in counts.items():
        print(f"  enforced  {n:4}  {label}")
    for area, pattern, reason in PENDING:
        n = len(rglob(pattern))
        print(f"  PENDING   {n:4}  {area}: {reason}")
    heroes = [cid for cid, (_, d) in cards.items() if d.get("type") == "Hero" or d.get("class") == "Elder Dragon"]
    linked = [c for c in heroes if c in identity_of]
    print(f"  art link  {len(linked):4}  of {len(heroes)} hero/dragon cards have an art identity "
          f"({len(cards)} cards total)")
    unlinked = sorted(set(heroes) - set(linked))
    if unlinked:
        print("            without art yet: " + ", ".join(unlinked[:8]) + (" ..." if len(unlinked) > 8 else ""))


def check_scene_recipes(report):
    """data/art/_settings/scene-recipes.json drives the character scenes: every alignment rank, element and sister class must have a recipe, and its pieces must exist."""
    path = ROOT / "data/art/_settings/scene-recipes.json"
    if not path.exists():
        return
    where, r = rel(path), load(path)
    elements = {"Darkness", "Fire", "Grass", "Ice", "Water", "Light", "Earth", "Lightning", "Wind", "Poison", "Neutral"}
    for kind in ("duty", "quiet"):
        ranks = [n for x in r.get(kind, []) for n in range(x["ranks"][0], x["ranks"][1] + 1)]
        if sorted(ranks) != list(range(1, 11)):
            report.error(where, f"{kind} recipes must cover alignment ranks 1 to 10 exactly once; they cover {sorted(ranks)}")
    ids = [x["id"] for k in ("duty", "quiet") for x in r.get(k, [])]
    if len(ids) != len(set(ids)) or {"domain", "craft", "lineup"} & set(ids):
        report.error(where, "recipe ids must be unique and must not reuse domain, craft or lineup")
    missing = elements - {x["element"] for x in r.get("domain", [])}
    if missing:
        report.error(where, f"domain has no recipe for {', '.join(sorted(missing))}")
    missing = elements - set(scene_tables.materials(ROOT))
    if missing:
        report.error(scene_tables.MATERIALS, f"byElement names no {{mat}} phrase for {', '.join(sorted(missing))}")
    missing = elements - set(r.get("celebration", {}))
    if missing:
        report.error(where, f"celebration maps no theme pack for {', '.join(sorted(missing))}")
    packs = {p.parent.name for p in rglob("data/art/themes/*/*/theme.json")}
    for element, pack in r.get("celebration", {}).items():
        if pack not in packs:
            report.error(where, f"celebration for {element} names the theme pack {pack!r}, which does not exist")
    classes = {load(f).get("class") for f in rglob("data/cards/sovereign-dawn/heroes/hero-drakn*-thorne.json")} | {load(f).get("class") for f in rglob("data/cards/sovereign-dawn/heroes/hero-drakness-thorne.json")}
    missing = {c for c in classes if c} - {x["class"] for x in r.get("craft", [])}
    if missing:
        report.error(where, f"craft has no recipe for the class {', '.join(sorted(missing))}")
    roles = {x["role"] for x in r.get("realm", [])}
    rids = [x["id"] for x in r.get("realm", [])] + ([r["haunt"]["id"]] if r.get("haunt") else [])
    if len(rids) != len(set(rids)) or set(rids) & set(ids) | (set(rids) & {"domain", "craft", "lineup"}):
        report.error(where, "realm and haunt recipe ids must be unique and must not reuse a duty, quiet, domain, craft or lineup id")
    for element in elements:
        if not (ROOT / f"data/art/realms/{element.lower()}-lands.json").exists():
            report.error(where, f"no realm data/art/realms/{element.lower()}-lands.json for the element {element}")
        have = {role for f in rglob(f"data/art/backgrounds/fantasy/country/{element.lower()}/*.json") for role in (load(f).get("tags") or [])}
        if roles - have:
            report.error(where, f"the {element} homeland has no background for the role(s) {', '.join(sorted(roles - have))} (tag it in backgrounds/fantasy/country/{element.lower()}/)")
    for klass in {c for c in classes if c}:
        if not rglob(f"data/art/backgrounds/fantasy/haunts/{klass.lower().replace(' ', '-')}/*.json"):
            report.error(where, f"no haunt backgrounds for the class {klass} (data/art/backgrounds/fantasy/haunts/{klass.lower().replace(' ', '-')}/)")
    for x in [y for k in ("duty", "quiet", "domain", "craft", "realm") for y in r.get(k, [])] + ([r["haunt"]] if r.get("haunt") else []):
        for key in ("holding", "realm"):
            val = x.get(key)
            if isinstance(val, str) and val.endswith(".json") and not (ROOT / val).exists():
                report.error(where, f"{x.get('id') or x.get('element') or x.get('class')}: {key} {val} does not exist")
        for folder in x.get("background", []) or []:
            if not (ROOT / "data/art/backgrounds/fantasy" / folder).is_dir():
                report.error(where, f"{x.get('id') or x.get('element') or x.get('class')}: background folder {folder!r} does not exist")


def check_base_sets(report):
    """Set files (data/art/_sets/<group>/<group>.json) name real bases and hero identities, and a base recipe leaves artId and heroArt to expansion."""
    where = "data/art/_sets"
    try:
        sets = base_sets.config(ROOT)
    except (OSError, ValueError) as error:
        report.error(where, str(error))
        return
    for group, entry in sets.items():
        where = rel(base_sets.set_file(ROOT, group))
        divisions = art_layout.divisions(group)
        for hero_dir, hero_art in entry.get("heroes", {}).items():
            where = f"data/art/_sets/{group}/{hero_dir}/{base_sets.HERO_FILE}"
            if not (ROOT / hero_art).is_file():
                report.error(where, f"{group}: hero {hero_dir} names {hero_art}, which does not exist")
                continue
            if (len(hero_dir.split("/")) == 2) != bool(divisions) or (divisions and hero_dir.split("/")[0] not in divisions):
                report.error(where, f"{group}: hero folder {hero_dir} must be <division>/<hero> exactly when the group has divisions")
            if base_sets.sex_of(ROOT, hero_art) is None:
                report.error(where, f"{group}: {hero_art} has no physique bust or chest, so its female or male base is unknown")
            for base in base_sets.bases_for(ROOT, entry, hero_art):
                if not (ROOT / "data/art/_base_sets" / base).is_dir():
                    report.error(where, f"{group}: base set {base} does not exist")
    known = {f"data/art/_sets/{group}/{hero_dir}/{base_sets.HERO_FILE}" for group, entry in sets.items() for hero_dir in entry["heroes"]}
    cast = {}
    for f in sorted(ROOT.glob(f"data/art/_sets/**/{base_sets.HERO_FILE}")):
        if rel(f) not in known:
            report.error(rel(f), "not a hero folder of a set with a set file (data/art/_sets/<group>/[<division>/]<hero>/)")
        elif load(f).get("castCategory"):
            slug = f.parent.name
            if slug in cast:
                report.error(rel(f), f"cast slug {slug} is also {cast[slug]}; the likeness markers need one hero per slug")
            cast[slug] = rel(f)
    for f in rglob("data/art/_base_sets/*/**/*.json"):
        d = load(f)
        for key in ("artId", "heroArt"):
            if key in d:
                report.error(rel(f), f"a base recipe has no {key}; expansion sets it for each hero")
        spec = d.get(base_sets.TABLE_RECIPE)
        if spec is not None:
            table = load(ROOT / scene_tables.TABLE)
            if not isinstance(table.get(spec.get("section")), list) or not spec.get("key"):
                report.error(rel(f), f"tableRecipe needs a \"key\" and a \"section\" that is a list in {scene_tables.TABLE}")
    for group, entry in sets.items():
        if "scenePicks" in entry:
            report.error(rel(base_sets.set_file(ROOT, group)), f"scenePicks belong in each hero's {scene_tables.PICKS_FILE} beside her table scenes")
    for f in sorted(ROOT.glob(f"data/art/_sets/**/{scene_tables.PICKS_FILE}")):
        for output, slots in load(f).items():
            if output.startswith("_"):
                continue
            if not isinstance(slots, dict):
                report.error(rel(f), f"{output} must map slots to pieces")
                continue
            for slot, piece in slots.items():
                if isinstance(piece, str) and piece.endswith(".json") and not (ROOT / piece).is_file():
                    report.error(rel(f), f"{output} {slot}: {piece} does not exist")
    for note in base_sets.errors(ROOT):
        report.error("data/art/_base_sets", note)
    for note in base_sets.warnings(ROOT):
        report.warn(note)


def check_elements(report):
    """data/art/elements: one file per element named after it, every file with the same effects fields, so any
    {{ELEMENT_<FIELD>}} a piece uses has a value for every hero's element."""
    files = rglob("data/art/elements/*.json")
    fields = {}
    for f in files:
        d = load(f)
        if f.stem != str(d.get("element", "")).lower():
            report.error(rel(f), f"an element file is named after its element ({str(d.get('element', '')).lower()}.json)")
        fields[f] = set(d.get("effects", {}))
    if files and "neutral" not in {f.stem for f in files}:
        report.error("data/art/elements", "neutral.json is missing; heroes with no element use it")
    every = set().union(*fields.values()) if fields else set()
    for f, have in fields.items():
        if have != every:
            report.error(rel(f), f"effects lacks {sorted(every - have)}, which other elements define")


def main():
    report = Report()
    counts = {}
    check_schemas_valid(report)
    check_instances(report, counts)
    check_likeness_library_references(report)
    check_likeness_centering(report)
    cards, identity_of = check_card_art_links(report)
    check_base_sets(report)
    check_elements(report)
    art_sources = check_source_names(report)
    check_art_cards(report, art_sources)
    check_alpha_groups(report)
    check_variants(report, cards)
    check_kits(report)
    check_pets(report)
    check_piece_refs(report)
    check_scene_recipes(report)
    check_animation_cards(report, art_sources)
    coverage(report, counts, cards, identity_of)
    if report.warnings:
        print(f"\nWARNINGS: {len(report.warnings)}")
        for note in report.warnings[:60]:
            print("  - " + note)
    if report.errors:
        print(f"\nFAILED: {len(report.errors)} problem(s)")
        for e in report.errors[:60]:
            print("  - " + e)
        if len(report.errors) > 60:
            print(f"  ... and {len(report.errors) - 60} more")
        return 1
    print("\nOK: all schema-covered files valid, all card <-> art links intact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
