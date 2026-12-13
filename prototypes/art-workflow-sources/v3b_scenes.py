"""v3b G16: table-driven character scenes.

The 86 production character scene files generated from data/art/_settings/scene-recipes.json become set scene
recipes that look up the table at generation: domain by element, craft by class, duty and quiet by the
identity's profile.alignmentRank (a lookup key, not a selection trait; a missing key warns like a missing
required trait). Reach per set is today's: angel-primes domain, duty, quiet; drakn-sisters domain, craft.

Fields the scaffold derives by rule come from the table and rules here; the scaffold's character-specific
picks (background, Angel boots and robe, staff) are stored once per character as `scenePicks` in _hero.json.
The conversion is proved by expanding every affected character before and after: each scene output card must
be identical, otherwise the character's file is restored and the case reported.
"""
import ast
import collections
import copy
import json
import pathlib
import re

import items
import later_model as lm
import traits_model as tm
import v3_heroes as v3h

ROOT = tm.ROOT
TABLE = "art/_settings/scene-recipes.json"          # converted-tree copy of the production table
MATERIALS = "art/_settings/element-materials.json"  # the scaffold's ELEMENT_MAT, now data
SOURCE_NOTE = "data/art/_settings/scene-recipes.json"
SECTIONS = {"angel-primes": ("domain", "duty", "quiet"), "drakn-sisters": ("domain", "craft")}
LOOKUP = {"domain": "element", "craft": "class", "duty": "alignmentRank", "quiet": "alignmentRank",
          "celebration": "element", "realm": "element", "haunt": "class"}
FOLDER = "5_Scenes/character"
SECTION_FOLDERS = {"celebration": "5_Scenes/themes", "realm": "5_Scenes/realm", "haunt": "5_Scenes/realm"}
HD = "{HERO_DIR}/"
EYES = "data/art/wardrobe/effects/eyes/"
ANKLETS = "data/art/wardrobe/footwear/studio/barefoot-fine-anklets.json"
BAREFOOT = "data/art/wardrobe/footwear/barefoot/barefoot.json"
SISTER_WEAR = {"armor": "clothing/battle-gear", "gown": "clothing/elegant-casting-gown",
               "robe": "clothing/signature-robe", "regalia": "clothing/dawn-regalia"}
EXPECTED_PICKS = {"background", "legs_feet", "wearing", "holding"}  # scaffold rotation picks (by design)


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def posix(path):
    return str(path).replace("\\", "/")


def cap(text):
    return text[:1].upper() + text[1:]


def element_materials():
    """ELEMENT_MAT from the scaffold source (parsed, not imported)."""
    src = (ROOT / "tools/generators/scaffold_angel_library.py").read_text(encoding="utf-8")
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "ELEMENT_MAT" for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError("ELEMENT_MAT not found")


def install_tables(out):
    tm.write(out / TABLE, jload(ROOT / SOURCE_NOTE))
    tm.write(out / MATERIALS, {"notes": "Element material phrase ({mat} in scene-recipes.json); was the scaffold "
                                        "constant ELEMENT_MAT (prototype v3b: now data).",
                               "materials": element_materials()})


def identity_profile(h):
    ident = h.get("identity")
    return tm.read(ROOT / ident).get("profile", {}) if ident and (ROOT / ident).is_file() else {}


def lookup(out, section, h):
    """(key name, key value, table row) or a warning."""
    table = tm.read(out / TABLE)
    key = LOOKUP[section]
    value = (identity_profile(h) if key == "alignmentRank" else h["traits"]).get(key)
    if value in (None, ""):
        return None, {"warning": "table-driven scene: lookup key missing", "section": section, "key": key}
    if h["traits"].get("element") not in tm.read(out / MATERIALS)["materials"]:  # {mat} needs the element
        return None, {"warning": "table-driven scene: lookup key missing", "section": section, "key": "element"}
    if section in ("duty", "quiet"):
        row = next((r for r in table[section] if r["ranks"][0] <= int(value) <= r["ranks"][1]), None)
    else:
        row = next((r for r in table[section] if r[key] == value), None)
    if row is None:
        return None, {"warning": "table-driven scene: no table row for the key value", "section": section,
                      "key": key, "value": value}
    return (key, value, row), None


def output_rid(section, row):
    if section in SECTION_FOLDERS:
        stem = row.get("id") if section != "haunt" else "haunt"
        return f"{SECTION_FOLDERS[section]}/scene-{stem}.json"
    return f"{FOLDER}/scene-{row['id']}.json" if section in ("duty", "quiet") else f"{FOLDER}/scene-{section}.json"


