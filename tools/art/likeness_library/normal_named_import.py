"""Sandbox evidence and guarded FAST publication for selected trusted folders."""
import argparse
import importlib.metadata
import json
import os
import pathlib
import sys
import tempfile

from tools.art import originals
from . import empty_retirement, face_quality, maintenance, metadata, named_intake, normal_admission, normal_import, normal_rebase
from . import normal_finish, normal_products, normal_transaction, reconciliation, sandbox
from .policy import effective_settings, load_policy

MEASUREMENT_CHECKPOINT_INTERVAL = 128


def _identity_folders(root, cfg, api):
    folders = [
        row for row in api.cw.photo_folders(cfg, root)
        if row[0] in normal_rebase.IDENTITY_ROOTS
    ]
    seen = {pathlib.Path(folder).resolve() for _, _, folder in folders}
    for group in sorted(normal_rebase.IDENTITY_ROOTS):
        category = root / group
        if category.is_dir():
            for folder in sorted(category.iterdir(), key=lambda path: (path.name.casefold(), path.name)):
                if folder.is_dir() and folder.resolve() not in seen and any(
                    (folder / bucket).is_dir() for bucket in ("gallery", "review")
                ):
                    folders.append((group, folder.name, folder))
                    seen.add(folder.resolve())
    return folders


def _verify_inputs(root, rows, catalog_path, catalogue_hash, pending, cfg, api, folders, mapped, selection_hash):
    from tools.art.likeness_library import cast_workflow

    if cast_workflow.local_selection_hash(cfg, root) != selection_hash:
        raise ValueError("Sandbox workflow selections changed during selected recovery assessment")
    changed = [
        row["source"] for row in rows
        if metadata.content_sha256(normal_transaction.safe(root, row["source"])) != row["sourceHash"]
    ]
    current_seeds = normal_rebase.seeded_folders.seeded_folders(root, originals.images, include_direct=True)
    current_pending = normal_rebase._named_source_rows(root, current_seeds)
    current_folders = _identity_folders(root, cfg, api)

    def folder_keys(items):
        return sorted((group, name, str(pathlib.Path(folder).resolve())) for group, name, folder in items)

    actual_paths = []
    for group, name, folder in current_folders + mapped:
        folder = pathlib.Path(folder)
        named_incoming = folder.parent == root / "Various" and normal_rebase.seeded_folders.is_seed_name(folder.name)
        for bucket in ("gallery", "review"):
            actual_paths.extend(
                (path.relative_to(root).as_posix(), group, name, bucket)
                for path in normal_rebase.seeded_folders.bucket_images(
                    folder, bucket, originals.images, include_direct=named_incoming,
                )
            )
    actual_paths.extend(
        (path.relative_to(root).as_posix(), "Various", "Various", "review")
        for path in originals.images(root / "Various" / "review")
    )
    expected_paths = [
        (row["source"], row["group"], row["folderName"], row["bucket"]) for row in rows
    ]
    if (changed or metadata.content_sha256(catalog_path) != catalogue_hash
            or current_pending != pending or folder_keys(current_folders) != folder_keys(folders)
            or sorted(actual_paths) != sorted(expected_paths)):
        raise ValueError("source or catalogue changed, or rival inventory changed, while selected recovery was being assessed")


def _selected_measurement(data):
    return normal_import._current_measurement(data) and (
        bool(data.get("v")) or data.get("faces") == 0
    )


