"""User-named identities (``Various/<Name>`` intake) recorded on likeness catalogue person records.

``likeness.py seed --apply`` marks each named person with ``namedIntake``. The marker
lives on the person record, so it follows category moves and, in Production's
git-tracked catalogue, survives Sandbox rebuilds. A SIMPLE rebase retains named
identities like Angels/Sisters unless ``--release-named-category`` forces a category.
"""
import base64
import copy
import datetime
import itertools
import pathlib
import re
from collections import defaultdict

import numpy as np

from . import identity_names, metadata, person_rename, sandbox

CAST = ("Angels", "Sisters")
FORCEABLE = ("Models", "Prospects", "Potentials")
PERSON_ROOTS = (*CAST, *FORCEABLE)


def catalogue_path(root):
    """The catalogue ``seed`` may write: never Production's from a Sandbox or universe Working."""
    path = metadata.path_for_root(root)
    if path == metadata.CATALOG_PATH and sandbox.is_sandbox_working_path(pathlib.Path(root)):
        return pathlib.Path(root) / ".likeness-library.json"
    return path


def mark_staged(catalog, bindings, *, now=None):
    """Mark already-staged named identities without modifying the live catalogue."""
    stamp = (now or datetime.datetime.now().astimezone()).isoformat(timespec="seconds")
    for name, folder in sorted(bindings.items()):
        if folder.split("/", 1)[0] in CAST:
            continue
        people = [
            person for person in catalog["people"].values()
            if person.get("folder") == folder and not person.get("mergedInto")
        ]
        if len(people) != 1:
            raise ValueError(f"{folder}: trusted intake has no unique staged identity")
        people[0].setdefault("namedIntake", {"recordedAt": stamp, "sourceFolder": f"Various/{name}"})
    metadata.validate_catalog(catalog)


def new_named_formation(root, catalog, bindings, active, inventory, photos, policy, assess_quality, measurement_hashes):
    """Assess distinct seed-eligible Gallery sources for genuinely new names."""
    root = pathlib.Path(root)
    existing = {
        person["folder"].casefold()
        for person in catalog.get("people", {}).values() if not person.get("mergedInto")
    }
    minimum = min(rule["minimumUsablePhotos"] for rule in policy["categoryAssignmentRules"])
    result = {}
    for name, folder in sorted(bindings.items()):
        if folder.split("/", 1)[0] in CAST or folder.casefold() in existing:
            continue
        if (root / pathlib.PurePosixPath(folder)).exists():
            folder_parts = tuple(part.casefold() for part in pathlib.PurePosixPath(folder).parts)
            has_original = any(
                tuple(part.casefold() for part in pathlib.PurePosixPath(row["source"]).parts[:2]) == folder_parts
                for row in inventory
            )
            if has_original:
                continue
            path = root / pathlib.PurePosixPath(folder)
            for entry in path.iterdir():
                if entry.is_symlink() or not entry.is_dir():
                    raise ValueError(f"{name}: existing folder lacks identity evidence; resolve its ownership")
                if entry.name in ("gallery", "review") and not any(entry.iterdir()):
                    continue
                if entry.name == "944x1104" and all(
                    not item.is_symlink() and item.is_dir() and item.name in ("full", "head", "chest")
                    and not any(item.iterdir()) for item in entry.iterdir()
                ):
                    continue
                raise ValueError(f"{name}: existing folder lacks identity evidence; resolve its ownership")
        identities, originals, measurements = set(), set(), set()
        for row in sorted(active, key=lambda item: item["source"]):
            if not row.get("trustedSource") or row["owner"] != folder or row["bucket"] != "gallery":
                continue
            source = row["source"]
            if source not in photos or source not in measurement_hashes:
                raise ValueError(f"{source}: trusted source lacks bound measurement evidence")
            if assess_quality(photos[source], source)["referenceEligible"]:
                if (row["photoId"] in identities or row["sourceHash"] in originals
                        or measurement_hashes[source] in measurements):
                    continue
                identities.add(row["photoId"])
                originals.add(row["sourceHash"])
                measurements.add(measurement_hashes[source])
        usable = len(identities)
        category = next((
            rule["category"] for rule in policy["categoryAssignmentRules"]
            if usable >= rule["minimumUsablePhotos"]
            and (rule.get("maximumUsablePhotos") is None or usable <= rule["maximumUsablePhotos"])
        ), None)
        if usable >= minimum and category is None:
            raise ValueError(f"{name}: no category assignment rule covers {usable} usable photos")
        result[name] = {"folder": folder, "usablePhotos": usable, "category": category}
    return result


def formation_bindings(root, catalog, bindings, formation):
    """Rebind new names to their provisional count category before core construction."""
    root = pathlib.Path(root)
    result = dict(bindings)
    occupied = {person.get("folder", "").casefold() for person in catalog.get("people", {}).values()}
    for name, evidence in formation.items():
        category = evidence["category"]
        if category is None:
            continue
        folder = f"{category}/{name}"
        if folder != bindings[name] and (
            folder.casefold() in occupied or (root / pathlib.PurePosixPath(folder)).exists()
        ):
            raise ValueError(f"{name}: count-based destination exists without a unique identity binding")
        result[name] = folder
    if len({folder.casefold() for folder in result.values()}) != len(result):
        raise ValueError("count-based trusted destinations conflict")
    return result


def formation_overrides(formation, overrides, policy):
    """Apply planner-selected categories before any identity references are built."""
    categories = {rule["category"] for rule in policy["categoryAssignmentRules"]}
    if set(overrides) - set(formation):
        raise ValueError("category replan names an existing or unavailable identity")
    result = {name: dict(evidence) for name, evidence in formation.items()}
    for name, category in overrides.items():
        if category is not None and category not in categories:
            raise ValueError(f"{name}: category replan uses an unknown category")
        result[name]["category"] = category
    return result


def final_formation_evidence(formation, bindings, moves, rows, photos, policy, assess_quality, measurement_hashes):
    """Check new-name categories against distinct usable planned Gallery members."""
    by_source = {row["source"]: row for row in rows}
    evidence = {}
    for name in sorted(formation):
        if name not in bindings:
            continue
        folder = bindings[name]
        members, ids, hashes, measurements = [], set(), set(), set()
        for move in sorted(moves, key=lambda item: item["source"]):
            destination = pathlib.PurePosixPath(move["destination"])
            if destination.parent.name != "gallery" or destination.parent.parent.as_posix() != folder:
                continue
            source = move["source"]
            row = by_source.get(source)
            photo = photos.get(source)
            measurement = measurement_hashes.get(source)
            if row is None or photo is None or measurement is None or row["sourceHash"] != move["sha256"]:
                raise ValueError(f"{source}: final named formation lacks bound measurement evidence")
            if not assess_quality(photo, source)["matchEligible"]:
                continue
            photo_id, digest = row["photoId"], row["sourceHash"]
            if photo_id in ids or digest in hashes or measurement in measurements:
                continue
            ids.add(photo_id)
            hashes.add(digest)
            measurements.add(measurement)
            members.append(photo_id)
        count = len(members)
        category = next((
            rule["category"] for rule in policy["categoryAssignmentRules"]
            if count >= rule["minimumUsablePhotos"]
            and (rule.get("maximumUsablePhotos") is None or count <= rule["maximumUsablePhotos"])
        ), None)
        retained_below_minimum = (
            count == 2 and formation[name]["usablePhotos"] >= 3 and category is None
        )
        evidence[name] = {
            "folder": folder, "usablePhotos": count, "photoIds": sorted(members),
            "requiredCategory": category,
            "categoryMatches": category == folder.split("/", 1)[0] or retained_below_minimum,
            "retainedBelowFormationMinimum": retained_below_minimum,
            **({
                "reviewReason": (
                    "retain this named identity with its two independently usable voters; "
                    "the below-minimum formation requires review"
                ),
            } if retained_below_minimum else {}),
        }
    return evidence


def advance_formation_replan(report, overrides, history, seen):
    """Choose the next category pass or keep the current blocked plan."""
    blockers = report["finalNamedFormationBlockers"]
    if not blockers or not report["formationReplanEligible"]:
        return False
    updates = {name: report["finalNamedFormation"][name]["requiredCategory"] for name in blockers}
    history.append({name: report["finalNamedFormation"][name] for name in sorted(updates)})
    overrides.update(updates)
    state = tuple(sorted(overrides.items()))
    if state in seen:
        report["formationReplanError"] = "count-based category reassessment did not converge"
        return False
    seen.add(state)
    return True


def unresolved_unformed_sources(candidates, decisions):
    """Keep protected or otherwise unresolved unformed sources publication-blocking."""
    blocked = []
    for candidate in candidates:
        rows = [row for row in decisions if row.get("photoId") == candidate["photoId"]]
        if (len(rows) != 1 or rows[0].get("preserveStaged")
                or not (rows[0].get("destination") or rows[0].get("reviewDestination"))):
            blocked.append(candidate["photoId"])
    return sorted(blocked)


def prepare_cast_corrections(root, catalog, cfg, bindings, rows, retained, moves, archives, assessments):
    """Prepare fixed-slot corrections only after accounting for every old photo.

    A duplicate is evidence about one photo, never permission to merge people.
    Unsupported or protected old members without a normal outgoing disposition
    hold the correction rather than silently acquiring the asserted name.
    """
    root = pathlib.Path(root).resolve()
    retained_by_source = {row["source"]: row for row in retained if row.get("source")}
    moves_by_source = {row["source"]: row for row in moves}
    supported = {row["photoId"] for row in assessments if row.get("status") == "supported"}
    prepared, held = [], []
    for name, folder in sorted(bindings.items()):
        if folder.split("/", 1)[0] not in CAST:
            continue
        people = [person for person in catalog.get("people", {}).values()
                  if person.get("folder") == folder and not person.get("mergedInto")]
        if len(people) != 1:
            held.append({"folder": folder, "name": name, "reason": "cast slot lacks one active person record"})
            continue
        person = people[0]
        before = identity_names.snapshot(person, root / pathlib.PurePosixPath(folder)) or {}
        if all(isinstance(before.get(key), str) and before[key].casefold() == name.casefold()
               for key in ("currentName", "originalName")):
            continue
        action, reason = person_rename.decision(root, folder, person["id"], person, cfg)
        if action is None:
            held.append({"folder": folder, "name": name, "reason": reason or "cast correction is unavailable"})
            continue
        action.update(newName=name, nameCorrection="named-intake", namedSource=f"Various/{name}")
        errors, plans = person_rename.validate({"actions": [action]}, root, catalog, cfg)
        if errors or len(plans) != 1:
            held.append({"folder": folder, "name": name, "reason": "; ".join(errors)})
            continue
        members, unresolved = [], []
        for row in rows:
            parts = pathlib.PurePosixPath(row["source"]).parts
            if len(parts) != 4 or "/".join(parts[:2]) != folder or parts[2] not in ("gallery", "review"):
                continue
            source = row["source"]
            decision = retained_by_source.get(source, {})
            move = moves_by_source.get(source)
            archive = archives.get(source)
            disposition = None
            cast_admission = decision.get("castAdmission")
            if (parts[2] in ("gallery", "review") and decision.get("normalAdmission") is True
                    and decision.get("referenceVersion")
                    and cast_admission and cast_admission.get("mode") == "supported-gallery"
                    and decision.get("destination") == folder and not decision.get("reviewDestination")):
                disposition = "independently-supported"
            elif (move and (move.get("normalAdmission") or move.get("castAdmission"))
                  and move.get("referenceVersion")
                  and move.get("photoId") == row["photoId"] and move.get("sha256") == row["sourceHash"]
                  and pathlib.PurePosixPath(move["destination"]).parent.parent.as_posix() != folder):
                disposition = "normal-outgoing"
            elif archive and archive.get("sha256") == row["sourceHash"]:
                keeper = moves_by_source.get(archive.get("selectedSource"))
                if (keeper and keeper.get("trustedNamedIntake") is True
                        and keeper.get("photoId") in supported and keeper.get("sha256") == row["sourceHash"]
                        and pathlib.PurePosixPath(keeper["destination"]).parent.parent.as_posix() == folder):
                    disposition = "exact-supported-copy"
            evidence = {"source": source, "photoId": row["photoId"], "sha256": row["sourceHash"],
                        "disposition": disposition, "decision": copy.deepcopy(
                            decision if disposition == "independently-supported" else
                            move if disposition == "normal-outgoing" else
                            archive if disposition == "exact-supported-copy" else decision
                        )}
            members.append(evidence)
            if disposition is None:
                unresolved.append(source)
        if unresolved:
            held.append({"folder": folder, "name": name, "reason": "old cast members lack individual disposition",
                         "sources": sorted(unresolved)})
            continue
        plan = plans[0]
        prepared.append({
            "folder": folder, "name": name, "personId": person["id"], "action": action,
            "beforeNames": copy.deepcopy(person.get("names")), "names": plan["names"],
            "history": plan["rename"], "members": sorted(members, key=lambda row: row["source"]),
        })
    return {"prepared": prepared, "held": held}


def cast_correction_folders(root, catalog, bindings):
    """Fixed slots requiring the stricter per-member cast correction gate."""
    root = pathlib.Path(root).resolve()
    result = set()
    for name, folder in bindings.items():
        if folder.split("/", 1)[0] not in CAST:
            continue
        people = [person for person in catalog.get("people", {}).values()
                  if person.get("folder") == folder and not person.get("mergedInto")]
        before = identity_names.snapshot(people[0], root / pathlib.PurePosixPath(folder)) if len(people) == 1 else None
        if not before or not all(isinstance(before.get(key), str) and before[key].casefold() == name.casefold()
                                 for key in ("currentName", "originalName")):
            result.add(folder)
    return result


def measurement_source_aliases(rows, measurement_hashes):
    """Original hashes sharing a prepared measurement, for leave-one-out scoring."""
    aliases = defaultdict(set)
    for row in rows:
        digest = measurement_hashes.get(row["source"])
        if digest:
            aliases[digest].add(row["sourceHash"])
    return {digest: sorted(values) for digest, values in aliases.items()}


def independent_prebinding_references(rows, incoming, measurement_hashes):
    """Select old Gallery inputs before constructing a pre-binding core."""
    by_source = {row["source"]: row for row in rows}
    if len(by_source) != len(rows):
        raise ValueError("pre-binding inventory repeats a source")
    incoming_sources = {row["source"] for row in incoming}
    if len(incoming_sources) != len(incoming) or any(
        by_source.get(row["source"]) != row for row in incoming
    ):
        raise ValueError("pre-binding incoming sources differ from the inventory")
    incoming_ids, incoming_hashes, incoming_measurements = set(), set(), set()
    for row in incoming:
        measured = measurement_hashes.get(row["source"])
        digest = row.get("sourceHash")
        if (not row.get("photoId") or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or not isinstance(measured, str) or not re.fullmatch(r"[0-9a-f]{64}", measured)):
            raise ValueError(f'{row["source"]}: pre-binding incoming measurement is incomplete')
        incoming_ids.add(row["photoId"])
        incoming_hashes.add(row["sourceHash"])
        incoming_measurements.add(measured)
    references, required = [], set()
    for row in rows:
        parts = pathlib.PurePosixPath(row["source"]).parts
        if (row["source"] in incoming_sources or len(parts) != 4
                or parts[0] not in PERSON_ROOTS or parts[2] != "gallery"):
            continue
        required.add(f"{parts[0]}/{parts[1]}")
        measured = measurement_hashes.get(row["source"])
        digest = row.get("sourceHash")
        if (not row.get("photoId") or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or not isinstance(measured, str) or not re.fullmatch(r"[0-9a-f]{64}", measured)):
            raise ValueError(f'{row["source"]}: pre-binding Gallery measurement is incomplete')
        if (row["photoId"] not in incoming_ids and row["sourceHash"] not in incoming_hashes
                and measured not in incoming_measurements):
            references.append(row)
    return references, required


def assess_prebinding_cast_slots(groups, cores, references, required_rivals, policy, *, locked=False):
    """Measure prospective slot choices without allowing any supplied photo to vote.

    The caller must supply independently inventoried, source-bound candidates
    and all qualified old Gallery cores, including non-cast rivals. This helper
    returns evidence only: it neither binds names nor authorizes publication.
    """
    from . import normal_admission

    if (not isinstance(groups, dict) or type(locked) is not bool
            or any(not isinstance(name, str) or not name or not isinstance(group, list)
                   or any(not isinstance(candidate, dict) for candidate in group)
                   for name, group in groups.items())):
        raise ValueError("pre-binding cast evidence requires named candidate groups and an explicit lock")
    shape = normal_admission._validate_red_references(cores, references)
    ids, digests, measurements, aliases = set(), set(), set(), set()
    owners = {}
    for name, candidate in ((name, candidate) for name, group in groups.items() for candidate in group):
        photo_id = candidate.get("photoId")
        digest, measurement = candidate.get("sha256"), candidate.get("measurementSha256")
        if (not isinstance(photo_id, str) or not photo_id
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or not isinstance(measurement, str) or not re.fullmatch(r"[0-9a-f]{64}", measurement)):
            raise ValueError("pre-binding candidate lacks source, ID or measurement binding")
        for key in (("id", photo_id), ("source", digest), ("measurement", measurement)):
            previous = owners.setdefault(key, name)
            if previous != name:
                raise ValueError("pre-binding content or ID is shared across asserted identities")
        ids.add(photo_id)
        digests.add(digest)
        measurements.add(measurement)
        for alias in candidate.get("measurementAliasSourceHashes", ()):
            if not isinstance(alias, str) or not re.fullmatch(r"[0-9a-f]{64}", alias):
                raise ValueError("pre-binding candidate has an invalid measurement alias")
            previous = owners.setdefault(("source", alias), name)
            if previous != name:
                raise ValueError("pre-binding content or ID is shared across asserted identities")
            aliases.add(alias)
    frozen, rows = normal_admission.refresh_references(
        cores, references, retire_ids=ids, retire_sha256=digests | aliases,
        retire_measurement_sha256=measurements,
    )
    required = set(required_rivals)
    missing = sorted(required - set(frozen))
    result, choices = {}, {}
    for name, group in sorted(groups.items()):
        evidence = []
        ordered = sorted(group, key=lambda row: (row["photoId"], row["sha256"], row["measurementSha256"]))
        parent = list(range(len(ordered)))

        def find(index):
            while parent[index] != index:
                parent[index] = parent[parent[index]]
                index = parent[index]
            return index

        first_by_key = {}
        for index, candidate in enumerate(ordered):
            keys = [("id", candidate["photoId"]), ("source", candidate["sha256"]),
                    ("measurement", candidate["measurementSha256"])]
            keys.extend(("source", alias) for alias in candidate.get("measurementAliasSourceHashes", ()))
            for key in keys:
                previous = first_by_key.setdefault(key, index)
                left, right = find(index), find(previous)
                parent[max(left, right)] = min(left, right)
        for index, candidate in enumerate(ordered):
            photo_id, digest, measured = candidate["photoId"], candidate["sha256"], candidate["measurementSha256"]
            item = {"photoId": photo_id, "sha256": digest, "measurementSha256": measured}
            if find(index) != index:
                evidence.append({**item, "status": "duplicate"})
                continue
            if missing or not any(folder.split("/", 1)[0] in CAST for folder in frozen):
                evidence.append({**item, "status": "hold", "unavailableRivals": missing})
                continue
            if (not candidate.get("qualityEligible") or candidate.get("protected")
                    or candidate.get("workflowSelected") or candidate.get("explicitReviewPlacement")
                    or candidate.get("rejectionMetadataStale")):
                evidence.append({**item, "status": "hold", "reason": "quality or protection"})
                continue
            vector = np.asarray(candidate.get("vector"), dtype=float)
            if vector.shape != shape or not np.isfinite(vector).all() or not np.isclose(np.linalg.norm(vector), 1.):
                raise ValueError(f"{photo_id}: invalid pre-binding measurement vector")
            assessed = {**candidate, "sourceFolder": "Various", "sourceBucket": "Pool",
                        "side": "Prospects", "rebaseCandidate": False, "referenceQualityEligible": False}
            route = normal_admission.cast_route(
                assessed, frozen, policy, normal_admission.context(frozen, rows, policy, locked=locked),
            )
            decision = route[1] if route else {}
            scores = {key: float(np.clip(vector @ core["vector"], -1., 1.))
                      for key, core in frozen.items()}
            ranked = sorted(scores, key=lambda folder: (-scores[folder], folder.casefold(), folder))
            folder = ranked[0] if ranked and ranked[0].split("/", 1)[0] in CAST else None
            unique = folder is not None and all(scores[folder] > scores[key] for key in ranked[1:])
            name_route = None
            if unique:
                one_core, one_reference = {folder: frozen[folder]}, {folder: rows[folder]}
                name_route = normal_admission.cast_route(
                    assessed, one_core, policy,
                    normal_admission.context(one_core, one_reference, policy, locked=locked),
                )
            name_decision = name_route[1] if name_route else {}
            if (unique and name_route and name_route[0] == "assignments"
                    and (name_decision.get("castAdmission") or {}).get("mode") == "supported-gallery"):
                evidence.append({**item, "status": "supported", "slot": folder,
                                 "decision": decision, "nameSelectionEvidence": name_decision, "scores": scores})
            else:
                evidence.append({**item, "status": "hold", "decision": decision, "scores": scores})
        supported = {row["slot"] for row in evidence if row["status"] == "supported"}
        if len(supported) == 1:
            slot = next(iter(supported))
            if sum(row.get("slot") == slot for row in evidence) >= 2:
                choices[name] = slot
        result[name] = {"candidates": evidence, "unavailableRivals": missing}
    # Distinct asserted people cannot both silently claim a single slot.
    counts = defaultdict(int)
    for slot in choices.values():
        counts[slot] += 1
    choices = {name: slot for name, slot in choices.items() if counts[slot] == 1}
    return {"choices": choices, "evidence": result}