def lookup_rows(out, section, h):
    table = tm.read(out / TABLE)
    if section == "realm":
        value = h["traits"].get("element")
        if value in (None, ""):
            return None, {"warning": "table-driven scene: lookup key missing", "section": section, "key": "element"}
        if str(value) not in tm.read(out / MATERIALS)["materials"]:
            return None, {"warning": "table-driven scene: lookup key missing", "section": section, "key": "element"}
        return [("element", value, row) for row in table[section]], None
    if section == "celebration":
        value = h["traits"].get("element")
        theme = table[section].get(str(value))
        if not theme:
            return None, {"warning": "table-driven scene: no table row for the key value", "section": section,
                          "key": "element", "value": value}
        group = h["directory"].split("/", 1)[0]
        row = table.get("celebrationScenesByGroup", {}).get(group, {}).get(theme)
        if row is None:
            row = table.get("celebrationScenes", {}).get(theme)
        if row is None:
            raise ValueError(f"celebration table has no scene content for {theme}")
        return [("element", value, {"id": theme, **row})], None
    if section == "haunt":
        value = h["traits"].get("class")
        if value in (None, ""):
            return None, {"warning": "table-driven scene: lookup key missing", "section": section, "key": "class"}
        return [("class", value, table[section])], None
    found, warning = lookup(out, section, h)
    return ([found] if found else None), warning


def angel_level(section, row, h, mat, rank):
    female = str(h["traits"].get("sex")).lower() == "female"
    kind, c = row["wearing"], {}
    c["pose"] = row["pose"].replace("{mat}", mat)
    wear = {"armor": HD + "armor/{hero}-signature-armor.json",
            "gown": HD + ("clothing/{hero}-signature-gown.json" if female else "clothing/{hero}-signature-attire.json")}
    if kind in wear:
        c["wearing"] = wear[kind]
    if kind != "robe":
        c["headwear"] = HD + "headwear/{hero}-signature-circlet.json"
    c["jewelry"] = HD + "jewelry/{hero}-signature-jewelry.json"
    if kind != "armor":
        c["legs_feet"] = ANKLETS if female else BAREFOOT
    hold = row.get("holding", "none")
    if hold == "weapon":
        c["holding"] = HD + "weapons/{hero}-signature-weapon.json"
    elif hold not in ("none", "staff", ""):
        c["holding"] = hold
    c["effects"] = cap(row["effects"].replace("{mat}", mat))
    if row.get("eyes"):
        c["eye_effect"] = EYES + row["eyes"] + ".json"
    if row.get("realm"):
        c["realm"] = row["realm"]
    element = h["traits"].get("element")
    if section == "domain":
        name, note = "Domain", f"DOMAIN: her {element} element at work in its realm; from {SOURCE_NOTE}."
    else:
        name = row["name"]
        note = f"{section.upper()}: {name}, for her alignment (rank {rank}); from {SOURCE_NOTE}."
    return {"name": name, "components": c, "notes": note}


def sister_level(section, row, h, mat, hero_dir):
    have = {k: (ROOT / hero_dir / f"{v}.json").exists() for k, v in SISTER_WEAR.items()}
    kind, c = row["wearing"], {}
    c["pose"] = row["pose"].replace("{mat}", mat)
    chosen = kind if have.get(kind) else next((k for k in ("robe", "gown", "armor") if have[k]), None)
    if chosen:
        c["wearing"] = HD + SISTER_WEAR[chosen] + ".json"
    look = "battle" if kind == "armor" else "robe"
    for slot, folder, stem in (("headwear", "headwear", "headwear"), ("jewelry", "jewelry", "jewelry"),
                               ("legs_feet", "footwear", "legs-feet")):
        rel = f"{folder}/scene-{look}-{stem}.json"
        if (ROOT / hero_dir / rel).exists():
            c[slot] = HD + rel
    hold = row.get("holding", "none")
    if hold == "weapon":
        weapons = sorted(p.name for p in (ROOT / hero_dir / "weapons").glob("*.json") if "ascended" not in p.name) \
            if (ROOT / hero_dir / "weapons").is_dir() else []
        if weapons:
            c["holding"] = HD + "weapons/" + weapons[0]
    elif hold not in ("none", ""):
        c["holding"] = hold
    c["effects"] = cap(row["effects"].replace("{mat}", mat))
    if row.get("eyes"):
        c["eye_effect"] = EYES + row["eyes"] + ".json"
    element, klass = h["traits"].get("element"), h["traits"].get("class")
    if section in ("craft", "realm", "haunt") and \
            (ROOT / f"data/art/realms/{str(element).lower()}-lands.json").exists():
        c["realm"] = f"data/art/realms/{str(element).lower()}-lands.json"
    if section == "domain":
        return {"name": "Domain", "components": c,
                "notes": f"DOMAIN: her {element} element at work in her homeland; from {SOURCE_NOTE}."}
    if section == "craft":
        return {"name": "Craft", "components": c,
                "notes": f"CRAFT: what a {klass} does, in her class's own place and her element's realm; "
                         f"from {SOURCE_NOTE}."}
    if section == "realm":
        return {"name": row["name"], "components": c,
                "notes": f"REALM SERIES: {row['name']} in her {str(element).lower()} homeland ({row['role']}); "
                         f"from {SOURCE_NOTE}."}
    return {"name": row["name"], "components": c,
            "notes": f"HAUNT: the place a {klass} spends her time, in her element's realm; from {SOURCE_NOTE}."}


