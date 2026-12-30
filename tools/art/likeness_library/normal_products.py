"""Selected-input preparation and products using the accepted native recipe."""
import json
import pathlib
import shutil
import time

from . import derivatives, file_links, metadata, retained_preparation


def _unformed_binding_evidence(moves, bindings):
    """Per bound folder, the ``unformedNamed`` record its moves carry (Dec 11 step 2).

    A folder is unformed only when every move into it carries the same evidence; a mix
    of unformed and ordinary moves into one identity fails closed.
    """
    folders = set(bindings.values())
    evidence, ordinary = {}, set()
    for move in moves:
        folder = pathlib.PurePosixPath(move["destination"]).parent.parent.as_posix()
        if folder not in folders:
            if "unformedNamedIdentity" in move:
                raise ValueError(f'{move["photoId"]}: unformed named move lands outside its bound identity')
            continue
        marker = move.get("unformedNamedIdentity")
        if marker is None:
            if pathlib.PurePosixPath(move["source"]).parent.parent.as_posix() != folder:
                ordinary.add(folder)
            continue
        record = {"usablePhotos": marker["usablePhotos"], "minimumUsablePhotos": marker["minimumUsablePhotos"]}
        if (move.get("referenceEligible") is not False or "trustedSourceVote" in move
                or "photoProtectionProvenance" in move
                or evidence.setdefault(folder, record) != record):
            raise ValueError(f'{move["photoId"]}: unformed named identity move is not nonvoting and consistent')
    mixed = sorted(set(evidence) & ordinary)
    if mixed:
        raise ValueError("unformed named identity mixes voting and nonvoting moves: " + ", ".join(mixed))
    return evidence


def _tuning():
    import image_preparation

    return image_preparation.machine_tuning


def _record_timing(timings, step, started):
    if timings is not None:
        timings.append({
            "step": step,
            "durationSeconds": time.perf_counter() - started,
        })


def validate_workers(workers):
    maximum = _tuning().max_workers()
    if isinstance(workers, bool) or not isinstance(workers, int) or not 1 <= workers <= maximum:
        raise ValueError(f"selected preparation workers must be an integer from 1 to {maximum}")


def default_workers():
    """``(workers, source)`` from this machine's tuning (local file, else capacity)."""
    import image_preparation

    return _tuning().preparation_workers(free_gib=image_preparation.available_memory_gb())


def require_worker_memory(workers):
    import image_preparation

    validate_workers(workers)
    if workers > 1:
        free = image_preparation.available_memory_gb()
        required = workers * _tuning().worker_memory_gib()
        if free is None or free < required:
            raise ValueError(
                f"{workers} preparation workers require at least {required:g} GiB available memory; "
                f"observed {free if free is not None else 'unavailable'} GiB"
            )


