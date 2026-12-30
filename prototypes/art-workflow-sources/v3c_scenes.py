"""v3c scene follow-ups: shared fallbacks, table recipes and single-home picks."""
import collections
import copy
import json
import pathlib

import items
import later_model as lm
import traits_model as tm
import v3_heroes as v3h
import v3b_absorb
import v3b_decisions as v3bd
import v3b_scenes as v3bs


ROOT = tm.ROOT
TABLE = v3bs.TABLE
WING_FOLDERS = ("5_Scenes/showcase", "5_Scenes/glamour", "5_Scenes/themes")
SCENE_NOTES = {
    "celebration": "celebration scene for her element",
    "realm": "REALM SERIES:",
    "haunt": "HAUNT:",
}
SCENE_GROUPS = {"celebration": ("angel-primes", "drakn-sisters"),
                "realm": ("drakn-sisters",), "haunt": ("drakn-sisters",)}


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def clear():
    v3b_absorb.clear()
    if hasattr(tm.read, "cache_clear"):
        tm.read.cache_clear()


def _snapshots(pm, chars, keys):
    return v3b_absorb.snapshot(pm, chars, keys)


def _same_outputs(before, after):
    differences = []
    for key in sorted(set(before) | set(after)):
        b, a = before.get(key, {}), after.get(key, {})
        for rid in sorted(set(b) | set(a)):
            if (b.get(rid) or ())[:2] != (a.get(rid) or ())[:2]:
                differences.append({"character": key, "output": rid})
    return differences


def extend_wing_defaults(pm, chars, log):
    """Broaden Angel wing defaults only in folders that are already prompt-identical."""
    out = pm.OUT
    group = "angel-primes"
    keys = sorted(k for k, h in chars.items() if k.startswith(group + "/") and h.get("identity")
                  and not h.get("proposalOnly"))
    set_file = out / "art/_sets" / group / f"{group}.json"
    obj = jload(set_file)
    spec = obj["setDefaults"]["back"]
    applied, rejected = [], []
    for folder in WING_FOLDERS:
        if folder in spec["folders"]:
            continue
        before = _snapshots(pm, chars, keys)
        spec["folders"].append(folder)
        v3h.ANGEL_SET_DEFAULTS["back"]["folders"].append(folder)
        tm.write(set_file, obj)
        clear()
        after = _snapshots(pm, chars, keys)
        differences = _same_outputs(before, after)
        if differences:
            spec["folders"].remove(folder)
            v3h.ANGEL_SET_DEFAULTS["back"]["folders"].remove(folder)
            tm.write(set_file, obj)
            clear()
            rejected.append({"folder": folder, "reason": "adding the default changes an existing card",
                             "samples": differences[:10], "differences": len(differences)})
        else:
            applied.append(folder)
    if applied:
        absorption = {}
        v3b_absorb.absorb(pm, chars, absorption, group)
        log["wingAbsorption"] = absorption
    log["wingDefaultScope"] = {"requested": list(WING_FOLDERS), "applied": applied, "rejected": rejected}
    return log["wingDefaultScope"]


def enable_angel_scene_fallbacks(out):
    fallbacks = {"domain": ["domain"], "duty": ["blessing"], "quiet": ["garden"]}
    for section, row_ids in fallbacks.items():
        path = v3bs.recipe_file(out, "angel-primes", section)
        obj = jload(path)
        obj["tableRecipe"]["fallbackMissingHeroPieces"] = row_ids
        tm.write(path, obj)
    return fallbacks


def _scene_files(out, group, chars):
    roots = [out / "art/_sets" / key for key in chars if key.startswith(group + "/")]
    for key_root in sorted(roots):
        if not key_root.is_dir():
            continue
        for path in sorted(key_root.glob("[0-7]_*/**/*.json")):
            if path.name.startswith("_"):
                continue
            notes = str(v3bs.flatten(out, path).get("notes", ""))
            section = next((name for name, text in SCENE_NOTES.items() if text in notes), None)
            if section:
                yield key_root, path, section