def celebration_level(out, row):
    return {"name": row["name"], "components": copy.deepcopy(row["components"]), "notes": row["notes"]}


def rule_level(out, key, h, section, row, value):
    if section == "celebration":
        return celebration_level(out, row)
    mat = tm.read(out / MATERIALS)["materials"][h["traits"]["element"]]
    slug = key.rsplit("/", 1)[1]
    if key.startswith("angel-primes/"):
        return angel_level(section, row, h, mat, value)
    return sister_level(section, row, h, mat, lm.hero_dir_of(h["identity"], slug))


def hero_picks(root, key):
    hp = root / "art/_sets" / key / "_hero.json"
    return jload(hp).get("scenePicks", {}) if hp.exists() else {}


def with_picks(level, picks):
    level = copy.deepcopy(level)
    level["components"].update(picks.get("components", {}))
    level.update(picks.get("fields", {}))
    return level


def table_spec(levels):
    return next((lv["tableRecipe"] for lv in levels if isinstance(lv, dict) and "tableRecipe" in lv), None)


def table_variants(root, key, h, rid, levels, merge, sex):
    """The expansion of one table recipe for one character: {output rid: card} and info entries."""
    spec = table_spec(levels)
    section = spec["section"]
    found, warning = lookup_rows(root, section, h)
    if warning:
        return {}, [{**warning, "recipe": rid}]
    slug = key.rsplit("/", 1)[-1]
    hero_dir = lm.hero_dir_of(h["identity"], slug) if h.get("identity") else None
    base = [lv for lv in levels if "tableRecipe" not in lv]
    variants, info = {}, []
    for _, value, row in found:
        pick_key = row.get("id")
        picks = hero_picks(root, key).get(section, {})
        if spec.get("pickByRow"):
            picks = picks.get(pick_key, {})
        level = with_picks(rule_level(root, key, h, section, row, value), picks)
        absent = sorted((slot, value) for slot, value in level["components"].items()
                        if hero_dir and isinstance(value, str) and value.startswith(HD)
                        and not (ROOT / value.replace("{HERO_DIR}", hero_dir).replace("{hero}", slug)).is_file())
        fallback_ids = spec.get("fallbackMissingHeroPieces", [])
        if absent and section in ("domain", "duty", "quiet") and (
                section == "domain" or row.get("id") in fallback_ids):
            removed_slots = sorted({slot for slot, _ in absent})
            for slot in removed_slots:
                level["components"].pop(slot, None)
            info.append({"info": "table-driven scene: missing hero-only pieces omitted; shared defaults remain",
                         "section": section, "row": row.get("id"), "recipe": rid,
                         "omittedSlots": removed_slots})
        elif absent:
            info.append({"info": "table-driven scene: not applicable, own hero pieces absent",
                         "notApplicable": True, "section": section, "recipe": rid,
                         "output": "art/" + output_rid(section, row),
                         "absentPieces": [value for _, value in absent]})
            continue
        variants[output_rid(section, row)] = merge(base + [level], sex)
    return variants, info


# ---------- conversion with a regeneration proof ----------

def flatten(out, path):
    obj = jload(path)
    parent = obj.get("extends")
    if not isinstance(parent, str):
        return obj
    base = flatten(out, out / parent)
    merged = {**{k: v for k, v in base.items() if k != "components"},
              **{k: v for k, v in obj.items() if k not in ("components", "extends")}}
    merged["components"] = {**(base.get("components") or {}), **(obj.get("components") or {})}
    return merged


