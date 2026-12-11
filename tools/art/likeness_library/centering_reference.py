"""Fixed, versioned centering references for likeness scoring.

Similarity scores subtract one mean face vector before comparing photos. A mean
taken from each run's own population moves every score when the mix of people
changes; in a narrow run one dominant identity collapses its own scores. Each
population instead uses one fixed reference:

* The repository registry (``data/art/likeness-centering/<name>.json``) holds
  named, versioned references, e.g. ``females-v1``.
* Each Universe pins one reference at creation in
  ``<library>/_likeness/centering-pin.json``: a registry name, or ``self``.
  With ``self`` the first run builds the reference from its own population
  (at least ``MIN_IDENTITIES`` named identities with ``MIN_PHOTOS`` usable
  photos each) and stores it with the library; later runs reuse it.
* References are never overwritten. Runs report drift and identity growth;
  rebuilding is a previewed, deliberate new version.

This module is also the launcher entry point: preview by default, ``--write``
creates a new registry version.
"""
import argparse
import collections
import datetime
import hashlib
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

REGISTRY = ROOT / "data" / "art" / "likeness-centering"
UNIVERSES = pathlib.Path(r"B:\Sovereign Territories Universes")
UNIVERSES_NAME = "sovereign territories universes"
LEGACY_WORKING = ("Sovereign Territories Sandbox", "Working")
PIN_FILE = "centering-pin.json"
SELF_FILE = "centering-reference.json"
SELF = "self"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
UNASSIGNED = "__unassigned__"
GROUP_CAP = 500
MIN_IDENTITIES = 20
MIN_PHOTOS = 5
DRIFT_NOTICE = 0.10
NAME = r"^[a-z0-9][a-z0-9-]*-v[0-9]+$"
BANDS = ((0.55, "green"), (0.30, "yellow"), (0.15, "orange"), (0.05, "red"))


