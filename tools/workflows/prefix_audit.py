"""Read-only prefix-node audit of one workspace's workflows (SC13h in docs/plans/2026-12-30-st-comfyui-tools.md).

For every workflow in the install's workflows folder it resolves one sample input photo twice:

before  the prefix node as installed (its own naming.py) with the fields saved in the workflow: what a run names today
after   the repository's rule: the fields converted by prefix_naming.converted_prefix (blank; a generated workflow keeps
        its set's group), the stage, label and variant from the workflow's path, the engine from its model and the
        group from the workspace name

and lists every difference, every value left out of the path, each engine mismatch, outputs that share one folder
(SC13-D15), the hand-made rename proposals and counts (SC13-D16) and the AT30 short-name view. It writes a JSON and a
Markdown report under tmp/prefix-audit and changes nothing else. Run: bin\\audit.cmd prefix -w "Sovereign Test".
"""

import argparse
import collections
import datetime
import importlib.util
import inspect
import json
import pathlib
import re
import sys

import v2_workflows
from v2_workflows import PREFIX, PROTECTED, derived_lines, engines, savers, top

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "naming"))
from prefix_naming import COUNTER, STAGE_CODE, converted_prefix, parse_workflow_name  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPO_NODE = pathlib.Path(__file__).resolve().parent / "sovereign_territories_nodes"
OUT = ROOT / "tmp" / "prefix-audit"
PHOTO = "Sisters/Drakness/drakness_image_7500527121164427158_944x1104.png"
MIRRORS = {"_static"}  # deploy's standard-node mirror of the root: no prefix node, same names
MODEL_LOADERS = ("UNETLoader", "UnetLoaderGGUF", "CheckpointLoaderSimple")


def load_naming(folder, name):
    """A node package's naming.py loaded on its own (read-only; the repository's falls back to tools/naming)."""
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(folder) / "naming.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def graph_nodes(workflow):
    yield from workflow.get("nodes") or []
    for sub in ((workflow.get("definitions") or {}).get("subgraphs") or []):
        yield from sub.get("nodes") or []


def model_prompt(workflow):
    """The workflow's model loaders as a minimal queued prompt, for the node's engine-from-model rule."""
    prompt = {}
    for i, node in enumerate(graph_nodes(workflow)):
        values = node.get("widgets_values")
        if node.get("type") in MODEL_LOADERS and isinstance(values, list) and values and isinstance(values[0], str):
            key = "ckpt_name" if node["type"] == "CheckpointLoaderSimple" else "unet_name"
            prompt[str(i)] = {"class_type": node["type"], "inputs": {key: values[0]}}
    return prompt


def resolve(module, values, **context):
    """(prefix or None, notes): one module's prefix for the sample photo; context only for a node that reads it."""
    accepted = inspect.signature(module.resolve_prefix).parameters
    kwargs = {k: v for k, v in context.items() if k in accepted and k != "photo"}
    try:
        prefix, identity, _ = module.resolve_prefix(context["photo"], *values, **kwargs)
    except ValueError as error:
        return None, [str(error)]
    return prefix, list(identity.warnings)


def folders(prefix):
    return prefix.split("/")[:-1] if prefix else []


def character_photo(photo, character):
    """The sample photo moved to a saved character's folder (Sisters/Sarazin/sarazin_image_<id>...), so a workflow whose
    character field names its hero is compared on that hero's input, which is how it runs."""
    parts = photo.split("/")
    if not character or len(parts) < 3:
        return photo
    stem, _, rest = parts[-1].partition("_image_")
    return "/".join([*parts[:-2], character, f"{character.lower()}_image_{rest}" if rest else parts[-1]])


def hand_made(rel):
    return rel.parts[0].startswith("_")


GENERIC_HEROES = {"female", "male"}  # generic sets run on any character's input


def run_character(rel, saved=""):
    """The character whose input a workflow runs on: the saved field, else a generated workflow's own named hero (its
    hero folder and name word, as deploy once wrote into the field), else blank (the sample input's character). With
    blank fields after deploy, this keeps a before-and-after compare on the same input."""
    if saved or hand_made(rel):
        return saved
    name = parse_workflow_name(rel.stem, engines())
    hero = name.hero if name else ""
    if not hero or hero.casefold() in GENERIC_HEROES or rel.parts[0].casefold() != hero.casefold():
        return ""
    return hero