def _preview_once(root, names, *, api, cache_path=None, policy_path=None, include_runtime=False,
                  archive_run_id="selected-evidence", refresh_missing=False, _measurements_only=False,
                  _inventory_only=False, _checkpoint=None, _native_paths=None, _cache=None,
                  _basic_remainder_split=False, cast_choices=(), review_choices=(), _formation_overrides=None):
    """Assess current members without preparing, publishing, or narrowing rival evidence."""
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not names:
        raise ValueError("selected named recovery requires at least one explicit folder name")
    if cast_choices and not sandbox.is_sandbox_working_path(root):
        raise ValueError("explicit cast slot choices require Sandbox Working")
    if review_choices and not sandbox.is_sandbox_working_path(root):
        raise ValueError("trusted Review choices require Sandbox Working")
    if not normal_import.RUN_ID.fullmatch(archive_run_id):
        raise ValueError("selected named recovery requires a safe archive run ID")
    cfg = api.configuration()
    from tools.art.likeness_library import cast_workflow

    selection_cfg = cast_workflow.effective_for_root(cfg, root)
    selection_hash = cast_workflow.local_selection_hash(cfg, root)
    policy = load_policy(policy_path)
    if "castAdmission" not in policy:
        raise ValueError("selected named recovery requires the shared two-round admission policy")
    settings = effective_settings(cfg, policy)
    settings["poolHome"] = "Various"
    catalog_path = root / ".likeness-library.json"
    if not catalog_path.is_file():
        raise ValueError("selected recovery requires the selected library's local catalogue")
    catalogue_hash = metadata.content_sha256(catalog_path)
    catalog = metadata.load_catalog(catalog_path)
    if metadata.content_sha256(catalog_path) != catalogue_hash:
        raise ValueError("catalogue changed while selected recovery was loading it")
    folders = _identity_folders(root, cfg, api)
    bindings = normal_rebase._trusted_named_bindings(root, folders, catalog, names=names, cast_choices=cast_choices)
    slot_choices = normal_rebase._resolved_cast_slot_choices(bindings, cast_choices)
    all_seeds = normal_rebase.seeded_folders.seeded_folders(root, originals.images, include_direct=True)
    seeds = normal_rebase.seeded_folders.select_seeded(all_seeds, names)
    selected_names = {name.casefold() for name, _folder, _buckets in seeds}
    pending = normal_rebase._named_source_rows(root, all_seeds)
    incoming_paths = {
        path.resolve() for _name, _folder, buckets in seeds
        for paths in buckets.values() for path in paths
    }
    mapped = [
        (*bindings[name].split("/", 1), folder) for name, folder, _buckets in seeds
    ]
    with normal_rebase.verification_reads.session(root, label="selected named source inventory"):
        rows, _folders, prefixes = normal_rebase._hash_sources(root, cfg, api, folders=folders + mapped)
        if (root / "Various" / "review").is_dir():
            review_rows, _, _ = normal_rebase._hash_sources(
                root, cfg, api, folders=[("Various", "Various", root / "Various")], buckets=("review",),
            )
            rows.extend(review_rows)
    incoming = [row for row in rows if (root / pathlib.PurePosixPath(row["source"])).resolve() in incoming_paths]
    if len(incoming) != len(incoming_paths):
        raise ValueError("selected named source inventory is incomplete or ambiguous")
    if cache_path is None:
        cache_path = api.cache_path(argparse.Namespace(cache=None), root)
    cache, embedder = _cache, None
    incoming_sources = {row["source"] for row in incoming}
    automatic_cast, auto_refreshed = None, []
    if (sandbox.is_sandbox_working_path(root)
            and normal_rebase._automatic_cast_names(root, rows, bindings, cast_choices, catalog)):
        if cache is None:
            cache = api.Cache(cache_path)
        embedder = api.Embedder()
        embedder.configure_evidence(
            api.cw.storage_root(cfg, "likeness", root=root) / "general" / "face-evidence",
            library_root=root,
        )
        old_anchors = []
        for row in rows:
            if row["source"] not in incoming_sources and row.get("photoId") and row.get("standardName"):
                photo = api.Photo(root / pathlib.PurePosixPath(row["source"]), row["group"],
                                  row["folderName"], row["sourceHash"], {"faces": 0})
                photo.name = row["standardName"]
                old_anchors.append(photo)
        old_catalog = metadata.with_configured_anchors(catalog, selection_cfg, old_anchors)
        automatic_cast = normal_rebase._assess_automatic_cast(
            root, rows, incoming, bindings, cast_choices, catalog, old_catalog,
            selection_cfg, settings, policy, api=api, cache=cache, embedder=embedder,
            allow_inference=refresh_missing, refreshed_sources=auto_refreshed,
        )
    if automatic_cast and automatic_cast["choices"]:
        effective = {name: folder for name, folder in
                     (item for item in normal_rebase._cast_slot_choices(cast_choices).values())}
        effective.update(automatic_cast["choices"])
        bindings = normal_rebase._trusted_named_bindings(
            root, folders, catalog, names=names, cast_choices=effective,
        )
        mapped = [(*bindings[name].split("/", 1), folder) for name, folder, _buckets in seeds]
        before = {(row["source"], row["sourceHash"], row["photoId"]) for row in rows}
        with normal_rebase.verification_reads.session(root, label="selected named reclassified inventory"):
            rows, _folders, prefixes = normal_rebase._hash_sources(root, cfg, api, folders=folders + mapped)
            if (root / "Various" / "review").is_dir():
                review_rows, _, _ = normal_rebase._hash_sources(
                    root, cfg, api, folders=[("Various", "Various", root / "Various")], buckets=("review",),
                )
                rows.extend(review_rows)
        if {(row["source"], row["sourceHash"], row["photoId"]) for row in rows} != before:
            raise ValueError("source inventory changed during automatic cast binding")
        incoming = [row for row in rows if row["source"] in incoming_sources]
    claims, trusted = normal_rebase._trusted_source_claims(incoming)
    normal_rebase._require_resolved_cast_duplicate_bindings(rows, incoming)
    anchors = []
    for row in rows:
        if row.get("photoId") and row.get("standardName"):
            photo = api.Photo(root / pathlib.PurePosixPath(row["source"]), row["group"],
                              row["folderName"], row["sourceHash"], {"faces": 0})
            photo.name = row["standardName"]
            anchors.append(photo)
    decision_catalog = metadata.with_configured_anchors(catalog, selection_cfg, anchors)
    active, held, aliases, _updates, _workflow_ids = normal_rebase._classify_sources(
        root, rows, selection_cfg, decision_catalog, api, archive_collisions=True, trusted_claims=claims,
        allow_exact_trusted_membership=True, selected_trusted_archives_only=True,
    )
    decision_catalog = normal_rebase._trusted_replacement_catalog(decision_catalog, active)
    nonvoting = [row for row in held if row.get("sourceStatus") == "same-content-nonvoting"]
    blocked = [row for row in held if row not in nonvoting] + list(aliases)
    incoming_by_source = {row["source"]: row for row in incoming}
    for row in rows:
        if row.get("sourceStatus") != "duplicate-archive":
            continue
        keeper = incoming_by_source.get(row.get("selectedSource"))
        if not keeper or (
            row["sourceHash"] != keeper["sourceHash"] and row["photoId"] != keeper["photoId"]
        ):
            blocked.append(row)
    if blocked:
        raise ValueError("selected recovery has unresolved source or rival dispositions: " + ", ".join(
            sorted({f'{row["source"]} ({row.get("reason", "unresolved")})' for row in blocked})
        ))
    archives = normal_rebase._duplicate_archives(root, rows, archive_run_id)
    normal_rebase._retained_duplicate_sources(root, archives)
    if any(row.get("sourceStatus") == "held" for row in incoming):
        raise ValueError("selected trusted source has unresolved locks or lineage")
    measured = active + nonvoting
    stale = [
        row["source"] for row in measured
        if (record := decision_catalog.get("photos", {}).get(row["photoId"]))
        and record.get("contentSha256") != row["sourceHash"]
    ]
    if stale:
        raise ValueError("selected recovery has stale catalogue content bindings: " + ", ".join(sorted(stale)))
    if _inventory_only:
        _verify_inputs(root, rows, catalog_path, catalogue_hash, pending, cfg, api, folders, mapped, selection_hash)
        return {
            "kind": "selected-named-measurement-inventory", "readOnly": True,
            "selectedNames": sorted(bindings), "bindings": bindings,
            "castSlotChoices": slot_choices,
            "automaticCastEvidence": automatic_cast,
            "localWorkflowSelectionSHA256": selection_hash,
            "sourceCache": str(pathlib.Path(cache_path).resolve()),
            "measurementSourceCount": len(measured),
            "measurementSourceBytes": sum(
                (root / pathlib.PurePosixPath(row["source"])).stat().st_size for row in measured
            ),
            "unretainedMeasurementSourceCount": sum(not row.get("retainedManifest") for row in measured),
            "unretainedMeasurementSourceBytes": sum(
                (root / pathlib.PurePosixPath(row["source"])).stat().st_size
                for row in measured if not row.get("retainedManifest")
            ),
            "sources": [
                {"source": row["source"], "sha256": row["sourceHash"],
                 "owner": row["owner"], "bucket": row["bucket"],
                 "trustedSource": bool(row.get("trustedSource")),
                 "retainedPreparation": bool(row.get("retainedManifest"))}
                for row in measured
            ],
            "limitations": "Read-only source inventory; final rival qualification and assignments "
                           "are not assessed.",
        }
    if _checkpoint is not None and _checkpoint.get("checkpointSHA256") is not None:
        if metadata.content_sha256(cache_path) != _checkpoint["checkpointSHA256"]:
            raise ValueError("selected measurement checkpoint changed while it was loading")
    if cache is None:
        cache = api.Cache(cache_path)
    if cache.centering_domain != "general" or cache.centering_mean is None:
        raise ValueError("selected recovery requires a current general-domain centering mean")
    if embedder is None:
        embedder = api.Embedder()
        embedder.configure_evidence(
            api.cw.storage_root(cfg, "likeness", root=root) / "general" / "face-evidence",
            library_root=root,
        )
    import cv2

    model, model_id = embedder._model_identity(cv2)
    native_paths = _native_paths or {}
    if _native_paths is not None and set(native_paths) != {
        row["source"] for row in measured if not row.get("retainedManifest")
    }:
        raise ValueError("selected preparation must cover exactly the unretained measurement scope")
    native_hashes = {}
    for row in measured:
        source = row["source"]
        if source in native_paths:
            native = pathlib.Path(native_paths[source])
            normal_transaction.safe(root, native.relative_to(root).as_posix())
            native_hashes[source] = metadata.content_sha256(native)
        else:
            native_hashes[source] = row["sourceHash"]
    if _native_paths is not None:
        normal_rebase._validate_trusted_measurements(measured, native_hashes)
    raw, data, missing, refreshed = {}, {}, [], list(auto_refreshed)
    refreshed_since_checkpoint = 0
    if _checkpoint is not None:
        scope = {
            "root": str(root), "selectedNames": sorted(bindings), "bindings": bindings,
            "castSlotChoices": slot_choices,
            "automaticCastEvidence": automatic_cast,
            "catalogueSHA256": catalogue_hash,
            "localWorkflowSelectionSHA256": selection_hash,
            "sourceHashes": {row["source"]: row["sourceHash"] for row in rows},
            "pendingSourceHashes": {row["source"]: row["sha256"] for row in pending},
            "bindingsEvidence": normal_rebase._bindings(api, cfg, policy),
            "model": model, "modelId": model_id,
            "centeringMean": [float(value) for value in cache.centering_mean],
            "sourceCache": _checkpoint["sourceCache"],
            "sourceCacheSHA256": _checkpoint["sourceCacheSHA256"],
        }
        saved = _checkpoint.get("saved")
        if saved is not None:
            if saved.get("scope") != scope:
                raise ValueError("selected measurement checkpoint scope or bindings changed; preserve it and start a new run")
            previous = saved.get("refreshedSources")
            if (not isinstance(previous, list) or not all(isinstance(item, str) for item in previous)
                    or len(previous) != len(set(previous))
                    or not set(previous) <= {row["source"] for row in rows}):
                raise ValueError("selected measurement checkpoint has invalid refreshed sources")
            refreshed = list(dict.fromkeys(previous + refreshed))
        _checkpoint["scope"] = scope
    refreshed_set = set(refreshed)
    for row in measured:
        source = root / pathlib.PurePosixPath(row["source"])
        if metadata.content_sha256(source) != row["sourceHash"]:
            raise ValueError(f"{row['source']}: source changed after inventory")
        measured_path = pathlib.Path(native_paths.get(row["source"], source))
        measurement_hash = native_hashes[row["source"]]
        digest = normal_import._refresh_content_digest(cache, measured_path)
        result = cache.emb.get(digest)
        if refresh_missing:
            evidence = result.get("alignmentEvidence", {}) if isinstance(result, dict) else {}
            detection = result.get("detectionEvidence", {}) if isinstance(result, dict) else {}
            stale = bool(result and result.get("v")) and (
                evidence.get("state") not in ("persisted", "read-only-not-persisted")
                or evidence.get("sourceSha256") != measurement_hash
                or evidence.get("modelId") != model_id or evidence.get("model") != model
            )
            stale = stale or bool(result and result.get("faces") == 0 and (
                detection.get("sourceSha256") != measurement_hash
                or detection.get("modelId") != model_id or detection.get("model") != model
            ))
            if not _selected_measurement(result) or stale:
                token = api.domains.READ_ONLY.set(True)
                try:
                    if embedder.det is None:
                        embedder.load()
                    if embedder.model_id != model_id:
                        raise ValueError("local face models changed before selected recovery inference")
                    result = embedder(measured_path)
                finally:
                    api.domains.READ_ONLY.reset(token)
                if not _selected_measurement(result):
                    raise ValueError(f"{row['source']}: local inference did not produce usable measurement evidence")
                if result.get("faces") == 0:
                    result = {**result, "detectionEvidence": {
                        "sourceSha256": measurement_hash, "modelId": model_id, "model": model,
                    }}
                cache.emb[digest] = result
                if row["source"] not in refreshed_set:
                    refreshed.append(row["source"])
                    refreshed_set.add(row["source"])
                refreshed_since_checkpoint += 1
                if _checkpoint is not None and refreshed_since_checkpoint >= MEASUREMENT_CHECKPOINT_INTERVAL:
                    _write_measurement_checkpoint(root, _checkpoint, cache, refreshed)
                    refreshed_since_checkpoint = 0
        if row["source"] in native_paths and metadata.content_sha256(measured_path) != measurement_hash:
            raise ValueError(f"{row['source']}: prepared measurement changed during assessment")
        if not _selected_measurement(result):
            missing.append(row["source"])
            continue
        if result.get("faces") == 0:
            detection = result.get("detectionEvidence", {})
            if (detection.get("sourceSha256"), detection.get("modelId"), detection.get("model")) != (
                measurement_hash, model_id, model,
            ):
                raise ValueError(f"{row['source']}: zero-face measurement lacks current source/model provenance")
        data[row["source"]] = (digest, result)
        raw[row["source"]] = normal_rebase._as_photo(api, row, source, result, digest)
    if missing:
        raise ValueError("selected recovery requires current measurements for every selected source and rival; "
                         "missing: " + ", ".join(sorted(missing)))
    proof = normal_rebase._fresh_measurement_proof(
        root, measured, data, native_paths, embedder, cache.centering_mean,
    )
    if any(metadata.content_sha256(path) != native_hashes[source] for source, path in native_paths.items()):
        raise ValueError("prepared measurement changed while its proof was being built")
    if proof["modelId"] != model_id or proof["model"] != model:
        raise ValueError("local face models changed during selected recovery assessment")
    if _measurements_only:
        _verify_inputs(root, rows, catalog_path, catalogue_hash, pending, cfg, api, folders, mapped, selection_hash)
        if _checkpoint is not None and _source_cache_hash(_checkpoint["sourceCache"]) != _checkpoint["sourceCacheSHA256"]:
            raise ValueError("source cache changed during selected measurement; preserve the checkpoint")
        return {
            "kind": "selected-named-measurement-evidence", "readOnly": True,
            "selectedNames": sorted(bindings), "bindings": bindings,
            "castSlotChoices": slot_choices,
            "automaticCastEvidence": automatic_cast,
            "catalogueSHA256": catalogue_hash,
            "localWorkflowSelectionSHA256": selection_hash,
            "sourceHashes": {row["source"]: row["sourceHash"] for row in rows},
            "pendingSourceHashes": {row["source"]: row["sha256"] for row in pending},
            "measurementProof": proof, "bindingsEvidence": normal_rebase._bindings(api, cfg, policy),
            "limitations": "Measurement evidence only; no rival qualification, assignment, "
                           "image preparation or publication has been performed.",
        }, {"cache": cache, "refreshedMeasurements": refreshed}
    input_bindings = dict(bindings)
    cast_conflict_rows = [dict(row) for row in rows]
    cast_conflict_incoming = [dict(row) for row in incoming]
    redetect = face_quality.redetector(embedder)

    def candidate_quality(photo, source):
        return face_quality.assess(
            photo, settings, path=native_paths.get(source, root / pathlib.PurePosixPath(source)),
            redetect=redetect, framing=face_quality.derivative_framing,
        )

    formation = named_intake.new_named_formation(
        root, catalog, bindings, active, rows, raw, policy, candidate_quality, native_hashes,
    )
    if _formation_overrides:
        formation = named_intake.formation_overrides(formation, _formation_overrides, policy)
    rebound = named_intake.formation_bindings(root, catalog, bindings, formation)
    remapped = {bindings[name]: folder for name, folder in rebound.items() if folder != bindings[name]}
    for row in rows:
        if row["owner"] not in remapped:
            continue
        row["owner"] = remapped[row["owner"]]
        row["group"], row["folderName"] = row["owner"].split("/", 1)
        if row["source"] in raw:
            digest, measured_data = data[row["source"]]
            raw[row["source"]] = normal_rebase._as_photo(
                api, row, root / pathlib.PurePosixPath(row["source"]), measured_data, digest,
            )
    trusted = {remapped.get(folder, folder): entries for folder, entries in trusted.items()}
    bindings = rebound
    mapped = [(*bindings[name].split("/", 1), folder) for name, folder, _buckets in seeds]
    unformed = {
        name: {"folder": evidence["folder"], "usablePhotos": evidence["usablePhotos"]}
        for name, evidence in formation.items() if evidence["category"] is None
    }
    unformed_folders = {row["folder"] for row in unformed.values()}
    if any(row["owner"] in unformed_folders for row in nonvoting if row.get("trustedSource")):
        raise ValueError("unformed trusted name has unresolved nonvoting duplicate sources")
    bindings = {name: folder for name, folder in bindings.items() if name not in unformed}
    trusted = {folder: entries for folder, entries in trusted.items() if folder not in unformed_folders}
    space = api.Space(list(raw.values()), settings, mean=cache.centering_mean)
    references = [
        raw[row["source"]] for row in measured
        if row["bucket"] == "gallery" and row["owner"] not in unformed_folders
        and (row.get("trustedSource") or row["sourceStatus"] != "same-content-nonvoting")
    ]
    reference_space = api.Space(references, settings, mean=space.mean)
    workflow_ids = normal_import._workflow_ids(selection_cfg, metadata)
    cores, locked, diagnostics = reconciliation.frozen_identity_cores(
        reference_space, decision_catalog, photo_id_fn=metadata.photo_id_from_name,
        content_sha256_fn=metadata.content_sha256, policy=policy, require_single_face=True,
        trusted_sources=trusted,
        measurement_sha256_fn=lambda path: native_hashes[path.relative_to(root).as_posix()],
        workflow_ids=workflow_ids,
    )
    gallery_owners = {
        row["owner"] for row in measured
        if row["bucket"] == "gallery" and row["owner"] not in unformed_folders
    }
    unavailable = gallery_owners - set(cores)
    if unavailable:
        raise ValueError("selected recovery has unqualified rival Gallery cores: " + ", ".join(sorted(unavailable)))
    reference_rows = normal_admission.reference_rows(reference_space, cores, decision_catalog)
    named_intake.require_no_unresolved_cast_conflict(
        root, catalog, input_bindings, cast_conflict_rows, cast_conflict_incoming, raw, native_hashes,
        cores, reference_rows, settings, policy,
        choices=slot_choices,
    )
    protected = {person["folder"] for person in decision_catalog["people"].values() if person.get("protected")}
    explicit = normal_rebase._explicit_review_placements(catalog)
    trusted_candidates = []
    trusted_by_id = {}
    for row in measured:
        if not row.get("trustedSource") or row["owner"] in unformed_folders:
            continue
        candidate = named_intake.recovery_candidate(
            row, raw[row["source"]], catalog, decision_catalog, settings, locked, workflow_ids, protected, explicit,
        )
        candidate["manualIdentityProtected"] = row["owner"] in protected
        candidate["identityProtected"] = False
        candidate["measurementSha256"] = native_hashes[row["source"]]
        trusted_candidates.append(candidate)
        trusted_by_id[row["photoId"]] = row["source"]
    approved_review, review_cores, review_rows = named_intake.bind_trusted_review_choices(
        review_choices, trusted_candidates, cores, reference_rows,
    )
    approved_ids = {row["photoId"] for row in approved_review}
    assessment_candidates = [row for row in trusted_candidates if row["photoId"] not in approved_ids]
    assessment_trace = []
    trusted_assessment = named_intake.assess_trusted_sources(
        api, assessment_candidates, review_cores, review_rows, settings, policy,
        {name for _group, name, _folder in folders}, assessment_trace=assessment_trace,
        protect_initial_core=True,
    ) + approved_review
    trusted_assessment.sort(key=lambda row: row["photoId"])
    for assessment in trusted_assessment:
        assessment["source"] = trusted_by_id[assessment["photoId"]]
    if approved_review:
        named_intake.require_unique_trusted_review_inventory(approved_review, rows, native_hashes)
    supported_sources, assessment_blocked = named_intake.assessed_trusted_sources(
        trusted, trusted_assessment, trusted_candidates,
    )
    initial_continuity = named_intake.initial_trusted_core_continuity(
        assessment_trace, trusted_assessment, cores, candidates=trusted_candidates, policy=policy,
    )
    assessment_blocked = assessment_blocked or bool(
        initial_continuity["lostPhotoIds"]
        or named_intake.trusted_core_conflict_blockers(initial_continuity, trusted_assessment)
        or initial_continuity["disconnectedCoreGroups"]
    )
    joint_evidence = None
    if assessment_blocked:
        redetect = face_quality.redetector(embedder)
        diagnostic_candidates = [
            {
                **candidate,
                **face_quality.candidate_fields(face_quality.assess(
                    raw[trusted_by_id[candidate["photoId"]]], settings,
                    path=native_paths.get(
                        trusted_by_id[candidate["photoId"]],
                        root / pathlib.PurePosixPath(trusted_by_id[candidate["photoId"]]),
                    ),
                    redetect=redetect, framing=face_quality.derivative_framing,
                )),
            }
            for candidate in assessment_candidates
        ]
        joint_evidence = named_intake.preview_joint_regrouping(
            api, diagnostic_candidates,
            [row for row in trusted_assessment if row["photoId"] not in approved_ids],
            review_cores, review_rows,
            {folder: {pid: digest for pid, digest in entries.items() if pid not in approved_ids}
             for folder, entries in trusted.items()},
            settings, policy, {name for _group, name, _folder in folders},
        )
    if not assessment_blocked and any(row["status"] != "supported" for row in trusted_assessment):
        cores, locked, diagnostics = reconciliation.frozen_identity_cores(
            reference_space, decision_catalog, photo_id_fn=metadata.photo_id_from_name,
            content_sha256_fn=metadata.content_sha256, policy=policy, require_single_face=True,
            trusted_sources=supported_sources,
            measurement_sha256_fn=lambda path: native_hashes[path.relative_to(root).as_posix()],
            workflow_ids=workflow_ids,
        )
        reference_rows = normal_admission.reference_rows(reference_space, cores, decision_catalog)
    trusted_red_candidates = (
        [] if assessment_blocked else
        named_intake.trusted_red_candidates(
            assessment_candidates, [row for row in trusted_assessment if row["photoId"] not in approved_ids],
            cores, reference_rows, policy,
        )
    )
    red_routing_preview = None
    if trusted_red_candidates:
        red_routing_preview = named_intake.plan_trusted_red_sources(
            api, assessment_candidates,
            [row for row in trusted_assessment if row["photoId"] not in approved_ids], measured, native_hashes,
            cores, reference_rows, settings, policy, {name for _group, name, _folder in folders},
        )
    reference_version = normal_admission.context(cores, reference_rows, policy)["referenceVersion"]
    candidates, sources = [], {}
    cast_correction_folders = named_intake.cast_correction_folders(root, catalog, bindings)
    measurement_aliases = named_intake.measurement_source_aliases(measured, native_hashes)
    for row in active:
        if row.get("trustedSource"):
            continue
        photo = raw[row["source"]]
        photo_id = row["photoId"]
        candidate = named_intake.recovery_candidate(
            row, photo, catalog, decision_catalog, settings, locked, workflow_ids, protected, explicit,
        )
        if row["owner"] in cast_correction_folders and row["owner"] not in protected:
            candidate["castCorrectionAssessment"] = True
            candidate["measurementSha256"] = native_hashes[row["source"]]
            candidate["measurementAliasSourceHashes"] = measurement_aliases[candidate["measurementSha256"]]
        candidates.append(candidate)
        sources[photo_id] = row["source"]
    result = (
        named_intake.plan_selected_recovery(
            api, candidates, cores, reference_rows, settings, policy, set(bindings.values()),
            {name for _group, name, _folder in folders},
        ) if bindings else {
            "proposals": [],
            "retained": [
                {"photoId": row["photoId"], "sourceFolder": row["sourceFolder"],
                 "sourceBucket": row["sourceBucket"], "preserveStaged": True,
                 "reason": "no selected trusted identity formed; existing placement retained"}
                for row in candidates
            ],
        }
    )
    for row in result["proposals"] + result["retained"]:
        row["source"] = sources[row["photoId"]]
    exact_nonvoting = (
        named_intake.exact_supported_nonvoting(nonvoting, active, result, bindings.values(), decision_catalog)
        if _native_paths is None else []
    )
    exact_nonvoting_sources = {row["source"] for row in exact_nonvoting}
    remainder_folders = set(bindings.values()) - cast_correction_folders
    same_name_remainders = named_intake.same_name_remainders(result, remainder_folders)
    same_name_remainders.extend(named_intake.nonvoting_same_name_remainders(
        [row for row in nonvoting if row["source"] not in exact_nonvoting_sources], remainder_folders,
    ))
    same_name_remainders.sort(key=lambda row: (row["photoId"], row["source"]))
    remainder_names = named_intake.prepare_remainder_renames(
        root, catalog, cfg, api, same_name_remainders, folders, reserved_names=bindings,
    )
    recovery_moves = maintenance.proposed_moves(
        {"assignments": result["proposals"], "held": []},
        [raw[row["source"]] for row in active if not row.get("trustedSource")], root,
    )
    unformed_candidates = []
    for row in active:
        if not row.get("trustedSource") or row["owner"] not in unformed_folders:
            continue
        candidate = named_intake.recovery_candidate(
            row, raw[row["source"]], catalog, decision_catalog, settings, locked, workflow_ids, protected, explicit,
        )
        candidate.update({
            "sourceFolder": "Various", "sourceBucket": "Pool", "identityProtected": False,
            "looseIntakeReview": True,
            "directNamedIntakeSource": normal_rebase.seeded_folders.is_direct_named_source(row["source"]),
            **face_quality.candidate_fields(candidate_quality(raw[row["source"]], row["source"])),
        })
        unformed_candidates.append(candidate)
    unformed_plan = normal_admission.two_round_plan(
        api, unformed_candidates, cores, reference_rows, settings, policy,
        {name for _group, name, _folder in folders}, named_folders=named_intake.named_folders(catalog),
    ) if unformed_candidates else {"assignments": [], "held": [], "clusters": []}
    unformed_blockers = named_intake.unresolved_unformed_sources(
        unformed_candidates, unformed_plan["assignments"] + unformed_plan["held"],
    )
    assessment_blocked = assessment_blocked or bool(unformed_blockers)
    unformed_moves = maintenance.proposed_moves(
        unformed_plan, [raw[row["source"]] for row in active if row["owner"] in unformed_folders], root,
    )
    by_source = {row["source"]: row for row in rows}
    for move in recovery_moves + unformed_moves:
        source_row = by_source[move["source"]]
        destination = pathlib.PurePosixPath(move["destination"])
        prefix = originals.prefix_of(destination.parent.parent.name)
        name = originals.standard_name(
            source_row["standardName"], prefix, known=prefixes,
            digest=normal_rebase._naming_digest(move["photoId"]),
        )
        move["destination"] = (destination.parent / name).as_posix()
    trusted_moves = named_intake.trusted_source_moves(
        [row for row in measured if row["owner"] not in unformed_folders],
        trusted_assessment, cores, reference_version, prefixes, normal_rebase._naming_digest,
        policy=policy, blocked=assessment_blocked,
    )
    moves = sorted(recovery_moves + trusted_moves + unformed_moves, key=lambda row: (row["photoId"], row["source"]))
    final_formation = named_intake.final_formation_evidence(
        formation, bindings, moves, rows, raw, policy, candidate_quality, native_hashes,
    )
    formation_blockers = [name for name, evidence in final_formation.items() if not evidence["categoryMatches"]]
    formation_replan_eligible = not assessment_blocked and not unformed_blockers
    assessment_blocked = assessment_blocked or bool(formation_blockers)
    prepared = []
    for rename in remainder_names["prepared"]:
        try:
            partition = named_intake.partition_selected_remainder(
                rename, rows, result, same_name_remainders, moves, archives, exact_nonvoting,
            )
        except ValueError as exc:
            remainder_names["held"].append({"sourceFolder": rename["sourceFolder"], "reason": str(exc)})
        else:
            prepared.append({**rename, "photoPartition": partition})
    remainder_names["prepared"] = prepared
    splits = []
    if _basic_remainder_split and same_name_remainders and not remainder_names["held"]:
        nonvoting_folders = {
            row["owner"] for row in nonvoting
            if not row.get("trustedSource") and row["source"] not in exact_nonvoting_sources
        }
        for rename in prepared:
            try:
                if rename["sourceFolder"] in nonvoting_folders:
                    raise ValueError("nonvoting copies require individually bound identity evidence")
                asset_plans = named_intake.validate_basic_remainder_assets(root, cfg, [rename])
                rename.update(asset_plans[rename["sourceFolder"]])
            except ValueError as exc:
                remainder_names["held"].append({"sourceFolder": rename["sourceFolder"], "reason": str(exc)})
        if not remainder_names["held"]:
            splits = prepared
            for split in splits:
                partition = split["photoPartition"]
                moves.extend({**row, "identityRemainder": True} for row in partition["displacedPhotos"])
                moves.extend({
                    **row, "destination": row["source"], "membershipOnly": True,
                    "preparationOnly": True, "normalAdmission": True,
                    "referenceVersion": reference_version, "referenceEligible": False,
                    "reason": "individually supported photo retained in its trusted identity",
                } for row in partition["keptTrustedPhotos"])
            moves.sort(key=lambda row: (row["photoId"], row["source"]))
    remainder_names["held"].sort(key=lambda row: row["sourceFolder"])
    maintenance.validate_moves(root, moves, duplicate_archives=archives)
    maintenance._validate_permissions(root, moves, policy, selection_cfg)
    move_by_source = {move["source"]: move for move in trusted_moves + unformed_moves}
    archive_permissions = [
        {**move_by_source[row["selectedSource"]], "photoId": row["photoId"],
         "source": row["source"], "sha256": row["sha256"]}
        for row in archives.values()
    ]
    if archive_permissions:
        maintenance._validate_permissions(root, archive_permissions, policy, selection_cfg)
    retirement = empty_retirement.plan_emptied(root, cfg, moves, archives.values())
    reclaim = named_intake.plan_complete_reclaims(retirement, moves, archives, bindings, catalog)
    cast_corrections = named_intake.prepare_cast_corrections(
        root, catalog, selection_cfg, bindings, rows, result["retained"], moves, archives, trusted_assessment,
    )
    _verify_inputs(root, rows, catalog_path, catalogue_hash, pending, cfg, api, folders, mapped, selection_hash)
    normal_rebase._retained_duplicate_sources(root, archives)
    supported_ids = {row["photoId"] for row in trusted_assessment if row["status"] == "supported"}
    report = {
        "kind": "selected-named-recovery-evidence", "readOnly": True,
        "selectedNames": sorted(input_bindings), "bindings": bindings,
        "inputBindings": input_bindings, "unformedNamedSources": unformed,
        "unformedNamedSourceBlockers": unformed_blockers,
        "finalNamedFormation": final_formation, "finalNamedFormationBlockers": formation_blockers,
        "finalNamedFormationReviewNames": sorted(
            name for name, evidence in final_formation.items()
            if evidence.get("retainedBelowFormationMinimum")
        ),
        "formationReplanEligible": formation_replan_eligible,
        "castSlotChoices": slot_choices,
        "automaticCastEvidence": automatic_cast,
        "unselectedNames": sorted(
            name for name, _folder, _buckets in all_seeds if name.casefold() not in selected_names
        ),
        "selectedSourceCount": len(incoming), "candidateCount": len(candidates),
        "trustedSourceAssessment": trusted_assessment,
        **({"approvedTrustedReviewChoices": approved_review} if approved_review else {}),
        "initialTrustedCoreContinuity": initial_continuity,
        "trustedSourceAssessmentPublicationBlocked": assessment_blocked,
        "trustedRedAssessmentStatus": "blocked" if assessment_blocked else "evaluated",
        "trustedRedCandidates": trusted_red_candidates,
        **({"trustedRedRoutingPreview": red_routing_preview} if red_routing_preview is not None else {}),
        **({"trustedJointGroupingEvidence": joint_evidence} if joint_evidence is not None else {}),
        "selectedSources": [
            {"source": row["source"], "photoId": row["photoId"], "sha256": row["sourceHash"],
             "destinationFolder": row["owner"], "bucket": row["bucket"],
             "standardName": row["standardName"],
             "sourceStatus": row["sourceStatus"],
             "referenceEligible": bool(row.get("trustedSource")
                                       and row["photoId"] in supported_ids
                                       and row["photoId"] in cores[row["owner"]]["corePhotoIds"])}
            for row in incoming
        ],
        "pendingSourceHashes": {row["source"]: row["sha256"] for row in pending},
        "sourceHashes": {row["source"]: row["sourceHash"] for row in rows},
        "rivalFolders": sorted(cores), "coreDiagnostics": diagnostics,
        "nonVotingSources": [
            {"source": row["source"], "photoId": row["photoId"], "reason": row["reason"]}
            for row in nonvoting
        ],
        "catalogueSHA256": catalogue_hash, "localWorkflowSelectionSHA256": selection_hash,
        "measurementProof": proof,
        "referenceVersion": reference_version, "bindingsEvidence": normal_rebase._bindings(api, cfg, policy),
        "proposedMoves": moves, "duplicateArchives": archives,
        "emptiedFolders": retirement, "completeReclaims": reclaim,
        "sameNameRemainders": same_name_remainders,
        "sameNameExactSupportedCopies": exact_nonvoting,
        "sameNameRemainderPublicationBlocked": bool(same_name_remainders) and not bool(splits),
        "sameNameRenamePreparation": remainder_names, "castNameCorrections": cast_corrections, **result,
        "limitations": "Read-only matching evidence only; no source assertion, duplicate publication, "
                       "preview binding, preparation or publication has been performed. "
                       "This is not an atomic filesystem snapshot.",
    }
    if _basic_remainder_split:
        report["sameNameRemainderSplits"] = splits
    if _native_paths is not None:
        report["nativeMeasurementHashes"] = native_hashes
        report["limitations"] = (
            "Matching evidence using already prepared native inputs; no assignment has been published. "
            "This is not an atomic filesystem snapshot."
        )
    if report["sameNameRemainderPublicationBlocked"]:
        report["limitations"] += " Same-name remainders require a rename transaction before publication."
    if report["trustedSourceAssessmentPublicationBlocked"]:
        report["limitations"] += (
            " Trusted-source assessment or final named formation requires resolution; matching results "
            "are provisional until its publication blockers are resolved."
        )
    if include_runtime:
        return report, {
            "catalog": catalog, "cfg": cfg, "policy": policy, "space": space,
            "cache": cache, "photos": list(raw.values()), "refreshedMeasurements": refreshed,
        }
    return report


