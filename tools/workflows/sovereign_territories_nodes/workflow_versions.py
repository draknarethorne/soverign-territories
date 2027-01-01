"""Which saved workflows are a later template version: {path: version} for the ST panels (SC17f).

A workflow's version is its extra.st_version stamp; an unstamped graph holding ST Prompt reads as V3 (as
workflow_stamps.workflow_version); anything else names none and is left out (the panels read it as the baseline).
Short V3 names carry no version or
engine word, so the panels look the version up here by path. Files are scanned as bytes, not parsed, and remembered
by size and modification time, so listing a large workspace stays cheap.
"""
from __future__ import annotations

import re
from pathlib import Path

STAMP = re.compile(rb'"st_version"\s*:\s*"([^"]+)"')
PROMPT_NODE = re.compile(rb'"type"\s*:\s*"STPrompt"')
PROMPT_NODE_VERSION = "V3"

_cache: dict[Path, tuple[int, int, str | None]] = {}


def file_version(data: bytes) -> str | None:
    """The version a saved workflow names, or None when it names none (the baseline)."""
    stamp = STAMP.search(data)
    if stamp:
        return stamp.group(1).decode("utf-8", "replace").strip() or None
    return PROMPT_NODE_VERSION if PROMPT_NODE.search(data) else None


def versions(root: Path) -> dict[str, str]:
    """{path relative to root, as /userdata lists it: version} for every workflow below root that names a version."""
    root = Path(root)
    out, seen = {}, set()
    for path in sorted(root.rglob("*.json")) if root.is_dir() else []:
        try:
            stat = path.stat()
        except OSError:
            continue
        seen.add(path)
        cached = _cache.get(path)
        if cached and cached[:2] == (stat.st_size, stat.st_mtime_ns):
            version = cached[2]
        else:
            try:
                version = file_version(path.read_bytes())
            except OSError:
                continue
            _cache[path] = (stat.st_size, stat.st_mtime_ns, version)
        if version:
            out[path.relative_to(root).as_posix()] = version
    for gone in [p for p in _cache if p not in seen and root in p.parents]:
        del _cache[gone]
    return out