def prepare(root, run, paths, profile, *, workers=1, timing_steps=None):
    import image_preparation

    require_worker_memory(workers)
    root, run = pathlib.Path(root).resolve(), pathlib.Path(run).resolve()
    mirror = run / "inputs"
    selected = []
    started = time.perf_counter()
    for source in paths:
        target = mirror / source.relative_to(root)
        checksum = metadata.content_sha256(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if metadata.content_sha256(target) != checksum:
                raise ValueError(f"normal frozen input changed: {source}")
        else:
            shutil.copy2(source, target)
        if metadata.content_sha256(target) != checksum:
            raise OSError(f"normal frozen input copy changed: {source}")
        selected.append(target)
    _record_timing(timing_steps, "freeze and verify selected source inputs", started)
    output = mirror / "_reports" / "preparation" / "selected"
    started = time.perf_counter()
    generation_details = []
    with image_preparation.models.offline():
        if timing_steps is None:
            result = image_preparation.publish(
                mirror, output, selected, workers=workers,
                storage_mode="full" if profile == "full" else "lean",
            )
        else:
            result = image_preparation.publish(
                mirror, output, selected, workers=workers,
                storage_mode="full" if profile == "full" else "lean",
                timing_steps=generation_details,
            )
    _record_timing(timing_steps, "generate accepted native preparation", started)
    if timing_steps is not None:
        timing_steps[-1]["details"] = generation_details
    started = time.perf_counter()
    data = image_preparation.verify(mirror, output)
    _record_timing(timing_steps, "verify prepared artifacts and source bindings", started)
    if result:
        raise ValueError(f"selected preparation has unprocessable/assessment-failed inputs; retained report: {output}")
    from .clean_preparation import selected_path

    started = time.perf_counter()
    native = {
        row["source"]: selected_path(output, row) for row in data["photos"]
    }
    _record_timing(timing_steps, "map selected native paths", started)
    return output, data, native


def relocated_origin(root, output, expected_manifest_sha256):
    """Original seal paths of a byte-identical sealed preparation copied to another Sandbox Working.

    Returns None unless the run's complete origin seal records a different
    preparation path. A relocation is accepted only in Sandbox Working, for the
    exact sealed manifest, and only at the same path relative to its Working.
    """
    from .sandbox import is_sandbox_working_path

    root = pathlib.Path(root).resolve()
    output = pathlib.Path(output).resolve()
    if len(output.parents) < 5 or root not in output.parents[4].parents:
        return None
    complete_path = output.parents[4] / "preparation-origin.complete.json"
    if not complete_path.is_file():
        return None
    try:
        complete = json.loads(complete_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read preparation origin seal: {exc}") from exc
    recorded_output = complete.get("preparationRoot")
    if recorded_output == str(output):
        return None
    if not is_sandbox_working_path(root):
        raise ValueError("relocated sealed preparation is restricted to Sandbox Working")
    if not isinstance(recorded_output, str) or not isinstance(complete.get("root"), str):
        raise ValueError("relocated preparation origin seal is incomplete")
    original_root = pathlib.PureWindowsPath(complete["root"])
    original_output = pathlib.PureWindowsPath(recorded_output)
    if (
        complete.get("manifestSHA256") != expected_manifest_sha256
        or not original_root.is_absolute() or ".." in original_root.parts
        or ".." in original_output.parts
    ):
        raise ValueError("relocated preparation origin seal does not bind this manifest")
    try:
        original_relative = original_output.relative_to(original_root)
    except ValueError as exc:
        raise ValueError("relocated preparation origin seal escapes its recorded Working") from exc
    if original_relative.as_posix() != output.relative_to(root).as_posix():
        raise ValueError("relocated preparation must keep its sealed path relative to Working")
    return {
        "originalRoot": str(original_root),
        "originalPreparationRoot": str(original_output),
        "originalMirror": str(original_output.parents[2]),
    }


def reuse_prepared(root, output, paths, profile, expected_manifest_sha256, *, allow_subset=False):
    import image_preparation

    from .clean_preparation import selected_path

    root = pathlib.Path(root).resolve()
    output = pathlib.Path(output).resolve()
    if root not in output.parents or not output.is_dir():
        raise ValueError("preview preparation is missing or outside the selected library root")
    if metadata.content_sha256(output / "manifest.json") != expected_manifest_sha256:
        raise ValueError("preview preparation manifest changed; create a new preview")
    if len(output.parents) < 3:
        raise ValueError("preview preparation path is incomplete")
    mirror = output.parents[2]
    relocation = relocated_origin(root, output, expected_manifest_sha256) if allow_subset else None
    if relocation is None:
        data = image_preparation.verify(mirror, output)
    else:
        # Every artifact and frozen mirror input is still rehashed; only the
        # recorded mirror path differs because the sealed tree was copied.
        data = image_preparation.verify(mirror, output, recorded_root=relocation["originalMirror"])
    expected_mode = "full" if profile == "full" else "lean"
    if data.get("storageMode", "full") != expected_mode:
        raise ValueError("preview preparation profile differs from the requested apply")
    expected = {
        pathlib.Path(path).resolve().relative_to(root).as_posix(): metadata.content_sha256(path)
        for path in paths
    }
    actual = {row["source"]: row["sourceSha256"] for row in data["photos"]}
    if len(actual) != len(data["photos"]):
        raise ValueError("preview preparation does not bind the exact current selected source set")
    source_rows = {row["source"]: row for row in data["photos"]}
    selected_sources = {source: source for source in expected}
    aliases = {}
    if allow_subset:
        # A relocated copy's sources are its verified frozen mirror inputs; the
        # selected library binds to them only by identical content below.
        for source, checksum in (() if relocation is not None else actual.items()):
            path = root / pathlib.PurePosixPath(source)
            if (
                path.resolve() != path or root not in path.parents
                or metadata.content_sha256(path) != checksum
            ):
                raise ValueError("reused preparation source changed or escapes the library root")
        if not expected:
            raise ValueError("preview preparation does not cover the current selected source set")
        for source, checksum in expected.items():
            if actual.get(source) == checksum:
                continue
            matches = sorted(key for key, value in actual.items() if value == checksum)
            if not matches:
                raise ValueError("preview preparation does not cover the current selected source set")
            native_hashes = {
                metadata.content_sha256(selected_path(output, source_rows[key]))
                for key in matches
            }
            if len(native_hashes) != 1:
                raise ValueError("byte-identical prepared aliases have conflicting selected native artifacts")
            selected_sources[source] = matches[0]
            aliases[source] = {
                "preparedSource": matches[0], "sourceSha256": checksum,
            }
    elif actual != expected:
        raise ValueError("preview preparation does not bind the exact current selected source set")
    native = {
        source: selected_path(output, source_rows[prepared_source])
        for source, prepared_source in selected_sources.items()
    }
    if allow_subset:
        data = {**data, "reuseSourceAliases": aliases}
    if relocation is not None:
        data = {**data, "reuseRelocation": relocation}
    return output, data, native


def _released_source_lineage(catalog, source_catalog, moves):
    """Bind the original membership history to the exactly retired release moves."""
    from . import normal_admission

    selected = [move for move in moves if "releasedPhotoId" in move]
    if not selected:
        raise ValueError("released source catalogue requires marked release moves")
    bindings = []
    selected_ids = set()
    for move in selected:
        photo_id = move.get("photoId")
        if (not photo_id or move["releasedPhotoId"] != photo_id or photo_id in selected_ids
                or move.get("normalAdmission") is not True):
            raise ValueError("released source catalogue requires unique marked normal-admission moves")
        selected_ids.add(photo_id)
        bindings.append({
            "photoId": photo_id, "currentPath": move["source"], "sha256": move["sha256"],
        })
    counts = {}
    for move in moves:
        photo_id = move.get("photoId")
        counts[photo_id] = counts.get(photo_id, 0) + 1
    if any(counts[photo_id] != 1 for photo_id in selected_ids):
        raise ValueError("released photo has ambiguous publication moves")
    retired = normal_admission.retire_released_catalog(source_catalog, bindings, {
        move["photoId"]: pathlib.PurePosixPath(move["destination"]).name for move in selected
    })["catalog"]
    if retired != catalog:
        raise ValueError("released source catalogue does not match the retired staging catalogue")
    lineage = {}
    for photo_id in selected_ids:
        old = source_catalog["photos"].get(photo_id, {}).get("membership", {})
        lineage[photo_id] = set(old.get("sourcePersonIds", ()))
        if old.get("personId"):
            lineage[photo_id].add(old["personId"])
    return lineage


@derivatives.manifest_batch()
def stage_missing_person_files(root, stage_root, moves):
    """Stage z_<person>.txt for each destination identity folder that has none.

    Without a z_ file the folder name is taken as the person's original name once; from then on the z_ file, not the
    folder name, says who the person is (photo names, history), so a later folder rename or cast slot keeps the person."""
    import people
    from .normal_import import IDENTITY_ROOTS
    from .normal_transaction import safe

    written = []
    folders = {pathlib.PurePosixPath(move["destination"]).parent.parent for move in moves}
    for folder in sorted(folders, key=lambda item: item.as_posix().casefold()):
        if len(folder.parts) != 2 or folder.parts[0] not in IDENTITY_ROOTS:
            continue
        if people.find(safe(root, folder.as_posix())) is not None:
            continue
        gallery = safe(stage_root, (folder / "gallery").as_posix())
        if gallery.is_dir() and any(people.Z_FILE.match(path.name) for path in gallery.iterdir()):
            continue
        relative = (folder / "gallery" / f"z_{people.slug(folder.name)}.txt").as_posix()
        target = safe(stage_root, relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(f"name: {folder.name}\n".encode("utf-8"))
        written.append(relative)
    return written


def _stage_cast_markers(root, stage_root, bindings):
    import people

    from .normal_transaction import safe

    removed, staged = {}, {}
    for row in bindings:
        cast_folder = row["castFolder"]
        if safe(root, cast_folder).exists():
            raise ValueError(f'{row["sourceFolder"]}: cast destination already exists: {cast_folder}')

        marker_source = safe(root, row["sourceMarker"])
        if not marker_source.is_file() or metadata.content_sha256(marker_source) != row["markerSHA256"]:
            raise ValueError(f'cast character marker changed before staging: {row["sourceMarker"]}')
        marker_destination = row["markerDestination"]
        marker_target = safe(stage_root, marker_destination)
        if safe(root, marker_destination).exists() or marker_target.exists():
            raise ValueError(f"cast marker destination already exists: {marker_destination}")
        marker_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(marker_source, marker_target)
        if metadata.content_sha256(marker_target) != row["markerSHA256"]:
            raise ValueError(f"cast marker changed during staging: {row['sourceMarker']}")
        staged[marker_destination] = row["markerSHA256"]
        removed[row["sourceMarker"]] = row["markerSHA256"]

        person_source_relative = row.get("personMarker")
        person_marker_destination = row["personMarkerDestination"]
        person_target = safe(stage_root, person_marker_destination)
        if safe(root, person_marker_destination).exists() or person_target.exists():
            raise ValueError(f"cast person marker destination already exists: {person_marker_destination}")
        person_target.parent.mkdir(parents=True, exist_ok=True)
        if person_source_relative is not None:
            person_source = safe(root, person_source_relative)
            expected = row.get("personMarkerSHA256")
            if not person_source.is_file() or not expected or metadata.content_sha256(person_source) != expected:
                raise ValueError(f"cast person marker changed before staging: {person_source_relative}")
            shutil.copy2(person_source, person_target)
            if metadata.content_sha256(person_target) != expected:
                raise ValueError(f"cast person marker changed during staging: {person_source_relative}")
            removed[person_source_relative] = expected
            staged[person_marker_destination] = expected
        else:
            content = f'name: {row["personName"]}\n'.encode("utf-8")
            person_target.write_bytes(content)
            staged[person_marker_destination] = metadata.content_sha256(person_target)
    return removed, staged


def _stage_trusted_person_markers(root, stage_root, bindings):
    from .normal_transaction import safe

    removed, staged = {}, {}
    for row in bindings:
        source_relative = row["sourceMarker"]
        expected = row["personMarkerSHA256"]
        destination = row["personMarkerDestination"]
        source = safe(root, source_relative)
        target = safe(stage_root, destination)
        if not source.is_file() or metadata.content_sha256(source) != expected:
            raise ValueError(f"trusted person marker changed before staging: {source_relative}")
        if safe(root, destination).exists() or target.exists():
            raise ValueError(f"trusted person marker destination already exists: {destination}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        if metadata.content_sha256(target) != expected:
            raise ValueError(f"trusted person marker changed during staging: {source_relative}")
        removed[source_relative] = expected
        staged[destination] = expected
    return removed, staged


def _mark_cast_staged(catalog, stage_root, bindings, run_id):
    from . import identity_names
    from .normal_transaction import safe

    if not isinstance(run_id, str) or not run_id:
        raise ValueError("cast marker publication requires its bound run ID")
    for binding in bindings:
        folder = binding["castFolder"]
        marker = safe(stage_root, binding["markerDestination"])
        if not marker.is_file() or metadata.content_sha256(marker) != binding["markerSHA256"]:
            raise ValueError(f"{folder}: staged character marker does not match its assignment")
        people = [
            person for person in catalog["people"].values()
            if person.get("folder") == folder and not person.get("mergedInto")
        ]
        if len(people) != 1:
            raise ValueError(f"{folder}: cast marker publication has no unique staged identity")
        person = people[0]
        person["cast"] = {
            "category": binding["category"],
            "character": binding["character"],
            "markerSHA256": binding["markerSHA256"],
            "runId": run_id,
        }
        person["names"] = identity_names.snapshot(
            person, pathlib.Path(stage_root) / pathlib.PurePosixPath(folder), catalog=catalog,
        )
        if not person["names"]:
            raise ValueError(f"{folder}: staged cast identity has no person-name record")
    metadata.validate_catalog(catalog)


def stage(root, stage_root, moves, prepared, *, profile, photos, cfg, catalog, policy, archives=None, junk=None,
          released_source_catalog=None,
          trusted_named_bindings=None, trusted_named_person_marker_bindings=(),
          trusted_complete_reclaims=None, trusted_remainder_splits=(),
          unformed_upgrades=None, timing_steps=None,
          cast_marker_bindings=(), cast_run_id=None, progress=None):
    """Stage products; optional released_source_catalog is the caller-verified pre-retirement catalogue."""
    from . import maintenance, derivatives, normal_history
    from .normal_transaction import safe

    if cast_marker_bindings and trusted_named_bindings is None:
        raise ValueError("cast marker publication requires trusted named bindings")
    split_catalog = None
    if trusted_remainder_splits:
        from . import named_intake

        if (profile != "fast" or prepared or junk or released_source_catalog is not None
                or trusted_named_bindings is None):
            raise ValueError("remainder staging requires unprepared FAST selected named recovery")
        for split in trusted_remainder_splits:
            names = [
                name for name, folder in trusted_named_bindings.items()
                if folder == split["sourceFolder"]
            ]
            if len(names) != 1 or names[0] != pathlib.PurePosixPath(split["sourceFolder"]).name:
                raise ValueError("remainder staging requires an exact same-name trusted folder")
        asset_plans = named_intake.validate_basic_remainder_assets(root, cfg, trusted_remainder_splits)
        for split in trusted_remainder_splits:
            current = asset_plans[split["sourceFolder"]]
            if any(split.get(key) != value for key, value in current.items()):
                raise ValueError(f"{split['sourceFolder']}: remainder asset evidence changed since preview")
        split_catalog = named_intake.staged_remainder_catalog(
            root, catalog, cfg, trusted_remainder_splits, moves, archives or {},
        )
    released_lineage = None
    if released_source_catalog is not None:
        released_lineage = _released_source_lineage(catalog, released_source_catalog, moves)
    stage_root = pathlib.Path(stage_root)
    if stage_root.exists():
        raise ValueError("normal publication staging already exists; preserve it and use recovery/new run")
    stage_root.mkdir(parents=True, exist_ok=True)
    output, evidence, selected = prepared if prepared else (None, None, {})
    rows = {row["source"]: row for row in evidence["photos"]} if evidence else {}
    for source, alias in (evidence or {}).get("reuseSourceAliases", {}).items():
        rows[source] = rows[alias["preparedSource"]]
    published = []
    measured = {metadata.photo_id_from_name(photo.name): photo for photo in photos}
    updated_moves = []
    removed = {}
    split_derivative_sources = set()
    retained_remainder_transfers = {}
    if trusted_remainder_splits:
        removed.update(named_intake.stage_remainder_histories(root, stage_root, trusted_remainder_splits))
        for split in trusted_remainder_splits:
            removed.update(derivatives.stage_remainder_split(root, stage_root, split))
            split_derivative_sources.update(
                row["source"] for row in (
                    split["photoPartition"]["keptTrustedPhotos"] + split["photoPartition"]["displacedPhotos"]
                )
            )
            for transfer in (split.get("retainedPlan") or {}).get("transfers", []):
                if transfer["sourcePhoto"] in retained_remainder_transfers:
                    raise ValueError("remainder retained preparation repeats a source")
                retained_remainder_transfers[transfer["sourcePhoto"]] = transfer

    def stage_retained(move):
        from . import seeded_folders

        if seeded_folders.is_direct_named_source(move["source"]):
            return False
        transfer = retained_preparation.plan_transfer(
            root, move["source"], move["destination"],
            generation=None if move["source"] in retained_remainder_transfers else stage_root.parent.name,
        )
        if not transfer:
            if move["source"] in retained_remainder_transfers:
                raise ValueError(f"{move['source']}: retained preparation disappeared during staging")
            return False
        if move["source"] in retained_remainder_transfers and transfer != retained_remainder_transfers[move["source"]]:
            raise ValueError(f"{move['source']}: retained preparation changed since preview")
        retained_preparation.validate_transfers(root, [transfer])
        for artifact in transfer["files"]:
            destination = safe(stage_root, artifact["destination"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(safe(root, artifact["source"]), destination)
            if metadata.content_sha256(destination) != artifact["sha256"]:
                raise ValueError(f"retained preparation artifact changed during staging: {artifact['source']}")
        safe(stage_root, transfer["files"][-1]["destination"]).write_bytes(transfer["manifestAfter"].encode("utf-8"))
        safe(stage_root, transfer["detailDestination"]).write_bytes(transfer["detailAfter"].encode("utf-8"))
        if move["source"] in retained_remainder_transfers:
            removed.update({artifact["source"]: artifact["sha256"] for artifact in transfer["files"]})
        return True

    def retire_derivatives(move):
        from . import seeded_folders

        if seeded_folders.is_direct_named_source(move["source"]):
            return
        source = safe(root, move["source"])
        owner = source.parent.parent
        staged_owner = stage_root / owner.relative_to(root)
        data = derivatives.load(staged_owner if derivatives.manifest_path(staged_owner).exists() else owner)
        changed = False
        for key, entry in list(data["entries"].items()):
            if entry["source"] != source.relative_to(owner).as_posix():
                continue
            asset = owner / pathlib.PurePosixPath(key)
            if not asset.is_file() or metadata.content_sha256(asset) != entry["sha256"]:
                raise ValueError(f"selected old derivative is edited/missing; retirement refused: {asset}")
            removed[asset.relative_to(root).as_posix()] = entry["sha256"]
            del data["entries"][key]
            changed = True
        if changed:
            derivatives.save(staged_owner, data)

    archived = list((archives or {}).values())
    disposed = archived + list((junk or {}).values())
    destination_total = len(disposed) + len(moves)

    def report_progress(phase, completed, total):
        if progress is not None:
            progress(phase, completed, total)

    report_progress("native/product staging", 0, destination_total)
    staged_destinations = 0
    phase_started = time.perf_counter()
    for row in disposed:
        target = safe(stage_root, row["destination"])
        source = safe(root, row["source"])
        if safe(root, row["destination"]).exists() or target.exists():
            raise ValueError(f"disposition destination already exists: {row['destination']}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        if metadata.content_sha256(target) != row["sha256"]:
            raise ValueError(f"disposition source changed during staging: {row['source']}")
        stage_retained(row)
        retire_derivatives(row)
        published.append({
            "photoId": row["photoId"], "native": row["destination"], "sha256": row["sha256"],
            "framing": {}, **({"junkDisposition": True} if row["source"] in (junk or {}) else {"duplicateArchive": True}),
        })
        staged_destinations += 1
        report_progress("native/product staging", staged_destinations, destination_total)
    _record_timing(timing_steps, "stage archived and junk dispositions", phase_started)
    phase_started = time.perf_counter()
    for move in moves:
        framing = {"full": "deferred", "head": "deferred"} if profile == "fast" else {
            "full": "unavailable: no usable measured face",
            "head": "unavailable: no usable measured face",
        }
        source = selected.get(move["source"], pathlib.Path(root) / pathlib.PurePosixPath(move["source"]))
        target = stage_root / pathlib.PurePosixPath(move["destination"])
        target.parent.mkdir(parents=True, exist_ok=True)
        if move["source"] in selected:
            file_links.link_or_copy(source, target)
        else:
            shutil.copy2(source, target)
        checksum = metadata.content_sha256(target)
        trusted_vote = move.get("trustedSourceVote")
        if trusted_vote is not None:
            source_parts = pathlib.PurePosixPath(move["source"]).parts
            owner = pathlib.PurePosixPath(move["destination"]).parent.parent.as_posix()
            rival_move = move.get("trustedRivalMove")
            bound = None if trusted_named_bindings is None or len(source_parts) not in (3, 4) else (
                trusted_named_bindings.get(source_parts[1]))
            # Dec 9: a decisive green-rival move votes in another bound identity, never an unbound folder.
            bound_ok = bound == owner if rival_move is None else (
                isinstance(rival_move, dict) and rival_move.get("homeFolder") == bound
                and bound != owner and owner in trusted_named_bindings.values()
                and owner in (rival_move.get("scores") or {}))
            if (len(source_parts) not in (3, 4) or source_parts[0] != "Various"
                    or not bound_ok
                    or trusted_vote.get("sourceSha256") != move["sha256"]
                    or trusted_vote.get("measurementSha256") != checksum):
                raise ValueError(f'{move["photoId"]}: trusted voter staging binding changed')
        if "trustedRedRelease" in move:
            raise ValueError(f'{move["photoId"]}: trusted red release moves are retired (Dec 10)')
        updated_moves.append({**move, "sha256": checksum})
        if move.get("membershipOnly"):
            if move["source"] != move["destination"] or checksum != move["sha256"]:
                raise ValueError("membership-only publication cannot change native bytes or owner")
        elif move["source"] in rows:
            if evidence is None or output is None:
                raise ValueError("selected preparation evidence is missing")
            preparation_row = rows[move["source"]]
            if preparation_row["source"] != move["source"]:
                # Exact-content aliases share one prepared row; keep a distinct retained
                # set per published photo while preserving the prepared source provenance.
                preparation_row = {**preparation_row, "photoId": move["photoId"]}
            retained_preparation.stage_photo(
                stage_root, move["destination"], output, preparation_row,
                recipe={**evidence["recipe"], "normalPublicationGeneration": stage_root.parent.name},
                storage_mode="full" if profile == "full" else "lean",
            )
        elif not stage_retained(move) and profile != "fast":
            raise ValueError(f"selected native has neither new preparation nor verified retained lineage: {move['source']}")
        old_folder = (pathlib.Path(root) / move["destination"]).parent.parent
        if not derivatives.has_manifest(target.parent.parent):
            prior = derivatives.load(old_folder)
            if prior["entries"]:
                derivatives.save(target.parent.parent, prior)
        if profile == "fast" and move["source"] not in split_derivative_sources:
            prior = derivatives.load(target.parent.parent)
            for key, entry in list(prior["entries"].items()):
                if entry["source"] != target.relative_to(target.parent.parent).as_posix():
                    continue
                asset = old_folder / pathlib.PurePosixPath(key)
                if not asset.is_file() or metadata.content_sha256(asset) != entry["sha256"]:
                    raise ValueError(f"old selected FAST product is edited/missing: {asset}")
                removed[asset.relative_to(root).as_posix()] = entry["sha256"]
                del prior["entries"][key]
            if derivatives.has_manifest(target.parent.parent):
                derivatives.save(target.parent.parent, prior)
        elif profile != "fast":
            photo = measured[move["photoId"]]
            facts = derivatives.SourceFacts(target)
            _changes, diagnostics = derivatives.maintain(
                target, photo.box, photo.px, apply=True, faces=photo.faces, facts=facts,
            )
            errors = [row for row in diagnostics if not row.startswith("INFO:")]
            if errors:
                raise ValueError("selected derivative failure: " + "; ".join(errors))
            framing = {}
            for kind in ("padded", "head", "chest"):
                try:
                    derivative, _record = derivatives.verified(target, kind, photo.box, facts)
                    framing[kind] = derivative.relative_to(stage_root).as_posix()
                except ValueError:
                    reason = derivatives.expected_unavailability(target, kind, photo.box, photo.px, photo.faces)
                    if reason is None:
                        raise
                    framing[kind] = "unavailable: " + reason
        published.append({
            "photoId": move["photoId"], "native": move["destination"], "sha256": checksum,
            "framing": framing,
        })
        staged_destinations += 1
        report_progress("native/product staging", staged_destinations, destination_total)
    _record_timing(timing_steps, "stage moved natives, preparation, and derivatives", phase_started)
    phase_started = time.perf_counter()
    if cast_marker_bindings:
        cast_removed, cast_staged = _stage_cast_markers(root, stage_root, cast_marker_bindings)
        if set(removed).intersection(cast_removed):
            raise ValueError("cast marker sources overlap other publication removals")
        removed.update(cast_removed)
    else:
        cast_staged = {}
    person_marker_removed, _person_marker_staged = _stage_trusted_person_markers(
        root, stage_root, trusted_named_person_marker_bindings,
    )
    if set(removed).intersection(person_marker_removed):
        raise ValueError("trusted person marker sources overlap other publication removals")
    removed.update(person_marker_removed)
    stage_missing_person_files(root, stage_root, moves)
    base_catalog = split_catalog if split_catalog is not None else catalog
    unformed_evidence = {}
    if trusted_named_bindings is not None:
        from . import named_intake

        unformed_evidence = _unformed_binding_evidence(moves, trusted_named_bindings)
        # Upgrade (Dec 11 step 2): a bound flagged identity that reached the formation minimum
        # becomes ordinary before its new members may contribute references.
        upgrades = unformed_upgrades or {}
        if any(item["folder"] not in trusted_named_bindings.values() or item["folder"] in unformed_evidence
               for item in upgrades.values()):
            raise ValueError("unformed named identity upgrade is not bound to an ordinary trusted identity")
        base_catalog = named_intake.clear_unformed_flags(base_catalog, upgrades)
    elif unformed_upgrades:
        raise ValueError("unformed named identity upgrades require trusted named bindings")
    updated = maintenance._updated_catalog(base_catalog, updated_moves, policy)
    if trusted_named_bindings is not None:
        for name, folder in trusted_named_bindings.items():
            if not any(
                move.get("trustedNamedIntake") is True
                and pathlib.PurePosixPath(move["source"]).parts[:2] == ("Various", name)
                and pathlib.PurePosixPath(move["destination"]).parent.parent.as_posix() == folder
                for move in moves
            ):
                raise ValueError(f"{name}: staged trusted identity lacks a bound source move")
        named_intake.mark_staged(updated, trusted_named_bindings)
        for folder, evidence in unformed_evidence.items():
            people = [
                person for person in updated["people"].values()
                if person["folder"] == folder and not person.get("mergedInto")
            ]
            if len(people) != 1:
                raise ValueError(f"{folder}: staged unformed named identity is missing or ambiguous")
            people[0]["unformedNamed"] = evidence
        if unformed_evidence:
            metadata.validate_catalog(updated)
        if cast_marker_bindings:
            _mark_cast_staged(updated, stage_root, cast_marker_bindings, cast_run_id)
        for split in trusted_remainder_splits:
            name = pathlib.PurePosixPath(split["sourceFolder"]).name
            people = [
                person for person in updated["people"].values()
                if person["folder"] == split["sourceFolder"] and not person.get("mergedInto")
            ]
            if len(people) != 1:
                raise ValueError("staged trusted identity is missing or ambiguous after remainder split")
            people[0]["names"] = {
                "originalName": name, "currentName": name, "originalSource": "named-intake",
            }
        metadata.validate_catalog(updated)
    archived_retirement = False
    for row in archived:
        photo_id = row["photoId"]
        if row.get("selectedPhotoId") in (None, photo_id):
            continue
        # A cross-ID identical copy leaves its owner; only its keeper keeps membership.
        record = updated["photos"].get(photo_id)
        if record is not None and record.pop("membership", None) is not None:
            archived_retirement = True
    if archived_retirement:
        metadata.validate_catalog(updated)
    if released_lineage is not None:
        for photo_id, previous in released_lineage.items():
            membership = updated["photos"].get(photo_id, {}).get("membership")
            if membership is None:
                raise ValueError(f"{photo_id}: released normal admission has no staged membership")
            membership["sourcePersonIds"] = sorted(set(membership.get("sourcePersonIds", ())) | previous)
        metadata.validate_catalog(updated)
    if trusted_complete_reclaims is not None:
        if trusted_named_bindings is None:
            raise ValueError("trusted complete reclaims require named identity bindings")
        if any(row["destinationFolder"] not in trusted_named_bindings.values() for row in trusted_complete_reclaims):
            raise ValueError("complete reclaim destination is not a trusted named identity")
        from . import named_intake

        named_intake.apply_complete_reclaims(updated, trusted_complete_reclaims)
    history_moves = disposed + [
        move for move in updated_moves
        if not move.get("membershipOnly") and move["source"] not in retained_remainder_transfers
    ]
    normal_history.stage(
        root, stage_root, history_moves,
        **({"vacated": archives} if archives else {}),
        progress=progress,
    )
    report_progress("selected derivative retirement", 0, len(moves))
    for completed, move in enumerate(moves, start=1):
        source = pathlib.Path(root) / pathlib.PurePosixPath(move["source"])
        destination = pathlib.Path(root) / pathlib.PurePosixPath(move["destination"])
        if source == destination:
            report_progress("selected derivative retirement", completed, len(moves))
            continue
        retire_derivatives(move)
        report_progress("selected derivative retirement", completed, len(moves))
    metadata.save_catalog(updated, stage_root / ".likeness-library.json")
    _record_timing(timing_steps, "stage identity metadata and updated catalogue", phase_started)
    return published, updated, removed