def preview(root, names, *, api, cache_path=None, policy_path=None, include_runtime=False,
            archive_run_id="selected-evidence", refresh_missing=False, _measurements_only=False,
            _inventory_only=False, _checkpoint=None, _native_paths=None, _cache=None,
            _basic_remainder_split=False, cast_choices=(), review_choices=()):
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    options = dict(
        api=api, cache_path=cache_path, policy_path=policy_path, archive_run_id=archive_run_id,
        refresh_missing=refresh_missing, _measurements_only=_measurements_only,
        _inventory_only=_inventory_only, _checkpoint=_checkpoint, _native_paths=_native_paths,
        _basic_remainder_split=_basic_remainder_split, cast_choices=cast_choices, review_choices=review_choices,
    )
    if _inventory_only or _measurements_only:
        return _preview_once(root, names, include_runtime=include_runtime, _cache=_cache, **options)
    overrides, history, seen = {}, [], set()
    for _ in range(8):
        report, runtime = _preview_once(
            root, names, include_runtime=True, _cache=_cache, _formation_overrides=overrides, **options,
        )
        if not named_intake.advance_formation_replan(report, overrides, history, seen):
            break
        _cache = runtime["cache"]
    else:
        report["formationReplanError"] = "count-based category reassessment exceeded its pass limit"
    if history:
        report["formationReplan"] = history
    return (report, runtime) if include_runtime else report