def assess_independent_prebinding(root, api, rows, incoming, photos, measurement_hashes,
                                  catalog, decision_catalog, cfg, settings, policy, *, mean, names, locked=False):
    """Build old-only cores, then assess named inputs without committing a binding."""
    from . import normal_admission, normal_import, normal_rebase, normal_transaction, reconciliation

    root = pathlib.Path(root).resolve()
    old, required = independent_prebinding_references(rows, incoming, measurement_hashes)
    required.update(
        person["folder"] for person in catalog.get("people", {}).values()
        if not person.get("mergedInto") and person.get("folder", "").split("/", 1)[0] in CAST
    )
    selected = {name.casefold() for name in names}
    if len(selected) != len(names):
        raise ValueError("pre-binding selected names are ambiguous")
    named_rows = defaultdict(list)
    for row in incoming:
        parts = pathlib.PurePosixPath(row["source"]).parts
        if len(parts) != 4 or parts[0] != "Various" or parts[2] not in ("gallery", "review"):
            raise ValueError(f'{row["source"]}: invalid pre-binding named source')
        if parts[1].casefold() in selected:
            named_rows[parts[1]].append(row)
    if {name.casefold() for name in named_rows} != selected:
        raise ValueError("pre-binding selected names differ from the incoming inventory")
    used = old + [row for group in named_rows.values() for row in group]
    for row in used:
        source = row["source"]
        if source not in photos or metadata.content_sha256(normal_transaction.safe(root, source)) != row["sourceHash"]:
            raise ValueError(f"{source}: pre-binding photo or source content changed")
    old_space = api.Space([photos[row["source"]] for row in old], settings, mean=mean)
    api.Space([photos[row["source"]] for group in named_rows.values() for row in group], settings, mean=mean)
    workflow_ids = normal_import._workflow_ids(cfg, metadata)
    cores, locked_ids, _diagnostics = reconciliation.frozen_identity_cores(
        old_space, decision_catalog, photo_id_fn=metadata.photo_id_from_name,
        content_sha256_fn=metadata.content_sha256, policy=policy, require_single_face=True,
        workflow_ids=workflow_ids,
        measurement_sha256_fn=lambda path: measurement_hashes[path.relative_to(root).as_posix()],
    )
    references = normal_admission.reference_rows(old_space, cores, decision_catalog)
    old_measurements = {row["photoId"]: measurement_hashes[row["source"]] for row in old}
    for group in references.values():
        for reference in group:
            reference["measurementSha256"] = old_measurements[reference["photoId"]]
    aliases = measurement_source_aliases(rows, measurement_hashes)
    protected = {person["folder"] for person in decision_catalog.get("people", {}).values()
                 if person.get("protected")}
    explicit = normal_rebase._explicit_review_placements(catalog)
    candidates = {}
    for name, group in named_rows.items():
        candidates[name] = []
        for row in group:
            candidate = recovery_candidate(
                row, photos[row["source"]], catalog, decision_catalog, settings, locked_ids,
                workflow_ids, protected, explicit,
            )
            if row["bucket"] != "gallery":
                candidate["qualityEligible"] = False
            candidate["measurementSha256"] = measurement_hashes[row["source"]]
            candidate["measurementAliasSourceHashes"] = aliases[candidate["measurementSha256"]]
            candidates[name].append(candidate)
    return assess_prebinding_cast_slots(candidates, cores, references, required, policy, locked=locked)


def require_no_unresolved_cast_conflict(root, catalog, bindings, rows, incoming, photos,
                                        measurement_hashes, cores, references, settings, policy, *, choices=()):
    """Hold new people when independent old-cast evidence is plausible or unavailable.

    The existing yellow-band boundary is a review signal, not permission to
    identify a person or to merge anyone. No incoming content may vote for the
    old cast core used here, including prepared aliases.
    """
    root = pathlib.Path(root).resolve()
    existing = {person.get("folder") for person in catalog.get("people", {}).values()
                if not person.get("mergedInto")}
    acknowledged = {name.casefold() for name, value in dict(choices).items() if value == "NEW"}
    new_targets = {
        folder for name, folder in bindings.items()
        if name.casefold() not in acknowledged
        if folder.split("/", 1)[0] not in CAST and folder not in existing
        and not (root / pathlib.PurePosixPath(folder)).exists()
    }
    if not new_targets:
        return
    cast = {folder for folder in existing if isinstance(folder, str) and folder.split("/", 1)[0] in CAST}
    for row in rows:
        parts = pathlib.PurePosixPath(row["source"]).parts
        if not row.get("trustedSource") and len(parts) == 4 and parts[0] in CAST and parts[2] in ("gallery", "review"):
            cast.add("/".join(parts[:2]))
    if not cast:
        return
    by_id = {row["photoId"]: row for row in rows if not row.get("trustedSource") and row.get("photoId")}
    threshold = policy["scoreBands"]["yellow"]["minimum"]
    for candidate in incoming:
        if candidate["owner"] not in new_targets:
            continue
        photo = photos.get(candidate["source"])
        if (photo is None or not photo.usable(settings["minFace"]) or photo.faces != 1
                or getattr(photo, "f2", 0.) > settings["multiFace"] or photo.vec is None):
            raise ValueError(f'{candidate["source"]}: cast conflict cannot be excluded without eligible measurement; '
                             "explicit cast resolution required (choose a slot or NAME=NEW)")
        vector = np.asarray(photo.vec, dtype=float)
        if not np.isfinite(vector).all() or not np.isclose(np.linalg.norm(vector), 1.):
            raise ValueError(f'{candidate["source"]}: invalid cast conflict measurement')
        digest = measurement_hashes[candidate["source"]]
        plausible, unavailable = [], []
        for folder in sorted(cast):
            independent = []
            seen_sources, seen_measurements = set(), set()
            for ref in references.get(folder, ()):
                source_row = by_id.get(ref["photoId"])
                measured = measurement_hashes.get(source_row["source"]) if source_row else None
                if (not source_row or source_row["sourceHash"] != ref["sha256"]
                        or ref["photoId"] == candidate["photoId"] or ref["sha256"] == candidate["sourceHash"]
                        or not measured or measured == digest or not ref.get("qualityEligible")
                        or ref["sha256"] in seen_sources or measured in seen_measurements):
                    continue
                seen_sources.add(ref["sha256"])
                seen_measurements.add(measured)
                independent.append(np.asarray(ref["vector"], dtype=float))
            if folder not in cores or len(independent) < policy["castAdmission"]["minimumIndependentReferences"]:
                unavailable.append(folder)
                continue
            average = np.mean(independent, axis=0)
            norm = np.linalg.norm(average)
            if not np.isfinite(norm) or not norm:
                unavailable.append(folder)
                continue
            score = float(np.clip(vector @ (average / norm), -1., 1.))
            if score >= threshold:
                plausible.append(f"{folder} ({score:.3f})")
        if plausible or unavailable:
            detail = []
            if plausible:
                detail.append("plausible cast: " + ", ".join(plausible))
            if unavailable:
                detail.append("missing independent cast references: " + ", ".join(unavailable))
            raise ValueError(f'{candidate["source"]}: ' + "; ".join(detail)
                             + "; explicit cast resolution required before creating a new identity "
                             "(choose a slot or NAME=NEW)")


def cast_correction_history_paths(correction):
    state = correction["history"]
    folder = pathlib.PurePosixPath(correction["folder"])
    old = (folder / state["oldHistoryPath"]).as_posix() if state["oldHistoryPath"] else None
    return old, (folder / state["newHistoryPath"]).as_posix()


def require_publishable_cast_corrections(evidence):
    if not isinstance(evidence, dict) or not isinstance(evidence.get("prepared"), list) \
            or not isinstance(evidence.get("held"), list):
        raise ValueError("cast correction evidence is missing or malformed")
    if evidence["held"]:
        raise ValueError("cast name correction is held: " + "; ".join(
            f'{row["folder"]}: {row["reason"]}' for row in evidence["held"]
        ))


def require_cast_correction_coverage(root, catalog, bindings, corrections):
    """Prevent a staging caller from dropping a required cast correction."""
    supplied = [(row["name"], row["folder"]) for row in corrections]
    if len(supplied) != len(set(supplied)):
        raise ValueError("cast corrections contain duplicate bindings")
    required = []
    for name, folder in bindings.items():
        if folder.split("/", 1)[0] not in CAST:
            continue
        people = [person for person in catalog.get("people", {}).values()
                  if person.get("folder") == folder and not person.get("mergedInto")]
        if len(people) != 1:
            raise ValueError(f"{folder}: trusted cast staging requires one existing person record")
        before = identity_names.snapshot(people[0], pathlib.Path(root) / pathlib.PurePosixPath(folder)) or {}
        if not all(isinstance(before.get(key), str) and before[key].casefold() == name.casefold()
                   for key in ("currentName", "originalName")):
            required.append((name, folder))
    if set(required) != set(supplied):
        raise ValueError("cast corrections do not cover the trusted fixed-slot name changes")


def stage_cast_corrections(root, stage, catalog, cfg, corrections):
    """Stage validated history and corrected names inside the normal journal."""
    from .normal_transaction import safe

    removed, exclusive = {}, []
    for correction in corrections:
        person = catalog["people"].get(correction["personId"])
        if (not person or person.get("mergedInto") or person["folder"] != correction["folder"]
                or person.get("names") != correction["beforeNames"]
                or bool(person.get("protected", False)) != correction["action"]["expectedProtected"]):
            raise ValueError(f'{correction["folder"]}: cast person changed since preview')
        errors, plans = person_rename.validate({"actions": [correction["action"]]}, root, catalog, cfg)
        if (errors or len(plans) != 1 or plans[0]["names"] != correction["names"]
                or plans[0]["rename"] != correction["history"]
                or plans[0]["source"] != plans[0]["destination"]):
            raise ValueError(f'{correction["folder"]}: cast correction changed since preview: {"; ".join(errors)}')
        state = correction["history"]
        old, new = cast_correction_history_paths(correction)
        if old:
            expected = base64.b64decode(state["oldHistoryBase64"], validate=True)
            if safe(root, old).read_bytes() != expected:
                raise ValueError(f"{old}: cast history changed since preview")
            removed[old] = metadata.content_sha256(safe(root, old))
        if new != old:
            if safe(root, new).exists() or safe(root, new).is_symlink():
                raise ValueError(f"{new}: cast history destination appeared")
            exclusive.append(new)
        target = safe(stage, new)
        if target.exists() or target.is_symlink():
            raise ValueError(f"{new}: cast history collides with staged output")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(base64.b64decode(state["newHistoryBase64"], validate=True))
        person["names"] = copy.deepcopy(correction["names"])
    metadata.validate_catalog(catalog)
    return removed, exclusive


def mark(root, plans, *, now=None):
    """Mark seed destinations ``{"source": "Various/<Name>", "destination": "<Category>/<Name>"}``."""
    stamp = (now or datetime.datetime.now().astimezone()).isoformat(timespec="seconds")
    catalog = metadata.load_catalog(metadata.path_for_root(root))
    by_folder = {person["folder"]: person for person in catalog["people"].values() if not person.get("mergedInto")}
    marked = []
    for plan in plans:
        folder = plan["destination"]
        if folder.split("/", 1)[0] in CAST:
            continue
        person = by_folder.get(folder)
        if person is None:
            name = pathlib.PurePosixPath(folder).name
            person = {
                "id": metadata.new_person_id(), "displayName": name, "folder": folder,
                "folderHistory": [], "identityAnchors": [], "protected": False,
                "names": {"originalName": name, "currentName": name, "originalSource": "catalogue-registration"},
            }
            catalog["people"][person["id"]] = person
            by_folder[folder] = person
        person.setdefault("namedIntake", {"recordedAt": stamp, "sourceFolder": plan["source"]})
        marked.append(folder)
    path = catalogue_path(root)
    if marked:
        metadata.save_catalog(catalog, path)
    return path, marked


def named_folders(catalog, release_categories=()):
    """Current folders of named people, minus categories whose release was forced."""
    return {
        person["folder"] for person in catalog.get("people", {}).values()
        if person.get("namedIntake") and not person.get("mergedInto")
        and person["folder"].split("/", 1)[0] not in set(release_categories)
    }


def recovery_candidate(row, photo, catalog, decision_catalog, settings, locked_ids,
                       workflow_ids, protected_folders, explicit_reviews):
    """Build the same protected, source-bound candidate for intake and rebase."""
    from . import rejections

    photo_id = row["photoId"]
    record = decision_catalog.get("photos", {}).get(photo_id, {})
    return {
        "photoId": photo_id, "sourceFolder": row["owner"], "sourceBucket": row["bucket"].title(),
        "side": "Prospects", "vector": photo.vec, "sha256": row["sourceHash"],
        "protected": bool(photo_id in locked_ids or record.get("protected")),
        "workflowSelected": photo_id in workflow_ids,
        "identityProtected": row["owner"] in protected_folders or row["group"] in CAST,
        "explicitReviewPlacement": (
            (photo_id, row["source"]) in explicit_reviews
            or metadata.manual_waiting_review(catalog, photo_id, row["source"])
        ),
        "qualityEligible": bool(photo.usable(settings["minFace"]) and photo.faces == 1
                                and getattr(photo, "f2", 0.) <= settings["multiFace"]),
        **rejections.photo_state(catalog, photo),
    }


def plan_selected_recovery(api, candidates, cores, references, settings, policy, selected_folders, names_taken,
                           *, locked=False):
    """Assess existing members independently; return only selected-identity proposals."""
    from . import normal_admission

    selected = set(selected_folders)
    if not selected or not selected <= set(cores):
        raise ValueError("selected named recovery requires a qualified core for each selected identity")
    normal_admission._validate_red_references(cores, references)
    ids = [row.get("photoId") for row in candidates]
    if any(not photo_id for photo_id in ids) or len(ids) != len(set(ids)):
        raise ValueError("selected named recovery candidates require unique stable photo IDs")
    proposals, retained = [], []
    for candidate in sorted(candidates, key=lambda row: row["photoId"]):
        source = candidate.get("sourceFolder", "")
        bucket = candidate.get("sourceBucket")
        parts = source.split("/")
        person_source = len(parts) == 2 and parts[0] in PERSON_ROOTS and bool(parts[1])
        pool_review = source == "Various" and bucket == "Review"
        if not (person_source and bucket in ("Gallery", "Review") or pool_review):
            raise ValueError(f"{candidate['photoId']}: candidate is not an existing person Gallery or Review photo")
        digest = candidate.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"{candidate['photoId']}: candidate lacks a valid content binding")
        frozen, rows = normal_admission.refresh_references(
            cores, references, retire_ids=[candidate["photoId"]],
            retire_sha256=[candidate["sha256"], *candidate.get("measurementAliasSourceHashes", ())],
            retire_measurement_sha256=[candidate["measurementSha256"]]
            if candidate.get("measurementSha256") else (),
        )
        lost = set(cores) - set(frozen)
        if lost:
            retained.append({
                "photoId": candidate["photoId"], "sourceFolder": source, "sourceBucket": bucket,
                "preserveStaged": True, "unavailableRivals": sorted(lost),
                "reason": "candidate-independent reference is unavailable; current placement retained",
            })
            continue
        cast_correction = candidate.get("castCorrectionAssessment") is True
        if cast_correction and (
            candidate.get("protected") or candidate.get("workflowSelected")
            or candidate.get("explicitReviewPlacement")
        ):
            retained.append({
                "photoId": candidate["photoId"], "sourceFolder": source, "sourceBucket": bucket,
                "preserveStaged": True, "reason": "protected cast member requires explicit resolution",
            })
            continue
        assessed = {
            **candidate, "sourceBucket": "Pool", "rebaseCandidate": False,
            "referenceQualityEligible": False,
        }
        if cast_correction:
            # Scoring from the pool does not authorize removal from protected
            # Gallery; only individually supported retention or an eligible
            # Review-to-rival move may be proposed below.
            assessed.update(sourceFolder="Various", identityProtected=False)
        report = normal_admission.two_round_plan(
            api, [assessed], frozen, rows, settings, policy, names_taken,
            named_folders=selected, locked=locked,
        )
        decisions = report["assignments"] + report["held"]
        if len(decisions) != 1 or decisions[0]["photoId"] != candidate["photoId"]:
            raise ValueError(f"{candidate['photoId']}: matching did not produce exactly one decision")
        decision = {**decisions[0], "sourceFolder": source, "sourceBucket": bucket, "referenceEligible": False}
        target = decision.get("destination")
        if not target and decision.get("reviewDestination"):
            target = decision["reviewDestination"].rsplit("/", 1)[0]
        if cast_correction and target == source and not decision.get("reviewDestination"):
            vector = np.asarray(candidate.get("vector"), dtype=float)
            valid = (
                source in frozen and candidate.get("qualityEligible")
                and vector.shape == frozen[source]["vector"].shape
                and np.isfinite(vector).all() and np.isclose(np.linalg.norm(vector), 1.)
            )
            scores = ({folder: float(np.clip(vector @ core["vector"], -1., 1.))
                       for folder, core in frozen.items()} if valid else {})
            margin = policy["categoryPolicies"][source.split("/", 1)[0]]["photoRouteMargin"]
            if (not valid or (decision.get("castAdmission") or {}).get("mode") != "supported-gallery"
                    or any(scores[source] < score + margin for folder, score in scores.items() if folder != source)):
                retained.append({
                    "photoId": candidate["photoId"], "sourceFolder": source, "sourceBucket": bucket,
                    "preserveStaged": True, "reason": "old cast member has an unresolved rival or quality hold",
                    "castCorrectionScores": scores,
                })
                continue
            decision["castCorrectionScores"] = scores
        cast_review_rival = False
        if (cast_correction and bucket == "Review" and decision.get("normalAdmission") is True
                and target in frozen and target != source and not decision.get("reviewDestination")
                and candidate.get("qualityEligible")):
            vector = np.asarray(candidate.get("vector"), dtype=float)
            if (vector.shape == frozen[target]["vector"].shape and np.isfinite(vector).all()
                    and np.isclose(np.linalg.norm(vector), 1.)):
                scores = {folder: float(np.clip(vector @ core["vector"], -1., 1.))
                          for folder, core in frozen.items()}
                margin = policy["categoryPolicies"][target.split("/", 1)[0]]["photoRouteMargin"]
                cast_review_rival = (
                    source in scores
                    and scores[target] >= scores[source] + policy["photoRouting"]["minimumOwnCoreLead"]
                    and all(scores[target] >= score + margin for folder, score in scores.items()
                            if folder != target)
                )
        # A second selected identity must not bypass the stricter old-cast
        # disposition gate (including Gallery protection and all rivals).
        if (cast_review_rival if cast_correction else target in selected and target != source):
            proposals.append(decision)
        else:
            retained.append({
                **decision, "preserveStaged": True,
                "reason": "outside selected named recovery scope; " + decision["reason"],
            })
    return {"proposals": proposals, "retained": retained}


def _rival_bound_basis(rows):
    matrix = np.column_stack([row["vector"] for row in rows])
    subset_cores = None
    if len(rows) <= 6:
        subset_cores = []
        for size in range(1, len(rows) + 1):
            for subset in itertools.combinations(rows, size):
                mean = np.mean([row["vector"] for row in subset], axis=0)
                length = float(np.linalg.norm(mean))
                if length < 1e-6:
                    subset_cores = None
                    break
                subset_cores.append(mean / length)
            if subset_cores is None:
                break
        if subset_cores is not None:
            subset_cores = np.stack(subset_cores)
    gram = matrix.T @ matrix
    pairwise = gram[np.triu_indices(len(rows), 1)]
    minimum_pair = float(np.min(pairwise)) - 1e-10 if len(pairwise) else 1.
    norms = np.diag(gram)
    center = matrix.sum(axis=1)
    length = float(np.linalg.norm(center))
    separation = float(np.min(matrix.T @ (center / length))) - 1e-10 if length else -1.
    return (
        matrix, np.linalg.qr(matrix, mode="reduced")[0], minimum_pair,
        float(np.min(norms)) - 1e-10, float(np.max(norms)) + 1e-10,
        gram, separation, subset_cores,
    )


def _rival_score_bound(vector, evidence):
    matrix, basis, minimum_pair, minimum_norm_sq, maximum_norm_sq, gram, separation, subset_cores = evidence
    if subset_cores is not None:
        return min(1., float(np.max(subset_cores @ vector)) + 1e-10)
    bound = min(1., float(np.linalg.norm(basis.T @ vector)) + 1e-10)
    if minimum_pair > 0. and minimum_norm_sq > 0.:
        # Cores are normalized means of a subset, not arbitrary span
        # vectors. Pairwise agreement bounds the mean's norm below.
        maximum = float(np.max(matrix.T @ vector)) + 1e-10
        denominator = np.sqrt(min(
            minimum_norm_sq,
            (minimum_norm_sq + (matrix.shape[1] - 1) * minimum_pair) / matrix.shape[1],
        ))
        cone_bound = maximum / (np.sqrt(maximum_norm_sq) if maximum <= 0. else denominator)
        bound = min(bound, max(-1., min(1., cone_bound + 1e-10)))
    if separation > 0.:
        # Any vector p gives a certified cone bound: the residual's largest
        # generator dot product, divided by the common-hemisphere separation,
        # bounds its contribution for every nonnegative combination.
        target = matrix.T @ vector
        step = 1. / float(np.max(np.sum(np.abs(gram), axis=1)))
        weights = np.zeros(matrix.shape[1])
        for _ in range(96):
            updated = np.maximum(0., weights + step * (target - gram @ weights))
            if np.max(np.abs(updated - weights)) < 1e-10:
                weights = updated
                break
            weights = updated
        residual = target - gram @ weights
        certificate = float(np.linalg.norm(matrix @ weights)) + max(0., float(np.max(residual)) + 1e-10) / separation
        bound = min(bound, min(1., certificate + 1e-10))
    return bound


