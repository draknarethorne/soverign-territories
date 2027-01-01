"""The V3 generator path (PV5, Phase 1a; docs/design/workflow-template-versions.md).

`make --version V3` writes a V3 workflow for every prompt the V3 standard engine (the `versions` record: Qwen21) builds,
by the same rules deploy and ST Upgrade use, so a generated V3 graph equals what those tools make of it:

1. the prompt's standard workflow from its master (comfy_workflows.created_workflow),
2. converted to V2 as deploy converts it (comfy_workflows.as_format),
3. upgraded to V3 by the shared rule (v2_workflows.to_version: ST Prompt and ST Adaptations, stamped V3),
4. laid out as its V3 template and stamped with its art set (extra.st_set).

Generated names are engine- and version-free AT30 short names (user, December 31; prefix_audit.short_name), so the
repository keys V3 workflows by path: workflows/_v3/<set>/<Hero>/<source folders>/<engine folders>/<short>.json, the
same folders below the hero that the workspace uses. The V3 standard engine sits in the main folder and any other
engine in its own (source_naming.engine_dirs). V2 workflows and their repository folders are untouched.
"""
from __future__ import annotations

import copy
import json
import pathlib
import uuid

import comfy_workflows as cw
import prompt_link
import source_naming
import v2_workflows
from prefix_audit import short_name
from workflow_stamps import SET_KEY

V3 = "V3"
V3_ROOT = cw.WF / "_v3"


def v3_standard(cfg: dict) -> str:
    return cfg["versions"][V3]["standard"]


def template_path(cfg: dict, engine: str) -> pathlib.Path:
    """The engine's V3 template: its V2 stage template's `_V3` twin."""
    master = pathlib.Path(cfg["engines"][engine]["template"])
    return cw.ROOT / master.with_name(f"{master.stem}_V3.json")


def items(cfg: dict) -> list[dict]:
    """The prompt items the V3 standard engine builds (its engine phases and heroes)."""
    engine = v3_standard(cfg)
    out = []
    for item in cw.prompt_index(cfg, engine):
        if cw.engine_phase_ok(cfg, engine, item["stage"], item["hero"]):
            item["engine"] = engine
            out.append(item)
    return out


def relative_path(item: dict) -> pathlib.Path:
    """<source folders>/<engine folders>/<short name>.json below the hero."""
    src = cw.source_of(item["name"])
    if src is None:
        raise ValueError(f"{item['name']}: no source")
    short = short_name(pathlib.Path(*src.dirs, f"{item['name']}.json"))
    if not short:
        raise ValueError(f"{item['name']}: no short name")
    return pathlib.Path(*src.dirs, *source_naming.engine_dirs(item["engine"], V3), f"{short}.json")


def target_path(item: dict, root: pathlib.Path = V3_ROOT) -> pathlib.Path:
    return root / item["group"] / item["hero"] / relative_path(item)


def set_of(item: dict) -> str:
    import build_slot_choices  # tools/prompts, on the path through v3_upgrade

    return build_slot_choices.set_key(pathlib.Path(item["source"]))


class Poses:
    """The published Pose choices and how often each set's cards use them (build_slot_choices), for the collapse."""

    def __init__(self):
        import build_slot_choices
        from slot_registry import Registry

        self.registry = Registry.from_file(build_slot_choices.REGISTRY)
        self.choices, by_path = build_slot_choices.pose_choices()
        self.uses, _ = build_slot_choices.set_pose_uses(by_path)
        self.order = {c["id"]: n for n, c in enumerate(self.choices)}
        # The negative-prompt line a pose writes, as the generator renders it (Q-3747a11e71cd-12).
        self.negative = {c["id"]: ", ".join(c["negatives"]) + "," for c in self.choices if c.get("negatives")}

    def lines_of(self, text: str) -> dict[str, str]:
        from slot_text import slots_in

        found, _ = slots_in(text, self.registry)
        return {f.line: f.value.strip() for f in found if f.slot == "pose"}

    def masked(self, text: str) -> str:
        """The prompt with its pose line values blanked: prompts equal here differ only by pose."""
        from slot_text import slots_in

        found, _ = slots_in(text, self.registry)
        for f in sorted((f for f in found if f.slot == "pose"), key=lambda f: -f.start):
            text = text[:f.start] + text[f.end:]
        return text

    def choice(self, lines: dict[str, str]) -> str | None:
        """The published choice whose lines are exactly these, or None."""
        return next((c["id"] for c in self.choices
                     if {k: v.strip() for k, v in c["lines"].items()} == lines), None)