def measurement_inventory(root, names, *, api, cache_path=None, policy_path=None, cast_choices=(),
                          _refresh_missing=False):
    """Preview the exact source scope of the separate measurement operation."""
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("selected named measurements require Sandbox Working")
    return preview(root, names, api=api, cache_path=cache_path, policy_path=policy_path,
                   _inventory_only=True, refresh_missing=_refresh_missing,
                   **({"cast_choices": cast_choices} if cast_choices else {}))


def _source_cache_hash(path):
    source = pathlib.Path(path)
    if source.exists() and not source.is_file():
        raise ValueError(f"selected measurement source cache is not a file: {source}")
    return metadata.content_sha256(source) if source.is_file() else None


def _preparation_start_binding(root, names, run_id, profile, inventory, cache, cfg, policy_path):
    from tools.art import image_preparation

    tools = pathlib.Path(__file__).resolve().parents[2]
    implementations = {}
    for path in sorted(tools.rglob("*.py")):
        relative = path.relative_to(tools)
        if "tests" in relative.parts or path.name.startswith("test_") or "_archive" in relative.parts:
            continue
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"linked preparation implementation cannot be bound: {path}")
        implementations[relative.as_posix()] = metadata.content_sha256(path)
    packages = []
    for distribution in importlib.metadata.distributions():
        name = distribution.metadata["Name"]
        if not name:
            raise ValueError("installed Python distribution lacks a name; cannot bind preparation environment")
        packages.append([name, distribution.version])
    packages.sort()
    model_paths = {
        kind: image_preparation.models.folder() / spec["file"]
        for kind, spec in image_preparation.models.MODELS.items()
    }
    model_paths["faceDetector"] = image_preparation.preparation_geometry.local_model()
    model_files = {}
    for kind, path in model_paths.items():
        if path.exists() and not path.is_file():
            raise ValueError(f"preparation model path is not a file: {path}")
        model_files[kind] = {
            "path": str(path), "sha256": metadata.content_sha256(path) if path.is_file() else None,
        }
    pending = normal_rebase._named_source_rows(
        root, normal_rebase.seeded_folders.seeded_folders(root, originals.images, include_direct=True),
    )
    return {
        "kind": "selected-named-preparation-start", "schemaVersion": 1,
        "root": str(root), "runId": run_id, "profile": profile,
        "names": sorted(names, key=str.casefold),
        "inventory": inventory, "pendingNamedSources": pending,
        "catalogueSHA256": metadata.content_sha256(root / ".likeness-library.json"),
        "sourceCache": str(cache), "sourceCacheSHA256": _source_cache_hash(cache),
        "configurationSHA256": normal_rebase._preparation_fingerprint(cfg),
        "policySHA256": normal_rebase._preparation_fingerprint(load_policy(policy_path)),
        "recipeSHA256": normal_rebase._preparation_fingerprint(image_preparation.RECIPE),
        "implementations": implementations,
        "python": sys.version, "packages": packages, "modelFiles": model_files,
    }


