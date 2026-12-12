"""Naming gut-check for the v2 prototype: for every production source and every v2 output, compute with the production naming
rule (tools/generators/source_naming.py) the prompt path, workflow name, installed workflow folder and SaveImage prefix, then
compare. Read-only for the repository; writes only out_pipeline/_analysis/naming/."""
import collections
import json
import pathlib
import re
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import SCRATCH  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "generators"))
import art_layout  # noqa: E402
import source_naming as sn  # noqa: E402

OUT = SCRATCH / "out_pipeline"
NAMING = OUT / "_analysis" / "naming"
ENGINE = {"art": "qwen", "animation": "minimax"}  # engine choice is outside the naming rule; one engine per kind suffices


def names_for(entries):
    """entries: [(owner key, SourceName)] -> {(owner key, kind, stem): {prompt, workflow, install, prefix}}."""
    by_folder = collections.defaultdict(list)
    for owner, name in entries:
        by_folder[(name.kind, name.output_dir)].append((owner, name))
    result, errors = {}, []
    for (kind, folder), group in sorted(by_folder.items()):
        try:
            prefixes = sn.render_prefixes([n for _, n in group], ENGINE[kind])
        except ValueError as exc:
            errors.append({"folder": folder, "kind": kind, "error": str(exc)})
            continue
        for owner, name in group:
            wf = name.workflow(ENGINE[kind])
            result[(owner, kind, name.stem)] = {"prompt": name.prompt_path, "workflow": wf,
                                                "install": name.install_dir, "prefix": prefixes[wf]}
    return result, errors


def production():
    entries = []
    for rel, name in sn.scan(ROOT).items():
        entries.append(("/".join([name.group, *([name.division] if name.division else []), name.folder]), name))
    names, errors = names_for(entries)
    return {renamed(k): v for k, v in names.items()}, errors


# v3a: the decided generic-hero rename. Production keys/stems are mapped before comparing; the resulting path changes
# are counted as "changedByRename" instead of unexplained changes.
GENERIC_RENAME = {"sovereign-females/female": "sovereign-females/evette", "sovereign-males/male": "sovereign-males/kris"}


def renamed(key):
    owner, kind, stem = key
    if owner not in GENERIC_RENAME:
        return key
    old, new = owner.rsplit("/", 1)[1], GENERIC_RENAME[owner].rsplit("/", 1)[1]
    return GENERIC_RENAME[owner], kind, re.sub(rf"^{old}-", f"{new}-", stem)


def candidate():
    entries, problems = [], []
    for path in sorted((OUT / "_analysis" / "selections").rglob("*.json")):
        key = path.relative_to(OUT / "_analysis" / "selections").with_suffix("").as_posix()
        if key.startswith("proposed/"):
            continue
        group, division, folder, _, _ = art_layout.split_under(key.split("/") + ["x.json"])
        for sel in json.loads(path.read_text(encoding="utf-8"))["selected"]:
            kind, rest = sel["output"].split("/", 1)
            dirs = tuple(rest.split("/")[:-1])
            try:
                name = sn.SourceName(kind, group, division, folder, dirs, sel["id"])
                sn.parse(name.source_path)  # same stem/kebab validation the generator applies
            except ValueError as exc:
                problems.append({"character": key, "output": sel["output"], "error": str(exc)})
                continue
            entries.append((key, name))
    names, errors = names_for(entries)
    prompts = collections.defaultdict(list)
    for (owner, kind, stem), n in names.items():
        prompts[(kind, n["prompt"].casefold())].append(f"{owner}:{stem}")
    errors += [{"collision": v} for v in prompts.values() if len(v) > 1]
    origins = {}
    for path in (OUT / "_analysis" / "selections").rglob("*.json"):
        key = path.relative_to(OUT / "_analysis" / "selections").with_suffix("").as_posix()
        for sel in json.loads(path.read_text(encoding="utf-8"))["selected"]:
            origins[(key, sel["output"].split("/", 1)[0], sel["id"])] = sel.get("origin")
    return names, errors + problems, origins