def _preview_seed_qualifications(api, candidates, seed_groups, cores, references, settings, policy,
                                 names_taken, *, locked):
    """Assess candidate seeds conditionally, without granting publication or votes."""
    from . import normal_admission, protection
    from .scoring import nz

    by_id = {row["photoId"]: row for row in candidates}
    shape = normal_admission._validate_red_references(cores, references)
    for row in candidates:
        if not normal_admission.reference_quality(row):
            continue
        vector = np.asarray(row.get("vector"), dtype=float)
        if (vector.ndim != 1 or not np.isfinite(vector).all()
                or not np.isclose(np.linalg.norm(vector), 1.) or shape is not None and vector.shape != shape):
            raise ValueError(f'{row["photoId"]}: seed qualification has an invalid reference vector')
        shape = vector.shape
    results = {}
    for folder, groups in sorted(seed_groups.items()):
        qualified, held = [], []
        for group in groups:
            ids = group["corePhotoIds"]
            members = [by_id[photo_id] for photo_id in ids]
            reason = None
            failure = None
            if folder in cores:
                reason = "asserted folder already has an external reference"
            elif any(row.get("protected") or row.get("workflowSelected")
                     or row.get("identityProtected") or row.get("explicitReviewPlacement")
                     or row.get("rejectionMetadataStale") or row.get("rejectedPersonIds")
                     for row in members):
                reason = "seed contains protected or rejected-identity evidence"
            elif len(protection._independent(members, policy)) != len(members):
                reason = "seed lacks independent reference observations"
            if reason:
                held.append({"clusterId": group["clusterId"], "reason": reason})
                continue
            competitor_rows = defaultdict(list)
            for other in candidates:
                if other["photoId"] in ids or not normal_admission.reference_quality(other):
                    continue
                competitor_rows[other["sourceFolder"]].append(other)
            competitor_bases = {
                rival: _rival_bound_basis(rows) for rival, rows in sorted(competitor_rows.items())
            }
            scores = {}
            for member in members:
                independent = [row for row in members if row["photoId"] != member["photoId"]]
                home = nz(np.mean([row["vector"] for row in independent], axis=0))
                if not np.linalg.norm(home):
                    reason = "seed has no candidate-independent home reference"
                    break
                frozen = {
                    **cores, folder: {
                        "vector": home, "side": member["side"], "category": folder.split("/", 1)[0],
                        "corePhotoIds": [row["photoId"] for row in independent],
                        "personIds": [], "identityProtected": False, "mode": "diagnostic",
                    },
                }
                frozen_rows = {**references, folder: independent}
                assessed = {
                    **member, "sourceFolder": "Various", "sourceBucket": "Pool",
                    "rebaseCandidate": False, "referenceQualityEligible": False,
                }
                report = normal_admission.two_round_plan(
                    api, [assessed], frozen, frozen_rows, settings, policy, names_taken,
                    named_folders={folder}, locked=locked, lower_category_routing=False,
                )
                outcomes = report["assignments"] + report["held"]
                if len(outcomes) != 1 or outcomes[0]["photoId"] != member["photoId"]:
                    raise ValueError(f'{member["photoId"]}: seed qualification lacks one decision')
                score = float(np.clip(member["vector"] @ home, -1., 1.))
                margin = max(
                    policy["categoryPolicies"][folder.split("/", 1)[0]]["photoRouteMargin"],
                    policy["photoRouting"]["minimumMargin"], policy["photoRouting"]["minimumOwnCoreLead"],
                )
                bounds = {
                    rival: _rival_score_bound(member["vector"], basis)
                    for rival, basis in competitor_bases.items()
                }
                if (outcomes[0].get("destination") != folder or outcomes[0].get("reviewDestination")
                        or any(score < bound + margin for bound in bounds.values())):
                    reason = "seed member does not independently beat every possible rival"
                    failure = {
                        "photoId": member["photoId"], "ownScore": score,
                        "decision": outcomes[0],
                        "rivalBounds": bounds, "requiredMargin": margin,
                    }
                    break
                scores[member["photoId"]] = {"ownScore": score, "rivalBounds": bounds}
            if reason:
                held.append({
                    "clusterId": group["clusterId"], "reason": reason,
                    **({"failure": failure} if failure else {}),
                })
            else:
                qualified.append({"clusterId": group["clusterId"], "corePhotoIds": ids, "evidence": scores})
        results[folder] = {
            "qualified": qualified, "held": held,
            "uniqueCandidateClusterId": qualified[0]["clusterId"] if len(qualified) == 1 and not held else None,
        }
    return results


def qualify_joint_groups(api, candidates, groups, cores, references, settings, policy, names_taken, *,
                         locked=False, unavailable_cores=None, unavailable_references=None):
    """Assess fixed proposed groups together; this evidence does not authorize publication."""
    from . import normal_admission, protection
    from .scoring import nz

    shape = normal_admission._validate_red_references(cores, references)
    unavailable_cores = {} if unavailable_cores is None else unavailable_cores
    unavailable_references = {} if unavailable_references is None else unavailable_references
    unavailable_shape = normal_admission._validate_red_references(unavailable_cores, unavailable_references)
    if {folder.casefold() for folder in cores} & {folder.casefold() for folder in unavailable_cores}:
        raise ValueError("unavailable rival cores overlap frozen references")
    if shape is not None and unavailable_shape is not None and shape != unavailable_shape:
        raise ValueError("unavailable rivals have inconsistent vector dimensions")
    if shape is None:
        shape = unavailable_shape
    by_id = {row["photoId"]: row for row in candidates}
    if len(by_id) != len(candidates) or any(not photo_id for photo_id in by_id):
        raise ValueError("joint group qualification requires unique candidate IDs")
    for row in candidates:
        for field in ("sha256", "measurementSha256"):
            digest = row.get(field)
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f'{row["photoId"]}: joint group qualification lacks a valid {field}')
        if row.get("qualityEligible"):
            vector = np.asarray(row.get("vector"), dtype=float)
            if (vector.ndim != 1 or not np.isfinite(vector).all()
                    or not np.isclose(np.linalg.norm(vector), 1.) or shape is not None and vector.shape != shape):
                raise ValueError(f'{row["photoId"]}: joint group qualification has an invalid vector')
            shape = vector.shape

    seen = set()
    destinations = {folder.casefold() for folder in (*cores, *unavailable_cores)}
    group_ids = set()
    members_by_group, invalid = {}, {}
    hashes = defaultdict(set)
    measurements = defaultdict(set)
    reference_ids = {row["photoId"] for rows in references.values() for row in rows}
    reference_hashes = {row["sha256"] for rows in references.values() for row in rows}
    reference_measurements = {
        row["measurementSha256"] for rows in references.values() for row in rows
        if row.get("measurementSha256")
    }
    for group in groups:
        group_id, destination = group["clusterId"], group["destination"]
        ids, core_ids = group["photoIds"], group["corePhotoIds"]
        parts = destination.split("/") if isinstance(destination, str) else []
        if (not isinstance(group_id, str) or not group_id or group_id in group_ids
                or len(parts) != 2 or parts[0] not in FORCEABLE or parts[1] in ("", ".", "..")
                or "\\" in destination or ":" in destination or destination.casefold() in destinations
                or not ids or len(ids) != len(set(ids)) or seen.intersection(ids)
                or not core_ids or len(core_ids) != len(set(core_ids)) or not set(core_ids) <= set(ids)
                or not set(ids) <= set(by_id)):
            raise ValueError("joint group qualification has ambiguous groups or destinations")
        group_ids.add(group_id)
        destinations.add(destination.casefold())
        seen.update(ids)
        members = [by_id[photo_id] for photo_id in ids]
        voters = [by_id[photo_id] for photo_id in core_ids]
        members_by_group[group_id] = (members, voters)
        for row in voters:
            hashes[row["sha256"]].add(group_id)
            measurements[row["measurementSha256"]].add(group_id)
        if any(row.get("protected") or row.get("workflowSelected") or row.get("identityProtected")
               or row.get("explicitReviewPlacement") or row.get("rejectionMetadataStale")
               or row.get("rejectedPersonIds") for row in members):
            invalid[group_id] = "protected or rejected-identity evidence requires separate assessment"
        elif any(not normal_admission.reference_quality(row) for row in voters):
            invalid[group_id] = "group contains an ineligible reference"
        elif any(row["photoId"] in reference_ids or row["sha256"] in reference_hashes
                 or row["measurementSha256"] in reference_measurements for row in members):
            invalid[group_id] = "group overlaps an existing reference"
        elif (len({row["sha256"] for row in voters}) != len(voters)
              or len({row["measurementSha256"] for row in voters}) != len(voters)
              or len(protection._independent(voters, policy)) != len(voters)):
            invalid[group_id] = "group lacks independent reference observations"
        elif len({row["side"] for row in members}) != 1:
            invalid[group_id] = "group crosses likeness domains"
    for owners in list(hashes.values()) + list(measurements.values()):
        if len(owners) > 1:
            for group_id in owners:
                invalid[group_id] = "group lacks independent reference observations"

    proposed_cores, proposed_rows = {}, {}
    for group in groups:
        group_id, destination = group["clusterId"], group["destination"]
        if group_id in invalid:
            continue
        _members, voters = members_by_group[group_id]
        vector = nz(np.mean([row["vector"] for row in voters], axis=0))
        if not np.linalg.norm(vector):
            invalid[group_id] = "group has no usable reference core"
            continue
        proposed_cores[destination] = {
            "vector": vector, "side": voters[0]["side"], "category": destination.split("/", 1)[0],
            "corePhotoIds": [row["photoId"] for row in voters],
            "personIds": [], "identityProtected": False, "mode": "joint-proposal",
        }
        proposed_rows[destination] = voters
    all_cores = {**cores, **proposed_cores}
    all_rows = {**references, **proposed_rows}
    normal_admission._validate_red_references(all_cores, all_rows)
    qualified, held = [], []
    for group in groups:
        group_id, destination = group["clusterId"], group["destination"]
        members, voters = members_by_group[group_id]
        reason = invalid.get(group_id)
        evidence = {}
        failed_photo_id = None
        if reason is None:
            member_ids = {row["photoId"] for row in members}
            member_hashes = {row["sha256"] for row in members}
            member_measurements = {row["measurementSha256"] for row in members}
            rival_bases = {}
            for folder, core in unavailable_cores.items():
                if core["side"] != members[0]["side"]:
                    continue
                if folder.split("/", 1)[0] in CAST or not core.get("trustedSourceHashes"):
                    reason = "unavailable protected or external rival requires separate assessment"
                    break
                independent_rivals = [
                    row for row in unavailable_references[folder]
                    if row["photoId"] not in member_ids and row["sha256"] not in member_hashes
                    and row.get("measurementSha256") not in member_measurements
                ]
                if independent_rivals:
                    rival_bases[folder] = _rival_bound_basis(independent_rivals)
        if reason is None:
            for member in sorted(members, key=lambda row: row["photoId"]):
                independent, independent_rows = normal_admission.refresh_references(
                    all_cores, all_rows, retire_ids=[member["photoId"]], retire_sha256=[member["sha256"]],
                    retire_measurement_sha256=[member["measurementSha256"]],
                )
                missing = set(all_cores) - set(independent)
                single = len(members) == 1 and missing == {destination}
                if missing and not single:
                    reason = "candidate-independent group or rival reference is unavailable"
                    failed_photo_id = member["photoId"]
                    break
                assessed = {
                    **member, "sourceFolder": "Various", "sourceBucket": "Pool",
                    "rebaseCandidate": False, "referenceQualityEligible": False,
                }
                # The single-photo rule requires a voting-quality candidate to
                # found a Potential, but never recruits it into existing cores.
                if single:
                    assessed["referenceQualityEligible"] = True
                report = normal_admission.two_round_plan(
                    api, [assessed], independent, independent_rows, settings, policy, names_taken,
                    named_folders=set(independent), locked=locked, allow_reference_growth=False,
                    lower_category_routing=False,
                )
                outcomes = report["assignments"] + report["held"]
                if len(outcomes) != 1 or outcomes[0]["photoId"] != member["photoId"]:
                    raise ValueError(f'{member["photoId"]}: joint group assessment lacks one decision')
                decision = outcomes[0]
                matched = (decision.get("singlePhoto") and decision.get("destinationType") == "provisional"
                           if single else decision.get("destination") == destination)
                bounds = {
                    folder: _rival_score_bound(member["vector"], basis)
                    for folder, basis in rival_bases.items()
                }
                if single:
                    beats_bounds = all(bound < policy["scoreBands"]["yellow"]["minimum"] for bound in bounds.values())
                else:
                    score = float(np.clip(member["vector"] @ independent[destination]["vector"], -1., 1.))
                    margin = max(
                        policy["categoryPolicies"][destination.split("/", 1)[0]]["photoRouteMargin"],
                        policy["photoRouting"]["minimumMargin"], policy["photoRouting"]["minimumOwnCoreLead"],
                    )
                    beats_bounds = all(score >= bound + margin for bound in bounds.values())
                if not matched or decision.get("reviewDestination") or not beats_bounds:
                    reason = "group member does not independently qualify against all proposed rivals"
                    failed_photo_id = member["photoId"]
                    evidence[member["photoId"]] = {"decision": decision, "unavailableRivalScoreBounds": bounds}
                    break
                evidence[member["photoId"]] = {
                    "destination": destination,
                    "supportPhotoIds": [] if single else [
                        row["photoId"] for row in independent_rows[destination]
                    ],
                    "decision": decision, "unavailableRivalScoreBounds": bounds,
                }
        record = {"clusterId": group_id, "destination": destination, "members": evidence}
        if reason:
            held.append({
                **record, "reason": reason,
                **({"failedPhotoId": failed_photo_id} if failed_photo_id else {}),
            })
        else:
            qualified.append(record)
    return {
        "qualified": qualified, "held": held, "unclusteredPhotoIds": sorted(set(by_id) - seen),
        "readOnly": True,
        "limitations": (
            "Fixed-group evidence only; unclustered and invalid groups remain held, "
            "and source-name continuity and publication require separate assessment."
        ),
    }


def preview_trusted_joint_groups(api, candidates, cores, references, settings, policy, names_taken, *,
                                 locked=False, allow_reference_growth=True,
                                 unavailable_cores=None, unavailable_references=None):
    """Describe ordinary pooled grouping without granting names or publication authority."""
    from . import normal_admission

    by_id = {row["photoId"]: row for row in candidates}
    if len(by_id) != len(candidates) or any(not photo_id for photo_id in by_id):
        raise ValueError("joint trusted diagnostic requires unique stable photo IDs")
    hashes = {}
    for row in candidates:
        for field in ("sha256", "measurementSha256"):
            digest = row.get(field)
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f'{row["photoId"]}: joint trusted diagnostic lacks a valid {field}')
            hashes.setdefault((field, digest), []).append(row["photoId"])
    aliases = {photo_id for ids in hashes.values() if len(ids) > 1 for photo_id in ids}
    reference_ids = {row["photoId"] for rows in references.values() for row in rows}
    reference_hashes = {row["sha256"] for rows in references.values() for row in rows}
    reference_measurements = {
        row["measurementSha256"] for rows in references.values() for row in rows
        if row.get("measurementSha256")
    }
    overlaps = {
        row["photoId"] for row in candidates
        if row["photoId"] in reference_ids or row["sha256"] in reference_hashes
        or row["measurementSha256"] in reference_measurements
    }
    guarded = {
        row["photoId"] for row in candidates
        if row["sourceFolder"].split("/", 1)[0] in CAST or row.get("rejectedPersonIds")
    }
    pooled = [
        {**row, "sourceFolder": "Various", "sourceBucket": "Pool",
         "rebaseCandidate": False, "redRelease": False}
        for row in sorted(candidates, key=lambda row: row["photoId"])
        if row["photoId"] not in aliases | overlaps | guarded
    ]
    report = normal_admission.two_round_plan(
        api, pooled, cores, references, settings, policy, names_taken, locked=locked,
        allow_reference_growth=allow_reference_growth,
    )
    report["held"].extend({
        "photoId": photo_id, "sourceFolder": "Various", "sourceBucket": "Pool",
        "preserveStaged": True, "referenceEligible": False,
        "reason": (
            "shared source or measurement bytes require a bound duplicate disposition"
            if photo_id in aliases else
            "candidate overlaps an existing reference; independent evidence required"
            if photo_id in overlaps else
            "cast source or rejected-identity evidence requires separate assessment"
        ),
    } for photo_id in sorted(aliases | overlaps | guarded))
    report["held"].sort(key=lambda row: row["photoId"])
    report["candidateCount"] = len(candidates)
    report["heldCount"] = len(report["held"])
    report["passCapReached"] = report["passCapReached"] or bool(aliases | overlaps | guarded)
    decisions = report["assignments"] + report["held"]
    if len(decisions) != len(by_id) or {row["photoId"] for row in decisions} != set(by_id):
        raise ValueError("joint trusted diagnostic does not conserve its candidate inventory")
    for row in decisions:
        source = by_id[row["photoId"]]
        row["assertedSourceFolder"] = source["sourceFolder"]
        if not row.get("destination") and (
            source.get("protected") or source.get("workflowSelected")
            or source.get("identityProtected") or source.get("explicitReviewPlacement")
        ):
            row.update(preserveStaged=True, referenceEligible=False)
    for group in report["clusters"]:
        counts = {}
        for photo_id in group["photoIds"]:
            folder = by_id[photo_id]["sourceFolder"]
            counts[folder] = counts.get(folder, 0) + 1
        group["assertedSourceCounts"] = dict(sorted(counts.items()))
    source_seeds = {}
    for folder in sorted({row["sourceFolder"] for row in candidates}):
        source_rows = [row for row in pooled if by_id[row["photoId"]]["sourceFolder"] == folder]
        local = normal_admission.two_round_plan(
            api, source_rows, cores, references, settings, policy, names_taken, locked=locked,
            allow_reference_growth=allow_reference_growth, collect_unformed_groups=True,
            lower_category_routing=False,
        )
        source_seeds[folder] = [
            {
                "clusterId": group["clusterId"], "photoIds": group["photoIds"],
                "corePhotoIds": group["corePhotoIds"], "formation": group["formation"],
            }
            for group in local["clusters"] + local["unformedDiagnosticGroups"]
            if len(group["corePhotoIds"]) >= 2
        ]
    report["sourceSeedCandidates"] = source_seeds
    report["sourceSeedQualifications"] = _preview_seed_qualifications(
        api, candidates, source_seeds, cores, references, settings, policy, names_taken, locked=locked,
    )
    report["fixedGroupQualifications"] = qualify_joint_groups(
        api, pooled, report["clusters"], cores, references, settings, policy, names_taken, locked=locked,
        unavailable_cores=unavailable_cores, unavailable_references=unavailable_references,
    )
    report["readOnly"] = True
    report["limitations"] = (
        "Diagnostic ordinary grouping only; generated names, memberships and dispositions "
        "do not assert identities or authorize publication. Seed qualification is conditional "
        "on the supplied external reference inventory and does not select a name."
    )
    return report


def _reference_content_bindings(references):
    return {
        folder: [
            {"photoId": row["photoId"], "sha256": row["sha256"],
             "measurementSha256": row.get("measurementSha256")}
            for row in rows
        ]
        for folder, rows in sorted(references.items())
    }


def _candidate_content_bindings(candidates):
    bindings = {
        row["photoId"]: {
            "sourceFolder": row["sourceFolder"], "sha256": row["sha256"],
            "measurementSha256": row["measurementSha256"],
        }
        for row in candidates
    }
    if len(bindings) != len(candidates):
        raise ValueError("joint candidate bindings require unique photo IDs")
    return bindings


def _recheck_qualified_joint_groups(api, candidates, groups, cores, references, settings, policy, names_taken,
                                    initial, *, locked=False, unavailable_cores=None, unavailable_references=None):
    """Recheck survivors whenever a failed group's reference is withdrawn."""
    qualified = initial["qualified"]
    held = list(initial["held"])
    passes = []
    while qualified and held:
        active = {row["clusterId"] for row in qualified}
        remaining = [group for group in groups if group["clusterId"] in active]
        if {group["clusterId"] for group in remaining} != active:
            raise ValueError("qualified joint group inventory is incomplete")
        result = qualify_joint_groups(
            api, candidates, remaining, cores, references, settings, policy, names_taken,
            locked=locked, unavailable_cores=unavailable_cores, unavailable_references=unavailable_references,
        )
        passes.append({"checked": sorted(active), "withdrawn": sorted(row["clusterId"] for row in result["held"])})
        qualified = result["qualified"]
        if not result["held"]:
            break
        held.extend(result["held"])
    return {**initial, "qualified": qualified, "held": held, "recheckPasses": passes}


