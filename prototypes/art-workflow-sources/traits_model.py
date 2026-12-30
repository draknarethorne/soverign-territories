"""Disposable design experiment. Reads repository data; writes only a new out_traits tree.

Run once: python prototypes\\art-workflow-sources\\traits_model.py
Read-only recheck: python prototypes\\art-workflow-sources\\traits_model.py --check
No production prompt/workflow generation or schema support is claimed.
"""
import collections
import copy
import functools
import hashlib
import json
import pathlib
import re
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import SCRATCH  # noqa: E402

import items
import later_model as lm
import model as m

ROOT = m.ROOT
OUT = SCRATCH / "out_compatibility"
AXES = {"race", "class", "sex", "element", "bodyType"}
SEXES = ("female", "male")
CLASS_ROLES = {
    "armor-necromancer-vestments": "Necromancer",
    "armor-paladin-holy-plate": "Paladin",
    "armor-tempest-summoner-vestments": "Summoner",
}
PROPOSED_CLASSES = {
    "aqua-storm-sage": "Wizard", "aria-flame-knight": "Knight",
    "blaze-dragon-rider": "Knight", "cinder-flame-mage": "Magician",
    "coral-wave-caller": "Cleric", "earthshaker-geomancer": "Wizard",
    "ember-phoenix-guardian": "Summoner", "gaia-earth-mother": "Druid",
    "granite-stone-guardian": None, "leviathan-ocean-tyrant": None,
    "marina-sea-witch": "Wizard", "ragnar-inferno-berserker": "Berserker",
    "stone-sentinel": None, "thalor-tide-guardian": "Paladin",
    "titan-mountain-lord": None,
}


