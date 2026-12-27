"""Identity-universe sandboxes: a small, disposable Sandbox Working built from verified evidence.

IU1 selects a named identity's related "universe" from the clean pre-rebase
inventory, the latest Sandbox placement and saved face vectors, then copies
byte-verified pre-rebase originals into a separate Universe root: flat
``Sovereign Territories Universes\\<name>`` (default; staging and retained
source sit beside it as ``<name>.universe-staging``/``<name>.universe-source``)
or a legacy ``...\\Sovereign Territories Sandbox\\Working``.
IU6 ``--mode empty`` creates the same valid layout with no photos.

Production and the main Sandbox are only read. Preview (the default) writes
nothing; ``--apply`` builds the new Working in a sibling staging folder and
renames it into place; ``--check`` rehashes every recorded copy.

Scores (documented in the report): each pre-rebase source is measured on its
sealed-preparation selected native, looked up in the engine cache by that
native's content digest (``engine.Cache.sha``). Vectors are centred with the
cache's saved ``centeringMean`` and normalised (``scoring.nz``), exactly as
``engine.Space`` does; centroids are normalised means of usable members
(``minFace`` from the policy). An identity joins at hop 1 when its centroid,
any member photo, or any seed photo against its centroid reaches the
``--expand-band`` minimum (default yellow) against the seed centroid/seed
photos. Scores compare distinct photos only: an identity whose pre-rebase
member now sits in the seed is included as ``shares-N-seed-photo(s)`` instead
of scoring that photo against itself. Hop 2 repeats from the hop-1 identities
at ``--hop2-band`` (default green). Various photos join when they reach the
band against the seed centroid. ``--include`` identities are hop-0 content;
only ``--seed`` photos are the expansion reference.

``--mode empty`` with ``--source-folder DIR`` copies every top-level image in
DIR (read-only) into ``Various/gallery`` with its name and times, verifies
each copy by SHA-256 and records a manifest; ``--check`` rehashes them.
``--source-various DIR`` instead reads a hand-sorted Various tree: ``DIR\\gallery``
and ``DIR\\Various`` (including direct images and its optional ``gallery``)
become ``Various/gallery``; every other ``DIR\\<Name>`` (or its ``gallery``)
becomes protected named intake ``Various/<Name>/gallery``. The combined unnamed
pool rejects case-insensitive filename collisions.

``--mode current`` starts from a rebased Sandbox Working. It retains the
requested current identity folders, scored rivals, and every incompletely
measured candidate as an explicit conservative hold, then closes supported
catalogue dependencies. Only normal single-face-quality Gallery photos vote
in centroids. It preserves current folder contents, retained preparation,
local catalogue, preparation/cache and matching Sandbox-local selections.
Unsupported metadata stops rather than silently shrinking the rival population.
"""
import argparse
import base64
import collections
import datetime
import hashlib
import html
import io
import json
import os
import pathlib
import re
import shutil
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
for _path in (ROOT, ROOT / "tools" / "art", ROOT / "tools" / "workflows"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
if not __package__:
    __package__ = "tools.art.likeness_library"

from tools.art.likeness_library import centering_reference, engine, metadata, sandbox  # noqa: E402
from tools.art.likeness_library.policy import effective_settings, load_policy  # noqa: E402
from tools.art.likeness_library.scoring import nz  # noqa: E402
from tools.workflows import comfy_workflows as cw  # noqa: E402

SCHEMA_VERSION = 1
MANIFEST_KIND = "identity-universe-sandbox"
UNIVERSE_REPORTS = ("library", "universe")
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
BANDS = ("green", "yellow", "orange")
LOWER_BAND = {"green": "yellow", "yellow": "orange", "orange": None}
SOURCE_STATUSES = ("eligible", "same-content-nonvoting", "confirmed-no-face-junk", "duplicate-archive")
# Universe-local centering state is written after creation and never copied from a source.
CENTERING_STATE = (
    f"_likeness/{centering_reference.PIN_FILE}", f"_likeness/{centering_reference.SELF_FILE}",
)
STAGING_SUFFIX = ".universe-staging"
SOURCE_SUFFIX = ".universe-source"
IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".bmp"})
PRISTINE = "Universe-Source"
CHUNK = 1024 * 1024
THUMB = (96, 120)

# Read-only evidence defaults, relative to the configured main Sandbox. Every
# one can be overridden on the command line.
PRE_WORKING = "Working-before-post-intake-fresh-20261122-01"
PRE_RECEIPT = "_reports/runs/normal-rebase-simple-newpc-lean-20261121-03.json"
PRE_BACKUP = "_backup/library-20261121-020152"
CURRENT_RECEIPT = "_reports/runs/normal-rebase-feedback-rebase-20261122-02.json"
CURRENT_REVIEW = "_reports/library/people_gallery_review.html"
CACHE = "_likeness/general/simple-newpc-lean-20261121-03-cache.json"
FACE_EVIDENCE = "_likeness/general/face-evidence"
PREPARATION = (
    "_reports/runs/normal-rebase-simple-newpc-lean-20261120-02-preview/preparation/inputs"
    "/_reports/preparation/selected"
)
PREPARATION_SHA256 = "3545dd20e4c9b8df4972041590116cfcb46111011eb9b1a20dcd8413966cf0dc"


class UniverseError(ValueError):
    """A refused universe operation; nothing beyond staging was written."""


# ----------------------------------------------------------------- utilities