def proposed_name(rel, words_engines, collections_=()):
    """(new stem or None, reasons) for a hand-made workflow: every leading word repeating a folder name in its path or a
    hand-made collection folder (Curated) dropped, a hero included when its own folder is in the path
    (_originals/Drakness/4_Wardrobe/Curated_Drakness_Qwen_Armor_Raven -> Qwen_Armor_Raven), but not the hero of a
    <Hero>_<Engine>_<words> name kept elsewhere (9_Heroes/Drakness_Qwen_Elegant); a missing stage word is left to the
    label. An engine word out of place moved second. Prefix design, hand-made and converted workflows."""
    words, reasons = rel.stem.split("_"), []
    folders = {p.lstrip("_").casefold() for p in rel.parts[:-1]}
    names = folders | {c.casefold() for c in collections_}
    while len(words) > 2 and words[0].casefold() in names:
        if words[1].casefold() in words_engines and words[0].casefold() not in folders:
            break
        reasons.append(f"leading folder word {words[0]}")
        words = words[1:]
    at = next((i for i, w in enumerate(words) if w.casefold() in words_engines), None)
    if at is not None and at >= 2:
        words = [words[0], words[at], *words[1:at], *words[at + 1:]]
        reasons.append(f"engine word {words[1]} moved second")
    stem = "_".join(words)
    return (stem if stem != rel.stem else None), reasons


def _folder_words(folders):
    return {w.casefold().rstrip("s") for folder in folders for w in re.split(r"[-_ ]+", folder) if w}


def short_name_steps(rel):
    """(short name, rules) for a generated workflow, or (None, []): AT30's short name (prefix design, Guiding principle)
    drops the hero and engine words and every leading word the folders above the workflow's own folder already show
    (1_Alpha/1_Prime: Alpha_1_Prime -> 1_Prime; 3_Layers/athletic: Layer_Sports -> Sports); the own folder's name and
    at least one word stay. Each rule names the word it dropped and why, for the AT30 deeper audit."""
    name = parse_workflow_name(rel.stem, engines())
    if not name or not name.hero or not name.engine:
        return None, []
    rules = [f"-{name.hero}: hero", f"-{name.engine}: engine"]
    parts = [p for p in rel.parts[:-1] if p.casefold() not in engines()]
    if parts and parts[0].casefold() == name.hero.casefold():
        parts = parts[1:]
    own = _folder_words(parts[-1:])
    words = list(name.words)
    while len(words) > 1:
        word = words[0].casefold().rstrip("s")
        shown = [p for p in parts[:-1] if word in _folder_words([p]) - own]
        if not shown:
            break
        rules.append(f"-{words[0]}: folder above ({shown[0]})")
        words = words[1:]
    return "_".join(words), rules


def short_name(rel):
    """AT30's short name of a generated workflow (see short_name_steps), or None."""
    return short_name_steps(rel)[0]


