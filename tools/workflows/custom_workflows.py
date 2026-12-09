"""Workspace-owned zz_ workflow mirrors; names and hero routing are irrelevant."""
import collections
import copy
import json
import os
import pathlib
import stat


def is_custom(relative):
    return any(part.casefold().startswith("zz_") for part in pathlib.Path(relative).parts[:-1])


def checked_path(path):
    path = pathlib.Path(path)
    for parent in (*reversed(path.parents), path):
        if parent.exists() and getattr(parent.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"custom workflow path crosses a reparse point: {parent}")
        if parent.is_symlink():
            raise ValueError(f"custom workflow path crosses a symbolic link: {parent}")
    return path


def files(root):
    """All physical custom JSONs, keyed by their unchanged workspace-relative path."""
    root = checked_path(root)
    found, names = {}, {}
    if not root.exists():
        return found
    def refuse(error):
        raise error

    for folder, dirs, names_here in os.walk(root, followlinks=False, onerror=refuse):
        relative = pathlib.Path(folder).relative_to(root)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".custom-"))
        for directory in dirs:
            checked_path(pathlib.Path(folder) / directory)
        for name in sorted(names_here):
            rel = relative / name
            if not name.lower().endswith(".json") or not is_custom(rel):
                continue
            path = checked_path(root / rel)
            key = rel.as_posix()
            if key.casefold() in names:
                raise ValueError(f"case-colliding custom workflows: {names[key.casefold()]} and {path}")
            names[key.casefold()] = path
            found[key] = path
    return found


def normalized(data, workspace, relative):
    """Change only Save output directories, including nodes inside subgraphs."""
    result = copy.deepcopy(data)
    if not isinstance(result, dict) or not isinstance(result.get("nodes"), list):
        raise ValueError(f"{workspace}/{relative}: expected a ComfyUI workflow with nodes")
    nodes = list(result["nodes"])
    for subgraph in result.get("definitions", {}).get("subgraphs", []):
        nodes.extend(subgraph.get("nodes", []))
    for node in nodes:
        if node.get("type") not in ("SaveImage", "SaveImageAdvanced", "SaveVideo"):
            continue
        values = node.get("widgets_values")
        if not isinstance(values, list) or not values or not isinstance(values[0], str):
            raise ValueError(f"{workspace}/{relative}: unsupported Save prefix representation")
        filename = values[0].replace("\\", "/").rsplit("/", 1)[-1]
        if not filename:
            raise ValueError(f"{workspace}/{relative}: empty Save filename")
        prefix = f"_custom/{workspace}/{pathlib.PurePosixPath(relative).parent}/{filename}"
        values[0] = prefix
        named = node.get("widgets_values_named")
        if isinstance(named, dict) and "filename_prefix" in named:
            named["filename_prefix"] = prefix
    return result


def same_graph(path, data):
    return path.exists() and json.loads(path.read_text(encoding="utf-8")) == data


def pull(workspace, workflow_root, store, selected, dry_run, backup, write):
    """Preflight a whole selected mirror before writes; deletion affects only its repo copy."""
    current, saved = files(workflow_root), files(store)
    updates, removals = [], []
    counts = collections.Counter()
    for rel, source in current.items():
        if not selected(rel):
            continue
        target = checked_path(store / rel)
        if any(other.casefold() == rel.casefold() and other != rel for other in saved):
            raise ValueError(f"{workspace}/{rel}: repository path differs only by letter case")
        before = source.read_bytes()
        data = normalized(json.loads(before), workspace, rel)
        workspace_changed = json.loads(before) != data
        repo_changed = not same_graph(target, data)
        if not workspace_changed and not repo_changed:
            counts["aligned"] += 1
            continue
        updates.append((rel, source, target, before, target.read_bytes() if target.exists() else None,
                        data, workspace_changed, repo_changed))
    for rel, target in saved.items():
        if rel not in current and selected(rel):
            removals.append((rel, target, target.read_bytes()))
    for rel, source, target, before, prior, data, change_ws, change_repo in updates:
        print(f"  custom   {workspace}/{rel} -> {target}"
              + (" (Save folder updated; workspace backup first)" if change_ws else ""))
        if not dry_run:
            checked_path(source)
            checked_path(target)
            if source.read_bytes() != before or (target.read_bytes() if target.exists() else None) != prior:
                raise ValueError(f"custom workflow changed during pull: {source}")
            if change_ws:
                backup(source)
                if source.read_bytes() != before:
                    raise ValueError(f"workspace workflow changed during backup: {source}")
            if change_repo:
                write(target, data)
            if change_ws:
                write(source, data)
        counts["captured"] += 1
    if removals and not dry_run:
        latest = files(workflow_root)
        if set(latest) != set(current):
            raise ValueError(f"{workspace}: custom file list changed during pull; rerun before pruning")
    for rel, target, before in removals:
        print(f"  remove   {target} (absent from {workspace}; repository mirror only)")
        if not dry_run:
            checked_path(target)
            if target.read_bytes() != before:
                raise ValueError(f"custom repository file changed during pull: {target}")
            target.unlink()
        counts["removed"] += 1
    return counts


def deploy(workspace, workflow_root, store, selected, dry_run, write):
    """Restore missing customs only; workspace edits always win until explicitly pulled."""
    current = files(workflow_root)
    counts = collections.Counter()
    for rel, source in files(store).items():
        if not selected(rel):
            continue
        target = checked_path(workflow_root / rel)
        if rel not in current and any(other.casefold() == rel.casefold() for other in current):
            raise ValueError(f"{workspace}/{rel}: workspace path differs only by letter case")
        data = json.loads(source.read_text(encoding="utf-8"))
        if target.exists():
            counts["aligned" if same_graph(target, data) else "custom edits kept (pull to save)"] += 1
            continue
        print(f"  custom   {workspace}/{rel} (restore missing)")
        if not dry_run:
            write(target, data)
        counts["custom restored"] += 1
    return counts