def _write_measurement_checkpoint(root, checkpoint, cache, refreshed):
    path = normal_transaction.safe(root, checkpoint["path"].relative_to(root).as_posix())
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".partial", dir=path.parent)
    try:
        contents = {
            "stat": cache.stat, "emb": cache.emb, "centeringMean": cache.centering_mean,
            "centeringDomain": cache.centering_domain,
        }
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump({
                **contents,
                "selectedNamedCheckpoint": {
                    "kind": "selected-named-measurement-checkpoint", "schemaVersion": 1,
                    "runId": checkpoint["runId"], "scope": checkpoint["scope"],
                    "refreshedSources": refreshed, "cacheSHA256": normal_rebase._preparation_fingerprint(contents),
                },
            }, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        normal_transaction.safe(root, path.relative_to(root).as_posix())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print(f"selected measurement checkpoint: {len(refreshed)} refreshed sources; {path}")


def _write_measurement_cache(root, path, value):
    path = normal_transaction.safe(root, path.relative_to(root).as_posix())
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".partial", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        normal_transaction.safe(root, path.relative_to(root).as_posix())
        try:
            if os.name == "nt":
                os.rename(temporary, path)
            else:
                os.link(temporary, path)
        except FileExistsError as exc:
            raise ValueError("selected named measurement cache already exists; preserve it and use a new run ID") from exc
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def prepare_measurements(root, names, run_id, *, api, cache_path=None, policy_path=None, resume=False,
                         cast_choices=()):
    """Write a separate Sandbox evidence cache; do not modify the source cache or photos."""
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("selected named measurements require Sandbox Working")
    preview_path, _run, _receipt = _paths(root, api.configuration(), api, run_id)
    output = preview_path.with_name(f"normal-named-intake-{run_id}-measurements.json")
    checkpoint_path = preview_path.with_name(f"normal-named-intake-{run_id}-measurement-checkpoint.json")
    normal_transaction.safe(root, output.relative_to(root).as_posix())
    normal_transaction.safe(root, checkpoint_path.relative_to(root).as_posix())
    if output.exists() or output.is_symlink():
        raise ValueError("selected named measurement cache already exists; preserve it and use a new run ID")
    saved = None
    if resume:
        if names or cache_path is not None or cast_choices:
            raise ValueError("selected measurement resume uses the checkpoint's bound selection and cache")
        checkpoint_hash = metadata.content_sha256(checkpoint_path)
        document = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if metadata.content_sha256(checkpoint_path) != checkpoint_hash or not isinstance(document, dict):
            raise ValueError("selected measurement checkpoint changed or is invalid")
        saved = document.get("selectedNamedCheckpoint")
        if (not isinstance(saved, dict) or
                (saved.get("kind"), saved.get("schemaVersion"), saved.get("runId")) != (
                    "selected-named-measurement-checkpoint", 1, run_id
                ) or not isinstance(saved.get("scope"), dict)):
            raise ValueError("selected measurement checkpoint is not bound to this run")
        contents = {key: document.get(key) for key in ("stat", "emb", "centeringMean", "centeringDomain")}
        if saved.get("cacheSHA256") != normal_rebase._preparation_fingerprint(contents):
            raise ValueError("selected measurement checkpoint cache evidence is corrupt")
        scope = saved["scope"]
        names, source_cache = scope.get("selectedNames"), scope.get("sourceCache")
        cast_choices = scope.get("castSlotChoices", {})
        if (scope.get("root") != str(root) or not isinstance(names, list) or not names
                or not all(isinstance(name, str) and name for name in names)
                or not isinstance(source_cache, str) or not pathlib.Path(source_cache).is_absolute()):
            raise ValueError("selected measurement checkpoint lacks a valid root, selection or source cache")
        if _source_cache_hash(source_cache) != scope.get("sourceCacheSHA256"):
            raise ValueError("selected measurement source cache changed since the checkpoint")
        cache_path = checkpoint_path
    else:
        if checkpoint_path.exists() or checkpoint_path.is_symlink():
            raise ValueError("selected measurement checkpoint already exists; use resume or a new run ID")
        source_cache = cache_path if cache_path is not None else api.cache_path(argparse.Namespace(cache=None), root)
        source_cache = str(pathlib.Path(source_cache).resolve())
    checkpoint = {
        "path": checkpoint_path, "runId": run_id, "saved": saved,
        "sourceCache": source_cache, "sourceCacheSHA256": _source_cache_hash(source_cache),
        "checkpointSHA256": checkpoint_hash if resume else None,
    }
    report, runtime = preview(
        root, names, api=api, cache_path=cache_path, policy_path=policy_path,
        include_runtime=True, archive_run_id=run_id, refresh_missing=True, _measurements_only=True,
        _checkpoint=checkpoint, **({"cast_choices": cast_choices} if cast_choices else {}),
    )
    cache = runtime["cache"]
    _write_measurement_cache(root, output, {
        "stat": cache.stat, "emb": cache.emb, "centeringMean": cache.centering_mean,
        "centeringDomain": cache.centering_domain,
        "selectedNamedEvidence": {
            "kind": "selected-named-measurement-evidence", "schemaVersion": 1,
            "root": str(root), "runId": run_id, "refreshedSources": runtime["refreshedMeasurements"],
            "measurement": report,
        },
    })
    return output, report, runtime["refreshedMeasurements"]


def check_measurements(root, run_id, *, api, policy_path=None):
    """Recheck measurement bindings without inference or writes."""
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("selected named measurements require Sandbox Working")
    preview_path, _run, _receipt = _paths(root, api.configuration(), api, run_id)
    output = preview_path.with_name(f"normal-named-intake-{run_id}-measurements.json")
    normal_transaction.safe(root, output.relative_to(root).as_posix())
    cache_hash = metadata.content_sha256(output)
    saved = json.loads(output.read_text(encoding="utf-8"))
    if not isinstance(saved, dict):
        raise ValueError("selected measurement cache must be an object")
    evidence = saved.get("selectedNamedEvidence")
    if not isinstance(evidence, dict) or (
        evidence.get("kind"), evidence.get("schemaVersion"), evidence.get("root"), evidence.get("runId")
    ) != ("selected-named-measurement-evidence", 1, str(root), run_id):
        raise ValueError("selected measurement cache does not bind this root and run")
    recorded = evidence.get("measurement")
    if (not isinstance(recorded, dict) or not isinstance(recorded.get("selectedNames"), list)
            or not recorded["selectedNames"] or not all(
                isinstance(name, str) and name for name in recorded["selectedNames"]
            )):
        raise ValueError("selected measurement cache lacks its selected scope")
    actual, _runtime = preview(
        root, recorded["selectedNames"], api=api, cache_path=output, policy_path=policy_path,
        include_runtime=True, archive_run_id=run_id, _measurements_only=True,
        **({"cast_choices": recorded["castSlotChoices"]} if recorded.get("castSlotChoices") else {}),
    )
    if metadata.content_sha256(output) != cache_hash or actual != recorded:
        raise ValueError("selected measurement evidence changed since creation")
    return output, actual


def _paths(root, cfg, api, run_id):
    root = pathlib.Path(root).resolve()
    if not normal_import.RUN_ID.fullmatch(run_id or ""):
        raise ValueError("selected named recovery requires a safe run ID")
    reports = pathlib.Path(api.cw.storage_root(cfg, "reports", root=root))
    if not reports.is_absolute() or reports.resolve() != reports or root not in reports.parents:
        raise ValueError("selected named recovery reports must be unlinked and inside the selected library")
    runs = reports / "runs"
    run = runs / f"normal-named-intake-{run_id}"
    preview_path = runs / f"normal-named-intake-{run_id}-preview.json"
    receipt = run / "receipt.json"
    for path in (preview_path, run, receipt):
        normal_transaction.safe(root, path.relative_to(root).as_posix())
    return preview_path, run, receipt


def bind_preview(root, names, run_id, *, api, cache_path=None, policy_path=None, profile="fast", resume=False,
                 disposable_no_backup=False, cast_choices=(), review_choices=()):
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("selected named recovery requires Sandbox Working")
    if profile not in ("fast", "lean", "full"):
        raise ValueError("selected named recovery requires a supported profile")
    if type(disposable_no_backup) is not bool or disposable_no_backup and profile == "full":
        raise ValueError("disposable named recovery requires LEAN or FAST")
    if resume and profile == "fast":
        raise ValueError("selected binding resume requires a FULL or LEAN profile")
    cfg = api.configuration()
    path, run, _receipt = _paths(root, cfg, api, run_id)
    if path.exists() or run.exists():
        raise ValueError("selected named recovery preview or run already exists; preserve it and use a new run")
    cache = cache_path if cache_path is not None else api.cache_path(argparse.Namespace(cache=None), root)
    cache = str(pathlib.Path(cache).resolve())
    cache_hash = _source_cache_hash(cache)
    preparation = None
    prepared = None
    if profile != "fast":
        prep_run = path.parent / f"normal-rebase-named-intake-{run_id}-preview"
        normal_transaction.safe(root, prep_run.relative_to(root).as_posix())
        native_cache = path.with_name(f"normal-named-intake-{run_id}-native-measurements.json")
        normal_transaction.safe(root, native_cache.relative_to(root).as_posix())
        if native_cache.exists() or native_cache.is_symlink():
            raise ValueError("selected native preparation or measurement evidence already exists; preserve it and use a new run")
        if not resume and (prep_run.exists() or prep_run.is_symlink()):
            raise ValueError("selected native preparation already exists; preserve it and use resume or a new run")
        inventory = measurement_inventory(root, names, api=api, cache_path=cache, policy_path=policy_path,
                                          _refresh_missing=True,
                                          **({"cast_choices": cast_choices} if cast_choices else {}))
        sources = sorted(row["source"] for row in inventory["sources"] if not row["retainedPreparation"])
        if resume and not sources:
            raise ValueError("selected binding resume requires sealed preparation for unretained sources")
        if sources:
            paths = [root / pathlib.PurePosixPath(source) for source in sources]
            start_path = prep_run / "selected-binding.start.json"
            normal_transaction.safe(root, start_path.relative_to(root).as_posix())
            output = prep_run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
            normal_transaction.safe(root, output.relative_to(root).as_posix())
            _start, complete = normal_rebase._preparation_origin_paths(output)
            normal_transaction.safe(root, complete.relative_to(root).as_posix())
            if resume and not start_path.is_file() and not complete.is_file():
                raise ValueError("selected binding resume requires bound incomplete preparation or a complete seal")
            start_binding = _preparation_start_binding(root, names, run_id, profile, inventory, cache, cfg, policy_path)
            if resume and start_path.is_file():
                start_hash = metadata.content_sha256(start_path)
                try:
                    saved_start = json.loads(start_path.read_text(encoding="utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ValueError("selected preparation start binding is invalid; preserve it") from exc
                if saved_start != start_binding or metadata.content_sha256(start_path) != start_hash:
                    raise ValueError("selected preparation start binding changed; preserve it")
            elif not resume:
                normal_import._write_receipt(start_path, start_binding, exclusive=True)
            if resume:
                if complete.is_file():
                    if not output.is_dir() or not (output / "manifest.json").is_file():
                        raise ValueError("selected binding resume has incomplete sealed preparation; preserve evidence")
                    prepared = normal_products.reuse_prepared(
                        root, output, paths, profile, metadata.content_sha256(output / "manifest.json"),
                    )
                else:
                    if output.exists() or output.is_symlink() or not start_path.is_file():
                        raise ValueError("selected binding resume requires bound incomplete preparation or a complete seal")
                    prepared, _seal = normal_rebase._prepare_with_origin(
                        root, cfg, prep_run, profile, paths, resume=True,
                    )
                validation = normal_rebase._validate_preparation_reuse(root, cfg, profile, prepared, paths)
                if validation.get("generationProvenance") != "origin-sealed":
                    raise ValueError("selected binding resume requires an origin-sealed preparation")
            else:
                prepared, _seal = normal_rebase._prepare_with_origin(root, cfg, prep_run, profile, paths)
                validation = normal_rebase._validate_preparation_reuse(root, cfg, profile, prepared, paths)
            if start_path.is_file():
                current_inventory = measurement_inventory(
                    root, names, api=api, cache_path=cache, policy_path=policy_path,
                    _refresh_missing=True,
                    **({"cast_choices": cast_choices} if cast_choices else {}),
                )
                if _preparation_start_binding(
                    root, names, run_id, profile, current_inventory, cache, cfg, policy_path,
                ) != start_binding:
                    raise ValueError("selected preparation inputs or implementation changed during preparation")
            preparation = {
                "root": str(prepared[0]), "sources": sources,
                "manifestSHA256": metadata.content_sha256(prepared[0] / "manifest.json"),
                "validation": validation,
            }
        viewer_evidence, viewer_runtime = preview(
            root, names, api=api, cache_path=cache, policy_path=policy_path,
            archive_run_id=run_id, refresh_missing=True, include_runtime=True, _measurements_only=True,
            **({"cast_choices": cast_choices} if cast_choices else {}),
        )
        report, runtime = preview(
            root, names, api=api, cache_path=cache, policy_path=policy_path,
            archive_run_id=run_id, refresh_missing=True, include_runtime=True,
            _native_paths=prepared[2] if prepared else {}, _cache=viewer_runtime["cache"],
            **({"cast_choices": cast_choices} if cast_choices else {}),
            **({"review_choices": review_choices} if review_choices else {}),
        )
        if (viewer_evidence["measurementProof"]["modelId"] != report["measurementProof"]["modelId"]
                or viewer_evidence["measurementProof"]["model"] != report["measurementProof"]["model"]):
            raise ValueError("local face models changed between original and native assessment")
        report["viewerMeasurementProof"] = viewer_evidence["measurementProof"]
        if _source_cache_hash(cache) != cache_hash:
            raise ValueError("selected source cache changed during native assessment")
        if prepared and normal_rebase._validate_preparation_reuse(
            root, cfg, profile, prepared, paths,
        ) != preparation["validation"]:
            raise ValueError("selected preparation evidence changed during native assessment")
        measured_cache = runtime["cache"]
        _write_measurement_cache(root, native_cache, {
            "stat": measured_cache.stat, "emb": measured_cache.emb,
            "centeringMean": measured_cache.centering_mean, "centeringDomain": measured_cache.centering_domain,
        })
        native_evidence = {"path": str(native_cache), "sha256": metadata.content_sha256(native_cache)}
    else:
        report = preview(root, names, api=api, cache_path=cache, policy_path=policy_path,
                         archive_run_id=run_id, _basic_remainder_split=True,
                         **({"cast_choices": cast_choices} if cast_choices else {}),
                         **({"review_choices": review_choices} if review_choices else {}))
        native_evidence = None
    normal_import._write_receipt(path, {
        "kind": "selected-named-recovery-preview", "schemaVersion": 1, "root": str(root),
        "runId": run_id, "profile": profile, "cache": cache, "sourceCacheSHA256": cache_hash,
        "disposableNoBackup": disposable_no_backup,
        "preparation": preparation, "nativeEvidence": native_evidence, "plan": report,
    }, exclusive=True)
    return path, report


def apply(root, names, run_id, *, api, cache_path=None, policy_path=None, sandbox_override=False, profile="fast",
          disposable_no_backup=False, cast_choices=(), review_choices=()):
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("selected named recovery requires Sandbox Working")
    if type(disposable_no_backup) is not bool or disposable_no_backup and profile not in ("lean", "fast"):
        raise ValueError("disposable named recovery requires LEAN or FAST")
    cfg = api.configuration()
    path, run, receipt = _paths(root, cfg, api, run_id)
    saved = json.loads(path.read_text(encoding="utf-8"))
    if (saved.get("kind"), saved.get("schemaVersion"), saved.get("root"), saved.get("runId"), saved.get("profile")) != (
        "selected-named-recovery-preview", 1, str(root), run_id, profile,
    ):
        raise ValueError("selected named recovery preview does not bind this root, run and profile")
    preview_mode = saved.get("disposableNoBackup", False)
    if type(preview_mode) is not bool or preview_mode != disposable_no_backup:
        raise ValueError("disposable named recovery mode differs from preview")
    saved_plan = saved.get("plan")
    if not isinstance(saved_plan, dict):
        raise ValueError("selected named recovery preview has no bound plan")
    requested_choices = {key: value[1] for key, value in normal_rebase._cast_slot_choices(cast_choices).items()}
    saved_choices = {key: value[1] for key, value in
                     normal_rebase._cast_slot_choices(saved_plan.get("castSlotChoices", {})).items()}
    if requested_choices != saved_choices:
        raise ValueError("cast slot choice differs from preview")
    if saved_plan.get("trustedSourceAssessmentPublicationBlocked") is not False:
        raise ValueError("trusted source assessment has holds or rival proposals; publication is not yet supported")
    named_intake.require_publishable_same_name_remainders(saved_plan)
    named_intake.require_publishable_cast_corrections(saved_plan.get("castNameCorrections"))
    cache = cache_path if cache_path is not None else api.cache_path(argparse.Namespace(cache=None), root)
    if saved.get("cache") != str(pathlib.Path(cache).resolve()):
        raise ValueError("selected named recovery cache path changed since preview")
    prepared = None
    measurement_cache = cache_path
    native_paths = None
    if profile in ("lean", "full"):
        if _source_cache_hash(cache) != saved.get("sourceCacheSHA256"):
            raise ValueError("selected source cache changed since preview")
        inventory = measurement_inventory(root, names, api=api, cache_path=cache, policy_path=policy_path,
                                          _refresh_missing=True,
                                          **({"cast_choices": cast_choices} if cast_choices else {}))
        sources = sorted(row["source"] for row in inventory["sources"] if not row["retainedPreparation"])
        preparation = saved.get("preparation")
        if sources:
            if not isinstance(preparation, dict) or preparation.get("sources") != sources:
                raise ValueError("selected preparation scope changed since preview")
            expected_root = (path.parent / f"normal-rebase-named-intake-{run_id}-preview"
                             / "preparation" / "inputs" / "_reports" / "preparation" / "selected")
            normal_transaction.safe(root, expected_root.relative_to(root).as_posix())
            if preparation.get("root") != str(expected_root):
                raise ValueError("selected preparation path does not bind this run")
            paths = [root / pathlib.PurePosixPath(source) for source in sources]
            prepared = normal_products.reuse_prepared(
                root, preparation["root"], paths, profile, preparation["manifestSHA256"],
            )
            if normal_rebase._validate_preparation_reuse(root, cfg, profile, prepared, paths) != preparation.get("validation"):
                raise ValueError("selected preparation evidence changed since preview")
            native_paths = prepared[2]
        elif preparation is not None:
            raise ValueError("selected preparation scope changed since preview")
        else:
            native_paths = {}
        evidence = saved.get("nativeEvidence")
        expected_cache = path.with_name(f"normal-named-intake-{run_id}-native-measurements.json")
        normal_transaction.safe(root, expected_cache.relative_to(root).as_posix())
        if not isinstance(evidence, dict) or evidence.get("path") != str(expected_cache):
            raise ValueError("selected native measurement cache does not bind this run")
        if metadata.content_sha256(expected_cache) != evidence.get("sha256"):
            raise ValueError("selected native measurement cache changed since preview")
        measurement_cache = expected_cache
    elif profile != "fast":
        raise ValueError("selected named recovery requires a supported profile")
    report, runtime = preview(
        root, names, api=api, cache_path=measurement_cache, policy_path=policy_path, include_runtime=True,
        archive_run_id=run_id, _native_paths=native_paths, _basic_remainder_split=profile == "fast",
        **({"cast_choices": cast_choices} if cast_choices else {}),
        **({"review_choices": review_choices} if review_choices else {}),
    )
    if native_paths is not None:
        viewer_evidence, _viewer_runtime = preview(
            root, names, api=api, cache_path=measurement_cache, policy_path=policy_path,
            include_runtime=True, archive_run_id=run_id, _measurements_only=True,
            _cache=runtime["cache"], **({"cast_choices": cast_choices} if cast_choices else {}),
        )
        report["viewerMeasurementProof"] = viewer_evidence["measurementProof"]
    if profile != "fast" and metadata.content_sha256(measurement_cache) != saved["nativeEvidence"]["sha256"]:
        raise ValueError("selected native measurement cache changed during assessment")
    if report != saved.get("plan"):
        raise ValueError("selected named recovery evidence changed since preview; create a new preview")
    named_intake.require_publishable_same_name_remainders(report)
    named_intake.require_publishable_cast_corrections(report.get("castNameCorrections"))
    maintenance.require_authorization(root, runtime["policy"], sandbox_override)
    complete_sources = {row["sourceFolder"] for row in report["completeReclaims"]["complete"]}
    if any(row["source"] not in complete_sources for row in report["emptiedFolders"]):
        raise ValueError("an emptied identity lacks a supported complete reclaim; resolve it before publication")
    moves = report["proposedMoves"]
    stage = run / "publication"
    journal = run / "publication-journal.json"
    if run.exists():
        raise ValueError("selected named recovery run already exists; preserve it and use recovery or a new run")
    staging_receipt = {
        "kind": "selected-named-recovery-receipt", "schemaVersion": 1,
        "root": str(root), "runId": run_id, "status": "staging", "journal": str(journal),
        "profile": profile, "bindings": report["bindingsEvidence"], "disposableNoBackup": disposable_no_backup,
    }
    normal_import._write_receipt(receipt, staging_receipt, exclusive=True)
    published, updated, removed = normal_products.stage(
        root, stage, moves, prepared, profile=profile, photos=runtime["photos"], cfg=cfg,
        catalog=runtime["catalog"], policy=runtime["policy"],
        archives=report["duplicateArchives"],
        trusted_named_bindings=report["bindings"],
        trusted_complete_reclaims=report["completeReclaims"]["complete"],
        trusted_remainder_splits=report.get("sameNameRemainderSplits", []),
        trusted_cast_corrections=report["castNameCorrections"]["prepared"],
    )
    projected = normal_finish.projected(api, root, stage, runtime["space"], runtime["cache"], moves)
    final = normal_finish.family_and_final(api, root, stage, projected, updated, runtime["policy"], moves)
    move_sources = {row["source"] for row in moves} | set(report["duplicateArchives"])
    expected = {**report["sourceHashes"], **report["pendingSourceHashes"], ".likeness-library.json": report["catalogueSHA256"]}
    expected.update(removed)
    expected.update(normal_rebase._retained_duplicate_sources(root, report["duplicateArchives"]))
    for split in report.get("sameNameRemainderSplits", []):
        derivative_plan = split.get("derivativePlan")
        if derivative_plan:
            expected[derivative_plan["manifest"]] = derivative_plan["sha256"]
            expected.update({row["path"]: row["sha256"] for row in derivative_plan["records"]})
        retained_plan = split.get("retainedPlan")
        if retained_plan:
            expected.update({row["path"]: row["sha256"] for row in retained_plan["files"]})
    if native_paths is not None:
        expected[pathlib.Path(measurement_cache).relative_to(root).as_posix()] = saved["nativeEvidence"]["sha256"]
        if _source_cache_hash(cache) != saved.get("sourceCacheSHA256"):
            raise ValueError("selected source cache changed during staging")
        expected.update({
            pathlib.Path(native).relative_to(root).as_posix(): report["nativeMeasurementHashes"][source]
            for source, native in native_paths.items()
        })
        published_by_path = {row["native"]: row["sha256"] for row in published}
        for move in moves:
            if published_by_path[move["destination"]] != report["nativeMeasurementHashes"][move["source"]]:
                raise ValueError(f'{move["source"]}: staged native differs from the measured native')
    from tools.art.likeness_library import cast_workflow

    if cast_workflow.local_selection_hash(cfg, root) != report.get("localWorkflowSelectionSHA256"):
        raise ValueError("Sandbox workflow selections changed during selected recovery")
    report_prefix = api.cw.storage_root(cfg, "reports", root=root).relative_to(root).as_posix()

    def publish_viewers():
        return normal_finish.viewers(
            api, root, cfg, runtime["space"], runtime["cache"], moves, policy_path, profile=profile,
        )

    exclusive_targets = []
    for correction in report["castNameCorrections"]["prepared"]:
        old_history, new_history = named_intake.cast_correction_history_paths(correction)
        if new_history != old_history:
            exclusive_targets.append(new_history)
    exclusive_directories = []
    for split in report.get("sameNameRemainderSplits", []):
        exclusive_directories.append(split["destinationFolder"])
        old_history, trusted_history, displaced_history = named_intake.remainder_history_paths(split)
        exclusive_targets.extend(row["destination"] for row in split["photoPartition"]["displacedPhotos"])
        exclusive_targets.append(displaced_history)
        derivative_plan = split.get("derivativePlan")
        if derivative_plan:
            displaced = [row for row in derivative_plan["records"] if row["disposition"] == "displaced"]
            if displaced:
                manifest = pathlib.PurePosixPath(derivative_plan["manifest"]).relative_to(split["sourceFolder"])
                exclusive_targets.append((pathlib.PurePosixPath(split["destinationFolder"]) / manifest).as_posix())
                exclusive_targets.extend(
                    (pathlib.PurePosixPath(split["destinationFolder"]) / row["key"]).as_posix()
                    for row in displaced
                )
        retained_plan = split.get("retainedPlan")
        if retained_plan and retained_plan["transfers"]:
            exclusive_directories.append(retained_plan["destinationOwner"])
            exclusive_targets.extend(
                item["destination"] for transfer in retained_plan["transfers"] for item in transfer["files"]
            )
        if trusted_history != old_history:
            exclusive_targets.append(trusted_history)
    try:
        normal_transaction.publish(
            root, stage, sorted(move_sources | set(removed)), journal=journal,
            bindings=report["bindingsEvidence"], profile=profile, run_id=run_id,
            expected_sources=expected, expected_staged={row["native"]: row["sha256"] for row in published},
            finalizer=publish_viewers,
            report_directories=[report_prefix + "/library", report_prefix + "/comparisons/pairings",
                                report_prefix + "/_assets"],
            retire_folders=report["emptiedFolders"],
            exclusive_targets=exclusive_targets,
            exclusive_directories=exclusive_directories,
            disposable_no_backup=disposable_no_backup,
        )
    except OSError:
        if disposable_no_backup and journal.is_file():
            state = json.loads(journal.read_text(encoding="utf-8"))
            if state.get("status") == "reset-required":
                normal_import._write_receipt(receipt, {**staging_receipt, "status": "reset-required"})
        raise
    normal_transaction.verify(root, journal)
    normal_import._write_receipt(receipt, {
        "kind": "selected-named-recovery-receipt", "schemaVersion": 1, "root": str(root),
        "runId": run_id, "status": "applied", "journal": str(journal), "profile": profile,
        "disposableNoBackup": disposable_no_backup,
        "bindings": report["bindingsEvidence"], "plan": report, "publishedNative": published,
        "finalComparisonAndFamily": final,
    })
    return receipt


def check_or_recover(root, run_id, *, api, policy_path=None, recover=False, recover_apply=False, profile=None):
    raise RuntimeError(
        "Old likeness processing is disabled; the new likeness_pipeline tool is not yet available. "
        "See docs/design/likeness-processing.md."
    )
    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("selected named recovery requires Sandbox Working")
    _preview, run, receipt = _paths(root, api.configuration(), api, run_id)
    journal = normal_transaction.safe(root, (run / "publication-journal.json").relative_to(root).as_posix())
    record = json.loads(receipt.read_text(encoding="utf-8"))
    if (record.get("kind"), record.get("schemaVersion"), record.get("root"), record.get("runId"),
            record.get("journal")) != (
        "selected-named-recovery-receipt", 1, str(root), run_id, str(journal),
    ):
        raise ValueError("selected named recovery receipt does not bind this root and run")
    if record.get("bindings") != normal_rebase._bindings(api, api.configuration(), load_policy(policy_path)):
        raise ValueError("policy, configuration or implementation changed; use the recorded code for recovery")
    recorded_profile = record.get("profile", "fast")
    if recorded_profile not in ("fast", "lean", "full") or (profile is not None and profile != recorded_profile):
        raise ValueError("selected named recovery receipt does not match the requested profile")
    transaction = normal_transaction.verify(root, journal, applied=False)
    if (transaction.get("runId"), transaction.get("profile"), transaction.get("bindings")) != (
        run_id, recorded_profile, record["bindings"],
    ):
        raise ValueError("selected named recovery journal does not match the recorded run and bindings")
    receipt_mode = record.get("disposableNoBackup", False)
    if type(receipt_mode) is not bool or receipt_mode != (transaction.get("recovery") == "reset-only"):
        raise ValueError("selected named recovery receipt and journal differ on recovery mode")
    if recover:
        result = normal_transaction.recover(root, journal, apply=recover_apply)
        if recover_apply:
            record["status"] = "undone"
            normal_import._write_receipt(receipt, record)
        return result
    if record.get("status") != "applied":
        raise ValueError("selected named recovery receipt is not applied; inspect its journal")
    return normal_transaction.verify(root, journal)