def vector_sha256(vector):
    text = json.dumps([float(value) for value in vector], separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _normalized(vector):
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


def validate_record(record, label):
    """Return the record's vector after checking its shape and recorded hash."""
    vector = record.get("vector")
    if (
        record.get("schemaVersion") != 1 or not isinstance(vector, list)
        or len(vector) != record.get("dimensions") or not record.get("modelId")
        or vector_sha256(vector) != record.get("vectorSha256")
        or not np.isfinite(np.asarray(vector, float)).all()
    ):
        raise ValueError(f"{label}: centering reference is malformed or its vectorSha256 does not match")
    return np.asarray(vector, float)


def make_record(vector, version, model_id, provenance):
    values = [round(float(value), 8) for value in vector]
    return {
        "schemaVersion": 1, "version": version, "modelId": model_id, "dimensions": len(values),
        "vector": values, "vectorSha256": vector_sha256(values),
        "provenance": {
            "builtAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "weighting": "equal per named identity; unassigned usable faces as one group; SHA-256 de-duplicated",
            **provenance,
        },
    }


def write_new(path, record):
    """Create a reference file; an existing version is never replaced."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
        handle.write("\n")


def registry_names():
    return sorted(path.stem for path in REGISTRY.glob("*.json"))


def load_registry(name):
    path = REGISTRY / f"{name}.json"
    if not path.is_file():
        raise ValueError(f"centering reference {name!r} is not in the registry ({', '.join(registry_names()) or 'empty'})")
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("version") != name:
        raise ValueError(f"{path.name}: version {record.get('version')!r} does not match its file name")
    validate_record(record, path.name)
    return record


def in_universe(root):
    return any(part.casefold() == UNIVERSES_NAME for part in pathlib.Path(root).resolve().parts)


def library_name(root):
    root = pathlib.Path(root).resolve()
    if root.name.casefold() == "working" and root.parent.name.casefold() == LEGACY_WORKING[0].casefold():
        return root.parent.parent.name
    return root.name


def _likeness_dir(root):
    return pathlib.Path(root) / "_likeness"


def read_pin(root):
    path = _likeness_dir(root) / PIN_FILE
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("reference")


def write_pin(root, choice):
    """Record a Universe's reference choice once; it cannot be silently changed."""
    if choice != SELF:
        load_registry(choice)
    path = _likeness_dir(root) / PIN_FILE
    existing = read_pin(root)
    if existing is not None:
        if existing != choice:
            raise ValueError(f"{library_name(root)} already pins centering reference {existing!r}")
        return path
    write_new(path, {
        "schemaVersion": 1, "reference": choice,
        "pinnedAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    })
    return path


def resolve(root, requested=None):
    """Resolve a run's centering reference from the Universe pin and/or command line.

    Returns None only outside a Universe with nothing pinned or requested, where
    the legacy per-run mean still applies (tests and retired whole-library roots).
    """
    pinned = read_pin(root)
    if requested and pinned and requested != pinned:
        raise ValueError(f"--centering-reference {requested!r} differs from this Universe's pin {pinned!r}")
    choice = requested or pinned
    if choice is None:
        if in_universe(root):
            raise ValueError(
                "this Universe pins no centering reference; recreate it with --centering-reference NAME|self "
                f"(registry: {', '.join(registry_names()) or 'empty'})"
            )
        return None
    if choice != SELF:
        record = load_registry(choice)
        return {"choice": choice, "record": record, "vector": validate_record(record, choice)}
    path = _likeness_dir(root) / SELF_FILE
    if path.is_file():
        record = json.loads(path.read_text(encoding="utf-8"))
        return {"choice": SELF, "record": record, "vector": validate_record(record, str(path))}
    return {"choice": SELF, "record": None, "vector": None, "selfPath": path}


def group_vectors(entries):
    """Group (sha256, identity-or-None, vector) entries, de-duplicated and deterministic."""
    by_sha = {}
    for sha, identity, vector in entries:
        if sha not in by_sha or (by_sha[sha][0] is None and identity):
            by_sha[sha] = (identity, np.asarray(vector, float))
    groups = collections.defaultdict(list)
    for sha in sorted(by_sha):
        identity, vector = by_sha[sha]
        groups[identity or UNASSIGNED].append(vector)
    return groups


def balanced_mean(groups, cap=GROUP_CAP):
    return np.mean([np.mean(vectors[:cap], axis=0) for _, vectors in sorted(groups.items())], axis=0)


def qualifying_identities(groups):
    return sum(1 for key, vectors in groups.items() if key != UNASSIGNED and len(vectors) >= MIN_PHOTOS)


def build_self(groups, library, model_id):
    """Build a library's own reference; narrow populations must pin a registry entry instead."""
    qualifying = qualifying_identities(groups)
    if qualifying < MIN_IDENTITIES:
        raise ValueError(
            f"centering reference 'self' needs at least {MIN_IDENTITIES} named identities with "
            f"{MIN_PHOTOS}+ usable photos; this run has {qualifying}. Pin a registry reference instead "
            f"({', '.join(registry_names()) or 'empty'})"
        )
    return make_record(balanced_mean(groups), f"{library}-self-v1", model_id, {
        "library": library, "namedIdentities": qualifying,
        "unassignedPhotos": len(groups.get(UNASSIGNED, ())), "groupCap": GROUP_CAP,
    })


def run_record(resolved, record, groups, *, built_now=False):
    """Receipt evidence: which reference a run used, drift and identity growth."""
    population = balanced_mean(groups) if groups else None
    drift = None if population is None else round(float(np.linalg.norm(population - np.asarray(record["vector"]))), 4)
    built = (record.get("provenance") or {}).get("namedIdentities")
    now = qualifying_identities(groups)
    notices = []
    if drift is not None and drift > DRIFT_NOTICE:
        notices.append(f"population drift {drift:.3f} exceeds {DRIFT_NOTICE:.2f}; preview a rebuild")
    if built and now >= 2 * built:
        notices.append(f"named identities grew from {built} to {now}; preview a rebuild")
    return {
        "choice": resolved["choice"], "version": record["version"], "vectorSha256": record["vectorSha256"],
        "modelId": record["modelId"], "builtThisRun": built_now, "populationDrift": drift,
        "referenceNamedIdentities": built, "runNamedIdentities": now, "notices": notices,
    }


# -- launcher: build a registry version from kept Universes, preview its effect ------------

def working_root(universe):
    legacy = pathlib.Path(universe).joinpath(*LEGACY_WORKING)
    return legacy if legacy.is_dir() else pathlib.Path(universe)


def _identity(relative):
    parts = relative.parts
    if any(part.startswith("_") for part in parts) or len(parts) < 3:
        return False
    if parts[0] == "Various":
        return None
    if len(parts) == 4 and parts[2] == "gallery":
        return f"{parts[0]}/{parts[1]}"
    return False


def scan(universe, min_face):
    """Usable (sha256, identity, vector, modelId) rows of one Universe and its saved run mean."""
    working = working_root(universe)
    data = json.loads((working / "_likeness" / "general" / "cache.json").read_text(encoding="utf-8"))
    emb, stat = data.get("emb", {}), data.get("stat", {})
    rows = []
    for path in sorted(working.rglob("*")):
        if path.suffix.lower() not in IMAGE_SUFFIXES or not path.is_file():
            continue
        identity = _identity(path.relative_to(working))
        if identity is False:
            continue
        content = path.read_bytes()
        info, hit = path.stat(), stat.get(str(path))
        sha1 = hit[2] if hit and hit[:2] == [info.st_size, info.st_mtime_ns] else hashlib.sha1(content).hexdigest()
        measured = emb.get(sha1)
        if not measured or not measured.get("v") or measured.get("px", 0) < min_face:
            continue
        model = (measured.get("alignmentEvidence") or {}).get("modelId")
        rows.append((hashlib.sha256(content).hexdigest(), identity, np.asarray(measured["v"], float), model))
    return rows, data.get("centeringMean")


def _band(score):
    return next((name for minimum, name in BANDS if score >= minimum), "purple")


def _scores(rows, mean):
    """Leave-one-out own score, best rival score and A15 eligibility per photo."""
    grouped = collections.defaultdict(list)
    for sha, identity, vector, _ in rows:
        if identity:
            grouped[identity].append((sha, _normalized(vector - mean)))
    sums = {key: np.sum([vector for _, vector in items], axis=0) for key, items in grouped.items()}
    result = {}
    for key, items in grouped.items():
        if len(items) < 3:
            continue
        for sha, vector in items:
            own = float(vector @ _normalized(sums[key] - vector))
            rival = max((float(vector @ _normalized(total)) for other, total in sums.items()
                         if other != key and len(grouped[other]) >= 3), default=-1.0)
            result[sha] = (own, rival >= 0.55 and rival - own >= 0.15 and own < 0.30)
    return result


def change_preview(rows, current, candidate):
    """Own-band changes, voting-edge (orange/red) crossings and A15 differences."""
    before, after = _scores(rows, current), _scores(rows, candidate)
    shared = [sha for sha in before if sha in after]
    bands = sum(_band(before[sha][0]) != _band(after[sha][0]) for sha in shared)
    edge = sum((before[sha][0] >= 0.15) != (after[sha][0] >= 0.15) for sha in shared)
    a15 = sum(before[sha][1] != after[sha][1] for sha in shared)
    return len(shared), bands, edge, a15


def _current_reference(universe, run_mean):
    working = working_root(universe)
    try:
        resolved = resolve(working)
    except ValueError:
        resolved = None
    if resolved and resolved.get("vector") is not None:
        return resolved["record"]["version"], resolved["vector"]
    return ("saved run mean", np.asarray(run_mean, float)) if run_mean is not None else (None, None)


def _parser():
    parser = argparse.ArgumentParser(description="Build or preview a fixed likeness centering reference.")
    parser.add_argument("--version", required=True, help="new registry name, e.g. females-v1")
    parser.add_argument("--universe", action="append", required=True,
                        help="kept Universe name or path to include (repeatable)")
    parser.add_argument("--universes-root", type=pathlib.Path, default=UNIVERSES)
    parser.add_argument("--write", action="store_true", help="create the registry file (never overwrites)")
    return parser


def main(argv=None):
    import re

    from tools.art.likeness_library.policy import load_policy

    args = _parser().parse_args(argv)
    if not re.fullmatch(NAME, args.version):
        print(f"refusing: version must look like females-v1 (got {args.version!r})", file=sys.stderr)
        return 1
    target = REGISTRY / f"{args.version}.json"
    if target.exists():
        print(f"refusing: {target.relative_to(ROOT)} already exists; choose a new --version", file=sys.stderr)
        return 1
    universes = [pathlib.Path(name) if pathlib.Path(name).is_absolute() else args.universes_root / name
                 for name in args.universe]
    min_face = load_policy()["runtimeSettings"]["minFace"]
    entries, models, scanned = [], collections.Counter(), {}
    for universe in universes:
        rows, run_mean = scan(universe, min_face)
        scanned[universe] = (rows, run_mean)
        for sha, identity, vector, model in rows:
            models[model] += 1
            entries.append((sha, identity, vector))
    if len(models) != 1 or None in models:
        print(f"refusing: Universes must share one recorded face model: {dict(models)}", file=sys.stderr)
        return 1
    groups = group_vectors(entries)
    record = make_record(balanced_mean(groups), args.version, next(iter(models)), {
        "universes": sorted(universe.name for universe in universes),
        "namedIdentities": qualifying_identities(groups),
        "unassignedPhotos": len(groups.get(UNASSIGNED, ())), "groupCap": GROUP_CAP,
    })
    candidate = np.asarray(record["vector"])
    print(f"centering reference {args.version}: {record['dimensions']} dimensions, "
          f"{record['provenance']['namedIdentities']} named identities ({MIN_PHOTOS}+ photos), "
          f"{record['provenance']['unassignedPhotos']} unassigned; vectorSha256 {record['vectorSha256']}")
    print("effect per Universe versus what it uses now (photos, own-band changes, orange/red crossings, A15 differences):")
    for universe, (rows, run_mean) in scanned.items():
        label, current = _current_reference(universe, run_mean)
        if current is None:
            print(f"  {universe.name}: nothing to compare")
            continue
        photos, bands, edge, a15 = change_preview(rows, current, candidate)
        drift = float(np.linalg.norm(current - candidate))
        print(f"  {universe.name} (now: {label}, distance {drift:.3f}): {photos} photos, "
              f"{bands} band changes, {edge} voting-edge, {a15} A15")
    if not args.write:
        print(f"preview only; add --write to create {target.relative_to(ROOT)}")
        return 0
    write_new(target, record)
    print(f"wrote {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