def section_of(stem, table):
    tail = stem.rsplit("-scene-", 1)[-1]
    if tail in ("domain", "craft"):
        return tail
    for section in ("duty", "quiet"):
        if any(r["id"] == tail for r in table[section]):
            return section
    return None


def scene_outputs(outs):
    return {k: v for k, v in outs.items() if k.startswith("art/" + FOLDER + "/")}


def recipe_file(out, group, section):
    return out / "art/_sets" / group / FOLDER / f"scene-{section}.json"


def convert(pm, chars, log):
    out = pm.OUT
    install_tables(out)
    table = tm.read(out / TABLE)
    targets = {k: h for k, h in sorted(chars.items())
               if k.split("/")[0] in SECTIONS and not h.get("proposalOnly") and h.get("identity")}
    sources = pm.source_catalogs()
    before = {k: scene_outputs(pm.expand_character(h, sources, None, chars)[0]) for k, h in targets.items()}
    angel_defaults = v3h.ANGEL_SET_DEFAULTS
    files, picks_by_char, unexpected, absorbed_back = {}, collections.defaultdict(dict), collections.Counter(), 0
    pick_slots = collections.Counter()
    for key, h in targets.items():
        slug = key.rsplit("/", 1)[1]
        for path in sorted((out / "art/_sets" / key / FOLDER).glob("*.json")):
            if path.name.startswith("_"):
                continue
            section = section_of(path.stem, table)
            if section is None or section not in SECTIONS[key.split("/")[0]]:
                continue
            own = flatten(out, path)
            if not str(own.get("notes", "")).endswith(f"from {SOURCE_NOTE}."):
                continue
            found, warning = lookup(out, section, h)
            if warning:
                continue
            _, value, row = found
            sex = str(h["traits"].get("sex") or "").lower()
            m_own = pm.merge(tm.resolve_file(str(path)), sex)
            c_own = m_own.get("components") or {}
            if key.startswith("angel-primes/") and c_own.get("back") == angel_defaults["back"]["piece"]:
                c_own.pop("back")  # the Angel set default supplies the same wings
                absorbed_back += 1
            rule = rule_level(out, key, h, section, row, value)
            base = items.chain_levels(out / "art/_base_sets/human", FOLDER)
            m_rule = pm.merge(base + [rule], sex)
            c_rule = m_rule.get("components") or {}
            pick = {"components": {}, "fields": {}}
            for slot in list(dict.fromkeys(list(c_own) + list(c_rule))):
                if c_own.get(slot) != c_rule.get(slot):
                    pick["components"][slot] = c_own.get(slot)
                    pick_slots[slot] += 1
                    if slot not in EXPECTED_PICKS:
                        unexpected[slot] += 1
            for field in sorted(set(m_own) | set(m_rule)):
                if field != "components" and m_own.get(field) != m_rule.get(field):
                    pick["fields"][field] = m_own.get(field)
                    pick_slots["field:" + field] += 1
                    unexpected["field:" + field] += 1
            pick = {k: v for k, v in pick.items() if v}
            if pick:
                picks_by_char[key][section] = pick
            files[path] = {"character": key, "section": section, "row": row.get("id") or row.get(LOOKUP[section]),
                           "text": path.read_text(encoding="utf-8"), "lookup": {LOOKUP[section]: value}}
            files[path]["slug"] = slug
    # Set recipes (one per section and set), the v2 hoisted study recipe goes (the table owns the study row).
    hoisted = out / "art/_sets/angel-primes" / FOLDER / "scene-study.json"
    hoisted_text = hoisted.read_text(encoding="utf-8") if hoisted.exists() else None
    if hoisted.exists():
        hoisted.unlink()
    for group, sections in SECTIONS.items():
        for section in sections:
            tm.write(recipe_file(out, group, section), {
                "tableRecipe": {"table": TABLE, "section": section, "key": LOOKUP[section],
                                "keyFrom": "identity profile" if LOOKUP[section] == "alignmentRank" else "trait",
                                "materials": MATERIALS},
                "notes": f"Table-driven {section} scene (G16): fields come from {SOURCE_NOTE} at generation; "
                         "character-specific picks come from scenePicks in _hero.json."})
    for key, picks in picks_by_char.items():
        hp = out / "art/_sets" / key / "_hero.json"
        obj = jload(hp)
        obj["scenePicks"] = picks
        tm.write(hp, obj)
    for path in files:
        path.unlink()
    tm.resolve_file.cache_clear()
    after = {k: scene_outputs(pm.expand_character(h, sources, None, chars)[0]) for k, h in targets.items()}
    mismatched, reach_removed, restored = [], [], []
    for key in targets:
        b, a = before[key], after[key]
        for rid in sorted(set(b) | set(a)):
            if rid in b and rid in a:
                if b[rid]["card"] != a[rid]["card"] or b[rid]["id"] != a[rid]["id"]:
                    mismatched.append({"character": key, "output": rid,
                                       "slots": sorted(s for s in set(b[rid]["card"].get("components", {})) |
                                                       set(a[rid]["card"].get("components", {}))
                                                       if b[rid]["card"]["components"].get(s) !=
                                                       a[rid]["card"]["components"].get(s))})
            elif rid in b and b[rid]["origin"] == "set" and rid.endswith("/scene-study.json"):
                reach_removed.append({"character": key, "output": rid, "id": b[rid]["id"],
                                      "cause": "table-driven reach: the study row is for ranks 6-7 only"})
            else:
                mismatched.append({"character": key, "output": rid, "only": "before" if rid in b else "after"})
    bad = {m["character"] for m in mismatched}
    for path, f in files.items():
        if f["character"] in bad:
            path.write_text(f["text"], encoding="utf-8")
            restored.append(v3h.rel_root(path))
    tm.resolve_file.cache_clear()
    by_section = collections.Counter(f["section"] for f in files.values())
    by_set = collections.Counter(f"{f['character'].split('/')[0]}:{f['section']}" for f in files.values())
    angels = [k for k in targets if k.startswith("angel-primes/")]
    quiet = {f["character"] for f in files.values() if f["section"] == "quiet"}
    report = {
        "filesConverted": len(files) - len(restored), "filesFound": len(files), "bySection": dict(by_section),
        "bySetAndSection": dict(by_set),
        "byRow": dict(collections.Counter(f"{f['section']}:{f['row']}" for f in files.values())),
        "anglesWithoutQuietScene": sorted(set(angels) - quiet),
        "setRecipes": [v3h.rel_root(recipe_file(out, g, s)) for g, ss in SECTIONS.items() for s in ss],
        "tables": [TABLE, MATERIALS],
        "removedHoistedStudyRecipe": bool(hoisted_text), "studyReachRemoved": len(reach_removed),
        "studyReachRemovedSample": reach_removed[:5],
        "regenerationProof": {"charactersCompared": len(targets), "outputsCompared": sum(len(v) for v in after.values()),
                              "mismatched": mismatched, "restoredFiles": restored, "holds": not mismatched},
        "picks": {"characters": len(picks_by_char), "bySlot": dict(pick_slots),
                  "unexpectedSlots": dict(unexpected),
                  "note": "picks are the scaffold's per-character rotation choices; rule fields come from the table"},
        "backAbsorbedIntoAngelSetDefault": absorbed_back,
        "deleted": sorted(v3h.rel_root(p) for p in files if v3h.rel_root(p) not in restored),
    }
    log.update(report)
    return report