def preview_supported_joint_groups(api, candidates, assessments, cores, references, settings, policy, names_taken,
                                   *, locked=False, capture_assessment_trace=False):
    """Preview regrouping after withdrawing unsupported votes, without publishing."""
    from . import normal_admission
    from .scoring import nz

    normal_admission._validate_red_references(cores, references)
    by_id = {row["photoId"]: row for row in candidates}
    by_assessment = {row["photoId"]: row for row in assessments}
    if (len(by_id) != len(candidates) or len(by_assessment) != len(assessments)
            or set(by_id) != set(by_assessment)):
        raise ValueError("supported joint preview requires one assessment per source")
    for photo_id, row in by_id.items():
        assessment = by_assessment[photo_id]
        if (row.get("sourceFolder") != assessment.get("sourceFolder")
                or assessment.get("status") not in ("supported", "rival", "hold")):
            raise ValueError(f"{photo_id}: supported joint assessment binding is invalid")
        for field in ("sha256", "measurementSha256"):
            digest = row.get(field)
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f"{photo_id}: supported joint source lacks a valid {field}")
    supported = [row for row in candidates if by_assessment[row["photoId"]]["status"] == "supported"]
    pending = [row for row in candidates if by_assessment[row["photoId"]]["status"] != "supported"]
    ids = {row["photoId"] for row in pending}
    hashes = {row["sha256"] for row in pending}
    measured = {row["measurementSha256"] for row in pending}
    base = {
        "readOnly": True, "publicationBlocked": True,
        "limitations": (
            "Conditional evidence only: unqualified groups and unclustered photos must remain nonvoting; "
            "name continuity, final dispositions, protection and transactions require separate assessment."
        ),
    }
    for folder, rows in references.items():
        for row in rows:
            if (row["photoId"] in ids or row["sha256"] in hashes
                    or row.get("measurementSha256") in measured) and row["photoId"] not in ids:
                return {**base, "blockedReason": f"{folder}: withdrawn source overlaps a retained reference"}
    frozen, frozen_rows = normal_admission.refresh_references(
        cores, references, retire_ids=ids, retire_sha256=hashes, retire_measurement_sha256=measured,
    )
    lost_external = {
        folder for folder in set(cores) - set(frozen)
        if not cores[folder].get("trustedSourceHashes") or folder.split("/", 1)[0] in CAST
    }
    if lost_external:
        return {**base, "blockedReason": "unavailable protected or external rivals: " + ", ".join(sorted(lost_external))}
    missing_supported = sorted({row["sourceFolder"] for row in supported} - set(frozen))
    if missing_supported:
        return {**base, "blockedReason": "supported named references are unavailable: " + ", ".join(missing_supported)}
    unavailable = {
        folder: cores[folder] for folder in set(cores) - set(frozen)
    }
    unavailable_rows = {folder: references[folder] for folder in unavailable}
    grouping = preview_trusted_joint_groups(
        api, pending, frozen, frozen_rows, settings, policy, names_taken, locked=locked,
        allow_reference_growth=False, unavailable_cores=unavailable, unavailable_references=unavailable_rows,
    )
    grouping["fixedGroupQualifications"] = _recheck_qualified_joint_groups(
        api, pending, grouping["clusters"], frozen, frozen_rows, settings, policy, names_taken,
        grouping["fixedGroupQualifications"], locked=locked,
        unavailable_cores=unavailable, unavailable_references=unavailable_rows,
    )
    qualified_ids = {
        item["clusterId"] for item in grouping["fixedGroupQualifications"]["qualified"]
    }
    group_cores, group_rows = {}, {}
    for group in grouping["clusters"]:
        if group["clusterId"] not in qualified_ids:
            continue
        voters = [by_id[photo_id] for photo_id in group["corePhotoIds"]]
        folder = group["destination"]
        group_cores[folder] = {
            "vector": nz(np.mean([row["vector"] for row in voters], axis=0)),
            "side": voters[0]["side"], "category": folder.split("/", 1)[0],
            "corePhotoIds": [row["photoId"] for row in voters], "personIds": [],
            "identityProtected": False, "mode": "joint-proposal",
        }
        group_rows[folder] = voters
    combined, combined_rows = {**frozen, **group_cores}, {**frozen_rows, **group_rows}
    assessment_trace = [] if capture_assessment_trace else None
    after = assess_trusted_sources(
        api, supported, combined, combined_rows, settings, policy, names_taken, locked=locked,
        unavailable_cores=unavailable, unavailable_references=unavailable_rows,
        assessment_trace=assessment_trace,
    ) if supported else []
    return {
        **base,
        "withdrawnFolders": sorted(set(cores) - set(frozen)),
        "supportedReferencePhotoIds": {
            folder: [row["photoId"] for row in rows] for folder, rows in sorted(frozen_rows.items())
        },
        "sourceReferenceBindings": _reference_content_bindings(references),
        "candidateBindings": _candidate_content_bindings(candidates),
        "grouping": grouping, "supportedAfterGrouping": after,
        **({"assessmentTrace": assessment_trace} if capture_assessment_trace else {}),
    }


def stabilize_supported_joint_groups(api, candidates, assessments, cores, references, settings, policy, names_taken,
                                     *, locked=False, initial_preview=None):
    """Recheck invalidated votes against the final diagnostic reference set."""
    current = [dict(row) for row in assessments]
    original = {row["photoId"]: row for row in assessments}
    preview = initial_preview
    passes = []
    while True:
        if preview is None:
            preview = preview_supported_joint_groups(
                api, candidates, current, cores, references, settings, policy, names_taken, locked=locked,
                capture_assessment_trace=True,
            )
        if not preview.get("readOnly") or not preview.get("publicationBlocked"):
            raise ValueError("joint stabilization requires a blocked read-only preview")
        if preview.get("blockedReason"):
            return {
                "readOnly": True, "publicationBlocked": True, "stable": False,
                "blockedReason": preview["blockedReason"], "passes": passes, "final": preview,
            }
        if preview.get("sourceReferenceBindings") != _reference_content_bindings(references):
            raise ValueError("joint preview reference bindings changed before stabilization")
        if preview.get("candidateBindings") != _candidate_content_bindings(candidates):
            raise ValueError("joint preview candidate bindings changed before stabilization")
        supported = {row["photoId"] for row in current if row["status"] == "supported"}
        after = preview["supportedAfterGrouping"]
        if len(after) != len(supported) or {row["photoId"] for row in after} != supported:
            raise ValueError("joint stabilization lacks one assessment per supported source")
        withdrawn = sorted(row["photoId"] for row in after if row["status"] != "supported")
        qualifications = preview["grouping"]["fixedGroupQualifications"]
        passes.append({
            "supportedBefore": len(supported), "withdrawnPhotoIds": withdrawn,
            "qualifiedGroupCount": len(qualifications["qualified"]),
            "heldGroupCount": len(qualifications["held"]),
            "referenceVersion": preview["grouping"]["referenceSnapshots"]["1"]["referenceVersion"],
            "assessmentTrace": preview.get("assessmentTrace", []),
        })
        if not withdrawn:
            settled = {
                "readOnly": True, "publicationBlocked": True, "stable": True,
                "passes": passes, "final": preview,
                "limitations": (
                    "Final group evidence is conditional; dispositions, naming, lineage "
                    "and transactions remain unverified."
                ),
            }
            return _restore_stable_joint_votes(
                api, candidates, current, original, cores, references, settings, policy,
                names_taken, settled, locked=locked,
            )
        withdrawn_ids = set(withdrawn)
        current = [
            {**row, "status": "hold"} if row["photoId"] in withdrawn_ids else row
            for row in current
        ]
        preview = None


def _restore_stable_joint_votes(api, candidates, current, original, cores, references, settings, policy,
                                names_taken, settled, *, locked=False):
    """Restore a home match only if every voter survives a fresh joint assessment."""
    from . import normal_admission

    by_id = {row["photoId"]: row for row in candidates}
    restored = []
    trials = skipped_named_margin = 0
    while True:
        _, _, _, frozen, _, _, _ = _stable_joint_state(
            candidates, settled, cores, references, policy, locked=locked,
        )
        dispositions = plan_stable_joint_dispositions(
            api, candidates, settled, cores, references, settings, policy, names_taken, locked=locked,
        )
        pending = {row["photoId"]: row for row in current if row["status"] != "supported"}
        added = False
        for disposition in dispositions["decisions"]:
            photo_id = disposition["photoId"]
            row = pending.get(photo_id)
            candidate = by_id.get(photo_id)
            decision = disposition.get("decision") or {}
            if (
                not row or not candidate or original[photo_id]["status"] == "rival"
                or row["sourceFolder"].split("/", 1)[0] in CAST
                or not normal_admission.reference_quality(candidate)
                or any(candidate.get(key) for key in (
                    "protected", "workflowSelected", "identityProtected", "explicitReviewPlacement",
                    "rejectionMetadataStale", "rejectedPersonIds",
                ))
                or decision.get("preserveStaged")
                or (decision.get("bestScore") is None and decision.get("destinationType") != "provisional")
                or row["sourceFolder"] not in frozen
                or float(np.clip(candidate["vector"] @ frozen[row["sourceFolder"]]["vector"], -1., 1.))
                < policy["scoreBands"]["orange"]["minimum"]
            ):
                continue
            if not _has_named_restoration_margin(candidate, frozen, policy):
                skipped_named_margin += 1
                continue
            trial = [
                {**entry, "status": "supported"} if entry["photoId"] == photo_id else entry
                for entry in current
            ]
            trials += 1
            proposed = preview_supported_joint_groups(
                api, candidates, trial, cores, references, settings, policy, names_taken, locked=locked,
            )
            if not proposed.get("readOnly") or not proposed.get("publicationBlocked"):
                raise ValueError("restored joint preview has invalid or changed source bindings")
            if proposed.get("blockedReason"):
                continue
            if (proposed.get("sourceReferenceBindings") != _reference_content_bindings(references)
                    or proposed.get("candidateBindings") != _candidate_content_bindings(candidates)):
                raise ValueError("restored joint preview has invalid or changed source bindings")
            expected = {entry["photoId"] for entry in trial if entry["status"] == "supported"}
            after = proposed["supportedAfterGrouping"]
            if (len(after) != len(expected)
                    or {entry["photoId"] for entry in after} != expected
                    or any(entry["status"] != "supported" for entry in after)):
                continue
            current = trial
            settled = {**settled, "final": proposed}
            restored.append(photo_id)
            added = True
            break
        if not added:
            return {
                **settled, "restoredVotePhotoIds": restored,
                "restorationTrialCount": trials, "restorationNamedMarginSkipped": skipped_named_margin,
            }


def _has_named_restoration_margin(candidate, frozen, policy):
    """Skip trials that cannot pass the trusted-source rival gate."""
    from .scoring import trusted_orange_rival_safe

    source = candidate["sourceFolder"]
    if source not in frozen:
        return False
    vector = candidate["vector"]
    own = float(np.clip(vector @ frozen[source]["vector"], -1., 1.))
    margin = policy["categoryPolicies"][source.split("/", 1)[0]]["photoRouteMargin"]
    return all(
        trusted_orange_rival_safe(
            own, float(np.clip(vector @ core["vector"], -1., 1.)),
            policy["scoreBands"]["orange"]["minimum"], policy["scoreBands"]["yellow"]["minimum"], margin,
        )
        for folder, core in frozen.items() if folder != source
    )


def _stable_joint_state(candidates, stabilized, cores, references, policy, *, locked=False):
    from . import normal_admission

    if not stabilized.get("readOnly") or not stabilized.get("publicationBlocked") or not stabilized.get("stable"):
        raise ValueError("joint planning requires stabilized, blocked diagnostic evidence")
    by_id = {row["photoId"]: row for row in candidates}
    if len(by_id) != len(candidates):
        raise ValueError("joint dispositions require unique candidate IDs")
    final = stabilized["final"]
    supported_evidence = {row["photoId"]: row for row in final["supportedAfterGrouping"]}
    supported = set(supported_evidence)
    if (len(supported) != len(final["supportedAfterGrouping"]) or not supported <= set(by_id)
            or any(row["status"] != "supported" for row in final["supportedAfterGrouping"])):
        raise ValueError("joint dispositions contain invalid supported sources")
    if final.get("sourceReferenceBindings") != _reference_content_bindings(references):
        raise ValueError("stabilized reference bindings changed before disposition")
    if final.get("candidateBindings") != _candidate_content_bindings(candidates):
        raise ValueError("stabilized candidate bindings changed before disposition")
    pending = [row for row in candidates if row["photoId"] not in supported]
    frozen, frozen_rows = normal_admission.refresh_references(
        cores, references, retire_ids=[row["photoId"] for row in pending],
        retire_sha256=[row["sha256"] for row in pending],
        retire_measurement_sha256=[row["measurementSha256"] for row in pending],
    )
    expected = final["supportedReferencePhotoIds"]
    actual = {folder: [row["photoId"] for row in rows] for folder, rows in frozen_rows.items()}
    if actual != expected:
        raise ValueError("stabilized reference inventory changed before disposition")
    expected_version = final["grouping"]["referenceSnapshots"]["1"]["referenceVersion"]
    actual_version = normal_admission.context(frozen, frozen_rows, policy, locked=locked)["referenceVersion"]
    if actual_version != expected_version:
        raise ValueError("stabilized reference version changed before disposition")
    unavailable = {folder: cores[folder] for folder in set(cores) - set(frozen)}
    unavailable_rows = {folder: references[folder] for folder in unavailable}
    return by_id, supported_evidence, pending, frozen, frozen_rows, unavailable, unavailable_rows


def plan_stable_joint_dispositions(api, candidates, stabilized, cores, references, settings, policy, names_taken,
                                   *, locked=False, named_seeds=None):
    """Reassess each ungrouped source against the final fixed diagnostic references."""
    from . import normal_admission
    from .scoring import nz

    by_id, supported_evidence, pending, frozen, frozen_rows, unavailable, unavailable_rows = _stable_joint_state(
        candidates, stabilized, cores, references, policy, locked=locked,
    )
    supported = set(supported_evidence)
    final = stabilized["final"]
    grouping = final["grouping"]
    qualified_ids = {row["clusterId"] for row in grouping["fixedGroupQualifications"]["qualified"]}
    groups = [row for row in grouping["clusters"] if row["clusterId"] in qualified_ids]
    if {group["clusterId"] for group in groups} != qualified_ids:
        raise ValueError("stabilized group inventory is incomplete")
    seed_folders = set()
    if named_seeds is not None:
        if (not named_seeds.get("readOnly") or not named_seeds.get("publicationBlocked")
                or not named_seeds.get("supportStable")):
            raise ValueError("named seed dispositions require stable blocked diagnostic evidence")
        seed_folders = set(named_seeds["qualifiedNamedSeeds"])
        if not seed_folders or not seed_folders <= set(unavailable):
            raise ValueError("named seed dispositions require unavailable asserted folders")
        groups = named_seeds["jointGroups"]
        by_destination = {group["destination"]: group for group in groups}
        if len(by_destination) != len(groups) or not seed_folders <= set(by_destination):
            raise ValueError("named seed group inventory is incomplete")
        original_groups = {group["clusterId"]: group for group in grouping["clusters"]
                           if group["clusterId"] in qualified_ids}
        for folder in seed_folders:
            group = by_destination[folder]
            seeds = [item for item in grouping["sourceSeedCandidates"].get(folder, [])
                     if item["clusterId"] == group["clusterId"]]
            withdrawn = set(named_seeds.get("withdrawnSeedMembers", {}).get(folder, []))
            if (len(seeds) != 1
                    or group["clusterId"] != named_seeds["qualifiedNamedSeeds"][folder]["clusterId"]
                    or group["photoIds"] != [item for item in seeds[0]["photoIds"] if item not in withdrawn]
                    or group["corePhotoIds"] != [item for item in seeds[0]["corePhotoIds"] if item not in withdrawn]):
                raise ValueError("named seed group differs from saved source evidence")
        for group in groups:
            if group["destination"] not in seed_folders and original_groups.get(group["clusterId"]) != group:
                raise ValueError("organic seed rival differs from stabilized group evidence")
        unavailable = {folder: core for folder, core in unavailable.items() if folder not in seed_folders}
        unavailable_rows = {folder: references[folder] for folder in unavailable}
    qualified = qualify_joint_groups(
        api, pending, groups, frozen, frozen_rows, settings, policy, names_taken, locked=locked,
        unavailable_cores=unavailable, unavailable_references=unavailable_rows,
    )
    if qualified["held"]:
        raise ValueError(
            "stabilized joint groups changed qualification against final references: "
            + repr(qualified["held"])
        )
    group_evidence = {row["clusterId"]: row for row in qualified["qualified"]}
    group_cores, group_rows = {}, {}
    for group in groups:
        voters = [by_id[photo_id] for photo_id in group["corePhotoIds"]]
        folder = group["destination"]
        group_cores[folder] = {
            "vector": nz(np.mean([row["vector"] for row in voters], axis=0)),
            "side": voters[0]["side"], "category": folder.split("/", 1)[0],
            "corePhotoIds": [row["photoId"] for row in voters], "personIds": [],
            "identityProtected": False, "mode": "joint-proposal",
            **({
                "trustedSourceHashes": {row["photoId"]: row["sha256"] for row in voters},
                "trustedMeasurementHashes": {row["photoId"]: row["measurementSha256"] for row in voters},
            } if folder in seed_folders else {}),
        }
        group_rows[folder] = voters
    combined, combined_rows = {**frozen, **group_cores}, {**frozen_rows, **group_rows}
    normal_admission._validate_red_references(combined, combined_rows)
    if seed_folders and supported:
        after = assess_trusted_sources(
            api, [by_id[photo_id] for photo_id in sorted(supported)],
            combined, combined_rows, settings, policy, names_taken, locked=locked,
            unavailable_cores=unavailable, unavailable_references=unavailable_rows,
        )
        if len(after) != len(supported) or any(row["status"] != "supported" for row in after):
            raise ValueError("named seed rivals invalidate previously supported sources")
        supported_evidence = {row["photoId"]: row for row in after}
    voter_ids = {row["photoId"] for rows in frozen_rows.values() for row in rows}
    decisions = [{
        "photoId": photo_id, "sourceFolder": by_id[photo_id]["sourceFolder"],
        "status": "supported", "destination": by_id[photo_id]["sourceFolder"],
        "referenceEligible": photo_id in voter_ids and normal_admission.reference_quality(by_id[photo_id]),
        "assessment": supported_evidence[photo_id],
    } for photo_id in sorted(supported)]
    grouped = set()
    for group in groups:
        evidence = group_evidence[group["clusterId"]]["members"]
        for photo_id in group["photoIds"]:
            grouped.add(photo_id)
            decisions.append({
                "photoId": photo_id, "sourceFolder": by_id[photo_id]["sourceFolder"],
                "status": "grouped", "destination": group["destination"],
                "referenceEligible": photo_id in group["corePhotoIds"],
                "qualification": evidence[photo_id],
            })
    for row in pending:
        photo_id = row["photoId"]
        if photo_id in grouped:
            continue
        base = {"photoId": photo_id, "sourceFolder": row["sourceFolder"], "referenceEligible": False}
        if (row["sourceFolder"].split("/", 1)[0] in CAST or row.get("protected")
                or row.get("workflowSelected") or row.get("identityProtected")
                or row.get("explicitReviewPlacement") or row.get("rejectionMetadataStale")
                or row.get("rejectedPersonIds")
                or not row.get("qualityEligible")):
            decisions.append({**base, "status": "hold",
                              "reason": "protected, rejected or ineligible source requires separate assessment"})
            continue
        if row.get("sourceBucket") == "Gallery" and row.get("referenceQualityEligible") is False:
            decisions.append({
                **base, "status": "hold",
                "decision": {
                    "photoId": photo_id, "destination": None, "reviewDestination": None,
                    "preserveStaged": True, "referenceEligible": False,
                    "reason": "non-voting Gallery member cannot authorize automatic reassignment",
                },
                "reason": "non-voting Gallery member cannot authorize automatic reassignment",
            })
            continue
        overlap = any(
            ref["photoId"] == photo_id or ref["sha256"] == row["sha256"]
            or ref.get("measurementSha256") == row["measurementSha256"]
            for refs in combined_rows.values() for ref in refs
        )
        if overlap:
            decisions.append({**base, "status": "hold", "reason": "source overlaps a final reference"})
            continue
        assessed = {
            **row, "sourceFolder": "Various", "sourceBucket": "Pool",
            "rebaseCandidate": False,
        }
        report = normal_admission.two_round_plan(
            api, [assessed], combined, combined_rows, settings, policy, names_taken,
            named_folders=set(frozen) | seed_folders, locked=locked, allow_reference_growth=False,
        )
        outcomes = report["assignments"] + report["held"]
        if len(outcomes) != 1 or outcomes[0]["photoId"] != photo_id:
            raise ValueError(f"{photo_id}: joint disposition lacks one decision")
        outcome = outcomes[0]
        if outcome.get("preserveStaged"):
            decisions.append({
                **base, "status": "hold", "decision": outcome,
                "reason": "normal matching requires the source to remain staged",
            })
            continue
        destination = outcome.get("destination")
        review_destination = outcome.get("reviewDestination")
        target = destination or (review_destination.rsplit("/", 1)[0] if review_destination else None)
        bounds = {}
        score = None
        if target in combined:
            target_rows = combined_rows[target]
            excluded_ids = {photo_id} | {ref["photoId"] for ref in target_rows}
            excluded_hashes = {row["sha256"]} | {ref["sha256"] for ref in target_rows}
            excluded_measurements = {row["measurementSha256"]} | {
                ref.get("measurementSha256") for ref in target_rows if ref.get("measurementSha256")
            }
            for folder, core in unavailable.items():
                if core["side"] != row["side"]:
                    continue
                rivals = [
                    ref for ref in unavailable_rows[folder]
                    if ref["photoId"] not in excluded_ids and ref["sha256"] not in excluded_hashes
                    and ref.get("measurementSha256") not in excluded_measurements
                ]
                if rivals:
                    bounds[folder] = _rival_score_bound(row["vector"], _rival_bound_basis(rivals))
            score = float(np.clip(row["vector"] @ combined[target]["vector"], -1., 1.))
            margin = max(
                policy["categoryPolicies"][target.split("/", 1)[0]]["photoRouteMargin"],
                policy["photoRouting"]["minimumMargin"], policy["photoRouting"]["minimumOwnCoreLead"],
            )
            own = row["sourceFolder"]
            if (destination and own in combined and own != target
                    and _same_source_singleton_rival(row, target, combined, combined_rows)):
                scores = {
                    folder: float(np.clip(row["vector"] @ core["vector"], -1., 1.))
                    for folder, core in combined.items()
                }
                if scores[own] >= policy["scoreBands"]["orange"]["minimum"]:
                    review_bounds = {}
                    for folder, refs in unavailable_rows.items():
                        independent = [
                            ref for ref in refs
                            if ref["photoId"] != photo_id and ref["sha256"] != row["sha256"]
                            and ref.get("measurementSha256") != row["measurementSha256"]
                        ]
                        if independent:
                            review_bounds[folder] = _rival_score_bound(
                                row["vector"], _rival_bound_basis(independent),
                            )
                    review_cores = {**combined, **unavailable}
                    review_rows = {**combined_rows, **unavailable_rows}
                    named_review = _same_source_singleton_review_eligible(
                        row, target, {"scores": scores, "unavailableRivalScoreBounds": review_bounds},
                        review_cores, review_rows, policy,
                    )
                    decisions.append({
                        **base, "status": "review",
                        "reviewDestination": own + "/review" if named_review else "Various/review",
                        "decision": outcome, "unavailableRivalScoreBounds": review_bounds,
                        "reason": "same-source provisional singleton requires Review",
                    })
                    continue
            beats_home = own not in combined or own == target or (
                score >= float(row["vector"] @ combined[own]["vector"])
                + policy["photoRouting"]["minimumOwnCoreLead"]
            )
            if destination and beats_home and all(score >= bound + margin for bound in bounds.values()):
                decisions.append({
                    **base, "status": "matched", "destination": target,
                    "decision": outcome, "unavailableRivalScoreBounds": bounds,
                })
                continue
        review_score = score if score is not None else outcome.get("bestScore")
        if review_score is not None and (
            review_destination or review_score >= policy["photoRouting"]["reviewMinimum"]
        ):
            safe_review = (
                review_destination if review_destination and target in combined
                and all(score > bound for bound in bounds.values()) else "Various/review"
            )
            decisions.append({
                **base, "status": "review", "reviewDestination": safe_review,
                "decision": outcome, "unavailableRivalScoreBounds": bounds,
                "reason": "unresolved final-rival comparison requires Review",
            })
            continue
        decisions.append({
            **base, "status": "hold", "decision": outcome,
            "unavailableRivalScoreBounds": bounds,
            "reason": "source does not independently qualify against final rivals",
        })
    if len(decisions) != len(candidates) or {row["photoId"] for row in decisions} != set(by_id):
        raise ValueError("joint dispositions do not conserve the source inventory")
    return {
        "readOnly": True, "publicationBlocked": True,
        "decisions": sorted(decisions, key=lambda row: row["photoId"]),
        "limitations": (
            "Diagnostic dispositions only; name claims, lineage and transaction gates remain unresolved."
            + (" Conditional unambiguous named seeds are included." if seed_folders else "")
        ),
    }