def _sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def _copy_verified(source, destination, expected=None):
    """Stream-copy with a read hash, preserve times, then rehash the copy."""
    source, destination = pathlib.Path(source), pathlib.Path(destination)
    if sandbox._is_reparse_point(source) or not source.is_file():
        raise UniverseError(f"refusing missing or linked source: {source}")
    if destination.exists():
        raise UniverseError(f"refusing to overwrite: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with source.open("rb") as reader, destination.open("xb") as writer:
        for block in iter(lambda: reader.read(CHUNK), b""):
            digest.update(block)
            writer.write(block)
    shutil.copystat(source, destination)
    value = digest.hexdigest()
    if expected is not None and value != expected:
        raise UniverseError(f"source bytes differ from the recorded SHA-256: {source}")
    if _sha256(destination) != value:
        raise UniverseError(f"copy verification failed: {destination}")
    return value, destination.stat().st_size


def _overlaps(first, second):
    first, second = pathlib.Path(first).resolve(), pathlib.Path(second).resolve()
    return first == second or first in second.parents or second in first.parents


def _in_universe_area(path, out_root):
    """Whether ``path`` overlaps the new Universe, its staging or its retained source.

    A legacy Universe owns its whole ``Sovereign Territories Sandbox`` folder;
    a flat one owns only its three siblings, so other Universes remain usable sources.
    """
    out_root = pathlib.Path(out_root)
    if not sandbox.is_flat_universe_path(out_root):
        return _overlaps(path, out_root.parent)
    return any(_overlaps(path, area) for area in (out_root, *sibling_paths(out_root)))


def _identity_name(key):
    return key.split("/", 1)[1] if "/" in key else key


def _band_minimum(policy, band):
    try:
        return float(policy["scoreBands"][band]["minimum"])
    except (KeyError, TypeError, ValueError) as exc:
        raise UniverseError(f"policy scoreBands has no {band} minimum") from exc


def default_paths(cfg):
    working = pathlib.Path(cw.sandbox_work_root(cfg))
    main = working.parent
    pre = main / PRE_WORKING
    return {
        "mainSandbox": main,
        "preReceipt": pre / PRE_RECEIPT,
        "currentReceipt": working / CURRENT_RECEIPT,
        "currentReview": working / CURRENT_REVIEW,
        "cache": working / CACHE,
        "faceEvidence": working / FACE_EVIDENCE,
        "preparation": working / PREPARATION,
        "originals": [main / "Source", pre / PRE_BACKUP],
        "universes": main.parent / "Sovereign Territories Universes",
    }


def validate_out_root(out_root, cfg, *, main_sandbox=None, allow_current=False):
    """A Universe root (flat ``Universes\\<name>`` or legacy Sandbox Working) outside Production and the main Sandbox.

    Production is the current library, which may itself be a flat Universe; new
    sibling Universes are allowed, but none may overlap it or its staging and
    retained-source siblings. ``allow_current`` admits the current library itself
    for read-only checks.
    """
    path = pathlib.Path(out_root).expanduser()
    if not path.is_absolute():
        raise UniverseError("--out-root must be absolute")
    if not sandbox.is_sandbox_working_path(path):
        raise UniverseError("--out-root must be 'Sovereign Territories Universes\\<name>' "
                            "or end with 'Sovereign Territories Sandbox\\Working'")
    for candidate in (path, *path.parents):
        if sandbox._is_reparse_point(candidate):
            raise UniverseError(f"refusing linked out-root component: {candidate}")
    main = pathlib.Path(main_sandbox or pathlib.Path(cw.sandbox_work_root(cfg)).parent)
    production = pathlib.Path(cw.production_root(cfg))
    if _overlaps(path.parent, main):
        raise UniverseError(f"universe Sandbox must be outside the main Sandbox: {main}")
    current = allow_current and path.resolve() == production.resolve()
    if not current and _in_universe_area(production, path):
        raise UniverseError(f"universe Sandbox must be outside Production: {production}")
    if any(parent.name.casefold() == "sovereign territories" for parent in path.parents):
        raise UniverseError("universe Sandbox must not be inside a Production library")
    return path.resolve()


def sibling_paths(out_root):
    """Staging and retained-source folders for a Universe root.

    Flat Universes keep them beside the library as ``<name>.universe-staging``
    and ``<name>.universe-source``; legacy ones sit beside ``Working``.
    """
    out_root = pathlib.Path(out_root)
    staging = out_root.parent / (out_root.name + STAGING_SUFFIX)
    if sandbox.is_flat_universe_path(out_root):
        return staging, out_root.parent / (out_root.name + SOURCE_SUFFIX)
    return staging, out_root.parent / PRISTINE


def recorded_path(out_root, recorded):
    """Map a manifest path (``Working/...`` or ``Universe-Source/...``) to its file."""
    first, *rest = pathlib.PurePosixPath(recorded).parts
    if first == "Working":
        return pathlib.Path(out_root).joinpath(*rest)
    if first == PRISTINE:
        return sibling_paths(out_root)[1].joinpath(*rest)
    raise UniverseError(f"unexpected universe manifest path: {recorded}")


# ------------------------------------------------------------------ evidence

def load_pre_rows(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if data.get("kind") != "normal-rebase-receipt" or data.get("status") != "applied":
        raise UniverseError(f"pre-rebase inventory is not an applied rebase receipt: {path}")
    rows = data.get("plan", {}).get("sourceRows") or data.get("sourceRows")
    if not isinstance(rows, list) or not rows:
        raise UniverseError("pre-rebase receipt has no sourceRows")
    return rows


def load_review_records(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    match = re.search(r'<script[^>]*id="review-data"[^>]*>(.*?)</script>', text, re.S)
    if not match:
        raise UniverseError(f"no review-data block in {path}")
    records = json.loads(match.group(1))
    if not isinstance(records, list):
        raise UniverseError("review-data is not a list of records")
    return records


def load_current_moves(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if data.get("kind") != "normal-rebase-receipt" or data.get("status") != "applied":
        raise UniverseError(f"current state is not an applied rebase receipt: {path}")
    return data.get("moves", [])


def _folder_of(relative):
    parts = pathlib.PurePosixPath(relative).parts
    if len(parts) >= 3 and parts[-2] in ("gallery", "review"):
        return "/".join(parts[:-2]), parts[-2]
    return "/".join(parts[:-1]), None


def current_placements(records, moves):
    """photoId -> current folder/bucket/score; Review data wins over receipt moves."""
    placements = {}
    for move in moves:
        folder, bucket = _folder_of(move["destination"])
        placements[move["photoId"]] = {
            "folder": folder, "bucket": (bucket or "").capitalize() or None,
            "score": None, "closest": [], "evidence": "latest-receipt-move",
        }
    for record in records:
        photo_id = record.get("photoId")
        if not photo_id:
            continue
        placements[photo_id] = {
            "folder": record.get("folder"), "bucket": record.get("bucket"),
            "score": record.get("score"),
            "closest": [
                {"folder": row.get("folder"), "score": row.get("score")}
                for row in (record.get("closestMatches") or [])[:3]
            ],
            "evidence": "review-data",
        }
    return placements


def load_preparation(output, expected_sha256):
    output = pathlib.Path(output)
    manifest = output / "manifest.json"
    if _sha256(manifest) != expected_sha256:
        raise UniverseError("sealed preparation manifest SHA-256 differs from the requested seal")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    by_hash = collections.defaultdict(list)
    for row in data["photos"]:
        by_hash[row["sourceSha256"]].append(row)
    return data, by_hash


def selected_relative(row):
    """The selected native's relative path (same rule as clean_preparation.selected_path).

    Bytes are not rehashed here; preview scoring trusts the engine cache's
    stat-bound digest, and apply/rebase rehash every copied artifact.
    """
    use = row.get("recommendation", {}).get("use", "none")
    if use in ("original", "none"):
        return row["retained"]
    variant = row["variants"].get(use)
    if not variant:
        raise UniverseError(f"recommended preparation output is missing: {row['source']}")
    return variant["path"]


class Vectors:
    """Centred, normalised cache vectors for pre-rebase rows."""

    def __init__(self, cache, preparation_output, preparation_rows, min_face):
        self.cache = cache
        self.output = pathlib.Path(preparation_output)
        self.rows = preparation_rows
        self.min_face = min_face
        mean = cache.centering_mean
        self.mean = np.asarray(mean, float) if mean is not None else None
        self.mean_source = "cache centeringMean" if mean is not None else None
        self._vectors = {}

    def measure(self, sources):
        raw = {}
        for source in sources:
            row = self.rows.get(source)
            if row is None:
                continue
            native = self.output.joinpath(*pathlib.PurePosixPath(selected_relative(row)).parts)
            if not native.is_file():
                continue
            data = self.cache.emb.get(self.cache.sha(native)) or {}
            if data.get("v") and data.get("px", 0) >= self.min_face:
                raw[source] = np.asarray(data["v"], float)
        if self.mean is None:
            if not raw:
                raise UniverseError("no usable cached vectors and no saved centering mean")
            self.mean = np.mean(list(raw.values()), axis=0)
            self.mean_source = "mean of usable pre-rebase vectors (cache had no centeringMean)"
        self._vectors = {source: nz(value - self.mean) for source, value in raw.items()}
        return self._vectors

    def get(self, source):
        return self._vectors.get(source)


def _centroid(vectors):
    vectors = [vector for vector in vectors if vector is not None]
    return nz(np.mean(vectors, axis=0)) if vectors else None


def _relation(members, centroid, ref_members, ref_centroid):
    """Best of centroid-centroid, member->reference centroid, reference member->centroid."""
    best = (None, None)
    if centroid is not None and ref_centroid is not None:
        best = max(best, (float(centroid @ ref_centroid), "centroid"), key=_score_key)
    if ref_centroid is not None and members:
        value = max(float(vector @ ref_centroid) for vector in members)
        best = max(best, (value, "member-vs-seed-centroid"), key=_score_key)
    if centroid is not None and ref_members:
        value = max(float(vector @ centroid) for vector in ref_members)
        best = max(best, (value, "seed-member-vs-centroid"), key=_score_key)
    return best


def _score_key(pair):
    return -2.0 if pair[0] is None else pair[0]


def select_current_rivals(records, measurements, seeds, minimum, known_folders=None):
    """Score only fully reference-eligible identities; retain uncertainty as holds."""
    if not isinstance(minimum, (int, float)) or not np.isfinite(minimum) or not -1 <= minimum <= 1:
        raise UniverseError("rival minimum must be a cosine score")
    by_owner = collections.defaultdict(list)
    seen_sources = set()
    seen_photo_ids = {}
    dimensions = set()
    quality_evidence = []
    for row in records:
        folder, bucket, name = row.get("folder"), row.get("bucket"), row.get("name")
        if (not isinstance(folder, str) or not folder or not isinstance(bucket, str)
                or bucket.casefold() not in ("gallery", "review")
                or not isinstance(name, str) or not name or pathlib.PurePosixPath(name).name != name
                or "\\" in name or ":" in name):
            raise UniverseError(f"unsupported current review record: {row!r}")
        bucket = bucket.casefold()
        source = (pathlib.PurePosixPath(folder) / bucket / name).as_posix()
        if source in seen_sources:
            raise UniverseError(f"duplicate current review record: {source}")
        seen_sources.add(source)
        photo_id = row.get("photoId")
        if folder != "Various":
            if not isinstance(photo_id, str) or not photo_id:
                raise UniverseError(f"{source}: current rival record has no stable photo ID")
        if isinstance(photo_id, str) and photo_id:
            previous = seen_photo_ids.get(photo_id)
            if previous is not None:
                raise UniverseError(f"{photo_id}: ambiguous current review records: {previous} and {source}")
            seen_photo_ids[photo_id] = source
        measurement = measurements.get(source) or {
            "vector": None, "faces": None, "px": None, "f2": None,
            "vectorAvailable": False, "referenceEligible": False,
            "reasons": ["current measurement evidence is missing"],
        }
        vector = measurement.get("vector")
        eligible = measurement.get("referenceEligible") is True and vector is not None
        if folder != "Various":
            quality_evidence.append({
                "source": source, "folder": folder, "bucket": bucket, "photoId": photo_id,
                "faces": measurement.get("faces"), "px": measurement.get("px"),
                "f2": measurement.get("f2"), "vectorAvailable": measurement.get("vectorAvailable") is True,
                "referenceEligible": eligible,
                "reasons": list(measurement.get("reasons") or ()),
            })
        if vector is not None:
            vector = np.asarray(vector, dtype=float)
            if vector.ndim != 1 or not np.isfinite(vector).all() or not np.linalg.norm(vector):
                raise UniverseError(f"{source}: invalid rival vector")
            dimensions.add(vector.shape)
            vector = nz(vector)
        by_owner[folder].append((source, bucket, vector, eligible, measurement))
    if len(dimensions) > 1:
        raise UniverseError("current rival vectors have inconsistent dimensions")
    missing = set(seeds) - set(by_owner)
    if missing:
        raise UniverseError("missing current seed identities: " + ", ".join(sorted(missing)))
    if "Various" in seeds:
        raise UniverseError("Various is not a named current seed identity")
    seed_vectors = {}
    seed_reference_sources = set()
    for seed in sorted(set(seeds)):
        members = [
            vector for source, bucket, vector, eligible, _measurement in by_owner[seed]
            if bucket == "gallery" and eligible and vector is not None
        ]
        if not members:
            raise UniverseError(
                f"{seed}: no quality-eligible single-face current Gallery references"
            )
        seed_reference_sources.update(
            source for source, bucket, vector, eligible, _measurement in by_owner[seed]
            if bucket == "gallery" and eligible and vector is not None
        )
        seed_vectors[seed] = members
    selected, checks, quality_holds = [], [], []
    for owner, rows in sorted(by_owner.items()):
        if owner in seed_vectors or owner == "Various":
            continue
        uncertain = [
            {"source": source, "reasons": list(measurement.get("reasons") or ["not reference-eligible"])}
            for source, _bucket, _vector, eligible, measurement in rows if not eligible
        ]
        if uncertain:
            quality_holds.append({
                "folder": owner, "reason": "one or more photos lack normal single-face reference quality",
                "photos": uncertain,
            })
            continue
        members = [vector for _source, _bucket, vector, _eligible, _measurement in rows if vector is not None]
        if not members:
            quality_holds.append({
                "folder": owner, "reason": "no scoreable current photo measurements", "photos": [],
            })
            continue
        gallery = [
            vector for _source, bucket, vector, _eligible, _measurement in rows
            if bucket == "gallery" and vector is not None
        ]
        own_centroid = _centroid(gallery)
        scores = []
        for seed, reference in seed_vectors.items():
            score, basis = _relation(members, own_centroid, reference, _centroid(reference))
            pairs = np.stack(members) @ np.stack(reference).T
            pair_score = float(np.max(pairs))
            if score is None or pair_score > score:
                score, basis = pair_score, "member-vs-seed-member"
            scores.append({"seed": seed, "score": score, "basis": basis})
        best = max(scores, key=lambda row: (row["score"], row["seed"]))
        check = {
            "folder": owner, "score": best["score"], "basis": best["basis"], "seed": best["seed"],
            "seedScores": scores, "selected": any(row["score"] >= minimum for row in scores),
        }
        checks.append(check)
        if check["selected"]:
            selected.append(check)
    known = set(known_folders or ())
    unlisted = set(by_owner) - known - {"Various"} if known_folders is not None else set()
    if unlisted:
        raise UniverseError("current review folders missing from catalogue: " + ", ".join(sorted(unlisted)))
    missing_review = known - set(by_owner) - set(seeds)
    quality_holds.extend(
        {"folder": folder, "reason": "no current review records; rival status is unknown", "photos": []}
        for folder in sorted(missing_review)
    )
    seeded = set(seeds)
    for evidence in quality_evidence:
        if evidence["folder"] in seeded:
            evidence["referenceRole"] = (
                "seed-gallery-reference" if evidence["source"] in seed_reference_sources
                else "seed-retained-nonreference"
            )
        elif any(item["folder"] == evidence["folder"] for item in quality_holds):
            evidence["referenceRole"] = "conservative-quality-hold"
        else:
            evidence["referenceRole"] = "scored-candidate"
    key = lambda row: (-row["score"], row["folder"])
    return (
        sorted(selected, key=key), sorted(checks, key=key),
        sorted(quality_holds, key=lambda row: row["folder"]),
        sorted(quality_evidence, key=lambda row: row["source"]),
        {seed: sorted(source for source in seed_reference_sources if source.startswith(seed + "/"))
         for seed in sorted(seeds)},
    )


def current_catalogue_subset(catalog, records, folders):
    """Keep selected identities and the catalogue dependencies they require."""
    metadata.validate_catalog(catalog)
    if catalog.get("actions"):
        raise UniverseError("current-state subset requires explicit action dependency support")
    by_id = collections.defaultdict(list)
    for row in records:
        if row.get("photoId"):
            by_id[row["photoId"]].append((row["folder"], row.get("bucket"), row.get("name")))
    people = catalog["people"]
    selected_folders = set(folders)
    selected_people = {pid for pid, person in people.items() if person["folder"] in selected_folders}
    missing_folders = selected_folders - {people[pid]["folder"] for pid in selected_people}
    if missing_folders:
        raise UniverseError("current folders missing catalogue identities: " + ", ".join(sorted(missing_folders)))
    selected_photos = {row["photoId"] for row in records
                       if row.get("photoId") and row["folder"] in selected_folders}
    if any(not row.get("photoId") for row in records if row.get("folder") in selected_folders):
        raise UniverseError("selected current identity has a photo without a stable catalogue photo ID")
    previous = None
    while previous != (len(selected_folders), len(selected_people), len(selected_photos)):
        previous = (len(selected_folders), len(selected_people), len(selected_photos))
        for pid in list(selected_people):
            person = people[pid]
            if person.get("mergedInto"):
                selected_people.add(person["mergedInto"])
        for photo_id in list(selected_photos):
            matches = by_id.get(photo_id, ())
            folders_for_photo = {row[0] for row in matches}
            sources_for_photo = {(row[0], row[1], row[2]) for row in matches}
            if len(folders_for_photo) != 1 or len(sources_for_photo) != 1:
                raise UniverseError(f"{photo_id}: missing or ambiguous current catalogue dependency")
            selected_folders.update(folders_for_photo)
            photo = catalog["photos"].get(photo_id, {})
            selected_people.update(photo.get("rejectedPersonIds", ()))
            membership = photo.get("membership") or {}
            if membership.get("personId"):
                selected_people.add(membership["personId"])
            selected_people.update(membership.get("sourcePersonIds", ()))
        for pid in selected_people:
            if pid not in people:
                raise UniverseError(f"{pid}: missing current catalogue identity dependency")
            person = people[pid]
            if not person.get("mergedInto"):
                selected_folders.add(person["folder"])
        selected_people.update(pid for pid, person in people.items() if person["folder"] in selected_folders)
        for row in records:
            if row["folder"] not in selected_folders:
                continue
            photo_id = row.get("photoId")
            if not photo_id or photo_id not in catalog["photos"]:
                raise UniverseError("selected current photo is missing its stable catalogue record")
            selected_photos.add(photo_id)
    subset = {
        **{key: value for key, value in catalog.items() if key not in ("people", "photos")},
        "people": {key: value for key, value in people.items() if key in selected_people},
        "photos": {key: value for key, value in catalog["photos"].items() if key in selected_photos},
    }
    metadata.validate_catalog(subset)
    return subset, selected_folders


# ----------------------------------------------------------------- selection

def resolve_names(requested, known):
    """Map CATEGORY/Name requests onto known identity keys (casefold, then name only)."""
    by_key = collections.defaultdict(set)
    by_name = collections.defaultdict(set)
    for key in known:
        by_key[key.casefold()].add(key)
        by_name[_identity_name(key).casefold()].add(key)
    resolved, missing = {}, []
    for request in requested:
        exact = sorted(by_key.get(request.casefold(), ()))
        matches = exact or sorted(by_name.get(_identity_name(request).casefold(), ()))
        if matches:
            resolved[request] = matches
        else:
            missing.append(request)
    return resolved, missing


def select_universe(pre_rows, placements, preparation_by_hash, vectors_factory, policy, *,
                    seeds, includes, band="yellow", hop2_band=None, hops=1, max_photos=1500):
    """Deterministic universe selection; returns the plan without touching disk."""
    if hops not in (0, 1, 2):
        raise UniverseError("--hops must be 0, 1 or 2")
    band_min = _band_minimum(policy, band)
    hop2_band = hop2_band or "green"
    hop2_min = _band_minimum(policy, hop2_band)
    lower = LOWER_BAND[band]
    lower_min = _band_minimum(policy, lower) if lower else None

    rows = [row for row in pre_rows if row.get("sourceStatus") in SOURCE_STATUSES]
    by_photo = collections.defaultdict(list)
    for row in rows:
        by_photo[row["photoId"]].append(row)

    def current_of(row):
        return placements.get(row["photoId"]) or {}

    owners = sorted({row["owner"] for row in rows})
    current_folders = sorted({value["folder"] for value in placements.values() if value.get("folder")})
    known = sorted(set(owners) | set(current_folders))
    seed_map, seed_missing = resolve_names(seeds, known)
    include_map, include_missing = resolve_names(includes, known)
    seed_keys = sorted({key for keys in seed_map.values() for key in keys})
    include_keys = sorted({key for keys in include_map.values() for key in keys} - set(seed_keys))
    if seeds and not seed_keys:
        raise UniverseError(f"no seed identity found: {', '.join(seeds)}")

    reasons = collections.defaultdict(list)
    hop_of = {}

    def add(row, reason, hop):
        if reason not in reasons[row["source"]]:
            reasons[row["source"]].append(reason)
        hop_of[row["source"]] = min(hop, hop_of.get(row["source"], hop))

    for label, keys, hop in (("seed", seed_keys, 0), ("include", include_keys, 0)):
        lowered = {key.casefold() for key in keys}
        for row in rows:
            if row["owner"].casefold() in lowered:
                add(row, f"{label}-original-owner:{row['owner']}", hop)
            folder = (current_of(row).get("folder") or "")
            if folder.casefold() in lowered:
                add(row, f"{label}-current-placement:{folder}/{current_of(row).get('bucket')}", hop)

    vectors = vectors_factory([row["source"] for row in rows])
    seed_sources = [row["source"] for row in rows if any(r.startswith("seed-") for r in reasons.get(row["source"], ()))]
    seed_members = [vectors.get(source) for source in seed_sources if vectors.get(source) is not None]
    seed_centroid = _centroid(seed_members)

    identity_members = collections.defaultdict(list)
    for row in rows:
        if row["group"] != "Various":
            identity_members[row["owner"]].append(row)
    centroids = {
        owner: _centroid([vectors.get(row["source"]) for row in members])
        for owner, members in identity_members.items()
    }
    universe_keys = {key.casefold() for key in seed_keys + include_keys}
    identities = []
    for key in seed_keys:
        identities.append({"identity": key, "hop": 0, "reason": "seed", "bestScore": None,
                           "scoreBasis": None, "via": None})
    for key in include_keys:
        identities.append({"identity": key, "hop": 0, "reason": "user-include", "bestScore": None,
                           "scoreBasis": None, "via": None})

    candidates = []
    interesting = []
    seed_source_set = set(seed_sources)
    shared_owner = {}
    if hops >= 1 and seed_centroid is not None:
        relations = {}
        for owner, members in identity_members.items():
            if owner.casefold() in universe_keys:
                continue
            # A photo that is both a seed photo (it now sits in the seed) and a
            # member of this identity would score 1.0 against itself; scores
            # compare only distinct photos, and the shared photo is recorded.
            shared = {row["source"] for row in members} & seed_source_set
            member_vectors = [vectors.get(row["source"]) for row in members
                              if row["source"] not in shared and vectors.get(row["source"]) is not None]
            reference = [vectors.get(source) for source in seed_sources
                         if source not in shared and vectors.get(source) is not None]
            own_centroid = _centroid([vectors.get(row["source"]) for row in members if row["source"] not in shared])
            score, basis = _relation(member_vectors, own_centroid, reference, _centroid(reference))
            if shared and (score is None or score < band_min):
                shared_owner[owner] = len(shared)
                basis = f"shares-{len(shared)}-seed-photo(s)"
            relations[owner] = (score, basis)

        def sort_value(owner):
            return relations[owner][0] if relations[owner][0] is not None else -1.0

        hop1 = sorted(
            (owner for owner, (score, _basis) in relations.items()
             if owner in shared_owner or (score is not None and score >= band_min)),
            key=lambda owner: (-sort_value(owner), owner),
        )
        for owner in hop1:
            candidates.append((1, -sort_value(owner), owner, relations[owner][1], "seed"))
        if lower_min is not None:
            interesting = sorted(
                ({"identity": owner, "bestScore": round(score, 4), "scoreBasis": basis,
                  "band": lower, "photos": len(identity_members[owner])}
                 for owner, (score, basis) in relations.items()
                 if owner not in shared_owner and score is not None and lower_min <= score < band_min),
                key=lambda row: (-row["bestScore"], row["identity"]),
            )
        if hops >= 2:
            taken = set(hop1) | {key for key in identity_members if key.casefold() in universe_keys}
            second = {}
            for via in hop1:
                via_members = [vectors.get(row["source"]) for row in identity_members[via]
                               if vectors.get(row["source"]) is not None]
                for owner, members in identity_members.items():
                    if owner in taken:
                        continue
                    member_vectors = [vectors.get(row["source"]) for row in members
                                      if vectors.get(row["source"]) is not None]
                    score, basis = _relation(member_vectors, centroids[owner], via_members, centroids[via])
                    if score is not None and score >= hop2_min and (
                        owner not in second or score > second[owner][0]
                    ):
                        second[owner] = (score, basis, via)
            for owner, (score, basis, via) in sorted(second.items(), key=lambda item: (-item[1][0], item[0])):
                candidates.append((2, -score, owner, basis, via))
        for row in rows:
            if row["group"] != "Various" or row["source"] in reasons:
                continue
            vector = vectors.get(row["source"])
            if vector is not None:
                score = float(vector @ seed_centroid)
                if score >= band_min:
                    candidates.append((1, -score, row["source"], "various-vs-seed-centroid", "seed"))

    # Hop-0 content first, then bounded expansion in (hop, score) order.
    def coverage(row):
        return row["sourceHash"] in preparation_by_hash

    def chosen_sources():
        return {source for source in reasons}

    bounded_out = []
    candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    by_source = {row["source"]: row for row in rows}
    for hop, negative, key, basis, via in candidates:
        best = round(-negative, 4) if negative < 1.0 else None  # None: no distinct usable vectors
        if key in identity_members:
            members = identity_members[key]
            new = [row for row in members if row["source"] not in reasons]
            if len(chosen_sources()) + len(new) > max_photos:
                bounded_out.append({"identity": key, "hop": hop, "bestScore": best,
                                    "photos": len(members)})
                continue
            identities.append({"identity": key, "hop": hop, "reason": f"hop{hop}-{basis}",
                               "bestScore": best, "scoreBasis": basis, "via": via,
                               "sharedSeedPhotos": shared_owner.get(key, 0)})
            for row in members:
                add(row, f"hop{hop}-identity:{key}", hop)
        else:
            if len(chosen_sources()) + 1 > max_photos:
                bounded_out.append({"photo": key, "hop": hop, "bestScore": round(-negative, 4)})
                continue
            add(by_source[key], f"hop{hop}-various:{round(-negative, 4)}", hop)

    # Content-level dedupe and preparation coverage.
    photos, excluded = [], []
    by_hash = collections.defaultdict(list)
    for source in reasons:
        by_hash[by_source[source]["sourceHash"]].append(by_source[source])
    status_rank = {status: index for index, status in enumerate(SOURCE_STATUSES)}
    for digest, group in sorted(by_hash.items()):
        group.sort(key=lambda row: (status_rank[row["sourceStatus"]], row["source"].casefold()))
        keeper = group[0]
        for other in group[1:]:
            excluded.append({"source": other["source"], "photoId": other["photoId"],
                             "reason": f"identical content kept once as {keeper['source']}"})
        if not coverage(keeper):
            excluded.append({"source": keeper["source"], "photoId": keeper["photoId"],
                             "reason": "no sealed-preparation row for this content; reuse would fail"})
            continue
        current = current_of(keeper)
        vector = vectors.get(keeper["source"])
        merged = []
        for row in group:
            merged.extend(reason for reason in reasons[row["source"]] if reason not in merged)
        photos.append({
            "photoId": keeper["photoId"], "preSource": keeper["source"],
            "sourceSha256": digest, "originalOwner": keeper["owner"],
            "preBucket": keeper["bucket"], "preStatus": keeper["sourceStatus"],
            "originalName": pathlib.PurePosixPath(keeper["source"]).name,
            "currentFolder": current.get("folder"), "currentBucket": current.get("bucket"),
            "currentScore": current.get("score"), "currentEvidence": current.get("evidence"),
            "currentClosest": current.get("closest", []),
            "hop": min(hop_of[row["source"]] for row in group),
            "reasons": merged,
            "seedScore": None if vector is None or seed_centroid is None else round(float(vector @ seed_centroid), 4),
            "usableVector": vector is not None,
        })
    # Same stable ID with different bytes cannot coexist in one blank Various.
    by_id = collections.defaultdict(list)
    for photo in photos:
        by_id[photo["photoId"]].append(photo)
    for photo_id, group in by_id.items():
        if len(group) > 1:
            group.sort(key=lambda row: (row["hop"], row["preStatus"] != "eligible", row["preSource"].casefold()))
            for other in group[1:]:
                photos.remove(other)
                excluded.append({"source": other["preSource"], "photoId": photo_id,
                                 "reason": f"same photo ID with different content; kept {group[0]['preSource']}"})
    photos.sort(key=lambda row: row["preSource"].casefold())
    return {
        "seeds": seed_map, "includes": include_map,
        "notFound": seed_missing + include_missing,
        "band": band, "bandMinimum": band_min, "hop2Band": hop2_band, "hop2Minimum": hop2_min,
        "hops": hops, "maxPhotos": max_photos,
        "centering": vectors.mean_source,
        "seedVectorCount": len(seed_members),
        "identities": identities, "interestingNotIncluded": interesting,
        "boundedOut": bounded_out, "excluded": sorted(excluded, key=lambda row: row["source"]),
        "photos": photos,
    }


def assign_destinations(photos, mode, seed_names=()):
    """Every photo goes to Various/gallery under its original name; collisions get _uN."""
    taken = set()
    for photo in photos:
        name = photo["originalName"]
        stem, suffix = os.path.splitext(name)
        candidate, counter = name, 1
        while candidate.casefold() in taken:
            counter += 1
            candidate = f"{stem}_u{counter}{suffix}"
        if metadata.photo_id_from_name(candidate) not in (None, photo["photoId"]):
            raise UniverseError(f"renamed copy would change its photo ID: {candidate}")
        taken.add(candidate.casefold())
        photo["destination"] = f"Various/gallery/{candidate}"
    staging = [f"Various/{name}/gallery" for name in seed_names] if mode == "named" else []
    return staging


# --------------------------------------------------------------- byte lookup

class Originals:
    """Find pre-rebase bytes by SHA-256: preparation, then Source, then backup."""

    def __init__(self, preparation_output, preparation_data, preparation_by_hash, originals_roots):
        self.output = pathlib.Path(preparation_output)
        self.mirror = self.output.parents[2]
        self.by_hash = preparation_by_hash
        self.roots = [pathlib.Path(root) for root in originals_roots]
        self._backup = None

    def _backup_index(self):
        if self._backup is None:
            self._backup = {}
            for root in self.roots:
                manifest = root / "manifest.json"
                if not manifest.is_file():
                    continue
                data = json.loads(manifest.read_text(encoding="utf-8"))
                for entry in data.get("entries", ()):
                    if isinstance(entry.get("sha256"), str) and entry.get("backup"):
                        self._backup.setdefault(
                            entry["sha256"], root.joinpath(*pathlib.PureWindowsPath(entry["backup"]).parts),
                        )
        return self._backup

    def candidates(self, photo):
        digest = photo["sourceSha256"]
        for row in self.by_hash.get(digest, ()):
            yield "preparation-retained-original", self.output.joinpath(
                *pathlib.PurePosixPath(row["retained"]).parts)
            yield "preparation-input-mirror", self.mirror.joinpath(
                *pathlib.PurePosixPath(row["source"]).parts)
        for root in self.roots:
            if not (root / "manifest.json").is_file():
                yield f"source:{root}", root.joinpath(*pathlib.PurePosixPath(photo["preSource"]).parts)
        backup = self._backup_index().get(digest)
        if backup is not None:
            yield "backup", backup

    def find(self, photo):
        for origin, path in self.candidates(photo):
            if path.is_file() and not sandbox._is_reparse_point(path) and _sha256(path) == photo["sourceSha256"]:
                return origin, path
        return None, None


# ------------------------------------------------------------------- reports

def _thumbnail(path):
    try:
        from PIL import Image, ImageOps

        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image = ImageOps.fit(image, THUMB, Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, "JPEG", quality=72)
        return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    except Exception as exc:  # A bad thumbnail must not hide a selected photo.
        print(f"  thumbnail unavailable for {path}: {exc}")
        return ""


def _esc(value):
    return html.escape("" if value is None else str(value))


def membership_html(manifest, thumbs):
    selection = manifest["selection"]
    photos = selection["photos"]
    counts = manifest["counts"]

    def table(rows, columns):
        head = "".join(f"<th>{_esc(label)}</th>" for label, _key in columns)
        body = "".join(
            "<tr>" + "".join(f"<td>{_esc(row.get(key))}</td>" for _label, key in columns) + "</tr>"
            for row in rows
        )
        return f"<table><thead><tr>{head}</tr></thead><tbody>{body or '<tr><td>none</td></tr>'}</tbody></table>"

    def groups(key):
        grouped = collections.defaultdict(list)
        for photo in photos:
            label = photo.get(key) or "(none)"
            if key == "currentFolder" and photo.get("currentBucket"):
                label = f"{label} / {photo['currentBucket']}"
            grouped[label].append(photo)
        parts = []
        for label in sorted(grouped, key=str.casefold):
            cards = "".join(
                f'<figure title="{_esc(photo["preSource"])}"><img data-id="{_esc(photo["photoId"])}" alt="">'
                f'<figcaption>{_esc(photo["photoId"].split(":", 1)[-1][-10:])}<br>'
                f'seed {_esc(photo["seedScore"])} | hop {photo["hop"]}</figcaption></figure>'
                for photo in grouped[label]
            )
            parts.append(f"<section><h3>{_esc(label)} ({len(grouped[label])})</h3><div class=grid>{cards}</div></section>")
        return "".join(parts)

    summary = "".join(f"<li>{_esc(key)}: {_esc(value)}</li>" for key, value in counts.items())
    parameters = "".join(f"<li>{_esc(key)}: {_esc(value)}</li>" for key, value in manifest["parameters"].items())
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Universe {_esc(manifest['name'])}</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;margin:16px;background:#fafafa}}table{{border-collapse:collapse;margin:8px 0}}
td,th{{border:1px solid #ccc;padding:3px 6px;font-size:13px}}.grid{{display:flex;flex-wrap:wrap;gap:6px}}
figure{{margin:0;width:{THUMB[0]}px;font-size:11px;text-align:center}}img{{width:{THUMB[0]}px;height:{THUMB[1]}px;background:#ddd}}
h3{{margin:14px 0 4px}}</style></head><body>
<h1>Identity universe: {_esc(manifest['name'])}</h1>
<p>Mode <b>{_esc(manifest['mode'])}</b>. Scores: cache vectors of each sealed-preparation native, centred with
{_esc(selection['centering'])}, normalised; identity = original pre-rebase owner. Band {_esc(selection['band'])}
&ge; {_esc(selection['bandMinimum'])}; hop 2 {_esc(selection['hop2Band'])} &ge; {_esc(selection['hop2Minimum'])}.</p>
<h2>Counts</h2><ul>{summary}</ul><h2>Parameters</h2><ul>{parameters}</ul>
<h2>Names not found</h2><p>{_esc(', '.join(selection['notFound']) or 'none')}</p>
<h2>Included identities</h2>{table(selection['identities'], [('Identity', 'identity'), ('Hop', 'hop'), ('Reason', 'reason'), ('Best score', 'bestScore'), ('Via', 'via')])}
<h2>Interesting, not included</h2>{table(selection['interestingNotIncluded'], [('Identity', 'identity'), ('Best score', 'bestScore'), ('Basis', 'scoreBasis'), ('Band', 'band'), ('Photos', 'photos')])}
<h2>Bounded out</h2>{table(selection['boundedOut'], [('Identity', 'identity'), ('Photo', 'photo'), ('Hop', 'hop'), ('Best score', 'bestScore')])}
<h2>Excluded photos</h2>{table(selection['excluded'], [('Source', 'source'), ('Photo ID', 'photoId'), ('Reason', 'reason')])}
<h2>By original owner (pre-rebase)</h2>{groups('originalOwner')}
<h2>By current owner (latest Sandbox)</h2>{groups('currentFolder')}
<script id="thumbs" type="application/json">{json.dumps(thumbs).replace('</', '<\\/')}</script>
<script>const T=JSON.parse(document.getElementById('thumbs').textContent);
document.querySelectorAll('img[data-id]').forEach(i=>{{if(T[i.dataset.id])i.src=T[i.dataset.id];}});</script>
</body></html>
"""


def empty_readme(out_root, cfg_policy, name, named_folders=0, *, disposable_no_backup=False):
    root = str(out_root)
    cache = str(pathlib.Path(out_root) / "_likeness" / "general" / "cache.json")
    seed_step = f"""
   Initially staged named folders: {named_folders} (this is not a current inventory).
   Named intake remains experimental; fragment-wide recovery and installed
   acceptance are not complete. Do not use legacy seed to bypass safeguards.
   Inventory named inputs with `--named-intake-preview`. Trusted SIMPLE rebase
   uses `--fresh-source-release --trusted-named-intake` on its reviewed preview
   and apply; the ordinary commands below do not process named folders.
   See the original-photos runbook before applying.
"""
    disposable = " --disposable-no-backup" if disposable_no_backup else ""
    recovery = (
        "\nThis disposable universe has no retained source copy. The rebase commands below "
        "also use reset-only transactions; preserve external inputs if needed.\n"
        if disposable_no_backup else ""
    )
    return f"""# Empty universe Sandbox: {name}

This Universe starts without a catalogue, cache, preparation or history.
{recovery}

1. Copy your originals into `Various\\gallery` (unnamed intake), or directly
   into `Various\\<Name>` or `Various\\<Name>\\gallery` to assert a person's
   name for experimental trusted named intake. A name is not proof of identity.
{seed_step}
2. With no pending named folders, preview, apply and check a SIMPLE rebase
   (no `--reuse-preparation`; the first preview prepares and measures every photo):

```text
cmd /c bin\\normal-rebase.cmd --root "{root}" --cache "{cache}" --policy "{cfg_policy}" --profile lean --run-id {name}-01 --dry-run{disposable}
cmd /c bin\\normal-rebase.cmd --root "{root}" --cache "{cache}" --policy "{cfg_policy}" --profile lean --run-id {name}-01 --apply --sandbox-apply-draft{disposable}
cmd /c bin\\normal-rebase.cmd --root "{root}" --cache "{cache}" --policy "{cfg_policy}" --profile lean --run-id {name}-01 --check
```

Run commands from the repository root. Preview is always the default.
"""


# --------------------------------------------------------------------- apply

def _working_tree_files(root):
    for path in sorted(pathlib.Path(root).rglob("*")):
        if path.is_file():
            yield path


def _snapshot_inventory(source, excluded):
    """Hash a snapshot without following links or traversing excluded storage."""
    source = pathlib.Path(source)
    excluded = {
        tuple(part.casefold() for part in pathlib.PurePosixPath(value).parts)
        for value in excluded
    }
    files, directories = {}, []

    def failed(error):
        raise error

    for current, names, filenames in os.walk(source, followlinks=False, onerror=failed):
        parent = pathlib.Path(current)
        kept = []
        for name in sorted(names, key=str.casefold):
            path = parent / name
            relative = path.relative_to(source)
            if tuple(part.casefold() for part in relative.parts) in excluded:
                continue
            if sandbox._is_reparse_point(path) or not path.is_dir():
                raise UniverseError(f"refusing linked snapshot directory: {path}")
            directories.append(relative.as_posix())
            kept.append(name)
        names[:] = kept
        for name in sorted(filenames, key=str.casefold):
            path = parent / name
            relative = path.relative_to(source).as_posix()
            if sandbox._is_reparse_point(path) or not path.is_file():
                raise UniverseError(f"refusing linked snapshot file: {path}")
            files[relative] = {"sha256": _sha256(path), "bytes": path.stat().st_size}
    folded = [value.casefold() for value in [*directories, *files]]
    if len(set(folded)) != len(folded):
        raise UniverseError("snapshot contains paths that collide on Windows")
    return {"directories": sorted(directories), "files": dict(sorted(files.items()))}


def _build_snapshot(args, cfg, out_root, staging, paths, *, apply):
    """Build a reset-only library clone from one explicitly selected live root."""
    from tools.art import library_backup
    from tools.art.likeness_library import cast_workflow, derivatives, normal_transaction, sandbox_baseline

    source = (pathlib.Path(cw.production_root(cfg)) if args.snapshot_source == "production"
              else pathlib.Path(paths["mainSandbox"]) / "Working")
    if (not source.is_absolute() or not source.is_dir()
            or any(sandbox._is_reparse_point(path) for path in (source, *source.parents))):
        raise UniverseError(f"snapshot source is missing or unsafe: {source}")
    source = source.resolve(strict=True)
    if _in_universe_area(source, out_root):
        raise UniverseError("snapshot source overlaps the destination")
    if args.snapshot_source == "working":
        selection = cast_workflow._selection_path(cfg, source)[1]
        if selection.exists():
            cast_workflow.effective_local_selection(cfg, source)
    else:
        selection = cw.storage_root(cfg, "likeness", root=source) / "sandbox-workflow-selections.json"
        if selection.exists() or selection.is_symlink():
            raise UniverseError("Production contains a Sandbox-local selection file; inspect before snapshotting")
    catalog = metadata.path_for_root(source)
    if sandbox._is_reparse_point(catalog) or not catalog.is_file():
        raise UniverseError(f"snapshot catalogue is missing or linked: {catalog}")
    metadata.load_catalog(catalog)
    catalog_digest = _sha256(catalog)
    excluded = {"_archive"}
    for name in ("backup", "reports"):
        excluded.add(cw.storage_root(cfg, name, root=source).relative_to(source).as_posix())
    inventory = _snapshot_inventory(source, excluded)
    if not inventory["files"]:
        raise UniverseError("refusing an empty snapshot source")
    catalogue_keys = [key for key in inventory["files"] if key.casefold() == ".likeness-library.json"]
    if catalogue_keys and catalogue_keys != [".likeness-library.json"]:
        raise UniverseError("snapshot local catalogue must use the canonical filename")
    local_catalog = inventory["files"].get(".likeness-library.json")
    if local_catalog and local_catalog["sha256"] != catalog_digest:
        raise UniverseError("snapshot catalogue changed during inventory")
    omissions = {}
    for relative, proof in library_backup.derivative_omissions(source).items():
        item = inventory["files"].get(relative)
        source_parts = pathlib.PurePosixPath(proof["sourceBackup"]).parts
        source_relative = pathlib.PurePosixPath(*source_parts[1:]).as_posix()
        original = inventory["files"].get(source_relative)
        if (item and original and source_parts and source_parts[0] == "work-root"
                and item["sha256"] == proof["sha256"] and original["sha256"] == proof["sourceSha256"]):
            omissions[relative] = {key: proof[key] for key in (
                "sourceBackup", "sourceSha256", "sha256", "recipe", "framing", "box", "size",
            )}
    def helpers():
        return {**sandbox_baseline._implementation_hashes(),
                "metadata.py": _sha256(pathlib.Path(metadata.__file__)),
                "cast_workflow.py": _sha256(pathlib.Path(cast_workflow.__file__)),
                "normal_transaction.py": _sha256(pathlib.Path(normal_transaction.__file__))}

    binding = {
        "name": args.name, "source": str(source), "sourceKind": args.snapshot_source,
        "destination": str(out_root), "excluded": sorted(excluded),
        "localWorkflowSelections": True,
        "inventory": inventory,
        "catalogue": {"path": str(catalog), "sha256": catalog_digest, "bytes": catalog.stat().st_size},
        "omissions": omissions, "implementationSHA256": _sha256(pathlib.Path(__file__)),
        "configurationSHA256": cast_workflow._selection_config_hash(cfg),
        "helpers": helpers(),
    }
    digest = hashlib.sha256(json.dumps(binding, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    existing_parent = out_root.parent
    while not existing_parent.exists():
        existing_parent = existing_parent.parent
    required = sum(item["bytes"] for item in inventory["files"].values())
    if local_catalog is None:
        required += catalog.stat().st_size
    free = shutil.disk_usage(existing_parent).free
    print(f"snapshot preview: {source} -> {out_root}")
    print(f"  files: {len(inventory['files'])}; bytes: {required}; destination free: {free}")
    print(f"  excluded storage: {', '.join(sorted(excluded))}; reset-only; reports must be rebuilt")
    print(f"  reproducible derivatives to regenerate: {len(omissions)}")
    print(f"  snapshot SHA-256: {digest}")
    if not apply:
        return 0
    if args.snapshot_sha256 != digest:
        raise UniverseError("snapshot source or implementation differs from the reviewed snapshot SHA-256")
    if free < required:
        raise UniverseError("snapshot destination does not have enough free space for the bound files")
    reports_relative = cw.storage_root(cfg, "reports", root=out_root).relative_to(out_root)
    manifest_path = staging / reports_relative / "library" / "universe" / "universe-manifest.json"
    staging.mkdir(parents=True)
    entries = []
    try:
        for relative in inventory["directories"]:
            staging.joinpath(*sandbox._safe_source_path(relative)).mkdir(parents=True, exist_ok=True)
        for relative, record in inventory["files"].items():
            target = staging.joinpath(*sandbox._safe_source_path(relative))
            if relative in omissions:
                proof = omissions[relative]
                parts = pathlib.PurePosixPath(proof["sourceBackup"]).parts
                original = source.joinpath(*parts[1:])
                payload = derivatives.render(original, proof["framing"], proof["box"])
                if len(payload) != record["bytes"] or hashlib.sha256(payload).hexdigest() != record["sha256"]:
                    raise UniverseError(f"snapshot derivative regeneration changed: {relative}")
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(payload)
            else:
                _copy_verified(source.joinpath(*sandbox._safe_source_path(relative)), target, record["sha256"])
            entries.append({"kind": "snapshot-file", "path": f"Working/{relative}", **record})
        if local_catalog is None:
            target = staging / ".likeness-library.json"
            _, size = _copy_verified(catalog, target, catalog_digest)
            entries.append({"kind": "snapshot-file", "path": "Working/.likeness-library.json",
                            "sha256": catalog_digest, "bytes": size})
        if (_snapshot_inventory(source, excluded) != inventory or _sha256(catalog) != catalog_digest
                or _sha256(pathlib.Path(__file__)) != binding["implementationSHA256"]
                or helpers() != binding["helpers"]
                or cast_workflow._selection_config_hash(cw.load_cfg()) != binding["configurationSHA256"]):
            raise UniverseError("snapshot source, configuration or implementation changed while copying")
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest = {
            "kind": MANIFEST_KIND, "schemaVersion": SCHEMA_VERSION, "name": args.name,
            "mode": "snapshot", "recovery": "reset-only", "snapshotSHA256": digest,
            "snapshotBinding": binding,
            "workingRoot": str(out_root), "localWorkflowSelections": True,
            "snapshotSource": str(source), "excludedStorage": sorted(excluded),
            "regeneratedDerivatives": sorted(omissions), "directories": inventory["directories"],
            "files": entries,
        }
        manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        staging.rename(out_root)
    except BaseException:
        print(f"snapshot build stopped; partial staging preserved: {staging}", file=sys.stderr)
        raise
    print(f"snapshot applied: {out_root}; manifest: {out_root / manifest_path.relative_to(staging)}")
    return 0


def _safe_current_relative(value):
    path = pathlib.PurePosixPath(value)
    if (path.is_absolute() or not path.parts or any(
        part in ("", ".", "..") or "\\" in part or ":" in part for part in path.parts
    )):
        raise UniverseError(f"unsafe current-state path: {value}")
    return path


def _current_inventory(source, roots, excluded=()):
    """Hash only selected trees and their explicit dependencies."""
    source = pathlib.Path(source)
    files, directories = {}, set()
    excluded = {
        tuple(part.casefold() for part in _safe_current_relative(value).parts)
        for value in excluded
    }

    def failed(error):
        raise error

    for relative in sorted({_safe_current_relative(value).as_posix() for value in roots}):
        path = source.joinpath(*pathlib.PurePosixPath(relative).parts)
        if sandbox._is_reparse_point(path):
            raise UniverseError(f"refusing linked current-state input: {path}")
        if path.is_file():
            files[relative] = {"sha256": _sha256(path), "bytes": path.stat().st_size}
            continue
        if not path.is_dir():
            raise UniverseError(f"missing current-state input: {path}")
        for current, names, filenames in os.walk(path, followlinks=False, onerror=failed):
            current_path = pathlib.Path(current)
            rel_dir = current_path.relative_to(source).as_posix()
            directories.add(rel_dir)
            kept = []
            for name in sorted(names, key=str.casefold):
                child = current_path / name
                relative_parts = child.relative_to(source).parts
                if tuple(part.casefold() for part in relative_parts) in excluded:
                    continue
                if sandbox._is_reparse_point(child) or not child.is_dir():
                    raise UniverseError(f"refusing linked current-state directory: {child}")
                directories.add(child.relative_to(source).as_posix())
                kept.append(name)
            names[:] = kept
            for name in sorted(filenames, key=str.casefold):
                child = current_path / name
                rel_file = child.relative_to(source).as_posix()
                if tuple(part.casefold() for part in pathlib.PurePosixPath(rel_file).parts) in excluded:
                    continue
                if sandbox._is_reparse_point(child) or not child.is_file():
                    raise UniverseError(f"refusing linked current-state file: {child}")
                files[rel_file] = {"sha256": _sha256(child), "bytes": child.stat().st_size}
    folded = [value.casefold() for value in [*directories, *files]]
    if len(set(folded)) != len(folded):
        raise UniverseError("selected current-state paths collide on Windows")
    return {"directories": sorted(directories), "files": dict(sorted(files.items()))}


def _sha1_file(path):
    digest = hashlib.sha1()
    with pathlib.Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def _current_vectors(records, root, cache, settings):
    mean = cache.centering_mean
    if mean is None or cache.centering_domain not in (None, "general"):
        raise UniverseError("current cache has no supported general-domain centering mean")
    mean = np.asarray(mean, dtype=float)
    if mean.ndim != 1 or not np.isfinite(mean).all():
        raise UniverseError("current cache centering mean is invalid")
    measurements = {}
    for row in records:
        if (not isinstance(row, dict) or not isinstance(row.get("folder"), str)
                or not isinstance(row.get("bucket"), str) or not isinstance(row.get("name"), str)):
            raise UniverseError("current review contains a record without folder, bucket and name")
        if row["folder"] == "Various":
            continue
        relative = _safe_current_relative(
            (pathlib.PurePosixPath(row["folder"]) / row["bucket"].lower() / row["name"]).as_posix()
        )
        path = pathlib.Path(root).joinpath(*relative.parts)
        if sandbox._is_reparse_point(path) or not path.is_file():
            raise UniverseError(f"current review photo is missing or linked: {relative}")
        data = cache.emb.get(_sha1_file(path)) or {}
        malformed_cache_entry = not isinstance(data, dict)
        if malformed_cache_entry:
            data = {}
        faces_value, px_value, f2_value = data.get("faces"), data.get("px"), data.get("f2")
        faces = faces_value if type(faces_value) is int and faces_value >= 0 else None
        px = (float(px_value) if isinstance(px_value, (int, float)) and not isinstance(px_value, bool)
              and np.isfinite(px_value) and px_value >= 0 else None)
        f2 = (float(f2_value) if isinstance(f2_value, (int, float)) and not isinstance(f2_value, bool)
              and np.isfinite(f2_value) and 0 <= f2_value <= 1 else None)
        reasons = []
        if malformed_cache_entry:
            reasons.append("malformed cache entry")
        if not data:
            if not malformed_cache_entry:
                reasons.append("no cache entry for current content digest")
        if faces is None:
            reasons.append("missing or invalid face-count evidence")
        elif faces != 1:
            reasons.append(f"faces={faces}; normal references require exactly one face")
        if px is None:
            reasons.append("missing or invalid main-face pixel-size evidence")
        elif px < settings["minFace"]:
            reasons.append(f"main face is below minFace={settings['minFace']}")
        if f2 is None:
            reasons.append("missing or invalid second-face ratio evidence")
        elif f2 > settings["multiFace"]:
            reasons.append(f"f2={f2:g} exceeds multiFace={settings['multiFace']}")

        raw = data.get("v")
        vector = None
        if raw is None:
            reasons.append("cached face vector is missing")
        else:
            try:
                raw_vector = np.asarray(raw, dtype=float)
            except (TypeError, ValueError):
                raw_vector = np.asarray([], dtype=float)
            if (raw_vector.ndim != 1 or raw_vector.shape != mean.shape
                    or not np.isfinite(raw_vector).all() or not np.linalg.norm(raw_vector)):
                reasons.append("cached face vector is invalid or mismatches the saved centering mean")
            else:
                centered = nz(raw_vector - mean)
                if not np.isfinite(centered).all() or not np.linalg.norm(centered):
                    reasons.append("centered face vector is unusable")
                else:
                    vector = centered
        measurements[relative.as_posix()] = {
            "vector": vector, "faces": faces, "px": px, "f2": f2,
            "vectorAvailable": vector is not None, "referenceEligible": not reasons,
            "reasons": reasons,
        }
    return measurements


def _retained_link_evidence(folder, link):
    return {
        "folder": folder, "current": link["current"], "photoId": link["photoId"],
        "manifest": link["manifest"], "original": link["original"], "detail": link["detail"],
        "sourceSha256": link["sourceSha256"], "currentSha256": link["currentSha256"],
        "recipe": link["recipe"], "formatVersion": link["formatVersion"],
        "artifacts": sorted(
            ({"path": row["path"], "sha256": row["sha256"]} for row in link["artifacts"]),
            key=lambda row: row["path"],
        ),
    }


def _current_retained_processing(source, cfg, folders):
    """Bind and validate each selected owner's complete live retained-processing tree."""
    from . import normal_history, retained_preparation

    prefix = _safe_current_relative(retained_preparation._processing_prefix(source, cfg)).as_posix()
    roots, links = [], []
    for folder in sorted(set(folders)):
        owner_relative = _safe_current_relative(f"{prefix}/{folder}").as_posix()
        owner_path = pathlib.Path(source).joinpath(*pathlib.PurePosixPath(owner_relative).parts)
        if not owner_path.exists() and not sandbox._is_reparse_point(owner_path):
            continue
        if sandbox._is_reparse_point(owner_path) or not owner_path.is_dir():
            raise UniverseError(f"selected retained-processing owner is missing or unsafe: {owner_relative}")
        roots.append(owner_relative)
        try:
            retired = normal_history.retired(source, owner_path)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise UniverseError(f"selected retained-processing history is invalid: {owner_relative}: {exc}") from exc

        children = sorted(owner_path.iterdir(), key=lambda item: item.name.casefold())
        if len(children) > retained_preparation.MAX_SETS + 1:
            raise UniverseError(f"selected retained-processing owner exceeds the set limit: {owner_relative}")
        for child in children:
            if sandbox._is_reparse_point(child):
                raise UniverseError(f"linked selected retained-processing path: {child}")
            if child.name == normal_history.INDEX and child.is_file():
                continue
            if not child.is_dir() or not re.fullmatch(r"[0-9a-f]{32}", child.name):
                raise UniverseError(f"unsupported selected retained-processing entry: {child}")
            manifest = child / retained_preparation.MANIFEST
            if sandbox._is_reparse_point(manifest):
                raise UniverseError(f"linked selected retained-processing manifest: {manifest}")
            if not manifest.exists():
                if any(child.iterdir()):
                    raise UniverseError(f"incomplete selected retained-processing set: {child}")
                continue
            if manifest in retired:
                continue
            try:
                data = retained_preparation._load(manifest)
                current = _safe_current_relative(data["current"]).as_posix()
                if retained_preparation._owner(current, source, cfg) != folder:
                    raise ValueError("manifest points outside its selected identity")
                verified = retained_preparation.verify_link(source, current, data.get("photoId"))
                expected_manifest = manifest.relative_to(source).as_posix()
                if verified is None or verified["manifest"] != expected_manifest:
                    raise ValueError("retained link does not verify against its complete artifact set")
                links.append(_retained_link_evidence(folder, verified))
            except (OSError, ValueError, KeyError, TypeError) as exc:
                raise UniverseError(
                    f"selected retained-processing link is incomplete or invalid: {manifest}: {exc}"
                ) from exc
    return sorted(set(roots)), sorted(links, key=lambda row: (row["folder"], row["current"]))


def _verify_retained_link(root, expected):
    from . import retained_preparation

    try:
        actual = retained_preparation.verify_link(root, expected["current"], expected["photoId"])
        return actual is not None and _retained_link_evidence(expected["folder"], actual) == expected
    except (OSError, ValueError, KeyError, TypeError):
        return False


def _resolve_current_seeds(requested, folders):
    folded = collections.defaultdict(list)
    for folder in folders:
        folded[folder.casefold()].append(folder)
    resolved = []
    for request in requested:
        if not isinstance(request, str) or "/" not in request:
            raise UniverseError(f"current-state seeds must be exact CATEGORY/Name folders: {request!r}")
        matches = folded.get(request.casefold(), [])
        if len(matches) != 1:
            reason = "missing" if not matches else "ambiguous"
            raise UniverseError(f"{reason} current seed folder: {request}")
        if matches[0] not in resolved:
            resolved.append(matches[0])
    if not resolved:
        raise UniverseError("current-state snapshot requires at least one --seed")
    return sorted(resolved)


def _current_receipt(path, root):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if (data.get("kind") != "normal-rebase-receipt" or data.get("status") != "applied"
            or pathlib.Path(data.get("root", "")).resolve() != pathlib.Path(root).resolve()):
        raise UniverseError(f"current receipt is not an applied rebase of {root}: {path}")
    if not isinstance(data.get("runId"), str) or not data["runId"]:
        raise UniverseError("current receipt has no supported run ID")
    plan = data.get("plan")
    if not isinstance(plan, dict):
        raise UniverseError("current receipt has no supported rebase plan")
    preparation = plan.get("preparationRoot")
    prep_sha = plan.get("preparationManifestSHA256")
    if not preparation or not re.fullmatch(r"[0-9a-f]{64}", str(prep_sha or "")):
        raise UniverseError("current receipt does not bind a reusable preparation manifest")
    return data, pathlib.Path(preparation).resolve(), prep_sha


def _latest_current_receipt(root, cfg):
    runs = cw.storage_root(cfg, "reports", root=root) / "runs"
    candidates = []
    for path in runs.glob("normal-rebase-*.json"):
        if path.name.endswith("-preview.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if (data.get("kind") == "normal-rebase-receipt" and data.get("status") == "applied"
                and pathlib.Path(data.get("root", "")).resolve() == pathlib.Path(root).resolve()):
            candidates.append((data.get("createdAt", ""), path.stat().st_mtime_ns, path))
    if not candidates:
        raise UniverseError(f"no applied current rebase receipt under {runs}")
    candidates.sort()
    return candidates[-1][2]


def _workflow_subset(cfg, source, selected_folders):
    from . import cast_workflow

    relative, path = cast_workflow._selection_path(cfg, source)
    if not path.exists():
        return relative, None, None
    cast_workflow.effective_local_selection(cfg, source)
    data = json.loads(path.read_text(encoding="utf-8"))
    selected = {
        row["hero"].casefold()
        for row in data["selections"]
        if "/".join(pathlib.PurePosixPath(row["photoPath"]).parts[:2]).casefold()
        in {folder.casefold() for folder in selected_folders}
    }
    filtered = {
        **data,
        "selections": [
            row for row in data["selections"]
            if row["hero"].casefold() in selected
            and "/".join(pathlib.PurePosixPath(row["photoPath"]).parts[:2]).casefold()
            in {folder.casefold() for folder in selected_folders}
        ],
    }
    return relative, path, filtered


def _current_report(name, seeds, rivals, checks, folders, dependency_folders, count, band, minimum,
                    seed_references, quality_evidence, quality_holds, min_face, multi_face):
    def rows_for(values):
        rendered = []
        for row in values:
            comparisons = "; ".join(
                "{}: {:.4f} [{}]".format(item["seed"], item["score"], item["basis"])
                for item in row["seedScores"]
            )
            rendered.append(
                f"<tr><td>{_esc(row['folder'])}</td><td>{_esc(row['score'])}</td>"
                f"<td>{_esc(row['seed'])}</td><td>{_esc(row['basis'])}</td><td>{_esc(row['selected'])}</td>"
                f"<td>{_esc(comparisons)}</td></tr>"
            )
        return "".join(rendered)

    rows = rows_for(rivals)
    checked_rows = rows_for(checks)
    held_rows = "".join(
        f"<tr><td>{_esc(row['folder'])}</td><td>{_esc(row['reason'])}</td>"
        f"<td>{_esc(', '.join(photo['source'] for photo in row['photos']))}</td></tr>"
        for row in quality_holds
    )
    uncertain_rows = "".join(
        f"<tr><td>{_esc(row['source'])}</td><td>{_esc(row['faces'])}</td>"
        f"<td>{_esc(row['px'])}</td><td>{_esc(row['f2'])}</td>"
        f"<td>{_esc('yes' if row['vectorAvailable'] else 'no')}</td>"
        f"<td>{_esc('; '.join(row['reasons']))}</td></tr>"
        for row in quality_evidence if not row["referenceEligible"]
    )
    reference_rows = "".join(
        f"<li>{_esc(seed)}: {len(sources)} reference(s) — {_esc(', '.join(sources))}</li>"
        for seed, sources in seed_references.items()
    )
    return f"""<!doctype html><html><meta charset="utf-8"><title>{_esc(name)} current snapshot</title>
<h1>Current-state universe: {_esc(name)}</h1><p>Seeds: {_esc(', '.join(seeds))}</p>
<p>Rival inclusion threshold: {_esc(band)} &ge; {_esc(minimum)}. The all-checks table records each comparison
against every seed for fully measured candidates. Only single-face Gallery references meeting
minFace={_esc(min_face)} and f2&lt;={_esc(multi_face)} vote in centroids.</p>
<p>Candidate folders with any missing or quality-ineligible photo are copied as conservative holds,
separately from scored rivals; their incomplete evidence is not treated as a non-rival.</p>
<p>Selected folders: {len(folders)}; catalogue dependency folders: {len(dependency_folders)};
copied files: {count}.</p><h2>High-scoring rivals</h2><table><thead><tr>
<th>Folder</th><th>Best score</th><th>Best seed</th><th>Basis</th><th>Included</th><th>All seed comparisons</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Exhaustive current rival checks</h2><table><thead><tr>
<th>Folder</th><th>Best score</th><th>Best seed</th><th>Basis</th><th>Included</th><th>All seed comparisons</th></tr></thead><tbody>{checked_rows}</tbody></table>
<h2>Conservative unscored folders</h2><table><thead><tr><th>Folder</th><th>Reason</th><th>Uncertain photos</th>
</tr></thead><tbody>{held_rows}</tbody></table>
<h2>Seed reference evidence</h2><ul>{reference_rows}</ul>
<h2>All quality-ineligible named photos</h2><table><thead><tr><th>Source</th><th>Faces</th><th>px</th><th>f2</th>
<th>Vector usable</th><th>Reason(s)</th></tr></thead><tbody>{uncertain_rows}</tbody></table>
<h2>Selected folders</h2><ul>{''.join(f'<li>{_esc(folder)}</li>' for folder in folders)}</ul></html>
"""


def _build_current_snapshot(args, cfg, policy, out_root, staging, paths, *, apply):
    from . import cast_workflow, normal_history, retained_preparation

    source = pathlib.Path(args.current_root or (pathlib.Path(paths["mainSandbox"]) / "Working")).expanduser()
    if (not source.is_absolute() or not source.is_dir()
            or any(sandbox._is_reparse_point(path) for path in (source, *source.parents))):
        raise UniverseError(f"current Sandbox source is missing or unsafe: {source}")
    source = source.resolve(strict=True)
    if not sandbox.is_sandbox_working_path(source):
        raise UniverseError("--current-root must be a Sandbox Working directory")
    if _in_universe_area(source, out_root) or _overlaps(source, pathlib.Path(cw.production_root(cfg))):
        raise UniverseError("current Sandbox source overlaps the destination or Production")

    catalog_path = metadata.path_for_root(source)
    local_catalog = source / ".likeness-library.json"
    if catalog_path.resolve() != local_catalog.resolve() or sandbox._is_reparse_point(local_catalog):
        raise UniverseError("current-state snapshot requires a local, unlinked .likeness-library.json")
    catalog = metadata.load_catalog(local_catalog)
    review_path = pathlib.Path(args.current_review or (
        cw.storage_root(cfg, "reports", root=source) / "library" / "people_gallery_review.html"
    )).resolve()
    if (not review_path.is_file() or sandbox._is_reparse_point(review_path)
            or _in_universe_area(review_path, out_root)):
        raise UniverseError(f"current review is missing or unsafe: {review_path}")
    records = load_review_records(review_path)
    catalogue_folders = [person["folder"] for person in catalog["people"].values()]
    seeds = _resolve_current_seeds(args.seed, catalogue_folders)
    for row in records:
        if not isinstance(row, dict):
            raise UniverseError("current review contains a malformed record")

    review_folders = {row.get("folder") for row in records if isinstance(row.get("folder"), str)}
    missing_seeds = set(seeds) - review_folders
    if missing_seeds:
        raise UniverseError("current seeds missing from review: " + ", ".join(sorted(missing_seeds)))
    storage = cw.storage_root(cfg, "likeness", root=source)
    if args.source_cache:
        cache_path = pathlib.Path(args.source_cache).resolve()
    else:
        cache_dir = storage / "general"
        candidates = sorted(cache_dir.glob("*cache.json")) if cache_dir.is_dir() else []
        default_cache = cache_dir / "cache.json"
        if default_cache.is_file():
            cache_path = default_cache
        elif len(candidates) == 1:
            cache_path = candidates[0]
        elif len(candidates) > 1:
            raise UniverseError("current Sandbox has multiple candidate caches; supply --source-cache explicitly")
        else:
            cache_path = default_cache
    cache_path = cache_path.resolve()
    if not cache_path.is_file() or _in_universe_area(cache_path, out_root):
        raise UniverseError(f"current cache is missing or unsafe: {cache_path}")
    try:
        cache_path.relative_to(source)
    except ValueError as exc:
        raise UniverseError("current cache must be inside the current Sandbox Working") from exc
    cache = engine.Cache(cache_path)
    settings = effective_settings(cfg, policy)
    measurements = _current_vectors(records, source, cache, settings)
    band_minimum = _band_minimum(policy, args.rival_band)
    rivals, rival_checks, quality_holds, quality_evidence, seed_references = select_current_rivals(
        records, measurements, seeds, band_minimum, catalogue_folders,
    )

    requested_folders = sorted(
        set(seeds) | {row["folder"] for row in rivals} | {row["folder"] for row in quality_holds}
    )
    subset, closed_folders = current_catalogue_subset(catalog, records, requested_folders)
    if not set(requested_folders) <= closed_folders:
        raise UniverseError("current catalogue dependency closure dropped a selected folder")
    held_folders = {row["folder"] for row in quality_holds}
    for folder in sorted(closed_folders - review_folders - set(seeds)):
        if folder not in held_folders:
            quality_holds.append({
                "folder": folder, "reason": "catalogue dependency has no current review records; "
                "rival status is unknown", "photos": [],
            })
    quality_holds.sort(key=lambda row: row["folder"])
    for folder in closed_folders:
        _safe_current_relative(folder)
        path = source.joinpath(*pathlib.PurePosixPath(folder).parts)
        if sandbox._is_reparse_point(path) or not path.is_dir():
            raise UniverseError(f"selected current identity folder is missing or linked: {folder}")

    receipt_path = pathlib.Path(args.current_receipt or _latest_current_receipt(source, cfg)).resolve()
    if (not receipt_path.is_file() or sandbox._is_reparse_point(receipt_path)
            or _in_universe_area(receipt_path, out_root)):
        raise UniverseError(f"current rebase receipt is missing or unsafe: {receipt_path}")
    receipt, preparation, preparation_sha = _current_receipt(receipt_path, source)
    if args.preparation and pathlib.Path(args.preparation).resolve() != preparation:
        raise UniverseError("--preparation differs from the current receipt's bound preparation")
    if args.current_preparation_sha256 and args.current_preparation_sha256 != preparation_sha:
        raise UniverseError("--current-preparation-sha256 differs from the current receipt")
    preparation = pathlib.Path(args.preparation or preparation).resolve()
    try:
        preparation.relative_to(source)
    except ValueError as exc:
        raise UniverseError("current preparation must be inside the current Sandbox Working") from exc
    if _sha256(preparation / "manifest.json") != preparation_sha:
        raise UniverseError("current preparation manifest differs from the applied rebase receipt")
    prep_run = preparation.parents[4]
    if not (prep_run / "preparation-origin.start.json").is_file() or not (
        prep_run / "preparation-origin.complete.json"
    ).is_file():
        raise UniverseError("current preparation is missing its origin seals")

    selection_relative, selection_path, selection_data = _workflow_subset(cfg, source, closed_folders)
    retained_roots, retained_links = _current_retained_processing(source, cfg, closed_folders)
    face_evidence = pathlib.Path(args.face_evidence or (storage / "general" / "face-evidence")).resolve()
    roots = [*sorted(closed_folders), cache_path.relative_to(source).as_posix(),
             local_catalog.relative_to(source).as_posix(),
             prep_run.joinpath("preparation").relative_to(source).as_posix(),
             prep_run.joinpath("preparation-origin.start.json").relative_to(source).as_posix(),
             prep_run.joinpath("preparation-origin.complete.json").relative_to(source).as_posix()]
    roots.extend(retained_roots)
    if face_evidence.exists():
        try:
            roots.append(face_evidence.relative_to(source).as_posix())
        except ValueError as exc:
            raise UniverseError("current face evidence must be inside the current Sandbox") from exc
    elif args.face_evidence:
        raise UniverseError(f"current face evidence is missing: {face_evidence}")
    if selection_path is not None:
        roots.append(selection_relative)
    for relative in ("_origins.json", "_cleanup_hold.json"):
        if (source / relative).is_file():
            roots.append(relative)
    source_inventory = _current_inventory(source, roots, excluded=CENTERING_STATE)
    source_files = source_inventory["files"]
    if selection_path is not None and selection_relative not in source_files:
        raise UniverseError("local workflow-selection file is not in the current inventory")

    selection_bytes = None
    if selection_data is not None:
        selection_bytes = (json.dumps(selection_data, indent=1) + "\n").encode("utf-8")
    catalogue_bytes = (json.dumps(subset, indent=1) + "\n").encode("utf-8")
    output_files = dict(source_files)
    output_files[".likeness-library.json"] = {
        "sha256": hashlib.sha256(catalogue_bytes).hexdigest(), "bytes": len(catalogue_bytes),
    }
    if selection_bytes is not None:
        output_files[selection_relative] = {
            "sha256": hashlib.sha256(selection_bytes).hexdigest(), "bytes": len(selection_bytes),
        }
    directories = set(source_inventory["directories"])
    for relative in output_files:
        parent = pathlib.PurePosixPath(relative).parent
        while parent.parts:
            directories.add(parent.as_posix())
            parent = parent.parent
    directories.update(("Various", "Various/gallery"))

    if not out_root.is_absolute() or out_root.exists() or staging.exists():
        raise UniverseError(f"refusing to reuse an existing or invalid destination: {out_root}")
    evidence = {
        "currentReceipt": {"path": str(receipt_path), "sha256": _sha256(receipt_path)},
        "currentReview": {"path": str(review_path), "sha256": _sha256(review_path)},
        "catalogue": {"path": str(local_catalog), "sha256": _sha256(local_catalog)},
        "cache": {"path": str(cache_path), "sha256": _sha256(cache_path)},
        "preparationManifest": {"path": str(preparation / "manifest.json"), "sha256": preparation_sha},
    }
    policy_path = pathlib.Path(args.policy).resolve() if args.policy else ROOT / "data" / "art" / "likeness-engine-policy.json"
    if not policy_path.is_file() or sandbox._is_reparse_point(policy_path):
        raise UniverseError(f"current likeness policy is missing or unsafe: {policy_path}")
    evidence["policy"] = {"path": str(policy_path), "sha256": _sha256(policy_path)}
    if selection_path is not None:
        evidence["workflowSelections"] = {"path": str(selection_path), "sha256": _sha256(selection_path)}
    helper_paths = {
        "cast_workflow.py": pathlib.Path(cast_workflow.__file__),
        "engine.py": pathlib.Path(engine.__file__),
        "metadata.py": pathlib.Path(metadata.__file__),
        "normal_history.py": pathlib.Path(normal_history.__file__),
        "retained_preparation.py": pathlib.Path(retained_preparation.__file__),
        "scoring.py": pathlib.Path(nz.__module__ and sys.modules[nz.__module__].__file__),
    }
    helper_hashes = {label: _sha256(path) for label, path in helper_paths.items()}
    binding = {
        "snapshotType": "current-state-selective", "currentSelectionVersion": 2, "name": args.name,
        "source": str(source), "destination": str(out_root), "sourceKind": "working",
        "sourceRunId": receipt["runId"], "seeds": seeds,
        "rivalBand": args.rival_band, "rivalMinimum": band_minimum,
        "rivals": rivals, "rivalChecks": rival_checks, "selectedFolders": sorted(requested_folders),
        "dependencyFolders": sorted(closed_folders - set(requested_folders)),
        "qualityRule": {
            "name": "normal-single-face-reference", "faces": 1,
            "minFace": settings["minFace"], "f2Maximum": settings["multiFace"],
            "candidateHandling": "include-whole-folder-as-unscored-hold-if-any-photo-is-ineligible",
        },
        "seedReferences": seed_references, "qualityEvidence": quality_evidence,
        "qualityHolds": quality_holds,
        "retainedProcessingRoots": retained_roots, "retainedLinks": retained_links,
        "catalogueSHA256": evidence["catalogue"]["sha256"],
        "catalogueSubsetSHA256": hashlib.sha256(catalogue_bytes).hexdigest(),
        "sourceInventory": source_inventory, "inventory": {
            "directories": sorted(directories), "files": dict(sorted(output_files.items())),
        },
        "evidence": evidence, "implementationSHA256": _sha256(pathlib.Path(__file__)),
        "helpers": helper_hashes,
        "configurationSHA256": cast_workflow._selection_config_hash(cfg),
        "policySHA256": hashlib.sha256(json.dumps(policy, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "preparationManifestSHA256": preparation_sha,
        "preparationRoot": preparation.relative_to(source).as_posix(),
        "localWorkflowSelections": True,
    }
    digest = hashlib.sha256(json.dumps(binding, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    copy_bytes = sum(row["bytes"] for row in output_files.values())
    print(f"current-state universe preview: {source} -> {out_root}")
    print(f"  seeds: {', '.join(seeds)}; high-scoring rivals ({args.rival_band} >= {band_minimum}): {len(rivals)}")
    for check in rival_checks:
        comparisons = ", ".join(
            f"{row['seed']}={row['score']:.4f}/{row['basis']}" for row in check["seedScores"]
        )
        decision = "include" if check["selected"] else "not selected"
        print(f"    checked {check['folder']}: {comparisons} [{decision}]")
    print(f"  selected folders: {len(requested_folders)}; dependency folders: {len(closed_folders - set(requested_folders))}")
    print(f"  conservative unscored folders: {len(quality_holds)}; retained links: {len(retained_links)}")
    for hold in quality_holds:
        print(f"    unscored: {hold['folder']}: {hold['reason']}")
    for row in quality_evidence:
        if not row["referenceEligible"]:
            print(f"    quality hold: {row['source']}: {'; '.join(row['reasons'])}")
    print(f"  bound files: {len(output_files)}; bytes: {copy_bytes}; source photo records: "
          f"{sum(row.get('folder') in closed_folders for row in records)}")
    print(f"  current snapshot SHA-256: {digest}")
    if not apply:
        return 0
    if args.snapshot_sha256 != digest:
        raise UniverseError("current source, selection or implementation differs from the reviewed snapshot SHA-256")
    parent = out_root.parent
    while not parent.exists():
        parent = parent.parent
    if shutil.disk_usage(parent).free < copy_bytes:
        raise UniverseError("universe destination does not have enough free space for the bound files")

    entries = []
    try:
        staging.mkdir(parents=True)
        for relative in sorted(directories):
            staging.joinpath(*_safe_current_relative(relative).parts).mkdir(parents=True, exist_ok=True)
        for relative, expected in output_files.items():
            target = staging.joinpath(*_safe_current_relative(relative).parts)
            if relative == ".likeness-library.json":
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(catalogue_bytes)
            elif relative == selection_relative and selection_bytes is not None:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(selection_bytes)
            else:
                _copy_verified(source.joinpath(*_safe_current_relative(relative).parts), target,
                               source_files[relative]["sha256"])
            if target.stat().st_size != expected["bytes"] or _sha256(target) != expected["sha256"]:
                raise UniverseError(f"current snapshot copy verification failed: {relative}")
            entries.append({"kind": "snapshot-file", "path": f"Working/{relative}", **expected})
        if (_current_inventory(source, roots, excluded=CENTERING_STATE) != source_inventory
                or _sha256(local_catalog) != evidence["catalogue"]["sha256"]
                or _sha256(cache_path) != evidence["cache"]["sha256"]
                or _sha256(review_path) != evidence["currentReview"]["sha256"]
                or _sha256(receipt_path) != evidence["currentReceipt"]["sha256"]
                or _sha256(policy_path) != evidence["policy"]["sha256"]
                or _sha256(pathlib.Path(__file__)) != binding["implementationSHA256"]
                or {label: _sha256(path) for label, path in helper_paths.items()} != helper_hashes
                or cast_workflow._selection_config_hash(cw.load_cfg()) != binding["configurationSHA256"]):
            raise UniverseError("current source, metadata, evidence or configuration changed while copying")
        for retained_link in retained_links:
            if not _verify_retained_link(staging, retained_link):
                raise UniverseError(
                    f"retained-processing link failed after transfer: {retained_link['current']}"
                )
        reports_relative = cw.storage_root(cfg, "reports", root=out_root).relative_to(out_root)
        report_dir = staging / reports_relative / "library" / "universe"
        report_dir.mkdir(parents=True, exist_ok=True)
        report_path = report_dir / "index.html"
        report_path.write_text(
            _current_report(
                args.name, seeds, rivals, rival_checks, sorted(requested_folders),
                sorted(closed_folders - set(requested_folders)), len(output_files),
                args.rival_band, band_minimum, seed_references, quality_evidence, quality_holds,
                settings["minFace"], settings["multiFace"],
            ),
            encoding="utf-8",
        )
        manifest = {
            "kind": MANIFEST_KIND, "schemaVersion": SCHEMA_VERSION, "name": args.name,
            "mode": "snapshot", "snapshotType": "current-state-selective",
            "currentSelectionVersion": 2,
            "snapshotSHA256": digest, "snapshotBinding": binding, "workingRoot": str(out_root),
            "localWorkflowSelections": True, "recovery": "reset-only",
            "directories": sorted(directories), "files": entries,
            "sourceRunId": receipt["runId"],
            "sourceReceipt": str(receipt_path), "sourcePreparationManifestSHA256": preparation_sha,
            "selectedFolders": sorted(requested_folders), "dependencyFolders": sorted(closed_folders - set(requested_folders)),
            "qualityHolds": quality_holds, "retainedLinks": retained_links,
            "currentReportSHA256": _sha256(report_path),
        }
        manifest_path = report_dir / "universe-manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        staging.rename(out_root)
    except BaseException:
        print(f"current-state snapshot stopped; partial staging preserved: {staging}", file=sys.stderr)
        raise
    print(f"current-state universe applied: {out_root}; manifest: {out_root / manifest_path.relative_to(staging)}")
    return 0


def build(args, cfg, policy, paths, *, apply):
    started = time.perf_counter()
    out_root = validate_out_root(args.out_root, cfg, main_sandbox=paths["mainSandbox"])
    staging, pristine_root = sibling_paths(out_root)
    for path in (out_root, staging, pristine_root):
        if path.exists():
            raise UniverseError(f"refusing to reuse an existing path; choose a new --name/--out-root: {path}")
    parameters = {
        "name": args.name, "mode": args.mode, "outRoot": str(out_root),
        "seeds": args.seed, "includes": args.include,
        "expandBand": args.expand_band,
        "hop2Band": args.hop2_band, "hops": args.hops, "maxPhotos": args.max_photos,
        "disposableNoBackup": args.disposable_no_backup,
    }
    if args.mode == "empty":
        return _build_empty(args, cfg, out_root, staging, pristine_root, parameters, apply=apply, started=started)
    if args.mode == "snapshot":
        return _build_snapshot(args, cfg, out_root, staging, paths, apply=apply)
    if args.mode == "current":
        return _build_current_snapshot(args, cfg, policy, out_root, staging, paths, apply=apply)

    sources = {
        "preReceipt": pathlib.Path(args.pre_receipt or paths["preReceipt"]),
        "currentReceipt": pathlib.Path(args.current_receipt or paths["currentReceipt"]),
        "currentReview": pathlib.Path(args.current_review or paths["currentReview"]),
        "cache": pathlib.Path(args.source_cache or paths["cache"]),
        "faceEvidence": pathlib.Path(args.face_evidence or paths["faceEvidence"]),
        "preparation": pathlib.Path(args.preparation or paths["preparation"]),
    }
    originals_roots = [*map(pathlib.Path, paths["originals"]), *map(pathlib.Path, args.originals or ())]
    for label, path in sources.items():
        if not path.exists():
            raise UniverseError(f"missing {label}: {path}")
        if _in_universe_area(path, out_root):
            raise UniverseError(f"{label} must not be inside the universe Sandbox: {path}")
    print("reading evidence ...", flush=True)
    pre_rows = load_pre_rows(sources["preReceipt"])
    placements = current_placements(load_review_records(sources["currentReview"]),
                                    load_current_moves(sources["currentReceipt"]))
    prep_data, prep_by_hash = load_preparation(sources["preparation"], args.preparation_sha256)
    prep_by_source = {}
    for row in pre_rows:
        candidates = prep_by_hash.get(row["sourceHash"], ())
        exact = [item for item in candidates if item["source"] == row["source"]]
        if exact or candidates:
            prep_by_source[row["source"]] = (exact or sorted(candidates, key=lambda item: item["source"]))[0]
    cache = engine.Cache(sources["cache"])
    settings = effective_settings(cfg, policy)
    vectors = Vectors(cache, sources["preparation"], prep_by_source, settings["minFace"])

    def factory(all_sources):
        vectors.measure(all_sources)
        return vectors

    selection = select_universe(
        pre_rows, placements, prep_by_hash, factory, policy,
        seeds=args.seed, includes=args.include,
        band=args.expand_band, hop2_band=args.hop2_band,
        hops=args.hops, max_photos=args.max_photos,
    )
    seed_names = sorted({_identity_name(key) for keys in selection["seeds"].values() for key in keys})
    staging_folders = assign_destinations(selection["photos"], args.mode, seed_names)
    lookup = Originals(sources["preparation"], prep_data, prep_by_hash, originals_roots)
    missing = []
    for photo in selection["photos"]:
        origin, path = lookup.find(photo)
        photo["bytesFrom"] = origin
        photo["bytesPath"] = None if path is None else str(path)
        if path is None:
            missing.append(photo["preSource"])
    counts = _counts(selection, staging_folders)
    _print_preview(selection, counts, missing, time.perf_counter() - started)
    if args.disposable_no_backup:
        print("  reset-only: no retained source copy; sealed preparation and Working evidence remain")
    if missing:
        raise UniverseError(f"{len(missing)} selected photo(s) have no verified pre-rebase bytes; refusing")
    if not apply:
        return 0

    manifest = {
        "kind": MANIFEST_KIND, "schemaVersion": SCHEMA_VERSION, "name": args.name, "mode": args.mode,
        "createdAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "parameters": parameters,
        "implementationSHA256": metadata.content_sha256(pathlib.Path(__file__)),
        "evidence": {
            label: {"path": str(path), "sha256": _sha256(path) if path.is_file() else None}
            for label, path in sources.items()
        },
        "preparationManifestSHA256": args.preparation_sha256,
        "recovery": "reset-only" if args.disposable_no_backup else "universe-source",
        "originalsRoots": [str(path) for path in originals_roots],
        "counts": counts, "selection": selection, "stagingFolders": staging_folders, "files": [],
    }
    files = manifest["files"]
    thumbs = {}
    try:
        staging.mkdir(parents=True)
        (staging / "Various" / "gallery").mkdir(parents=True)
        for folder in staging_folders:
            (staging / pathlib.PurePosixPath(folder)).mkdir(parents=True, exist_ok=True)
        print(f"copying {len(selection['photos'])} verified originals ...", flush=True)
        for photo in selection["photos"]:
            relative = pathlib.PurePosixPath(photo["destination"])
            digest, size = _copy_verified(photo["bytesPath"], staging.joinpath(*relative.parts), photo["sourceSha256"])
            files.append({"kind": "working-photo", "path": f"Working/{relative}", "sha256": digest, "bytes": size})
            if not args.disposable_no_backup:
                pristine = pristine_root.joinpath(*relative.parts)
                digest, size = _copy_verified(photo["bytesPath"], pristine, photo["sourceSha256"])
                files.append({"kind": "universe-source", "path": f"{PRISTINE}/{relative}", "sha256": digest, "bytes": size})
            thumbs[photo["photoId"]] = _thumbnail(staging.joinpath(*relative.parts))
        reports_relative = cw.storage_root(cfg, "reports", root=out_root).relative_to(out_root)
        likeness_relative = cw.storage_root(cfg, "likeness", root=out_root).relative_to(out_root)
        prep = sources["preparation"]
        run_dir = prep.parents[4]
        complete_seal = run_dir / "preparation-origin.complete.json"
        sealed_root = (
            pathlib.Path(json.loads(complete_seal.read_text(encoding="utf-8"))["root"])
            if complete_seal.is_file() else run_dir.parents[2]
        )
        # Same path relative to Working as sealed, so the rebase can verify the relocation.
        prep_run_relative = run_dir.relative_to(sealed_root)
        print(f"copying sealed preparation {run_dir.name} (verifying every file) ...", flush=True)
        for seal in ("preparation-origin.start.json", "preparation-origin.complete.json"):
            if (run_dir / seal).is_file():
                digest, size = _copy_verified(run_dir / seal, staging / prep_run_relative / seal)
                files.append({"kind": "preparation", "path": f"Working/{(prep_run_relative / seal).as_posix()}",
                              "sha256": digest, "bytes": size})
        for path in _working_tree_files(run_dir / "preparation"):
            relative = prep_run_relative / path.relative_to(run_dir)
            digest, size = _copy_verified(path, staging / relative)
            files.append({"kind": "preparation", "path": f"Working/{relative.as_posix()}", "sha256": digest, "bytes": size})
        if _sha256(staging / prep_run_relative / prep.relative_to(run_dir) / "manifest.json") != args.preparation_sha256:
            raise UniverseError("copied preparation manifest differs from the requested seal")
        cache_relative = likeness_relative / "general" / sources["cache"].name
        targets = [(staging, "working-likeness", "Working")]
        if not args.disposable_no_backup:
            targets.append((pristine_root, "universe-source", PRISTINE))
        for target_root, kind, prefix in targets:
            digest, size = _copy_verified(sources["cache"], target_root / cache_relative)
            files.append({"kind": kind, "path": f"{prefix}/{cache_relative.as_posix()}", "sha256": digest, "bytes": size})
            for path in _working_tree_files(sources["faceEvidence"]):
                relative = likeness_relative / "general" / "face-evidence" / path.relative_to(sources["faceEvidence"])
                digest, size = _copy_verified(path, target_root / relative)
                files.append({"kind": kind, "path": f"{prefix}/{relative.as_posix()}", "sha256": digest, "bytes": size})
        universe_dir = staging / reports_relative.joinpath(*UNIVERSE_REPORTS)
        universe_dir.mkdir(parents=True)
        manifest["preparationReuse"] = {
            "path": str(out_root / prep_run_relative / prep.relative_to(run_dir)),
            "sha256": args.preparation_sha256,
            "cache": str(out_root / cache_relative),
        }
        manifest["elapsedSeconds"] = round(time.perf_counter() - started, 1)
        (universe_dir / "index.html").write_text(membership_html(manifest, thumbs), encoding="utf-8")
        if args.mode == "named":
            (universe_dir / "README-named-staging.md").write_text(_named_readme(selection, staging_folders), encoding="utf-8")
        manifest_path = universe_dir / "universe-manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        staging.rename(out_root)
    except BaseException:
        print(f"universe build stopped; partial staging preserved for inspection: {staging}"
              f"{' and ' + str(pristine_root) if pristine_root.exists() else ''}", file=sys.stderr)
        raise
    print(f"universe applied: {out_root}")
    print(f"manifest: {out_root / reports_relative.joinpath(*UNIVERSE_REPORTS) / 'universe-manifest.json'} "
          f"(sha256 {_sha256(out_root / reports_relative.joinpath(*UNIVERSE_REPORTS) / 'universe-manifest.json')})")
    print(f"membership report: {out_root / reports_relative.joinpath(*UNIVERSE_REPORTS) / 'index.html'}")
    print(f"reuse: --reuse-preparation \"{manifest['preparationReuse']['path']}\" "
          f"--reuse-preparation-sha256 {args.preparation_sha256} --cache \"{manifest['preparationReuse']['cache']}\"")
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


def _named_readme(selection, staging_folders):
    lines = ["# Named hand-pick staging", "",
             "Move photos you identify as this person from `Various/gallery` into the folder below.",
             "Named intake remains experimental: independent assessment and routing are incomplete,",
             "and differently named cast binding remains open. Review the runbook before applying.", ""]
    lines += [f"- `{folder}`" for folder in staging_folders]
    lines += ["", "## Candidates (seed score, original owner, current owner)", ""]
    for photo in sorted(selection["photos"], key=lambda row: -(row["seedScore"] or -1)):
        lines.append(f"- `{photo['destination']}`: {photo['seedScore']} | {photo['originalOwner']} | "
                     f"{photo['currentFolder']}/{photo['currentBucket']}")
    return "\n".join(lines) + "\n"


def _validated_source(folder, out_root, cfg, option):
    folder = pathlib.Path(folder).expanduser()
    if not folder.is_absolute():
        raise UniverseError(f"{option} must be absolute")
    if not folder.is_dir() or sandbox._is_reparse_point(folder):
        raise UniverseError(f"{option} is not a plain folder: {folder}")
    folder = folder.resolve()
    if _in_universe_area(folder, out_root):
        raise UniverseError(f"{option} must be outside the universe Sandbox")
    if _overlaps(folder, pathlib.Path(cw.production_root(cfg))):
        raise UniverseError(f"{option} must not be in Production (no new intake from Production)")
    return folder


def _top_level_images(folder, label, subfolder_reason):
    images, skipped = [], []
    for path in sorted(folder.iterdir(), key=lambda item: item.name.casefold()):
        name = f"{label}/{path.name}" if label else path.name
        if sandbox._is_reparse_point(path):
            skipped.append({"name": name, "reason": "linked entry"})
        elif path.is_dir():
            skipped.append({"name": name, "reason": subfolder_reason})
        elif path.suffix.casefold() not in IMAGE_EXTENSIONS:
            skipped.append({"name": name, "reason": "not an image"})
        else:
            images.append(path)
    return images, skipped


def source_folder_plan(folder, out_root, cfg):
    """Top-level images of a read-only folder; anything else is listed and skipped."""
    folder = _validated_source(folder, out_root, cfg, "--source-folder")
    images, skipped = _top_level_images(folder, "", "subfolder (only top-level images are copied)")
    return folder, [(path, f"Various/gallery/{path.name}") for path in images], skipped


def source_various_plan(folder, out_root, cfg):
    """A hand-sorted ``Various`` tree: ``gallery`` stays unnamed; each other subfolder is named intake.

    ``DIR/gallery/*`` plus ``DIR/Various/*`` and ``DIR/Various/gallery/*`` -> ``Various/gallery``.
    Other ``DIR/<Name>/*`` and ``DIR/<Name>/gallery/*`` -> ``Various/<Name>/gallery``;
    top-level ``x_*.txt`` and ``z_*.txt`` files stay beside the identity folder.
    Top-level files of DIR and deeper folders are skipped and listed.
    """
    folder = _validated_source(folder, out_root, cfg, "--source-various")
    planned, markers, skipped, unnamed_images = [], [], [], []
    for entry in sorted(folder.iterdir(), key=lambda item: item.name.casefold()):
        if sandbox._is_reparse_point(entry):
            skipped.append({"name": entry.name, "reason": "linked entry"})
            continue
        if not entry.is_dir():
            skipped.append({"name": entry.name, "reason": "top-level file (use gallery or a named folder)"})
            continue
        if entry.name.casefold() == "gallery":
            images, extra = _top_level_images(entry, entry.name, "nested folder inside gallery")
            unnamed_images += images
            skipped += extra
            continue
        if entry.name.casefold() == "various":
            images, extra = _top_level_images(entry, entry.name, "nested folder (only Various/gallery is read)")
            inner = entry / "gallery"
            if inner.is_dir() and not sandbox._is_reparse_point(inner):
                extra = [row for row in extra if row["name"].casefold() != f"{entry.name}/gallery".casefold()]
                more, deeper = _top_level_images(
                    inner, f"{entry.name}/gallery", "nested folder inside Various/gallery",
                )
                images += more
                extra += deeper
            unnamed_images += images
            skipped += extra
            continue
        if entry.name.startswith((".", "_")) or entry.name != entry.name.strip():
            skipped.append({"name": entry.name, "reason": "not a usable identity folder name"})
            continue
        images, extra = _top_level_images(entry, entry.name, "nested folder (only <Name>/gallery is read)")
        inner = entry / "gallery"
        if inner.is_dir() and not sandbox._is_reparse_point(inner):
            extra = [row for row in extra if row["name"] != f"{entry.name}/gallery"]
            more, deeper = _top_level_images(inner, f"{entry.name}/gallery", "nested folder inside gallery")
            images += more
            extra += deeper
        marker_names = set()
        for marker in sorted(entry.iterdir(), key=lambda item: item.name.casefold()):
            if (marker.is_file() and not sandbox._is_reparse_point(marker)
                    and marker.suffix.casefold() == ".txt"
                    and marker.name.casefold().startswith(("x_", "z_"))):
                markers.append((marker, f"Various/{entry.name}/{marker.name}"))
                marker_names.add(f"{entry.name}/{marker.name}".casefold())
        extra = [row for row in extra if row["name"].casefold() not in marker_names]
        names = collections.Counter(path.name.casefold() for path in images)
        clashes = sorted(name for name, count in names.items() if count > 1)
        if clashes:
            raise UniverseError(f"{entry.name}: same file name at both levels: {', '.join(clashes[:5])}")
        planned += [(path, f"Various/{entry.name}/gallery/{path.name}") for path in images]
        skipped += extra
    names = collections.Counter(path.name.casefold() for path in unnamed_images)
    clashes = sorted(name for name, count in names.items() if count > 1)
    if clashes:
        raise UniverseError(f"Various: same file name in combined unnamed pool: {', '.join(clashes[:5])}")
    planned += [(path, f"Various/gallery/{path.name}") for path in unnamed_images]
    return folder, planned, markers, skipped


def workflow_selected_arrivals(images, cfg):
    """Arrivals whose stable ID is a workflow-selected photo and whose name is not yet ID-bearing.

    Since IU7 the SIMPLE rebase moves and renames such a photo like any other
    and records a replacement proposal. This is reported only; the tool does
    not rename or skip anything.
    """
    from tools.art import originals
    from tools.art.likeness_library import normal_import

    names = list(cfg.get("photos", {}).values())
    for flow in cfg.get("flows", {}).values():
        names.extend(flow.get("photos", {}).values())
    selected = {}
    for name in names:
        photo_id = metadata.photo_id_from_name(name) if isinstance(name, str) else None
        if photo_id:
            selected[photo_id] = name
    found = []
    for path in images:
        if metadata.photo_id_from_name(path.name):
            continue
        try:
            photo_id = metadata.photo_id_from_name(normal_import._arrival_name(path, originals, metadata))
        except ValueError:
            continue
        if photo_id in selected:
            found.append({"name": path.name, "photoId": photo_id, "workflowPhoto": selected[photo_id]})
    return found


def _build_empty(args, cfg, out_root, staging, pristine_root, parameters, *, apply, started):
    parameters = {key: parameters[key] for key in ("name", "mode", "outRoot")}
    parameters["sourceFolder"] = args.source_folder
    parameters["sourceVarious"] = args.source_various
    parameters["disposableNoBackup"] = args.disposable_no_backup
    standard_size = tuple(cfg.get("standardSize") or cw.DEFAULT_STANDARD_SIZE)
    if standard_size != cw.DEFAULT_STANDARD_SIZE:
        parameters["standardSize"] = list(standard_size)
    if args.source_various:
        folder, images, marker_files, skipped = source_various_plan(args.source_various, out_root, cfg)
    elif args.source_folder:
        folder, images, skipped = source_folder_plan(args.source_folder, out_root, cfg)
        marker_files = []
    else:
        folder, images, skipped = None, [], []
        marker_files = []
    planned = []
    for path, destination in images:
        stat = path.stat()
        planned.append({"name": path.name, "source": str(path), "destination": destination,
                        "sha256": _sha256(path), "bytes": stat.st_size, "mtimeNs": stat.st_mtime_ns})
    planned_markers = []
    for path, destination in marker_files:
        stat = path.stat()
        planned_markers.append({"name": path.name, "source": str(path), "destination": destination,
                                "sha256": _sha256(path), "bytes": stat.st_size, "mtimeNs": stat.st_mtime_ns})
    duplicates = sum(count - 1 for count in collections.Counter(row["sha256"] for row in planned).values())
    selected_arrivals = workflow_selected_arrivals([path for path, _ in images], cfg)
    by_folder = collections.Counter(row["destination"].rsplit("/", 1)[0] for row in planned)
    print(f"empty universe Sandbox preview: {out_root}")
    print("  layout: Various/gallery, reports root with universe manifest; no catalogue, cache, preparation or history")
    if "standardSize" in parameters:
        print(f"  standard size: {standard_size[0]}x{standard_size[1]} (root {cw.STANDARD_SIZE_MARKER}; every later step "
              f"needs the global standardSize, or {cw.STANDARD_SIZE_ENV} for a trial, to match)")
    if args.disposable_no_backup:
        print("  reset-only: no retained source copy; external inputs are not changed")
    if folder is not None:
        print(f"  source folder (read-only): {folder}")
        print(f"  images to copy: {len(planned)} "
              f"({sum(row['bytes'] for row in planned) / 1048576:.1f} MiB; byte-identical extra copies: {duplicates})")
        print(f"  identity markers to copy: {len(planned_markers)}")
        for name, count in sorted(by_folder.items(), key=lambda item: (item[0] != "Various/gallery", item[0])):
            print(f"    {name}: {count}")
        print(f"  skipped entries: {len(skipped)}")
        for row in skipped[:20]:
            print(f"    {row['name']}: {row['reason']}")
        for row in selected_arrivals:
            print(f"  note: workflow-selected photo {row['photoId']} ({row['workflowPhoto']}) arrives as "
                  f"{row['name']}; it moves like any photo and the rebase records a replacement proposal "
                  "(IU7); workspaces.json is never changed")
    print(f"  preview {time.perf_counter() - started:.1f}s")
    if not apply:
        return 0
    reports_relative = cw.storage_root(cfg, "reports", root=out_root).relative_to(out_root)
    universe_relative = reports_relative.joinpath(*UNIVERSE_REPORTS)
    files = []
    staging.mkdir(parents=True)
    try:
        (staging / "Various" / "gallery").mkdir(parents=True)
        (staging / universe_relative).mkdir(parents=True)
        if "standardSize" in parameters:
            (staging / cw.STANDARD_SIZE_MARKER).write_text(
                json.dumps({"standardSize": list(standard_size)}) + "\n", encoding="utf-8")
        if planned:
            print(f"copying {len(planned)} originals (SHA-256 verified) ...", flush=True)
        for row in planned:
            relative = pathlib.PurePosixPath(row["destination"])
            targets = [(staging, "working-photo", "Working")]
            if not args.disposable_no_backup:
                targets.append((pristine_root, "universe-source", PRISTINE))
            for target_root, kind, prefix in targets:
                digest, size = _copy_verified(row["source"], target_root.joinpath(*relative.parts), row["sha256"])
                if (target_root.joinpath(*relative.parts)).stat().st_mtime_ns != row["mtimeNs"]:
                    raise UniverseError(f"copy did not preserve the modified time: {relative}")
                files.append({"kind": kind, "path": f"{prefix}/{relative}", "sha256": digest, "bytes": size,
                              "source": row["source"], "mtimeNs": row["mtimeNs"]})
        for row in planned_markers:
            relative = pathlib.PurePosixPath(row["destination"])
            targets = [(staging, "working-marker", "Working")]
            if not args.disposable_no_backup:
                targets.append((pristine_root, "universe-source-marker", PRISTINE))
            for target_root, kind, prefix in targets:
                destination = target_root.joinpath(*relative.parts)
                digest, size = _copy_verified(row["source"], destination, row["sha256"])
                if destination.stat().st_mtime_ns != row["mtimeNs"]:
                    raise UniverseError(f"copy did not preserve the modified time: {relative}")
                files.append({"kind": kind, "path": f"{prefix}/{relative}", "sha256": digest, "bytes": size,
                              "source": row["source"], "mtimeNs": row["mtimeNs"]})
        policy_path = pathlib.Path(args.policy) if args.policy else ROOT / "data" / "art" / "likeness-engine-policy.json"
        named_folders = sum(1 for key in by_folder if key != "Various/gallery")
        (staging / "README-universe.md").write_text(
            empty_readme(out_root, policy_path, args.name, named_folders,
                         disposable_no_backup=args.disposable_no_backup), encoding="utf-8")
        manifest = {
            "kind": MANIFEST_KIND, "schemaVersion": SCHEMA_VERSION, "name": args.name, "mode": "empty",
            "createdAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "parameters": parameters,
            "implementationSHA256": metadata.content_sha256(pathlib.Path(__file__)),
            "sourceFolder": None if folder is None else str(folder),
            "sourceLayout": "various" if args.source_various else "flat",
            "recovery": "reset-only" if args.disposable_no_backup else "universe-source",
            "foldersCopied": dict(sorted(by_folder.items())),
            "skipped": skipped,
            "workflowSelectedArrivals": selected_arrivals,
            "counts": {"photos": len(planned), "identityMarkers": len(planned_markers),
                       "byteIdenticalExtraCopies": duplicates, "skipped": len(skipped)},
            "files": files,
            "elapsedSeconds": round(time.perf_counter() - started, 1),
        }
        (staging / universe_relative / "universe-manifest.json").write_text(
            json.dumps(manifest, indent=1), encoding="utf-8")
        staging.rename(out_root)
    except BaseException:
        print(f"empty universe build stopped; partial staging preserved for inspection: {staging}"
              f"{' and ' + str(pristine_root) if pristine_root.exists() else ''}", file=sys.stderr)
        raise
    manifest_path = out_root / universe_relative / "universe-manifest.json"
    print(f"empty universe applied: {out_root} ({len(planned)} photo(s) in {len(by_folder)} Various folder(s))")
    print(f"manifest: {manifest_path} (sha256 {_sha256(manifest_path)})")
    print(f"next steps: {out_root / 'README-universe.md'}")
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


def _counts(selection, staging_folders):
    photos = selection["photos"]
    reasons = collections.Counter(photo["reasons"][0].split(":", 1)[0] for photo in photos)
    return {
        "identities": len(selection["identities"]),
        "identitiesByHop": dict(sorted(collections.Counter(row["hop"] for row in selection["identities"]).items())),
        "photos": len(photos),
        "photosByHop": dict(sorted(collections.Counter(photo["hop"] for photo in photos).items())),
        "photosByPrimaryReason": dict(sorted(reasons.items())),
        "photosWithUsableVector": sum(photo["usableVector"] for photo in photos),
        "interestingNotIncluded": len(selection["interestingNotIncluded"]),
        "boundedOut": len(selection["boundedOut"]),
        "excluded": len(selection["excluded"]),
        "notFound": len(selection["notFound"]),
        "namedStagingFolders": len(staging_folders),
    }


def _print_preview(selection, counts, missing, seconds):
    print(f"universe selection ({selection['band']} >= {selection['bandMinimum']}, hops={selection['hops']}, "
          f"hop2 {selection['hop2Band']} >= {selection['hop2Minimum']}; centering: {selection['centering']})")
    for request, keys in {**selection["seeds"], **selection["includes"]}.items():
        print(f"  resolved {request} -> {', '.join(keys)}")
    for name in selection["notFound"]:
        print(f"  NOT FOUND: {name}")
    for row in selection["identities"]:
        print(f"  identity hop{row['hop']} {row['identity']}: {row['reason']} best={row['bestScore']} via={row['via']}")
    for row in selection["interestingNotIncluded"][:40]:
        print(f"  interesting (not included) {row['identity']}: {row['bestScore']} [{row['scoreBasis']}] photos={row['photos']}")
    if len(selection["interestingNotIncluded"]) > 40:
        print(f"  ... {len(selection['interestingNotIncluded']) - 40} more interesting identities in the report")
    for row in selection["boundedOut"]:
        print(f"  bounded out: {row}")
    for key, value in counts.items():
        print(f"  {key}: {value}")
    print(f"  missing verified bytes: {len(missing)}")
    for source in missing[:20]:
        print(f"    {source}")
    print(f"  preview {seconds:.1f}s")


def check(args, cfg):
    out_root = validate_out_root(args.out_root, cfg, allow_current=True)
    if not out_root.is_dir():
        raise UniverseError(f"no universe Working at {out_root}")
    reports = cw.storage_root(cfg, "reports", root=out_root)
    manifest_path = reports.joinpath(*UNIVERSE_REPORTS) / "universe-manifest.json"
    if not manifest_path.is_file():
        raise UniverseError(f"no universe manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("kind") != MANIFEST_KIND or manifest.get("schemaVersion") != SCHEMA_VERSION:
        raise UniverseError("not a universe manifest")
    receipts = sorted((reports / "runs").glob("normal-rebase-*.json"))
    applied = sorted(
        path.name for path in receipts
        if not path.name.endswith("-preview.json")
        and json.loads(path.read_text(encoding="utf-8")).get("status") == "applied"
    )
    results = collections.Counter()
    failures = []
    if manifest["mode"] == "snapshot":
        from . import normal_transaction

        binding = manifest["snapshotBinding"]
        binding_digest = hashlib.sha256(
            json.dumps(binding, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        if (binding_digest != manifest["snapshotSHA256"] or binding["destination"] != str(out_root)
                or binding["name"] != manifest["name"] or manifest["workingRoot"] != str(out_root)
                or binding["localWorkflowSelections"] is not True
                or manifest["localWorkflowSelections"] is not True):
            raise UniverseError("snapshot manifest differs from its bound inventory")
        if binding.get("snapshotType") == "current-state-selective":
            inventory = binding["inventory"]
            if (manifest.get("snapshotType") != "current-state-selective"
                    or binding.get("currentSelectionVersion") != 2
                    or manifest.get("currentSelectionVersion") != 2
                    or manifest["directories"] != inventory["directories"]
                    or manifest.get("selectedFolders") != binding["selectedFolders"]
                    or manifest.get("dependencyFolders") != binding["dependencyFolders"]
                    or manifest.get("qualityHolds") != binding.get("qualityHolds")
                    or manifest.get("retainedLinks") != binding.get("retainedLinks")):
                raise UniverseError("current-state snapshot differs from its bound selection")
            included_folders = set(binding["selectedFolders"]) | set(binding["dependencyFolders"])
            held_folders = {row["folder"] for row in binding.get("qualityHolds", [])}
            scored_folders = {row["folder"] for row in binding.get("rivals", [])}
            if not held_folders <= included_folders or held_folders & scored_folders:
                raise UniverseError("current-state quality holds are not separately included from scored rivals")
            quality_rows = {row["source"]: row for row in binding.get("qualityEvidence", [])}
            for seed in binding.get("seeds", []):
                references = binding.get("seedReferences", {}).get(seed, [])
                if not references or any(
                    (row := quality_rows.get(source)) is None
                    or row["folder"] != seed or row["bucket"] != "gallery"
                    or row["referenceEligible"] is not True
                    for source in references
                ):
                    raise UniverseError(f"{seed}: bound seed references are missing or ineligible")
            metadata.load_catalog(out_root / ".likeness-library.json")
            from . import cast_workflow
            cast_workflow.effective_local_selection(cfg, out_root)
            report_path = reports.joinpath(*UNIVERSE_REPORTS) / "index.html"
            if (not report_path.is_file() or sandbox._is_reparse_point(report_path)
                    or _sha256(report_path) != manifest.get("currentReportSHA256")):
                results["snapshot-report:FAILED"] += 1
                failures.append("current-state quality report is missing or differs from its bound digest")
            for retained_link in binding.get("retainedLinks", []):
                if not _verify_retained_link(out_root, retained_link):
                    results["retained-link:FAILED"] += 1
                    failures.append(f"retained-processing link failed: {retained_link.get('current')}")
            directory_set = set(inventory["directories"])
            roots = sorted(
                relative for relative in directory_set
                if pathlib.PurePosixPath(relative).parent.as_posix() not in directory_set
            )
            roots.extend(
                relative for relative in inventory["files"]
                if not any(relative.startswith(folder + "/") for folder in roots)
            )
            reports_relative = cw.storage_root(cfg, "reports", root=out_root).relative_to(out_root)
            actual_inventory = _current_inventory(
                out_root, roots, excluded=[(reports_relative / "library").as_posix(), *CENTERING_STATE],
            )
            if actual_inventory != inventory:
                results["snapshot-inventory:FAILED"] += 1
                failures.append("current-state snapshot files differ from their bound inventory")
            expected = {"Working/" + path: row for path, row in inventory["files"].items()}
        else:
            if manifest["directories"] != binding["inventory"]["directories"]:
                raise UniverseError("snapshot directories differ from their bound inventory")
            expected = {"Working/" + path: row for path, row in binding["inventory"]["files"].items()}
            if "Working/.likeness-library.json" not in expected:
                expected["Working/.likeness-library.json"] = {
                    key: binding["catalogue"][key] for key in ("bytes", "sha256")
                }
        entries = manifest["files"]
        actual = {row["path"]: {"bytes": row["bytes"], "sha256": row["sha256"]} for row in entries}
        if len(entries) != len(actual) or actual != expected or any(
            row["kind"] != "snapshot-file" for row in entries
        ):
            raise UniverseError("snapshot manifest files differ from its bound inventory")
        for relative in manifest["directories"]:
            path = normal_transaction.safe(out_root, relative)
            if not path.is_dir() or sandbox._is_reparse_point(path):
                failures.append("Working/" + relative)
                results["snapshot-directory:FAILED"] += 1
            else:
                results["snapshot-directory:verified"] += 1
    for entry in manifest["files"]:
        path = recorded_path(out_root, entry["path"])
        ok = path.is_file() and path.stat().st_size == entry["bytes"] and _sha256(path) == entry["sha256"]
        if ok:
            results[f"{entry['kind']}:verified"] += 1
        elif entry["kind"] == "working-photo" and applied and manifest.get("recovery") != "reset-only":
            # An applied rebase moves and renames Working photos; Universe-Source keeps the originals.
            results[f"{entry['kind']}:moved-by-applied-rebase"] += 1
        elif entry["kind"] == "working-likeness" and receipts:
            # Any rebase preview or apply may extend the Working cache.
            results[f"{entry['kind']}:updated-by-rebase"] += 1
        else:
            results[f"{entry['kind']}:FAILED"] += 1
            failures.append(entry["path"])
    evidence = collections.Counter()
    for label, row in (manifest.get("evidence") or {}).items():
        path = pathlib.Path(row["path"])
        if row.get("sha256") is None:
            evidence["folder-not-hashed"] += 1
        elif path.is_file() and _sha256(path) == row["sha256"]:
            evidence["unchanged"] += 1
        else:
            evidence["changed-since-creation"] += 1
            print(f"  note: read-only evidence changed since creation (not a failure): {label} {path}")
    print(f"universe check: {manifest['name']} ({manifest['mode']}); manifest sha256 {_sha256(manifest_path)}")
    print(f"  Various/gallery present: {(out_root / 'Various' / 'gallery').is_dir()}")
    print(f"  rebase receipts: {len(receipts)}; applied: {', '.join(applied) or 'none'}")
    for key, value in sorted(results.items()):
        print(f"  {key}: {value}")
    for key, value in sorted(evidence.items()):
        print(f"  evidence {key}: {value}")
    for path in failures[:20]:
        print(f"  FAILED {path}")
    if failures and applied and manifest.get("recovery") == "reset-only":
        print("  reset-only universe has no retained source copy; verify the applied rebase separately")
    if not manifest["files"] and not (out_root / "Various" / "gallery").is_dir():
        failures.append("Working/Various/gallery")
    return 1 if failures else 0


def _parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", action="append", default=[], help="seed identity CATEGORY/Name; repeatable")
    parser.add_argument("--include", action="append", default=[], help="extra identity CATEGORY/Name; repeatable")
    parser.add_argument("--name", required=True, help="universe ID, e.g. angelica-20261122")
    parser.add_argument("--out-root", help="new Universe root (default: Sovereign Territories Universes\\<name>); "
                        "a legacy ...\\Sovereign Territories Sandbox\\Working is still accepted")
    parser.add_argument("--expand-band", choices=BANDS, default="yellow", help="hop-1 band (default yellow)")
    parser.add_argument("--hop2-band", choices=BANDS, default="green", help="hop-2 band (default green)")
    parser.add_argument("--hops", type=int, choices=(0, 1, 2), default=1)
    parser.add_argument("--mode", choices=("blank", "named", "empty", "snapshot", "current"), default="blank")
    parser.add_argument("--snapshot-source", choices=("production", "working"),
                        help="snapshot mode: read-only Production or main Sandbox Working")
    parser.add_argument("--snapshot-sha256", help="snapshot mode: reviewed preview binding required for apply")
    parser.add_argument("--current-root", help="current mode: rebased Sandbox Working (defaults to main Working)")
    parser.add_argument("--rival-band", choices=BANDS,
                        help="current mode: include identities reaching this score band against any seed")
    parser.add_argument("--max-photos", type=int, default=1500, help="upper bound on selected photos")
    parser.add_argument("--policy", help="likeness policy JSON (score bands, minFace)")
    parser.add_argument("--pre-receipt", help="pre-rebase applied receipt with plan.sourceRows")
    parser.add_argument("--current-receipt", help="latest applied main-Sandbox rebase receipt")
    parser.add_argument("--current-review", help="latest people_gallery_review.html")
    parser.add_argument("--source-cache", help="face-vector cache to read and copy")
    parser.add_argument("--face-evidence", help="face-evidence folder to copy")
    parser.add_argument("--preparation", help="sealed selected-preparation folder to reuse")
    parser.add_argument("--preparation-sha256")
    parser.add_argument("--current-preparation-sha256", help="current mode: expected applied preparation manifest SHA-256")
    parser.add_argument("--originals", action="append", help="extra original-bytes roots (Source or backup); repeatable")
    parser.add_argument("--source-folder", help="--mode empty: read-only folder whose top-level images are copied "
                                                "into Various/gallery")
    parser.add_argument("--source-various", help="--mode empty: read-only hand-sorted tree; gallery and child "
                                                 "Various -> Various/gallery, other <Name> -> Various/<Name>/gallery")
    parser.add_argument("--disposable-no-backup", action="store_true",
                        help="preview/apply: do not copy Universe-Source; reset-only")
    parser.add_argument("--centering-reference", metavar="NAME|self",
                        help="required for preview/apply: registry centering reference to pin, or self")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="preview only (the default)")
    mode.add_argument("--apply", action="store_true", help="build the universe Sandbox")
    mode.add_argument("--check", action="store_true", help="rehash every recorded copy")
    return parser


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    if not NAME.fullmatch(args.name):
        parser.error("--name must be letters, digits, dot, underscore or hyphen")
    if args.mode not in ("empty", "snapshot") and not args.seed and not args.check:
        parser.error("--seed is required unless --mode empty or snapshot")
    if args.mode in ("empty", "snapshot") and (args.seed or args.include):
        parser.error("--mode empty or snapshot takes no --seed/--include")
    if args.mode == "snapshot" and not args.check and not args.snapshot_source:
        parser.error("--mode snapshot requires --snapshot-source")
    if args.mode not in ("snapshot", "current") and (args.snapshot_source or args.snapshot_sha256):
        parser.error("--snapshot-source and --snapshot-sha256 require --mode snapshot")
    if args.mode == "current" and args.snapshot_source:
        parser.error("--snapshot-source is not used by current-state snapshots")
    if args.mode != "current" and (
        args.current_root or args.current_preparation_sha256 or args.rival_band is not None
    ):
        parser.error("--current-root, --current-preparation-sha256 and --rival-band require --mode current")
    if args.mode == "current" and args.rival_band is None:
        args.rival_band = "green"
    if args.mode == "snapshot" and not args.check and not args.disposable_no_backup:
        parser.error("--mode snapshot requires --disposable-no-backup (reset-only)")
    if args.mode == "snapshot" and args.apply and not re.fullmatch(r"[0-9a-f]{64}", args.snapshot_sha256 or ""):
        parser.error("--mode snapshot --apply requires the reviewed --snapshot-sha256")
    if args.mode == "current" and args.apply and not re.fullmatch(r"[0-9a-f]{64}", args.snapshot_sha256 or ""):
        parser.error("--mode current --apply requires the reviewed --snapshot-sha256")
    if args.mode == "snapshot" and any((
        args.pre_receipt, args.current_receipt, args.current_review, args.source_cache,
        args.face_evidence, args.preparation, args.originals,
    )):
        parser.error("--mode snapshot does not take selected-universe evidence options")
    if args.mode == "current" and (args.include or args.pre_receipt or args.originals or args.disposable_no_backup):
        parser.error("--mode current takes --seed but not --include, --pre-receipt, --originals or "
                     "--disposable-no-backup")
    if args.mode != "current" and args.current_preparation_sha256:
        parser.error("--current-preparation-sha256 requires --mode current")
    if args.mode == "current" and args.preparation_sha256:
        parser.error("--preparation-sha256 is for pre-rebase selection; use --current-preparation-sha256")
    if args.source_folder and args.mode != "empty":
        parser.error("--source-folder requires --mode empty")
    if args.source_various and args.mode != "empty":
        parser.error("--source-various requires --mode empty")
    if args.source_folder and args.source_various:
        parser.error("use either --source-folder or --source-various")
    if args.disposable_no_backup and args.check:
        parser.error("--disposable-no-backup is only for preview or apply")
    if not args.check and not args.centering_reference:
        parser.error("--centering-reference NAME|self is required: pin a registry reference "
                     f"({', '.join(centering_reference.registry_names()) or 'none yet'}) or self")
    if args.max_photos < 1:
        parser.error("--max-photos must be positive")
    if args.preparation_sha256 is None:
        args.preparation_sha256 = PREPARATION_SHA256
    if not re.fullmatch(r"[0-9a-f]{64}", args.preparation_sha256.lower()):
        parser.error("--preparation-sha256 must be 64 hex digits")
    args.preparation_sha256 = args.preparation_sha256.lower()
    try:
        cfg = cw.load_cfg()
        paths = default_paths(cfg)
        if not args.out_root:
            args.out_root = str(paths["universes"] / args.name)
        if args.check:
            return check(args, cfg)
        policy = load_policy(args.policy)
        if args.centering_reference != centering_reference.SELF:
            centering_reference.load_registry(args.centering_reference)
        result = build(args, cfg, policy, paths, apply=args.apply)
        if result == 0 and args.apply:
            pin = centering_reference.write_pin(pathlib.Path(args.out_root), args.centering_reference)
            print(f"centering reference pinned: {args.centering_reference} ({pin})")
        return result
    except (OSError, ValueError, KeyError) as exc:
        print(f"universe sandbox stopped safely: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
