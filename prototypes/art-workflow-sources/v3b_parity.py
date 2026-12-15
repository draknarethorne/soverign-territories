"""v3b explained parity: every output that differs from production, sorted by cause.

Changed (retained output, prompt not byte-identical), added (no production counterpart for that character),
removed (production output with no candidate) and moved (same output, now produced by a different recipe file)
are each given a cause. An output with no known cause is "unexplained"; the build fails unless that is 0.
"""
import collections
import pathlib
import re

import later_model as lm
import v3_heroes as v3h

UNEXPLAINED = "unexplained"
POSE_SUFFIX = re.compile(r"-(3qg|3qr|crouch|a|kneel|apose)$")


def production_keys(cards):
    """(character key, area, folder, output id) for every production card, with the generic-hero rename."""
    rows = {}
    for c in cards:
        key, stem = c["hrel"], c["file"][:-5]
        if key in v3h.GENERIC_RENAME:
            old_slug, new_key = key.rsplit("/", 1)[1], v3h.GENERIC_RENAME[key]
            key, stem = new_key, re.sub(rf"^{old_slug}-", new_key.rsplit("/", 1)[1] + "-", stem)
        rows[(key, c["area"], c["folder"], stem)] = c
    return rows


def generic(stem, slug):
    return stem[len(slug) + 1:] if stem.startswith(slug + "-") else stem


def report(cards, manifest, chars, prompts, log, settled, moved_to_test, absorbed_files, table_recipes):
    prod = production_keys(cards)
    prod_generic = collections.defaultdict(set)
    for (key, area, folder, stem) in prod:
        prod_generic[(area, folder)].add(generic(stem, key.rsplit("/", 1)[1]))
    cand = {}
    for key, outs in manifest.items():
        if key.startswith("proposed/"):
            continue
        for rid, v in outs.items():
            area, rest = rid.split("/", 1)
            if rest.split("/")[0] not in lm.PHASES:
                continue
            cand[(key, area, rest.rsplit("/", 1)[0], v["id"])] = (rid, v)
    heels = {r.get("to", "") for r in log.get("heelsSplit", []) if isinstance(r, dict)}
    by_cause = collections.defaultdict(lambda: collections.defaultdict(list))

    def add(kind, cause, sample):
        by_cause[kind][cause].append(sample)

    # added
    for k in sorted(set(cand) - set(prod)):
        key, area, folder, stem = k
        rid, v = cand[k]
        sex = str(chars[key]["traits"].get("sex") or "").lower()
        slug = key.rsplit("/", 1)[1]
        g = generic(stem, slug)
        if v["origin"] == "shared":
            cause = "named share (review demo: Drakness's signature scenes shared with Nyxene)"
        elif "stiletto-pumps" in stem or any(h and pathlib.PurePosixPath(h).stem in stem for h in heels):
            cause = "honest fallback name (generic heels/stiletto-pumps split from heels/signature)"
        elif folder.startswith("1_Alpha/4_Outfits") and sex == "male":
            cause = "outfit audience: no folder sex gate; untagged items reach males"
        elif g in prod_generic[(area, folder)]:
            cause = ("existing workflow of another character reaches this one through the "
                     + ("base set" if v["origin"] == "base" else "set") + " (trait reach)")
        elif POSE_SUFFIX.search(g) and POSE_SUFFIX.sub("", g) in prod_generic[(area, folder)]:
            cause = "pose catalog: a pose variant of an existing workflow (poses: all)"
        elif v["origin"] in ("base", "set") and folder.split("/")[0] in ("1_Alpha", "2_Studies", "3_Layers",
                                                                           "4_Wardrobe"):
            cause = "item/pose catalog expansion (every catalog item reaches every fitting character)"
        else:
            cause = UNEXPLAINED
        add("added", cause, {"character": key, "output": rid, "id": stem, "origin": v["origin"]})
    # removed
    for k in sorted(set(prod) - set(cand)):
        c = prod[k]
        path = f"data/{c['area']}/_sets/{c['hrel']}/{c['folder']}/{c['file']}"
        if path in settled:
            cause = "class settled: Angel class armour reaches by class (v2 decision)"
        elif path in moved_to_test:
            cause = "moved to the sovereign-test set"
        else:
            cause = UNEXPLAINED
        add("removed", cause, {"character": k[0], "production": path})
    # moved (retained, produced by another recipe than the character's own file)
    for k in sorted(set(prod) & set(cand)):
        rid, v = cand[k]
        if v["origin"] == "local":
            continue
        recipe = v["recipe"]
        if recipe in table_recipes:
            cause = "table-driven scene (G16): set recipe reads scene-recipes.json"
        elif v["origin"] == "shared":
            cause = "named share"
        else:
            cause = "v2 conversion: one base/set recipe instead of per-character copies"
        add("moved", cause, {"character": k[0], "output": rid, "recipe": recipe})
    # local file now smaller or gone through absorption (prompt identity is checked by the changed list)
    for f in absorbed_files:
        add("absorbed", "absorption: exact repeat of an angel-primes set default removed", {"file": f})
    # changed
    for kind in ("contentDiffers", "lineOrderOnly", "candidateError"):
        for s in prompts.get("all", {}).get(kind, []):
            add("changed", s["cause"] if s["cause"] != "unexplained" else UNEXPLAINED,
                {"card": s["card"], "kind": kind, "fields": s["fields"]})
    out = {"identicalRetainedPrompts": prompts["counts"].get("identical", 0), "kinds": {}}
    unexplained = 0
    for kind, causes in by_cause.items():
        out["kinds"][kind] = {"total": sum(len(v) for v in causes.values()),
                              "byCause": {c: {"count": len(v), "samples": v[:5]}
                                          for c, v in sorted(causes.items(), key=lambda x: -len(x[1]))}}
        unexplained += len(causes.get(UNEXPLAINED, []))
    out["unexplained"] = unexplained
    out["unexplainedSamples"] = {kind: causes[UNEXPLAINED][:20] for kind, causes in by_cause.items()
                                 if causes.get(UNEXPLAINED)}
    # Every row, for the v3d audit; the caller writes it to its own file.
    out["rows"] = {kind: {cause: list(v) for cause, v in causes.items()} for kind, causes in by_cause.items()}
    return out


