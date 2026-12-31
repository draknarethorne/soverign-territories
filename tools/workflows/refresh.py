#!/usr/bin/env python3
"""Coordinate source-driven prompt generation, workflow creation and workspace deployment."""
import argparse
import datetime
import os
import pathlib
import re
import subprocess
import sys
import time
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "workflows"))
import comfy_workflows as cw  # noqa: E402


def source_groups():
    """Groups with prompts, source folders or a base-set composition, so a new set can be refreshed before its first prompt."""
    groups = set(cw.hero_groups().values())
    sets = ROOT / "data" / "art" / "_sets"
    if sets.is_dir():
        groups.update(p.name for p in sets.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))
    groups.update(cw.base_sets.config(ROOT))
    return groups


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", help="hero or source group; omit to refresh all active homes")
    parser.add_argument("--hero")
    parser.add_argument("--group")
    parser.add_argument("--workspace", action="append", help="limit to one or more eligible workspaces")
    parser.add_argument("--stage", help="prompt folder or stage class: studio, scene")
    parser.add_argument("--engine", choices=("all", *cw.ENGINES), default="all",
                        help="all = Qwen, FireRed, MiniMax and every opt-in image engine configured in workspaces.json engines")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="prompt generation writes; later workflow and deployment phases preview",
    )
    parser.add_argument("--root", help="override installs root for isolated tests")
    args = parser.parse_args(argv)
    if args.target and (args.hero or args.group):
        parser.error("use either the optional target or --hero/--group, not both")
    if args.hero and args.group:
        parser.error("--hero and --group are mutually exclusive")
    if args.target:
        groups = source_groups()
        heroes = cw.hero_groups()
        if args.target.casefold() in {group.casefold() for group in groups}:
            args.group = next(group for group in groups if group.casefold() == args.target.casefold())
        else:
            hero = next((name for name in heroes if name.casefold() == args.target.casefold()), None)
            if hero is None:
                parser.error(f"unknown hero or group: {args.target}")
            args.hero = hero
    elif args.hero:
        hero = next((name for name in cw.hero_groups() if name.casefold() == args.hero.casefold()), None)
        if hero is None:
            parser.error(f"unknown hero: {args.hero}")
        args.hero = hero
    elif args.group:
        group = next((value for value in source_groups()
                      if value.casefold() == args.group.casefold()), None)
        if group is None:
            parser.error(f"unknown group: {args.group}")
        args.group = group
    if args.engine == "minimax" and args.stage and args.stage not in ("scene", "video"):
        parser.error("MiniMax refresh requires --stage scene or video when a stage is specified")
    if args.engine in cw.IMAGE_ENGINES and args.stage == "video":
        parser.error("image engines do not generate video workflows")
    return args


def opt_in_engines(cfg):
    """Configured image engines beyond the standard engine and FireRed (engines.<engine> in workspaces.json); make builds only what they opt into."""
    return tuple(e for e in cw.IMAGE_ENGINES if e not in (cw.STANDARD, "firered") and e in cfg.get("engines", {}))


def engine_groups(cfg, engines):
    """(engine, source group) pairs that have generated repository workflows, so opt-in engines deploy only where they exist."""
    if not engines:
        return set()
    return {(cw.engine_of(name), group) for name, (group, *_rest) in cw.repo_files(cfg).items()
            if cw.engine_of(name) in engines}


def target_workspaces(cfg, args):
    heroes = cw.hero_groups()
    selected = [(hero, group) for hero, group in heroes.items()
                if (not args.hero or hero == args.hero) and (not args.group or group == args.group)]
    if not selected and args.group:
        # A new set or hero has sources but no prompts yet; its heroes come from the source scan.
        new = {name.hero: name.group for name in cw.source_naming.scan(cw.SOURCES).values() if name.group == args.group}
        selected = sorted(new.items())
    if not selected:
        raise ValueError("no source heroes matched the selected target")
    probe_args = types.SimpleNamespace(stage=args.stage)
    route = cw.route_stage(probe_args)
    groups = sorted({group for _hero, group in selected})
    missing_home = cw.groups_without_home(cfg, args.hero, args.group, route)
    if missing_home:
        raise ValueError("no home is configured for source groups: " + ", ".join(missing_home))

    by_workspace = {}
    skipped = set()
    for hero, group in selected:
        if args.workspace:
            workspaces = args.workspace
            for ws in workspaces:
                if not cw.holds(cfg, ws, group, hero, route):
                    raise ValueError(f"{ws} is neither home for nor configured to accept {group}/{hero}")
        else:
            workspaces = cw.home_workspaces(cfg, group, hero, route)
        for ws in workspaces:
            info = cfg["workspaces"].get(ws)
            if not info or info.get("status") != "active":
                skipped.add((group, ws, "not active"))
                continue
            ready, reason = cw.workspace_ready(cfg, ws, args.root)
            if not ready:
                if args.workspace:
                    raise ValueError(f"active workspace {ws} is unavailable: {reason}")
                skipped.add((group, ws, reason))
                continue
            by_workspace.setdefault(ws, set()).add(group)
    for group, ws, reason in sorted(skipped):
        print(f"skip {group}: {ws} ({reason})")
    if not by_workspace:
        if args.workspace:
            raise ValueError("no active eligible workspace matched the selected target")
        print("No selected source has an active installed home; prompts and repository workflows can still be refreshed.")
    return by_workspace, groups