def preview_unambiguous_named_seeds(api, candidates, stabilized, cores, references, settings, policy, names_taken,
                                    *, locked=False):
    """Test unique local seeds jointly, without choosing between competing seeds."""
    from .scoring import nz

    by_id, supported, pending, frozen, frozen_rows, unavailable, unavailable_rows = _stable_joint_state(
        candidates, stabilized, cores, references, policy, locked=locked,
    )
    grouping = stabilized["final"]["grouping"]
    seed_candidates = grouping["sourceSeedCandidates"]
    active, competing = {}, []
    for folder in sorted(unavailable):
        seeds = seed_candidates.get(folder, [])
        if len(seeds) > 1:
            competing.append(folder)
        elif len(seeds) == 1:
            seed = seeds[0]
            active[folder] = {
                "clusterId": seed["clusterId"], "destination": folder,
                "photoIds": seed["photoIds"], "corePhotoIds": seed["corePhotoIds"],
            }
    qualified_ids = {row["clusterId"] for row in grouping["fixedGroupQualifications"]["qualified"]}
    organic = [row for row in grouping["clusters"] if row["clusterId"] in qualified_ids]
    removed_organic, failed_seeds, withdrawn_members = set(), {}, defaultdict(list)
    withdrawn_evidence = defaultdict(list)
    qualification = None
    while active:
        seed_ids = {photo_id for group in active.values() for photo_id in group["photoIds"]}
        compatible = [
            group for group in organic
            if group["clusterId"] not in removed_organic and not seed_ids.intersection(group["photoIds"])
        ]
        uncertain = {folder: core for folder, core in unavailable.items() if folder not in active}
        qualification = qualify_joint_groups(
            api, pending, list(active.values()) + compatible, frozen, frozen_rows,
            settings, policy, names_taken, locked=locked, unavailable_cores=uncertain,
            unavailable_references={folder: unavailable_rows[folder] for folder in uncertain},
        )
        held = {row["clusterId"]: row for row in qualification["held"]}
        failed = [folder for folder, group in active.items() if group["clusterId"] in held]
        if failed:
            for folder in failed:
                group = active[folder]
                failure = held[group["clusterId"]]
                photo_id = failure.get("failedPhotoId")
                remaining_voters = [item for item in group["corePhotoIds"] if item != photo_id]
                if photo_id in group["photoIds"] and len(remaining_voters) >= 2:
                    withdrawn_members[folder].append(photo_id)
                    withdrawn_evidence[folder].append({
                        "corePhotoIdsBefore": list(group["corePhotoIds"]),
                        "failure": failure,
                    })
                    active[folder] = {
                        **group, "photoIds": [item for item in group["photoIds"] if item != photo_id],
                        "corePhotoIds": remaining_voters,
                    }
                else:
                    failed_seeds[folder] = failure
                    del active[folder]
            continue
        newly_held_organic = {group["clusterId"] for group in compatible if group["clusterId"] in held}
        if newly_held_organic:
            removed_organic.update(newly_held_organic)
            continue
        break
    after = list(stabilized["final"]["supportedAfterGrouping"])
    if active:
        group_refs, group_cores = {}, {}
        for group in list(active.values()) + compatible:
            rows = [by_id[photo_id] for photo_id in group["corePhotoIds"]]
            folder = group["destination"]
            group_refs[folder] = rows
            group_cores[folder] = {
                "vector": nz(np.mean([row["vector"] for row in rows], axis=0)),
                "side": rows[0]["side"], "category": folder.split("/", 1)[0],
                "corePhotoIds": [row["photoId"] for row in rows], "personIds": [],
                "identityProtected": False, "mode": "joint-proposal",
                **({
                    "trustedSourceHashes": {row["photoId"]: row["sha256"] for row in rows},
                    "trustedMeasurementHashes": {row["photoId"]: row["measurementSha256"] for row in rows},
                } if folder in active else {}),
            }
        uncertain = {folder: core for folder, core in unavailable.items() if folder not in active}
        after = assess_trusted_sources(
            api, [by_id[photo_id] for photo_id in sorted(supported)],
            {**frozen, **group_cores}, {**frozen_rows, **group_refs}, settings, policy, names_taken,
            locked=locked, unavailable_cores=uncertain,
            unavailable_references={folder: unavailable_rows[folder] for folder in uncertain},
        ) if supported else []
    return {
        "readOnly": True, "publicationBlocked": True,
        "qualifiedNamedSeeds": {
            folder: next(row for row in qualification["qualified"] if row["clusterId"] == group["clusterId"])
            for folder, group in sorted(active.items())
        } if qualification else {},
        "jointGroups": list(active.values()) + compatible if active else [],
        "competingSeedFolders": competing,
        "noSeedFolders": sorted(folder for folder in unavailable if not seed_candidates.get(folder)),
        "failedNamedSeeds": failed_seeds,
        "withdrawnSeedMembers": dict(sorted(withdrawn_members.items())),
        "withdrawnSeedEvidence": dict(sorted(withdrawn_evidence.items())),
        "supportedAfterSeeds": after,
        "supportStable": all(row["status"] == "supported" for row in after),
        "limitations": (
            "Unique local seeds only; competing seeds are not ranked. Evidence is conditional "
            "on the proposed groups and does not authorize name claims or publication."
        ),
    }


def preview_joint_regrouping(api, candidates, assessments, cores, references, trusted_sources,
                             settings, policy, names_taken, *, locked=False):
    """Build matching-only evidence for a blocked trusted intake or rebase."""
    external = {folder: core for folder, core in cores.items() if folder not in trusted_sources}
    external_rows = {folder: references[folder] for folder in external}
    report = preview_trusted_joint_groups(
        api, candidates, external, external_rows, settings, policy, names_taken, locked=locked,
    )
    initial = preview_supported_joint_groups(
        api, candidates, assessments, cores, references, settings, policy, names_taken, locked=locked,
        capture_assessment_trace=True,
    )
    stabilized = stabilize_supported_joint_groups(
        api, candidates, assessments, cores, references, settings, policy, names_taken,
        locked=locked, initial_preview=initial,
    )
    if stabilized["stable"]:
        stabilized["dispositions"] = plan_stable_joint_dispositions(
            api, candidates, stabilized, cores, references, settings, policy, names_taken, locked=locked,
        )
        stabilized["unambiguousNamedSeeds"] = preview_unambiguous_named_seeds(
            api, candidates, stabilized, cores, references, settings, policy, names_taken, locked=locked,
        )
        seeds = stabilized["unambiguousNamedSeeds"]
        if seeds["qualifiedNamedSeeds"] and seeds["supportStable"]:
            stabilized["seedInclusiveDispositions"] = plan_stable_joint_dispositions(
                api, candidates, stabilized, cores, references, settings, policy, names_taken,
                locked=locked, named_seeds=seeds,
            )
    report["supportedReferenceRegrouping"] = initial
    report["stabilizedRegrouping"] = stabilized
    report["limitations"] += (
        " Named-source cores are deliberately excluded from the initial pooled diagnostic; "
        "asserted-name continuity requires separate assessment."
    )
    return report


def assess_trusted_sources(api, candidates, cores, references, settings, policy, names_taken, *, locked=False,
                           unavailable_cores=None, unavailable_references=None, assessment_trace=None,
                           protect_initial_core=False, progress=None):
    """Assess supplied voters without allowing their own ID or bytes to support them."""
    from . import normal_admission, rejections
    from .policy import lower_decisive_lead, lower_photo_route
    from .scoring import trusted_orange_rival_safe

    shape = normal_admission._validate_red_references(cores, references)
    unavailable_cores = {} if unavailable_cores is None else unavailable_cores
    unavailable_references = {} if unavailable_references is None else unavailable_references
    unavailable_shape = normal_admission._validate_red_references(unavailable_cores, unavailable_references)
    if {folder.casefold() for folder in cores} & {folder.casefold() for folder in unavailable_cores}:
        raise ValueError("unavailable rival cores overlap frozen references")
    if shape is not None and unavailable_shape is not None and shape != unavailable_shape:
        raise ValueError("unavailable rivals have inconsistent vector dimensions")
    rival_cores = {**cores, **unavailable_cores}
    rival_references = {**references, **unavailable_references}
    ids = [row.get("photoId") for row in candidates]
    if any(not photo_id for photo_id in ids) or len(ids) != len(set(ids)):
        raise ValueError("trusted assessment requires unique stable photo IDs")
    for candidate in candidates:
        if (candidate.get("sourceFolder") not in cores
                or not isinstance(candidate.get("sha256"), str)
                or not re.fullmatch(r"[0-9a-f]{64}", candidate["sha256"])
                or not isinstance(candidate.get("measurementSha256"), str)
                or not re.fullmatch(r"[0-9a-f]{64}", candidate["measurementSha256"])):
            raise ValueError(f"{candidate['photoId']}: trusted assessment lacks a valid source binding")
    current, current_rows = cores, references
    remaining = {row["photoId"]: row for row in candidates}
    decisions = {}
    rival_bases = {}
    assessment_count = 0

    def assess(candidate):
        nonlocal assessment_count
        assessment_count += 1
        if progress is not None and (assessment_count == 1 or assessment_count % 100 == 0):
            progress(assessment_count)
        photo_id = candidate["photoId"]
        source = candidate["sourceFolder"]
        base = {"photoId": photo_id, "sourceFolder": source}
        source_hashes = current.get(source, {}).get("trustedSourceHashes", {})
        measurement_hashes = current.get(source, {}).get("trustedMeasurementHashes", {})
        same_source = {
            folder for folder, core in current.items()
            if core.get("mode") == "joint-proposal" and current_rows[folder]
            and all(
                row.get("sourceFolder") == source
                and row["photoId"] in source_hashes and row["photoId"] in measurement_hashes
                and source_hashes.get(row["photoId"]) == row["sha256"]
                and measurement_hashes.get(row["photoId"]) == row.get("measurementSha256")
                and row["photoId"] != photo_id and row["sha256"] != candidate["sha256"]
                and row.get("measurementSha256") != candidate["measurementSha256"]
                for row in current_rows[folder]
            )
        }
        assessment_cores = {folder: core for folder, core in current.items() if folder not in same_source}
        assessment_rows = {folder: rows for folder, rows in current_rows.items() if folder not in same_source}
        frozen, rows = normal_admission.refresh_references(
            assessment_cores, assessment_rows, retire_ids=[photo_id], retire_sha256=[candidate["sha256"]],
            retire_measurement_sha256=[candidate["measurementSha256"]],
        )
        lost = (set(cores) - same_source - set(frozen)) | set(unavailable_cores)
        if (source not in frozen or lost and (
                source.split("/", 1)[0] in CAST
                or any(folder.split("/", 1)[0] in CAST or not rival_cores[folder].get("trustedSourceHashes")
                       for folder in lost))):
            return {**base, "status": "hold", "unavailableRivals": sorted(lost),
                    "reason": "candidate-independent reference is unavailable"}
        if not candidate.get("qualityEligible", False):
            return {**base, "status": "hold", "reason": "trusted source lacks eligible single-face quality"}
        vector = np.asarray(candidate.get("vector"), dtype=float)
        if (vector.shape != shape or not np.isfinite(vector).all()
                or not np.isclose(np.linalg.norm(vector), 1.)):
            raise ValueError(f"{photo_id}: trusted source has an invalid measurement vector")
        bounds = {}
        for folder in sorted(lost):
            independent = [
                row for row in rival_references[folder]
                if row["photoId"] != photo_id and row["sha256"] != candidate["sha256"]
                and row.get("measurementSha256") != candidate["measurementSha256"]
            ]
            if not independent:
                return {**base, "status": "hold", "unavailableRivals": sorted(lost),
                        "reason": "candidate-independent reference is unavailable"}
            key = (folder, tuple(row["photoId"] for row in independent))
            if key not in rival_bases:
                # Every possible remaining core lies in this span. The projection
                # is an upper bound, not a vote or an estimated identity score.
                rival_bases[key] = _rival_bound_basis(independent)
            bounds[folder] = _rival_score_bound(vector, rival_bases[key])
        rival_evidence = {"unavailableRivalScoreBounds": bounds} if bounds else {}
        if same_source:
            rival_evidence["sameSourceProvisionalScores"] = {
                folder: float(np.clip(vector @ current[folder]["vector"], -1., 1.))
                for folder in sorted(same_source)
            }
        assessed = {
            **candidate, "sourceFolder": "Various", "sourceBucket": "Pool",
            "rebaseCandidate": False, "referenceQualityEligible": False,
            "assertedSourceFolder": source,
        }
        report = normal_admission.two_round_plan(
            api, [assessed], frozen, rows, settings, policy, names_taken,
            named_folders={source}, locked=locked,
        )
        outcomes = report["assignments"] + report["held"]
        if len(outcomes) != 1 or outcomes[0]["photoId"] != photo_id:
            raise ValueError(f"{photo_id}: trusted assessment did not produce exactly one decision")
        result = outcomes[0]
        destination = result.get("destination")
        scores = {
            folder: float(np.clip(vector @ core["vector"], -1., 1.))
            for folder, core in frozen.items()
        }
        source_category = source.split("/", 1)[0]
        orange_floor = policy["scoreBands"]["orange"]["minimum"]
        yellow_floor = policy["scoreBands"]["yellow"]["minimum"]
        margin = policy["categoryPolicies"][source_category]["photoRouteMargin"]
        bound_margin = max(margin, policy["photoRouting"]["minimumMargin"],
                           policy["photoRouting"]["minimumOwnCoreLead"])
        lower = lower_photo_route(policy, source_category)
        protection = initial_photo_protection(source, scores, policy) if (
            protect_initial_core and iteration == 1
            and source_category not in CAST
            and normal_admission.reference_quality(candidate)
            and not bounds and not lost
            and not any(candidate.get(key) for key in (
                "protected", "workflowSelected", "identityProtected", "explicitReviewPlacement",
                "rejectionMetadataStale",
            ))
            and source not in rejections.excluded_folders([candidate], frozen)
        ) else None
        if protection is not None:
            # A trusted named folder asserts the identity: its own band decides; rivals are evidence only.
            supported = {
                **base, **rival_evidence, "status": "supported", "decision": result, "scores": scores,
                "trustedInitialProtection": protection,
                "reason": "trusted named-folder photo protected by its first-pass own score",
            }
            if any(
                folder != source and score >= orange_floor
                and not (lower and lower_decisive_lead(scores[source] - score, lower["reviewMaximumLead"]))
                and (lower or score >= scores[source])
                for folder, score in scores.items()
            ):
                supported["intakeCoreProtectionConflict"] = {
                    **base, **rival_evidence, "status": "hold", "decision": result, "scores": scores,
                    "reason": "protected trusted photo has a close or higher independent rival",
                }
            if scores[source] < yellow_floor:
                supported["trustedOrangeAdmission"] = {
                    "ownScore": scores[source], "minimum": orange_floor,
                    "requiredMargin": None, "initialVoterProtected": True,
                }
            return supported
        trusted_orange = (
            source_category in ("Models", "Prospects", "Potentials")
            and orange_floor <= scores[source] < yellow_floor
            and normal_admission.reference_quality(candidate)
            and not any(candidate.get(key) for key in (
                "protected", "workflowSelected", "identityProtected", "explicitReviewPlacement",
                "rejectionMetadataStale",
            ))
            and source not in rejections.excluded_folders([candidate], frozen)
            and all(trusted_orange_rival_safe(scores[source], other, orange_floor, yellow_floor, bound_margin)
                    for folder, other in scores.items() if folder != source)
            and all(trusted_orange_rival_safe(scores[source], bound, orange_floor, yellow_floor, bound_margin)
                    for bound in bounds.values())
        )
        if trusted_orange:
            supported = {
                **base, **rival_evidence, "status": "supported", "decision": result, "scores": scores,
                "trustedOrangeAdmission": {
                    "ownScore": scores[source], "minimum": orange_floor, "requiredMargin": bound_margin,
                },
                "reason": "asserted source independently qualifies for trusted Gallery and core retention",
            }
            lower = lower_photo_route(policy, source_category)
            if lower and any(
                folder != source and score >= lower["minimum"]
                and not lower_decisive_lead(scores[source] - score, lower["reviewMaximumLead"])
                for folder, score in scores.items()
            ):
                supported["intakeCoreProtectionConflict"] = {
                    **base, **rival_evidence, "status": "hold", "decision": result, "scores": scores,
                    "reason": "protected trusted orange has a close or higher independent rival",
                }
            return supported
        source_vote_floor = (
            policy["categoryPolicies"]["Potentials"]["photoRouteMinimum"]
            if source_category in ("Models", "Prospects", "Potentials")
            else policy["categoryPolicies"][source_category]["photoRouteMinimum"]
        )
        if (destination == source and not result.get("reviewDestination")
                and scores[source] >= source_vote_floor):
            if (all(scores[source] >= other + margin for folder, other in scores.items() if folder != source)
                    and all(scores[source] >= bound + bound_margin for bound in bounds.values())):
                return {**base, **rival_evidence, "status": "supported", "decision": result, "scores": scores}
        if destination in frozen and destination != source and not result.get("reviewDestination"):
            score = scores[destination]
            destination_category = destination.split("/", 1)[0]
            margin = policy["categoryPolicies"][destination_category]["photoRouteMargin"]
            bound_margin = max(margin, policy["photoRouting"]["minimumMargin"],
                               policy["photoRouting"]["minimumOwnCoreLead"])
            target_lower = lower_photo_route(policy, destination_category)
            decisive = (
                all(lower_decisive_lead(score - other, target_lower["reviewMaximumLead"])
                    for folder, other in scores.items() if folder != destination)
                and all(lower_decisive_lead(score - bound, target_lower["reviewMaximumLead"])
                        for bound in bounds.values())
            ) if target_lower else (
                score >= scores[source] + policy["photoRouting"]["minimumOwnCoreLead"]
                and all(score >= other + margin for folder, other in scores.items() if folder != destination)
                and all(score >= bound + bound_margin for bound in bounds.values())
            )
            if decisive:
                if _same_source_singleton_review_eligible(
                    candidate, destination, {"scores": scores, **rival_evidence},
                    rival_cores, rival_references, policy,
                ):
                    return {
                        **base, **rival_evidence, "status": "hold", "decision": result,
                        "scores": scores, "namedReviewEligible": True,
                        "reason": "same-source provisional singleton requires named Review",
                    }
                return {**base, **rival_evidence, "status": "rival", "destination": destination,
                        "decision": result, "scores": scores}
        held = {**base, **rival_evidence, "status": "hold", "decision": result, "scores": scores,
                "reason": "trusted source did not independently qualify for its asserted identity"}
        applicable_rivals = {folder: core for folder, core in rival_cores.items() if folder not in same_source}
        if _named_gallery_nonvoting_eligible(candidate, held, applicable_rivals, policy):
            held["namedGalleryNonvotingEligible"] = True
        elif _named_review_eligible(candidate, held, applicable_rivals, policy):
            held["namedReviewEligible"] = True
        return held

    rejected_candidates = {}
    protected_initial, protection_reassessments, protection_conflicts = {}, {}, {}
    iteration = 0
    while remaining:
        iteration += 1
        rejected = []
        for photo_id, candidate in sorted(remaining.items()):
            decision = assess(candidate)
            if assessment_trace is not None:
                assessment_trace.append({
                    "iteration": iteration, "photoId": photo_id, "sourceFolder": candidate["sourceFolder"],
                    "status": decision["status"], "reason": decision.get("reason"),
                    "scores": decision.get("scores", {}),
                    "unavailableRivals": decision.get("unavailableRivals", []),
                    "unavailableRivalScoreBounds": decision.get("unavailableRivalScoreBounds", {}),
                    "sameSourceProvisionalScores": decision.get("sameSourceProvisionalScores", {}),
                })
            if iteration == 1 and decision.get("trustedInitialProtection"):
                protected_initial[photo_id] = decision
            elif photo_id in protected_initial and decision["status"] != "supported":
                # Later rounds audit a protected photo; they never release or withdraw it.
                protection_reassessments[photo_id] = decision
                home = candidate["sourceFolder"]
                scores = decision.get("scores", {})
                home_score = scores.get(home)
                conflicting_rival = any(
                    folder != home and score >= policy["scoreBands"]["yellow"]["minimum"]
                    and (home_score is None or score >= home_score)
                    for folder, score in scores.items()
                )
                if decision["status"] == "rival" or decision.get("unavailableRivals") or conflicting_rival:
                    protection_conflicts[photo_id] = decision
                decision = {
                    **protected_initial[photo_id],
                    "reason": "initially supported core voter protected during intake reassessment",
                }
            elif photo_id in protected_initial:
                decision = {
                    **decision,
                    "trustedInitialProtection": protected_initial[photo_id]["trustedInitialProtection"],
                }
            elif _clear_lower_category_rival(candidate, decision, policy):
                decision = {
                    **decision,
                    "initialTrustedCoreClearRival": {
                        "homeFolder": candidate["sourceFolder"],
                        "destination": decision["destination"],
                        "reason": "clear orange-or-better rival exceeds the home score by the lower-category lead",
                    },
                }
            if photo_id in protection_reassessments:
                decision = {**decision, "intakeCoreProtectionReassessment": protection_reassessments[photo_id]}
            if photo_id in protection_conflicts:
                decision = {**decision, "intakeCoreProtectionConflict": protection_conflicts[photo_id]}
            decisions[photo_id] = decision
            if decision["status"] != "supported":
                rejected.append(photo_id)
        if not rejected:
            break
        retired_hashes = [remaining[photo_id]["sha256"] for photo_id in rejected]
        current, current_rows = normal_admission.refresh_references(
            current, current_rows, retire_ids=rejected, retire_sha256=retired_hashes,
            retire_measurement_sha256=[remaining[photo_id]["measurementSha256"] for photo_id in rejected],
        )
        for photo_id in rejected:
            rejected_candidates[photo_id] = remaining.pop(photo_id)
    while rejected_candidates and remaining:
        restored = False
        anchored_sources = {candidate["sourceFolder"] for candidate in remaining.values()}
        for photo_id, candidate in sorted(rejected_candidates.items()):
            if candidate["sourceFolder"] not in anchored_sources or assess(candidate)["status"] != "supported":
                continue
            withheld = [row for other, row in rejected_candidates.items() if other != photo_id]
            trial, trial_rows = normal_admission.refresh_references(
                cores, references, retire_ids=[row["photoId"] for row in withheld],
                retire_sha256=[row["sha256"] for row in withheld],
                retire_measurement_sha256=[row["measurementSha256"] for row in withheld],
            )
            previous, previous_rows = current, current_rows
            current, current_rows = trial, trial_rows
            voters = {**remaining, photo_id: candidate}
            joint = {key: assess(row) for key, row in sorted(voters.items())}
            if all(row["status"] == "supported" for row in joint.values()):
                prior = decisions[photo_id]
                remaining[photo_id] = rejected_candidates.pop(photo_id)
                for key, decision in joint.items():
                    existing = decisions[key]
                    restored_prior = prior if key == photo_id else existing.get("priorAssessment")
                    decisions[key] = {
                        **decision,
                        **({"trustedInitialProtection": protected_initial[key]["trustedInitialProtection"]}
                           if key in protected_initial else {}),
                        **({"priorAssessment": restored_prior, "jointAssessmentPhotoIds": sorted(voters)}
                           if restored_prior is not None else {}),
                        **({"intakeCoreProtectionReassessment": protection_reassessments[key]}
                           if key in protection_reassessments else {}),
                        **({"intakeCoreProtectionConflict": protection_conflicts[key]}
                           if key in protection_conflicts else {}),
                    }
                restored = True
                break
            current, current_rows = previous, previous_rows
        if not restored:
            break
    for photo_id, candidate in sorted(rejected_candidates.items()):
        if photo_id in protected_initial:
            # A protected first-pass disposition is final; it is not re-scored for placement.
            continue
        decision = assess(candidate)
        prior = decisions[photo_id]
        source = candidate["sourceFolder"]
        if (prior["status"] == "rival"
                and set(decision.get("unavailableRivals", ())) == {source}):
            frozen, rows = normal_admission.refresh_references(
                current, current_rows, retire_ids=[photo_id], retire_sha256=[candidate["sha256"]],
                retire_measurement_sha256=[candidate["measurementSha256"]],
            )
            target = prior["destination"]
            if target in frozen and ((set(cores) - set(frozen)) | set(unavailable_cores)) == {source}:
                assessed = {
                    **candidate, "sourceFolder": "Various", "sourceBucket": "Pool",
                    "rebaseCandidate": False, "referenceQualityEligible": False,
                }
                report = normal_admission.two_round_plan(
                    api, [assessed], frozen, rows, settings, policy, names_taken, locked=locked,
                )
                outcomes = report["assignments"] + report["held"]
                if len(outcomes) != 1 or outcomes[0]["photoId"] != photo_id:
                    raise ValueError(f"{photo_id}: trusted rival reassessment did not produce exactly one decision")
                result = outcomes[0]
                vector = np.asarray(candidate["vector"], dtype=float)
                scores = {
                    folder: float(np.clip(vector @ core["vector"], -1., 1.))
                    for folder, core in frozen.items()
                }
                own_score = prior["scores"][source]
                target_lower = lower_photo_route(policy, target.split("/", 1)[0])
                margin = policy["categoryPolicies"][target.split("/", 1)[0]]["photoRouteMargin"]
                decisive = (
                    scores[target] >= target_lower["minimum"]
                    and all(lower_decisive_lead(scores[target] - other, target_lower["reviewMaximumLead"])
                            for folder, other in scores.items() if folder != target)
                    and lower_decisive_lead(scores[target] - own_score, target_lower["reviewMaximumLead"])
                ) if target_lower else (
                    scores[target] >= own_score + max(
                        margin, policy["photoRouting"]["minimumOwnCoreLead"])
                    and all(scores[target] >= other + margin for folder, other in scores.items()
                            if folder != target)
                )
                if result.get("destination") == target and not result.get("reviewDestination") and decisive:
                    decision = {
                        "photoId": photo_id, "sourceFolder": source, "status": "rival",
                        "destination": target, "decision": result, "scores": scores,
                        "ownScoreAtPriorAssessment": own_score,
                        "reason": "clear rival revalidated against remaining independent references",
                        **({
                            "initialTrustedCoreClearRival": {
                                "homeFolder": source, "destination": target,
                                "reason": "clear orange-or-better rival exceeds the prior home score by the lower-category lead",
                            },
                        } if target_lower else {}),
                    }
        if decision["status"] == "supported":
            decisions[photo_id] = {
                **decision, "status": "hold",
                "reason": "reassessment supports the source, but restoring its vote requires a new joint assessment",
                "priorAssessment": prior,
            }
            applicable_rivals = {
                folder: core for folder, core in rival_cores.items()
                if folder not in decision.get("sameSourceProvisionalScores", {})
            }
            if _named_gallery_nonvoting_eligible(candidate, decision, applicable_rivals, policy):
                decisions[photo_id]["namedGalleryNonvotingEligible"] = True
            elif _named_review_eligible(candidate, decision, applicable_rivals, policy):
                decisions[photo_id]["namedReviewEligible"] = True
        else:
            decisions[photo_id] = {**decision, "priorAssessment": prior}
    return [decisions[photo_id] for photo_id in sorted(decisions)]