def _row_id(path, key, section, table, h):
    slug = key.rsplit("/", 1)[-1]
    stem = path.stem
    prefix = slug + "-scene-"
    if not stem.startswith(prefix):
        raise ValueError(f"Unexpected {section} scene name: {path}")
    value = stem[len(prefix):]
    if section == "celebration":
        expected = table["celebration"].get(str(h["traits"].get("element")))
        if value != expected:
            raise ValueError(f"{path} selects {value}, but the element table selects {expected}")
    elif section == "realm" and value not in {r["id"] for r in table["realm"]}:
        raise ValueError(f"{path} has no realm table row")
    elif section == "haunt" and value != table["haunt"]["id"]:
        raise ValueError(f"{path} has no haunt table row")
    return value


def _templateize(value, hero_dir, slug):
    if isinstance(value, str):
        text = value.replace(hero_dir, "{HERO_DIR}")
        if "{HERO_DIR}" in text:
            text = text.replace("/" + slug + "-", "/{hero}-")
        return text
    if isinstance(value, list):
        return [_templateize(v, hero_dir, slug) for v in value]
    if isinstance(value, dict):
        return {k: _templateize(v, hero_dir, slug) for k, v in value.items()}
    return value


def _template_card(card, out, h, key):
    slug = key.rsplit("/", 1)[-1]
    hero_dir = lm.hero_dir_of(h["identity"], slug)
    result = _templateize(copy.deepcopy(card), hero_dir, slug)
    components = result.get("components") or {}
    set_defaults = v3h.set_defaults_of(str(out), key.split("/")[0])
    folders = v3bs.SECTION_FOLDERS["celebration"]
    for slot, spec in set_defaults.items():
        if folders in spec.get("folders", []) and components.get(slot) == spec["piece"]:
            components.pop(slot)
    return result


def _recipe_path(out, group, section):
    folder = v3bs.SECTION_FOLDERS[section]
    return out / "art/_sets" / group / folder / f"scene-{section}.json"


def _target_recipe(out, group, section):
    fallbacks = ["blessing", "garden"] if group == "angel-primes" and section in ("duty", "quiet") else []
    return {
        "tableRecipe": {
            "table": TABLE,
            "section": section,
            "key": v3bs.LOOKUP[section],
            "keyFrom": "trait",
            "pickByRow": True,
            **({"allRows": True} if section == "realm" else {}),
            **({"fallbackMissingHeroPieces": fallbacks} if section == "duty" else {}),
            **({"fallbackMissingHeroPieces": fallbacks} if section == "quiet" else {}),
            **({"fallbackMissingHeroPieces": ["domain"]} if group == "angel-primes" and section == "domain" else {}),
        },
        "notes": f"Table-driven {section} scene (v3c): table chooses the row; per-character scene picks are in "
                 "_hero.json.",
    }


def _actual_card(pm, out, key, h, rid, levels):
    sex = str(h["traits"].get("sex") or "").lower()
    card = pm.merge(levels, sex)
    v3h.fill_set_defaults(out, key, rid.removeprefix("art/"), card, h["traits"])
    slug = key.rsplit("/", 1)[-1]
    hero_dir = lm.hero_dir_of(h["identity"], slug)
    card = lm.denorm(card, slug, hero_dir, h["traits"])
    card = v3bd.pending_alias(card)
    card, fell_back = pm.prefer_own(card, hero_dir)
    return v3h.apply_fallback_output(rid.removeprefix("art/"), card, fell_back)[1]


def _pick(rule, original):
    pick = {"components": {}, "fields": {}}
    for slot in sorted(set(rule.get("components", {})) | set(original.get("components", {}))):
        if rule.get("components", {}).get(slot) != original.get("components", {}).get(slot):
            pick["components"][slot] = original.get("components", {}).get(slot)
    for field in sorted((set(rule) | set(original)) - {"components"}):
        if rule.get(field) != original.get(field):
            pick["fields"][field] = original.get(field)
    return {k: v for k, v in pick.items() if v}


def _expected_rid(section, row):
    return "art/" + v3bs.output_rid(section, row)