def audit(workflows_root, workspace, before_module, after_module, photo=PHOTO):
    """The report as a dict (see the module docstring); reads files only."""
    root = pathlib.Path(workflows_root)
    after_module.WORKFLOWS_ROOT = root
    words_engines = engines()
    # Hand-made collection folders (_custom/Curated, _originals/Drakness): a leading name word repeating one is dropped.
    collection_names = {sub.name for top_dir in root.iterdir() if top_dir.is_dir() and top_dir.name.startswith("_")
                        and top_dir.name.casefold() not in PROTECTED and top_dir.name not in MIRRORS
                        for sub in top_dir.iterdir() if sub.is_dir() and not STAGE_CODE.match(sub.name)}
    rows, skipped = [], collections.Counter()
    listing = {}
    for path in sorted(root.rglob("*.json")):
        rel = path.relative_to(root)
        if any(p.casefold() in PROTECTED or p in MIRRORS for p in rel.parts[:-1]):
            skipped["protected folder or _static mirror"] += 1
            continue
        try:
            workflow = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            skipped["unreadable"] += 1
            continue
        if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
            skipped["not a ComfyUI graph"] += 1
            continue
        nodes, saver = top(workflow, PREFIX), (savers(workflow) or [None])[0]
        old_save = ((saver or {}).get("widgets_values") or [None])[0] if saver else None
        old_save = old_save if isinstance(old_save, str) else ""
        if len(nodes) > 1:
            skipped["more than one prefix node"] += 1
            continue
        made = hand_made(rel)
        stamp = rel.as_posix()
        if path.parent not in listing:
            listing[path.parent] = [p.name for p in path.parent.iterdir() if p.is_file()]
        if nodes:
            values = nodes[0].get("widgets_values") or []
            character = run_character(rel, str(values[7]).strip() if len(values) > 7 and values[7] else "")
            sample = character_photo(photo, character)
            before, before_notes = resolve(before_module, values, photo=sample)
            try:
                fresh, _ = converted_prefix(values, "" if made else str(values[4] if len(values) > 4 else "") or "")
            except ValueError as error:
                rows.append({"rel": stamp, "hand_made": made, "node": True, "before": before, "after": None,
                             "before_notes": before_notes, "after_notes": [f"not convertible: {error}"]})
                continue
        else:
            character, sample = "", photo
            before, before_notes = (f"(SaveImage text) {old_save}" if old_save else None), []
            fresh = [v2_workflows.DEFAULT_LAYOUT, v2_workflows.DEFAULT_TEMPLATE, "Unknown", "", "", "", "", "", "", ""]
        after, after_notes = resolve(after_module, fresh, photo=sample, source=stamp, prompt=model_prompt(workflow),
                                     workspace=workspace)
        row = {"rel": stamp, "hand_made": made, "node": bool(nodes), "before": before, "after": after,
               "before_notes": before_notes, "after_notes": after_notes, "character_field": character,
               "derives": [line for line in derived_lines(stamp, listing[path.parent]) if line.startswith("!")]}
        if made:
            row["old_save_prefix"] = old_save
            row["dropped_folders"] = [f for f in folders(old_save) if "%" not in f
                                      and f.casefold() not in {a.casefold() for a in folders(after)}]
            row["rename"], row["rename_reasons"] = proposed_name(rel, words_engines, collection_names)
        else:
            row["short"], row["short_rules"] = short_name_steps(rel)
        rows.append(row)
    return {"workspace": workspace, "workflows_root": str(root), "photo": photo,
            "before_node": str(getattr(before_module, "__file__", "")), "rows": rows, "skipped": dict(skipped),
            **findings(rows, root, workspace, after_module, photo)}


def hero_twin_key(rel):
    """A generated workflow's path without its hero folder and name word, or None: the same workflow in two hero folders
    shares this key, and the input's character keeps their outputs apart."""
    path = pathlib.PurePosixPath(rel)
    name = parse_workflow_name(path.stem, engines())
    if path.parts[0].startswith("_") or not name or not name.hero or path.parts[0].casefold() != name.hero.casefold():
        return None
    return "/".join([*path.parts[1:-1], f"{name.engine}_{'_'.join(name.words)}"]).casefold()