def initial_photo_protection(source, scores, policy):
    """Return run-local protection when a trusted photo's own score is orange or better."""
    score = scores.get(source)
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not np.isfinite(score):
        return None
    bands = policy["scoreBands"]
    band = next((name for name in ("green", "yellow", "orange") if score >= bands[name]["minimum"]), None)
    if band is None:
        return None
    return {"homeFolder": source, "ownScore": float(score), "band": band}


def _named_review_eligible(candidate, assessment, cores, policy):
    """Keep uncertain asserted photos nonvoting in their named Review when rivals are not yellow."""
    from . import rejections

    source = candidate["sourceFolder"]
    scores = assessment.get("scores", {})
    bounds = assessment.get("unavailableRivalScoreBounds", {})
    if (
        source.split("/", 1)[0] not in ("Models", "Prospects", "Potentials")
        or not candidate.get("qualityEligible")
        or any(candidate.get(key) for key in (
            "protected", "workflowSelected", "identityProtected", "explicitReviewPlacement",
            "rejectionMetadataStale",
        ))
        or source in rejections.excluded_folders([candidate], cores)
        or source not in scores
        or set(cores) - set(scores) - set(bounds)
        or scores[source] < policy["scoreBands"]["orange"]["minimum"]
    ):
        return False
    yellow = policy["scoreBands"]["yellow"]["minimum"]
    from .policy import lower_decisive_lead, lower_photo_route

    lower = lower_photo_route(policy, source.split("/", 1)[0])
    if lower:
        return all(not lower_decisive_lead(score - scores[source], lower["reviewMaximumLead"])
                   for folder, score in scores.items() if folder != source) and all(
            not lower_decisive_lead(score - scores[source], lower["reviewMaximumLead"])
            for score in bounds.values()
        )
    return all(score < yellow for folder, score in scores.items() if folder != source) and all(
        score < yellow for score in bounds.values()
    )


def _clear_lower_category_rival(candidate, assessment, policy):
    from .policy import lower_decisive_lead, lower_photo_route

    source = candidate["sourceFolder"]
    lower = lower_photo_route(policy, source.split("/", 1)[0])
    if lower is None or assessment.get("status") != "rival":
        return False
    destination = assessment.get("destination")
    scores = assessment.get("scores", {})
    home_score = scores.get(source, assessment.get("ownScoreAtPriorAssessment"))
    rival_score = scores.get(destination)
    return (
        destination in scores and home_score is not None and rival_score is not None
        and rival_score >= lower["minimum"]
        and lower_decisive_lead(rival_score - home_score, lower["reviewMaximumLead"])
    )


def _initial_core_close_rival_review(candidate, assessment, policy):
    """Validate a previously clear release that became a close nonvoting Review."""
    from .policy import lower_decisive_lead, lower_photo_route

    source = candidate["sourceFolder"]
    lower = lower_photo_route(policy, source.split("/", 1)[0])
    prior = assessment.get("priorAssessment") or {}
    marker = prior.get("initialTrustedCoreClearRival") or {}
    decision = assessment.get("decision") or {}
    scores = assessment.get("scores") or {}
    if (
        lower is None or assessment.get("status") != "hold"
        or not candidate.get("qualityEligible")
        or any(candidate.get(key) for key in (
            "protected", "workflowSelected", "manualIdentityProtected", "identityProtected",
            "explicitReviewPlacement", "rejectionMetadataStale", "rejectedPersonIds",
        ))
        or assessment.get("unavailableRivals") or assessment.get("unavailableRivalScoreBounds")
        or marker.get("homeFolder") != source or marker.get("destination") != prior.get("destination")
        or not _clear_lower_category_rival(candidate, prior, policy)
        or decision.get("normalAdmission") is not True or decision.get("preserveStaged") is not False
        or not isinstance(decision.get("referenceVersion"), str)
        or not re.fullmatch(r"[0-9a-f]{64}", decision["referenceVersion"])
        or source not in scores or len(scores) < 3
        or any(not isinstance(folder, str) or not folder
               or isinstance(score, bool) or not isinstance(score, (int, float))
               or not np.isfinite(score) or not -1 <= score <= 1
               for folder, score in scores.items())
        or scores[source] >= lower["minimum"]
    ):
        return False
    routing = decision.get("routingEvidence") or {}
    winner = routing.get("winner")
    review_path = decision.get("reviewDestination")
    if (not isinstance(winner, str) or winner == source or winner not in scores
            or lower_photo_route(policy, winner.split("/", 1)[0]) is None
            or review_path != winner + "/review"
            or winner in assessment.get("sameSourceProvisionalScores", {})
            or isinstance(routing.get("score"), bool)
            or not isinstance(routing.get("score"), (int, float))
            or not np.isfinite(routing["score"])
            or not np.isclose(routing["score"], scores[winner], rtol=0., atol=1e-12)):
        return False
    other_rivals = [
        score for folder, score in scores.items()
        if folder != source and folder != winner
        and lower_photo_route(policy, folder.split("/", 1)[0]) is not None
    ]
    return (
        scores[winner] >= lower["minimum"]
        and scores[winner] >= max(scores.values())
        and bool(other_rivals) and max(other_rivals) >= lower["minimum"]
        and not lower_decisive_lead(scores[winner] - max(other_rivals), lower["reviewMaximumLead"])
    )


def _named_gallery_nonvoting_eligible(candidate, assessment, cores, policy):
    from .policy import lower_decisive_lead, lower_photo_route

    source = candidate["sourceFolder"]
    lower = lower_photo_route(policy, source.split("/", 1)[0])
    if lower:
        scores = assessment.get("scores", {})
        bounds = assessment.get("unavailableRivalScoreBounds", {})
        return (
            candidate.get("sourceBucket") == "Gallery"
            and _named_review_eligible(candidate, assessment, cores, policy)
            and all(lower_decisive_lead(scores[source] - score, lower["reviewMaximumLead"])
                    for folder, score in scores.items() if folder != source)
            and all(lower_decisive_lead(scores[source] - score, lower["reviewMaximumLead"])
                    for score in bounds.values())
        )
    return (
        candidate.get("sourceBucket") == "Gallery"
        and _named_review_eligible(candidate, assessment, cores, policy)
    )


def hold_new_settle_support(candidate, assessment, cores, policy):
    """Keep new post-settle support nonvoting until a joint assessment confirms it."""
    from . import rejections
    from .policy import lower_decisive_lead, lower_photo_route

    if assessment.get("status") != "supported":
        raise ValueError("post-settle hold requires a supported assessment")
    held = {
        **assessment, "status": "hold",
        "reason": "post-settle support requires a new joint source assessment",
    }
    rivals = {
        folder: core for folder, core in cores.items()
        if folder not in held.get("sameSourceProvisionalScores", {})
    }
    source = candidate["sourceFolder"]
    lower = lower_photo_route(policy, source.split("/", 1)[0])
    scores = held.get("scores", {})
    decision = held.get("decision") or {}
    routing = decision.get("routingEvidence") or {}
    if (
        lower and candidate.get("qualityEligible")
        and not any(candidate.get(key) for key in (
            "protected", "workflowSelected", "identityProtected", "explicitReviewPlacement",
            "rejectionMetadataStale",
        ))
        and not held.get("unavailableRivals") and not held.get("unavailableRivalScoreBounds")
        and not held.get("sameSourceProvisionalScores")
        and set(scores) == set(cores) and scores
        and all(isinstance(score, (int, float)) and not isinstance(score, bool)
                and np.isfinite(score) and -1 <= score <= 1 for score in scores.values())
        and decision.get("normalAdmission") is True and not decision.get("preserveStaged")
        and isinstance(decision.get("referenceVersion"), str)
        and re.fullmatch(r"[0-9a-f]{64}", decision["referenceVersion"])
    ):
        ordered = sorted(scores, key=lambda folder: (-scores[folder], folder))
        winner = ordered[0]
        lead = scores[winner] - scores[ordered[1]] if len(ordered) > 1 else float("inf")
        close = not lower_decisive_lead(lead, lower["reviewMaximumLead"])
        target = source if close and source in scores and scores[source] >= lower["minimum"] and (
            not lower_decisive_lead(scores[winner] - scores[source], lower["reviewMaximumLead"])
        ) else winner
        if (
            lower_photo_route(policy, winner.split("/", 1)[0])
            and scores[winner] >= lower["minimum"]
            and routing.get("winner") == winner
            and isinstance(routing.get("score"), (int, float))
            and not isinstance(routing.get("score"), bool)
            and np.isclose(routing["score"], scores[winner], rtol=0., atol=1e-12)
            and target not in rejections.excluded_folders([candidate], cores)
        ):
            held["postSettleNonvotingPlacement"] = {
                "destination": target, "bucket": "review" if close else "gallery",
            }
            return held
    if _named_gallery_nonvoting_eligible(candidate, held, rivals, policy):
        held["namedGalleryNonvotingEligible"] = True
    elif _named_review_eligible(candidate, held, rivals, policy):
        held["namedReviewEligible"] = True
    return held


def _same_source_singleton_rival(candidate, rival, cores, references):
    core = cores.get(rival, {})
    rows = references.get(rival, [])
    source = candidate.get("sourceFolder")
    return (
        bool(source) and core.get("mode") == "joint-proposal" and len(rows) == 1
        and core.get("corePhotoIds") == [rows[0].get("photoId")]
        and rows[0].get("sourceFolder") == source
        and all(candidate.get(key) and rows[0].get(key)
                and candidate[key] != rows[0][key]
                for key in ("photoId", "sha256", "measurementSha256"))
    )


def _same_source_singleton_review_eligible(candidate, rival, assessment, cores, references, policy):
    """Keep an asserted photo nonvoting when its only yellow rival is its own provisional singleton."""
    if not _same_source_singleton_rival(candidate, rival, cores, references):
        return False
    filtered = {
        **assessment,
        "scores": {folder: score for folder, score in assessment.get("scores", {}).items() if folder != rival},
    }
    return _named_review_eligible(candidate, filtered, {
        folder: value for folder, value in cores.items() if folder != rival
    }, policy)


def trusted_red_candidates(candidates, assessments, cores, references, policy):
    """Identify held trusted sources that are independently red against current cores."""
    from . import normal_admission

    shape = normal_admission._validate_red_references(cores, references)
    if shape is None:
        return []
    by_id = {row["photoId"]: row for row in candidates}
    if len(by_id) != len(candidates) or len(assessments) != len(by_id):
        raise ValueError("trusted red assessment requires one candidate and assessment per photo")
    if {row["photoId"] for row in assessments} != set(by_id):
        raise ValueError("trusted red assessment does not cover its candidates")
    sources = defaultdict(int)
    measurements = defaultdict(int)
    for candidate in candidates:
        sources[candidate["sha256"]] += 1
        measurements[candidate["measurementSha256"]] += 1
    selected = []
    for assessment in sorted(assessments, key=lambda row: row["photoId"]):
        candidate = by_id[assessment["photoId"]]
        home = candidate["sourceFolder"]
        if (assessment["status"] != "hold" or home not in cores
                or home.split("/", 1)[0] in CAST
                or not candidate.get("qualityEligible")
                or any(candidate.get(key) for key in (
                    "protected", "workflowSelected", "identityProtected", "explicitReviewPlacement",
                    "rejectionMetadataStale", "rejectedPersonIds",
                ))
                or sources[candidate["sha256"]] != 1
                or measurements[candidate["measurementSha256"]] != 1):
            continue
        vector = np.asarray(candidate["vector"], dtype=float)
        if (vector.shape != shape or not np.isfinite(vector).all()
                or not np.isclose(np.linalg.norm(vector), 1.)):
            raise ValueError(f'{candidate["photoId"]}: trusted red candidate has an invalid vector')
        # A same-content reference elsewhere cannot be safely retired as this source.
        if any(
            ref["photoId"] != candidate["photoId"] and (
                ref["sha256"] == candidate["sha256"]
                or ref.get("measurementSha256") == candidate["measurementSha256"]
            )
            for rows in references.values() for ref in rows
        ):
            continue
        independent, independent_rows = normal_admission.refresh_references(
            cores, references, retire_ids=[candidate["photoId"]],
            retire_sha256=[candidate["sha256"]],
            retire_measurement_sha256=[candidate["measurementSha256"]],
        )
        if set(independent) != set(cores):
            continue
        own = float(np.clip(vector @ independent[home]["vector"], -1., 1.))
        if own >= policy["scoreBands"]["orange"]["minimum"]:
            continue
        rivals = [float(np.clip(vector @ core["vector"], -1., 1.))
                  for folder, core in independent.items() if folder != home]
        selected.append({
            "photoId": candidate["photoId"], "sourceFolder": home,
            "sourceSha256": candidate["sha256"], "measurementSha256": candidate["measurementSha256"],
            "ownScore": own, "bestRivalScore": max(rivals) if rivals else None,
            "referenceVersion": normal_admission.context(independent, independent_rows, policy)["referenceVersion"],
        })
    return selected


def plan_trusted_red_sources(api, candidates, assessments, rows, measurement_hashes,
                             cores, references, settings, policy, names_taken, *, locked=False):
    """Plan red releases after the caller verifies every source and measurement binding."""
    from . import normal_admission

    evidence = trusted_red_candidates(candidates, assessments, cores, references, policy)
    by_id = {row["photoId"]: row for row in candidates}
    sources = {row["photoId"]: row for row in rows if row.get("trustedSource")}
    if len(sources) != sum(bool(row.get("trustedSource")) for row in rows):
        raise ValueError("trusted red routing requires unique named source IDs")
    if set(measurement_hashes) != {row["source"] for row in rows}:
        raise ValueError("trusted red routing requires the complete measurement inventory")
    source_counts, measurement_counts = defaultdict(int), defaultdict(int)
    for row in rows:
        measurement = measurement_hashes[row["source"]]
        if not isinstance(measurement, str) or not re.fullmatch(r"[0-9a-f]{64}", measurement):
            raise ValueError(f'{row["source"]}: invalid trusted red measurement binding')
        source_counts[row["sourceHash"]] += 1
        measurement_counts[measurement] += 1
    pending, bindings, excluded = [], [], []
    for item in evidence:
        photo_id = item["photoId"]
        row, candidate = sources.get(photo_id), by_id[photo_id]
        if (row is None or row["owner"] != candidate["sourceFolder"]
                or row["sourceHash"] != item["sourceSha256"]
                or measurement_hashes[row["source"]] != item["measurementSha256"]):
            raise ValueError(f"{photo_id}: trusted red source differs from its assessment")
        if source_counts[row["sourceHash"]] != 1 or measurement_counts[item["measurementSha256"]] != 1:
            excluded.append({
                "photoId": photo_id,
                "reason": "source or prepared measurement is shared with another inventory entry",
            })
            continue
        pending.append({
            **candidate, "sourceBucket": "Pool", "regroupReview": True, "rebaseCandidate": True,
            "redRelease": True, "detachedOutlier": True, "trustedNamedSource": row["source"],
            "releaseStandardName": row["standardName"],
        })
        bindings.append({
            "photoId": photo_id, "currentPath": row["source"], "sha256": row["sourceHash"],
            "trustedSourceFolder": row["owner"], "measurementSha256": item["measurementSha256"],
        })
    result = normal_admission.two_round_plan(
        api, pending, cores, references, settings, policy, names_taken,
        locked=locked, released_bindings=bindings, allow_reference_growth=False,
    )
    return {"evidence": evidence, "bindings": bindings, "excluded": excluded, "result": result}