@functools.lru_cache(maxsize=None)
def read(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def fingerprint():
    roots = [ROOT / "data/art", ROOT / "data/animation", ROOT / "data/cards",
             SCRATCH / "out_items", SCRATCH / "out_later"]
    digest = hashlib.sha256()
    count = 0
    for root in roots:
        for path in sorted(root.rglob("*.json")):
            digest.update(str(path.relative_to(ROOT)).encode())
            digest.update(path.read_bytes())
            count += 1
    return {"files": count, "sha256": digest.hexdigest()}


def characters(cards):
    """Observed card fields first; explicit scratch-only proposals carry provenance."""
    by_id = {}
    for path in sorted((ROOT / "data/cards/sovereign-dawn").rglob("*.json")):
        if "_archive" not in path.parts:
            data = read(path)
            if "cardId" in data:
                by_id[data["cardId"]] = (str(path.relative_to(ROOT)), data)
    result = {}
    for c in cards:
        key = c["hrel"]
        if key in result:
            continue
        ident = read(ROOT / c["heroart"])
        card_path, card = lm.CARDS.get(c["heroart"], by_id.get(ident.get("cardId"), (None, {})))
        traits, provenance = {}, {}
        for axis in ("race", "class", "sex", "element"):
            val = card.get(axis) or ident.get("profile", {}).get(axis)
            if val:
                traits[axis] = val
                provenance[axis] = "card" if card.get(axis) else "identity.profile"
        physique = ident.get("art", {}).get("physique", {})
        if "sex" not in traits:
            for field, sex in (("bust", "female"), ("chest", "male")):
                if field in physique:
                    traits["sex"], provenance["sex"] = sex, "observed identity physique"
                    break
        if c["base"] == "human":
            traits["bodyType"] = "humanoid"
            provenance["bodyType"] = "proposed: current human base membership"
            alignment = physique.get("raceAlignment", "")
            if "race" not in traits and alignment.lower().startswith("human"):
                traits["race"] = "Human"
                provenance["race"] = "proposed: identity physique.raceAlignment"
        else:
            traits["bodyType"] = c["base"]
            provenance["bodyType"] = "proposed: existing source family"
        if "element" not in traits and card.get("element"):
            traits["element"], provenance["element"] = card["element"], "card"
        result[key] = {"directory": key, "identity": c["heroart"], "card": card_path,
                       "traits": traits, "provenance": provenance}
    for slug, cls in PROPOSED_CLASSES.items():
        path = ROOT / "data/cards/sovereign-dawn/heroes" / f"hero-{slug}.json"
        card = read(path)
        creature = slug in {"leviathan-ocean-tyrant", "granite-stone-guardian",
                            "stone-sentinel", "titan-mountain-lord"}
        traits = {"bodyType": "creature" if creature else "humanoid", "element": card["element"]}
        if cls:
            traits["class"] = cls
        result[f"proposed/{slug}"] = {
            "directory": f"proposed/{slug}", "identity": None,
            "card": str(path.relative_to(ROOT)), "traits": traits,
            "provenance": {"element": "card", "class": "proposed from name/lore; not approved",
                           "bodyType": "proposed from lore; Titan ambiguous"},
            "unresolved": ["identity", "race", "sex"], "proposalOnly": True,
        }
    return result


def clean_sections(obj):
    return {k: clean_sections(v) if isinstance(v, dict) else copy.deepcopy(v)
            for k, v in obj.items() if not (k in SEXES and v == {})}


def build_early():
    source = SCRATCH / "out_items"
    for path in sorted(source.rglob("*.json")):
        obj = copy.deepcopy(read(path))
        rel = path.relative_to(source)
        if path.name != "poses.json":
            eligibility = SEXES
            levels = items.chain_levels(source, path.parent.relative_to(source).as_posix())
            if path.name != "_defaults.json":
                levels += [obj]
            for level in levels:
                sections = [s for s in SEXES if s in level]
                if sections:
                    eligibility = sections
            obj = clean_sections(obj)
            if set(eligibility) != set(SEXES):
                obj["when"] = {"sex": list(eligibility)}
            # Old parity exclusions reproduce rotation; the new trial discovers all items.
            if "items" in obj:
                obj.pop("exclude", None)
            if path.name == "_defaults.json" and rel.parent == pathlib.Path("."):
                obj["when"] = {"bodyType": ["humanoid"]}
        write(OUT / "art/_base_sets/human" / rel, obj)


def rule_for(cs, role):
    # Audience is a provisional conservative inference, not proof from missing coverage.
    sexes = sorted({h["traits"].get("sex") for h in cs if h["traits"].get("sex")})
    rule = {"sex": sexes} if len(sexes) == 1 else {}
    if role in CLASS_ROLES:
        rule["class"] = [CLASS_ROLES[role]]
    return rule


def build_later(cards, chars):
    br, sr, defaults, inherited = lm.factor(cards)
    roles = collections.defaultdict(list)
    for c in cards:
        key = (c["area"], c["base"], c["folder"], c["stem"])
        roles[key].append(c)
    def own_content(flat):
        return any("{HERO_DIR}" in str(v) or "data/art/heroes/" in str(v)
                   or "data/art/dragons/" in str(v) for v in flat.values())
    local_roles = {key for key in roles if "signature" in key[2].split("/")}
    neutralizations = []

    def neutral(full, candidates, scope, fallback=None):
        result = dict(full)
        for field, value in full.items():
            if not own_content({field: value}):
                continue
            options = [c["flat"][field] for c in candidates
                       if field in c["flat"] and not own_content({field: c["flat"][field]})]
            if options:
                result[field] = collections.Counter(options).most_common(1)[0][0]
                action = "use existing generic library value"
            elif fallback and field in fallback:
                result[field] = fallback[field]
                action = "use shared-base value"
            elif len(field) == 2 and field[0] == "components" and field[1] in {
                    "effects", "jewelry", "holding", "headwear", "back", "wings", "companion"}:
                del result[field]
                action = "omit signature accent from generic recipe; preserve in local adaptation"
            else:
                return None
            neutralizations.append({"scope": scope, "field": list(field), "action": action})
        return result

    for key in list(br):
        generic = neutral(br[key], roles[key], str(key))
        if generic is None:
            local_roles.add(key)
        else:
            br[key] = generic
    for key in list(br):
        if key in local_roles:
            del br[key]
    for key_group in list(sr):
        if key_group[0] in local_roles:
            del sr[key_group]
        else:
            key, group = key_group
            generic = neutral(sr[key_group], [c for c in roles[key] if c["group"] == group],
                              str(key_group), br.get(key))
            if generic is None:
                del sr[key_group]
            else:
                sr[key_group] = generic
    for key, flat in defaults.items():
        defaults[key] = {k: v for k, v in flat.items()
                         if not own_content({k: v})}
    base_paths, set_paths = {}, {}
    proposals = []
    for (area, base, folder), flat in defaults.items():
        write(OUT / area / "_base_sets" / base / folder / "_defaults.json", lm.unflatten(flat))
    for key, full in br.items():
        area, base, folder, stem = key
        dest = pathlib.Path(area) / "_base_sets" / base / folder / f"{lm.base_stem(stem)}.json"
        obj = lm.unflatten(lm.diff(full, inherited(area, base, folder)))
        rule = rule_for([chars[c["hrel"]] for c in roles[key]], lm.base_stem(stem))
        if rule:
            obj["when"] = rule
            proposals.append({"source": str(dest), "when": rule,
                              "basis": "sex: observed source audience; class: explicit role name"})
        write(OUT / dest, obj)
        base_paths[key] = dest
    for (key, group), full in sr.items():
        area, base, folder, stem = key
        dest = pathlib.Path(area) / "_sets" / group / folder / f"{lm.base_stem(stem)}.json"
        obj = ({"extends": str(base_paths[key]), **lm.unflatten(lm.diff(full, br[key]))}
               if key in br else lm.unflatten(lm.diff(full, inherited(area, base, folder))))
        # A set-specific version retains the base audience instead of creating a second filter.
        if key not in br:
            rule = rule_for([chars[c["hrel"]] for c in roles[key] if c["group"] == group],
                            lm.base_stem(stem))
            if rule:
                obj["when"] = rule
                proposals.append({"source": str(dest), "when": rule,
                                  "basis": "sex: observed source audience; class: explicit role name"})
        write(OUT / dest, obj)
        set_paths[(key, group)] = dest
    dropped = []
    for c in cards:
        key = (c["area"], c["base"], c["folder"], c["stem"])
        if (key, c["group"]) in sr:
            parent, ref = sr[(key, c["group"])], set_paths[(key, c["group"])]
        elif key in br:
            parent, ref = br[key], base_paths[key]
        else:
            parent, ref = None, None
        dest = OUT / c["area"] / "_sets" / c["hrel"] / c["folder"] / c["file"]
        if parent is None:
            write(dest, lm.unflatten(lm.diff(c["flat"], inherited(c["area"], c["base"], c["folder"]))))
            continue
        delta = lm.diff(c["flat"], parent)
        if not delta:
            continue
        # A character's own library picks are curated variety (Dec 11): keep them as a small overlay.
        # A newly added shared item has no overlay, so every character gets its defaults until one is curated.
        kinds = {lm.classify(k, v) for k, v in delta.items()}
        if kinds <= {"library pick", "removal"}:
            dropped.append({"source": str(dest.relative_to(OUT)), "reason": "kept: character's own choices"})
        write(dest, {"extends": str(ref), **lm.unflatten(delta)})
    for area in ("art", "animation"):
        for base in ("human", "dragon", "brand"):
            dest = OUT / area / "_base_sets" / base / "_defaults.json"
            obj = copy.deepcopy(read(dest)) if dest.exists() else {}
            obj["when"] = {"bodyType": ["humanoid" if base == "human" else base]}
            write(dest, obj)
        groups = collections.defaultdict(dict)
        for key, h in chars.items():
            if not h.get("proposalOnly"):
                groups[key.split("/")[0]][key.split("/", 1)[1]] = h["identity"]
        for group, heroes in groups.items():
            write(OUT / area / "_sets" / group / f"{group}.json",
                  {"kind": "set", "bases": [lm.base_of(group)], "heroes": heroes})
    write(OUT / "_analysis/rule-proposals.json", proposals)
    write(OUT / "_analysis/rotation-proposals.json", dropped)
    write(OUT / "_analysis/local-role-boundaries.json",
          [{"area": k[0], "base": k[1], "folder": k[2], "stem": k[3],
            "reason": "signature directory or no generic required-component value"}
           for k in sorted(local_roles)])
    write(OUT / "_analysis/generic-composition-proposals.json", neutralizations)


def build_nonhuman_early(chars):
    """The earlier human prototype did not cover dragon Prime/head or brand sources."""
    count = 0
    for key, h in chars.items():
        if h.get("proposalOnly") or h["traits"].get("bodyType") == "humanoid":
            continue
        root = ROOT / "data/art/_sets" / key
        for phase in sorted(root.glob("[0-3]_*")):
            for path in sorted(phase.rglob("*.json")):
                body = {k: v for k, v in read(path).items() if k not in {"artId", "heroArt"}}
                write(OUT / "art/_sets" / key / path.relative_to(root), body)
                count += 1
    return count


def conditions(levels):
    result = []
    for obj in levels:
        if "when" not in obj:
            continue
        rule = obj["when"]
        if not isinstance(rule, dict) or set(rule) - AXES:
            raise ValueError(f"Invalid condition: {rule}")
        for vals in rule.values():
            if not isinstance(vals, list) or not vals or any(not isinstance(x, str) or not x for x in vals):
                raise ValueError(f"Invalid condition values: {rule}")
        result.append(rule)
    return result


def mismatches(rules, traits):
    out = []
    for rule in rules:
        for axis, vals in rule.items():
            if axis not in traits:
                out.append({"trait": axis, "status": "unresolved", "expected": vals})
            elif str(traits[axis]).casefold() not in {x.casefold() for x in vals}:
                out.append({"trait": axis, "status": "mismatch", "actual": traits[axis], "expected": vals})
    return out


def selected(rules, traits, local=False):
    reasons = mismatches(rules, traits)
    return local or not reasons, reasons


def merge_levels(levels, sex):
    state = m.new_state()
    for level in levels:
        if level.get("inherit") is False:
            state = m.new_state()
        plain = {k: v for k, v in level.items()
                 if k not in {"when", "kind", "items", "itemRecipe", "extends", "inherit"}}
        m.apply_level(state, plain, str(sex or "").lower())
    return m.finish(state)


def load_catalog(root):
    """Load source files, preserving ordered AND conditions separately from prompt overlays."""
    sources = {}
    catalog_path = root / "poses.json"
    catalog = read(catalog_path) if catalog_path.exists() else {}
    for path in sorted(root.rglob("*.json")):
        if path.name in {"_defaults.json", "poses.json"}:
            continue
        folder = path.parent.relative_to(root).as_posix()
        sources[path.relative_to(root).as_posix()] = (
            items.chain_levels(root, folder) + [read(path)], None, path)
    for path in sorted(root.rglob("_defaults.json")):
        obj = read(path)
        if "items" not in obj:
            continue
        folder = path.parent.relative_to(root).as_posix()
        levels = items.chain_levels(root, folder)
        pattern = next(lv["itemRecipe"] for lv in reversed(levels) if "itemRecipe" in lv)
        directory = ROOT / obj["items"].rstrip("/*")
        if not directory.is_dir():
            raise ValueError(f"Missing item family: {directory}")
        for item in sorted(directory.glob("*.json")):
            rel = f"{folder}/{item.stem}/{pattern.replace('{item}', item.stem)}.json"
            extra = sources[rel][0][len(levels):] if rel in sources else []
            sources[rel] = (levels + [{"components": {"wearing": str(item.relative_to(ROOT)).replace('\\', '/')}}]
                            + extra, item, path)
    return sources, catalog


@functools.lru_cache(maxsize=None)
def resolve_file(path_string):
    path = pathlib.Path(path_string)
    obj = copy.deepcopy(read(path))
    ext = obj.pop("extends", None)
    if ext:
        ref = OUT / ext
        if not ref.is_file():
            raise ValueError(f"Missing inheritance: {ref}")
        return resolve_file(str(ref)) + [obj]
    parts = path.relative_to(OUT).parts
    if "_base_sets" in parts:
        root = OUT.joinpath(*parts[:parts.index("_base_sets") + 2])
    else:
        group = parts[2]
        root = OUT / parts[0] / "_base_sets" / lm.base_of(group)
    phase_index = next(i for i, p in enumerate(parts) if re.match(r"^[0-7]_", p))
    folder = "/".join(parts[phase_index:-1])
    return items.chain_levels(root, folder) + [obj]


def audit_item(path, traits, visited=None):
    """Existing audience tags and optional scratch when are warnings, including inherited pieces."""
    visited = set() if visited is None else visited
    if path in visited:
        raise ValueError(f"Piece cycle: {path}")
    visited = visited | {path}
    obj = read(ROOT / path)
    rules = conditions([obj])
    tags = {str(t).casefold() for t in obj.get("tags", [])}
    if "unisex" not in tags and len(tags & set(SEXES)) == 1:
        rules += [{"sex": list(tags & set(SEXES))}]
    issues = mismatches(rules, traits)
    ext = obj.get("extends")
    if isinstance(ext, str) and ext.startswith("data/"):
        if not (ROOT / ext).is_file():
            return issues, [f"missing inherited piece: {ext}"]
        inherited, errors = audit_item(ext, traits, visited)
        return issues + inherited, errors
    return issues, []


def dependency_audit(card, traits):
    warnings, errors = [], []
    refs = []
    if isinstance(card.get("template"), str):
        refs.append(("template", card["template"]))
    refs += list(card.get("components", {}).items())
    for slot, path in refs:
        scratch_prefix = str(OUT.relative_to(ROOT)).replace("\\", "/") + "/"
        if not isinstance(path, str) or not path.startswith(("data/", scratch_prefix)):
            continue
        if not (ROOT / path).is_file():
            errors.append({"slot": slot, "path": path, "error": "missing reference"})
        elif path.endswith(".json"):
            issues, inherited_errors = audit_item(path, traits)
            if issues:
                warnings.append({"slot": slot, "path": path, "issues": issues})
            errors += [{"slot": slot, "path": path, "error": err} for err in inherited_errors]
    return warnings, errors


def expand_character(h, sources_by_base):
    key, traits = h["directory"], h["traits"]
    base = "human" if traits.get("bodyType") == "humanoid" else traits.get("bodyType")
    slug = key.rsplit("/", 1)[-1]
    outputs, excluded = {}, collections.Counter()
    for area in ("art", "animation"):
        sources, poses = sources_by_base.get((area, base), ({}, {}))
        group = key.split("/")[0]
        effective = dict(sources)
        set_root = OUT / area / "_sets" / group
        for phase in set_root.glob("[0-7]_*"):
            for path in phase.rglob("*.json"):
                if path.name == "_defaults.json":
                    continue
                rel = path.relative_to(set_root).as_posix()
                effective[rel] = (resolve_file(str(path)), None, path)
        local_root = OUT / area / "_sets" / key
        for phase in local_root.glob("[0-7]_*"):
            for path in phase.rglob("*.json"):
                rel = path.relative_to(local_root).as_posix()
                normalized = re.sub(rf"^{re.escape(slug)}-", "", path.stem) + ".json"
                rid = str(pathlib.PurePosixPath(rel).parent / normalized)
                effective[rid] = (resolve_file(str(path)), None, path)
        for rid, (levels, item, path) in sorted(effective.items()):
            local = path.is_relative_to(local_root)
            ok, reasons = selected(conditions(levels), traits, local)
            if not ok:
                excluded.update(x["status"] for x in reasons)
                continue
            card = merge_levels(levels, traits.get("sex"))
            wearing = card.get("components", {}).get("wearing")
            labeled = any("itemRecipe" in level for level in levels)
            if labeled and "edit_name" not in card and isinstance(wearing, str) and wearing.startswith("data/art/"):
                card["edit_name"] = items.item_name(wearing)
            variants = m.expand_poses(rid, card, poses) if card.get("poses") else {rid: card}
            for variant, body in variants.items():
                body = copy.deepcopy(body)
                hero_dir = lm.hero_dir_of(h["identity"], slug) if h["identity"] else "{HERO_DIR}"
                body = lm.denorm(body, slug, hero_dir, {})
                stem = pathlib.PurePosixPath(variant).stem
                artid = stem if stem.startswith(slug + "-") else slug + "-" + stem
                if area == "animation" and "source" not in body:
                    body["source"] = {"artCard": lm.derived_art_card(artid)}
                warnings, errors = dependency_audit(body, traits) if h["identity"] else ([], [])
                outkey = area + "/" + variant
                if outkey in outputs:
                    raise ValueError(f"Duplicate output: {key}: {outkey}")
                outputs[outkey] = {
                    "id": artid, "recipe": str(path.relative_to(OUT)), "local": local,
                    "card": body, "warnings": warnings, "errors": errors,
                    **({"localCompatibilityWarning": reasons} if reasons else {}),
                    **({"unresolvedIdentity": True} if not h["identity"] else {}),
                }
    artids = {v["id"] for k, v in outputs.items() if k.startswith("art/")}
    for k, v in outputs.items():
        if k.startswith("animation/"):
            source = v["card"].get("source", {}).get("artCard")
            if source and source not in artids:
                v["errors"].append({"error": "missing source scene", "artCard": source})
    return outputs, excluded


def acceptance(sources):
    """In-memory additions exercise the same selector/expander, with no production writes."""
    h = {"directory": "proof/necromancer", "identity": "data/art/heroes/drakn-sisters/drakness-thorne.json",
         "traits": {"class": "Necromancer", "race": "Dark Elf", "sex": "Female", "bodyType": "humanoid"}}
    root = OUT / "art/_base_sets/human"
    recipe = root / "5_Scenes/scene-proof.json"
    armor = OUT / "_analysis/fixtures/paladin-armor.json"
    write(armor, {"kind": "wearing", "when": {"class": ["Paladin"]}, "description": "Fixture armor"})
    levels = [{"when": {"class": ["Necromancer"]}, "name": "Proof",
               "components": {"wearing": str(armor.relative_to(ROOT)).replace("\\", "/")}}]
    initial = {("art", "human"): ({}, {})}
    assert not expand_character(h, initial)[0]
    added = {("art", "human"): ({"5_Scenes/scene-proof.json": (levels, None, recipe)}, {})}
    got = expand_character(h, added)[0]
    assert len(got) == 1
    cleric = copy.deepcopy(h)
    cleric["traits"]["class"] = "Cleric"
    assert not expand_character(cleric, added)[0]
    new = {**h, "directory": "proof/new-necromancer"}
    assert len(expand_character(new, added)[0]) == 1
    assert selected([{"class": ["Necromancer"]}], h["traits"])[0]
    warning = next(iter(got.values()))["warnings"]
    assert warning[0]["issues"][0]["actual"] == "Necromancer"
    assert warning[0]["issues"][0]["expected"] == ["Paladin"]
    assert not next(iter(got.values()))["errors"]
    local = OUT / "art/_sets/proof/necromancer/5_Scenes/necromancer-signature-proof.json"
    write(local, {"when": {"class": ["Paladin"]}, "name": "Local signature proof"})
    own = expand_character(h, added)[0]
    peer = expand_character(new, added)[0]
    assert len(own) == 2 and len(peer) == 1
    own_local = next(v for v in own.values() if v["local"])
    assert own_local["localCompatibilityWarning"]
    # Add a new item on disk to a declared catalog; no character or recipe edit follows.
    catalog_root = OUT / "_analysis/fixtures/catalog"
    item_dir = OUT / "_analysis/fixtures/items"
    item_dir.mkdir(parents=True, exist_ok=True)
    write(catalog_root / "_defaults.json",
          {"items": str(item_dir.relative_to(ROOT)).replace("\\", "/") + "/*",
           "itemRecipe": "alpha-outfit-{item}", "poses": ["primary", "3qg"]})
    write(catalog_root / "poses.json",
          {"primary": {"suffix": ""}, "3qg": {"suffix": "-3qg", "components": {"view": "Fixture view"}}})
    before, catalog_poses = load_catalog(catalog_root)
    assert not before
    write(item_dir / "new-robe.json", {"name": "New robe", "kind": "wearing", "tags": ["unisex"]})
    after, catalog_poses = load_catalog(catalog_root)
    assert len(after) == 1
    item_sources = {("art", "human"): (after, catalog_poses)}
    assert len(expand_character(new, item_sources)[0]) == 2
    assert len(expand_character(cleric | {"directory": "proof/cleric"}, item_sources)[0]) == 2
    before_video = copy.deepcopy(added)
    before_video[("animation", "human")] = ({
        "7_Video/video-proof.json": ([{"when": {"class": ["Necromancer"]}}], None,
                                   OUT / "animation/_base_sets/human/7_Video/video-proof.json")
    }, {})
    video = expand_character(new, before_video)[0]["animation/7_Video/video-proof.json"]
    assert not video["errors"], video
    broken = expand_character(new, {("animation", "human"): before_video[("animation", "human")]})[0]
    assert next(iter(broken.values()))["errors"][0]["error"] == "missing source scene"
    assert not selected([{"class": ["Necromancer"]}], {})[0]
    assert not selected([{"sex": ["female"]}, {"sex": ["male"]}], h["traits"])[0]
    for _, (rows, _) in sources.items():
        for rel, (lv, _, _) in rows.items():
            if any(theme in rel for theme in ("halloween", "christmas", "staged-alchemist")):
                assert all(not (set(rule) & {"race", "class", "element"}) for rule in conditions(lv))
    return ["add shared recipe", "reject mismatching class", "add character",
            "component mismatch generates with named warning", "local source stays owner-only",
            "local rule conflict warns rather than vetoes", "add catalog item expands poses for both classes",
            "scene-linked video resolves selected scene", "missing video source reports dependency error",
            "missing trait is not wildcard", "parent restrictions cannot be erased",
            "themes unrestricted by class/race/element"]


def early_parity(sources):
    old_root = SCRATCH / "out_items"
    expected = items.resolve(old_root, read(old_root / "poses.json"))
    result = {}
    for sex in SEXES:
        h = {"directory": "parity/" + sex, "identity": None,
             "traits": {"sex": sex, "bodyType": "humanoid"}}
        got = expand_character(h, sources)[0]
        missing, different = [], []
        for rel, card in expected[sex].items():
            target = got.get("art/" + rel)
            # kind is source metadata, not a prompt field.
            clean = lm.denorm({k: v for k, v in card.items() if k != "kind"},
                              sex, "{HERO_DIR}", {})
            if target is None:
                missing.append(rel)
            elif not m.same(clean, target["card"]):
                different.append(rel)
        result[sex] = {"expected": len(expected[sex]), "missing": missing, "different": different}
        assert not missing and not different, {
            "sex": sex, "missing": missing[:5], "different": different[:5],
            "missingCount": len(missing), "differentCount": len(different)}
    return result


def source_catalogs():
    sources = {}
    for area in ("art", "animation"):
        for root in sorted((OUT / area / "_base_sets").iterdir()):
            if root.is_dir():
                rows, poses = load_catalog(root)
                # Resolve early levels directly; later recipes inherit the same root defaults.
                sources[(area, root.name)] = rows, poses
    return sources


def evaluate(chars, cards, repeat=False):
    sources = source_catalogs()
    tests = read(OUT / "_analysis/report.json")["acceptance"] if repeat else acceptance(sources)
    parity = early_parity(sources)
    report, manifest = [], {}
    for key, h in sorted(chars.items()):
        outputs, skipped = expand_character(h, sources)
        counts = collections.Counter()
        summary = []
        for k, v in outputs.items():
            phase = k.split("/")[1]
            counts[phase] += 1
            summary.append({"output": k, **{a: b for a, b in v.items() if a != "card"}})
        write(OUT / "_analysis/selections" / (key + ".json"), {
            "character": h, "selected": summary, "excludedReasons": dict(skipped),
        })
        manifest[key] = outputs
        report.append({"character": key, "proposalOnly": h.get("proposalOnly", False), "phases": dict(counts),
                       "status": "unresolved identity" if not h["identity"] else "selection candidate",
                       "selected": len(outputs), "local": sum(v["local"] for v in outputs.values()),
                       "warnings": sum(bool(v["warnings"]) for v in outputs.values()),
                       "errors": sum(bool(v["errors"]) for v in outputs.values()),
                       "unresolvedRuleChecks": skipped["unresolved"]})
    for key in ("drakn-sisters/drakness", "drakn-bound/hauk-hammerfell", "elder-dragons/pyraxis"):
        for k, v in manifest.get(key, {}).items():
            if ("halloween" in k or "necromancer" in k or "lair" in k or "alchemist" in k):
                write(OUT / "_analysis/examples" / key / (k + ".json"), v)
    old = {(c["hrel"], c["area"], c["folder"], c["file"][:-5]) for c in cards}
    new = set()
    for key, outputs in manifest.items():
        if key.startswith("proposed/"):
            continue
        for rid, v in outputs.items():
            area, rest = rid.split("/", 1)
            folder = rest.rsplit("/", 1)[0]
            if folder.split("/")[0] in lm.PHASES:
                new.add((key, area, folder, v["id"]))
    write(OUT / "_analysis/coverage-diff.json", {
        "baseline": len(old), "candidate": len(new), "added": len(new - old), "removed": len(old - new),
        "removedSources": [list(x) for x in sorted(old - new)],
        "note": "Candidate selections, not production workflows or render-ready counts.",
    })
    humanoids = [key for key, h in chars.items() if not h.get("proposalOnly") and
                 h["traits"].get("bodyType") == "humanoid"]
    halloween = [key for key in humanoids
                 if "art/5_Scenes/themes/scene-halloween.json" in manifest[key]]
    assert set(halloween) == set(humanoids), {"missingHalloween": sorted(set(humanoids) - set(halloween))}
    changed = []
    unchanged = 0
    for c in cards:
        rid = c["area"] + "/" + c["folder"] + "/" + lm.base_stem(c["stem"]) + ".json"
        got = manifest[c["hrel"]].get(rid)
        if got is None:
            continue
        expected = {k: v for k, v in c["orig"].items() if k not in {"heroArt", "artId", "animId", "kind"}}
        if m.same(expected, got["card"]):
            unchanged += 1
        else:
            changed.append({"character": c["hrel"], "output": rid,
                            "fields": [k for k in expected.keys() | got["card"].keys()
                                       if expected.get(k) != got["card"].get(k)],
                            "componentOrderChanged": m.order_of(expected) != m.order_of(got["card"])})
    write(OUT / "_analysis/payload-diff.json", {"unchanged": unchanged, "changed": changed,
                                               "note": "Resolved JSON fields/order, not rendered prompt parity."})
    result = {"acceptance": tests, "acceptanceEvidence": "Additions tested during initial construction",
              "earlyFieldAndSlotOrderParity": parity, "characters": report,
              "broadHalloweenScene": {"matchingCurrentHumanoids": len(halloween),
                                     "totalCurrentHumanoids": len(humanoids)},
              "existingLaterPayloads": {"unchanged": unchanged, "changed": len(changed)},
              "selected": sum(x["selected"] for x in report),
              "sourceFiles": sum(1 for area in ("art", "animation") for _ in (OUT / area).rglob("*.json"))}
    write(OUT / "_analysis/report.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "characters"}, indent=2))
    print("coverage", len(old), "->", len(new), "added", len(new - old), "removed", len(old - new))
    return result


def main():
    before = fingerprint()
    cards, _ = lm.load_cards()
    if "--measure" in sys.argv:
        assert read(OUT / "_analysis/input-fingerprint.json") == before
        evaluate(read(OUT / "_analysis/characters.json"), cards, repeat=True)
        assert fingerprint() == before
        print("Analysis manifests refreshed; recipe and character source trees unchanged.")
        return
    if "--check" in sys.argv:
        expected = read(OUT / "_analysis/input-fingerprint.json")
        if expected != before:
            raise ValueError("Source evidence changed; preserved output belongs to another input revision")
        chars = read(OUT / "_analysis/characters.json")
        # Only structural read-only checks here; no rewriting the evidence.
        for path in OUT.rglob("*.json"):
            read(path)
        assert not list(OUT.rglob("_hero.json"))
        sources = source_catalogs()
        early_parity(sources)
        total = 0
        for key, h in chars.items():
            outputs, skipped = expand_character(h, sources)
            saved = read(OUT / "_analysis/selections" / (key + ".json"))
            assert {k: v["id"] for k, v in outputs.items()} == {
                v["output"]: v["id"] for v in saved["selected"]}, key
            for v in saved["selected"]:
                actual = outputs[v["output"]]
                assert actual["warnings"] == v["warnings"] and actual["errors"] == v["errors"], key
            total += len(outputs)
        print(f"Read-only check passed: {total} selections/warnings/errors reproduced; early parity passed.")
        print("JSON valid, inputs unchanged, no _hero.json subscription files.")
        return
    if OUT.exists() and not ("--resume-incomplete" in sys.argv and
                             not (OUT / "_analysis/input-fingerprint.json").exists()):
        raise FileExistsError(f"Preserving existing evidence: {OUT}; use --check")
    chars = characters(cards)
    build_early()
    build_later(cards, chars)
    nonhuman_early = build_nonhuman_early(chars)
    print("Nonhuman Prime/head/other early local sources:", nonhuman_early)
    write(OUT / "_analysis/characters.json", chars)
    result = evaluate(chars, cards)
    after = fingerprint()
    assert before == after, "Original data or earlier scratch evidence changed"
    write(OUT / "_analysis/input-fingerprint.json", before)
    assert not list(OUT.rglob("_hero.json"))
    print("Original data and old prototype JSON unchanged;", result["sourceFiles"], "candidate source files.")


if __name__ == "__main__":
    main()