def findings(rows, root, workspace, after_module, photo):
    """The cross-workflow lists: shared output folders, rename duplicates, hand-made counts and the AT30 view."""
    by_folder = collections.defaultdict(list)
    for row in rows:
        if row["after"]:
            by_folder[row["after"].rpartition("/")[0]].append(row["rel"])
    shared, hero_twins = {}, 0
    for folder, rels in sorted(by_folder.items()):
        if len(rels) < 2:
            continue
        keys = {hero_twin_key(rel) for rel in rels}
        if len(keys) == 1 and None not in keys:
            hero_twins += 1
        else:
            shared[folder] = rels
    renames = collections.defaultdict(list)
    for row in rows:
        if row["hand_made"]:
            folder, _, file = row["rel"].rpartition("/")
            stem = row.get("rename") or file[:-len(".json")]
            renames[(folder, stem.casefold())].append(row["rel"])
    rename_duplicates = {f"{folder}/{stem}": rels for (folder, stem), rels in sorted(renames.items()) if len(rels) > 1}
    made = [r for r in rows if r["hand_made"]]
    counts = {
        "9_Heroes": sum("9_Heroes" in r["rel"].split("/") for r in made),
        "_originals hero folders (flattened copies)": sum(
            len(p := r["rel"].split("/")) >= 4 and p[0] == "_originals" and p[1] != "9_Heroes"
            and not STAGE_CODE.match(p[1]) and bool(STAGE_CODE.match(p[2])) for r in made),
        "old uncoded folders": sum(not any(STAGE_CODE.match(p) for p in r["rel"].split("/")[1:-1]) for r in made),
        "SaveImage folders no longer used": sum(bool(r.get("dropped_folders")) for r in made),
    }
    return {"shared_output_folders": shared, "hero_twin_folders": hero_twins, "rename_duplicates": rename_duplicates,
            "hand_made_counts": counts, "at30": at30_view(rows, root, workspace, after_module, photo)}


def at30_view(rows, root, workspace, after_module, photo):
    """Each generated workflow's short name and its output path under it, with the hero folder taken as the set's (as
    for a hero-named file today) and its folder's other files renamed alike; duplicates are short names shared in one
    folder."""
    generated = [r for r in rows if not r["hand_made"] and r.get("short")]
    by_folder = collections.defaultdict(list)
    for row in generated:
        by_folder[row["rel"].rpartition("/")[0]].append(row)
    view, duplicates = [], {}
    for folder, items in sorted(by_folder.items()):
        names = collections.Counter(r["short"].casefold() for r in items)
        for shared, count in names.items():
            if count > 1:
                rels = [x["rel"] for x in items if x["short"].casefold() == shared]
                duplicates[f"{folder}/{next(x['short'] for x in items if x['short'].casefold() == shared)}"] = rels
        neighbours = [f"{r['short']}.json" for r in items]
        hero = parse_workflow_name(pathlib.PurePosixPath(items[0]["rel"]).stem, engines()).hero
        parts = folder.split("/")
        stem_folder = "/".join(parts[1:] if parts and parts[0].casefold() == hero.casefold() else parts)
        for row in items:
            workflow = json.loads((root / row["rel"]).read_text(encoding="utf-8"))
            values = (top(workflow, PREFIX) or [{}])[0].get("widgets_values") or []
            if values:
                fresh, _ = converted_prefix(values, str(values[4]) if len(values) > 4 else "")
            else:  # a text-only workflow without a prefix node: the default node, as in audit()
                fresh = [v2_workflows.DEFAULT_LAYOUT, v2_workflows.DEFAULT_TEMPLATE, "Unknown", "", "", "", "", "", "",
                         ""]
            source = f"{stem_folder}/{row['short']}.json"
            derived = after_module.derive_workflow(source, neighbours, after_module.ENGINE_WORDS)
            short_path, _ = resolve(after_module, [*fresh[:5], derived.stage, derived.label, "", "", derived.variant],
                                    photo=character_photo(photo, row["character_field"]), source=source,
                                    prompt=model_prompt(workflow), workspace=workspace)
            file_short = (short_path or "").rsplit("/", 1)[-1]
            # The node writes <character>_<Engine>_<stage word>_<label>_<image id>: only the stage word is the label's.
            label_words = [w for w in file_short.split("_")[1:] if not w.isdigit() and w.casefold() not in engines()]
            added = [w for w in label_words if w not in row["short"].split("_")]
            view.append({"rel": row["rel"], "short": row["short"], "after": row["after"], "short_after": short_path,
                         "rules": [*row.get("short_rules", []),
                                   *(f"+{w}: last stage word" for w in added)],
                         "shape": "/".join(p if STAGE_CODE.match(p) else "<x>" for p in stem_folder.split("/")
                                           if p and p.casefold() not in after_module.ENGINE_WORDS)})
    outputs = collections.defaultdict(list)
    for item in view:  # hero twins resolve alike on the one sample input; each runs on its own hero's input
        outputs[(item["rel"].split("/", 1)[0].casefold(), item["short_after"])].append(item["rel"])
    return {"rows": view, "duplicates": duplicates,
            "collisions": {path: rels for (_hero, path), rels in outputs.items() if len(rels) > 1},
            "changed_paths": sum(r["after"] != r["short_after"] for r in view)}


