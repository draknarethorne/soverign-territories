"""Owned, content-verified standard photo derivatives; never infer ownership by suffix."""
import contextvars
import hashlib
import io
import json
import math
import os
import pathlib
import shutil
import time
from contextlib import contextmanager

from PIL import Image, ImageOps

import originals
from . import retained_preparation, verification_reads
from likeness_library.thumbnails import crop_thumbnail

SIZE = originals.cw.standard_size_override() or originals.cw.DEFAULT_STANDARD_SIZE
RECIPE = "standard-padded-head-chest-v1"
MANIFEST = ".photo-derivatives.json"
KINDS = {"padded": "full", "head": "head", "chest": "chest"}
_MANIFEST_BATCH = contextvars.ContextVar("derivative_manifest_batch", default=None)


@contextmanager
def manifest_batch():
    """Reuse and persist derivative manifests once across a publication staging operation."""
    current = _MANIFEST_BATCH.get()
    if current is not None:
        yield current
        return
    batch = {"documents": {}, "dirty": set()}
    token = _MANIFEST_BATCH.set(batch)
    try:
        yield batch
    finally:
        try:
            for path in sorted(batch["dirty"], key=os.fspath):
                _write_manifest(path, batch["documents"][path])
        finally:
            _MANIFEST_BATCH.reset(token)


def digest(path):
    return verification_reads.sha256(path)


class SourceFacts:
    """Lazily computed source hash and prepared state, shared across one photo's framings.

    Only valid while the source file is unchanged; create one per photo per operation.
    """

    def __init__(self, source):
        self.source = pathlib.Path(source)
        self._sha256 = None
        self._prepared = None

    @property
    def sha256(self):
        if self._sha256 is None:
            self._sha256 = digest(self.source)
        return self._sha256

    @property
    def prepared(self):
        if self._prepared is None:
            self._prepared = retained_preparation.source_is_prepared(self.source)
        return self._prepared


def manifest_path(folder):
    """<person>/944x1104/.photo-derivatives.json; its keys stay relative to the person folder."""
    return originals.cw.derivative_root(folder, SIZE) / MANIFEST


def manifest_owner(manifest):
    """The person folder a manifest belongs to (the legacy layout kept it in the person folder itself)."""
    manifest = pathlib.Path(manifest)
    root = originals.cw.derivative_root(manifest.parent.parent, SIZE)
    return manifest.parent.parent if manifest.parent.name == root.name else manifest.parent


def load(folder):
    path = manifest_path(folder)
    batch = _MANIFEST_BATCH.get()
    if batch is not None and path in batch["documents"]:
        return batch["documents"][path]
    reads = verification_reads.active()
    if reads is not None and path.exists():
        data = reads.document(path, 64 * 1024 * 1024)
    else:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"entries": {}}
    if batch is not None:
        batch["documents"][path] = data
    return data


def save(folder, data):
    path = manifest_path(folder)
    batch = _MANIFEST_BATCH.get()
    if batch is not None:
        batch["documents"][path] = data
        batch["dirty"].add(path)
        return
    _write_manifest(path, data)


def has_manifest(folder):
    path = manifest_path(folder)
    batch = _MANIFEST_BATCH.get()
    return path.exists() or (batch is not None and path in batch["dirty"])


def _write_manifest(path, data):
    verification_reads.before_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stage = path.with_suffix(".json.pending")
    stage.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    try:
        for attempt in range(6):
            try:
                os.replace(stage, path)
                break
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        if stage.exists():
            stage.unlink()
    if verification_reads.active() is not None:
        verification_reads.document(path, 64 * 1024 * 1024)


def relative_target(source, framing):
    """<W>x<H>/gallery/<kind>/<stem>[_head|_chest]_<W>x<H>.png, or <W>x<H>/review/<kind>/... for a Review photo (layout A)."""
    source = pathlib.Path(source)
    directory = originals.cw.derivative_dir(
        pathlib.Path(), KINDS[framing], SIZE, review=source.parent.name != "gallery")
    suffix = "" if framing == "padded" else f"_{framing}"
    return directory / f"{source.stem}{suffix}_{SIZE[0]}x{SIZE[1]}.png"


def legacy_key(key):
    """The layout A manifest key for a key written under a former layout (None when not one): the Nov-2
    944x1104/<kind>/ folders of Gallery copies, and the older <prefix>_944x1104 folders beside gallery."""
    path = pathlib.PurePosixPath(key)
    for old, new in originals.cw.legacy_derivative_dirs(pathlib.Path(), SIZE):
        if path.parent.as_posix() == old.as_posix():
            return (pathlib.PurePosixPath(new.as_posix()) / path.name).as_posix()
    return None


