"""Verified, reversible execution boundary for shared reconciliation proposals."""
import datetime
import json
import math
import pathlib
import uuid

from . import domains, metadata, rejections, retained_preparation, seeded_folders
from .identity_maintenance import category_destination_available, relocated_path
from .sandbox import is_normal_flow_proof_path, is_sandbox_working_path
from tools.workflows import comfy_workflows as cw


def require_authorization(root, policy, sandbox_override=False, *, allow_isolated_proof=False):
    allowed_sandbox = is_sandbox_working_path(root) or (
        allow_isolated_proof and is_normal_flow_proof_path(root)
    )
    if sandbox_override and not allowed_sandbox:
        raise ValueError("draft-policy override is restricted to sandbox Working")
    if policy["status"] != "approved" and not sandbox_override:
        raise ValueError(
            "production reconciliation requires an approved policy; draft proposals remain preview-only"
        )


def proposed_moves(report, photos, root, *, duplicate_archives=None):
    """Resolve unique measured sources; a hold is not a new named identity."""
    root = pathlib.Path(root).resolve()
    by_id = {}
    for photo in photos:
        photo_id = metadata.photo_id_from_name(photo.name)
        by_id.setdefault(photo_id, []).append(photo)
    moves = []
    for row in report["assignments"] + report["held"]:
        if row.get("preserveStaged"):
            continue
        folder = row.get("destination")
        bucket = "gallery"
        if folder is None:
            destination = row.get("reviewDestination")
            if destination:
                folder, bucket = destination.rsplit("/", 1)
            elif row.get("clusterId"):
                if row["sourceBucket"] == "Review":
                    continue
                folder, bucket = "Various", "review"
            else:
                continue
        rows = by_id.get(row["photoId"], ())
        if len(rows) != 1:
            raise ValueError(f"cannot resolve a unique source for {row['photoId']}")
        photo = rows[0]
        source = photo.path.resolve()
        destination = root / folder / bucket / photo.name
        if source == destination and not (row.get("castAdmission") or row.get("normalAdmission")):
            continue
        moves.append({
            "photoId": row["photoId"], "source": source.relative_to(root).as_posix(),
            "destination": destination.relative_to(root).as_posix(),
            "sha256": metadata.content_sha256(source), "reason": row["reason"],
            **{key: row[key] for key in (
                "castAdmission", "referenceVersion", "referenceEligible", "supportPhotoIds",
                "normalAdmission", "namedIntakeGate", "namedIntakeReview",
                "routingEvidence", "destinationType", "faceQuality", "singlePhoto", "manualIntakeOnly",
                "directNamedIntakeSource",
            ) if key in row},
            **({"preparationOnly": True, "membershipOnly": True} if source == destination else {}),
        })
    validate_moves(root, moves, duplicate_archives=duplicate_archives)
    return moves


