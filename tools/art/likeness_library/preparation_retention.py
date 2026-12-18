"""Retire superseded per-run preparation trees once a newer apply has succeeded.

Each applied run keeps its preparation (frozen inputs plus processed variants)
until a newer apply of the same kind succeeds, so current-state Universe
snapshots can still reuse the latest one. Retirement keeps the preparation
``index.html`` and ``manifest.json`` for receipt and intake-viewer links;
images published from it survive through their own hard links or copies.
"""
import hashlib
import json
import os
import pathlib

MARKER = "preparation-retired.json"
KEPT = ("index.html", "manifest.json")


def _selected_output(mirror):
    return mirror / "_reports" / "preparation" / "selected"


def retire(output, owner):
    """Delete one run-owned preparation tree except its index and manifest."""
    output, owner = pathlib.Path(output).resolve(), pathlib.Path(owner).resolve()
    mirror = output.parents[2]
    if output != _selected_output(mirror) or mirror not in (owner / "inputs", owner / "preparation" / "inputs"):
        raise ValueError(f"preparation is not owned by its run folder: {output}")
    marker = owner / MARKER
    if marker.exists():
        raise ValueError(f"preparation already retired: {output}")
    kept = {output / name for name in KEPT}
    removed_files = removed_bytes = 0
    failures = []
    for folder, directories, files in os.walk(mirror, topdown=False):
        folder = pathlib.Path(folder)
        for name in files:
            path = folder / name
            if path in kept:
                continue
            try:
                size = path.lstat().st_size
                path.unlink()
            except OSError as exc:
                failures.append(f"{path}: {exc}")
                continue
            removed_files += 1
            removed_bytes += size
        for name in directories:
            path = folder / name
            if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                continue
            try:
                path.rmdir()
            except OSError:
                pass
    summary = {
        "schemaVersion": 1, "preparationRoot": str(output),
        "kept": [str(path) for path in sorted(kept) if path.is_file()],
        "removedFiles": removed_files, "removedBytes": removed_bytes, "failures": failures,
    }
    marker.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def _rebase_output(data):
    return (data.get("plan") or {}).get("preparationRoot")


def _import_output(data):
    report = data.get("preparationReport")
    return str(pathlib.Path(report).parent) if report else None


def _rebase_owner(runs, data):
    output = pathlib.Path(_rebase_output(data) or "")
    for suffix in ("-preview", ""):
        owner = runs / f"normal-rebase-{data['runId']}{suffix}"
        if output.is_absolute() and output.resolve() == _selected_output(owner / "preparation" / "inputs"):
            return output.resolve(), owner
    return None


def _import_owner(runs, data):
    output = pathlib.Path(_import_output(data) or "")
    owner = runs / ("n-" + hashlib.sha256(data["runId"].encode("utf-8")).hexdigest()[:16])
    if output.is_absolute() and output.resolve() == _selected_output(owner / "inputs"):
        return output.resolve(), owner
    return None


def retire_superseded(root, current_receipt, kind):
    """Retire preparation of every other applied ``kind`` receipt in the current receipt's folder.

    ``kind`` is ``"rebase"`` or ``"import"``. Preparation shared with the
    current receipt, relocated or foreign trees, and already retired runs are
    skipped. Returns one summary per retired run; errors become warnings.
    """
    root = pathlib.Path(root).resolve()
    current_receipt = pathlib.Path(current_receipt).resolve()
    runs = current_receipt.parent
    pattern, output_of, owner_of = {
        "rebase": ("normal-rebase-*.json", _rebase_output, _rebase_owner),
        "import": ("normal-import-*.json", _import_output, _import_owner),
    }[kind]
    current_output = output_of(json.loads(current_receipt.read_text(encoding="utf-8")))
    protected = {pathlib.Path(current_output).resolve()} if current_output else set()
    results = []
    for path in sorted(runs.glob(pattern)):
        if path.resolve() == current_receipt or path.name.endswith("-preview.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if (data.get("status") != "applied" or not isinstance(data.get("runId"), str)
                or not data.get("kind", "").startswith(f"normal-{kind}")
                or pathlib.Path(data.get("root", "")).resolve() != root):
            continue
        owned = owner_of(runs, data)
        if owned is None or owned[0] in protected or (owned[1] / MARKER).exists() or not owned[0].is_dir():
            continue
        try:
            results.append({"runId": data["runId"], **retire(*owned)})
        except (OSError, ValueError) as exc:
            results.append({"runId": data["runId"], "preparationRoot": str(owned[0]), "failures": [str(exc)]})
    return results


def report(results):
    for row in results:
        if "removedFiles" in row:
            print(f"retired superseded preparation of {row['runId']}: {row['removedFiles']} file(s), "
                  f"{row['removedBytes'] / 1024 ** 3:.2f} GB")
        for failure in row.get("failures", []):
            print(f"  preparation retirement warning: {failure}")