REVIEW_REASON = "Review photo; head/chest framing is made when it is accepted into the gallery"


def review_source(source):
    """A photo in a review folder: only its full (padded) 944x1104 version is maintained."""
    return pathlib.PurePath(source).parent.name == "review"


def verified(source, framing, box=None, facts=None):
    source = pathlib.Path(source)
    return _verified(source, framing, box, load(source.parent.parent), facts)


def _verified(source, framing, box, data, facts=None):
    source = pathlib.Path(source)
    facts = _facts_for(source, facts)
    folder = source.parent.parent
    key = relative_target(source, framing).as_posix()
    record = data["entries"].get(key)
    target = folder / key
    if not record or not target.is_file():
        raise ValueError(f"Missing maintained {framing}: {source}; run bin\\people-gallery.cmd --apply")
    if framing != "padded" and box is None:
        raise ValueError(f"Unavailable {framing}: {source}; no usable cached face")
    if (record.get("recipe") != RECIPE or record.get("source") != source.relative_to(folder).as_posix()
            or record.get("sourceSha256") != facts.sha256 or record.get("sha256") != digest(target)
            or record.get("sourcePrepared", False) != facts.prepared
            or (framing != "padded" and box is not None and record.get("box") != list(box))):
        raise ValueError(f"Stale or edited maintained {framing}: {target}; run maintenance")
    return target, record


def _facts_for(source, facts):
    if facts is None:
        return SourceFacts(source)
    if facts.source != pathlib.Path(source):
        raise ValueError(f"source facts belong to {facts.source}, not {source}")
    return facts


def plan_remainder_split(root, split):
    """Partition only fully verified derivatives belonging to the frozen original inventory."""
    from .normal_transaction import safe

    root = pathlib.Path(root).resolve()
    owner = safe(root, split["sourceFolder"])
    manifest = manifest_path(owner)
    if not manifest.exists():
        return None
    data = load(owner)
    if not isinstance(data, dict) or set(data) != {"entries"} or not isinstance(data["entries"], dict):
        raise ValueError(f"{manifest}: unsupported derivative manifest")
    partition = split["photoPartition"]
    disposition = {
        row["source"]: "kept" for row in partition["keptTrustedPhotos"]
    } | {
        row["source"]: "displaced" for row in partition["displacedPhotos"]
    } | {
        source: "outgoing" for source in partition["otherDispositions"]
    }
    records = []
    for key, entry in sorted(data["entries"].items()):
        if not isinstance(key, str) or not isinstance(entry, dict) or not isinstance(entry.get("source"), str):
            raise ValueError(f"{manifest}: malformed derivative entry")
        source_relative = (pathlib.PurePosixPath(split["sourceFolder"]) / entry["source"]).as_posix()
        if source_relative not in disposition:
            raise ValueError(f"{manifest}: derivative source is outside the frozen split inventory")
        source = safe(root, source_relative)
        matches = [kind for kind in KINDS if relative_target(source, kind).as_posix() == key]
        if len(matches) != 1:
            raise ValueError(f"{manifest}: unsupported derivative path {key}")
        target, _record = _verified(source, matches[0], entry.get("box"), data)
        relative = target.relative_to(root).as_posix()
        safe(root, relative)
        records.append({
            "source": source_relative, "path": relative, "sha256": entry["sha256"],
            "disposition": disposition[source_relative], "key": key,
        })
    return {
        "manifest": manifest.relative_to(root).as_posix(), "sha256": digest(manifest), "records": records,
    }


def stage_remainder_split(root, stage, split):
    """Stage verified displaced derivatives and divide their owner manifests."""
    from .normal_transaction import safe

    root, stage = pathlib.Path(root).resolve(), pathlib.Path(stage).resolve()
    plan = plan_remainder_split(root, split)
    if plan != split.get("derivativePlan"):
        raise ValueError(f"{split['sourceFolder']}: derivative ownership changed since preview")
    if plan is None:
        return {}
    displaced = [row for row in plan["records"] if row["disposition"] == "displaced"]
    if not displaced:
        return {}
    data = load(safe(root, split["sourceFolder"]))
    displaced_keys = {row["key"] for row in displaced}
    old_data = {"entries": {key: value for key, value in data["entries"].items() if key not in displaced_keys}}
    new_data = {"entries": {key: value for key, value in data["entries"].items() if key in displaced_keys}}
    save(safe(stage, split["sourceFolder"]), old_data)
    save(safe(stage, split["destinationFolder"]), new_data)
    removed = {}
    for row in displaced:
        source = safe(root, row["path"])
        destination = safe(stage, (pathlib.PurePosixPath(split["destinationFolder"]) / row["key"]).as_posix())
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists() or destination.is_symlink():
            raise ValueError(f"staged derivative destination already exists: {destination}")
        shutil.copy2(source, destination)
        if digest(destination) != row["sha256"]:
            raise ValueError(f"derivative changed during split staging: {row['path']}")
        removed[row["path"]] = row["sha256"]
    return removed


