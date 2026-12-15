"""v3a hero-piece and identity rules (December 12 decisions) used by pipeline_model.py.

Disposable prototype code: reads repository data, edits only the scratch candidate tree, never data/.

- Identity overlays: clearly labelled scratch identities stand in where the decided data change is not made
  yet (Sovereign Test element/class, simulated characters). Hero directories stay the
  production ones, so hero pieces never move (item 13 rule).
- Slug and folder uniqueness across sets (item 5).
- Orphan pieces over character folders and data/art/heroes (item 7).
- Rename map applied to identity and hero-piece references (item 13).
- Celestial reduction: one shared frame per piece reads {HERO_DIR}/armor/celestial-design.json (item 14).
- Angel set defaults with element-keyed shared fallbacks (item 12); honest heels fallback (item 9).
- Element variety report (item 15).
"""
import collections
import functools
import json
import pathlib
import re

import later_model as lm
import traits_model as tm

ROOT = tm.ROOT
IDENTITY_DIR = "_identities"
OVERLAY_LABEL = "PROTOTYPE OVERLAY (scratch only, not repository data)"
OVERLAYS = {  # character -> (production identity, added profile traits, reason)
    "sovereign-test/sarazin": ("data/art/heroes/sovereign-test/sarazin.json", {"element": "Fire", "class": "Paladin"},
                               "test set exercises element and class gates (values are a prototype choice)"),
    "sovereign-test/nizaras": ("data/art/heroes/sovereign-test/nizaras.json",
                               {"element": "Water", "class": "Necromancer"},
                               "test set exercises element and class gates (values are a prototype choice)"),
}
# v3e: the Evette/Kris rename experiment is dropped; the generic heroes keep their production names. The mapping
# stays (empty) so every caller reads one place; the v3a/v3d evidence used the old mapping below.
DROPPED_GENERIC_RENAME = {"sovereign-females/female": "sovereign-females/evette",
                          "sovereign-males/male": "sovereign-males/kris"}
GENERIC_RENAME = {}
# v3e: new shared pieces written by the prototype live under OUT/art/<rel> but converted cards name their eventual
# repository home data/art/<rel>. Rendering view: data/art/<rel> -> scratch file while the repo file does not exist.
SCRATCH_HOMES = {}
PENDING_DIR_RENAMES = {}  # v3b: hero piece folder -> its decided slug folder (scratch view; data not moved yet)
CELESTIAL_PIECES = ("skin-armor", "skin-suit", "plate-armor", "plate-fitted")
WRAPPER = re.compile(r"(\{HERO_DIR\}|data/art/heroes/drakn-sisters/[a-z-]+)/armor/celestial-("
                     + "|".join(CELESTIAL_PIECES) + r")\.json")
HEELS_FROM = "heels/signature/alpha-heels-signature"
HEELS_TO = "heels/stiletto-pumps/alpha-heels-stiletto-pumps"
WINGS = "data/art/wardrobe/capes/wings/white-angel-wings.json"
EFFECTS = "data/art/wardrobe/effects/shared/"
DRIFT_BY_ELEMENT = {  # prototype proposal: element -> shared drift effect (open question for the user)
    "Ice": "drifting-snow-and-fine-frost-crystals-glitter", "Water": "droplets-of-water-hang-in-the-air",
    "Fire": "embers-and-licks-of-flame-rise-from", "Light": "golden-light-motes-drifting",
    "Grass": "green-leaves-and-blossom-petals-swirl-on", "Wind": "loose-feathers-and-streaks-of-pale-cloud",
    "Earth": "loose-stones-and-golden-dust-drift-upward", "Darkness": "tendrils-of-dark-violet-shadow-coil-around",
    "Lightning": "thin-arcs-of-lightning-crackle-between-the", "Poison": "wisps-of-venom-mist-curl-around-the",
    "Neutral": "soft-light-radiates-from-the-wings-and",
}
ANGEL_SET_DEFAULTS = {
    "back": {"piece": "{HERO_DIR}/wings/{hero}-wings.json",
             "folders": ["5_Scenes/backstage", "5_Scenes/character", "5_Scenes/signature", "5_Scenes/story"],
             "fallback": WINGS, "fallbackByElement": {}},
    "effects": {"piece": "{HERO_DIR}/effects/{hero}-elemental-drift.json", "folders": ["5_Scenes/themes"],
                "fallback": EFFECTS + DRIFT_BY_ELEMENT["Neutral"] + ".json",
                "fallbackByElement": {e: EFFECTS + s + ".json" for e, s in DRIFT_BY_ELEMENT.items()}},
}


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def posix(path):
    return str(path).replace("\\", "/")


