"""deploy --version V3: the generated V3 workflows (workflows/_v3) into the workspaces, beside their V2 twins.

A V3 workflow is keyed by path, not file name (engine- and version-free short names repeat across folders), so it
goes into the folder its V2 twin uses (comfy_workflows.workspace_subdir: the source folders, under the hero's install
folder unless the workspace is the hero's own), then its V3 engine folders. The workspace's panels tell the versions
apart by the extra.st_version stamp, not the folder (Q-3747a11e71cd-10).

Conservative by default: new files are added and an existing file that differs is reported, never replaced, so a
workflow edited by hand for testing survives. --mode rebuild replaces it keeping its input image; --mode overwrite
replaces it whole; --mode new only adds. Only "v2" workspaces (which carry the ST nodes) take V3 workflows. V2 deploy
and status leave these files alone: their names are not repository names and carry no hero prefix.
"""
from __future__ import annotations

import collections
import datetime
import pathlib
import sys

import comfy_workflows as cw
import source_naming
import v3_workflows

sys.path.append(str(pathlib.Path(__file__).resolve().parent / "sovereign_territories_nodes"))  # appended: never shadows
from workflow_versions import file_version  # noqa: E402  (the stamp read the node server serves to the panels)


def placements(cfg: dict) -> list[dict]:
    """One record per generated V3 workflow a source still defines: its repository file, group, hero, stage, key and
    its path below a workspace's workflows folder, for a multi-hero workspace ("shared") and for the hero's own."""
    out = []
    for item in v3_workflows.items(cfg):
        repo = v3_workflows.target_path(item)
        if not repo.is_file():
            continue
        src = cw.source_of(item["name"])
        below = pathlib.Path(*source_naming.engine_dirs(item["engine"], v3_workflows.V3), repo.name)
        out.append({"item": item, "repo": repo, "key": repo.relative_to(v3_workflows.V3_ROOT).as_posix(),
                    "shared": pathlib.Path(src.install_dir) / below, "own": pathlib.Path(*src.dirs) / below})
    return out


def workspace_path(cfg: dict, ws: str, placement: dict) -> pathlib.Path:
    return placement["own"] if ws in cw.hero_groups() else placement["shared"]


def in_scope(args, placement: dict) -> bool:
    item = placement["item"]
    return ((not args.hero or item["hero"].lower() == args.hero.lower()) and (not args.group or item["group"] == args.group)
            and cw.stage_ok(args, item["stage"], True) and (not args.match or cw.name_matches(args.match, placement["key"])))


def deploy(cfg: dict, args) -> int:
    """Previews or applies; returns the number of changes. Stops when the filters select nothing."""
    chosen = [p for p in placements(cfg) if in_scope(args, p)]
    if not chosen:
        raise SystemExit(f"No generated {v3_workflows.V3} workflow matches the filters (make --version {v3_workflows.V3} builds them).")
    targets = cw.pick_targets(cfg, args, "home")
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    changes = 0
    for ws in targets:
        if not cw.ready_or_skip(cfg, ws, args.root):
            continue
        if not cw.workspace_flag(cfg, ws, "v2"):
            print(f"  SKIP     {ws}: not a \"v2\" workspace (no ST nodes); {v3_workflows.V3} workflows need them")
            continue
        if cw.node_changes(cfg, ws, args.root):
            message = f'{ws}: the ST nodes are not current; run `nodes -w "{ws}" --apply` first.'
            if not args.dry_run:
                raise SystemExit(message)
            print(f"  NOTE     {message}")
        dest = cw.install_dir(cfg, ws, args.root)
        sized, available = cw.workspace_cfg(cfg, ws), cw.input_availability(cfg, ws)
        backups, started = cw.workspace_backup_root(cfg, ws, args.root), False
        tally = collections.Counter()
        for placement in chosen:
            item = placement["item"]
            if not cw.holds(cfg, ws, item["group"], item["hero"], item["stage"]):
                tally["not held here"] += 1
                continue
            target = dest / workspace_path(cfg, ws, placement)
            shown = f"{ws}/{target.relative_to(dest).as_posix()}"
            wf = cw.read_wf(placement["repo"])
            cw.align_size(wf, sized, available)
            if not target.exists():
                if getattr(args, "existing", False):
                    continue
                print(f"  new      {shown}")
                if not args.dry_run:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    cw.write_wf(target, wf)
                tally["new"] += 1
                continue
            current = cw.read_wf(target)
            if args.rebuild:
                cw.keep_input(wf, current)
            if wf == current:
                tally["aligned"] += 1
                continue
            if not (args.rebuild or args.overwrite):
                if not getattr(args, "new_only", False):
                    print(f"  DIFFERS  {shown}  (kept; --mode rebuild replaces it keeping its input)")
                tally["differs (kept)"] += 1
                continue
            print(f"  {'rebuild ' if args.rebuild else 'replace '} {shown}")
            if not args.dry_run:
                if not started:
                    cw.start_backup_run(backups, stamp)
                    started = True
                cw.workspace_backup(cfg, stamp, backups, dest, target)
                cw.write_wf(target, wf)
            tally["updated"] += 1
        print(f"{ws} {v3_workflows.V3}: " + ", ".join(f"{v} {k}" for k, v in tally.items())
              + (" (dry run)" if args.dry_run else ""))
        changes += tally["new"] + tally["updated"]
    return changes


def is_versioned(path: pathlib.Path) -> bool:
    """True for a workspace file stamped with a version other than the baseline. Status leaves these out of its
    duplicate-name check: a V3 short name and its engine copies share a name by design."""
    try:
        version = file_version(path.read_bytes())
    except OSError:
        return False
    return version is not None and version != source_naming.REGISTRY["baseline"]