def _common_words(stems: list[str]) -> str:
    parts = [s.split("_") for s in stems]
    common = []
    for words in zip(*parts):
        if len(set(words)) > 1:
            break
        common.append(words[0])
    return "_".join(common)


def _common_prefix(prefixes: list[str]) -> str:
    """The copies' shared output folders and name words (.../pose/qwen21/Female_Qwen21_Edit_Pose)."""
    dirs = [p.rsplit("/", 1)[0] if "/" in p else "" for p in prefixes]
    shared = [d.split("/") for d in dirs]
    common = []
    for parts in zip(*shared):
        if len(set(parts)) > 1:
            break
        common.append(parts[0])
    name = _common_words([p.rsplit("/", 1)[-1] for p in prefixes])
    return "/".join([*common, name])


def collapse_poses(planned: list[tuple[dict, pathlib.Path, dict]], root: pathlib.Path, poses: Poses):
    """Phase 1a pose slice: workflows in one folder whose prompts differ only by their pose lines, each a published
    Pose choice, become one workflow named by their common words (pose/Pose_Relaxed_Front.json and its siblings become
    pose/Pose.json). The rest of the graph must be equal; the negative may differ only in its first line when that is
    the pose's own negative line, which ST Adaptations swaps with the pose (Q-3747a11e71cd-12). Its prompt holds the pose the set's cards use most (ties:
    catalogue order); ST Adaptations offers the rest. Returns the new plan, notes on what it collapsed or kept, and the copies' paths (retired)."""
    groups: dict[tuple, list[int]] = {}
    for n, (_, target, wf) in enumerate(planned):
        texts = prompt_link.prompt_texts(wf)
        if not texts:
            continue
        rest = copy.deepcopy(wf)
        rest.pop("id", None)
        values = prompt_link.prompt_nodes(rest)["text"]["widgets_values"]
        values[0] = poses.masked(texts[0])
        line = poses.negative.get(poses.choice(poses.lines_of(texts[0])))
        first, _, below = texts[1].partition("\n")
        if line and first.strip() == line:
            values[1] = below
        cw.set_prefix(rest, "")  # the save node's fallback prefix names the copy; the prefix node's link wins
        cw.set_input(rest, "")  # each prompt's own sample image; an existing file keeps its input anyway
        groups.setdefault((target.parent, json.dumps(rest, sort_keys=True)), []).append(n)
    taken = {target for _, target, _ in planned}
    drop, add, notes, retired = set(), [], [], []
    for members in groups.values():
        if len(members) < 2:
            continue
        names = [planned[n][1].stem for n in members]
        ids = [poses.choice(poses.lines_of(prompt_link.prompt_texts(planned[n][2])[0])) for n in members]
        if None in ids:
            notes.append(f"kept {', '.join(names)}: a pose is not a published choice")
            continue
        common = _common_words(names)
        target = planned[members[0]][1].parent / f"{common}.json"
        if not common or target in taken:
            notes.append(f"kept {', '.join(names)}: no free common name")
            continue
        item = planned[members[0]][0]
        uses = poses.uses.get(set_of(item), {})
        best = max(range(len(members)), key=lambda k: (uses.get(ids[k], 0), -poses.order[ids[k]]))
        item, _, wf = planned[members[best]]
        wf = copy.deepcopy(wf)
        rel = target.relative_to(root).as_posix()
        wf["id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sovereign-v3/{rel}"))
        cw.set_prefix(wf, _common_prefix([cw.save_node(planned[n][2])["widgets_values"][0] for n in members]))
        drop.update(members)
        taken.add(target)
        add.append((item, target, wf))
        retired.extend(planned[n][1] for n in members)
        notes.append(f"collapsed {len(members)} into {rel} (default pose {ids[best]}; also {', '.join(sorted(i for i in ids if i != ids[best]))})")
    return [p for n, p in enumerate(planned) if n not in drop] + add, notes, retired


