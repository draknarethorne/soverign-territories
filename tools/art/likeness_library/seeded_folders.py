"""Named intake folders: Various/<Name>/gallery holds photos the user knows are all one person.

The folder name is the identity. The whole folder is moved into that person's existing folder (one name match in a
general root), or into a new Prospects/<Name> (5+ photos) or Potentials/<Name>; face matching does not split it on the
way in. Artists are a separate domain and are never matched by name here.
"""
import hashlib
import pathlib
import re

from .engine import unassigned_home

PERSON_ROOTS = ("Angels", "Sisters", "Models", "Prospects", "Potentials")
BUCKETS = ("gallery", "review")
RESERVED = {"gallery", "review", "duplicates", "various"}
DERIVATIVE_ROOT = re.compile(r"\d+x\d+")


def is_seed_name(name):
    lowered = name.casefold()
    return not (
        lowered in RESERVED or DERIVATIVE_ROOT.fullmatch(lowered) or name.startswith(("_", "."))
        or lowered.startswith(("gallery_", "headshot_")) or "/" in name or "\\" in name
    )


def is_direct_named_source(relative):
    parts = pathlib.PurePosixPath(relative).parts
    return len(parts) == 3 and parts[0] == "Various" and is_seed_name(parts[1])


def bucket_images(folder, bucket, images, *, include_direct=False):
    paths = list(images(folder / bucket))
    if include_direct and bucket == "gallery":
        paths.extend(images(folder))
    return sorted(paths, key=lambda path: (str(path).casefold(), str(path)))


def seeded_folders(work, images, *, include_direct=False):
    """[(name, folder, {bucket: [paths]})] for every Various/<Name> that holds photos; images(path) lists a folder's photos."""
    pool = pathlib.Path(work) / "Various"
    if not pool.is_dir():
        return []
    found = []
    for folder in sorted((p for p in pool.iterdir() if p.is_dir()), key=lambda p: p.name.casefold()):
        if not is_seed_name(folder.name):
            continue
        files = {
            bucket: bucket_images(folder, bucket, images, include_direct=include_direct)
            for bucket in BUCKETS
        }
        if any(files.values()):
            found.append((folder.name, folder, files))
    return found


def select_seeded(seeds, names=()):
    """Resolve an explicit selection without silently ignoring missing or ambiguous names."""
    available = {}
    for seed in seeds:
        available.setdefault(seed[0].casefold(), []).append(seed)
    ambiguous = [key for key, values in available.items() if len(values) != 1]
    if ambiguous:
        raise ValueError("named folders have ambiguous case-insensitive names: " + ", ".join(sorted(ambiguous)))
    requested = [name.casefold() for name in names]
    if len(set(requested)) != len(requested):
        raise ValueError("named folder selection contains duplicate names")
    missing = [name for name, key in zip(names, requested) if key not in available]
    if missing:
        raise ValueError("selected named folder has no incoming photos: " + ", ".join(missing))
    selected = set(requested) if requested else set(available)
    return [seed for seed in seeds if seed[0].casefold() in selected]


def sha1(path):
    return hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()


def plan_seeded(seeds, existing_keys, rejected=lambda path: False):
    """Plan whole-folder moves for named seeds.

    existing_keys: general person folders such as 'Prospects/Mia'. Returns (plans, held) where each plan is
    {name, source, destination, new, photos: [(path, bucket)], skipped: [(path, reason)]}.
    """
    by_name = {}
    for key in existing_keys:
        root, _, name = key.partition("/")
        if root in PERSON_ROOTS and name and "/" not in name:
            by_name.setdefault(name.casefold(), []).append(key)
    plans, held = [], []
    for name, folder, files in seeds:
        same = sorted(by_name.get(name.casefold(), []))
        total = sum(len(paths) for paths in files.values())
        if len(same) > 1:
            held.append({"name": name, "source": f"Various/{name}", "photos": total,
                         "reason": f"name matches several people ({', '.join(same)}); rename the folder or merge them first"})
            continue
        photos, skipped = [], []
        for bucket in BUCKETS:
            for path in files[bucket]:
                if rejected(path):
                    skipped.append((path, "a recorded identity rejection; use reconcile or a staged action"))
                else:
                    photos.append((path, bucket))
        plans.append({
            "name": name, "source": f"Various/{name}",
            "destination": same[0] if same else unassigned_home(name, total),
            "new": not same, "photos": photos, "skipped": skipped,
        })
    return plans, held
