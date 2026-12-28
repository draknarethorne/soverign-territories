"""Per-identity workflow image sets: the extra photos each identity's input folder holds beside the root photos the workflows load.

workspaces.json records them by size-free image ID so a change of standard size needs no edit:

  "workflowImages": {
    "libraries": ["<Universe>", ...],                       # searched in order (default: paths.currentLibrary)
    "sets": {"Angels/Angelica": ["image_7508203306632658676", ...], "Models/victorya_vale": [...]}
  }

A workspace opts in with "imageSets": ["Angels", "Sisters/Drakness", ...] (a category or one identity) and may use its own
"standardSize" and "imageLibraries"; a machine's git-ignored machine-tuning.local.json "workflows" section replaces both on that
machine (see tools/art/machine_tuning.py). Each ID resolves to <library>/<Category>/<Person>/<W>x<H>/gallery/full/<stem>_<W>x<H>.png;
the input copy goes to <inputs>/<Workspace>/<set key>/ under that file name.
"""
import json
import pathlib
import re
import sys

import comfy_workflows as cw

SIZE_SUFFIX = re.compile(r"(?:_(?:head|chest))?_\d+x\d+$")


def image_id(name):
    """Size- and person-free ID of a library image name: 'angelica_vale_image_75…_944x1104.png' -> 'image_75…'."""
    stem = SIZE_SUFFIX.sub("", pathlib.PurePath(name).stem)
    parts = stem.rsplit("_", 2)
    return "_".join(parts[-2:]) if len(parts) >= 2 else stem


def norm(name):
    return re.sub(r"[\s_-]+", "_", name.strip().casefold())


def config(cfg):
    return cfg.get("workflowImages") or {}


def libraries(cfg, ws):
    """Library roots a workspace's sets come from, in search order: this machine's imageLibraries, else the workspace's, else the shared list."""
    names = (cw.machine_workflows().get("imageLibraries") or cfg["workspaces"].get(ws, {}).get("imageLibraries")
             or config(cfg).get("libraries"))
    current = cw.production_root(cfg)
    if not names:
        return [current]
    base = current.parent if cfg.get("paths", {}).get("currentLibrary") else current
    return [base / cw.current_library_name(n) for n in names]


def library_size(root):
    """The size a Universe was built at: its root marker, or the default for a Universe without one (so DEFAULT_STANDARD_SIZE must never change)."""
    marker = pathlib.Path(root) / cw.STANDARD_SIZE_MARKER
    return tuple(json.loads(marker.read_text(encoding="utf-8"))["standardSize"]) if marker.is_file() else cw.DEFAULT_STANDARD_SIZE


def size_mismatches(cfg, ws):
    """[(Universe, its size)] for every existing library of the workspace built at a size other than the workspace's own."""
    size = cw.workspace_size(cfg, ws)
    return [(library, library_size(library)) for library in libraries(cfg, ws)
            if library.is_dir() and library_size(library) != size]


def require_matching_sizes(cfg, workspaces):
    """Refuse (SystemExit naming each Universe) when a workspace draws images from a Universe of another size."""
    problems = [f"  {ws} is {'x'.join(map(str, cw.workspace_size(cfg, ws)))} but Universe {library.name} is {w}x{h}"
                for ws in workspaces for library, (w, h) in size_mismatches(cfg, ws)]
    if problems:
        sys.exit("A workspace must use Universes built at its own standard size:\n" + "\n".join(problems) +
                 "\nPoint its imageLibraries (or workflowImages.libraries) at Universes of that size in workflows/workspaces.json,"
                 " or set this machine's size and libraries with bin\\machine-tuning.cmd size.")


def scopes(cfg, ws):
    return [s.strip("/") for s in cfg["workspaces"].get(ws, {}).get("imageSets") or []]


def in_scope(key, ws_scopes):
    return any(key == s or key.startswith(s + "/") for s in ws_scopes)


def wanted_sets(cfg, ws):
    """{set key: [image IDs]} for the identities this workspace receives."""
    ws_scopes = scopes(cfg, ws)
    return {k: list(v) for k, v in sorted(config(cfg).get("sets", {}).items()) if in_scope(k, ws_scopes)}


def person_dir(library, key):
    category, _, person = key.partition("/")
    root = library / category
    if not person or not root.is_dir():
        return None
    exact = root / person
    if exact.is_dir():
        return exact
    return next((d for d in sorted(root.iterdir()) if d.is_dir() and norm(d.name) == norm(person)), None)


def resolve(cfg, ws, key, ids):
    """{image ID: path of its full standard-size copy or None}; the first library holding an ID wins."""
    w, h = cw.workspace_size(cfg, ws)
    found = dict.fromkeys(ids)
    for library in libraries(cfg, ws):
        folder = person_dir(library, key)
        full = folder / f"{w}x{h}" / "gallery" / "full" if folder else None
        if not full or not full.is_dir():
            continue
        by_id = {}
        for p in sorted(full.glob(f"*_{w}x{h}.png")):
            by_id.setdefault(image_id(p.name), p)
        for i in ids:
            if found[i] is None and i in by_id:
                found[i] = by_id[i]
    return found


def plan(cfg, ws, dest, loaded):
    """What syncing one workspace's input folder means. loaded: the image names its workflows load at the root.
    Returns {"copy": [(source, target)], "present": n, "missing": [(key, id)], "unlisted": [paths], "unassigned": [folders], "unloaded": [root files]}.
    Nothing is removed here; callers delete only on request."""
    sets = wanted_sets(cfg, ws)
    suffix = "_{}x{}.png".format(*cw.workspace_size(cfg, ws))
    out = {"copy": [], "present": 0, "missing": [], "unlisted": [], "unassigned": [], "unloaded": []}
    for key, ids in sets.items():
        target = dest.joinpath(*key.split("/"))
        keep, absent = set(), set()
        for i, src in resolve(cfg, ws, key, ids).items():
            if src is None:
                out["missing"].append((key, i))
                absent.add(i)
                continue
            keep.add(src.name)
            if (target / src.name).is_file():
                out["present"] += 1
            else:
                out["copy"].append((src, target / src.name))
        if target.is_dir():
            # A set image missing from every library keeps its input copy at this size: it may be the only one left.
            out["unlisted"] += [p for p in sorted(target.iterdir()) if p.name not in keep
                                and not (p.name.endswith(suffix) and image_id(p.name) in absent)]
    if dest.is_dir():
        managed = bool(scopes(cfg, ws))  # a workspace without image sets keeps its subfolders untouched
        keys = {tuple(k.split("/")) for k in sets}
        categories = {k[0] for k in keys}
        for top in sorted(dest.iterdir()):
            if top.is_file():
                if top.name not in loaded:
                    out["unloaded"].append(top)
            elif not managed:
                continue
            elif top.name not in categories:
                out["unassigned"].append(top)
            else:
                for sub in sorted(top.iterdir()):
                    if (top.name, sub.name) not in keys:
                        (out["unassigned"] if sub.is_dir() else out["unlisted"]).append(sub)
    return out


def library_index(cfg, ws):
    """{file name: path} of every full standard-size image in the workspace's libraries, so root photos at a workspace's own size are found."""
    w, h = cw.workspace_size(cfg, ws)
    index = {}
    for library in libraries(cfg, ws):
        for p in sorted(library.glob(f"*/*/{w}x{h}/gallery/full/*_{w}x{h}.png")):
            index.setdefault(p.name, p)
    return index
