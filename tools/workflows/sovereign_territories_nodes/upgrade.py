"""ST Upgrade's writes (NT10): upgraded workflows saved into a ComfyUI install's hand-made `_` folders, every file
replaced or removed backed up first into the install's own store, as deploy backs up (<install>/.sovereign/
workflow-backups/<run>/, the path mirrored from the ComfyUI folder, pruned by deploy after 7 days).

Pure (no ComfyUI imports): the route in __init__.py passes the folders and the browser's request.
"""

import datetime
import json
import os
import re
import shutil
from pathlib import Path, PurePosixPath

# Folders never upgraded or written: downloaded originals, deploy's templates and archives.
PROTECTED = ("_raw", "_templates", "_archive")
RUN = re.compile(r"^\d{8}-\d{6}-\d{6}$")


class UpgradeError(ValueError):
    pass


def new_run(now=None) -> str:
    """A backup run name deploy's pruning recognises: 20261229-152713-525727."""
    return (now or datetime.datetime.now()).strftime("%Y%m%d-%H%M%S-%f")


def checked_path(path) -> PurePosixPath:
    """A workflow path relative to the workflows folder inside a hand-made `_` folder, or UpgradeError."""
    if not isinstance(path, str) or not path or "\\" in path or ":" in path:
        raise UpgradeError(f"not a workflow path: {path!r}")
    rel = PurePosixPath(path)
    if rel.is_absolute() or any(part in ("", ".", "..") for part in path.split("/")) or rel.suffix != ".json":
        raise UpgradeError(f"not a workflow path: {path!r}")
    if len(rel.parts) < 2 or not rel.parts[0].startswith("_") or rel.parts[0].casefold() in PROTECTED:
        raise UpgradeError(f"only workflows in hand-made _ folders (not {', '.join(PROTECTED)}) are upgraded: {path}")
    return rel


def plan(request) -> tuple[list, list]:
    """([(path, workflow)], [path]) from the browser's {writes: [{path, workflow}], removes: [path]}, or UpgradeError."""
    if not isinstance(request, dict):
        raise UpgradeError("The body must be a JSON object.")
    writes, removes = request.get("writes", []), request.get("removes", [])
    if not isinstance(writes, list) or not isinstance(removes, list) or not (writes or removes):
        raise UpgradeError("Nothing to write: give writes [{path, workflow}] and removes [path].")
    out = []
    for item in writes:
        workflow = item.get("workflow") if isinstance(item, dict) else None
        if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
            raise UpgradeError(f"not a workflow graph for {item.get('path') if isinstance(item, dict) else item!r}")
        out.append((checked_path(item.get("path")), workflow))
    gone = [checked_path(p) for p in removes]
    written = [p for p, _ in out]
    if len({str(p).casefold() for p in written}) != len(written) or {str(p).casefold() for p in gone} & {
            str(p).casefold() for p in written}:
        raise UpgradeError("A workflow path is written twice, or both written and removed.")
    return out, gone


def apply(request, workflows: Path, comfy: Path, backups: Path, run: str) -> dict:
    """Backs up every workflow to be replaced or removed into backups/run (mirroring its path under the ComfyUI folder
    `comfy`), then writes and removes; all paths are checked before anything changes. Returns what it did."""
    if not RUN.match(run):
        raise UpgradeError(f"not a backup run name: {run}")
    writes, removes = plan(request)
    workflows, comfy = Path(workflows).resolve(), Path(comfy).resolve()
    store = Path(backups) / run
    target = lambda rel: workflows.joinpath(*rel.parts)  # noqa: E731
    for rel in removes:
        if not target(rel).is_file():
            raise UpgradeError(f"no workflow to move away at {rel}")
    for rel in [p for p, _ in writes] + removes:
        if workflows not in target(rel).resolve().parents:
            raise UpgradeError(f"{rel} leaves the workflows folder")
    backed = []

    def back_up(path: Path, rel: PurePosixPath):
        try:
            mirrored = path.resolve().relative_to(comfy)
        except ValueError:  # a user folder outside the ComfyUI folder (--user-directory)
            mirrored = Path("workflows", *rel.parts)
        copy = store / mirrored
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, copy)
        backed.append(str(copy))

    written = []
    for rel, workflow in writes:
        path = target(rel)
        if path.is_file():
            back_up(path, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(f"{path.name}.st-upgrade.tmp")
        temp.write_text(json.dumps(workflow, ensure_ascii=False), encoding="utf-8")
        os.replace(temp, path)
        written.append(str(rel))
    removed = []
    for rel in removes:
        path = target(rel)
        back_up(path, rel)
        path.unlink()
        removed.append(str(rel))
    return {"run": run, "written": written, "removed": removed, "backups": backed,
            "backupFolder": str(store) if backed else ""}
