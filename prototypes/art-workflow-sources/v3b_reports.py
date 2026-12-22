"""v3b reports written to _analysis (the evaluation half of v3b; the tree steps live in v3b_decisions, v3b_scenes
and v3b_absorb). Fails the build if any output differing from production (or from v3a) has no known cause."""
import collections

import v3_heroes as v3h
import v3b_absorb
import v3b_decisions as v3bd
import v3b_parity
import v3b_phase2
import v3b_retire
import v3b_scenes


def run(pm, chars, cards, built, prompts, diagnostics):
    out, log, write = pm.OUT, pm.LOG["v3b"], pm.write
    man = built["manifest"]
    a = out / "_analysis"
    female = log["femaleTags"]
    write(a / "female-tag-preview.json", female)
    bound = dict(log["boundRenames"])
    bound["brokenReferences"] = v3bd.broken_references(bound["files"])
    write(a / "bound-renames.json", bound)
    write(a / "celestial-notes.json", log["celestialNotes"])
    not_applicable = collections.Counter(
        n.get("video") or n.get("output") for v in built["notApplicable"].values() for n in v if isinstance(n, dict))
    retired = [{"retired": r["retired"], "setFramesInlined": r["setFramesInlined"]} for r in log["baseVideoRetirement"]]
    write(a / "base-video-retirement.json", {"retired": retired, "notApplicableAfter": dict(not_applicable)})
    scenes = log["tableScenes"]
    scenes["otherSections"] = v3b_scenes.other_sections_usage()
    v3c = pm.LOG.get("v3c", {})
    if v3c.get("sceneConversion"):
        for section in scenes["otherSections"].values():
            section["decision"] = "converted to table recipes in v3c; original character files regenerate identically"
    write(a / "scene-table.json", scenes)
    absorption = log.get("absorption") or {"skipped": "V3B_ABSORB=0 (pre-absorb parity run)"}
    if log.get("absorption"):
        absorption = dict(absorption)
        absorption["g16SceneFilesBackEntries"] = scenes["backAbsorbedIntoAngelSetDefault"]
        absorption["totalRepeatsRemoved"] = absorption["entriesAbsorbed"] + scenes["backAbsorbedIntoAngelSetDefault"]
        absorption["overlapWithG16SceneFiles"] = (
            f"{scenes['backAbsorbedIntoAngelSetDefault']} wings entries sat in the 86 G16 scene files; they went with "
            "those files (counted once, under G16)")
    write(a / "absorption-preview.json", absorption)
    retire = v3b_retire.report(out, chars, man)
    write(a / "retirement-checks.json", retire)
    absorbed_files = [r["file"] for r in (log.get("absorption") or {}).get("absorbed", [])]
    absorbed_files += [r["file"] for r in v3c.get("wingAbsorption", {}).get("absorbed", [])]
    table_recipes = {v3h.rel_root(v3b_scenes.recipe_file(out, g, s))
                     for g, ss in v3b_scenes.SECTIONS.items() for s in ss}
    table_recipes.update(v3c.get("sceneConversion", {}).get("recipes", []))
    explained = v3b_parity.report(cards, man, chars, prompts, pm.LOG, set(pm.LOG.get("classSettled", [])),
                                  {m["from"] for m in pm.LOG.get("movedToTest", [])}, absorbed_files, table_recipes)
    tagged = [r["item"] for r in female["items"] if r["decision"].startswith("tagged")]
    explained["sinceV3a"] = v3b_parity.delta_v3a(man, chars, pm.ROOT / "_local/evidence/prototype-v3a/out_pipeline/_analysis/selections",
                                                 tagged, v3bd.RETIRED_BASE_VIDEOS)
    write(a / "explained-parity-rows.json", explained.pop("rows"))
    write(a / "explained-parity.json", explained)
    phase2 = v3b_phase2.report(out, chars, man, log, retire)
    write(a / "phase2-candidates.json", phase2)
    summary = {
        "femaleTags": {"taggedItems": female["taggedFemale"], "byDecision": female["byDecision"],
                       "recipesGated": len(female["recipesGatedFromTag"])},
        "boundRenames": {"folders": len(bound["folders"]), "files": len(bound["files"]),
                         "collisions": len(bound["collisions"]),
                         "convertedReferencesToOldFolders": bound["convertedReferencesToOldFolders"],
                         "brokenIdentityPieceKitReferences": bound["brokenReferences"]["count"]},
        "baseVideoRetirement": retired,
        "celestialNotes": {"moved": log["celestialNotes"]["notesMoved"], "byPiece": log["celestialNotes"]["byPiece"]},
        "tableScenes": {k: scenes[k] for k in ("filesConverted", "bySection", "bySetAndSection",
                                               "anglesWithoutQuietScene", "studyReachRemoved")},
        "tableSceneProof": {k: v for k, v in scenes["regenerationProof"].items() if k != "mismatched"},
        "otherSections": {k: {"used": v["used"], "artFiles": v["artFiles"], "decision": v["decision"]}
                          for k, v in scenes["otherSections"].items()},
        "absorption": {k: absorption.get(k) for k in ("filesEdited", "entriesAbsorbed", "filesRemoved", "bySlot",
                                                      "totalRepeatsRemoved", "harborEstimate", "skipped")},
        "kitValues": {k: retire["kitValues"][k] for k in ("kits", "values", "found", "stale", "staleByReason")},
        "customPolicies": {k: v for k, v in retire["customPolicies"].items() if k != "unused"},
        "scaffoldHeroPieces": retire["scaffoldHeroPieces"],
        "scaffoldInventory": retire["scaffoldInventory"]["byKind"],
        "explainedParity": {"identicalRetainedPrompts": explained["identicalRetainedPrompts"],
                            "kinds": {k: {"total": v["total"], "byCause": {c: x["count"] for c, x in v["byCause"].items()}}
                                      for k, v in explained["kinds"].items()},
                            "unexplained": explained["unexplained"],
                            "sinceV3aUnexplained": explained["sinceV3a"].get("unexplained")},
        "diagnostics": diagnostics["bySeverity"],
        "v3c": pm.LOG.get("v3cSummary", {}),
    }
    write(a / "v3b-summary.json", summary)
    assert explained["unexplained"] == 0, f"unexplained outputs: {explained['unexplainedSamples']}"
    assert not explained["sinceV3a"].get("unexplained"), "selections changed since v3a without a v3b cause"
    assert scenes["regenerationProof"]["holds"], scenes["regenerationProof"]["mismatched"][:5]
    return summary


def extra_diagnostics(built):
    return v3b_scenes.diagnostics(built)


__all__ = ["run", "extra_diagnostics", "v3b_absorb"]