def build(cfg: dict, item: dict, args, bare_heroes: set, template: dict) -> dict:
    wf = cw.created_workflow(cfg, item, args, bare_heroes)
    wf, _ = cw.as_format(wf, True, item["hero"])
    if not v2_workflows.is_v2(wf):
        raise ValueError(f"{item['name']}: not convertible to V2")
    wf, _, _ = v2_workflows.to_version(wf, V3)
    v2_workflows.apply_layout(wf, template)
    wf["extra"][SET_KEY] = set_of(item)
    rel = pathlib.PurePosixPath(item["group"], item["hero"], *relative_path(item).parts)
    wf["id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sovereign-v3/{rel}"))  # one stable id per path
    return wf


def make(cfg: dict, args, bare_heroes: set, root: pathlib.Path = V3_ROOT, poses: Poses | None = None) -> dict:
    """Create or refresh the V3 workflows within the make filters, collapsing pose copies (collapse_poses); an
    existing one keeps its input image. Returns the tally. Two prompts reaching one path is an error (short names must
    stay unique per folder)."""
    engine = v3_standard(cfg)
    template = cw.read_wf(template_path(cfg, engine))
    chosen = items(cfg)
    if args.group:
        chosen = [i for i in chosen if i["group"] == args.group]
    if args.hero:
        chosen = [i for i in chosen if i["hero"].lower() == args.hero.lower()]
    if args.stage:
        chosen = [i for i in chosen if cw.stage_ok(args, i["stage"], True)]
    if args.match:
        chosen = [i for i in chosen if cw.name_matches(args.match, i["stem"])]
    seen, planned = {}, []
    for item in chosen:
        target = target_path(item, root)
        key = target.as_posix().casefold()
        if key in seen:
            raise ValueError(f"{item['name']} and {seen[key]} both map to {target.relative_to(root).as_posix()}")
        seen[key] = item["name"]
        planned.append((item, target, build(cfg, item, args, bare_heroes, template)))
    planned, notes, retired = collapse_poses(planned, root, poses or Poses())
    for note in notes:
        print(f"  {note}")
    tally = {"created": 0, "updated": 0, "unchanged": 0, "missing": 0, "retired": 0}
    for target in retired:
        if target.exists():
            if not args.dry_run:
                target.unlink()
            tally["retired"] += 1
            print(f"  retired  {target.relative_to(root).as_posix()}")
    for item, target, wf in sorted(planned, key=lambda p: p[1].as_posix()):
        shown = target.relative_to(root).as_posix()
        if not target.exists() and not args.create:
            tally["missing"] += 1
            if args.verbose:
                print(f"  missing  {shown}")
            continue
        if target.exists():
            current = cw.read_wf(target)
            if not args.input:
                cw.keep_input(wf, current)
            if wf == current:
                tally["unchanged"] += 1
                continue
            state = "updated"
        else:
            state = "created"
        if not args.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            cw.write_wf(target, wf)
        tally[state] += 1
        print(f"  {state:8} {shown}  ({item['name']})")
    print(f"make {V3}: " + ", ".join(f"{v} {k}" for k, v in tally.items()) + (" (dry run)" if args.dry_run else ""))
    if tally["missing"] and not args.create:
        print("      (use --create to build the missing workflows)")
    return tally


def repo_workflows(root: pathlib.Path = V3_ROOT) -> dict[str, pathlib.Path]:
    """{<set>/<Hero>/<path below the hero>: path} for the generated V3 workflows (keyed by path, not file name)."""
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob("*.json"))} if root.is_dir() else {}