def _output_difference(expected, actual):
    if not expected or not actual:
        return {"missingBefore": not bool(expected), "missingAfter": not bool(actual)}
    before, after = expected["card"], actual["card"]
    before_components = before.get("components") or {}
    after_components = after.get("components") or {}
    return {
        "idChanged": expected["id"] != actual["id"],
        "fieldsChanged": sorted(k for k in set(before) | set(after)
                                if k != "components" and before.get(k) != after.get(k)),
        "componentsChanged": {
            slot: {"before": before_components.get(slot), "after": after_components.get(slot)}
            for slot in sorted(set(before_components) | set(after_components))
            if before_components.get(slot) != after_components.get(slot)
        },
    }


def _write_pick(hero_file, section, row_id, pick):
    if not pick:
        return
    obj = jload(hero_file)
    obj.setdefault("scenePicks", {}).setdefault(section, {})[row_id] = pick
    tm.write(hero_file, obj)


def convert(pm, chars, log):
    out = pm.OUT
    table_path = out / TABLE
    original_table_text = table_path.read_text(encoding="utf-8")
    table = jload(table_path)
    candidates = []
    target_groups = sorted({group for groups in SCENE_GROUPS.values() for group in groups})
    for group in target_groups:
        for key_root, path, section in _scene_files(out, group, chars):
            key = key_root.relative_to(out / "art/_sets").as_posix()
            h = chars.get(key)
            if not h or not h.get("identity"):
                continue
            slug = key.rsplit("/", 1)[-1]
            row_id = _row_id(path, key, section, table, h)
            if section == "celebration":
                group_rows = table.setdefault("celebrationScenesByGroup", {}).setdefault(key.split("/")[0], {})
                if row_id not in group_rows:
                    folder = v3bs.SECTION_FOLDERS[section]
                    source = out / "art/_sets" / key.split("/")[0] / folder / f"scene-{row_id}.json"
                    if not source.is_file():
                        source = out / "art/_base_sets/human" / folder / f"scene-{row_id}.json"
                    if not source.is_file():
                        source = path
                    card = pm.merge(tm.resolve_file(str(source)), str(h["traits"].get("sex") or "").lower())
                    group_rows[row_id] = _template_card(card, out, h, key)
            group = key.split("/")[0]
            row = ({"id": row_id, **table.get("celebrationScenesByGroup", {}).get(group, {}).get(
                        row_id, table.get("celebrationScenes", {}).get(row_id))}
                   if section == "celebration" else
                   table["haunt"] if section == "haunt" else
                   next(r for r in table["realm"] if r["id"] == row_id))
            rid = _expected_rid(section, row)
            recipe = _recipe_path(out, key.split("/")[0], section)
            candidates.append({"key": key, "h": h, "path": path, "section": section, "row": row, "rid": rid,
                               "recipe": recipe, "text": path.read_text(encoding="utf-8"),
                               "heroFile": key_root / "_hero.json", "slug": slug})

    groups = {c["key"].split("/")[0] for c in candidates}
    for key, h in sorted(chars.items()):
        group = key.split("/")[0]
        if group not in groups or not h.get("identity"):
            continue
        row_id = table.get("celebration", {}).get(str(h["traits"].get("element")))
        if not row_id:
            continue
        group_rows = table.setdefault("celebrationScenesByGroup", {}).setdefault(group, {})
        if row_id in group_rows:
            continue
        source = out / "art/_sets" / group / "5_Scenes/themes" / f"scene-{row_id}.json"
        if not source.is_file():
            source = out / "art/_base_sets/human/5_Scenes/themes" / f"scene-{row_id}.json"
        if not source.is_file():
            candidate = next((c for c in candidates if c["key"].split("/")[0] == group
                              and c["row"]["id"] == row_id), None)
            source = candidate["path"] if candidate else None
        if source:
            card = pm.merge(tm.resolve_file(str(source)), str(h["traits"].get("sex") or "").lower())
            group_rows[row_id] = _template_card(card, out, h, key)
        elif row_id in table.get("celebrationScenes", {}):
            group_rows[row_id] = table["celebrationScenes"][row_id]
        else:
            raise ValueError(f"No celebration scene content for {group}/{row_id}")

    tm.write(table_path, table)
    clear()

    recipes = sorted({c["recipe"] for c in candidates})
    conflicts = [str(p) for p in recipes if p.exists()]
    if conflicts:
        table_path.write_text(original_table_text, encoding="utf-8")
        raise FileExistsError(f"v3c recipe destination already exists: {conflicts[0]}")

    old_heroes = {}
    before = {}
    all_keys = sorted(k for k, h in chars.items() if k.split("/")[0] in groups and h.get("identity")
                      and not h.get("proposalOnly"))
    sections_by_group = collections.defaultdict(set)
    target_outputs = {key: set() for key in all_keys}
    for c in candidates:
        sections_by_group[c["key"].split("/")[0]].add(c["section"])
        target_outputs[c["key"]].add(c["rid"])
    for key in all_keys:
        for section in sections_by_group[key.split("/")[0]]:
            rows, _ = v3bs.lookup_rows(out, section, chars[key])
            for _, _, row in rows or []:
                target_outputs[key].add(_expected_rid(section, row))
    sources = pm.source_catalogs()
    for key in all_keys:
        h = chars[key]
        outputs = pm.expand_character(h, sources, None, chars)[0]
        before[key] = outputs
        hero_file = out / "art/_sets" / key / "_hero.json"
        if hero_file.exists():
            old_heroes[hero_file] = hero_file.read_text(encoding="utf-8")
    for recipe in recipes:
        section = recipe.stem[len("scene-"):]
        group = recipe.relative_to(out / "art/_sets").parts[0]
        tm.write(recipe, _target_recipe(out, group, section))

    pick_counts = collections.Counter()
    for c in candidates:
        key, h, section, row, rid = c["key"], c["h"], c["section"], c["row"], c["rid"]
        row_id = row["id"]
        folder = v3bs.SECTION_FOLDERS[section]
        base = items.chain_levels(out / "art/_base_sets/human", folder)
        level = v3bs.rule_level(out, key, h, section, row, row.get(v3bs.LOOKUP[section]))
        rule = _actual_card(pm, out, key, h, rid, base + [level])
        own = _actual_card(pm, out, key, h, rid, tm.resolve_file(str(c["path"])))
        pick = _pick(rule, own)
        _write_pick(c["heroFile"], section, row_id, pick)
        pick_counts[section] += sum(len(v) for v in pick.values())
        c["pick"] = pick

    for c in candidates:
        c["path"].unlink()
    tm.resolve_file.cache_clear()
    clear()
    after_sources = pm.source_catalogs()
    mismatched = []
    mismatch_samples = []
    new_outputs = []
    for key in all_keys:
        after = pm.expand_character(chars[key], after_sources, None, chars)[0]
        for rid in sorted(target_outputs[key]):
            expected = before[key].get(rid)
            actual = after.get(rid)
            if expected is None:
                if actual:
                    new_outputs.append({"character": key, "output": rid})
                continue
            if not expected or not actual or expected["id"] != actual["id"] or expected["card"] != actual["card"]:
                mismatched.append({"character": key, "output": rid})
                if len(mismatch_samples) < 3:
                    candidate = next((c for c in candidates if c["key"] == key and c["rid"] == rid), None)
                    stored_pick = (jload(candidate["heroFile"]).get("scenePicks", {})
                                   .get(candidate["section"], {}).get(candidate["row"]["id"])) if candidate else None
                    mismatch_samples.append({"character": key, "output": rid,
                                             "tableComponents": candidate["row"].get("components", {})
                                             if candidate else {},
                                             "storedPick": stored_pick,
                                             **_output_difference(expected, actual)})
    restored = []
    if mismatched:
        for c in candidates:
            c["path"].write_text(c["text"], encoding="utf-8")
            restored.append(v3b_rel(c["path"], out))
        for hero_file, text in old_heroes.items():
            hero_file.write_text(text, encoding="utf-8")
        for recipe in recipes:
            if recipe.exists():
                recipe.unlink()
        table_path.write_text(original_table_text, encoding="utf-8")
        tm.resolve_file.cache_clear()
        clear()
        after_sources = pm.source_catalogs()
        remaining = []
        for key in all_keys:
            after = pm.expand_character(chars[key], after_sources, None, chars)[0]
            for rid in sorted(target_outputs[key]):
                expected = before[key].get(rid)
                actual = after.get(rid)
                if ((expected is None and actual is not None) or
                        (expected is not None and
                         (not actual or expected["id"] != actual["id"] or expected["card"] != actual["card"]))):
                    remaining.append({"character": key, "output": rid})
        if remaining:
            raise AssertionError(f"v3c scene restoration failed: {remaining[:5]}")

    mismatched_keys = {(m["character"], m["output"]) for m in mismatched}
    log["files"] = [{"character": c["key"], "section": c["section"], "row": c["row"]["id"], "output": c["rid"],
                     "removedFile": v3b_rel(c["path"], out), "recipe": v3h.rel_root(c["recipe"]),
                     "pick": c.get("pick") or {}, "before": json.loads(c["text"].lstrip("\ufeff")),
                     "regenerated": "restored" if (c["key"], c["rid"]) in mismatched_keys else "identical"}
                    for c in candidates]
    log.update({
        "filesFound": len(candidates),
        "bySection": dict(collections.Counter(c["section"] for c in candidates)),
        "characters": len(all_keys),
        "pickValues": dict(pick_counts),
        "recipes": [v3h.rel_root(p) for p in recipes if p.exists()],
        "regenerationProof": {"outputs": len(candidates), "mismatchedBeforeRestore": mismatched,
                              "mismatchSamples": mismatch_samples,
                              "newOutputs": new_outputs,
                              "restoredCharacters": sorted({r["character"] for r in mismatched}),
                              "holds": not mismatched},
        "restoredFiles": restored,
    })
    return log