def validate_moves(root, moves, identity_actions=(), *, exact_alias_targets=None, duplicate_archives=None):
    root = pathlib.Path(root).resolve()
    sources, destinations = set(), set()
    for row in moves:
        paths = []
        for name in ("source", "destination"):
            value = row[name]
            relative = pathlib.PurePosixPath(value)
            direct_named_source = (
                name == "source" and (
                    row.get("trustedNamedIntake") or row.get("directNamedIntakeSource") is True
                )
                and seeded_folders.is_direct_named_source(value)
            )
            if (
                "\\" in value or ":" in value or relative.is_absolute()
                or len(relative.parts) < 3 or any(part in (".", "..", "") for part in value.split("/"))
                or (row.get("kind") != "identity-file" and relative.parts[-2] not in ("gallery", "review")
                    and not direct_named_source)
                or relative.parts[0] not in ("Angels", "Sisters", "Models", "Prospects", "Potentials", "Artists", "Various")
            ):
                raise ValueError(f"unsafe reconciliation {name}: {value}")
            path = root.joinpath(*relative.parts)
            if domains.CURRENT.get():
                domains.require_path(root, path)
            if path.resolve() != path:
                raise ValueError(f"reparse point in reconciliation path: {path}")
            paths.append(path)
        if row.get("kind") == "identity-file" and not any(
            row.get("personId") == action["personId"]
            and (
                row["source"].startswith(action["sourceFolder"] + "/")
                and row["destination"] == relocated_path(action, row["source"])
                if not action.get("_undo") else
                row["destination"].startswith(action["sourceFolder"] + "/")
                and row["source"] == relocated_path(action, row["destination"])
            )
            for action in identity_actions
        ):
            raise ValueError("identity file move must belong to a validated folder transition")
        source, destination = paths
        if source.parent.name in ("gallery", "review"):
            transfer = retained_preparation.plan_transfer(root, row["source"], row["destination"])
            if transfer:
                retained_preparation.validate_transfers(root, [transfer])
        source_key, destination_key = str(source).casefold(), str(destination).casefold()
        if source_key in sources or destination_key in destinations:
            raise ValueError("reconciliation repeats a source or destination")
        sources.add(source_key)
        destinations.add(destination_key)
        source_parts = pathlib.PurePosixPath(row["source"]).parts
        destination_parts = pathlib.PurePosixPath(row["destination"]).parts
        if (source_parts[0] == "Artists" or destination_parts[0] == "Artists") and (
            source_parts[:2] != destination_parts[:2]
        ):
            raise ValueError("reconciliation cannot move photos between artist sources or into the general library")
        if destination.exists() and not (
            source == destination and row.get("membershipOnly") and row.get("preparationOnly")
        ):
            alias = (exact_alias_targets or {}).get(row["destination"])
            archive = (duplicate_archives or {}).get(row["destination"])
            vacated = (
                archive and archive["source"] == row["destination"]
                and archive["selectedSource"] == row["source"]
                and archive["photoId"] == row["photoId"]
                and metadata.content_sha256(destination) == archive["sha256"]
            )
            if not vacated and not (
                alias
                and alias["source"] == row["source"]
                and alias["sha256"] == row["sha256"]
                and metadata.photo_id_from_name(destination.name) == row.get("photoId")
                and metadata.content_sha256(destination) == row["sha256"]
            ):
                raise ValueError(f"reconciliation destination already exists: {destination}")
        if metadata.content_sha256(source) != row["sha256"]:
            raise ValueError(f"reconciliation source changed: {source}")