def rel_root(path):
    return posix(pathlib.Path(path).relative_to(ROOT))


# ---------- identity overlays ----------

def write_overlay(out, key, source, profile, reason, drop_card=False):
    ident = jload(ROOT / source)
    if drop_card:
        ident.pop("cardId", None)
    ident["profile"] = {**ident.get("profile", {}), **profile}
    ident["prototypeOverlay"] = {"label": OVERLAY_LABEL, "source": source, "reason": reason,
                                 "addedProfile": sorted(profile)}
    path = out / IDENTITY_DIR / (key + ".json")
    tm.write(path, ident)
    return rel_root(path)


def apply_identity_overlays(out, log):
    """v3e: _hero.json keeps the production identity (its eventual home); the labelled overlay that models the
    decided identity edit is found by discover() next to it (out/_identities/<key>.json, source == identity)."""
    for key, (source, profile, reason) in OVERLAYS.items():
        hero = out / "art/_sets" / key / "_hero.json"
        obj = jload(hero)
        assert obj["identity"] == source, (key, obj["identity"])
        overlay = write_overlay(out, key, source, profile, reason)
        log.append({"character": key, "identity": source, "overlay": overlay, "source": source, "added": profile})
    install_hero_dirs()


def overlay_for(out, key, identity):
    """The labelled overlay modelling an identity edit for this character, when one exists for this identity."""
    path = out / IDENTITY_DIR / (key + ".json")
    if isinstance(identity, str) and path.is_file() and f"/{IDENTITY_DIR}/" not in identity:
        if tm.read(path).get("prototypeOverlay", {}).get("source") == identity:
            return rel_root(path)
    return identity


# ---------- v3e: eventual repository homes for scratch-only shared pieces ----------

def register_scratch_homes(out):
    """Every scratch shared piece under out/art outside the base sets/sets has a data/art home."""
    for area in ("art", "animation"):
        base = out / area
        if not base.is_dir():
            continue
        for path in base.rglob("*.json"):
            rel = path.relative_to(base).as_posix()
            if rel.split("/", 1)[0] in ("_base_sets", "_sets", "_settings"):
                continue
            home = f"data/{area}/{rel}"
            if not (ROOT / home).exists():
                SCRATCH_HOMES[home] = rel_root(path)
    return SCRATCH_HOMES


def scratch_view(card):
    """Rendering view of a card: a data/art home that exists only in scratch reads the scratch file."""
    if not SCRATCH_HOMES:
        return card
    text = json.dumps(card, ensure_ascii=False)
    hit = False
    for home, scratch in SCRATCH_HOMES.items():
        if home in text:
            text, hit = text.replace(home, scratch), True
    return json.loads(text) if hit else card


def scratch_ref(ref):
    return SCRATCH_HOMES.get(ref, ref)


def install_hero_dirs():
    """An overlay identity keeps the production hero directory (pieces never move)."""
    if getattr(lm.hero_dir_of, "v3_overlay", False):
        return
    original = lm.hero_dir_of

    def hero_dir_of(heroart, slug):
        if isinstance(heroart, str) and f"/{IDENTITY_DIR}/" in heroart and (ROOT / heroart).is_file():
            source = tm.read(ROOT / heroart).get("prototypeOverlay", {}).get("source")
            if source:
                return original(source, slug)
        return original(heroart, slug)

    hero_dir_of.v3_overlay = True
    lm.hero_dir_of = hero_dir_of