def v3b_rel(path, out):
    return pathlib.Path(path).relative_to(out).as_posix()


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def pick_overlap_report(out, chars):
    table = jload(out / TABLE)
    identity_hits, table_hits = [], []
    for key, h in sorted(chars.items()):
        hero_file = out / "art/_sets" / key / "_hero.json"
        if not hero_file.is_file() or not h.get("identity"):
            continue
        picks = jload(hero_file).get("scenePicks", {})
        identity = jload(ROOT / h["identity"])
        defaults = {v for name, v in (identity.get("art") or {}).items()
                    if name.startswith("default") and isinstance(v, str)}
        for section, by_row in picks.items():
            if section in ("domain", "duty", "quiet"):
                row_groups, _ = v3bs.lookup_rows(out, section, h)
                rows = [r for _, _, r in (row_groups or [])]
                pick_groups = [(section, by_row)]
            else:
                rows = []
                if section == "celebration":
                    group_rows = table.get("celebrationScenesByGroup", {}).get(key.split("/")[0], {})
                    global_rows = table.get("celebrationScenes", {})
                    rows = [group_rows.get(row_id, global_rows.get(row_id, {})) for row_id in by_row]
                elif section == "realm":
                    rows = [r for r in table["realm"] if r.get("id") in by_row]
                elif section == "haunt":
                    rows = [table["haunt"]]
                pick_groups = [(section + ":" + row_id, value) for row_id, value in by_row.items()]
            table_values = set(_strings(rows))
            for pick_name, pick in pick_groups:
                values = set(_strings(pick))
                for value in sorted(values & defaults):
                    identity_hits.append({"character": key, "pick": pick_name, "value": value})
                for value in sorted(values & table_values):
                    table_hits.append({"character": key, "pick": pick_name, "value": value})
    report = {"identityDefaultOverlaps": identity_hits, "sceneTableOverlaps": table_hits,
              "holds": not identity_hits and not table_hits}
    tm.write(out / "_analysis/v3c-scene-pick-overlaps.json", report)
    return report