def markdown(report):
    rows = report["rows"]
    diff = [r for r in rows if r["before"] != r["after"]]
    left_out = [r for r in rows if any("left out" in n for n in r["after_notes"])]
    mismatch = [r for r in rows if any(n.startswith("The model runs") for n in r["after_notes"])]
    not_derivable = [r for r in rows if r.get("derives")]
    renames = [r for r in rows if r.get("rename")]
    dropped = [r for r in rows if r.get("dropped_folders")]
    at30 = report["at30"]
    lines = [f"# Prefix audit: {report['workspace']}", "",
             f"Read-only. Workflows: `{report['workflows_root']}`. Sample input: `{report['photo']}`. "
             f"Before: the installed node `{report['before_node']}` with the saved fields; after: the repository's "
             "rule with blank fields, the path stamp, the model's engine and the workspace name.", "",
             "| Count | What |", "| --- | --- |",
             f"| {len(rows)} | workflows resolved ({sum(r['hand_made'] for r in rows)} hand-made) |",
             *[f"| {n} | skipped: {why} |" for why, n in sorted(report["skipped"].items())],
             f"| {len(diff)} | before and after differ |",
             f"| {sum(bool(r.get('character_field')) for r in rows)} | run on a named hero's input (the saved character "
             "field, or a generated workflow's own hero; blank after: the input names the character) |",
             f"| {sum(r['before'] is None for r in rows)} | before fails (for example blank fields) |",
             f"| {len(left_out)} | after: a value left out of the path |",
             f"| {len(mismatch)} | after: engine mismatch (model against name or folder) |",
             f"| {len(not_derivable)} | after: not derivable from the path |",
             f"| {len(report['shared_output_folders'])} | output folders shared by more than one workflow (SC13-D15) |",
             f"| {report['hero_twin_folders']} | output folders shared only by one workflow in several hero folders "
             "(kept apart by the input's character) |",
             f"| {len(renames)} | hand-made rename proposals ({len(report['rename_duplicates'])} duplicate names) |",
             *[f"| {n} | hand-made: {what} |" for what, n in report["hand_made_counts"].items()],
             f"| {len(at30['rows'])} | AT30 short names ({at30['changed_paths']} output paths change, "
             f"{len(at30['duplicates'])} duplicates, {len(at30.get('collisions', {}))} output collisions) |", ""]

    def section(title, items, show):
        lines.extend([f"## {title} ({len(items)})", ""])
        for item in items:
            lines.extend(show(item))
        lines.append("")

    section("Before and after differ", diff, lambda r: [f"- `{r['rel']}`", f"  - before: `{r['before']}`"
                                                        + (f" ({'; '.join(r['before_notes'])})" if r["before"] is None
                                                           else ""), f"  - after: `{r['after']}`"])
    section("A value left out of the path", left_out,
            lambda r: [f"- `{r['rel']}`: " + "; ".join(n for n in r["after_notes"] if "left out" in n)])
    section("Engine mismatch", mismatch,
            lambda r: [f"- `{r['rel']}`: " + "; ".join(n for n in r["after_notes"] if n.startswith("The model runs"))])
    section("Not derivable from the path", not_derivable, lambda r: [f"- `{r['rel']}`: " + "; ".join(r["derives"])])
    section("Output folders shared (SC13-D15)", list(report["shared_output_folders"].items()),
            lambda kv: [f"- `{kv[0]}`", *[f"  - `{rel}`" for rel in kv[1]]])
    section("Hand-made rename proposals (SC13-D16)", renames,
            lambda r: [f"- `{r['rel']}` -> `{r['rename']}.json` ({'; '.join(r['rename_reasons'])})"])
    section("Hand-made duplicate names after renaming", list(report["rename_duplicates"].items()),
            lambda kv: [f"- `{kv[0]}`", *[f"  - `{rel}`" for rel in kv[1]]])
    section("Old SaveImage folders the new path drops", dropped,
            lambda r: [f"- `{r['rel']}`: {', '.join(r['dropped_folders'])} (was `{r['old_save_prefix']}`)"])
    section("AT30 short names: output path changes", [r for r in at30["rows"] if r["after"] != r["short_after"]],
            lambda r: [f"- `{r['rel']}` -> `{r['short']}`", f"  - now: `{r['after']}`",
                       f"  - short: `{r['short_after']}`"])
    section("AT30 short-name duplicates", list(at30["duplicates"].items()),
            lambda kv: [f"- `{kv[0]}`", *[f"  - `{rel}`" for rel in kv[1]]])
    section("AT30 short names: output collisions", list(at30.get("collisions", {}).items()),
            lambda kv: [f"- `{kv[0]}`", *[f"  - `{rel}`" for rel in kv[1]]])
    lines.extend(at30_shapes(at30["rows"]))
    lines.append(f"AT30: every short name is in the JSON report ({len(at30['rows'])} rows).")
    return "\n".join(lines) + "\n"