def trusted_core_conflict_evidence(assessment):
    """Return displayable rival evidence, or None when a conflict is unsafe to publish."""
    conflict = assessment.get("intakeCoreProtectionConflict")
    if (not isinstance(conflict, dict) or conflict.get("unavailableRivals")
            or conflict.get("unavailableRivalScoreBounds")):
        return None
    home = assessment.get("sourceFolder")
    scores = conflict.get("scores")
    decision = conflict.get("decision") or {}
    version = decision.get("referenceVersion")
    reason = conflict.get("reason") or decision.get("reason")
    if (conflict.get("photoId") != assessment.get("photoId")
            or conflict.get("sourceFolder") != home
            or not isinstance(home, str) or not home
            or not isinstance(scores, dict) or home not in scores or len(scores) < 2
            or not isinstance(version, str) or not re.fullmatch(r"[0-9a-f]{64}", version)
            or not isinstance(reason, str) or not reason
            or any(not isinstance(folder, str) or not folder
                   or isinstance(score, bool) or not isinstance(score, (int, float))
                   or not np.isfinite(score) or not -1 <= score <= 1
                   for folder, score in scores.items())):
        return None
    return {"homeFolder": home, "scores": dict(scores), "referenceVersion": version, "reason": reason}


def trusted_core_conflict_blockers(continuity, assessments):
    by_id = {row["photoId"]: row for row in assessments}
    return [
        photo_id for photo_id in continuity["conflictedPhotoIds"]
        if photo_id not in by_id or trusted_core_conflict_evidence(by_id[photo_id]) is None
    ]


def bind_trusted_review_choices(choices, candidates, cores, references):
    """Bind explicit Review decisions and remove their votes before assessment."""
    from . import normal_admission, rejections

    by_id = {row["photoId"]: row for row in candidates}
    if len(by_id) != len(candidates):
        raise ValueError("trusted Review choices require unique candidate IDs")
    selected, decisions = set(), []
    for choice in choices:
        if not isinstance(choice, dict) or set(choice) != {"photoId", "sourceSha256", "targetName"}:
            raise ValueError("trusted Review choice requires photoId, sourceSha256 and targetName")
        photo_id = choice["photoId"]
        digest = choice["sourceSha256"]
        target_name = choice["targetName"]
        if (not isinstance(photo_id, str) or photo_id in selected or photo_id not in by_id
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or not isinstance(target_name, str) or not target_name.strip()):
            raise ValueError("trusted Review choice is invalid, ambiguous or unavailable")
        selected.add(photo_id)
        candidate = by_id[photo_id]
        source = candidate["sourceFolder"]
        core = cores.get(source, {})
        measurement = candidate.get("measurementSha256")
        if (source.split("/", 1)[0] not in FORCEABLE
                or candidate.get("sha256") != digest
                or not isinstance(measurement, str)
                or not re.fullmatch(r"[0-9a-f]{64}", measurement)
                or core.get("trustedSourceHashes", {}).get(photo_id) != digest
                or core.get("trustedMeasurementHashes", {}).get(photo_id) != measurement
                or photo_id not in core.get("corePhotoIds", ())):
            raise ValueError(f"{photo_id}: Review choice does not bind an initial trusted voter")
        if any(candidate.get(key) for key in (
            "protected", "workflowSelected", "manualIdentityProtected",
            "explicitReviewPlacement", "rejectionMetadataStale",
        )):
            raise ValueError(f"{photo_id}: manual protection or decision blocks Review choice")
        if any(
            other["photoId"] != photo_id and (
                other.get("sha256") == digest or other.get("measurementSha256") == measurement
            )
            for other in candidates
        ) or any(
            row["photoId"] != photo_id and (
                row["sha256"] == digest or row.get("measurementSha256") == measurement
            )
            for rows in references.values() for row in rows
        ):
            raise ValueError(f"{photo_id}: Review choice has ambiguous source or measurement content")
        targets = [
            folder for folder in cores
            if folder.split("/", 1)[0] in FORCEABLE
            and folder.split("/", 1)[1].casefold() == target_name.strip().casefold()
        ]
        if len(targets) != 1 or targets[0] in rejections.excluded_folders([candidate], cores):
            raise ValueError(f"{photo_id}: Review target is unavailable, ambiguous or rejected")
        decisions.append({
            "photoId": photo_id, "sourceFolder": source, "status": "hold",
            "approvedReviewDestination": targets[0], "sourceSha256": digest,
            "measurementSha256": measurement,
            "reason": "explicitly approved nonvoting Review placement",
        })
    if not decisions:
        return decisions, cores, references
    reduced, remaining = normal_admission.refresh_references(
        cores, references, retire_ids=selected,
        retire_sha256=[item["sourceSha256"] for item in decisions],
        retire_measurement_sha256=[item["measurementSha256"] for item in decisions],
    )
    if set(reduced) != set(cores):
        raise ValueError("trusted Review choices leave an identity without a reference core")
    return sorted(decisions, key=lambda row: row["photoId"]), reduced, remaining


def require_unique_trusted_review_inventory(decisions, rows, measurement_hashes):
    """Prevent any other inventoried source or measurement from restoring a Review vote."""
    for decision in decisions:
        source = decision["source"]
        matches = [row for row in rows if row["source"] == source]
        if len(matches) != 1 or matches[0]["sourceHash"] != decision["sourceSha256"]:
            raise ValueError(f"{decision['photoId']}: Review source inventory changed")
        if measurement_hashes.get(source) != decision["measurementSha256"]:
            raise ValueError(f"{decision['photoId']}: Review measurement inventory changed")
        if any(
            row["source"] != source and (
                row["sourceHash"] == decision["sourceSha256"]
                or measurement_hashes.get(row["source"]) == decision["measurementSha256"]
            )
            for row in rows
        ):
            raise ValueError(f"{decision['photoId']}: Review source has an inventoried content alias")


def initial_trusted_core_continuity(trace, assessments, cores, *, candidates, policy):
    """Detect accepted initial core voters lost during the initial reassessment."""
    initial = {
        row["photoId"]: row for row in trace
        if row["iteration"] == 1 and row["status"] == "supported"
        and row["photoId"] in cores.get(row["sourceFolder"], {}).get("corePhotoIds", ())
    }
    final = {row["photoId"]: row for row in assessments}
    if set(initial) - set(final):
        raise ValueError("initial trusted core assessment lacks final voter dispositions")
    by_id = {row["photoId"]: row for row in candidates}
    if set(initial) - set(by_id):
        raise ValueError("initial trusted core lacks bound candidate measurements")
    released = {
        photo_id for photo_id in initial
        if _clear_lower_category_rival(by_id[photo_id], final[photo_id], policy)
    }
    review_released = {
        photo_id for photo_id in initial
        if _initial_core_close_rival_review(by_id[photo_id], final[photo_id], policy)
    }
    grouped = defaultdict(list)
    for photo_id, row in initial.items():
        if photo_id in released or photo_id in review_released:
            continue
        vector = np.asarray(by_id[photo_id]["vector"], dtype=float)
        if vector.ndim != 1 or not np.isfinite(vector).all() or not np.linalg.norm(vector):
            raise ValueError(f"{photo_id}: initial trusted core measurement is invalid")
        grouped[row["sourceFolder"]].append((photo_id, vector / np.linalg.norm(vector)))
    disconnected = {}
    for folder, members in grouped.items():
        if len(members) < 4:
            continue
        remaining = set(range(len(members)))
        components = []
        while remaining:
            pending = [min(remaining)]
            remaining.remove(pending[0])
            component = []
            while pending:
                index = pending.pop()
                component.append(index)
                neighbors = {
                    other for other in remaining
                    if float(members[index][1] @ members[other][1]) >= policy["scoreBands"]["orange"]["minimum"]
                }
                remaining.difference_update(neighbors)
                pending.extend(sorted(neighbors))
            if len(component) >= 2 and any(
                float(members[left][1] @ members[right][1]) >= policy["scoreBands"]["yellow"]["minimum"]
                for left, right in itertools.combinations(component, 2)
            ):
                components.append(sorted(members[index][0] for index in component))
        if len(components) >= 2:
            disconnected[folder] = sorted(components)
    return {
        "protectedPhotoIds": sorted(initial),
        "releasedToRivalPhotoIds": sorted(released),
        "releasedToRivalReviewPhotoIds": sorted(review_released),
        "lostPhotoIds": sorted(
            photo_id for photo_id in set(initial) - released - review_released
            if final[photo_id]["status"] != "supported"
        ),
        "conflictedPhotoIds": sorted(
            photo_id for photo_id in initial if final[photo_id].get("intakeCoreProtectionConflict")
        ),
        "disconnectedCoreGroups": disconnected,
    }


def assessed_trusted_sources(trusted, assessments, candidates):
    supported = {row["photoId"] for row in assessments if row["status"] == "supported"}
    sources = {
        folder: {photo_id: digest for photo_id, digest in entries.items() if photo_id in supported}
        for folder, entries in trusted.items()
    }
    protected = [
        row["photoId"] for row in candidates
        if row["photoId"] not in supported
        and (row.get("protected") or row.get("workflowSelected") or row.get("explicitReviewPlacement"))
    ]
    return sources, any(not entries for entries in sources.values()) or bool(protected)


def trusted_source_moves(rows, assessments, cores, reference_version, prefixes, naming_digest, *, policy, blocked=False):
    """Resolve supplied photos to supported identity, clear rival, or nonvoting Review."""
    from tools.art import originals
    from . import seeded_folders
    from .policy import lower_decisive_lead, lower_photo_route

    by_id = {row["photoId"]: row for row in assessments}
    moves = []
    for row in rows:
        if not row.get("trustedSource"):
            continue
        assessment = by_id[row["photoId"]]
        assessment_status = assessment["status"]
        status = assessment_status if not blocked else "supported"
        rival_review = False
        if status == "rival" and assessment["destination"].split("/", 1)[0] in ("Models", "Prospects", "Potentials"):
            score = assessment.get("scores", {}).get(assessment["destination"])
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not np.isfinite(score) or not -1 <= score <= 1:
                raise ValueError(f'{row["photoId"]}: trusted rival lacks a valid score')
            lower = lower_photo_route(policy, assessment["destination"].split("/", 1)[0])
            if lower and score < lower["minimum"]:
                raise ValueError(f'{row["photoId"]}: trusted rival is below its Gallery floor')
            if lower:
                routing = assessment.get("decision", {}).get("routingEvidence", {})
                lead = routing.get("margin")
                rival_review = not (
                    routing.get("winner") == assessment["destination"]
                    and isinstance(lead, (int, float)) and not isinstance(lead, bool)
                    and np.isfinite(lead)
                    and lower_decisive_lead(lead, lower["reviewMaximumLead"])
                    and isinstance(routing.get("score"), (int, float))
                    and not isinstance(routing.get("score"), bool)
                    and np.isclose(routing["score"], score, rtol=0., atol=1e-12)
                )
            else:
                rival_review = score < policy["scoreBands"]["green"]["minimum"]
        gallery_nonvoting = (
            status == "hold" and row["bucket"] == "gallery"
            and assessment.get("namedGalleryNonvotingEligible") is True
        )
        post_settle = assessment.get("postSettleNonvotingPlacement") if status == "hold" else None
        decision = assessment.get("decision", {})
        review_path = decision.get("reviewDestination")
        review_target = None
        if (status == "hold" and not gallery_nonvoting and not assessment.get("approvedReviewDestination")
                and assessment.get("namedReviewEligible") is not True and isinstance(review_path, str)
                and review_path.endswith("/review") and decision.get("preserveStaged") is False
                and decision.get("normalAdmission") is True and decision.get("referenceVersion")
                and not assessment.get("unavailableRivals") and not assessment.get("unavailableRivalScoreBounds")):
            target = review_path[:-len("/review")]
            score = assessment.get("scores", {}).get(target)
            if (target in cores and target.split("/", 1)[0] in ("Models", "Prospects", "Potentials")
                    and target not in assessment.get("sameSourceProvisionalScores", {})
                    and decision.get("routingEvidence", {}).get("winner") == target
                    and isinstance(score, (int, float)) and not isinstance(score, bool)
                    and np.isfinite(score)
                    and (lower_photo_route(policy, target.split("/", 1)[0]) or {
                        "minimum": policy["scoreBands"]["yellow"]["minimum"]
                    })["minimum"] <= score <= 1):
                review_target = target
        if not blocked and assessment.get("initialTrustedCoreReviewRelease") and not review_target:
            raise ValueError(f'{row["photoId"]}: initial core Review target is no longer available')
        if status == "supported" or gallery_nonvoting:
            destination = (pathlib.PurePosixPath(row["owner"]) / row["bucket"] / row["standardName"]).as_posix()
        else:
            target = (
                assessment["destination"] if status == "rival" else
                assessment["approvedReviewDestination"] if assessment.get("approvedReviewDestination") else
                post_settle["destination"] if post_settle else
                row["owner"] if assessment.get("namedReviewEligible") is True else
                review_target if review_target else "Various"
            )
            if assessment.get("approvedReviewDestination") and (
                status != "hold" or target not in cores or assessment.get("sourceSha256") != row["sourceHash"]
            ):
                raise ValueError(f'{row["photoId"]}: approved Review placement is no longer bound')
            bucket = post_settle["bucket"] if post_settle else (
                "gallery" if status == "rival" and not rival_review else "review"
            )
            name = originals.standard_name(
                row["standardName"], originals.prefix_of(target.split("/")[-1]), known=prefixes,
                digest=naming_digest(row["photoId"]),
            )
            destination = (pathlib.PurePosixPath(target) / bucket / name).as_posix()
        move_reference_version = reference_version
        cast_supported = (
            status == "supported" and not blocked
            and row["owner"].split("/", 1)[0] in CAST and row["bucket"] == "gallery"
        )
        if status == "rival" or cast_supported or review_target or post_settle:
            move_reference_version = assessment["decision"].get("referenceVersion")
            if not move_reference_version:
                raise ValueError(f'{row["photoId"]}: trusted decision lacks its independent reference version')
        move = {
            "photoId": row["photoId"], "source": row["source"], "sha256": row["sourceHash"],
            "destination": destination, "normalAdmission": True, "referenceVersion": move_reference_version,
            "referenceEligible": (assessment_status == "supported"
                                  and row["photoId"] in cores[row["owner"]]["corePhotoIds"]),
            "reason": (
                "publication blocked; supplied photo retained provisionally for planning"
                if blocked and assessment_status != "supported" else
                "plausible supplied photo retained in its named Gallery without a reference vote"
                if gallery_nonvoting else
                "independently supported supplied photo retained in its named identity" if status == "supported" else
                "lower-scoring rival match held for nonvoting Review" if rival_review else
                "supplied photo independently matched a clear rival" if status == "rival" else
                "post-settle independent score placement; excluded from trusted references"
                if post_settle else
                "explicitly approved Review placement; excluded from trusted references"
                if assessment.get("approvedReviewDestination") else
                "uncertain supplied photo retained in its named Review; excluded from trusted references"
                if assessment.get("namedReviewEligible") is True else
                "independently assessed named match held for nonvoting Review" if review_target else
                "supplied photo requires identity review; excluded from trusted references"
            ),
        }
        if seeded_folders.is_direct_named_source(row["source"]):
            move["directNamedIntakeSource"] = True
        if status == "supported" or gallery_nonvoting:
            move["trustedNamedIntake"] = True
            if (not blocked and move["referenceEligible"]
                    and row["owner"].split("/", 1)[0] not in CAST):
                source_bindings = cores[row["owner"]].get("trustedSourceHashes", {})
                measurement_bindings = cores[row["owner"]].get("trustedMeasurementHashes", {})
                measured = measurement_bindings.get(row["photoId"])
                if (source_bindings.get(row["photoId"]) != row["sourceHash"]
                        or not isinstance(measured, str)
                        or not re.fullmatch(r"[0-9a-f]{64}", measured)):
                    raise ValueError(f'{row["photoId"]}: trusted voter lacks source and measurement bindings')
                move["trustedSourceVote"] = {
                    "sourceSha256": row["sourceHash"], "measurementSha256": measured,
                    "referenceVersion": move_reference_version,
                }
                if assessment.get("intakeCoreProtectionConflict"):
                    conflict = trusted_core_conflict_evidence(assessment)
                    if conflict is None:
                        raise ValueError(f'{row["photoId"]}: protected conflict lacks displayable rival evidence')
                    move["trustedCoreConflict"] = conflict
            if cast_supported:
                decision = assessment["decision"]
                if (decision.get("castAdmission") or {}).get("mode") != "supported-gallery":
                    raise ValueError(f'{row["photoId"]}: trusted cast Gallery lacks independent admission')
                for key in ("castAdmission", "routingEvidence", "destinationType", "supportPhotoIds"):
                    if key in decision:
                        move[key] = decision[key]
        elif status == "rival":
            decision = assessment["decision"]
            for key in ("castAdmission", "routingEvidence", "destinationType", "supportPhotoIds"):
                if key in decision and not (rival_review and key == "destinationType"):
                    move[key] = decision[key]
        elif review_target:
            move["routingEvidence"] = decision["routingEvidence"]
        moves.append(move)
    return moves


def same_name_remainders(result, selected_folders):
    selected = set(selected_folders)
    return [
        row for row in result["retained"]
        if row["sourceFolder"] in selected
        and (row.get("normalAdmission") is not True
             or row.get("destination") != row["sourceFolder"] or row.get("reviewDestination"))
    ]


def nonvoting_same_name_remainders(rows, selected_folders):
    selected = set(selected_folders)
    return [
        {
            "photoId": row["photoId"], "source": row["source"], "sourceFolder": row["owner"],
            "reason": "same-content nonvoting copy has no individual recovery decision",
        }
        for row in rows
        if not row.get("trustedSource") and row["owner"] in selected
    ]


def exact_supported_nonvoting(rows, active, result, selected_folders, catalog):
    """Identify copies of individually admitted originals without counting another vote."""
    selected = set(selected_folders)
    active_by_source = {row["source"]: row for row in active}
    references = defaultdict(list)
    for decision in result["retained"]:
        row = active_by_source.get(decision["source"])
        if (row and row["owner"] in selected and row["bucket"] == "gallery"
                and decision.get("normalAdmission") is True
                and decision.get("destination") == row["owner"] and not decision.get("reviewDestination")):
            references[(row["owner"], row["sourceHash"])].append(row)
    matches = []
    user_decisions = {
        photo_id for action in catalog.get("actions", ())
        if action.get("actor") == "user" for photo_id in action.get("photoIds", ())
    }
    anchors = {photo_id for person in catalog.get("people", {}).values()
               for photo_id in person.get("identityAnchors", ())}
    for row in rows:
        sources = references.get((row["owner"], row["sourceHash"]), [])
        if row.get("trustedSource") or row["owner"] not in selected or row["bucket"] != "gallery" or not sources:
            continue
        record = catalog.get("photos", {}).get(row["photoId"], {})
        membership = record.get("membership", {})
        person = catalog.get("people", {}).get(membership.get("personId")) if membership else None
        if (record.get("protected") or record.get("rejectedPersonIds") or row["photoId"] in user_decisions
                or row["photoId"] in anchors
                or membership.get("groupId") or membership and (not person or person.get("folder") != row["owner"])):
            continue
        reference = min(sources, key=lambda source: (source["source"], source["photoId"]))
        matches.append({
            "photoId": row["photoId"], "source": row["source"], "sourceFolder": row["owner"],
            "sha256": row["sourceHash"], "referencePhotoId": reference["photoId"],
            "referenceSource": reference["source"],
        })
    return sorted(matches, key=lambda row: (row["photoId"], row["source"]))


def require_publishable_same_name_remainders(plan):
    if "sameNameRemainders" not in plan and "sameNameRemainderPublicationBlocked" not in plan:
        return
    rows = plan.get("sameNameRemainders")
    blocked = plan.get("sameNameRemainderPublicationBlocked")
    splits = plan.get("sameNameRemainderSplits", [])
    if (not isinstance(rows, list) or type(blocked) is not bool or not isinstance(splits, list)
            or any(not isinstance(row, dict) or not isinstance(row.get("photoId"), str)
                   or not row["photoId"] or not isinstance(row.get("sourceFolder"), str) for row in rows)
            or any(not isinstance(row, dict) or not isinstance(row.get("sourceFolder"), str) for row in splits)
            or (not blocked and rows and
                {row["sourceFolder"] for row in rows} != {row["sourceFolder"] for row in splits})
            or (blocked and not rows) or (not rows and splits)):
        raise ValueError("same-name remainder evidence is malformed")
    if blocked:
        raise ValueError(
            "same-name identity contains photos not established as the trusted person; "
            "remainder renaming is not implemented: "
            + ", ".join(sorted(row["photoId"] for row in rows))
        )


