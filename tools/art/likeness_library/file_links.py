"""Same-volume hard links with a copy fallback for write-once image files."""

import os
import pathlib
import shutil


def link_or_copy(source, target):
    """Create ``target`` as a hard link to ``source``, copying when linking is unavailable.

    Use only for files that are replaced, never rewritten in place: an in-place
    write would change every linked name. ``target`` must not already exist.
    Returns True when a link was created.
    """
    source, target = pathlib.Path(source), pathlib.Path(target)
    try:
        os.link(source, target)
        return True
    except FileExistsError:
        raise
    except OSError:
        if target.exists() or target.is_symlink():
            raise
    with source.open("rb") as original, target.open("xb") as copy:
        shutil.copyfileobj(original, copy)
    shutil.copystat(source, target)
    return False