def at30_shapes(rows, per_shape=4):
    """The AT30 view by folder shape (coded folders kept, others shown as <x>): a few workflows of each, the first of
    each subfolder first, with the file name today and short, so uneven folders (2_Studies, 3_Layers) can be judged."""
    by_shape = collections.defaultdict(list)
    for row in rows:
        by_shape[row.get("shape", "")].append(row)
    lines = [f"## AT30 short names by folder shape ({len(by_shape)})", "",
             "| Shape | Workflows | Workflow | File now | File short |", "| --- | --- | --- | --- | --- |"]
    for shape, items in sorted(by_shape.items()):
        firsts = {}
        for row in items:
            folders = row["rel"].split("/")[:-1]
            firsts.setdefault("/".join(p for p in folders if p.casefold() not in engines()), row)
        picked = list({row["rel"]: row for row in [*firsts.values(), *items]}.values())[:per_shape]
        for row in picked:
            lines.append(f"| `{shape}` | {len(items)} | `{row['rel']}` | `{row['after'].rsplit('/', 1)[-1]}` | "
                         f"`{row['short_after'].rsplit('/', 1)[-1]}` |")
    return [*lines, ""]


def at30_rules(report):
    """The AT30 deeper audit (art open topics AT30): every generated workflow, grouped by series (its first stage-coded
    folder), with its full directory, today's file name, the short name, the output file name under it and each rule
    that dropped (-) or added (+) a word, so a mis-stated rule or a poorly named art folder shows where it bites."""
    rows = report["at30"]["rows"]
    by_series = collections.defaultdict(list)
    for row in rows:
        folders = row["rel"].split("/")[:-1]
        by_series[next((p for p in folders if STAGE_CODE.match(p)), "(no stage folder)")].append(row)
    lines = [f"# AT30 deeper audit: {report['workspace']}", "",
             "Read-only. Each generated workflow's full directory, its file name today, the AT30 short name and the "
             "output file name the prefix node would write under it. Rules: `-word` dropped, `+word` added, with why. "
             "Hero and engine words always drop (the path, the input and the model supply them); a leading word drops "
             "when a folder above the workflow's own folder shows it; the label adds the last stage word when the "
             "short name lacks it. The output file name also always carries the input's character, the model's "
             "engine and the image id.", "",
             "| Series | Workflows | Changed output paths |", "| --- | --- | --- |",
             *[f"| `{series}` | {len(items)} | {sum(r['after'] != r['short_after'] for r in items)} |"
               for series, items in sorted(by_series.items())], ""]
    for series, items in sorted(by_series.items()):
        lines.extend([f"## {series} ({len(items)})", "", "| Directory | File now | Short | Output file | Rules |",
                      "| --- | --- | --- | --- | --- |"])
        for row in sorted(items, key=lambda r: r["rel"]):
            folder, _, file = row["rel"].rpartition("/")
            lines.append(f"| `{folder}` | `{file[:-len('.json')]}` | `{row['short']}` | "
                         f"`{(row['short_after'] or '').rsplit('/', 1)[-1]}` | {'; '.join(row['rules'])} |")
        lines.append("")
    return "\n".join(lines)