def render(source, framing, box):
    """Deterministic bytes shared by maintenance, omission proof and recovery."""
    prepared = retained_preparation.source_is_prepared(source)
    return render_pixels(source, framing, box, prepared=prepared)


def render_pixels(source, framing, box, *, prepared):
    """Render pixels; prepared=True requires independently verified retained lineage."""
    output = io.BytesIO()
    if framing == "padded":
        originals.fit(source, output, SIZE, box, cleanup=not prepared)
    elif framing == "head":
        if not box or not originals.headshot(source, output, SIZE, box, cleanup=not prepared):
            raise ValueError(f"head cannot be reproduced: {source}")
    elif framing == "chest":
        if not box:
            raise ValueError(f"chest cannot be reproduced: {source}")
        with Image.open(source) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            import screens
            if not prepared and screens.is_reel_ui(image):
                if not screens.head_clear(box):
                    raise ValueError(f"face under screenshot UI: {source}")
                x0, y0, x1, y1 = screens.clean_box(image.size)
                width, height = image.size
                box = [(box[0] * width - x0) / (x1 - x0), (box[1] * height - y0) / (y1 - y0),
                       box[2] * width / (x1 - x0), box[3] * height / (y1 - y0)]
                image = image.crop((x0, y0, x1, y1))
            crop_thumbnail(image, box, "chest", SIZE).save(output, format="PNG")
    else:
        raise ValueError(f"unknown derivative framing: {framing}")
    return output.getvalue()


def expected_unavailability(source, framing, box, px, faces, *, review_policy=True):
    """Explain only known policy exclusions; malformed or unreadable cache data stays actionable.
    review_policy=False leaves out the Review-photo rule (a face-quality check asks whether framing could be made at all)."""
    if framing not in ("head", "chest"):
        return None
    if review_policy and review_source(source):
        return REVIEW_REASON
    valid_box = (
        isinstance(box, (list, tuple)) and len(box) == 4
        and all(isinstance(value, (int, float)) and math.isfinite(value) for value in box)
        and box[2] > 0 and box[3] > 0
    )
    if faces == 0 and not box and px == 0:
        return "no face detected; head/chest framing intentionally unavailable"
    if faces and faces > 0 and valid_box and isinstance(px, (int, float)) and px < originals.MIN_FACE_PX:
        return (f"detected face is {px:g}px, below the {originals.MIN_FACE_PX}px "
                "minimum; head/chest framing intentionally unavailable")
    if framing != "head" or not valid_box or not isinstance(px, (int, float)) or px < originals.MIN_FACE_PX:
        return None
    try:
        with Image.open(source) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
        if not retained_preparation.source_is_prepared(source):
            import screens
            if screens.is_reel_ui(image):
                if not screens.head_clear(box):
                    return None
                x0, y0, x1, y1 = screens.clean_box(image.size)
                width, height = image.size
                box = [(box[0] * width - x0) / (x1 - x0), (box[1] * height - y0) / (y1 - y0),
                       box[2] * width / (x1 - x0), box[3] * height / (y1 - y0)]
                image = image.crop((x0, y0, x1, y1))
        crop = originals.headshot_box(image.size, box, SIZE)
    except (OSError, ValueError, ZeroDivisionError):
        return None
    crop_height = crop[3] - crop[1]
    minimum = SIZE[1] * 0.3
    if crop_height < minimum:
        return (f"head crop is {crop_height}px high, below the {minimum:.1f}px minimum; "
                "head framing intentionally unavailable")
    return None


def _has_owned_framing(source, framing, data):
    relative = relative_target(source, framing)
    return (relative.as_posix() in data["entries"] or (pathlib.Path(source).parent.parent / relative).exists())


class SizeMismatch(RuntimeError):
    """A run's derivative size differs from its library's; stops the run rather than becoming a per-photo diagnostic."""


_SIZE_MARKERS = {}


