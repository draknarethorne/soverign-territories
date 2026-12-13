"""v3a goal #1 acceptance proofs and v3a rule proofs for pipeline_model.py.

Each proof puts temporary fixtures into the scratch candidate tree with pipeline_model.TempFiles (removed
afterwards) and counts the files it touched by kind. The design's zero-character-file cases must touch
0 art, overlay or workflow files in any character folder.
"""
import collections
import copy
import re

import v3_heroes as v3h
import v3_rules as v3r


def touched(pm, paths):
    """Fixture files by kind: character-folder files, _hero.json links, identities, base/set and other files."""
    kinds = collections.Counter()
    for p in paths:
        rel = p.relative_to(pm.OUT).parts
        if rel[0] == v3h.IDENTITY_DIR:
            kinds["identityFiles"] += 1
        elif p.name == "_hero.json":
            kinds["heroLinks"] += 1
        elif len(rel) > 2 and rel[1] == "_sets" and in_character_folder(pm, p):
            kinds["characterFiles"] += 1
        elif len(rel) > 1 and rel[1] in ("_sets", "_base_sets"):
            kinds["baseOrSetFiles"] += 1
        else:
            kinds["otherFiles"] += 1
    return {k: kinds.get(k, 0) for k in ("characterFiles", "heroLinks", "identityFiles", "baseOrSetFiles",
                                         "otherFiles")}


def in_character_folder(pm, path):
    d = path.parent
    while d != pm.OUT and d.parent != d:
        if (d / "_hero.json").exists() or (d / "_subject.json").exists():
            return True
        d = d.parent
    return False


def proof(name, holds, files, **detail):
    return {"proof": name, "holds": bool(holds), "filesTouched": files, **detail}