def compare(report, previous):
    """Workflows whose after path changed since a previous report (before regeneration and after)."""
    old = {r["rel"]: r["after"] for r in previous["rows"]}
    return [{"rel": r["rel"], "was": old[r["rel"]], "now": r["after"]} for r in report["rows"]
            if r["rel"] in old and old[r["rel"]] != r["after"]]


def added_and_removed(report, previous):
    """(removed, added) since a previous report: a renamed or merged workflow is one of each, so compare() alone would
    miss it. A removed workflow names the new ones that now write its old path ("taken_by")."""
    old = {r["rel"]: r["after"] for r in previous["rows"]}
    now = {r["rel"]: r["after"] for r in report["rows"]}
    added = [{"rel": rel, "now": after} for rel, after in now.items() if rel not in old]
    removed = [{"rel": rel, "was": after, "taken_by": sorted(a["rel"] for a in added if a["now"] == after)}
               for rel, after in old.items() if rel not in now]
    return removed, added


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-w", "--workspace", required=True, help='workspace name in workflows/workspaces.json')
    parser.add_argument("--photo", default=PHOTO, help="the sample input path every workflow resolves")
    parser.add_argument("--before-node", help="node package folder for the before side (default: the install's)")
    parser.add_argument("--compare", help="a previous JSON report: list the after paths that changed since, and the "
                                          "workflows removed (or renamed) and added since")
    parser.add_argument("--out", default=str(OUT), help="report folder (default tmp/prefix-audit)")
    args = parser.parse_args(argv)
    import comfy_workflows  # the workspace's install paths (deferred: it loads the whole deploy tool)
    cfg = comfy_workflows.load_cfg()
    if args.workspace not in cfg["workspaces"]:
        sys.exit(f"Unknown workspace {args.workspace!r}.")
    workflows_root = comfy_workflows.install_dir(cfg, args.workspace)
    custom = comfy_workflows.comfy_dir(cfg, args.workspace) / "custom_nodes"
    before_node = pathlib.Path(args.before_node or custom / comfy_workflows.NODE_PACKAGE)
    if not workflows_root.is_dir() or not (before_node / "naming.py").is_file():
        sys.exit(f"Needs {workflows_root} and {before_node / 'naming.py'}.")
    report = audit(workflows_root, args.workspace, load_naming(before_node, "prefix_audit_before"),
                   load_naming(REPO_NODE, "prefix_audit_after"), args.photo)
    if args.compare:
        previous = json.loads(pathlib.Path(args.compare).read_text(encoding="utf-8"))
        report["changed_since"] = compare(report, previous)
        report["removed_since"], report["added_since"] = added_and_removed(report, previous)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{args.workspace.lower().replace(' ', '-')}-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    (out / f"{stem}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    text = markdown(report)
    if args.compare:
        text += f"\n## Changed since {args.compare} ({len(report['changed_since'])})\n\n" + "".join(
            f"- `{c['rel']}`\n  - was: `{c['was']}`\n  - now: `{c['now']}`\n" for c in report["changed_since"])
        text += f"\n## Removed or renamed since ({len(report['removed_since'])})\n\n" + "".join(
            f"- `{c['rel']}`\n  - was: `{c['was']}`\n"
            + "".join(f"  - same path now from: `{t}`\n" for t in c["taken_by"]) for c in report["removed_since"])
        text += f"\n## New since ({len(report['added_since'])})\n\n" + "".join(
            f"- `{c['rel']}`\n  - now: `{c['now']}`\n" for c in report["added_since"])
    (out / f"{stem}.md").write_text(text, encoding="utf-8")
    (out / f"{stem}-at30.md").write_text(at30_rules(report) + "\n", encoding="utf-8")
    print(text.split("\n## ")[0].rstrip())
    print(f"\nReport: {out / stem}.md (and .json, and the AT30 deeper audit {stem}-at30.md)")


if __name__ == "__main__":
    main()