def _write(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _backup(root, cfg):
    import library_backup

    return library_backup.create_backup(
        root, cfg.get("paths", {}).get("inputsRoot"),
        metadata.ROOT / "workflows" / "workspaces.json", apply=True,
        extra_sources=[("likeness-catalogue", metadata.path_for_root(root))],
    )


def _trusted_band_arrival(row):
    """A trusted named-folder band publication (Dec 10: Sisters/Angels photos follow the Models rules)."""
    return (row.get("trustedNamedIntake") is True and row.get("normalAdmission") is True
            and not row.get("castAdmission")
            and (row.get("entryProvenance") or {}).get("origin") in ("trustedFolder", "trustedRival"))


def _validate_permissions(root, moves, policy, cfg, identity_actions=(), *, released_bindings=(),
                          workflow_selections_movable=False):
    """``workflow_selections_movable``: SIMPLE rebases (IU7) move selections and only propose replacements."""
    release = {row["photoId"]: (row["currentPath"], row["sha256"]) for row in released_bindings}
    if len(release) != len(released_bindings):
        raise ValueError("ambiguous released permission bindings")
    if release and not is_sandbox_working_path(root):
        raise ValueError("released permission override requires Sandbox Working")
    catalog = metadata.load_catalog(metadata.path_for_root(root))
    protected_ids = {
        photo_id for photo_id, record in catalog["photos"].items() if record["protected"]
    }
    protected_ids.update(
        photo_id for person in catalog["people"].values() for photo_id in person["identityAnchors"]
    )
    selected_names = [] if workflow_selections_movable else list(cfg.get("photos", {}).values())
    for flow in ([] if workflow_selections_movable else cfg.get("flows", {}).values()):
        selected_names.extend(flow.get("photos", {}).values())
    protected_ids.update(
        photo_id for name in selected_names if isinstance(name, str)
        if (photo_id := metadata.photo_id_from_name(name))
    )
    protected_folders = {
        person["folder"] for person in catalog["people"].values() if person.get("protected")
    }
    for row in moves:
        override = row.get("photoId") in release
        if override and (row.get("source"), row.get("sha256")) != release[row["photoId"]]:
            raise ValueError(f"{row['photoId']}: released permission binding changed")
        if row.get("photoId") in protected_ids and not override:
            raise ValueError(f"protected or workflow-selected photo cannot move: {row['photoId']}")
        if row.get("photoId") and rejections.candidate_state(
            catalog, row["photoId"], row["sha256"],
        ).get("rejectionMetadataStale"):
            raise ValueError(f"{row['photoId']}: rejected-identity metadata is stale; review changed photo bytes")
        destination = pathlib.PurePosixPath(row["destination"]).parts
        if len(destination) >= 4 and destination[-2] in ("gallery", "review"):
            folder = "/".join(destination[:-2])
            target = next((person for person in catalog["people"].values() if person["folder"] == folder), None)
            if target and row.get("photoId"):
                rejections.require_destination(
                    catalog, row["photoId"], row["sha256"], target["id"],
                )
        if row.get("kind") == "identity-file":
            continue
        source = pathlib.PurePosixPath(row["source"]).parts
        destination = pathlib.PurePosixPath(row["destination"]).parts
        for receiving, parts in ((False, source), (True, destination)):
            rules = policy["categoryPolicies"].get(parts[0], {})
            folder = "/".join(parts[:-2])
            cast_receiving = receiving and parts[0] in ("Sisters", "Angels") and (
                rules.get("galleryAdmissionEnabled") and row.get("castAdmission")
                or _trusted_band_arrival(row)
            )
            if parts[-2] == "gallery" and not cast_receiving and not (override and not receiving) and (
                rules.get("identityProtectedByDefault") or folder in protected_folders
            ):
                raise ValueError(
                    f"protected Gallery cannot change membership: {folder} "
                    f"({row['source']} -> {row['destination']})"
                )
        if (
            source[-2] == "gallery" and source[0] != "Various"
            and not policy["categoryPolicies"][source[0]]["automaticSplitEnabled"] and not override
        ):
            raise ValueError(f"automatic Gallery removal is disabled: {row['source']}")
        if destination[-2] == "gallery" and destination[0] != "Various" and not (
            policy["categoryPolicies"][destination[0]]["automaticPhotoRoutingEnabled"]
            or destination[0] in ("Sisters", "Angels") and (
                policy["categoryPolicies"][destination[0]].get("galleryAdmissionEnabled")
                and row.get("castAdmission") or _trusted_band_arrival(row)
            )
        ):
            raise ValueError(f"automatic Gallery admission is disabled: {row['destination']}")
        if row.get("castAdmission"):
            from .normal_admission import validate_move

            validate_move(row, policy)
        if destination[-2] == "review" and destination[0] != "Various" and not policy["categoryPolicies"][destination[0]]["reviewAdmissionEnabled"]:
            raise ValueError(f"Review admission is disabled: {row['destination']}")
    identity_folders = [
        action[key].casefold() for action in identity_actions
        for key in ("sourceFolder", "destinationFolder")
    ]
    if len(identity_folders) != len(set(identity_folders)):
        raise ValueError("identity actions must be disjoint; chains and cycles require a fresh plan")
    for action in identity_actions:
        person = catalog["people"].get(action["personId"])
        if not person or person["folder"] != action["sourceFolder"]:
            raise ValueError("identity transition no longer owns its source folder")
        if action.get("_undo") or action["type"] not in ("category-transition", "identity-merge"):
            raise ValueError("unsupported automatic identity action")
        for folder in (action["sourceFolder"], action["destinationFolder"]):
            parts = pathlib.PurePosixPath(folder).parts
            if (
                len(parts) != 2 or any(part in (".", "..") for part in parts)
                or "\\" in folder or ":" in folder
            ):
                raise ValueError("unsafe identity transition folder")
            rules = policy["categoryPolicies"].get(parts[0], {})
            if (
                not rules.get("automaticPhotoRoutingEnabled")
                or rules.get("identityProtectedByDefault") or person.get("protected")
                or person["identityAnchors"]
            ):
                raise ValueError("protected identity or anchors block automatic category transition")
        if action["type"] == "identity-merge":
            destination_person = catalog["people"].get(action["destinationPersonId"])
            if (
                not destination_person or destination_person["folder"] != action["destinationFolder"]
                or destination_person.get("protected") or destination_person["identityAnchors"]
                or not policy["categoryPolicies"][person["folder"].split("/")[0]]["automaticMergeEnabled"]
                or not policy["categoryPolicies"][destination_person["folder"].split("/")[0]]["automaticMergeEnabled"]
            ):
                raise ValueError("merge requires two current, unprotected identities with merge permission")
            conflict = (
                rejections.folder_conflict(root, person["folder"], catalog, destination_person["id"])
                or rejections.folder_conflict(root, destination_person["folder"], catalog, person["id"])
            )
            if conflict:
                raise ValueError(conflict)
            for current_person in (person, destination_person):
                rules = policy["categoryPolicies"][current_person["folder"].split("/")[0]]
                if action["score"] < rules["mergeMinimum"]:
                    raise ValueError("merge score no longer meets category policy")
            if min(action["independentSupport"]) < policy["identityActions"]["autoMergeMinimumIndependentPhotos"]:
                raise ValueError("merge lacks independent evidence")
            inventory = {}
            for path in (root / action["destinationFolder"]).rglob("*"):
                if path.is_symlink() or path.resolve() != path:
                    raise ValueError("reparse point in merge destination")
                if path.is_file():
                    inventory[path.relative_to(root).as_posix()] = metadata.content_sha256(path)
            if inventory != action["destinationInventory"]:
                raise ValueError("merge destination changed; replan from current evidence")
        elif (
            any(other["folder"] == action["destinationFolder"] for other in catalog["people"].values())
            or not category_destination_available(root, action["destinationFolder"])
        ):
            raise ValueError("identity transition destination already exists")
        current = set()
        for path in (root / action["sourceFolder"]).rglob("*"):
            if path.is_symlink() or path.resolve() != path:
                raise ValueError("reparse point in identity transition")
            if path.is_file():
                current.add(path.relative_to(root).as_posix())
                if metadata.photo_id_from_name(path.name) in protected_ids:
                    raise ValueError("protected photo blocks automatic category transition")
        planned = {
            row["source"] for row in moves
            if row["source"].startswith(action["sourceFolder"] + "/")
        }
        if not current or current != planned:
            raise ValueError("identity inventory changed; replan the category transition")
    return catalog


def _updated_catalog(catalog, moves, policy, identity_actions=()):
    updated = json.loads(json.dumps(catalog))
    for action in identity_actions:
        person = updated["people"][action["personId"]]
        if action["type"] == "identity-merge":
            for other in updated["people"].values():
                if other.get("mergedInto") == action["personId"]:
                    other["mergedInto"] = action["destinationPersonId"]
            person["mergedInto"] = action["destinationPersonId"]
        else:
            person["folderHistory"].append(person["folder"])
            person["folder"] = action["destinationFolder"]
    people = {person["folder"]: person for person in updated["people"].values()}
    for row in moves:
        if row.get("kind") == "identity-file":
            continue
        parts = pathlib.PurePosixPath(row["destination"]).parts
        if "manualIntakeOnly" in row and (
            row["manualIntakeOnly"] is not True or parts[:2] != ("Various", "review") or len(parts) != 3
            or row.get("normalAdmission") is not True or row.get("referenceEligible") is not False
        ):
            raise ValueError(f'{row["photoId"]}: invalid manual intake waiting disposition')
        if parts[0] != "Various":
            folder = "/".join(parts[:-2])
            if folder not in people:
                person_id = metadata.new_person_id()
                person = {
                    "id": person_id, "folder": folder, "displayName": parts[-3],
                    "folderHistory": [], "identityAnchors": [],
                    "protected": policy["categoryPolicies"][parts[0]]["identityProtectedByDefault"],
                }
                if parts[0] not in ("Angels", "Sisters"):
                    person["names"] = {
                        "originalName": parts[-3], "currentName": parts[-3],
                        "originalSource": "catalogue-registration",
                    }
                people[folder] = person
                updated["people"][person_id] = person
        photo_record = updated["photos"].setdefault(row["photoId"], {})
        previous_checksum = photo_record.get("contentSha256")
        photo_record.update({
            "contentSha256": row["sha256"],
            "protected": photo_record.get("protected", False),
        })
        protection_provenance = row.get("photoProtectionProvenance")
        if protection_provenance is not None:
            score = protection_provenance.get("ownScore")
            band = protection_provenance.get("band")
            expected_band = (
                next((
                    name for name in ("green", "yellow", "orange")
                    if isinstance(score, (int, float)) and not isinstance(score, bool)
                    and math.isfinite(score)
                    and score >= policy["scoreBands"][name]["minimum"]
                ), None)
            )
            if (
                not row.get("trustedNamedIntake") or not row.get("normalAdmission")
                or parts[0] not in ("Models", "Prospects", "Potentials")
                and not (parts[0] in ("Sisters", "Angels") and _trusted_band_arrival(row))
                or parts[-2] != "gallery"
                or protection_provenance.get("rule") != "trustedNamedIntake"
                or protection_provenance.get("homeFolder") != "/".join(parts[:-2])
                or band != expected_band
            ):
                raise ValueError(f'{row["photoId"]}: invalid trusted photo protection publication')
            if photo_record.get("automaticProtectionOverride") == "disabled":
                raise ValueError(f'{row["photoId"]}: manual opt-out blocks trusted auto-protection')
            if photo_record["protected"]:
                raise ValueError(f'{row["photoId"]}: existing photo protection cannot be overwritten')
            photo_record["protected"] = True
            photo_record["protectionProvenance"] = protection_provenance
        if row.get("castAdmission") or row.get("normalAdmission") or row.get("collisionRebind"):
            old = photo_record.get("membership", {})
            old_group = updated.get("photoGroups", {}).get(old.get("groupId"))
            if old_group:
                old_group["memberPhotoIds"] = [
                    pid for pid in old_group["memberPhotoIds"] if pid != row["photoId"]
                ]
                old_group["referencePhotoIds"] = [
                    pid for pid in old_group["referencePhotoIds"] if pid != row["photoId"]
                ]
            if not (row.get("castAdmission") or row.get("normalAdmission")):
                photo_record.pop("membership", None)
                continue
            folder = "/".join(parts[:-2])
            person = people.get(folder)
            admission = row.get("castAdmission")
            tentative = parts[-2] != "gallery" or bool(admission and admission["mode"] == "optimistic-gallery")
            if tentative and photo_record["protected"]:
                raise ValueError("protected membership cannot be replaced by an unconfirmed assignment")
            trusted_vote = row.get("trustedSourceVote")
            trusted_conflict = row.get("trustedCoreConflict")
            if (trusted_conflict is None and trusted_vote and person
                    and old.get("personId") == person["id"] and previous_checksum == row["sha256"]):
                trusted_conflict = old.get("assignmentEvidence", {}).get("trustedCoreConflict")
            if trusted_conflict is not None and (
                not trusted_vote or not isinstance(trusted_conflict, dict)
                or (row.get("trustedCoreConflict") is not None and trusted_conflict.get("homeFolder") != folder)
            ):
                raise ValueError(f'{row["photoId"]}: protected conflict lacks its trusted Gallery voter')
            if trusted_vote is not None and (
                row.get("trustedNamedIntake") is not True or row.get("normalAdmission") is not True
                or not row.get("referenceEligible") or tentative
                or len(pathlib.PurePosixPath(row["source"]).parts) not in (3, 4)
                or pathlib.PurePosixPath(row["source"]).parts[0] != "Various"
                or person is None
                or parts[0] not in ("Models", "Prospects", "Potentials")
                and not (parts[0] in ("Sisters", "Angels") and _trusted_band_arrival(row))
                or trusted_vote.get("measurementSha256") != row["sha256"]
                or trusted_vote.get("referenceVersion") != row["referenceVersion"]
            ):
                raise ValueError(f'{row["photoId"]}: invalid trusted voter publication binding')
            rival_move, rival_flag = row.get("trustedRivalMove"), row.get("trustedRivalFlag")
            if rival_move is not None and (
                not isinstance(rival_move, dict) or rival_move.get("homeFolder") == folder
                or folder not in (rival_move.get("scores") or {})
                or row.get("trustedNamedIntake") is not True or tentative
            ):
                raise ValueError(f'{row["photoId"]}: trusted rival move lacks its rival Gallery evidence')
            if rival_flag is not None and (
                not isinstance(rival_flag, dict) or rival_flag.get("homeFolder") != folder
                or row.get("trustedNamedIntake") is not True
            ):
                raise ValueError(f'{row["photoId"]}: trusted rival flag is not in its supplied identity')
            entry = row.get("entryProvenance")
            if entry is not None:
                if (not isinstance(entry, dict) or entry.get("origin") not in ("trustedFolder", "trustedRival")
                        or not isinstance(entry.get("suppliedFolder"), str)
                        or entry.get("sourcePath") != row["source"]
                        or (entry["origin"] == "trustedRival") != (folder not in (entry["suppliedFolder"], "Various"))):
                    raise ValueError(f'{row["photoId"]}: entry provenance does not match its publication')
            elif (person and old.get("personId") == person["id"] and previous_checksum == row["sha256"]
                    and isinstance(old.get("assignmentEvidence", {}).get("entry"), dict)):
                entry = old["assignmentEvidence"]["entry"]
            else:
                entry = {"origin": "nonTrusted", "sourcePath": row["source"]}
            evidence = {
                "entry": entry,
                **({"castAdmission": admission} if admission else {}),
                **({"trustedSourceVote": trusted_vote} if trusted_vote else {}),
                **({"trustedCoreConflict": trusted_conflict} if trusted_conflict is not None else {}),
                **({"trustedRivalMove": rival_move} if rival_move is not None else {}),
                **({"trustedRivalFlag": rival_flag} if rival_flag is not None else {}),
            }
            photo_record["membership"] = {
                "personId": person["id"] if person else None, "groupId": None,
                "status": "tentative" if tentative else "supported",
                "coreUse": bool(not tentative and row.get("referenceEligible")),
                "reason": row["reason"],
                "referenceVersion": row["referenceVersion"],
                **({"manualIntakeOnly": True} if row.get("manualIntakeOnly") else {}),
                "assignmentDisposition": "provisional" if tentative else "supported",
                "sourcePersonIds": sorted(set(old.get("sourcePersonIds", ())) | (
                    {old["personId"]} if old.get("personId") else set()
                )),
                **({"assignmentEvidence": evidence} if evidence else {}),
            }
    metadata.validate_catalog(updated)
    return updated


def _rollback(completed, catalog, catalog_path):
    failures = []
    for source, destination in reversed(completed):
        try:
            destination.rename(source)
        except OSError as exc:
            failures.append(f"{destination} -> {source}: {exc}")
    try:
        metadata.save_catalog(catalog, catalog_path)
    except (OSError, ValueError) as exc:
        failures.append(f"catalogue restore: {exc}")
    return failures


def _metadata_catalog(root, catalog, updated, metadata_actions):
    """Validate complete before states and frozen source bytes before metadata writes."""
    seen = set()
    for action in metadata_actions:
        fields = [field for field in ("personId", "photoId") if field in action]
        if len(fields) != 1:
            raise ValueError("metadata action requires exactly one stable record ID")
        field = fields[0]
        collection = "people" if field == "personId" else "photos"
        key = action[field]
        if (collection, key) in seen:
            raise ValueError("combine metadata actions affecting the same record before applying")
        seen.add((collection, key))
        if catalog[collection].get(key) != action["before"]:
            raise ValueError(f"stale metadata before state: {key}")
        if updated[collection].get(key) != action["before"]:
            raise ValueError(f"metadata conflicts with membership changes: {key}")
        after = action["after"]
        if not isinstance(after, dict):
            raise ValueError("metadata after state must be a full record")
        checks = list(action.get("sourceChecks", ()))
        checks.extend(
            {"source": row["path"], "sha256": row["sha256"]}
            for row in after.get("protectionProvenance", {}).get("sources", [])
        )
        for check in checks:
            relative = pathlib.PurePosixPath(check["source"])
            if (
                relative.is_absolute() or "\\" in check["source"] or ":" in check["source"]
                or any(part in ("", ".", "..") for part in check["source"].split("/"))
            ):
                raise ValueError("unsafe metadata evidence path")
            path = root.joinpath(*relative.parts)
            if path.resolve() != path or not path.is_file():
                raise ValueError("metadata evidence disappeared or uses a reparse point")
            if domains.CURRENT.get():
                domains.require_path(root, path)
            if metadata.content_sha256(path) != check["sha256"]:
                raise ValueError(f"metadata evidence source changed: {relative}")
        updated[collection][key] = json.loads(json.dumps(after))
    metadata.validate_catalog(updated)
    return updated


def apply_moves(root, moves, policy, cfg, *, sandbox_override=False, backup_fn=None,
                identity_actions=(), metadata_actions=(), allow_isolated_proof=False):
    require_authorization(
        root, policy, sandbox_override, allow_isolated_proof=allow_isolated_proof,
    )
    root = pathlib.Path(root).resolve()
    if is_sandbox_working_path(root) and not (root / ".likeness-library.json").is_file():
        raise ValueError("sandbox catalogue is not initialized; install a clean rebase before maintenance")
    validate_moves(root, moves, identity_actions)
    catalog = _validate_permissions(root, moves, policy, cfg, identity_actions)
    if not moves and not metadata_actions:
        return None
    catalog_path = metadata.path_for_root(root)
    updated = _metadata_catalog(
        root, catalog, _updated_catalog(catalog, moves, policy, identity_actions), metadata_actions,
    )
    transfers = [
        transfer for row in moves if pathlib.PurePosixPath(row["source"]).parent.name in ("gallery", "review")
        if (transfer := retained_preparation.plan_transfer(root, row["source"], row["destination"]))
    ]
    auxiliary_sources = {entry["source"] for transfer in transfers for entry in transfer["files"]}
    if any(row["source"] in auxiliary_sources for row in moves):
        raise ValueError("identity folder inventory includes retained preparation; use photo membership moves instead")
    retained_preparation.validate_transfers(root, transfers)
    backup = (backup_fn or _backup)(root, cfg)
    validate_moves(root, moves, identity_actions)
    retained_preparation.validate_transfers(root, transfers)
    if _validate_permissions(root, moves, policy, cfg, identity_actions) != catalog:
        raise ValueError("catalogue changed after backup; no reconciliation moves were applied")
    _metadata_catalog(root, catalog, _updated_catalog(catalog, moves, policy, identity_actions), metadata_actions)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    journal = (
        cw.storage_root(cfg, "reports", root=root)
        / "runs"
        / f"reconcile_{stamp}_{uuid.uuid4().hex[:8]}.json"
    )
    journal.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "schemaVersion": 1, "root": str(root), "policy": policy,
        "backup": str(backup), "status": "prepared", "moves": moves,
        "catalogBefore": catalog, "catalogAfter": updated,
        "catalogPath": str(catalog_path),
        "identityActions": list(identity_actions),
        "metadataActions": list(metadata_actions),
        "retainedTransfers": transfers,
    }
    _write(journal, data)
    done = []
    retained_done = []
    try:
        for row in moves:
            source, destination = (root / row[key] for key in ("source", "destination"))
            destination.parent.mkdir(parents=True, exist_ok=True)
            source.rename(destination)
            done.append((source, destination))
        for transfer in transfers:
            retained_preparation.execute_transfer(root, transfer)
            retained_done.append(transfer)
        metadata.save_catalog(updated, catalog_path)
        data["catalogAfterSHA256"] = metadata.content_sha256(catalog_path)
        data["status"] = "applied"
        _write(journal, data)
    except Exception as exc:
        failures = _rollback(done, catalog, catalog_path)
        for transfer in reversed(retained_done):
            try:
                retained_preparation.execute_transfer(root, transfer, reverse=True)
            except Exception as rollback_exc:
                failures.append(f"retained preparation restore: {rollback_exc}")
        data["status"] = "rollback-failed" if failures else "rolled-back"
        data["rollbackErrors"] = failures
        _write(journal, data)
        if failures:
            raise OSError(f"reconciliation failed: {exc}; rollback failed: {'; '.join(failures)}") from exc
        raise
    return journal