def deploy_scopes(cfg, args, by_workspace):
    """(workspace, group, hero) deploy targets. A workspace that is home to only some heroes of a group, such as a sister's own
    workspace, is deployed hero by hero, because deploy refuses a whole group the workspace does not hold."""
    route = cw.route_stage(types.SimpleNamespace(stage=args.stage))
    heroes = cw.hero_groups()
    scopes = []
    for ws, ws_groups in sorted(by_workspace.items()):
        for group in sorted(ws_groups):
            members = sorted(hero for hero, g in heroes.items() if g == group)
            held = [hero for hero in members if cw.holds(cfg, ws, group, hero, route)]
            if args.hero or held == members:
                scopes.append((ws, group, args.hero))
            else:
                scopes.extend((ws, group, hero) for hero in held)
    return scopes


def matches_scope(name, args, groups=None):
    hero = cw.hero_of(name)
    group = cw.hero_groups().get(hero)
    if args.hero and (not hero or hero.casefold() != args.hero.casefold()):
        return False
    if args.group and group != args.group:
        return False
    if groups and group not in groups:
        return False
    if args.engine != "all" and cw.engine_of(name) != args.engine:
        return False
    return cw.stage_ok(types.SimpleNamespace(stage=args.stage, engine=None), name)


def preflight_duplicates(cfg, args, by_workspace, groups):
    issues = []
    for name, paths in cw.repo_duplicate_paths().items():
        if matches_scope(name, args, groups):
            issues.append("repository generated basename collision " + name + ": "
                          + ", ".join(path.relative_to(cw.WF).as_posix() for path in paths))
    for ws in by_workspace:
        for name, paths in cw.install_duplicate_paths(cfg, ws, args.root).items():
            if matches_scope(name, args, groups):
                root = cw.install_dir(cfg, ws, args.root)
                issues.append(f"{ws} has duplicate generated basename {name}: "
                              + ", ".join(path.relative_to(root).as_posix() for path in paths))
    if issues:
        raise ValueError("resolve generated-role duplicates before refresh:\n  " + "\n  ".join(issues))