def library_size(path):
    """The standard size a library declares in its root marker (nearest ancestor), or the default without one."""
    for folder in pathlib.Path(path).resolve().parents:
        if folder not in _SIZE_MARKERS:
            marker = folder / originals.cw.STANDARD_SIZE_MARKER
            _SIZE_MARKERS[folder] = (
                tuple(json.loads(marker.read_text(encoding="utf-8"))["standardSize"]) if marker.is_file() else None)
        if _SIZE_MARKERS[folder]:
            return _SIZE_MARKERS[folder]
    return originals.cw.DEFAULT_STANDARD_SIZE


def require_library_size(source):
    """Refuse to write derivatives whose size differs from the one the library declares (no mixed sizes in one library)."""
    declared = library_size(source)
    if tuple(declared) != tuple(SIZE):
        raise SizeMismatch(
            f"derivative size {SIZE[0]}x{SIZE[1]} differs from this library's {declared[0]}x{declared[1]} "
            f"({originals.cw.STANDARD_SIZE_MARKER}; set {originals.cw.STANDARD_SIZE_ENV} to match): {source}")


def maintain(source, box, px, *, apply=False, faces=None, facts=None):
    from . import fast_preparation

    source = pathlib.Path(source)
    if fast_preparation.deferred(source):
        return [], [f"INFO: FAST original; image editing and {SIZE[0]}x{SIZE[1]} outputs deferred: {source}"]
    if apply:
        require_library_size(source)
    facts = _facts_for(source, facts)
    folder = source.parent.parent
    data = load(folder)
    changes, diagnostics = [], []
    try:
        return _maintain(source, box, px, apply, faces, data, changes, diagnostics, facts)
    finally:
        # Completed framings remain recoverable even if a later render fails.
        if apply and changes:
            save(folder, data)


