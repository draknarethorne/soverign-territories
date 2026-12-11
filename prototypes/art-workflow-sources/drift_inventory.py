"""Drift inventory for the standardisation review: every production source grouped by its hero-normalised item
(area, folder, stem), with identical copies clustered, each variant's differences named, and experiment-like or
near-duplicate single-character sources flagged as retire candidates. Read-only; writes out_pipeline/_analysis/drift-inventory/."""
import collections
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import later_model as lm  # noqa: E402
from scratch import SCRATCH  # noqa: E402

OUT = SCRATCH / "out_pipeline" / "_analysis" / "drift-inventory"
EXPERIMENT = re.compile(r"experiment|(^|[-_/])(test|trial|wip|draft|old|legacy|tmp|v\d+)([-_/.]|$)", re.I)
DESCRIPTIVE = {("name",), ("notes",), ("aesthetic",), ("base_description",)}


def key_of(c):
    return (c["area"], c["folder"], c["stem"])


def experiment_hint(c):
    path = f"{c['folder']}/{c['file']}"
    notes = json.loads(c["flat"].get(("notes",), '""')) if ("notes",) in c["flat"] else ""
    hits = []
    if EXPERIMENT.search(path):
        hits.append("path")
    if isinstance(notes, str) and re.search(r"\b(test|experiment|trial)\b", notes, re.I):
        hits.append("notes")
    return hits


def diff_fields(a, b):
    return sorted(".".join(k) for k in set(a) | set(b) if a.get(k) != b.get(k))


def similarity(a, b):
    sa, sb = set(a.items()), set(b.items())
    return len(sa & sb) / max(1, len(sa | sb))


def main():
    cards, _ = lm.load_cards()
    groups = collections.defaultdict(list)
    for c in cards:
        groups[key_of(c)].append(c)
    shared, single = [], []
    for key, cs in sorted(groups.items()):
        (single if len(cs) == 1 else shared).append((key, cs))

    rows = []
    for (area, folder, stem), cs in shared:
        clusters = collections.defaultdict(list)
        for c in cs:
            clusters[json.dumps(sorted((list(k), v) for k, v in c["flat"].items()))].append(c)
        ordered = sorted(clusters.values(), key=len, reverse=True)
        standard = ordered[0][0]["flat"]
        variants = []
        for cl in ordered[1:]:
            fields = diff_fields(standard, cl[0]["flat"])
            variants.append({"characters": [c["hrel"] for c in cl], "differs": fields,
                             "descriptiveOnly": all(tuple(f.split(".")) in DESCRIPTIVE for f in fields)})
        if len(ordered) == 1:
            status = "uniform"
        elif all(v["descriptiveOnly"] for v in variants):
            status = "wordingOnly"
        elif len(ordered[0]) > 1 and len(ordered[0]) >= sum(len(cl) for cl in ordered[1:]):
            status = "majorityWithOutliers"
        else:
            status = "noStandard"
        rows.append({"area": area, "folder": folder, "stem": stem, "status": status, "characters": len(cs),
                     "variants": len(ordered), "standardCharacters": [c["hrel"] for c in ordered[0]],
                     "outliers": variants,
                     "experimentHint": sorted({h for c in cs for h in experiment_hint(c)})})

    by_folder = collections.defaultdict(list)
    for (area, folder, stem), cs in shared:
        by_folder[(area, folder)].append((stem, cs[0]["flat"]))
    locals_ = []
    for (area, folder, stem), (c,) in single:
        near = max(((similarity(c["flat"], f), s) for s, f in by_folder.get((area, folder), [])), default=(0, None))
        hint = experiment_hint(c)
        if hint:
            verdict = "retireCandidate"
        elif near[0] >= 0.8:
            verdict = "nearDuplicateOfShared"
        else:
            verdict = "characterSpecific"
        locals_.append({"character": c["hrel"], "area": area, "folder": folder, "file": c["file"], "verdict": verdict,
                        "experimentHint": hint, "closestShared": near[1], "similarity": round(near[0], 2)})

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "shared-items.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    (OUT / "single-character.json").write_text(json.dumps(locals_, indent=1), encoding="utf-8")

    def tally(items, field, by="phase"):
        t = collections.defaultdict(collections.Counter)
        for r in items:
            t[r["folder"].split("/")[0] if by == "phase" else r[by]][r[field]] += 1
        return {k: dict(v) for k, v in sorted(t.items())}

    summary = {"sources": len(cards), "sharedItems": len(rows), "singleCharacterSources": len(locals_),
               "sharedByPhase": tally(rows, "status"), "singleByPhase": tally(locals_, "verdict"),
               "outlierCharacters": collections.Counter(ch for r in rows if r["status"] in ("majorityWithOutliers", "noStandard")
                                                        for v in r["outliers"] for ch in v["characters"]).most_common(15),
               "topDifferingFields": collections.Counter(f for r in rows for v in r["outliers"] for f in v["differs"]
                                                         if not v["descriptiveOnly"]).most_common(15)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