def diagnostics(built):
    """Table lookups that found no key or no row (WARNING, like a missing required trait)."""
    rows = []
    for key, info in built["info"].items():
        for i in info:
            if isinstance(i, dict) and str(i.get("warning", "")).startswith("table-driven scene"):
                rows.append(("WARNING", i["warning"], key, {"character": key, **i}))
    return rows


# ---------- celebration, realm, haunt ----------

def other_sections_usage():
    """Whether the table sections the conversion does not cover are used by production files."""
    patterns = {"celebration": re.compile(r"celebration scene for her element"),
                "realm": re.compile(r"^REALM SERIES"), "haunt": re.compile(r"^HAUNT:")}
    art = collections.defaultdict(list)
    for p in sorted((ROOT / "data/art/_sets").rglob("*.json")):
        notes = str(jload(p).get("notes", ""))
        for name, pat in patterns.items():
            if pat.search(notes):
                art[name].append(p)
    stems = {name: {p.stem for p in ps} for name, ps in art.items()}
    videos = collections.Counter()
    for p in (ROOT / "data/animation/_sets").rglob("*.json"):
        ref = (jload(p).get("source") or {}).get("artCard") or lm.derived_art_card(p.stem)
        for name, ss in stems.items():
            if ref in ss:
                videos[name] += 1
    out = {}
    for name in patterns:
        ps = art.get(name, [])
        out[name] = {"used": bool(ps), "artFiles": len(ps), "videoFiles": videos.get(name, 0),
                     "bySet": dict(collections.Counter(v3h.rel_root(p).split("/")[3] for p in ps)),
                     "decision": "recorded: kept as character files (fields are mostly rotation picks; a table "
                                 "recipe for this section is a Phase 2 decision)" if ps else "recorded unused"}
    return out
