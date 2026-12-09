"""Remove trusted ``Various/<Name>`` source folders left empty by a completed publication.

Only empty directories are removed (``rmdir`` refuses anything else); files and
non-empty folders are never touched. Runs after the publication transaction is
applied, so a later journal recovery recreates parents when it restores files.
"""

import pathlib

from . import sandbox

BUCKETS = ("gallery", "review")


def named_folders(sources):
    """``Various/<Name>`` folders referenced by named-source paths."""
    folders = set()
    for source in sources:
        parts = pathlib.PurePosixPath(source).parts
        if len(parts) == 4 and parts[0] == "Various" and parts[2] in BUCKETS:
            folders.add(parts[0] + "/" + parts[1])
    return sorted(folders)


def _remove_if_empty(path):
    if not path.is_dir() or sandbox._is_reparse_point(path) or any(path.iterdir()):
        return False
    path.rmdir()
    return True


def remove_empty(root, sources):
    """Return ``{"removed": [...], "warnings": [...]}`` Working-relative paths."""
    root = pathlib.Path(root)
    removed, warnings = [], []
    for folder in named_folders(sources):
        for relative in [f"{folder}/{bucket}" for bucket in BUCKETS] + [folder]:
            try:
                if _remove_if_empty(root / relative):
                    removed.append(relative)
            except OSError as exc:
                warnings.append(f"{relative}: {exc}")
    return {"removed": removed, "warnings": warnings}