def prepare_remainder_rename(root, catalog, cfg, folder, name):
    """Validate a generated remainder name and freeze its identity/history inputs."""
    from tools.art import originals

    root = pathlib.Path(root).resolve()
    if folder.split("/", 1)[0] not in FORCEABLE:
        raise ValueError(f"{folder}: fixed cast identities cannot be renamed as remainders")
    people = [
        person for person in catalog.get("people", {}).values()
        if person.get("folder") == folder and not person.get("mergedInto")
    ]
    if len(people) != 1:
        raise ValueError(f"{folder}: remainder requires one active catalogue identity")
    person = people[0]
    if person.get("namedIntake"):
        raise ValueError(f"{folder}: prior trusted-name provenance requires separate reconciliation")
    photo_ids = set()
    for bucket in ("gallery", "review"):
        for path in originals.images(root / pathlib.PurePosixPath(folder) / bucket):
            photo_id = metadata.photo_id_from_name(path.name)
            if not photo_id or photo_id in photo_ids:
                raise ValueError(f"{folder}: remainder inventory has unbindable or duplicate photo IDs")
            record = catalog.get("photos", {}).get(photo_id)
            if record and record.get("protected"):
                raise ValueError(f"{photo_id}: protected photo blocks remainder renaming")
            if record and record.get("contentSha256") != metadata.content_sha256(path):
                raise ValueError(f"{photo_id}: stale photo bytes block remainder renaming")
            photo_ids.add(photo_id)
    reason = _reclaim_blocker(catalog, person["id"], photo_ids)
    if reason:
        raise ValueError(f"{folder}: {reason}")
    action, reason = person_rename.decision(root, folder, person["id"], person, cfg)
    if not action:
        raise ValueError(f"{folder}: remainder name cannot be prepared: {reason}")
    action = {**action, "newName": name, "nameCorrection": "generated"}
    errors, plans = person_rename.validate({"actions": [action]}, root, catalog, cfg)
    if errors or len(plans) != 1:
        raise ValueError(f"{folder}: remainder name cannot be prepared: {'; '.join(errors)}")
    plan = plans[0]
    return {
        "action": action,
        "sourceFolder": folder,
        "destinationFolder": plan["destination"].relative_to(root).as_posix(),
        "personId": person["id"],
        "names": plan["names"],
        "history": plan["rename"],
    }


def prepare_remainder_renames(root, catalog, cfg, api, remainders, folders, *, reserved_names=()):
    """Prepare name/history evidence only; this does not authorize or stage a split."""
    taken = {name for _category, name, _path in folders} | set(reserved_names)
    for person in catalog.get("people", {}).values():
        taken.update(filter(None, (
            person.get("displayName"),
            (person.get("names") or {}).get("currentName"),
            pathlib.PurePosixPath(person.get("folder", "")).name,
        )))
    prepared, held = [], []
    for folder in sorted({row["sourceFolder"] for row in remainders}):
        name = api.invent_name("named-intake-remainder|" + folder, taken)
        if not isinstance(name, str) or name.casefold() in {item.casefold() for item in taken}:
            raise ValueError(f"{folder}: name generator returned an unavailable remainder name")
        try:
            plan = prepare_remainder_rename(root, catalog, cfg, folder, name)
        except (OSError, ValueError) as exc:
            held.append({"sourceFolder": folder, "reason": str(exc)})
        else:
            prepared.append(plan)
            taken.add(name)
    return {"prepared": prepared, "held": held}


def partition_selected_remainder(plan, rows, result, remainders, moves, archives, exact_matches=()):
    """Partition existing originals by individually assessed selected-recovery decisions."""
    folder = plan["sourceFolder"]
    remainder_sources = {row["source"] for row in remainders if row["sourceFolder"] == folder}
    dispositions = {move["source"] for move in moves} | set(archives)
    decisions = {row["source"]: row for row in result["retained"]}
    exact_by_source = {row["source"]: row for row in exact_matches}
    kept, displaced, outgoing = [], [], []
    originals = [
        row for row in rows
        if row["source"].startswith(folder + "/") and row["bucket"] in ("gallery", "review")
    ]
    for row in originals:
        source = row["source"]
        if source in dispositions:
            outgoing.append(source)
        elif source in remainder_sources:
            destination = (
                pathlib.PurePosixPath(plan["destinationFolder"]) / row["bucket"]
                / pathlib.PurePosixPath(source).name
            ).as_posix()
            displaced.append({
                "photoId": row["photoId"], "source": source, "destination": destination,
                "sha256": row["sourceHash"],
            })
        elif source in exact_by_source:
            kept.append({
                "photoId": row["photoId"], "source": source, "sha256": row["sourceHash"],
                "exactSupportedReference": exact_by_source[source],
            })
        else:
            decision = decisions.get(source)
            if (not decision or decision.get("normalAdmission") is not True or row["bucket"] != "gallery"
                    or decision.get("destination") != folder or decision.get("reviewDestination")):
                raise ValueError(f"{source}: no individually supported same-name Gallery decision")
            kept.append({"photoId": row["photoId"], "source": source, "sha256": row["sourceHash"]})
    if not displaced or remainder_sources != {row["source"] for row in displaced}:
        raise ValueError(f"{folder}: same-name remainder partition is incomplete")
    return {
        "keptTrustedPhotos": sorted(kept, key=lambda row: row["source"]),
        "displacedPhotos": sorted(displaced, key=lambda row: row["source"]),
        "otherDispositions": sorted(outgoing),
    }


def staged_remainder_catalog(root, catalog, cfg, splits, moves, archives):
    """Relabel existing identities in a private catalogue after checking their frozen partitions."""
    from tools.art import originals

    root = pathlib.Path(root).resolve()
    updated = copy.deepcopy(catalog)
    moves_by_source = {move["source"]: move for move in moves}
    if len(moves_by_source) != len(moves):
        raise ValueError("remainder staging requires unique move sources")
    seen_sources, seen_destinations = set(), set()
    for split in splits:
        folder = split["sourceFolder"]
        destination = split["destinationFolder"]
        if folder in seen_sources or destination.casefold() in seen_destinations:
            raise ValueError("remainder identities must have unique source and destination folders")
        seen_sources.add(folder)
        seen_destinations.add(destination.casefold())
        current = prepare_remainder_rename(root, catalog, cfg, folder, split["action"]["newName"])
        if any(split.get(key) != value for key, value in current.items()):
            raise ValueError(f"{folder}: remainder identity or name history changed since preview")
        partition = split["photoPartition"]
        kept, displaced, outgoing = (
            partition["keptTrustedPhotos"], partition["displacedPhotos"], partition["otherDispositions"],
        )
        entries = [row["source"] for row in kept + displaced] + list(outgoing)
        inventory = {
            path.relative_to(root).as_posix()
            for bucket in ("gallery", "review")
            for path in originals.images(root / pathlib.PurePosixPath(folder) / bucket)
        }
        if len(entries) != len(set(entries)) or set(entries) != inventory or not displaced:
            raise ValueError(f"{folder}: remainder partition does not cover its exact original inventory")
        for row in kept:
            move = moves_by_source.get(row["source"])
            if (not move or move["destination"] != row["source"] or move.get("membershipOnly") is not True
                    or move.get("preparationOnly") is not True or move.get("normalAdmission") is not True
                    or move["photoId"] != row["photoId"]
                    or move["sha256"] != row["sha256"]):
                raise ValueError(f"{row['source']}: trusted membership staging does not match preview")
        for row in displaced:
            move = moves_by_source.get(row["source"])
            if (not move or any(move.get(key) != row[key] for key in ("photoId", "source", "destination", "sha256"))
                    or move.get("normalAdmission") or move.get("castAdmission")):
                raise ValueError(f"{row['source']}: remainder move does not match preview")
        if any(source not in moves_by_source and source not in archives for source in outgoing):
            raise ValueError(f"{folder}: another planned disposition is missing")
        person = updated["people"][split["personId"]]
        person["folderHistory"].append(folder)
        person["folder"] = destination
        person["displayName"] = pathlib.PurePosixPath(destination).name
        person["names"] = copy.deepcopy(split["names"])
    metadata.validate_catalog(updated)
    return updated


def validate_basic_remainder_assets(root, cfg, splits):
    """Refuse assets whose split ownership is not yet staged by the FAST path."""
    from . import derivatives, retained_preparation

    root = pathlib.Path(root).resolve()
    plans = {}
    for split in splits:
        folder = split["sourceFolder"]
        owner = root / pathlib.PurePosixPath(folder)
        history = split["history"]["oldHistoryPath"]
        allowed = {
            row["source"] for row in (
                split["photoPartition"]["keptTrustedPhotos"] + split["photoPartition"]["displacedPhotos"]
            )
        } | set(split["photoPartition"]["otherDispositions"])
        if history:
            allowed.add((pathlib.PurePosixPath(folder) / history).as_posix())
        derivative_plan = derivatives.plan_remainder_split(root, split)
        retained_plan = retained_preparation.plan_remainder_split(root, cfg, split)
        plans[folder] = {"derivativePlan": derivative_plan, "retainedPlan": retained_plan}
        if derivative_plan is not None:
            allowed.add(derivative_plan["manifest"])
            allowed.update(row["path"] for row in derivative_plan["records"])
        allowed_directories = {owner / "gallery", owner / "review"}
        for relative in allowed:
            path = root / pathlib.PurePosixPath(relative)
            allowed_directories.update(parent for parent in path.parents if owner in parent.parents)
        for path in owner.rglob("*"):
            relative = path.relative_to(root).as_posix()
            if path.is_dir():
                if path not in allowed_directories:
                    raise ValueError(f"{relative}: remainder has unsupported auxiliary directory")
            elif not path.is_file() or relative not in allowed:
                raise ValueError(f"{relative}: remainder has unsupported auxiliary file")
    return plans


def remainder_history_paths(split):
    import people

    folder = split["sourceFolder"]
    state = split["history"]
    old_history = (
        (pathlib.PurePosixPath(folder) / state["oldHistoryPath"]).as_posix()
        if state["oldHistoryPath"] else None
    )
    trusted = (pathlib.PurePosixPath(folder) / "gallery"
               / f"z_{people.slug(pathlib.PurePosixPath(folder).name)}.txt").as_posix()
    displaced = (pathlib.PurePosixPath(split["destinationFolder"]) / state["newHistoryPath"]).as_posix()
    return old_history, trusted, displaced


def stage_remainder_histories(root, stage, splits):
    """Stage old and trusted identity histories and return the original history write set."""
    from .normal_transaction import safe

    root, stage = pathlib.Path(root).resolve(), pathlib.Path(stage).resolve()
    removed = {}
    for split in splits:
        folder = split["sourceFolder"]
        state = split["history"]
        old_history, trusted, displaced = remainder_history_paths(split)
        if old_history:
            before = base64.b64decode(state["oldHistoryBase64"], validate=True)
            if safe(root, old_history).read_bytes() != before:
                raise ValueError(f"{old_history}: remainder history changed since preview")
            removed[old_history] = metadata.content_sha256(safe(root, old_history))
        if trusted != old_history and (safe(root, trusted).exists() or safe(root, trusted).is_symlink()):
            raise ValueError(f"{trusted}: trusted history destination already exists")
        if safe(root, displaced).exists() or safe(root, displaced).is_symlink():
            raise ValueError(f"{displaced}: remainder history destination already exists")
        for relative, content in (
            (displaced, base64.b64decode(state["newHistoryBase64"], validate=True)),
            (trusted, f"name: {pathlib.PurePosixPath(folder).name}\n".encode("utf-8")),
        ):
            target = safe(stage, relative)
            if target.exists() or target.is_symlink():
                raise ValueError(f"{relative}: staged remainder history collides with another output")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    return removed


def _reclaim_blocker(catalog, person_id, photo_ids):
    person = catalog["people"][person_id]
    if person.get("protected") or person.get("identityAnchors"):
        return "old identity is protected or has identity anchors"
    if person.get("family") or any(
        other.get("family", {}).get("referencePersonId") == person_id
        or other.get("mergedInto") == person_id
        for other in catalog["people"].values()
    ):
        return "old identity has family or merged-identity dependencies"
    if any(group["personId"] == person_id for group in catalog.get("photoGroups", {}).values()):
        return "old identity has a photo group requiring separate reconciliation"
    for photo_id, record in catalog["photos"].items():
        if person_id in record.get("rejectedPersonIds", ()):
            return "old identity has recorded rejection decisions"
        if record.get("membership", {}).get("personId") == person_id and photo_id not in photo_ids:
            return "old identity has catalogue membership outside the recovered photos"
    return None


def plan_complete_reclaims(retired, moves, archives, bindings, catalog):
    """Propose continuity when every old original reaches one trusted Gallery.

    The caller must verify retained duplicate proofs against the library first.
    """
    move_by_source = {}
    for move in moves:
        source = move["source"]
        if source in move_by_source:
            raise ValueError(f"{source}: duplicate reclaim disposition")
        move_by_source[source] = move
    targets = set(bindings.values())
    complete, held = [], []
    for retirement in retired:
        source_folder = retirement["source"]
        dispositions = []
        recovered_source_ids, proposed_targets = set(), set()
        for photo in retirement["photos"]:
            source = photo["source"]
            archive = archives.get(source)
            move = move_by_source.get(archive["selectedSource"] if archive else source)
            if archive and move and move["photoId"] != archive.get("selectedPhotoId", archive["photoId"]):
                raise ValueError(f"{source}: archived photo and selected keeper differ")
            destination = pathlib.PurePosixPath(move["destination"]) if move else None
            owner = destination.parent.parent.as_posix() if destination else None
            if owner in targets:
                proposed_targets.add(owner)
            proof = archive.get("retainedDisplacedProof") if archive else None
            same_photo = bool(archive and move and (
                archive["sha256"] == move.get("sha256")
                or isinstance(proof, dict) and archive["photoId"] == move["photoId"]
                and proof.get("nativeSha256") == archive["sha256"]
                and proof.get("originalSha256") == move.get("sha256")
            ))
            supported = bool(
                move and destination.parent.name == "gallery"
                and (move.get("normalAdmission") or move.get("castAdmission"))
                and (move.get("castAdmission") or {}).get("mode") != "optimistic-gallery"
                and (not archive or isinstance(archive.get("sha256"), str)
                     and len(archive["sha256"]) == 64
                     and all(char in "0123456789abcdef" for char in archive["sha256"])
                     and same_photo)
            )
            if supported and archive:
                recovered_source_ids.add(archive["photoId"])
            dispositions.append((owner if supported and owner in targets else None,
                                 move["photoId"] if move else None))
        recovered_targets = {owner for owner, _photo_id in dispositions if owner}
        if not recovered_targets:
            if proposed_targets:
                held.append({"sourceFolder": source_folder,
                             "reason": "not every original was recovered to one trusted Gallery"})
            continue
        if len(recovered_targets) != 1 or any(owner not in recovered_targets for owner, _ in dispositions):
            held.append({"sourceFolder": source_folder,
                         "reason": "not every original was recovered to one trusted Gallery"})
            continue
        destination = next(iter(recovered_targets))
        if source_folder == destination:
            continue
        old_people = [
            person for person in catalog["people"].values()
            if person["folder"] == source_folder and not person.get("mergedInto")
        ]
        if len(old_people) != 1:
            held.append({"sourceFolder": source_folder,
                         "reason": "old folder has no unique active catalogue identity"})
            continue
        person_id = old_people[0]["id"]
        photo_ids = sorted({photo_id for _owner, photo_id in dispositions})
        reason = _reclaim_blocker(catalog, person_id, set(photo_ids) | recovered_source_ids)
        if reason:
            held.append({"sourceFolder": source_folder, "reason": reason})
            continue
        complete.append({
            "sourceFolder": source_folder, "sourcePersonId": person_id,
            "destinationFolder": destination, "photoIds": photo_ids,
        })
    return {"complete": complete, "held": held}


def apply_complete_reclaims(catalog, reclaims):
    """Retain old records as history and bind recovered photos to their source identity."""
    for reclaim in reclaims:
        source_id = reclaim["sourcePersonId"]
        source = catalog["people"].get(source_id)
        if not source or source.get("mergedInto") or source["folder"] != reclaim["sourceFolder"]:
            raise ValueError("complete reclaim source identity changed")
        matches = [
            person for person in catalog["people"].values()
            if person["folder"] == reclaim["destinationFolder"] and not person.get("mergedInto")
        ]
        if len(matches) != 1 or matches[0]["id"] == source_id:
            raise ValueError("complete reclaim has no unique destination identity")
        target_id = matches[0]["id"]
        reason = _reclaim_blocker(catalog, source_id, set())
        if reason:
            raise ValueError(f"complete reclaim refused: {reason}")
        for photo_id in reclaim["photoIds"]:
            membership = catalog["photos"].get(photo_id, {}).get("membership")
            if not membership or membership["personId"] != target_id or membership["status"] != "supported":
                raise ValueError(f"{photo_id}: reclaimed photo is not supported by the trusted identity")
            membership["sourcePersonIds"] = sorted(set(membership.get("sourcePersonIds", ())) | {source_id})
        source["mergedInto"] = target_id
    metadata.validate_catalog(catalog)


def source_evidence(photos, originals):
    """Return original-byte IDs and conflicting versions in one named folder."""
    from . import normal_import

    sources, hashes_by_id = [], defaultdict(set)
    for path, _bucket in photos:
        name = normal_import._arrival_name(path, originals, metadata)
        photo_id = metadata.photo_id_from_name(name)
        digest = metadata.content_sha256(path)
        sources.append((path, photo_id, digest))
        hashes_by_id[photo_id].add(digest)
    conflicts = {photo_id for photo_id, hashes in hashes_by_id.items() if len(hashes) > 1}
    return sources, conflicts


def clear_match(vectors, centroids, policy):
    """Merge-rule test of a named folder against identity cores.

    vectors: centred, normalised face vectors of the folder's usable photos; centroids: {folder: core vector}.
    Returns {"decision": "match"|"no-match"|"too-few", "best": [score, folder] | None, "rival": ... | None}.
    """
    rules = policy["identityActions"]
    if len(vectors) < rules["autoMergeMinimumIndependentPhotos"]:
        return {"decision": "too-few", "best": None, "rival": None, "photos": len(vectors)}
    mean = np.mean(vectors, axis=0)
    centre = mean / (np.linalg.norm(mean) or 1.0)
    ranked = sorted(((float(centre @ core), key) for key, core in centroids.items()), reverse=True)
    best_raw = ranked[0] if ranked else None
    rival_raw = ranked[1] if len(ranked) > 1 else None
    clear = (
        best_raw is not None and best_raw[0] >= rules["autoMergeMinimum"]
        and best_raw[0] - (rival_raw[0] if rival_raw else -1.0) >= rules["autoMergeMinimumMargin"]
    )
    best = list(best_raw) if best_raw else None
    rival = list(rival_raw) if rival_raw else None
    return {"decision": "match" if clear else "no-match", "best": best, "rival": rival, "photos": len(vectors)}


def _active(catalog):
    return {pid: p for pid, p in catalog["people"].items() if not p.get("mergedInto")}


def _current(person, folder):
    return (identity_names.snapshot(person, folder) or {}).get("currentName") or person["displayName"]


def _manifest(row):
    stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    return {"manifestVersion": 1, "generatedAt": stamp, "source": "likeness-seed", "actions": [row]}


def plan_correction(root, catalog, cfg, folder, name, source, *, invent):
    """Plan the person-name correction for a named folder that clearly matched ``folder``.

    Returns {"kind": "already-named"|"rename"|"swap"|"generated"|"hold", "documents": [manifest, ...], ...}.
    ``invent(seed, taken)`` supplies a generated name for a displaced identity when a swap is unsafe.
    """
    root = pathlib.Path(root)
    people = _active(catalog)
    owner = [(pid, p) for pid, p in people.items() if p["folder"] == folder]
    if len(owner) != 1:
        return {"kind": "hold", "reason": f"{folder} is not one registered catalogue identity"}
    pid, person = owner[0]
    current = _current(person, root / folder)
    if current.casefold() == name.casefold():
        return {"kind": "already-named", "documents": [], "personId": pid}
    occupants = [
        (other_id, other) for other_id, other in people.items()
        if other_id != pid and name.casefold() in {
            _current(other, root / other["folder"]).casefold(), other["displayName"].casefold(),
            other["folder"].split("/")[-1].casefold(),
        }
    ]
    if len(occupants) > 1:
        return {"kind": "hold", "reason": f"the name {name} is held by several identities: "
                + ", ".join(sorted(other["folder"] for _, other in occupants))}
    row, why = person_rename.decision(root, folder, pid, person, cfg)
    if row is None:
        return {"kind": "hold", "reason": f"{folder} cannot be renamed: {why}"}
    row.update(newName=name, nameCorrection="named-intake", namedSource=source)
    result = {"personId": pid, "folder": folder, "previousName": current}
    if not occupants:
        return {**result, "kind": "rename", "documents": [_manifest(row)]}
    other_id, other = occupants[0]
    other_row, why = person_rename.decision(root, other["folder"], other_id, other, cfg)
    if other_row is None:
        return {"kind": "hold", "reason": f"{other['folder']} holds the name {name} and cannot be renamed: {why}"}
    old = identity_names.snapshot(person, root / folder) or {}
    swappable = (
        identity_names.is_full_person_name(current)
        and old.get("originalSource") not in (None, "unavailable", "generated")
        and other_row["expectedRecordedName"].casefold() == name.casefold()
    )
    result["displaced"] = {"personId": other_id, "folder": other["folder"]}
    if swappable:
        row["newName"] = other_row["expectedRecordedName"]
        row["swapConfirmed"] = True
        row["swapWith"] = {k: v for k, v in other_row.items() if k != "type"}
        return {**result, "kind": "swap", "documents": [_manifest(row)], "displacedName": current}
    taken = [p["folder"] for p in people.values()] + [_current(p, root / p["folder"]) for p in people.values()]
    generated = invent(other_id, taken)
    other_row.update(newName=generated, nameCorrection="generated")
    return {**result, "kind": "generated", "documents": [_manifest(other_row), _manifest(row)],
            "displacedName": generated}