def undo_moves(root, journal, cfg, *, apply=False, backup_fn=None):
    root, journal = pathlib.Path(root).resolve(), pathlib.Path(journal).resolve()
    if root not in journal.parents:
        raise ValueError("reconciliation journal must be inside its library root")
    data = json.loads(journal.read_text(encoding="utf-8"))
    if data["root"] != str(root) or data["status"] != "applied":
        raise ValueError("only an applied reconciliation journal for this root can be undone")
    catalog_path = metadata.path_for_root(root)
    if str(catalog_path) != data["catalogPath"] or metadata.content_sha256(catalog_path) != data["catalogAfterSHA256"]:
        raise ValueError("catalogue changed after reconciliation; resolve later decisions before undo")
    reverse = [
        {**row, "source": row["destination"], "destination": row["source"]}
        for row in data["moves"]
    ]
    reverse_actions = [{**action, "_undo": True} for action in data.get("identityActions", [])]
    validate_moves(root, reverse, reverse_actions)
    transfers = data.get("retainedTransfers", [])
    retained_preparation.validate_transfers(root, transfers, reverse=True)
    if data.get("metadataActions"):
        _metadata_catalog(
            root, data["catalogBefore"], json.loads(json.dumps(data["catalogBefore"])),
            data["metadataActions"],
        )
    if apply:
        (backup_fn or _backup)(root, cfg)
        validate_moves(root, reverse, reverse_actions)
        retained_preparation.validate_transfers(root, transfers, reverse=True)
        if (
            metadata.path_for_root(root) != catalog_path
            or metadata.content_sha256(catalog_path) != data["catalogAfterSHA256"]
        ):
            raise ValueError("catalogue changed after backup; no undo moves were applied")
        if data.get("metadataActions"):
            _metadata_catalog(
                root, data["catalogBefore"], json.loads(json.dumps(data["catalogBefore"])),
                data["metadataActions"],
            )
        done = []
        retained_done = []
        try:
            for row in reverse:
                source, destination = (root / row[key] for key in ("source", "destination"))
                destination.parent.mkdir(parents=True, exist_ok=True)
                source.rename(destination)
                done.append((source, destination))
            for transfer in reversed(transfers):
                retained_preparation.execute_transfer(root, transfer, reverse=True)
                retained_done.append(transfer)
            metadata.save_catalog(data["catalogBefore"], catalog_path)
            data["status"] = "undone"
            _write(journal, data)
        except Exception as exc:
            failures = _rollback(done, data["catalogAfter"], catalog_path)
            for transfer in reversed(retained_done):
                try:
                    retained_preparation.execute_transfer(root, transfer)
                except Exception as rollback_exc:
                    failures.append(f"retained preparation undo restore: {rollback_exc}")
            if failures:
                data["status"], data["rollbackErrors"] = "undo-rollback-failed", failures
                _write(journal, data)
                raise OSError(f"undo failed: {exc}; rollback failed: {'; '.join(failures)}") from exc
            raise
    return reverse
