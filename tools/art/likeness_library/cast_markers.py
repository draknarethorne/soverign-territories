"""Validate trusted named-source x_ character markers against the art kits."""
import hashlib
import json
import pathlib
import re

from . import metadata, sandbox

ROOT = pathlib.Path(__file__).resolve().parents[3]
CAST_CATEGORIES = ("Angels", "Sisters")
MARKER_NAME = re.compile(r"^x_([a-z0-9]+(?:[-_][a-z0-9]+)*)\.txt$", re.IGNORECASE)


def _key(value):
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def character_kits(kits_root=None):
    """Map normalized kit slugs to their character, cast category and source file."""
    root = pathlib.Path(kits_root) if kits_root is not None else ROOT / "data" / "art" / "_kits"
    sources = [
        *((path, "Sisters") for path in sorted(root.glob("drakn*.json"))),
        *((path, "Angels") for path in sorted((root / "angel-primes").glob("*.json"))),
    ]
    kits = {}
    for path, category in sources:
        try:
            kit_bytes = path.read_bytes()
            data = json.loads(kit_bytes.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"cannot read cast character kit {path}: {exc}") from exc
        character, slug = data.get("hero"), data.get("slug")
        if not isinstance(character, str) or not character.strip() or not isinstance(slug, str) or not slug.strip():
            raise ValueError(f"cast character kit requires non-empty hero and slug: {path}")
        key = _key(slug)
        if not key or key in kits:
            raise ValueError(f"duplicate or invalid cast character kit slug: {path}")
        kits[key] = {
            "character": character,
            "category": category,
            "kit": path.resolve().relative_to(ROOT).as_posix() if kits_root is None else path.name,
            "kitSHA256": hashlib.sha256(kit_bytes).hexdigest(),
        }
    return kits


def _marker_files(folder):
    markers = []
    for path in sorted(folder.iterdir(), key=lambda item: (item.name.casefold(), item.name)):
        if not path.name.casefold().startswith("x_") or path.suffix.casefold() != ".txt":
            continue
        if sandbox._is_reparse_point(path) or not path.is_file():
            raise ValueError(f"character marker is not a regular file: {path}")
        markers.append(path)
    return markers


def _person_marker_files(folder):
    markers = []
    for path in sorted(folder.iterdir(), key=lambda item: (item.name.casefold(), item.name)):
        if not path.name.casefold().startswith("z_") or path.suffix.casefold() != ".txt":
            continue
        if sandbox._is_reparse_point(path) or not path.is_file():
            raise ValueError(f"person marker is not a regular file: {path}")
        markers.append(path)
    return markers


def _person_slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "unknown"


def validate(root, seeds, catalog, *, kits_root=None):
    """Validate marker uniqueness and existing-slot conflicts; return source-bound assignments."""
    root = pathlib.Path(root).resolve()
    pool = root / "Various"
    seed_folders = {pathlib.Path(folder).resolve(): name for name, folder, _files in seeds}
    marked = []
    if pool.is_dir():
        for folder in sorted(pool.iterdir(), key=lambda item: (item.name.casefold(), item.name)):
            if sandbox._is_reparse_point(folder):
                if folder.resolve() in seed_folders:
                    raise ValueError(f"{folder.name}: named source folder is a reparse point")
                continue
            if not folder.is_dir():
                continue
            markers = _marker_files(folder)
            if markers and folder.resolve() not in seed_folders:
                raise ValueError(f"{folder.name}: character marker has no incoming photos")
            marked.append((
                folder, seed_folders.get(folder.resolve(), folder.name), markers,
                _person_marker_files(folder) if markers else [],
            ))

    if not any(markers for _folder, _name, markers, _person_markers in marked):
        return []
    kits = character_kits(kits_root)
    existing = set()
    for person in catalog.get("people", {}).values():
        if person.get("mergedInto"):
            continue
        category, _, name = person.get("folder", "").partition("/")
        if category in CAST_CATEGORIES and name:
            existing.add(_key(name))
    for category in CAST_CATEGORIES:
        category_root = root / category
        if category_root.is_dir() and not sandbox._is_reparse_point(category_root):
            existing.update(
                _key(folder.name) for folder in category_root.iterdir()
                if folder.is_dir() and not sandbox._is_reparse_point(folder)
            )

    assignments, assigned = [], {}
    seed_names = {name.casefold() for name, _folder, _files in seeds}
    for folder, name, markers, person_markers in marked:
        if name.casefold() not in seed_names:
            continue
        if len(markers) > 1:
            raise ValueError(f"{name}: more than one x_ character marker")
        if not markers:
            continue
        if len(person_markers) > 1:
            raise ValueError(f"{name}: more than one z_ person marker")
        marker = markers[0]
        match = MARKER_NAME.fullmatch(marker.name)
        if not match:
            raise ValueError(f"{name}: invalid character marker filename {marker.name!r}")
        marker_key = _key(match.group(1))
        kit = kits.get(marker_key)
        if kit is None:
            raise ValueError(f"{name}: unknown character marker {marker.name}")
        if marker_key in assigned:
            raise ValueError(
                f"{kit['character']}: marked by both {assigned[marker_key]} and Various/{name}"
            )
        if marker_key in existing:
            raise ValueError(f"{name}: {kit['category']}/{kit['character']} is already cast")
        source = (pathlib.PurePosixPath("Various") / folder.name / marker.name).as_posix()
        person_marker = person_markers[0] if person_markers else None
        cast_folder = f"{kit['category']}/{kit['character']}"
        person_marker_name = person_marker.name if person_marker else f"z_{_person_slug(name)}.txt"
        assignments.append({
            "sourceFolder": f"Various/{name}",
            "personName": name,
            "sourceMarker": source,
            "markerSHA256": metadata.content_sha256(marker),
            "character": kit["character"],
            "category": kit["category"],
            "castFolder": cast_folder,
            "markerDestination": f"{cast_folder}/{marker.name}",
            "personMarker": (
                (pathlib.PurePosixPath("Various") / folder.name / person_marker.name).as_posix()
                if person_marker else None
            ),
            "personMarkerSHA256": metadata.content_sha256(person_marker) if person_marker else None,
            "personMarkerDestination": f"{cast_folder}/gallery/{person_marker_name}",
            "kit": kit["kit"],
            "kitSHA256": kit["kitSHA256"],
        })
        assigned[marker_key] = f"Various/{name}"
    return sorted(assignments, key=lambda row: (row["sourceFolder"].casefold(), row["sourceFolder"]))