def new_angel_fallback_proof(pm, chars, out):
    source = next((h for k, h in sorted(chars.items()) if k.startswith("angel-primes/")
                   and h.get("identity") and h["traits"].get("sex") == "female"
                   and v3bs.identity_profile(h).get("alignmentRank") in (4, 5)), None)
    if source is None:
        raise AssertionError("no female Angel source for the new-character fallback proof")
    h = copy.deepcopy(source)
    h["directory"] = "angel-primes/v3c-newcomer"
    h["identity"] = source["identity"]
    h["traits"]["class"] = h["traits"].get("class") or "Paladin"
    key = h["directory"]
    recipes = []
    for section, row_id in (("domain", None), ("duty", "blessing"), ("quiet", "garden")):
        recipe = v3bs.recipe_file(out, "angel-primes", section)
        levels = items.chain_levels(out / "art/_base_sets/human", "5_Scenes/character")
        levels.append(jload(recipe))
        variants, info = v3bs.table_variants(out, key, h, v3b_rel(recipe, out), levels, pm.merge,
                                             h["traits"]["sex"])
        expected = "5_Scenes/character/scene-domain.json" if section == "domain" else \
            f"5_Scenes/character/scene-{row_id}.json"
        if expected not in variants:
            raise AssertionError(f"new Angel did not receive {section}: {info}")
        if any(item.get("notApplicable") for item in info):
            raise AssertionError(f"new Angel fallback was marked not applicable: {section}")
        card = copy.deepcopy(variants[expected])
        filled = v3h.fill_set_defaults(out, key, expected, card, h["traits"])
        hero_dir = lm.hero_dir_of(h["identity"], key.rsplit("/", 1)[-1])
        card, fell_back = pm.prefer_own(card, hero_dir)
        if "back" not in filled or card.get("components", {}).get("back") != v3h.ANGEL_SET_DEFAULTS["back"]["fallback"]:
            raise AssertionError(f"new Angel did not use the shared wing fallback: {section}")
        recipes.append({"section": section, "output": expected,
                        "omittedSlots": next((item["omittedSlots"] for item in info if "omittedSlots" in item), []),
                        "sharedWingFallback": card["components"]["back"],
                        "otherSharedFallbackSlots": fell_back})
    return {"character": key, "identityOnly": True, "scenePicks": False, "scenes": recipes, "holds": True}


