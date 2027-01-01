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

import pathlib
import uuid

import comfy_workflows as cw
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


def make(cfg: dict, args, bare_heroes: set, root: pathlib.Path = V3_ROOT) -> dict:
    """Create or refresh the V3 workflows within the make filters; an existing one keeps its input image. Returns the
    tally. Two prompts reaching one path is an error (short names must stay unique per folder)."""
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
    seen, tally = {}, {"created": 0, "updated": 0, "unchanged": 0, "missing": 0}
    for item in chosen:
        target = target_path(item, root)
        key = target.as_posix().casefold()
        if key in seen:
            raise ValueError(f"{item['name']} and {seen[key]} both map to {target.relative_to(root).as_posix()}")
        seen[key] = item["name"]
        shown = target.relative_to(root).as_posix()
        if not target.exists() and not args.create:
            tally["missing"] += 1
            if args.verbose:
                print(f"  missing  {shown}")
            continue
        wf = build(cfg, item, args, bare_heroes, template)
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