def run(pm, chars, sources, built):
    results = []
    man = built["manifest"]
    humanoids = sorted(k for k, h in chars.items() if h["traits"].get("bodyType") == "humanoid"
                       and not h.get("proposalOnly"))
    female = next(k for k in humanoids if k.startswith("angel-primes/female/"))
    male = "drakn-bound/hauk-hammerfell"
    male_angel = next(k for k in humanoids if k.startswith("angel-primes/male/"))

    # 1. A new base item reaches both sexes (an untagged item in one 4_Outfits family).
    family = next(d for d in sorted((pm.HUMAN / "1_Alpha/4_Outfits").rglob("_defaults.json"))
                  if "items" in pm.jload(d))
    items_dir = pm.jload(family)["items"]
    items_dir = (items_dir[0] if isinstance(items_dir, list) else items_dir).rstrip("/*")
    with pm.TempFiles() as t:
        item = pm.OUT / "_analysis/fixtures/items/proof-untagged-robe.json"
        t.put(item, {"name": "Proof untagged robe", "kind": "wearing", "description": "proof fixture item"})
        pm.ITEM_OVERLAY[items_dir] = [item]
        try:
            src = pm.source_catalogs()
            got = {k: pm.expand_character(chars[k], src, None, chars)[0] for k in (female, male, male_angel)}
        finally:
            pm.ITEM_OVERLAY.clear()
        reach = {k: sorted(o for o in outs if "proof-untagged-robe" in o) for k, outs in got.items()}
        files = touched(pm, t.created)
    results.append(proof("goal #1.1 a new base item reaches both sexes",
                         all(reach.values()) and files["characterFiles"] == 0, files,
                         family=pm.posix(family.relative_to(pm.OUT)), reaches={k: len(v) for k, v in reach.items()}))

    # 2. A new character with only its identity and one _hero.json: generic set, angel-primes, drakn-sisters.
    cases = [("sovereign-females/newcomer", "sovereign-females/evette", {}),
             ("angel-primes/female/newangel", female, {}),
             ("drakn-sisters/draknewa", "drakn-sisters/draknora", {})]
    for new_key, like, extra in cases:
        ref = chars[like]
        traits = {k: v for k, v in ref["traits"].items() if k in ("race", "class", "sex", "element")}
        with pm.TempFiles() as t:
            ipath, ident = v3h.overlay_identity(pm.OUT, new_key, ref["identity"], {**traits, **extra},
                                                "goal #1 proof 2 new character (traits on the identity)")
            t.put(ipath, ident)
            t.put(pm.OUT / "art/_sets" / new_key / "_hero.json", {"identity": pm.posix(ipath.relative_to(pm.ROOT))})
            pm.tm.read.cache_clear()
            found = pm.discover()
            new = found[new_key]
            built_new = pm.build_manifest({**chars, new_key: new}, sources)
            outs = built_new["manifest"][new_key]
            not_applicable = {e["output"] for e in built_new["notApplicable"].get(new_key, [])}
            table_na = {e["output"] for e in built_new["info"].get(new_key, [])  # v3b: table scene needing own pieces
                        if isinstance(e, dict) and e.get("notApplicable")}
            not_applicable |= table_na
            heels_from, heels_to = v3h.HEELS_FROM.rsplit("/", 1)[0], v3h.HEELS_TO.rsplit("/", 1)[0]
            reference = {(k.replace(heels_from, heels_to).replace("heels-signature", "heels-stiletto-pumps")
                          if heels_from in k and k.replace(heels_from, heels_to).replace(
                              "heels-signature", "heels-stiletto-pumps") in outs else k)
                         for k, v in man[like].items() if v["origin"] in ("base", "set")}
            explained = sorted(reference & not_applicable)
            missing = sorted(reference - set(outs) - not_applicable)
            phases = pm.phase_counts(outs)
            errors = sum(bool(v["errors"]) for v in outs.values())
            uses_shared = sorted({(s, v["card"]["components"][s]) for v in outs.values()
                                  for s in v.get("missingPiece", [])})
            set_filled = sum(bool(v.get("setDefaultFilled")) for v in outs.values())
            files = touched(pm, t.created)
        holds = (not missing and not errors and files["characterFiles"] == 0
                 and {"0_Edit", "1_Alpha", "4_Wardrobe", "5_Scenes", "7_Video"} <= set(phases))
        results.append(proof(f"goal #1.2 new character with identity + _hero.json only ({new_key})", holds, files,
                             traits=new["traits"], workflows=len(outs), phases=phases,
                             missingVersusReference={"reference": like, "missing": missing[:10],
                                                     "count": len(missing)},
                             notApplicableVideos={"note": "the reference owns these scenes locally; a video goes "
                                                          "only where its scene goes (info)",
                                                  "outputs": explained},
                             notApplicableTableScenes=sorted(table_na),
                             errors=errors, setDefaultFilled=set_filled,
                             usesShared=[f"{s}: {p}" for s, p in uses_shared]))
        pm.tm.read.cache_clear()

    # 3. A new pose reaches every matching workflow (no when: everyone).
    before = {k: len(v) for k, v in man.items()}
    pm.CATALOG_OVERLAY["proof"] = {"suffix": "-proof", "fields": {"edit_name": "Proof pose"}}
    try:
        after = pm.build_manifest(chars, sources)["manifest"]
    finally:
        pm.CATALOG_OVERLAY.clear()
    gained = {k: len(after[k]) - before[k] for k in after if len(after[k]) != before[k]}
    results.append(proof("goal #1.3 a new pose reaches every matching workflow", set(gained) == set(humanoids),
                         touched(pm, []), charactersGaining=len(gained), humanoids=len(humanoids),
                         newWorkflows=sum(gained.values())))

    # 4. A character's local file overrides the shared one.
    rid = next(k for k, v in sorted(man[female].items()) if v["origin"] == "base" and k.startswith("art/4_Wardrobe/"))
    slug = female.rsplit("/", 1)[-1]
    with pm.TempFiles() as t:
        stem = re.sub(r"\.json$", "", rid.rsplit("/", 1)[1])
        t.put(pm.OUT / "art/_sets" / female / pm.folder_of(rid[4:]) / f"{slug}-{stem}.json", {"name": "Local override"})
        got = pm.expand_character(chars[female], sources, None, chars)[0]
        files = touched(pm, t.created)
    results.append(proof("goal #1.4 a local file overrides the shared one",
                         got[rid]["origin"] == "local" and got[rid]["card"].get("name") == "Local override", files,
                         output=rid))

    # 5. A share reaches only the recipient it names (one line in the owner's folder _defaults).
    owner, recipient = "drakn-sisters/drakness", "angel-primes/female/sammara"
    with pm.TempFiles() as t:
        t.put(pm.OUT / "art/_sets" / owner / "5_Scenes/story/_defaults.json", {"character": ["sammara"]})
        after = pm.build_manifest(chars, sources)["manifest"]
        files = touched(pm, t.created)
    gained = {k: len(after[k]) - before[k] for k in after if len(after[k]) != before[k]}
    borrowed = sorted(v["id"] for v in after[recipient].values() if v.get("sharedFrom") == owner
                      and "/5_Scenes/story/" in v["recipe"])
    videos = sorted(k for k, v in after[recipient].items() if k.startswith("animation/") and v.get("sharedFrom") == owner
                    and v.get("followsScene"))
    results.append(proof("goal #1.5 a share reaches only the recipient it names",
                         set(gained) == {recipient} and borrowed and all(b.endswith("-as-drakness") for b in borrowed),
                         files, gained=gained, borrowedScenes=len(borrowed), borrowedVideosFollowingScene=len(videos)))
    return results