def run_phase(run_id, label, command, sink=None):
    """Run one phase; with a sink list, capture its output (still echoed) and append it to the sink."""
    print(f"== [{run_id}] {label}")
    started = time.perf_counter()
    try:
        if sink is None:
            result = subprocess.run(command, cwd=ROOT, check=False)
        else:
            sys.stdout.flush()
            result = subprocess.run(command, cwd=ROOT, check=False, stdout=subprocess.PIPE,
                                    env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            text = (getattr(result, "stdout", None) or b"").decode("utf-8", "replace")
            print(text, end="")
            sink.append(text)
        code = result.returncode
    except OSError as error:
        print(f"ERROR: could not start phase: {error}")
        code = 127
    elapsed = max(0.0, time.perf_counter() - started)
    print(f"phase {label}: exit={code}, elapsed={elapsed:.3f}s")
    return code


def deploy_changed(output):
    """False only when deploy reported it wrote nothing; an unknown report counts as changed so the post-check still runs."""
    found = re.search(r"^deploy changes: (\d+)\s*$", output or "", re.M)
    return found is None or int(found.group(1)) > 0


def prompt_args(args, group=None, hero=None):
    result = []
    if hero:
        result.extend(("--slug", hero))
    if group:
        result.extend(("--group", group))
    if args.stage:
        result.extend(("--stage", args.stage))
    if args.dry_run:
        result.append("--dry-run")
    return result


def workflow_args(args, group=None, hero=None):
    result = []
    if hero:
        result.extend(("--hero", hero))
    if group:
        result.extend(("--group", group))
    if args.stage:
        result.extend(("--stage", args.stage))
    return result


def main(argv=None):
    args = parse_args(argv)
    cfg = cw.load_cfg()
    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    started = time.perf_counter()
    print(f"refresh run: {run_id}; engine={args.engine}; mode={'preview' if args.dry_run else 'apply'}")
    try:
        by_workspace, groups = target_workspaces(cfg, args)
        preflight_duplicates(cfg, args, by_workspace, groups)
    except ValueError as error:
        print(f"preflight failed: {error}")
        return 2
    print(f"preflight: {len(groups)} source group(s), {len(by_workspace)} active installed workspace(s)")

    generator_groups = groups if args.workspace and not (args.hero or args.group) else None
    scopes = [(group, None) for group in generator_groups] if generator_groups else [(args.group, args.hero)]
    prompt_script = ROOT / "tools" / "generators" / "generate_prompts.py"
    for group, hero in scopes:
        command = [sys.executable, str(prompt_script), *prompt_args(args, group, hero)]
        if args.engine in cw.IMAGE_ENGINES:
            command.append("--art-only")
        elif args.engine == "minimax":
            command.append("--video-only")
            command.extend(("--stage", args.stage or "video"))
        if run_phase(run_id, f"prompts {group or hero or 'all'}", command):
            print("refresh stopped after prompt failure; no workflow or workspace phase was run.")
            return 1

    extra = () if args.stage == "video" else opt_in_engines(cfg)
    if args.engine == "all":
        workflow_engines = ("minimax",) if args.stage == "video" else (
            ("both", *extra) if args.stage and args.stage not in ("scene",) else ("both", *extra, "minimax")
        )
    else:
        workflow_engines = (args.engine,)
    make_script = ROOT / "tools" / "workflows" / "comfy_workflows.py"
    for group, hero in scopes:
        for engine in workflow_engines:
            command = [sys.executable, str(make_script), "make", "--create", "--prune", "--engine", engine]
            command.extend(workflow_args(args, group, hero))
            if args.root:
                command.extend(("--root", args.root))
            command.append("--dry-run" if args.dry_run else "--apply")
            if run_phase(run_id, f"make {engine} {group or hero or 'all'}", command):
                print("refresh stopped after workflow-generation failure; no workspace phase was run.")
                return 1

    if args.engine == "all":
        engine_filters = ("minimax",) if args.stage == "video" else (
            (cw.STANDARD, "firered", *extra) if args.stage and args.stage not in ("scene",) else (cw.STANDARD, "firered", *extra, "minimax")
        )
    else:
        engine_filters = (args.engine,)
    present = engine_groups(cfg, {e for e in engine_filters if e in extra})

    def deploys(group, engine):
        return engine not in extra or (engine, group) in present

    scopes = deploy_scopes(cfg, args, by_workspace)
    changed = set()
    for ws, group, hero in scopes:
        for engine in engine_filters:
            if not deploys(group, engine):
                continue
            command = [sys.executable, str(make_script), "deploy",
                       "--workspace", ws, "--group", group, "--engine", engine]
            if hero:
                command.extend(("--hero", hero))
            if args.stage:
                command.extend(("--stage", args.stage))
            if args.root:
                command.extend(("--root", args.root))
            command.append("--dry-run" if args.dry_run else "--apply")
            output = []
            if run_phase(run_id, f"deploy {ws}/{hero or group} {engine}", command, sink=output):
                print("refresh stopped after workspace-deployment failure; inspect prior phases and rerun after resolving it.")
                return 1
            if deploy_changed("".join(output)):
                changed.add((ws, group, hero, engine))

    if not args.dry_run:
        for ws, group, hero in scopes:
            for engine in engine_filters:
                if not deploys(group, engine):
                    continue
                if (ws, group, hero, engine) not in changed:
                    print(f"check {ws}/{hero or group} {engine}: skipped (deploy changed nothing)")
                    continue
                command = [sys.executable, str(make_script), "status", "--check",
                           "--workspace", ws, "--group", group, "--engine", engine]
                if hero:
                    command.extend(("--hero", hero))
                if args.stage:
                    command.extend(("--stage", args.stage))
                if args.root:
                    command.extend(("--root", args.root))
                if run_phase(run_id, f"check {ws}/{hero or group} {engine}", command):
                    print("refresh completed with a failed post-check.")
                    return 1
    else:
        print("post-check skipped: preview mode does not change workspace state.")

    elapsed = max(0.0, time.perf_counter() - started)
    print(f"refresh complete: {len(scopes)} workspace/group scope(s), elapsed={elapsed:.3f}s"
          + (" (dry run; no writes)" if args.dry_run else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