def delta_v3a(manifest, chars, ref, tagged, retired_videos):
    """Selections that changed since the accepted v3a build, by v3b cause (reads tmp/prototype-v3a; read-only)."""
    if not ref.is_dir():
        return {"reference": str(ref), "available": False}
    import json
    before = {}
    back = {new: old for old, new in v3h.DROPPED_GENERIC_RENAME.items()}  # v3e: Evette/Kris rename dropped
    for p in ref.rglob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        key = d["character"]["directory"]
        if key in back:
            nslug, oslug = key.rsplit("/", 1)[1], back[key].rsplit("/", 1)[1]
            key = back[key]
            d["selected"] = [{**s, "id": re.sub(rf"^{nslug}-", f"{oslug}-", s["id"])} for s in d["selected"]]
        before[key] = {s["output"]: s for s in d["selected"]}
    tagged_stems = {pathlib.PurePosixPath(t).stem for t in tagged}
    retired = {"animation/7_Video/" + r for r in retired_videos}
    by_cause = collections.defaultdict(list)
    unexplained = 0
    for key in sorted(set(before) | set(manifest)):
        b, a = before.get(key, {}), manifest.get(key, {})
        sex = str(chars.get(key, {}).get("traits", {}).get("sex") or "").lower()
        for rid in sorted(set(b) - set(a)):
            parts = rid.split("/")
            if rid.startswith("art/1_Alpha/4_Outfits/") and sex == "male" and tagged_stems & set(parts[3:-1]):
                cause = "female tag (v3a follow-up): the outfit item no longer reaches males"
            elif sex == "male" and any(rid.endswith(f"-{s}.json") for s in tagged_stems):
                cause = "female tag (v3a follow-up): an item family with itemAudience reads the same piece tag"
            elif rid in retired:
                cause = "base video retired (domain, elegant-casting, battle)"
            elif rid.endswith("/5_Scenes/character/scene-study.json") or rid.endswith("/7_Video/character/video-study.json"):
                cause = "table-driven reach: the study row is for alignment ranks 6-7 only"
            else:
                cause = UNEXPLAINED
            by_cause[("removed", cause)].append({"character": key, "output": rid})
        for rid in sorted(set(a) - set(b)):
            by_cause[("added", UNEXPLAINED)].append({"character": key, "output": rid})
        for rid in sorted(set(a) & set(b)):
            if a[rid]["id"] != b[rid]["id"]:
                by_cause[("renamed", UNEXPLAINED)].append({"character": key, "output": rid})
    rows = {}
    for (kind, cause), v in sorted(by_cause.items(), key=lambda x: -len(x[1])):
        rows.setdefault(kind, {})[cause] = {"count": len(v), "samples": v[:5]}
        if cause == UNEXPLAINED:
            unexplained += len(v)
    return {"reference": str(ref), "available": True,
            "v3aSelections": sum(len(v) for v in before.values()),
            "v3bSelections": sum(len(v) for v in manifest.values()), "byKind": rows, "unexplained": unexplained}