REMOVAL_REASONS = (  # every production output v3a no longer emits must have a recorded decision
    ("renamed: placeholder named after its art (heels -> signature for Sisters' own heels / stiletto-pumps generic; "
     "barefoot/prime -> simple)",
     lambda c, s: "-alpha-heels" in s or "-alpha-barefoot-prime" in s),
    ("retired: finished experiment", lambda c, s: "ponytail-test" in s or bool(RETIRED.search(s))),
    ("settled: Angel class-armour wardrobe test (the class owns the piece)",
     lambda c, s: c.startswith("angel-primes/") and bool(CLASS_ARMOR.search(s))),
    ("moved: test material now lives in sovereign-test", lambda c, s: c == "sovereign-females/evette" and "prime-custom" in s),
    ("generalised: test-bed underlayer became the catalog studio-pastel piece", lambda c, s: "-layer-angelic-pastel-" in s),
)
RETIRED = re.compile(r"-(denoise|preserve|visibility|routing)$")
CLASS_ARMOR = re.compile(r"-armor-(paladin-holy-plate|necromancer-vestments)$")


def removal_reason(character, stem):
    return next((r for r, test in REMOVAL_REASONS if test(character, stem)), "UNEXPLAINED")


def main():
    prod, prod_errors = production()
    cand, cand_errors, origins = candidate()
    chars = {k[0] for k in cand}
    prod = {k: v for k, v in prod.items() if k[0] in chars}
    changed, by_rename = collections.defaultdict(list), collections.Counter()
    renamed_owners = set(GENERIC_RENAME.values())
    for k in sorted(prod.keys() & cand.keys()):
        for field in ("prompt", "workflow", "install", "prefix"):
            if prod[k][field] != cand[k][field]:
                if k[0] in renamed_owners:
                    by_rename[field] += 1
                    continue
                changed[field].append({"character": k[0], "kind": k[1], "stem": k[2],
                                       "production": prod[k][field], "v2": cand[k][field]})
    added = sorted(cand.keys() - prod.keys())
    removed = sorted(prod.keys() - cand.keys())
    by_origin = collections.Counter(origins.get(k) for k in added)
    summary = {
        "charactersCompared": len(chars),
        "productionOutputs": len(prod), "v2Outputs": len(cand), "unchangedNames": len(prod.keys() & cand.keys()),
        "changed": {f: len(v) for f, v in changed.items()}, "changedByRename": dict(by_rename),
        "genericRename": GENERIC_RENAME,
        "addedByOrigin": dict(by_origin), "removed": len(removed),
        "removedByReason": dict(collections.Counter(removal_reason(k[0], k[2]) for k in removed)),
        "productionErrors": prod_errors, "v2Errors": cand_errors,
    }
    NAMING.mkdir(parents=True, exist_ok=True)
    (NAMING / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (NAMING / "changed.json").write_text(json.dumps(changed, indent=2), encoding="utf-8")
    (NAMING / "added-removed.json").write_text(json.dumps({
        "added": [{"character": k[0], "kind": k[1], "stem": k[2], "origin": origins.get(k), **cand[k]} for k in added],
        "removed": [{"character": k[0], "kind": k[1], "stem": k[2], "reason": removal_reason(k[0], k[2]), **prod[k]}
                    for k in removed]}, indent=2), encoding="utf-8")
    for owner in sorted(chars):
        rows = sorted((v["install"], v["workflow"], v["prefix"], origins.get(k, "")) for k, v in cand.items() if k[0] == owner)
        lines = [f"# {owner}", "", "| Installed folder | Workflow | SaveImage prefix | Origin |", "|---|---|---|---|"]
        lines += [f"| `{i}` | `{w}` | `{p}` | {o} |" for i, w, p, o in rows]
        target = NAMING / "characters" / (owner + ".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1)[:4000])


if __name__ == "__main__":
    main()