def overlay_identity(out, key, source, profile, reason):
    """Labelled identity for a simulated character (no card: its traits are the profile)."""
    if f"/{IDENTITY_DIR}/" in source:
        source = tm.read(ROOT / source).get("prototypeOverlay", {}).get("source", source)
    ident = jload(ROOT / source)
    ident.pop("cardId", None)
    ident["profile"] = {**ident.get("profile", {}), **profile}
    ident["prototypeOverlay"] = {"label": OVERLAY_LABEL, "source": source, "reason": reason,
                                 "addedProfile": sorted(profile)}
    return out / IDENTITY_DIR / (key + ".json"), ident


# ---------- generic hero rename (v3a experiment; dropped in v3e, GENERIC_RENAME is empty) ----------

def rename_generic_heroes(out, log):
    for old, new in GENERIC_RENAME.items():
        oslug, nslug = old.rsplit("/", 1)[1], new.rsplit("/", 1)[1]
        for area in ("art", "animation"):
            src = out / area / "_sets" / old
            if not src.is_dir():
                continue
            dest = out / area / "_sets" / new
            for path in sorted(src.rglob("*.json")):
                rel = path.relative_to(src)
                name = re.sub(rf"^{oslug}-", f"{nslug}-", path.name)
                text = re.sub(rf'"{oslug}-', f'"{nslug}-', path.read_text(encoding="utf-8"))
                target = dest / rel.parent / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8")
                path.unlink()
                log.append({"from": posix(path.relative_to(out)), "to": posix(target.relative_to(out)),
                            "cause": f"generic hero rename {oslug} -> {nslug}"})
            for d in sorted((p for p in src.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
                d.rmdir()
            src.rmdir()


# ---------- celestial reduction ----------

def frame_path(out, piece):
    return out / "art/wardrobe/armor/celestial/hero-frame" / f"celestial-{piece}.json"


def celestial_wrappers():
    return sorted(rel_root(p) for piece in CELESTIAL_PIECES
                  for p in (ROOT / "data/art/heroes/drakn-sisters").glob(f"*/armor/celestial-{piece}.json"))


def celestial_reduction(out, log):
    """40 per-Sister wrappers (4 pieces x 10 Sisters) become 4 shared frames reading each Sister's design file."""
    sisters = sorted(p for p in (ROOT / "data/art/heroes/drakn-sisters").iterdir() if p.is_dir())
    report = {"wrappers": 0, "designFiles": 0, "identicalExceptIdVarsFromNotesAndHeroName": True, "notesDropNote": "per-Sister notes are documentation (not in prompts); move them into each celestial-design.json at migration", "frames": {}, "retired": []}
    for piece in CELESTIAL_PIECES:
        bodies, kinds = set(), set()
        sample = None
        for d in sisters:
            path = d / "armor" / f"celestial-{piece}.json"
            if not path.exists():
                continue
            obj = jload(path)
            report["wrappers"] += 1
            report["retired"].append(rel_root(path))
            assert obj.get("varsFrom") == f"data/art/heroes/drakn-sisters/{d.name}/armor/celestial-design.json", path
            body = {k: v for k, v in obj.items() if k not in ("id", "varsFrom", "notes")}
            body["name"] = re.sub(rf"\({re.escape(d.name)}\)$", "({hero})", body.get("name", ""))
            bodies.add(json.dumps(body, sort_keys=True))
            report["notesDifferPerSister"] = report.get("notesDifferPerSister", 0) + ("notes" in obj)
            kinds.add(obj.get("kind"))
            sample = obj
        if len(bodies) != 1:
            report["identicalExceptIdVarsFromNotesAndHeroName"] = False
        frame = {"id": f"wardrobe/armor/celestial/hero-frame/celestial-{piece}", "kind": sample["kind"],
                 "name": json.loads(next(iter(bodies)))["name"] if len(bodies) == 1 else sample["name"],
                 "extends": sample["extends"],
                 "varsFrom": "{HERO_DIR}/armor/celestial-design.json",
                 "notes": "Prototype v3a shared frame; per-Sister notes stay with each celestial-design.json."}
        path = frame_path(out, piece)
        tm.write(path, frame)
        home = "data/" + posix(path.relative_to(out))  # v3e: cards name the eventual repository home
        SCRATCH_HOMES[home] = rel_root(path)
        report["frames"][piece] = home
        report.setdefault("frameScratch", {})[piece] = rel_root(path)
    report["designFiles"] = sum((d / "armor/celestial-design.json").exists() for d in sisters)
    changed = 0
    for area in ("art", "animation"):
        for path in sorted((out / area).rglob("*.json")):
            text = path.read_text(encoding="utf-8")
            new = WRAPPER.sub(lambda mm: report["frames"][mm.group(2)], text)
            if new != text:
                path.write_text(new, encoding="utf-8")
                changed += 1
    report["recipeFilesRepointed"] = changed
    log.update(report)
    return report


def templated_requirement(ref, hero_dir):
    """A frame with a templated varsFrom is available only where its design file exists."""
    if not (isinstance(ref, str) and ref.endswith(".json") and (ROOT / ref).is_file()):
        return None
    vf = tm.read(ROOT / ref).get("varsFrom") if "/hero-frame/" in ref else None
    if isinstance(vf, str) and "{HERO_DIR}" in vf:
        return vf.replace("{HERO_DIR}", hero_dir)
    return None


def piece_available(ref, hero_dir):
    if "{" in ref or not (ROOT / ref).exists():
        return False
    need = templated_requirement(ref, hero_dir)
    return need is None or ("{" not in need and (ROOT / need).is_file())


def frame_text(path_string, hero_dir, slug):
    """The shared frame as one hero sees it (parity rendering)."""
    text = pathlib.Path(path_string).read_text(encoding="utf-8-sig")
    return json.loads(text.replace("{HERO_DIR}", hero_dir).replace("{hero}", slug))


# ---------- heels and Angel set defaults ----------

def heels_split(human, log):
    path = human / "1_Alpha/3_Footwear" / (HEELS_FROM + ".json")
    obj = jload(path)
    obj["fallbackOutput"] = {"from": HEELS_FROM, "to": HEELS_TO}
    tm.write(path, obj)
    log.append({"workflow": HEELS_FROM, "fallbackOutput": HEELS_TO,
                "own": "footwear/signature-heels.json", "fallback": "data/art/wardrobe/footwear/heels/stiletto-pumps.json"})


def apply_fallback_output(variant, body, fell_back):
    spec = body.pop("fallbackOutput", None)
    if not spec or not fell_back:
        return variant, body
    old, new = spec["from"], spec["to"]
    if old not in variant:
        return variant, body
    old_stem, new_stem = old.rsplit("/", 1)[1], new.rsplit("/", 1)[1]
    body = json.loads(json.dumps(body).replace(old_stem, new_stem))
    return variant.replace(old, new), body


def declare_angel_set_defaults(out, log):
    path = out / "art/_sets/angel-primes/angel-primes.json"
    obj = jload(path)
    obj["setDefaults"] = ANGEL_SET_DEFAULTS
    tm.write(path, obj)
    log.append({"set": rel_root(path), "setDefaults": sorted(ANGEL_SET_DEFAULTS)})


@functools.lru_cache(maxsize=None)
def set_defaults_of(out_string, group):
    path = pathlib.Path(out_string) / "art/_sets" / group / f"{group}.json"
    return tm.read(path).get("setDefaults", {}) if path.exists() else {}


def fill_set_defaults(out, key, rid, card, traits):
    """Fill a slot the workflow leaves undeclared, in the set's scoped folders: own piece first, element fallback."""
    filled = []
    for slot, spec in set_defaults_of(str(out), key.split("/")[0]).items():
        if not any(rid == f or rid.startswith(f + "/") for f in spec["folders"]):
            continue
        comps = card.setdefault("components", {})
        if slot in comps:
            continue
        fallback = spec["fallbackByElement"].get(str(traits.get("element")), spec["fallback"])
        comps[slot] = [spec["piece"], fallback]
        filled.append(slot)
    return filled


def set_default_repetition(out):
    """Angel workflow files that repeat a set default verbatim (absorbable in v3b)."""
    counts = collections.Counter()
    for area in ("art",):
        for path in (out / area / "_sets/angel-primes").rglob("*.json"):
            comps = jload(path).get("components") or {}
            for slot, spec in ANGEL_SET_DEFAULTS.items():
                if comps.get(slot) == spec["piece"]:
                    counts[slot] += 1
    return dict(counts)


# ---------- slugs ----------

def slug_checks(chars):
    errors, warnings = [], []
    by_slug, by_identity = collections.defaultdict(list), collections.defaultdict(list)
    for key, h in chars.items():
        if h.get("proposalOnly"):
            continue
        by_slug[key.rsplit("/", 1)[-1]].append(key)
        if h.get("identity"):
            by_identity[h["identity"]].append(key)
    for slug, keys in sorted(by_slug.items()):
        if len(keys) > 1:
            errors.append({"error": "duplicate hero slug across sets", "slug": slug, "characters": keys})
    for ident, keys in sorted(by_identity.items()):
        if len(keys) > 1:
            errors.append({"error": "two characters share one identity path", "identity": ident, "characters": keys})
    folders = collections.defaultdict(set)
    piece_dirs = []
    heroes = ROOT / "data/art/heroes"
    for group in sorted(p for p in heroes.iterdir() if p.is_dir()):
        for p in group.iterdir():
            subs = [p] if group.name != "angel-primes" else (list(p.iterdir()) if p.is_dir() else [p])
            for q in subs:
                if q.is_dir() and rel_root(q) in PENDING_DIR_RENAMES:
                    continue  # v3b: the decided rename merges it into the slug folder (post-rename view)
                folders[q.stem if q.is_file() else q.name].add(group.name)
                if q.is_dir():
                    piece_dirs.append((group.name, q))
    slugs_by_set = {s: {k.split("/")[0] for k in keys} for s, keys in by_slug.items()}
    # Tooling keys on the identity path, so a folder/identity name reused in another set is not ambiguous: WARNING.
    # Duplicate slugs and shared identity paths stay ERRORs (output names and prefixes would collide).
    for name, groups in sorted(folders.items()):
        if len(groups) > 1:
            warnings.append({"warning": "hero folder or identity name reused across sets (keys differ by identity path)",
                             "name": name, "sets": sorted(groups),
                             "slugOwners": sorted(k for k in by_slug.get(name, []))})
    for group, q in piece_dirs:
        if group in slugs_by_set.get(q.name, set()):
            continue
        prefix = rel_root(q) + "/"
        referenced_by = sorted(rel_root(p) for p in q.parent.glob("*.json")
                               if any(s.startswith(prefix) for s in strings(jload(p))))
        warnings.append({"warning": "hero piece folder name is not its character's slug ({HERO_DIR} does not reach it; "
                                    "pieces reached only by literal paths in recipes)",
                         "folder": rel_root(q), "files": len(list(q.rglob("*.json"))),
                         "referencedByIdentity": referenced_by})
    nizaras = {
        "sovereignTest": "sovereign-test/nizaras" if "sovereign-test/nizaras" in chars else None,
        "bound": "drakn-bound/nizaras-featherstone" if "drakn-bound/nizaras-featherstone" in chars else None,
        "slugsEqual": False, "duplicateSlugError": any(e.get("slug") == "nizaras" for e in errors),
        "boundShortPieceFolder": (heroes / "drakn-bound/nizaras").is_dir(),
        "boundShortPieceFolderPendingRename": PENDING_DIR_RENAMES.get("data/art/heroes/drakn-bound/nizaras"),
        "boundShortPieceFolderFiles": sorted(rel_root(p) for p in (heroes / "drakn-bound/nizaras").rglob("*.json")),
        "testSlugIsPrefixOfBoundSlug": "nizaras-featherstone".startswith("nizaras-"),
    }
    return errors, warnings, nizaras


# ---------- orphan pieces ----------

def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def is_identity(rel_parts):
    return len(rel_parts) == 2 or (rel_parts[0] == "angel-primes" and len(rel_parts) == 3)


def orphan_scan(out, built, chars, retired):
    refs = set()
    for key, outs in built["manifest"].items():
        for v in outs.values():
            hero_dir = v.get("heroDir")
            for s in strings(v["card"]):
                refs.add(s)
                need = templated_requirement(s, hero_dir) if hero_dir else None
                if need:
                    refs.add(need)
    # Templated references anywhere in the tree count for every character in their scope.
    templated = collections.defaultdict(set)
    for area in ("art", "animation"):
        for path in (out / area).rglob("*.json"):
            parts = path.relative_to(out / area).parts
            scope = parts[1] if parts[0] == "_sets" else "*"
            for s in strings(jload(path)):
                refs.add(s)
                if "{HERO_DIR}" in s or "{hero}" in s:
                    templated[scope].add(s)
    for key, h in chars.items():
        if h.get("proposalOnly") or not h.get("identity"):
            continue
        slug = key.rsplit("/", 1)[-1]
        hero_dir = lm.hero_dir_of(h["identity"], slug)
        refs.add(h["identity"])
        src = tm.read(ROOT / h["identity"]).get("prototypeOverlay", {}).get("source")
        if src:
            refs.add(src)
        for s in templated["*"] | templated[key.split("/")[0]]:
            refs.add(s.replace("{HERO_DIR}", hero_dir).replace("{hero}", slug))
    for sub in ("data/art", "data/animation", "data/cards"):
        for path in (ROOT / sub).rglob("*.json"):
            rel = path.relative_to(ROOT).parts
            if "_sets" in rel or "_base_sets" in rel:
                continue
            try:
                refs.update(strings(jload(path)))
            except ValueError:
                continue
    heroes = ROOT / "data/art/heroes"
    files = sorted(heroes.rglob("*.json"))
    identities = [p for p in files if is_identity(p.relative_to(heroes).parts)]
    pieces = [p for p in files if p not in identities]
    retired = set(retired)
    unreferenced = [rel_root(p) for p in pieces if rel_root(p) not in refs and rel_root(p) not in retired]
    retired_now = sorted(r for r in retired if r not in refs)
    angel_identities = [p for p in identities if p.relative_to(heroes).parts[0] == "angel-primes"]
    # Character-folder files that produce no output and no reference.
    recipes = {v["recipe"] for outs in built["manifest"].values() for v in outs.values()}
    char_orphans = []
    for key, h in chars.items():
        if h.get("proposalOnly"):
            continue
        for area in ("art", "animation"):
            base = out / area / "_sets" / key
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*.json")):
                if path.name.startswith("_"):
                    continue
                rel = rel_root(path)
                if rel not in recipes and rel not in refs:
                    char_orphans.append(rel)
    groups = collections.Counter(re.sub(r"^data/art/heroes/[^/]+/(?:(?:female|male)/)?[^/]+/", "", u).split("/")[0]
                                 + "/" + re.sub(r"^.*/", "", u) if "/effects/" in u else
                                 re.sub(r"^data/art/heroes/[^/]+/(?:(?:female|male)/)?[^/]+/", "", u).split("/")[0]
                                 for u in unreferenced)
    return {"heroFiles": len(files), "identities": len(identities), "angelIdentities": len(angel_identities),
            "pieces": len(pieces), "piecesPlusAngelIdentities": len(pieces) + len(angel_identities),
            "unreferencedPieces": unreferenced, "unreferencedCount": len(unreferenced),
            "unreferencedByKind": dict(groups), "retiredByCelestialReduction": len(retired_now),
            "characterFolderOrphans": char_orphans}


# ---------- rename map ----------

def rename_map(log, out):
    rows = []
    for r in log.get("renamed", []):
        rows.append({**r, "cause": r.get("cause", "workflow named after its art (v2)")})
    for r in log.get("movedToTest", []):
        rows.append({"from": r["from"], "to": r["to"], "cause": "test experiment moved to sovereign-test (v2)"})
    for r in log.get("heelsSplit", []):
        rows.append({"from": "art/_base_sets/human/1_Alpha/3_Footwear/" + r["workflow"] + "(fallback output)",
                     "to": "art/_base_sets/human/1_Alpha/3_Footwear/" + r["fallbackOutput"],
                     "cause": "honest fallback name: characters without signature heels"})
    for r in log.get("genericRename", []):
        rows.append(r)
    for old, new in GENERIC_RENAME.items():
        rows.append({"from": f"data/art/heroes/{old}.json", "to": f"data/art/heroes/{new}.json",
                     "cause": "identity rename (modelled by a scratch overlay; data not renamed)"})
    for w in log.get("celestialReduction", {}).get("retired", []):
        piece = re.search(r"celestial-([a-z-]+)\.json$", w).group(1)
        rows.append({"from": w, "to": log["celestialReduction"]["frames"][piece],
                     "cause": "celestial reduction: per-Sister wrapper -> shared frame + her design file"})
    return rows


def apply_rename_map(rows):
    """Which identity files and hero pieces reference a renamed or retired path (they would break)."""
    froms = {r["from"]: r for r in rows if r["from"].startswith("data/")}
    froms_out = {r["from"]: r for r in rows if not r["from"].startswith("data/")}
    heroes = ROOT / "data/art/heroes"
    hits = []
    for path in sorted(heroes.rglob("*.json")):
        rel = path.relative_to(heroes).parts
        kind = "identity" if is_identity(rel) else "piece"
        obj = jload(path)
        for s in strings(obj):
            if s in froms or s in froms_out or any(s == "data/" + f for f in froms_out):
                hits.append({"file": rel_root(path), "kind": kind, "reference": s})
    ident_keys = collections.Counter()
    for path in sorted(heroes.rglob("*.json")):
        if is_identity(path.relative_to(heroes).parts):
            art = jload(path).get("art", {})
            for k, v in art.items():
                if k.startswith("default") or k == "palette":
                    for s in strings(v):
                        if s.startswith("data/") and not (ROOT / s).exists():
                            hits.append({"file": rel_root(path), "kind": "identity (already broken)", "reference": s})
                        ident_keys[k] += 1
    generic_refs = collections.Counter()
    pattern = re.compile(r"heroes/sovereign-(females/female|males/male)\.json")
    for area in ("art", "animation"):
        for path in (ROOT / "data" / area).rglob("*.json"):
            if pattern.search(path.read_text(encoding="utf-8-sig")):
                generic_refs["/".join(path.relative_to(ROOT / "data").parts[:3])] += 1
    return {"entries": len(rows), "byCause": dict(collections.Counter(r["cause"] for r in rows)),
            "identityAndPieceReferencesAffected": hits,
            "identityDefaultAndPaletteStringsChecked": dict(ident_keys),
            "genericIdentityReferencesInData": dict(generic_refs),
            "genericIdentityReferencesTotal": sum(generic_refs.values())}


# ---------- element variety ----------

def element_variety(built, chars, gated):
    per_element = collections.defaultdict(lambda: {"characters": set(), "received": 0})
    per_char = {}
    items_ = [("art/" + g["item"] + ".json", g) for g in gated]
    for key, outs in sorted(built["manifest"].items()):
        h = chars.get(key, {})
        if h.get("proposalOnly") or (h.get("traits") or {}).get("bodyType") != "humanoid":
            continue
        got = [g["item"] for k, g in items_ if k in outs]
        el = (h.get("traits") or {}).get("element") or "(none)"
        per_element[el]["characters"].add(key)
        per_element[el]["received"] += len(got)
        if got:
            per_char[key] = {"element": el, "class": (h.get("traits") or {}).get("class"), "pieces": len(got),
                             "byGate": dict(collections.Counter("class" if "class" in g else "element"
                                                                for k, g in items_ if k in outs))}
    gates = collections.Counter("class" if "class" in g else "element" for g in gated)
    return {"gatedPieces": dict(gates),
            "perElement": {e: {"characters": len(v["characters"]), "piecesReceived": v["received"]}
                           for e, v in sorted(per_element.items())},
            "perCharacter": per_char,
            "piecesByElement": dict(collections.Counter(g.get("element", ["class:" + str(g.get("class"))])[0]
                                                        for g in gated))}