def _maintain(source, box, px, apply, faces, data, changes, diagnostics, facts):
    folder = source.parent.parent
    review_skipped = False
    for framing in ("padded", "head", "chest"):
        relative = relative_target(source, framing)
        target = folder / relative
        if framing != "padded" and review_source(source):
            # Intentional: a Review photo gets only its full version; an existing verified head/chest is left alone.
            if _has_owned_framing(source, framing, data):
                try:
                    _verified(source, framing, box, data, facts)
                except ValueError:
                    diagnostics.append(f"Stale or edited maintained {framing} remains for a Review photo: {target}")
                continue
            review_skipped = True
            continue
        if framing != "padded" and (not box or px < originals.MIN_FACE_PX):
            if _has_owned_framing(source, framing, data):
                diagnostics.append(f"Stale maintained {framing} remains although current face policy excludes it: {target}")
            else:
                reason = expected_unavailability(source, framing, box, px, faces)
                if reason:
                    diagnostics.append(f"INFO: {source}: {reason}")
                else:
                    diagnostics.append(f"{source}: {framing} unavailable (no usable cached face)")
            continue
        try:
            _verified(source, framing, box, data, facts)
            continue
        except ValueError:
            pass
        previous = data["entries"].get(relative.as_posix())
        try:
            payload = render(source, framing, box)
        except ValueError as exc:
            reason = expected_unavailability(source, framing, box, px, faces)
            if reason and not _has_owned_framing(source, framing, data):
                diagnostics.append(f"INFO: {source}: {reason}")
            else:
                diagnostics.append(str(exc))
            continue
        expected = hashlib.sha256(payload).hexdigest()
        if target.exists() and (not previous or previous.get("sha256") != digest(target)):
            if digest(target) != expected:
                diagnostics.append(f"Preserved unowned/edited asset: {target}")
                continue
        if not apply:
            changes.append(str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        stage = target.with_name(target.name + ".pending")
        try:
            if not target.exists() or digest(target) != expected:
                verification_reads.before_write(target)
                stage.write_bytes(payload)
                os.replace(stage, target)
            data["entries"][relative.as_posix()] = {
                "source": source.relative_to(folder).as_posix(), "sourceSha256": facts.sha256,
                "sha256": digest(target), "box": list(box) if box else None, "recipe": RECIPE,
                "sourcePrepared": facts.prepared,
            }
            changes.append(str(target))
        finally:
            if stage.exists():
                stage.unlink()
    if review_skipped:
        diagnostics.append(f"INFO: {source}: {REVIEW_REASON}")
    return changes, diagnostics


def thumbnail_key(source, framing, box=None):
    target, record = verified(source, framing, box)
    key = hashlib.sha256((RECIPE + record["sha256"]).encode()).hexdigest()[:12]
    return target, key


def _review_full_fallback(source, framing):
    """A Review photo's head/chest that the Review rule never made: the full (padded) version stands in, still verified."""
    if framing not in ("head", "chest") or not review_source(source):
        return False
    source = pathlib.Path(source)
    return not _has_owned_framing(source, framing, load(source.parent.parent))


def thumbnail(source, framing, box=None, size=(320, 400), *, px=None, faces=None):
    """Return a verified-source preview, or a visibly diagnostic placeholder.
    A Review photo's head/chest preview is made from its verified full 944x1104 version (they are made on acceptance)."""
    import io
    from PIL import ImageDraw
    diagnostic = None
    from . import fast_preparation

    fast = None
    fallback = False
    try:
        fast = fast_preparation.deferred(source)
        if fast:
            with Image.open(source) as original:
                image = ImageOps.exif_transpose(original).convert("RGB")
                image.thumbnail(size, Image.Resampling.LANCZOS)
            key = hashlib.sha256(("fast-original-preview-v1" + digest(source) + str(size)).encode()).hexdigest()[:12]
            diagnostic = "INFO: FAST original preview; head/chest framing and 944x1104 outputs deferred"
        elif _review_full_fallback(source, framing):
            fallback = True
            target, record = verified(source, "padded")
            key = hashlib.sha256(("review-full-preview-v1" + RECIPE + record["sha256"] + framing + str(size))
                                 .encode()).hexdigest()[:12]
            with Image.open(target) as image:
                image = ImageOps.pad(image.convert("RGB"), size, Image.Resampling.LANCZOS,
                                     color=originals.STUDIO_GREY)
            diagnostic = f"INFO: {REVIEW_REASON}; preview shows the full 944x1104 version"
        else:
            target, key = thumbnail_key(source, framing, box)
            with Image.open(target) as image:
                image = image.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    except (OSError, ValueError, KeyError) as exc:
        # A refused lineage probe must not become an intentional framing exclusion.
        reason = (expected_unavailability(source, framing, box, px, faces)
                  if fast is False and not fallback else None)
        target = pathlib.Path(source).parent.parent / relative_target(source, framing)
        try:
            entry = load(pathlib.Path(source).parent.parent)["entries"].get(
                relative_target(source, framing).as_posix()
            )
        except (OSError, ValueError, KeyError):
            entry = True
        diagnostic = (f"INFO: {reason}" if reason and not entry and not target.exists() else str(exc))
        key = hashlib.sha256(diagnostic.encode()).hexdigest()[:12]
        image = Image.new("RGB", size, (245, 230, 215))
        notice = ("FAST original cannot be decoded" if fast else
                  "Intentional framing exclusion" if diagnostic.startswith("INFO: ")
                  else "Run gallery maintenance")
        ImageDraw.Draw(image).text((8, 12), f"{framing}: unavailable\n{notice}", fill="black")
    output = io.BytesIO()
    image.save(output, "JPEG", quality=84)
    return output.getvalue(), key, diagnostic


def prune(folder, work, *, apply=False, protected_names=()):
    """Archive only obsolete outputs still matching their exact ownership hash."""
    folder, work = pathlib.Path(folder), pathlib.Path(work)
    data = load(folder)
    changes, diagnostics = [], []
    for relative, record in list(data["entries"].items()):
        source = (folder / record["source"]).resolve()
        target = (folder / relative).resolve()
        if folder.resolve() not in source.parents or folder.resolve() not in target.parents:
            raise ValueError(f"Unsafe derivative manifest path in {folder}")
        expected_paths = {relative_target(source, framing).as_posix()
                          for framing in ("padded", "head", "chest")}
        if (record.get("recipe") != RECIPE or source.parent.name not in {"gallery", "review"}
                or relative not in expected_paths):
            if record.get("recipe") == RECIPE and legacy_key(relative) in expected_paths:
                diagnostics.append(f"Derivative still in a former layout; run bin\\originals.cmd to move it: {target}")
                continue
            diagnostics.append(f"Preserved unrecognized manifest entry: {target}")
            continue
        if source.exists() or not target.exists():
            continue
        if target.name.casefold() in protected_names:
            diagnostics.append(f"Preserved workflow-selected derivative: {target}")
            continue
        if digest(target) != record.get("sha256"):
            diagnostics.append(f"Preserved edited orphan: {target}")
            continue
        changes.append(str(target))
        if apply:
            destination = work / "_archive" / folder.relative_to(work) / relative
            if destination.exists():
                destination = destination.with_name(destination.stem + "_" + record["sha256"][:12] + destination.suffix)
            if destination.exists():
                diagnostics.append(f"Archive collision; retained {target}")
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            os.replace(target, destination)
            del data["entries"][relative]
            save(folder, data)
    return changes, diagnostics