def run(pm, chars, log):
    out = pm.OUT
    log = {}
    extend_wing_defaults(pm, chars, log)
    log["angelSceneFallbacks"] = enable_angel_scene_fallbacks(out)
    conversion = {}
    convert(pm, chars, conversion)
    tm.write(out / "_analysis/v3c-scene-conversions.json", conversion.pop("files"))
    log["sceneConversion"] = conversion
    overlaps = pick_overlap_report(out, chars)
    fallback = new_angel_fallback_proof(pm, chars, out)
    summary = {
        "wingDefaultScope": log["wingDefaultScope"],
        "angelSceneFallbacks": log["angelSceneFallbacks"],
        "wingAbsorption": {k: log.get("wingAbsorption", {}).get(k) for k in
                           ("filesEdited", "entriesAbsorbed", "filesRemoved", "bySlot")},
        "sceneConversion": {k: v for k, v in conversion.items() if k != "regenerationProof"},
        "sceneRegenerationProof": conversion["regenerationProof"],
        "newAngelFallbackProof": fallback,
        "scenePickOverlaps": {"holds": overlaps["holds"],
                              "identityDefaultOverlaps": len(overlaps["identityDefaultOverlaps"]),
                              "sceneTableOverlaps": len(overlaps["sceneTableOverlaps"])},
    }
    tm.write(out / "_analysis/v3c-summary.json", summary)
    if not overlaps["holds"]:
        raise AssertionError("scenePicks duplicate identity defaults or table values; see v3c-scene-pick-overlaps.json")
    if not conversion["regenerationProof"]["holds"]:
        raise AssertionError("v3c scene conversion was restored for at least one character")
    return log, summary
