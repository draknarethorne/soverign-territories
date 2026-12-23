#!/usr/bin/env python3
"""Prune old workspace-local workflow backups (preview unless --apply).

Deploy, pull, nodes and inputs save each replaced workflow under <workspace install>/.sovereign/workflow-backups/<run>/
with its receipt inside the run, and each new run already prunes runs older than 7 days. This prunes on demand: it removes
whole run folders older than --keep-days, always keeping each workspace's newest run and any folder that is not a dated
run. Live workflows, customs and the photo library's _backup are never touched.

  python tools/workflows/prune_backups.py                 # preview, every workspace, keep 7 days
  python tools/workflows/prune_backups.py -w "Angel Primes" --keep-days 14
  python tools/workflows/prune_backups.py --apply
"""
import argparse
import datetime
import os
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comfy_workflows as cw  # noqa: E402

def size_of(path):
    return sum(os.path.getsize(os.path.join(folder, f)) for folder, _dirs, files in os.walk(path) for f in files)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-w", "--workspace", action="append", help="limit to one or more workspaces (repeatable)")
    parser.add_argument("--keep-days", type=int, default=7, help="keep runs newer than this many days (default 7)")
    parser.add_argument("--root", help="override installs root (testing)")
    parser.add_argument("--apply", action="store_true", help="really delete (default: preview only)")
    args = parser.parse_args(argv)
    if args.keep_days < 0:
        parser.error("--keep-days cannot be negative")
    cfg = cw.load_cfg()
    unknown = [ws for ws in args.workspace or () if ws not in cfg["workspaces"]]
    if unknown:
        parser.error("unknown workspace: " + ", ".join(unknown))
    now = datetime.datetime.now()
    total_runs = total_bytes = 0
    for ws in args.workspace or sorted(cfg["workspaces"]):
        root = cw.workspace_backup_root(cfg, ws, args.root)
        if not root.is_dir():
            continue
        delete, keep = cw.backup_prune_plan(root, now, args.keep_days)
        freed = sum(size_of(p) for p in delete)
        oldest = keep[0].name if keep else "-"
        print(f"{ws}: {'delete' if args.apply else 'would delete'} {len(delete)} run(s), {freed / 2**20:.0f} MiB; "
              f"keep {len(keep)} (oldest kept {oldest})  [{root}]")
        if args.apply:
            for path in delete:
                shutil.rmtree(path)
        total_runs += len(delete)
        total_bytes += freed
    print(f"total: {total_runs} run(s), {total_bytes / 2**30:.2f} GiB" + ("" if args.apply else " (preview; add --apply to delete)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
