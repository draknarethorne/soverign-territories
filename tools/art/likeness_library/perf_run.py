"""Comparable likeness timing runs in fresh disposable Universes, plus read-only step and parity reports.

``run`` previews by default: it prints the exact command sequence and checks that
the Universe is new, the intake exists and enough memory is free for the pinned
worker count. ``--apply`` runs the sequence (empty Universe, preview, apply,
receipt check, Gallery check), keeps console logs in ignored ``tmp``, then copies
them without overwriting into the Universe's ``runs\\console-perf`` folder.
Workers are pinned so a low-memory machine stops instead of silently using fewer.

``steps`` and ``compare`` never write. ``compare`` checks library placement and
bytes, report image bytes and retained-set multisets between two runs of the
same input, after replacing each run ID in paths.
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[3]
for _path in (ROOT, ROOT / "tools" / "art", ROOT / "tools" / "workflows"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from tools.workflows import comfy_workflows as cw  # noqa: E402

IMAGES = (".png", ".jpg", ".jpeg", ".webp")
STEP_KEYS = ("product and workflow staging", "viewer finalization and report binding")
LOG_ROOT = ROOT / "tmp" / "likeness-perf"
CONSOLE = "console-perf"
RUN_FLAGS = ("--profile", "lean", "--fresh-source-release", "--trusted-named-intake", "--reconsider-holds",
             "--disposable-no-backup")


def universes_root(cfg=None):
    from tools.art.likeness_library import universe_sandbox

    return universe_sandbox.default_paths(cfg or cw.load_cfg())["universes"]


def runs_folder(root, cfg=None):
    return pathlib.Path(cw.storage_root(cfg or cw.load_cfg(), "reports", root=root)) / "runs"


def plan(name, source, root, *, centering="females-v1", workers=4, profile_apply=False):
    """[(label, argv)] for one comparable run; run IDs equal the Universe name."""
    cache = root / "_likeness" / "general" / "cache.json"
    common = ["--root", str(root), "--cache", str(cache), *RUN_FLAGS, "--run-id", name]
    script = str(ROOT / "tools" / "art" / "likeness_library" / "normal_rebase.py")
    apply = ([sys.executable, "-m", "cProfile", "-o", str(LOG_ROOT / name / "apply.prof"), script]
             if profile_apply else ["cmd", "/c", r"bin\normal-rebase.cmd"])
    return [
        ("universe-apply", ["cmd", "/c", r"bin\universe-sandbox.cmd", "--name", name, "--mode", "empty",
                            "--source-various", str(source), "--centering-reference", centering,
                            "--disposable-no-backup", "--apply"]),
        ("universe-check", ["cmd", "/c", r"bin\universe-sandbox.cmd", "--name", name, "--mode", "empty",
                            "--check"]),
        ("preview", ["cmd", "/c", r"bin\normal-rebase.cmd", *common, "--preparation-workers", str(workers),
                     "--dry-run"]),
        ("apply", [*apply, *common, "--apply", "--sandbox-apply-draft"]),
        ("receipt-check", ["cmd", "/c", r"bin\normal-rebase.cmd", "--root", str(root), "--profile", "lean",
                           "--run-id", name, "--check"]),
        ("gallery-check", ["cmd", "/c", r"bin\people-gallery.cmd", "--root", str(root), "--cache", str(cache),
                           "--check"]),
    ]


def preconditions(name, source, root, workers):
    """Problems that must stop a run, plus the observed free memory."""
    import image_preparation
    from tools.art.likeness_library import normal_products

    problems = []
    if root.exists():
        problems.append(f"Universe already exists; timing runs need a fresh one: {root}")
    if (LOG_ROOT / name).exists():
        problems.append(f"log folder already exists: {LOG_ROOT / name}")
    if not source.is_dir():
        problems.append(f"intake folder not found: {source}")
    free = image_preparation.available_memory_gb()
    required = workers * normal_products._tuning().worker_memory_gib()
    if free is None or free < required:
        problems.append(f"{workers} workers need {required:g} GiB free; observed {_gib(free)} GiB")
    return problems, free, required


def _gib(value):
    return "unavailable" if value is None else f"{value:.1f}"


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def provenance():
    diff = _git("diff", "HEAD")
    return {
        "revision": _git("rev-parse", "HEAD").decode().strip(),
        "uncommittedDiffSha256": hashlib.sha256(diff).hexdigest() if diff else None,
    }


def _sha256(path):
    value = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def preserve_logs(logs, destination):
    """Copy every log into destination without overwriting; verify each copy's SHA-256."""
    destination.mkdir(parents=True, exist_ok=True)
    for path in sorted(p for p in logs.iterdir() if p.is_file()):
        target = destination / path.name
        if target.exists():
            raise FileExistsError(f"refusing to overwrite preserved log: {target}")
        expected = _sha256(path)
        shutil.copy2(path, target)
        if _sha256(target) != expected:
            raise OSError(f"preserved log hash mismatch: {target}")


