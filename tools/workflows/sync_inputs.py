#!/usr/bin/env python3
"""Give each ComfyUI workspace its own input folder holding the images its workflows load and its identities' workflow image sets (preview unless --apply).

Inputs are transient copies: the sources stay where they live (Sisters originals, Masters, rendered outputs). For each workspace this
  1. lists every image its workflows load (LoadImage or V2 loader nodes, including inside subgraphs and the _static mirror),
  2. finds each one by name in the source folders, in this order: Sisters (originals; the old name Models is still read), Masters, the old shared input folder, outputs,
     then the workspace's own image libraries at its own standard size,
  3. copies what is missing into <inputsRoot>/<Workspace>/ (created on --apply) and lists anything it cannot find,
  4. copies each identity's workflow image set (workspaces.json "workflowImages", selected per workspace by "imageSets") into
     <inputsRoot>/<Workspace>/<Category>/<Identity>/.
It lists what is not wanted: root files no workflow loads, files an identity's set no longer lists, and folders no set covers.
Those are removed only with --apply --prune, moved into the workspace's .sovereign/workflow-backups/<run>/inputs (kept 7 days).

  python tools/workflows/sync_inputs.py                  # preview, every workspace
  python tools/workflows/sync_inputs.py -w Drakness      # one workspace
  python tools/workflows/sync_inputs.py --apply          # copy
  python tools/workflows/sync_inputs.py --apply --prune  # copy, then remove what the preview listed
"""
import argparse
import datetime
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comfy_workflows as cw  # noqa: E402
import workflow_images  # noqa: E402

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
# A video's source still that its Scene workflow has not rendered yet, and an explicit "choose an image" name.
NOT_YET_RENDERED = re.compile(r"_Qwen_Scene_\w+_00001_\.png$")
# A workspaces.json photo for a hero none has been chosen for yet (angelo_photo_944x1104.png); a real photo carries its library ID.
PHOTO_NOT_CHOSEN = re.compile(r"^[a-z_]+_photo_\d+x\d+\.png$")


def is_placeholder(name):
    base = pathlib.PurePosixPath(name).name
    return base.endswith("_00000.png") or base.startswith("CHOOSE_") or bool(cw.PLACEHOLDER_WORKFLOW_INPUT.search(base)) \
        or bool(NOT_YET_RENDERED.search(base)) or bool(PHOTO_NOT_CHOSEN.match(base))


def referenced(wf):
    names = set()

    def nodes(w):
        yield from w.get("nodes", [])
        for sg in w.get("definitions", {}).get("subgraphs", []):
            yield from sg.get("nodes", [])

    for n in nodes(wf):
        wv = n.get("widgets_values")
        if cw.v2_workflows.kind_of(n) in ("LoadImage", cw.v2_workflows.LOADER) and isinstance(wv, list) and wv and isinstance(wv[0], str):
            names.add(wv[0])
    return names


def source_index(cfg):
    """{file name: path}, first folder wins."""
    new_out = cw.output_root(cfg)
    legacy = [cw.shared_input_root(cfg), cw.shared_output_root(cfg)]  # last: old renders must never shadow new ones
    sisters = [cw.work_root(cfg) / n for n in cw.SISTER_ROOTS]
    roots = [*sisters, cw.work_root(cfg) / "Masters", *[p for p in cw.photo_roots(cfg) if p.name not in cw.SISTER_ROOTS], new_out, *legacy]
    index = {}
    for root in roots:
        if root.is_dir():
            for p in root.rglob("*"):
                if p.suffix.lower() in IMAGE_EXT and p.name not in index:
                    index[p.name] = p
    return index


def sync_sets(cfg, ws, dest, need, apply, prune, stamp):
    """Copy the workspace's identity image sets and list (or, with prune, back up and remove) what is not wanted."""
    p = workflow_images.plan(cfg, ws, dest, need)
    if workflow_images.scopes(cfg, ws):
        w, h = cw.workspace_size(cfg, ws)
        print(f"    image sets at {w}x{h}: {p['present']} present, {len(p['copy'])} to copy, {len(p['missing'])} without a {w}x{h} version")
        for key, i in p["missing"]:
            print(f"    NO {w}x{h}  {key}: {i}")
    if apply:
        for src, target in p["copy"]:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
    removals = [(what, path) for what in ("unloaded", "unlisted", "unassigned") for path in p[what]]
    labels = {"unloaded": "no workflow loads it", "unlisted": "not in the identity's set", "unassigned": "no image set covers this folder"}
    for what, path in removals:
        print(f"    {'remove' if apply and prune else 'would remove (--prune)'}  {path.relative_to(dest).as_posix()}{'/' if path.is_dir() else ''}  ({labels[what]})")
    if apply and prune and removals:
        backup = cw.workspace_backup_root(cfg, ws)
        if not (backup / stamp).exists():
            cw.start_backup_run(backup, stamp)
        for _, path in removals:
            target = backup / stamp / "inputs" / path.relative_to(dest)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))
        print(f"    moved {len(removals)} item(s) to {backup / stamp / 'inputs'}")
    return len(removals)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-w", "--workspace", action="append", help="a workspace (repeatable; default: every installed one)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--prune", action="store_true", help="with --apply: remove what the preview lists as not wanted (backed up first)")
    args = ap.parse_args()
    if args.prune and not (args.apply and args.workspace):
        sys.exit("--prune needs --apply and -w WORKSPACE; run without both first to see what would be removed")
    cfg = cw.load_cfg()
    index = source_index(cfg)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    total_missing, listed = {}, 0
    workspaces = [ws for ws in args.workspace or list(cfg["workspaces"]) if cw.install_exists(cfg, ws, None)]
    workflow_images.require_matching_sizes(cfg, workspaces)
    for ws in workspaces:
        need = set()
        workflows = [p for _, p in cw.workspace_workflows(cfg, ws)] + \
            [*cw.custom_workflows.files(cw.custom_workflows.root_of(cw.install_dir(cfg, ws))).values()]
        for p in workflows:
            try:
                need |= referenced(cw.read_wf(p))
            except ValueError:
                continue
        dest = cw.workspace_inputs_root(cfg, ws) / ws
        have = {n for n in need if (dest / n).is_file()}
        base = {n: pathlib.PurePosixPath(n).name for n in need}  # loaders may name a subfolder path (Sisters/Drakness/x.png)
        own = workflow_images.library_index(cfg, ws) if any(base[n] not in index for n in need - have) else {}
        sources = {**own, **index}
        found = {n: sources[base[n]] for n in need if base[n] in sources}
        todo = sorted(n for n in need if n not in have and n in found)
        placeholders = sorted(n for n in need if n not in have and n not in found and is_placeholder(n))
        missing = sorted(n for n in need if n not in have and n not in found and n not in placeholders)
        print(f"{ws}: loads {len(need)} image(s); {len(need & have)} already in its folder, {len(todo)} to copy, {len(missing)} not found, {len(placeholders)} placeholder name(s) (not chosen or rendered yet)")
        for n in missing:
            print(f"    NOT FOUND  {n}")
            total_missing[n] = total_missing.get(n, 0) + 1
        if args.apply and todo:
            dest.mkdir(parents=True, exist_ok=True)
            for n in todo:
                (dest / n).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(found[n], dest / n)
        listed += sync_sets(cfg, ws, dest, need, args.apply, args.prune, stamp)
    print(("copied" if args.apply else "preview only; use --apply")
          + (f"; {listed} item(s) not wanted" + ("" if args.prune else " (kept; --apply --prune removes them)") if listed else ""))


if __name__ == "__main__":
    main()
