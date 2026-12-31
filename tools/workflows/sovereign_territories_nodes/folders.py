"""Pure input-folder walking for the loader's "Queue folder" button: which folders to offer and which images to queue."""

from pathlib import Path

try:
    from .naming import CATEGORIES
except ImportError:  # tests import the modules directly, without the package
    from naming import CATEGORIES

ALL = "(all categories)"
CAP = 10
MAX_CAP = 500
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
# ComfyUI scratch folders and retired material never join a batch, even inside a category.
SKIP = {"archive", "clipspace", "pasted", "webcam", "3d"}


def _skipped(name: str) -> bool:
    return name.casefold() in SKIP or name.startswith((".", "_", "zz_"))


def _subfolders(folder: Path) -> list[Path]:
    return sorted((p for p in folder.iterdir() if p.is_dir() and not _skipped(p.name)), key=lambda p: p.name.casefold())


def _roots(root: Path) -> list[Path]:
    """The category folders (Sisters, Angels, Models...) that sit at the top of the input folder."""
    known = {c.casefold() for c in CATEGORIES}
    return [p for p in _subfolders(root) if p.name.casefold() in known] if root.is_dir() else []


def queue_folders(root) -> list[str]:
    """Choices for the loader: all categories, each category, then each folder below one ("Sisters/Drakness")."""
    root = Path(root)
    choices = [ALL]
    for category in _roots(root):
        stack = [category]
        while stack:
            folder = stack.pop(0)
            choices.append(folder.relative_to(root).as_posix())
            stack[:0] = _subfolders(folder)
    return choices


def resolve(root, folder: str) -> list[Path]:
    """The folders a choice walks; raises ValueError for a choice outside the categories or the input folder."""
    root = Path(root).resolve()
    if folder == ALL:
        return _roots(root)
    target = (root / folder).resolve()
    parts = Path(folder).parts
    if (not parts or target == root or root not in target.parents or not target.is_dir()
            or parts[0].casefold() not in {c.casefold() for c in CATEGORIES} or any(_skipped(p) for p in parts)):
        raise ValueError(f"Choose {ALL!r} or a Sisters/Angels/Models... folder that exists in the input folder, not {folder!r}.")
    return [target]


def person_category(root, *names: str) -> str:
    """The one category holding a <Category>/<name> folder for the first name that has one (e.g. a root photo's
    person in Models/victorya_vale), else "" when no category or several do."""
    roots = _roots(Path(root))
    for name in (n.casefold() for n in names if n):
        found = [c.name for c in roots if any(p.name.casefold() == name for p in _subfolders(c))]
        if found:
            return found[0] if len(found) == 1 else ""
    return ""


def _character(rel: Path) -> tuple[str, ...]:
    """The cap group of an image: its Category/Character folder, or the category for an image loose in one."""
    return tuple(p.casefold() for p in rel.parts[:2 if len(rel.parts) > 2 else 1])


def folder_images(root, folder: str, cap: int = CAP) -> list[str]:
    """Input-relative paths ("Sisters/Drakness/x.png") of at most `cap` images per character, subfolders included.

    Folders are walked depth first in name order, so a character's images stay together and the cap keeps the
    first ones found across the character's whole folder tree."""
    root = Path(root).resolve()
    found, counts = [], {}
    stack = resolve(root, folder)
    while stack:
        current = stack.pop(0)
        files = sorted((p for p in current.iterdir() if p.is_file() and p.suffix.casefold() in IMAGE_TYPES),
                       key=lambda p: p.name.casefold())
        for path in files:
            rel = path.relative_to(root)
            group = _character(rel)
            if counts.get(group, 0) < cap:
                counts[group] = counts.get(group, 0) + 1
                found.append(rel.as_posix())
        stack[:0] = _subfolders(current)
    return found