def execute(name, steps, root, record, *, standard_size=None):
    logs = LOG_ROOT / name
    logs.mkdir(parents=True)
    env = dict(os.environ)
    if standard_size:
        env[cw.STANDARD_SIZE_ENV] = f"{standard_size[0]}x{standard_size[1]}"
    else:
        env.pop(cw.STANDARD_SIZE_ENV, None)
    venv = ROOT / ".venv-processing" / "Scripts"
    if venv.is_dir():
        env["PATH"] = f"{venv}{os.pathsep}{env.get('PATH', '')}"
    record["steps"] = []
    code = 0
    try:
        for label, argv in steps:
            started = time.perf_counter()
            with open(logs / f"{label}.log", "wb") as log:
                code = subprocess.run(argv, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
            wall = round(time.perf_counter() - started, 2)
            record["steps"].append({"step": label, "exit": code, "wallSeconds": wall})
            print(f"{label}: exit {code}, {wall}s", flush=True)
            if code:
                break
    finally:
        record["finished"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        (logs / "perf-run.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        if root.exists():
            preserve_logs(logs, runs_folder(root) / CONSOLE)
            print(f"logs preserved in {runs_folder(root) / CONSOLE}")
    return code


def step_durations(root, run_id):
    """{step: seconds} summed from the apply receipt's plan.phaseLog."""
    receipt = runs_folder(root) / f"normal-rebase-{run_id}.json"
    data = json.loads(receipt.read_text(encoding="utf-8"))
    found = collections.Counter()

    def walk(node):
        if isinstance(node, dict):
            if "step" in node and "durationSeconds" in node:
                found[node["step"]] += node["durationSeconds"]
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(data.get("plan", {}).get("phaseLog", data.get("plan", {})))
    return dict(found)


def inventory(root, run_id):
    """Library images {path: sha}, report images {path: sha} and retained sets {group: Counter((name, sha))}."""
    placed, evidence, sets = {}, {}, collections.defaultdict(collections.Counter)
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in IMAGES:
            continue
        rel = path.relative_to(root)
        digest = _sha256(path)
        key = rel.as_posix().replace(run_id, "RUN")
        if rel.parts[0] == "_processing":
            group = "/".join(rel.parts[1:3]) if rel.parts[1] in ("Models", "Artists") else rel.parts[1]
            sets[group][(path.name, digest)] += 1
        elif rel.parts[0] == "_reports":
            if "publication" not in rel.parts or "_processing" not in rel.parts:
                evidence[key] = digest
        else:
            placed[key] = digest
    return placed, evidence, sets


def compare(base_root, base_run, new_root, new_run):
    p1, e1, s1 = inventory(base_root, base_run)
    p2, e2, s2 = inventory(new_root, new_run)
    placement = sorted(p1.keys() ^ p2.keys())
    library_bytes = sorted(k for k in p1.keys() & p2.keys() if p1[k] != p2[k])
    report_paths = sorted(e1.keys() ^ e2.keys())
    report_bytes = sorted(k for k in e1.keys() & e2.keys() if e1[k] != e2[k])
    return {
        "libraryImages": [len(p1), len(p2)], "placementDifferences": placement,
        "libraryByteDifferences": library_bytes,
        "reportImages": [len(e1), len(e2)], "reportPathDifferences": report_paths,
        "reportByteDifferences": report_bytes,
        "retainedSetGroups": [len(s1), len(s2)], "retainedSetsEqual": s1 == s2,
    }


def identical(result):
    return not (result["placementDifferences"] or result["libraryByteDifferences"]
                or result["reportPathDifferences"] or result["reportByteDifferences"]) and result["retainedSetsEqual"]


def _cmd_run(args):
    universes = universes_root()
    root = universes / args.name
    source = pathlib.Path(args.source)
    steps = plan(args.name, source, root, centering=args.centering_reference, workers=args.workers,
                 profile_apply=args.profile_apply)
    problems, free, required = preconditions(args.name, source, root, args.workers)
    size = args.standard_size
    print(f"Universe {root}; intake {source}; {args.workers} workers need {required:g} GiB, {_gib(free)} GiB free")
    print("standard size: " + (f"{size[0]}x{size[1]} ({cw.STANDARD_SIZE_ENV} for every step)" if size
                               else "configured default"))
    for label, argv in steps:
        print(f"  {label}: {subprocess.list2cmdline(argv)}")
    for problem in problems:
        print(f"STOP: {problem}")
    if problems:
        return 1
    if not args.apply:
        print("preview only; add --apply to run (takes minutes to hours and writes a new Universe)")
        return 0
    record = {
        "kind": "likeness-perf-run", "name": args.name, "source": str(source), "root": str(root),
        "workers": args.workers, "requiredGiB": required, "freeGiBAtStart": free,
        "centeringReference": args.centering_reference, "profileApply": args.profile_apply,
        "standardSize": list(size) if size else None,
        "started": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), **provenance(),
    }
    return 1 if execute(args.name, steps, root, record, standard_size=size) else 0


def _cmd_steps(args):
    universes = universes_root()
    for name in args.names:
        found = step_durations(universes / name, name if args.run_id is None else args.run_id)
        picked = "  ".join(f"{key.split()[0]}={found.get(key, float('nan')):.0f}s" for key in STEP_KEYS)
        print(f"{name:36s} {picked}  sum-of-steps={sum(found.values()):.0f}s")
    return 0


def _cmd_compare(args):
    universes = universes_root()
    result = compare(universes / args.base, args.base_run_id or args.base,
                     universes / args.new, args.new_run_id or args.new)
    print(f"{args.base} -> {args.new}")
    print(f"  library images {result['libraryImages'][0]} / {result['libraryImages'][1]}; "
          f"placement differences {len(result['placementDifferences'])}; "
          f"byte differences {len(result['libraryByteDifferences'])}")
    print(f"  report images {result['reportImages'][0]} / {result['reportImages'][1]}; "
          f"path differences {len(result['reportPathDifferences'])}; "
          f"byte differences {len(result['reportByteDifferences'])}")
    print(f"  retained-set groups {result['retainedSetGroups'][0]} / {result['retainedSetGroups'][1]}; "
          f"equal multisets {result['retainedSetsEqual']}")
    for key in (result["placementDifferences"] + result["libraryByteDifferences"]
                + result["reportPathDifferences"] + result["reportByteDifferences"])[:args.limit]:
        print("   ", key)
    return 0 if identical(result) else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="preview (default) or --apply one timing run in a new Universe")
    run.add_argument("--name", required=True, help="new Universe name; also the run ID")
    run.add_argument("--source", required=True, help="absolute staged intake folder")
    run.add_argument("--centering-reference", default="females-v1")
    run.add_argument("--workers", type=int, default=4, help="pinned preparation workers (default 4)")
    run.add_argument("--profile-apply", action="store_true", help="run apply under cProfile (slower; not for timing)")
    run.add_argument("--standard-size", type=cw.parse_standard_size, metavar="WxH",
                     help="trial derivative size, e.g. 1248x1664 (default: workspaces.json standardSize)")
    run.add_argument("--apply", action="store_true")
    steps = commands.add_parser("steps", help="read-only staging/viewer step times from apply receipts")
    steps.add_argument("names", nargs="+")
    steps.add_argument("--run-id", help="run ID when it differs from the Universe name (one name only)")
    diff = commands.add_parser("compare", help="read-only placement and byte parity of two runs of one input")
    diff.add_argument("base")
    diff.add_argument("new")
    diff.add_argument("--base-run-id")
    diff.add_argument("--new-run-id")
    diff.add_argument("--limit", type=int, default=10, help="differences to list")
    args = parser.parse_args(argv)
    if args.command == "run" and args.workers < 1:
        parser.error("--workers must be at least 1")
    if args.command == "steps" and args.run_id and len(args.names) != 1:
        parser.error("--run-id needs exactly one Universe name")
    return {"run": _cmd_run, "steps": _cmd_steps, "compare": _cmd_compare}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