def rules(pm, chars, sources, built):
    """v3a rule proofs: sex-split defaults, binding pose when, vocabulary, slugs, fallbacks, required traits."""
    out = []
    man = built["manifest"]
    female_values = {v for e in pm.LOG["sexSplitDefaults"] for v in e["movedToFemale"].values()}
    leaks, explicit = collections.Counter(), collections.Counter()

    def declared_by_workflow(v, slot, ref):
        """True when the recipe (or a workflow it extends) names the piece itself, not a _defaults file."""
        recipe, seen = pm.ROOT / v["recipe"], set()
        while recipe.is_file() and recipe not in seen:
            seen.add(recipe)
            obj = pm.tm.read(recipe)
            if (obj.get("components") or {}).get(slot) == ref:
                return True
            if "tableRecipe" in obj:  # v3b G16: the scene table rule names the piece, as the generated file did
                return True
            parent = obj.get("extends")
            if not isinstance(parent, str):
                return False
            recipe = next((p for p in (pm.OUT / parent, pm.ROOT / parent) if p.is_file()), pm.OUT / parent)
        return False

    for key, outs in man.items():
        if str(chars[key]["traits"].get("sex")).lower() != "male":
            continue
        for k, v in outs.items():
            if v["origin"] in ("base", "set"):
                for slot, ref in (v["card"].get("components") or {}).items():
                    if ref in female_values:
                        (explicit if declared_by_workflow(v, slot, ref) else leaks)[f"{slot}: {ref}"] += 1
    hauk = man["drakn-bound/hauk-hammerfell"]
    hauk_default, hauk_explicit = set(), collections.defaultdict(list)
    for out_key, v in hauk.items():
        if v["origin"] not in ("base", "set"):
            continue
        for slot, ref in (v["card"].get("components") or {}).items():
            if isinstance(ref, str) and re.search(r"necklace|earring|barefoot", ref):
                if declared_by_workflow(v, slot, ref):
                    hauk_explicit[ref].append(out_key)
                else:
                    hauk_default.add(ref)
    out.append(proof("item 1 female-coded defaults never reach males (base/set workflows)",
                     not leaks and not hauk_default, touched(pm, []), maleLeaksFromDefaults=dict(leaks),
                     haukHammerfellFromDefaults=sorted(hauk_default),
                     explicitInUntaggedWorkflows={"note": "the workflow file itself names the piece; not a default; "
                                                          "reported by the existing misfit warning, open for review",
                                                  "maleOutputs": dict(explicit),
                                                  "haukHammerfell": {r: sorted(o) for r, o in hauk_explicit.items()}}))
    with pm.TempFiles() as t:
        t.put(pm.HUMAN / "4_Wardrobe/proof/wardrobe-proof-typo.json",
              {"when": {"class": ["Paladn"]}, "name": "Typo proof"})
        errs = v3r.vocabulary_errors(pm.OUT, v3r.trait_vocabulary(chars))
        files = touched(pm, t.created)
    out.append(proof("item 6 a when value outside the vocabulary (class Paladn) is an ERROR",
                     any(e["value"] == "Paladn" for e in errs), files, errors=[e for e in errs if e["value"] == "Paladn"]))
    errors, _, _ = v3h.slug_checks({**chars, "sovereign-test/hauk-hammerfell": {
        **copy.deepcopy(chars["sovereign-test/sarazin"]), "directory": "sovereign-test/hauk-hammerfell",
        "identity": "x/hauk.json"}})
    out.append(proof("item 5 a duplicate hero slug across sets is an ERROR",
                     any(e.get("slug") == "hauk-hammerfell" for e in errors), touched(pm, []),
                     errors=[e for e in errors if e.get("slug") == "hauk-hammerfell"]))
    female = "angel-primes/female/azaline"
    with pm.TempFiles() as t:
        t.put(pm.HUMAN / "4_Wardrobe/proof/wardrobe-proof-fallback.json",
              {"name": "Fallback proof", "components": {"jewelry": ["{HERO_DIR}/jewelry/proof-missing.json",
                                                                    "data/art/wardrobe/jewelry/proof-missing.json"]}})
        got = pm.expand_character(chars[female], pm.source_catalogs(), None, chars)
        built_one = {"manifest": {female: got[0]}, "info": {}, "shareErrors": [], "notApplicable": {}}
        diag = v3r.Diagnostics()
        v3r.output_diagnostics(diag, built_one, chars)
        files = touched(pm, t.created)
    rep = diag.report()
    out.append(proof("item 7 a fallback naming a shared piece that does not exist is an ERROR",
                     "fallback names a shared piece that does not exist" in rep["bySeverity"].get("ERROR", {}), files))
    with pm.TempFiles() as t:
        ref = chars[female]
        ipath, ident = v3h.overlay_identity(pm.OUT, "angel-primes/female/noelement", ref["identity"],
                                            {"sex": "female", "race": "Human"}, "proof: element and class missing")
        ident["profile"].pop("element", None)
        ident["profile"].pop("class", None)
        t.put(ipath, ident)
        t.put(pm.OUT / "art/_sets/angel-primes/female/noelement/_hero.json",
              {"identity": pm.posix(ipath.relative_to(pm.ROOT))})
        pm.tm.read.cache_clear()
        new = pm.discover()["angel-primes/female/noelement"]
        sk = pm.expand_character(new, sources, None, chars)[1]
        gaps, _ = v3r.trait_gaps(pm.OUT, {"angel-primes/female/noelement": new},
                                 {"skipped": {"angel-primes/female/noelement": sk}})
        files = touched(pm, t.created)
    pm.tm.read.cache_clear()
    out.append(proof("item 8 a cast-set character missing a required trait warns and fails --check",
                     gaps and gaps[0]["castSet"] and set(gaps[0]["missing"]) == {"element", "class"}, files, gaps=gaps))
    dragons = [k for k, h in chars.items() if h["traits"].get("bodyType") == "dragon"]
    quiet_gaps, _ = v3r.trait_gaps(pm.OUT, {k: chars[k] for k in dragons + ["sovereign-territories/sovereign-territories"]},
                                   built)
    out.append(proof("item 8 dragons and the brand subject never warn on traits", not quiet_gaps, touched(pm, [])))
    proposals = [k for k, h in chars.items() if h.get("proposalOnly")]
    out.append(proof("item 11 proposal-only heroes get 0 selections", all(not man[k] for k in proposals),
                     touched(pm, []), proposals=len(proposals)))
    nyx = "angel-primes/female/nyxene"
    borrowed_videos = sorted(k for k, v in man[nyx].items() if k.startswith("animation/")
                             and v.get("sharedFrom") == "drakn-sisters/drakness")
    ok = all(man[nyx][k]["card"]["source"]["artCard"].endswith("-as-drakness") and
             man[nyx][k]["card"]["source"]["artCard"] in {v["id"] for v in man[nyx].values()} for k in borrowed_videos)
    out.append(proof("item 4 a video follows its borrowed scene (-as-<owner>)", ok, touched(pm, []),
                     borrowedVideos=len(borrowed_videos), sample=borrowed_videos[:3]))
    return out
