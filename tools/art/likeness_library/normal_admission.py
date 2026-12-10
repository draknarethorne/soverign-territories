"""Cast-priority individual admission from independently frozen references."""
import hashlib
import json
import pathlib
import re

import numpy as np

from . import metadata, protection, rejections, seeded_folders
from .face_quality import reference_quality
from .policy import cast_seed_settings, evaluate_photo_route, score_band, validate_score_bands
from .scoring import nz

CAST = frozenset(("Sisters", "Angels"))


NAMED_RETAINED_UNSCORED = frozenset((
    "no independent comparison reference", "independent comparison core unavailable",
    "source does not meet the existing face-quality gate", "centered measurement unavailable",
))


def fresh_baseline_release_candidates(rows, policy, named_folders=(), *, trusted_sources=None,
                                      cast_core_release=False):
    """Assess a complete frozen named-Gallery inventory before identity formation.

    Selection is red/orange/unscored own scores plus, for Sisters/Angels only,
    scored members outside the configured cast seed (``castAdmission``
    ``seedTopCount``/``seedReleaseBelow``); cast seed members are exempt from
    band release. Unscored members of user-named identities (``named_folders``,
    IU16) are retained; their red/orange members are still released.
    With ``cast_core_release``, scored cast members below their category's
    independent-core minimum are also released; cast members without an
    independent comparison are retained and flagged for review.
    The caller must bind each centered vector to its prepared measurement hash
    and the listed source bytes, establish quality/reference eligibility,
    effective trusted-anchor status and ambiguity from the initial source
    assessment, and supply *all* named
    Gallery rows, including non-voters and unavailable measurements. This
    function does no I/O, verifies none of those attestations, and authorizes
    neither routing nor publication. Review-entry thresholds are not own-score
    display bands.
    """
    from .audit import audit_person

    if not isinstance(rows, list):
        raise ValueError("fresh baseline Gallery inventory must be an array")
    if type(cast_core_release) is not bool:
        raise ValueError("cast core release must be explicit")
    if trusted_sources is None:
        trusted_sources = {}
    if not isinstance(trusted_sources, dict):
        raise ValueError("trusted sources must be a folder-to-ID/hash mapping")
    trusted_ids, trusted_hashes = {}, {}
    for folder, sources in trusted_sources.items():
        if not isinstance(folder, str) or not isinstance(sources, dict) or not sources:
            raise ValueError("trusted source folder requires a nonempty ID/hash mapping")
        for photo_id, digest in sources.items():
            if (not isinstance(photo_id, str) or not photo_id or not isinstance(digest, str)
                    or not re.fullmatch(r"[0-9a-f]{64}", digest)):
                raise ValueError(f"{folder}: invalid trusted source binding")
            for value, owners_by_value in ((photo_id, trusted_ids), (digest, trusted_hashes)):
                if value in owners_by_value and owners_by_value[value] != folder:
                    raise ValueError("trusted source ID or bytes are shared across identities")
                owners_by_value[value] = folder
    validate_score_bands(policy["scoreBands"])
    seed_settings = cast_seed_settings(policy)
    if cast_core_release and seed_settings["enabled"]:
        raise ValueError("cast core release cannot be combined with cast seed selection")
    categories = {"Sisters", "Angels", "Models", "Prospects", "Potentials"}
    owners, paths, ids, dimensions = {}, set(), set(), set()
    checked = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("fresh baseline Gallery row must be an object")
        photo_id, owner, path = row.get("photoId"), row.get("owner"), row.get("currentPath")
        digest, measured = row.get("sha256"), row.get("measurementSha256")
        trust = trusted_sources.get(owner, {})
        trusted = photo_id in trust
        parts = path.split("/") if isinstance(path, str) else []
        valid_location = (
            len(parts) == 4 and (
                parts[:3] == owner.split("/") + ["gallery"]
                if isinstance(owner, str) else False
            )
        ) or (
            trusted and parts[:1] == ["Various"]
            and ((len(parts) == 4 and parts[2] == "gallery")
                 or seeded_folders.is_direct_named_source(path))
        )
        if (not isinstance(photo_id, str) or not photo_id
                or not isinstance(owner, str) or len(owner.split("/")) != 2
                or owner.split("/")[0] not in categories
                or not owner.split("/")[1]
                or not isinstance(path, str) or "\\" in path or ":" in path
                or not valid_location
                or any(part in ("", ".", "..") for part in path.split("/"))
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError("fresh baseline row lacks a valid ID, Gallery path or source SHA-256")
        if photo_id in trusted_ids and (trusted_ids[photo_id] != owner or trust[photo_id] != digest):
            raise ValueError(f"{photo_id}: trusted source ownership or bytes changed")
        if photo_id in ids or path.casefold() in paths:
            raise ValueError("fresh baseline inventory has ambiguous IDs or paths")
        ids.add(photo_id)
        paths.add(path.casefold())
        for key in ("qualityEligible", "referenceEligible", "identityAnchor", "identityAmbiguous",
                    "sourceAmbiguous", "rejectionMetadataStale"):
            if type(row.get(key)) is not bool:
                raise ValueError(f"{photo_id}: missing explicit {key}")
        for key in ("ownerPersonIds", "rejectedPersonIds"):
            value = row.get(key)
            if (not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value)
                    or len(value) != len(set(value))):
                raise ValueError(f"{photo_id}: invalid {key}")
        status = row.get("sourceStatus")
        if not isinstance(status, str) or not status:
            raise ValueError(f"{photo_id}: missing source assessment status")
        vector = row.get("vector")
        if vector is not None:
            vector = np.asarray(vector, dtype=float)
            if (vector.ndim != 1 or not vector.size or not np.isfinite(vector).all()
                    or not np.isclose(np.linalg.norm(vector), 1.)
                    or not isinstance(measured, str) or not re.fullmatch(r"[0-9a-f]{64}", measured)):
                raise ValueError(f"{photo_id}: invalid or unbound centered measurement")
            dimensions.add(vector.size)
        elif measured is not None and (
            not isinstance(measured, str) or not re.fullmatch(r"[0-9a-f]{64}", measured)
        ):
            raise ValueError(f"{photo_id}: invalid measurement hash")
        owner_state = (tuple(sorted(row["ownerPersonIds"])), row["identityAmbiguous"])
        if owner in owners and owners[owner] != owner_state:
            raise ValueError(f"{owner}: inconsistent identity assessment")
        owners[owner] = owner_state
        checked.append((row, vector))
    if len(dimensions) > 1:
        raise ValueError("fresh baseline centered vector dimensions differ")
    if set(trusted_ids) - ids:
        raise ValueError("trusted source inventory is unavailable")

    # A content hash can vote at most once in the entire initial inventory.
    voting_hashes, voting_measurements = set(), set()
    for row, vector in checked:
        if row["referenceEligible"]:
            if (row["sourceStatus"] != "eligible" or not row["qualityEligible"]
                    or vector is None or row["sourceAmbiguous"]
                    or row["identityAmbiguous"] or row["rejectionMetadataStale"]
                    or set(row["rejectedPersonIds"]) & set(row["ownerPersonIds"])):
                raise ValueError(f'{row["photoId"]}: unsafe reference eligibility')
            if row["sha256"] in voting_hashes or row["measurementSha256"] in voting_measurements:
                raise ValueError("fresh baseline duplicate content has multiple reference votes")
            voting_hashes.add(row["sha256"])
            voting_measurements.add(row["measurementSha256"])
    for owner, sources in trusted_sources.items():
        if not any(row["owner"] == owner and row["photoId"] in sources and row["referenceEligible"]
                   for row, _vector in checked):
            raise ValueError(f"{owner}: trusted source reference core is unavailable")

    assessed, bindings, blocked = [], [], []
    for row, vector in sorted(checked, key=lambda item: (item[0]["currentPath"].casefold(), item[0]["currentPath"])):
        photo_id, owner = row["photoId"], row["owner"]
        binding = {key: row[key] for key in ("photoId", "currentPath", "sha256")}
        evidence = {
            **binding, "owner": owner, "measurementSha256": row["measurementSha256"],
            "qualityEligible": row["qualityEligible"], "referenceEligible": row["referenceEligible"],
            "identityAnchor": row["identityAnchor"],
            "sourceStatus": row["sourceStatus"], "sourceAmbiguous": row["sourceAmbiguous"],
            "identityAmbiguous": row["identityAmbiguous"],
            "ownerPersonIds": sorted(row["ownerPersonIds"]),
            "rejectedPersonIds": sorted(row["rejectedPersonIds"]),
            "rejectionMetadataStale": row["rejectionMetadataStale"],
            "score": None, "band": None, "comparisonCoreMode": None, "comparisonReferences": [],
        }
        is_trusted = photo_id in trusted_sources.get(owner, {})
        if is_trusted:
            evidence["trustedSource"] = True
        reason = None
        if row["sourceAmbiguous"] or row["identityAmbiguous"]:
            reason = "source or identity ambiguity requires resolution"
        elif row["rejectionMetadataStale"]:
            reason = "rejected-identity metadata is stale"
        elif set(row["rejectedPersonIds"]) & set(row["ownerPersonIds"]):
            reason = "own identity was explicitly rejected"
        elif not row["qualityEligible"]:
            reason = "source does not meet the existing face-quality gate"
        elif vector is None:
            reason = "centered measurement unavailable"
        else:
            refs = sorted(
                ((other, other_vector) for other, other_vector in checked
                 if other["owner"] == owner and other["referenceEligible"]
                 and (owner not in trusted_sources
                      or other["photoId"] in trusted_sources[owner])
                 and other["photoId"] != photo_id and other["sha256"] != row["sha256"]
                 and other["measurementSha256"] != row["measurementSha256"]),
                key=lambda item: (item[0]["currentPath"].casefold(), item[0]["currentPath"]),
            )
            if refs:
                rules = policy["categoryPolicies"][owner.split("/")[0]]
                # Exclude the candidate and all its content aliases *before*
                # choosing the comparison core, not just from its centroid.
                audit = audit_person(
                    [ref_vector for _, ref_vector in refs],
                    [ref["photoId"] for ref, _ in refs],
                    anchor_ids=[ref["photoId"] for ref, _ in refs
                                if ref["identityAnchor"] or owner in trusted_sources],
                    minimum_core=rules["minimumUsablePhotosForOutlierActions"],
                    core_minimum=rules["identityCoreMinimumSimilarity"],
                    seed_floor=rules["identityCoreMinimumSimilarity"],
                    anchors_only=owner in trusted_sources,
                )
                chosen = [refs[index] for index in audit["core_indices"]]
                evidence["comparisonCoreMode"] = audit["mode"]
                center = nz(np.sum([ref_vector for _, ref_vector in chosen], axis=0)) if chosen else None
                if center is not None and np.linalg.norm(center):
                    evidence["score"] = float(np.clip(vector @ center, -1., 1.))
                    evidence["band"] = score_band(evidence["score"], policy)
                    evidence["comparisonReferences"] = [
                        {key: ref[key] for key in ("photoId", "currentPath", "sha256", "measurementSha256")}
                        for ref, _ in chosen
                    ]
                else:
                    reason = "independent comparison core unavailable"
            else:
                reason = "no independent comparison reference"
        evidence["unavailableReason"] = reason
        reasons = []
        cast_core = cast_core_release and owner.split("/", 1)[0] in CAST and not is_trusted
        named_owner = owner in set(named_folders) and not cast_core
        if evidence["score"] is None:
            # IU16: a named identity keeps members that are unscored only for lack of evidence;
            # rejections, stale metadata and ambiguity still release them.
            if named_owner and reason in NAMED_RETAINED_UNSCORED:
                evidence["namedRetained"] = True
            else:
                reasons.append("unscored")
        elif evidence["band"] == "orange" and named_owner:
            # IU16 (user, Nov 24): only truly low (red) members leave a user-named identity.
            evidence["namedRetained"] = True
        elif evidence["band"] in ("red", "orange"):
            reasons.append(f'band:{evidence["band"]}')
        if cast_core:
            minimum = policy["categoryPolicies"][owner.split("/")[0]]["identityCoreMinimumSimilarity"]
            evidence["castCoreMinimum"] = minimum
            if evidence["score"] is None and reason in (
                "no independent comparison reference", "independent comparison core unavailable",
            ):
                reasons.clear()
                evidence["castCoreReviewRequired"] = True
            elif evidence["score"] is not None and evidence["score"] < minimum:
                reasons.append("below-cast-core-minimum")
        evidence["selectionReasons"] = reasons
        if is_trusted:
            evidence["selectionReasons"] = []
            evidence["trustedSourceRetained"] = True
        evidence["castSeed"] = None
        block_reasons = []
        if row["sourceAmbiguous"] or row["identityAmbiguous"]:
            block_reasons.append("source or identity ambiguity")
        if row["rejectionMetadataStale"]:
            block_reasons.append("stale rejected-identity metadata")
        standard = row.get("standardName")
        if standard is not None and (not isinstance(standard, str) or "/" in standard or "\\" in standard):
            raise ValueError(f"{photo_id}: invalid standard filename")
        if (metadata.photo_id_from_name(pathlib.PurePosixPath(row["currentPath"]).name) != photo_id
                and (standard is None or metadata.photo_id_from_name(standard) != photo_id)):
            block_reasons.append("neither source nor standard filename encodes the bound photo ID")
        evidence["bindingBlocked"] = bool(block_reasons)
        evidence["bindingBlockReasons"] = block_reasons
        assessed.append((evidence, binding))
    seed = (_apply_cast_seed([evidence for evidence, _binding in assessed], seed_settings)
            if seed_settings["enabled"] else None)
    for evidence, binding in assessed:
        evidence["selected"] = bool(evidence["selectionReasons"])
        if evidence["selected"]:
            (blocked if evidence["bindingBlocked"] else bindings).append(binding)
    assessed = [evidence for evidence, _binding in assessed]
    return {
        "bindings": bindings, "blockedBindings": blocked, "assessment": assessed,
        "castSeed": seed,
        "policyEvidence": {
            "version": policy.get("version"),
            **({"castCoreRelease": True} if cast_core_release else {}),
            "scoreBands": json.loads(json.dumps(policy["scoreBands"])),
            "photoRoutingReviewMinimum": policy.get("photoRouting", {}).get("reviewMinimum"),
            "castReviewMinimum": policy.get("castAdmission", {}).get("reviewMinimum"),
            "castSeed": dict(seed_settings),
            "categoryReviewThresholds": {
                category: {
                    key: rules[key] for key in ("reviewRouteMinimum", "reviewSuggestionBelowSimilarity")
                    if key in rules
                }
                for category, rules in sorted(policy["categoryPolicies"].items())
                if category in categories
            },
        },
        "planningOnly": True,
    }


def _apply_cast_seed(assessed, settings):
    """Select scored Sisters/Angels members outside the seed for release.

    Per cast identity, the seed is the ``topCount`` highest own scores
    (no matter what the score is) plus every member at or above
    ``releaseBelow``. Seed members are exempt from all fresh release selection,
    including red/orange band release, so each identity keeps
    min(``topCount``, scored members) seeds. Other scored members are released
    in addition to the existing band selection. Unscored members cannot be
    ranked and stay released; ineligible/ambiguous rules are unchanged.
    """
    top, below = settings["topCount"], settings["releaseBelow"]
    identities = {}
    owners = sorted({row["owner"] for row in assessed if row["owner"].split("/", 1)[0] in CAST})
    for owner in owners:
        members = [row for row in assessed if row["owner"] == owner]
        scored = sorted(
            (row for row in members if row["score"] is not None),
            key=lambda row: (-row["score"], row["currentPath"].casefold(), row["currentPath"]),
        )
        for rank, row in enumerate(scored, 1):
            by_rank, by_score = rank <= top, row["score"] >= below
            row["castSeed"] = {
                "rank": rank, "seedMember": by_rank or by_score,
                "basis": ("top-count-and-threshold" if by_rank and by_score else
                          "top-count" if by_rank else "threshold" if by_score else None),
                "exemptedSelectionReasons": [],
            }
            if by_rank or by_score:
                # Scored rows can only carry band reasons; the seed overrides them.
                row["castSeed"]["exemptedSelectionReasons"] = list(row["selectionReasons"])
                row["selectionReasons"].clear()
            elif not row["selectionReasons"] and not row.get("trustedSource"):
                row["selectionReasons"].append("cast-seed-release")
        identities[owner] = {
            "memberCount": len(members), "scoredCount": len(scored),
            "seedPhotoIds": [row["photoId"] for row in scored if row["castSeed"]["seedMember"]],
            "seedBandExemptPhotoIds": [row["photoId"] for row in scored
                                       if row["castSeed"]["exemptedSelectionReasons"]],
            "seedReleasedPhotoIds": [row["photoId"] for row in scored
                                     if "cast-seed-release" in row["selectionReasons"]],
            "bandReleasedPhotoIds": [row["photoId"] for row in scored
                                     if any(reason.startswith("band:") for reason in row["selectionReasons"])],
            "unscoredReleasedPhotoIds": sorted(row["photoId"] for row in members
                                               if row["score"] is None and not row.get("trustedSource")),
        }
    return {
        "scope": "Sisters/Angels named Galleries in the fresh Sandbox source release only",
        "topCount": top, "releaseBelow": below, "identities": identities,
        "seedKeptCount": sum(len(item["seedPhotoIds"]) for item in identities.values()),
        "seedReleaseCount": sum(len(item["seedReleasedPhotoIds"]) for item in identities.values()),
    }


def reference_rows(space, cores, catalog):
    rows = {folder: [] for folder in cores}
    for photo in space.photos:
        photo_id = metadata.photo_id_from_name(photo.name)
        if photo.key not in cores or photo_id not in cores[photo.key]["corePhotoIds"]:
            continue
        checksum = metadata.content_sha256(photo.path)
        rows[photo.key].append({
            "photoId": photo_id, "sha256": checksum, "vector": photo.vec,
            **({"measurementSha256": cores[photo.key]["trustedMeasurementHashes"][photo_id]}
               if "trustedMeasurementHashes" in cores[photo.key] else {}),
            "qualityEligible": (
                photo.usable(space.st["minFace"]) and photo.faces == 1
                and getattr(photo, "f2", 0.) <= space.st["multiFace"]
            ),
            **rejections.candidate_state(catalog, photo_id, checksum),
        })
    return rows


def context(cores, references, policy, *, locked=False, lower_category_routing=True):
    if type(lower_category_routing) is not bool:
        raise ValueError("lower-category photo routing must be explicit")
    basis = {
        folder: protection._independent([
            row for row in rows
            if row["qualityEligible"] and not row.get("rejectionMetadataStale")
            and folder not in rejections.excluded_folders([row], cores)
        ], policy)
        for folder, rows in references.items()
    }
    fingerprint = {
        "cores": {folder: core["vector"].tolist() for folder, core in sorted(cores.items())},
        "references": {
            folder: [{"photoId": row["photoId"], "sha256": row["sha256"],
                      "vector": row["vector"].tolist()} for row in rows]
            for folder, rows in sorted(basis.items())
        },
    }
    return {
        "references": references, "independent": basis, "locked": locked,
        "lowerCategoryRouting": lower_category_routing,
        "castVectors": {
            folder: core["vector"] for folder, core in cores.items() if folder.split("/", 1)[0] in CAST
        },
        "referenceKeys": {
            folder: ({row["photoId"] for row in rows}, {row["sha256"] for row in rows})
            for folder, rows in references.items()
        },
        "referenceVersion": hashlib.sha256(
            json.dumps(fingerprint, sort_keys=True, allow_nan=False).encode()
        ).hexdigest(),
    }


def home_score(candidate, cores, admission):
    """An existing Gallery member's score against its own core without itself; None otherwise."""
    source = candidate.get("sourceFolder")
    if (not candidate.get("rebaseCandidate") or candidate.get("sourceBucket") != "Gallery"
            or source not in cores):
        return None
    rows = [
        row for row in ((admission or {}).get("references") or {}).get(source, [])
        if row["photoId"] != candidate["photoId"] and row["sha256"] != candidate.get("sha256")
    ]
    if rows:
        vector = nz(np.mean([row["vector"] for row in rows], axis=0))
    elif candidate["photoId"] in cores[source].get("corePhotoIds", ()):
        return None
    else:
        vector = cores[source]["vector"]
    if not np.linalg.norm(vector):
        return None
    return float(np.clip(candidate["vector"] @ vector, -1., 1.))


def beats_home(score, home, policy):
    """IU13a: an existing member moves only when the rival beats its home score by the own-core lead."""
    return home is None or score >= home + policy["photoRouting"]["minimumOwnCoreLead"]


def cast_route(candidate, cores, policy, admission):
    """Return one terminal cast decision, or None for ordinary lower routing."""
    if candidate["side"] != "Prospects":
        return None
    settings = policy["castAdmission"]
    excluded = rejections.excluded_folders([candidate], cores)
    if admission.get("redRelease") and candidate.get("redRelease") and candidate.get("detachedOutlier"):
        excluded.add(candidate["sourceFolder"])
    for pair in policy["runtimeSettings"]["different"]:
        if candidate["sourceFolder"] in pair:
            excluded.update(folder for folder in pair if folder != candidate["sourceFolder"])
    ranked = []
    for folder, core in cores.items():
        if folder.split("/", 1)[0] not in CAST or folder in excluded:
            continue
        refs = admission["references"].get(folder, [])
        keys = admission["referenceKeys"].get(folder, (set(), set()))
        if candidate["photoId"] in keys[0] or candidate.get("sha256") in keys[1]:
            remaining = [
                row for row in refs if row["photoId"] != candidate["photoId"]
                and row["sha256"] != candidate.get("sha256") and row["qualityEligible"]
                and not row.get("rejectionMetadataStale")
            ]
            if not remaining:
                continue
            vector = nz(np.mean([row["vector"] for row in remaining], axis=0))
        else:
            vector = admission["castVectors"].get(folder, core["vector"])
        if not np.linalg.norm(vector):
            continue
        ranked.append((float(np.clip(candidate["vector"] @ vector, -1., 1.)), folder))
    ranked.sort(key=lambda row: (-row[0], row[1].casefold(), row[1]))
    if not ranked or ranked[0][0] < settings["reviewMinimum"]:
        return None
    score, folder = ranked[0]
    if not beats_home(score, home_score(candidate, cores, admission), policy):
        # The home identity keeps the member; ordinary routing applies the same rule.
        return None
    rules = policy["categoryPolicies"][folder.split("/", 1)[0]]
    lead = score - ranked[1][0] if len(ranked) > 1 else 2.
    floor = rules.get("galleryAdmissionMinimumSimilarity", rules["photoRouteMinimum"])
    witnesses = [
        row for row in admission["independent"].get(folder, [])
        if row["photoId"] != candidate["photoId"]
        and row["sha256"] != candidate.get("sha256")
        and float(candidate["vector"] @ row["vector"]) <= policy["identityActions"]["independentEvidenceMaximumSimilarity"]
    ]
    enough = len(witnesses) >= settings["minimumIndependentReferences"]
    blockers = [other for other_score, other in ranked[1:] if score - other_score < rules["photoRouteMargin"]]
    approved = {frozenset(pair) for pair in settings["approvedClosePairs"]}
    close = bool(blockers) and all(frozenset((folder, other)) in approved for other in blockers)
    gallery = score >= floor and enough and rules.get("galleryAdmissionEnabled", False)
    mode = (
        "supported-gallery" if gallery and not blockers else
        "optimistic-gallery" if gallery and close else
        "ambiguous-review" if blockers else "named-review"
    )
    evidence = {
        "mode": mode, "winner": folder, "score": score, "margin": lead,
        "alternatives": [{"folder": other, "score": other_score} for other_score, other in ranked[1:]],
        "closePairs": [
            {"folders": [folder, other],
             "coreSimilarity": float(np.clip(cores[folder]["vector"] @ cores[other]["vector"], -1., 1.))}
            for other in blockers if frozenset((folder, other)) in approved
        ],
    }
    row = {
        "photoId": candidate["photoId"], "sourceFolder": candidate["sourceFolder"],
        "sourceBucket": candidate["sourceBucket"], "bestMatch": folder, "bestScore": score,
        "castAdmission": evidence, "referenceVersion": admission["referenceVersion"],
        "independentSupportCount": len(witnesses),
        "supportPhotoIds": [ref["photoId"] for ref in witnesses],
        "referenceEligible": mode == "supported-gallery" and reference_quality(candidate) and all(
            ref["photoId"] != candidate["photoId"]
            and ref["sha256"] != candidate.get("sha256")
            and float(candidate["vector"] @ ref["vector"]) <= policy["identityActions"]["independentEvidenceMaximumSimilarity"]
            for ref in admission["references"].get(folder, [])
        ),
        "lowerCategoryEvidence": sorted([
            {"folder": other, "score": float(np.clip(candidate["vector"] @ core["vector"], -1., 1.))}
            for other, core in cores.items()
            if other.split("/", 1)[0] in ("Models", "Prospects", "Potentials")
        ], key=lambda item: (-item["score"], item["folder"])),
    }
    if not candidate.get("qualityEligible", False):
        return "held", {**row, "preserveStaged": True, "reason": "cast candidate lacks eligible single-face quality"}
    if admission["locked"]:
        return "held", {**row, "preserveStaged": True, "reason": "cast receiving is locked for this run; rivals remain visible"}
    if mode.endswith("gallery"):
        row.update(
            destination=folder, destinationType="existing",
            reason="independent cast Gallery admission" if mode == "supported-gallery" else
            "approved close-pair Gallery placement; high rival, unconfirmed, non-core and unprotected",
        )
        if lead == 0:
            row["reason"] += "; exact cast tie: stable folder order is storage-only, not identity certainty"
        return "assignments", row
    if rules["reviewAdmissionEnabled"]:
        row.update(
            reviewDestination=f"{folder}/review", referenceEligible=False,
            reason=("cast ambiguity; provisional Review, not a new identity" if blockers else
                    "cast likeness requires Review: Gallery score, receiving or independent support gate not met"),
        )
        if lead == 0:
            row["reason"] += "; exact cast tie: stable folder order is storage-only, not identity certainty"
        return "held", row
    return "held", {**row, "preserveStaged": True, "reason": "cast Review admission is disabled"}


def refresh_references(cores, references, *, retire_ids=(), retire_sha256=(), retire_measurement_sha256=()):
    """Rebuild frozen cores without retired IDs or content, without mutating inputs."""
    retired, retired_content = set(retire_ids), set(retire_sha256)
    retired_measurements = set(retire_measurement_sha256)
    for folder, rows in references.items():
        trusted = cores[folder].get("trustedSourceHashes")
        if trusted is not None and any(trusted.get(row["photoId"]) != row["sha256"] for row in rows):
            raise ValueError(f"{folder}: reference is not bound to a trusted source")
        measured = cores[folder].get("trustedMeasurementHashes")
        if measured is not None:
            if any(measured.get(row["photoId"]) != row.get("measurementSha256") for row in rows):
                raise ValueError(f"{folder}: reference measurement is not bound to the trusted source")
            if len({row["measurementSha256"] for row in rows}) != len(rows):
                raise ValueError(f"{folder}: duplicate trusted reference measurement")
    remaining = {
        folder: [
            row for row in rows
            if row["photoId"] not in retired and row["sha256"] not in retired_content
            and row.get("measurementSha256") not in retired_measurements
        ]
        for folder, rows in references.items()
    }
    refreshed = {}
    for folder, rows in remaining.items():
        if not rows:
            continue
        vector = nz(np.mean([row["vector"] for row in rows], axis=0))
        if not np.linalg.norm(vector):
            continue
        refreshed[folder] = {
            **cores[folder], "vector": vector,
            "corePhotoIds": [row["photoId"] for row in rows],
        }
    return refreshed, {folder: remaining[folder] for folder in refreshed}


def _validate_red_references(cores, references):
    if set(cores) != set(references):
        raise ValueError("red release requires a complete frozen reference inventory")
    seen = set()
    shape = None
    for folder, core in cores.items():
        vector = np.asarray(core["vector"], dtype=float)
        if (vector.ndim != 1 or not np.isfinite(vector).all()
                or not np.isclose(np.linalg.norm(vector), 1.)):
            raise ValueError(f"{folder}: invalid frozen core vector")
        if shape is None:
            shape = vector.shape
        elif vector.shape != shape:
            raise ValueError(f"{folder}: inconsistent frozen vector dimensions")
        ids = core["corePhotoIds"]
        rows = references[folder]
        row_ids = [row["photoId"] for row in rows]
        if (not ids or len(ids) != len(set(ids)) or len(row_ids) != len(set(row_ids))
                or set(ids) != set(row_ids) or seen.intersection(row_ids)):
            raise ValueError(f"{folder}: incomplete or ambiguous frozen references")
        seen.update(row_ids)
        vectors = []
        for row in rows:
            reference = np.asarray(row["vector"], dtype=float)
            if (not isinstance(row["photoId"], str) or not row["photoId"]
                    or not isinstance(row["sha256"], str)
                    or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
                    or reference.shape != shape or not np.isfinite(reference).all()
                    or not np.isclose(np.linalg.norm(reference), 1.)):
                raise ValueError(f"{folder}: invalid frozen reference")
            vectors.append(reference)
        rebuilt = nz(np.mean(vectors, axis=0))
        if not np.allclose(vector, rebuilt, rtol=1e-6, atol=1e-8):
            raise ValueError(f"{folder}: frozen core differs from its references")
    return shape


def score_nonvoting_duplicates(api, candidates, cores, references, settings, policy, canonical_sources, *, locked=False):
    """Score bound non-voters individually against eligible frozen references.

    The caller must verify source bytes, canonical selection and measurements. This
    helper does not publish or grant reference authority. Each candidate is routed
    as an intake candidate, with its actual source restored in the returned decision;
    no candidate may form a cluster or become a reference for another candidate.
    """
    def relative(path):
        if (not isinstance(path, str) or not path or path.startswith("/") or "\\" in path or ":" in path
                or any(part in ("", ".", "..") for part in path.split("/"))):
            raise ValueError("non-voting candidate has an invalid source path")
        return path

    def sha(value):
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError("non-voting candidate has an invalid source SHA-256")
        return value

    if not isinstance(candidates, list) or not isinstance(canonical_sources, list):
        raise ValueError("non-voting candidates and canonical sources must be lists")
    if type(locked) is not bool:
        raise ValueError("non-voting cast lock must be explicit")
    canonical_by_path, canonical_by_id = {}, {}
    for row in canonical_sources:
        if not isinstance(row, dict):
            raise ValueError("non-voting canonical source is invalid")
        path, digest, photo_id = relative(row.get("source")), sha(row.get("sourceHash")), row.get("photoId")
        if not isinstance(photo_id, str) or not photo_id or photo_id != photo_id.strip():
            raise ValueError("non-voting canonical source lacks a stable ID")
        if path.casefold() in canonical_by_path or photo_id in canonical_by_id:
            raise ValueError("non-voting canonical source is ambiguous")
        canonical_by_path[path.casefold()] = (path, photo_id, digest)
        canonical_by_id[photo_id] = path

    _validate_red_references(cores, references)
    reference_content = set()
    for folder, rows in references.items():
        for row in rows:
            if (row.get("qualityEligible") is not True or row.get("rejectionMetadataStale")
                    or folder in rejections.excluded_folders([row], cores)):
                raise ValueError(f"{folder}: non-voting scoring requires eligible references")
            if row["sha256"] in reference_content:
                raise ValueError("non-voting scoring has duplicate reference content")
            reference_content.add(row["sha256"])

    ids, paths, results = set(), set(), []
    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("non-voting candidate is invalid")
        photo_id = candidate.get("photoId")
        if not isinstance(photo_id, str) or not photo_id or photo_id != photo_id.strip():
            raise ValueError("non-voting candidate lacks a stable ID")
        flags = ("protected", "workflowSelected", "identityProtected", "explicitReviewPlacement")
        rejection_stale = candidate.get("rejectionMetadataStale", False)
        rejected = candidate.get("rejectedPersonIds")
        if (any(type(candidate.get(flag)) is not bool for flag in flags)
                or type(rejection_stale) is not bool
                or (rejection_stale is False and (
                    not isinstance(rejected, list)
                    or any(not isinstance(item, str) or not item for item in rejected)))):
            raise ValueError(f"{photo_id}: non-voting guard evidence is missing or invalid")
        source = relative(candidate.get("source"))
        digest = sha(candidate.get("sourceHash"))
        canonical_source = relative(candidate.get("contentVoteCanonicalSource"))
        canonical_id = candidate.get("contentVoteCanonicalId")
        if (photo_id in ids or source.casefold() in paths
                or candidate.get("sourceStatus") != "same-content-nonvoting"
                or candidate.get("contentVoteStatus") != "nonvoting-duplicate-content"
                or candidate.get("sha256") != digest
                or canonical_by_path.get(canonical_source.casefold()) != (canonical_source, canonical_id, digest)
                or canonical_id == photo_id or source.casefold() == canonical_source.casefold()
                or type(candidate.get("qualityEligible")) is not bool):
            raise ValueError(f"{photo_id}: non-voting candidate or canonical binding is ambiguous or stale")
        parts = pathlib.PurePosixPath(source).parts
        bucket = candidate.get("sourceBucket")
        if (len(parts) < 3 or parts[-2] not in ("gallery", "review")
                or "/".join(parts[:-2]) != candidate.get("sourceFolder")
                or bucket not in ("Gallery", "Review", "Pool")
                or (bucket == "Pool" and (parts[-2] != "gallery" or parts[:-2] != ("Various",)))
                or (bucket != "Pool" and bucket.lower() != parts[-2])):
            raise ValueError(f"{photo_id}: non-voting source owner or bucket differs")
        ids.add(photo_id)
        paths.add(source.casefold())

        excluded = []
        for rows in references.values():
            for reference in rows:
                if reference["photoId"] == photo_id and reference["sha256"] != digest:
                    raise ValueError(f"{photo_id}: reference ID is bound to different content")
                if reference["photoId"] == photo_id or reference["sha256"] == digest:
                    excluded.append(reference["photoId"])
        frozen, frozen_rows = refresh_references(
            cores, references, retire_ids=(photo_id,), retire_sha256=(digest,),
        )
        admission = context(frozen, frozen_rows, policy, locked=locked)
        admission["deferGrouping"] = True
        try:
            measured_vector = np.asarray(candidate.get("vector"), dtype=float)
        except (TypeError, ValueError):
            measured_vector = np.asarray([])
        with np.errstate(over="ignore", invalid="ignore"):
            norm = np.linalg.norm(measured_vector)
        if (measured_vector.ndim != 1 or not measured_vector.size
                or not np.isfinite(measured_vector).all() or not np.isfinite(norm) or norm == 0):
            measured_vector = None
        # Matching uses the intake role, not a fabricated source path or owner.
        scoring = {**candidate, "sourceBucket": "Pool", "rebaseCandidate": False,
                   "detachedOutlier": False, "vector": measured_vector}
        planned = api.plan_reconciliation(
            [scoring], frozen, assign=settings["assign"], margin=settings["margin"],
            cluster=policy["identityActions"]["identityClusterMinimumSimilarity"],
            minimum_cluster=settings["minCluster"], cast_merge=policy["identityActions"]["autoMergeMinimum"],
            names_taken=(), name_factory=api.invent_name, policy=policy, admission_context=admission,
        )
        decisions = planned["assignments"] + planned["held"]
        if (planned["clusters"] or len(decisions) != 1
                or decisions[0].get("photoId") != photo_id
                or decisions[0].get("sourceFolder") != candidate["sourceFolder"]
                or decisions[0].get("sourceBucket") != "Pool"
                or decisions[0].get("destinationType") == "provisional"
                or (decisions[0].get("destination") and decisions[0].get("reviewDestination"))):
            raise ValueError(f"{photo_id}: non-voting scoring did not conserve its candidate")
        decision = {**decisions[0], "sourceBucket": bucket, "referenceEligible": False}
        score = decision.get("bestScore")
        if score is not None and (isinstance(score, bool) or not isinstance(score, (int, float, np.number))
                                  or not np.isfinite(score)):
            raise ValueError(f"{photo_id}: non-voting scoring returned an invalid score")
        comparisons = []
        if candidate["qualityEligible"] and not rejection_stale and measured_vector is not None:
            vector = nz(measured_vector)
            excluded_folders = rejections.excluded_folders([candidate], frozen)
            for folder, core in frozen.items():
                if (folder in excluded_folders or core["side"] != candidate.get("side")
                        or vector.shape != np.asarray(core["vector"]).shape):
                    continue
                if folder.split("/", 1)[0] in CAST and any(
                    candidate["sourceFolder"] in pair and folder in pair
                    and folder != candidate["sourceFolder"]
                    for pair in policy["runtimeSettings"]["different"]
                ):
                    continue
                comparisons.append({"folder": folder, "score": float(vector @ core["vector"])})
        comparisons.sort(key=lambda row: (-row["score"], row["folder"].casefold(), row["folder"]))
        if score is not None:
            matched = [row for row in comparisons if row["folder"] == decision.get("bestMatch")]
            if len(matched) != 1 or not np.isclose(score, matched[0]["score"], rtol=0., atol=0.00005 + 1e-12):
                raise ValueError(f"{photo_id}: non-voting decision score differs from independent comparisons")
        decision.setdefault("bestScore", None)
        decision.setdefault("bestMatch", None)
        results.append({
            "photoId": photo_id, "source": source, "sha256": digest,
            "canonicalPhotoId": canonical_id, "canonicalSource": canonical_source,
            "excludedReferencePhotoIds": sorted(excluded),
            "referenceVersion": admission["referenceVersion"],
            "scoreStatus": "available" if comparisons else "unavailable",
            "comparisons": comparisons,
            "decision": decision,
        })
    if ids.intersection(canonical_by_id) or paths.intersection(canonical_by_path):
        raise ValueError("non-voting canonical source is also a candidate")
    return {"results": sorted(results, key=lambda row: row["photoId"]), "clusters": []}


def follow_nonvoting_provisional(scored, candidates, voting_candidates, decisions, clusters, *, locked=False):
    """Attach exact duplicates after voting, without changing cluster membership or votes."""
    voters = {}
    for row in voting_candidates:
        photo_id = row.get("photoId")
        if not photo_id or photo_id in voters:
            raise ValueError("ambiguous voting candidate in non-voting cluster evidence")
        voters[photo_id] = row
    by_id = {}
    for row in decisions:
        by_id.setdefault(row.get("photoId"), []).append(row)
    duplicates = {row["photoId"]: row for row in candidates}
    if len(duplicates) != len(candidates):
        raise ValueError("ambiguous non-voting candidate in cluster evidence")
    results = []
    for original in scored["results"]:
        result = dict(original)
        candidate = duplicates.get(result["photoId"])
        if candidate is None:
            raise ValueError("non-voting score has no bound candidate")
        canonical_id = result["canonicalPhotoId"]
        if (
            candidate.get("source") != result.get("source")
            or candidate.get("sourceHash") != result.get("sha256")
            or candidate.get("sha256") != result.get("sha256")
            or candidate.get("contentVoteCanonicalId") != canonical_id
            or candidate.get("contentVoteCanonicalSource") != result.get("canonicalSource")
            or candidate.get("sourceStatus") != "same-content-nonvoting"
            or candidate.get("contentVoteStatus") != "nonvoting-duplicate-content"
        ):
            raise ValueError(f"{result['photoId']}: non-voting scored binding changed")
        canonical = voters.get(canonical_id)
        canonical_decisions = by_id.get(canonical_id, [])
        if canonical is None:
            results.append(result)
            continue
        if len(canonical_decisions) != 1:
            raise ValueError(f"{canonical_id}: canonical final decision is missing or ambiguous")
        decision = canonical_decisions[0]
        if decision.get("destinationType") != "provisional":
            results.append(result)
            continue
        if (
            canonical.get("source") != result["canonicalSource"]
            or canonical.get("sha256") != result["sha256"]
            or canonical.get("sourceFolder") != decision.get("sourceFolder")
            or canonical.get("sourceBucket") != decision.get("sourceBucket")
            or decision.get("normalAdmission") is not True
            or not decision.get("referenceVersion")
            or canonical.get("qualityEligible") is not True
            or canonical.get("rejectionMetadataStale")
            or decision.get("preserveStaged")
        ):
            raise ValueError(f"{canonical_id}: canonical provisional decision is stale or unbound")
        cluster_id, destination = decision.get("clusterId"), decision.get("destination")
        matching = [group for group in clusters if group.get("clusterId") == cluster_id]
        if len(matching) != 1:
            raise ValueError(f"{canonical_id}: canonical provisional cluster is missing or ambiguous")
        group = matching[0]
        members, core_ids = group.get("photoIds"), group.get("corePhotoIds")
        if (
            not isinstance(members, list) or not isinstance(core_ids, list)
            or not members or not core_ids
            or any(not isinstance(item, str) or not item for item in members + core_ids)
            or len(members) != len(set(members)) or len(core_ids) != len(set(core_ids))
            or not set(core_ids).issubset(members) or canonical_id not in members
            or result["photoId"] in members or group.get("destination") != destination
            or not isinstance(destination, str) or len(destination.split("/")) != 2
            or any(part in ("", ".", "..") or "\\" in part or ":" in part for part in destination.split("/"))
            or group.get("destinationType") != "provisional"
            or cluster_id != hashlib.sha256("\n".join(sorted(members)).encode()).hexdigest()[:16]
            or sum(
                canonical_id in other["photoIds"]
                for other in clusters if isinstance(other.get("photoIds"), list)
            ) != 1
        ):
            raise ValueError(f"{canonical_id}: canonical provisional cluster membership is ambiguous")
        for member in members:
            member_decisions = by_id.get(member, [])
            if (
                member not in voters or len(member_decisions) != 1
                or member_decisions[0].get("destination") != destination
                or member_decisions[0].get("clusterId") != cluster_id
                or member_decisions[0].get("destinationType") != "provisional"
                or member_decisions[0].get("referenceVersion") != decision["referenceVersion"]
                or member_decisions[0].get("normalAdmission") is not True
                or member_decisions[0].get("sourceFolder") != voters[member].get("sourceFolder")
                or member_decisions[0].get("sourceBucket") != voters[member].get("sourceBucket")
            ):
                raise ValueError(f"{canonical_id}: provisional cluster final decisions conflict")
        guards = (
            candidate.get("protected") or candidate.get("workflowSelected")
            or candidate.get("identityProtected") or candidate.get("explicitReviewPlacement")
            or candidate.get("rejectionMetadataStale") or not candidate.get("qualityEligible")
        )
        if guards or (locked and str(destination).split("/", 1)[0] in CAST):
            result["decision"] = {
                **result["decision"], "destination": None, "reviewDestination": None,
                "preserveStaged": True, "referenceEligible": False,
                "reason": "non-voting provisional placement blocked by quality, protection, Review, rejection or cast lock",
            }
            if not candidate.get("qualityEligible") or candidate.get("rejectionMetadataStale"):
                result.update(scoreStatus="unavailable", comparisons=[])
                result["decision"].update(bestScore=None, bestMatch=None)
            results.append(result)
            continue
        if candidate.get("rejectedPersonIds"):
            result["decision"] = {
                **result["decision"], "destination": None, "reviewDestination": None,
                "preserveStaged": True, "referenceEligible": False,
                "reason": "provisional identity cannot be bound safely to the candidate's rejected identities",
            }
            results.append(result)
            continue
        try:
            measured = np.asarray(candidate.get("vector"), dtype=float)
        except (TypeError, ValueError):
            measured = np.asarray([])
        with np.errstate(over="ignore", invalid="ignore"):
            measured_norm = np.linalg.norm(measured)
        if (measured.ndim != 1 or not measured.size or not np.isfinite(measured).all()
                or not np.isfinite(measured_norm) or not measured_norm):
            result["decision"] = {
                **result["decision"], "destination": None, "reviewDestination": None,
                "preserveStaged": True, "referenceEligible": False,
                "bestScore": None, "bestMatch": None,
                "reason": "non-voting provisional placement lacks an eligible measured vector",
            }
            result.update(scoreStatus="unavailable", comparisons=[])
            results.append(result)
            continue
        measured_sha = candidate.get("measurementSha256")
        if (
            not isinstance(measured_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", measured_sha)
            or measured_sha != canonical.get("measurementSha256")
        ):
            raise ValueError(f"{result['photoId']}: canonical prepared measurement bytes differ")
        try:
            canonical_vector = np.asarray(canonical.get("vector"), dtype=float)
        except (TypeError, ValueError):
            canonical_vector = np.asarray([])
        if (
            canonical_vector.shape != measured.shape or not np.isfinite(canonical_vector).all()
            or not np.allclose(measured, canonical_vector, rtol=1e-6, atol=1e-8)
        ):
            raise ValueError(f"{result['photoId']}: canonical and duplicate measurements differ")
        refs, content_seen = [], set()
        for member in core_ids:
            voter = voters[member]
            vector = np.asarray(voter.get("vector"), dtype=float)
            checksum = voter.get("sha256")
            if (
                voter.get("qualityEligible") is not True or voter.get("rejectionMetadataStale")
                or not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-f]{64}", checksum)
                or checksum in content_seen or vector.shape != measured.shape
                or not np.isfinite(vector).all() or not np.isclose(np.linalg.norm(vector), 1.)
            ):
                raise ValueError(f"{canonical_id}: provisional core measurement is incomplete or ambiguous")
            content_seen.add(checksum)
            if checksum != result["sha256"] and member != result["photoId"]:
                refs.append(voter)
        core = nz(np.mean([row["vector"] for row in refs], axis=0)) if refs else None
        score = float(nz(measured) @ core) if core is not None and np.linalg.norm(core) else None
        result["provisionalEvidence"] = {
            "clusterId": cluster_id, "destination": destination,
            "photoIds": list(members), "corePhotoIds": list(core_ids),
            "canonicalCoreMember": canonical_id in core_ids,
            "independentReferencePhotoIds": [row["photoId"] for row in refs],
            "independentReferenceSHA256": [row["sha256"] for row in refs],
            "scoreStatus": "available" if score is not None else "unavailable",
            "score": score, "measurementSha256": measured_sha,
            "canonicalReferenceVersion": decision["referenceVersion"],
        }
        result["decision"] = {
            "photoId": result["photoId"], "sourceFolder": candidate["sourceFolder"],
            "sourceBucket": candidate["sourceBucket"], "destination": destination,
            "destinationType": "provisional", "clusterId": cluster_id,
            "bestMatch": destination if score is not None else None,
            "bestScore": score, "referenceVersion": result["referenceVersion"],
            "referenceEligible": False,
            "reason": "exact-content non-voter follows the bound canonical provisional decision; no additional vote",
        }
        results.append(result)
    if {row["photoId"] for row in results} != set(duplicates) or len(results) != len(duplicates):
        raise ValueError("non-voting scored results are missing or ambiguous")
    return {"results": results, "clusters": []}


def final_reference_round(report):
    """Return the last recorded round's snapshot and history (single-pass or two-round)."""
    snapshots = report.get("referenceSnapshots")
    rounds = report.get("matchingRounds")
    expected = [1] if report.get("singlePass") is True else [1, 2]
    if (not isinstance(snapshots, dict) or not isinstance(rounds, list)
            or [row.get("round") if isinstance(row, dict) else None for row in rounds] != expected
            or sorted(snapshots) != [str(index) for index in expected]):
        raise ValueError("non-voting scoring lacks a complete reference round history")
    snapshot, history = snapshots[str(expected[-1])], rounds[-1]
    if (not isinstance(snapshot, dict) or not isinstance(snapshot.get("photoIds"), dict)
            or not isinstance(history.get("retiredReferenceIds"), list)):
        raise ValueError("non-voting scoring lacks a complete reference round history")
    return snapshot, history


def final_nonvoting_references(cores, references, voting_candidates, report, policy, *, locked=False):
    """Reconstruct the recorded final-round basis, then retire its final departures."""
    _validate_red_references(cores, references)
    if not isinstance(voting_candidates, list) or not isinstance(report, dict):
        raise ValueError("non-voting final reference evidence is invalid")
    snapshot, final_history = final_reference_round(report)
    initial_refs = {row["photoId"]: row for rows in references.values() for row in rows}
    voters = {}
    for candidate in voting_candidates:
        photo_id = candidate.get("photoId")
        if not photo_id or photo_id in voters:
            raise ValueError("non-voting final reference candidates are ambiguous")
        voters[photo_id] = candidate
    reconstructed = {}
    seen = set()
    for folder, photo_ids in snapshot["photoIds"].items():
        if (folder not in cores or not isinstance(photo_ids, list) or not photo_ids
                or len(photo_ids) != len(set(photo_ids)) or seen.intersection(photo_ids)):
            raise ValueError("non-voting final reference snapshot is ambiguous")
        seen.update(photo_ids)
        reconstructed[folder] = []
        for photo_id in photo_ids:
            ref, candidate = initial_refs.get(photo_id), voters.get(photo_id)
            if candidate is not None and ref is not None:
                try:
                    same_vector = np.allclose(candidate["vector"], ref["vector"], rtol=1e-6, atol=1e-8)
                except (KeyError, TypeError, ValueError):
                    same_vector = False
                if candidate.get("sha256") != ref["sha256"] or not same_vector:
                    raise ValueError(f"{photo_id}: candidate and frozen reference evidence differ")
            if ref is None and candidate is not None:
                ref = {
                    "photoId": photo_id, "sha256": candidate.get("sha256"),
                    "vector": candidate.get("vector"), "qualityEligible": candidate.get("qualityEligible"),
                    **{key: candidate[key] for key in ("rejectionMetadataStale", "rejectedPersonIds")
                       if key in candidate},
                }
            if ref is None:
                raise ValueError(f"{photo_id}: final voting reference cannot be reconstructed")
            reconstructed[folder].append(ref)
    frozen, reconstructed = refresh_references(cores, reconstructed)
    _validate_red_references(frozen, reconstructed)
    if context(frozen, reconstructed, policy, locked=locked)["referenceVersion"] != snapshot.get("referenceVersion"):
        raise ValueError("non-voting reference snapshot fingerprint differs")
    decisions = report.get("assignments", []) + report.get("held", [])
    by_id = {}
    for decision in decisions:
        by_id.setdefault(decision.get("photoId"), []).append(decision)
    retired = final_history["retiredReferenceIds"]
    if len(retired) != len(set(retired)):
        raise ValueError("non-voting final retirement history is ambiguous")
    for photo_id in retired:
        entries = by_id.get(photo_id, [])
        if len(entries) != 1:
            raise ValueError(f"{photo_id}: final retiring decision is missing or ambiguous")
        decision = entries[0]
        review = decision.get("reviewDestination")
        target = decision.get("destination") or (review.rsplit("/", 1)[0] if review else None)
        if not target or (target == decision.get("sourceFolder") and not review):
            raise ValueError(f"{photo_id}: final retirement differs from its decision")
    # A release residual reassessment can change a held decision after the
    # round-two history was recorded; it cannot remain a voting reference.
    retired = set(retired) | {
        row["photoId"] for row in decisions if row.get("residualScoring")
    }
    retired_hashes = {
        row["sha256"] for rows in reconstructed.values() for row in rows
        if row["photoId"] in retired
    }
    final_cores, final_rows = refresh_references(
        frozen, reconstructed, retire_ids=retired, retire_sha256=retired_hashes,
    )
    return {
        "cores": final_cores, "references": final_rows,
        "referenceVersion": context(final_cores, final_rows, policy, locked=locked)["referenceVersion"],
        "retiredReferenceIds": sorted(retired),
        "retiredReferenceSHA256": sorted(retired_hashes),
    }


def reconsider_nonvoting_holds(api, candidates, cores, references, settings, policy, canonical_sources,
                               voting_candidates, report, *, locked=False, include_named_gallery=False):
    """Reconsider bound non-voters without adding any identity vote.

    The caller must verify classified source and canonical bytes, measurements,
    and all guard flags. Existing placements are never replaced by a weaker
    provisional-follow proposal; unsupported cases remain explicit holds.
    Named Gallery is opt-in, scoring-only and requires its own bound prepared
    measurement; a missing measurement remains unavailable, never borrowed
    from its keeper. A separate ownership-retirement transaction is needed
    before a Gallery proposal can become a move.
    """
    if type(include_named_gallery) is not bool:
        raise ValueError("named Gallery non-voting reconsideration must be explicit")
    def valid_source(source, photo_id, standard=None):
        if (not isinstance(source, str) or not source or "\\" in source or ":" in source
                or any(part in ("", ".", "..") for part in source.split("/"))):
            return False
        parts = pathlib.PurePosixPath(source).parts
        return (
            len(parts) in (3, 4)
            and parts[0] in {"Sisters", "Angels", "Models", "Prospects", "Potentials", "Various"}
            and (parts[0] == "Various") == (len(parts) == 3)
            and parts[-2] in ("gallery", "review")
            and (metadata.photo_id_from_name(parts[-1]) == photo_id
                 or (isinstance(standard, str) and "/" not in standard
                     and metadata.photo_id_from_name(standard) == photo_id))
        )

    for candidate in candidates:
        source = candidate.get("source")
        if not valid_source(source, candidate.get("photoId"), candidate.get("standardName")):
            raise ValueError("non-voting reconsideration requires a bound Review or Various source")
        parts = pathlib.PurePosixPath(source).parts
        named_gallery = parts[-2] == "gallery" and parts[0] != "Various"
        if (named_gallery and not include_named_gallery) or candidate.get("side") != "Prospects":
            raise ValueError("non-voting reconsideration requires a bound Review or Various source")
        if named_gallery:
            measured = candidate.get("measurementSha256")
            if candidate.get("vector") is not None and (
                not isinstance(measured, str) or not re.fullmatch(r"[0-9a-f]{64}", measured)
            ):
                raise ValueError(f'{candidate["photoId"]}: named Gallery measurement is not bound')
            if measured is not None and (
                not isinstance(measured, str) or not re.fullmatch(r"[0-9a-f]{64}", measured)
            ):
                raise ValueError(f'{candidate["photoId"]}: invalid named Gallery measurement binding')
    for source in canonical_sources:
        if not valid_source(source.get("source"), source.get("photoId"), source.get("standardName")):
            raise ValueError("non-voting canonical source identity differs from its filename")
    final = final_nonvoting_references(cores, references, voting_candidates, report, policy, locked=locked)
    scored = score_nonvoting_duplicates(
        api, candidates, final["cores"], final["references"], settings, policy,
        canonical_sources, locked=locked,
    )
    by_id = {row["photoId"]: row for row in candidates}
    from .policy import lower_decisive_lead, lower_photo_route

    for row in scored["results"]:
        decision = row["decision"]
        if decision.get("reason") != "close identity rivals need review; nonvoting Review":
            continue
        comparisons = sorted(
            (
                item for item in row.get("comparisons", [])
                if item["folder"].split("/", 1)[0] in ("Models", "Prospects", "Potentials")
                and item["score"] >= policy["scoreBands"]["orange"]["minimum"]
            ),
            key=lambda item: (-item["score"], item["folder"]),
        )
        lower = lower_photo_route(policy, comparisons[0]["folder"].split("/", 1)[0]) if comparisons else None
        if (lower is not None and len(comparisons) > 1
                and not lower_decisive_lead(
                    comparisons[0]["score"] - comparisons[1]["score"], lower["reviewMaximumLead"],
                )):
            row["decision"] = {
                **decision, "destination": None, "reviewDestination": None,
                "preserveStaged": True, "referenceEligible": False,
                "reason": "existing identity rivalry needs review; non-voting source remains staged",
            }

    unresolved = []
    for row in scored["results"]:
        decision = row["decision"]
        if (decision.get("destination") or decision.get("reviewDestination")
                or decision.get("reason") != "unresolved arrival awaits the one qualified reference boundary"):
            continue
        comparisons = row.get("comparisons", [])
        cast_match = locked and any(
            item["folder"].split("/", 1)[0] in CAST
            and item["score"] >= policy["highCastSimilarityMinimum"]
            for item in comparisons
        )
        lower_matches = sorted(
            (
                item for item in comparisons
                if item["folder"].split("/", 1)[0] in ("Models", "Prospects", "Potentials")
            ),
            key=lambda item: (-item["score"], item["folder"]),
        )
        lower_matches = [
            item for item in lower_matches
            if item["score"] >= policy["scoreBands"]["orange"]["minimum"]
        ]
        lower = lower_photo_route(policy, lower_matches[0]["folder"].split("/", 1)[0]) if lower_matches else None
        ambiguous_matches = (
            lower is not None and len(lower_matches) > 1
            and not lower_decisive_lead(
                lower_matches[0]["score"] - lower_matches[1]["score"],
                lower["reviewMaximumLead"],
            )
        )
        if cast_match or ambiguous_matches:
            row["decision"] = {
                **decision, "destination": None, "reviewDestination": None,
                "preserveStaged": True, "referenceEligible": False,
                "reason": (
                    "non-voting provisional follow blocked by cast lock"
                    if cast_match else
                    "non-voting provisional follow blocked because existing identity rivals need review"
                ),
            }
            continue
        unresolved.append(row)
    followed = follow_nonvoting_provisional(
        {"results": unresolved}, [by_id[row["photoId"]] for row in unresolved],
        voting_candidates, report["assignments"] + report["held"], report.get("clusters", []), locked=locked,
    )
    followed_by_id = {row["photoId"]: row for row in followed["results"]}
    voters = {row["photoId"]: row for row in voting_candidates}
    results = []
    for original in scored["results"]:
        result = followed_by_id.get(original["photoId"], original)
        decision = result["decision"]
        if decision.get("destinationType") == "provisional":
            proof = result["provisionalEvidence"]
            if proof["canonicalReferenceVersion"] != final_reference_round(report)[0]["referenceVersion"]:
                raise ValueError(f'{original["photoId"]}: provisional cluster reference version differs')
            measured = nz(np.asarray(by_id[original["photoId"]]["vector"], dtype=float))
            maximum = policy["identityActions"]["independentEvidenceMaximumSimilarity"]
            witnesses = protection._independent([
                voters[photo_id] for photo_id in proof["independentReferencePhotoIds"]
                if float(measured @ voters[photo_id]["vector"]) <= maximum
            ], policy)
            center = nz(np.mean([row["vector"] for row in witnesses], axis=0)) if witnesses else None
            score = float(np.clip(measured @ center, -1., 1.)) if center is not None and np.linalg.norm(center) else None
            proof.update({
                "independentReferencePhotoIds": [row["photoId"] for row in witnesses],
                "independentReferenceSHA256": [row["sha256"] for row in witnesses],
                "independenceMaximumSimilarity": maximum,
                "scoreStatus": "available" if score is not None else "unavailable", "score": score,
            })
            decision["bestScore"] = score
            decision["bestMatch"] = decision["destination"] if score is not None else None
            comparisons = original["comparisons"]
            margin = score - max((item["score"] for item in comparisons), default=-1.) if score is not None else None
            category = decision["destination"].split("/", 1)[0]
            allowed = (
                score is not None and bool(proof["independentReferencePhotoIds"])
                and margin >= 0
                and policy.get("categoryPolicies", {}).get(category) is not None
                and score <= 1. and margin <= 2.
                and evaluate_photo_route(
                    category, score=score, margin=margin, policy=policy, propose=True,
                    lower_category_routing=False,
                )["decision"] == "auto-route"
            )
            proof["distinctIdentityMargin"] = margin
            if not allowed:
                result["decision"] = {
                    **original["decision"], "preserveStaged": True, "referenceEligible": False,
                    "reason": "non-voting provisional follow lacks independent score or ordinary routing margin",
                }
        decision = result["decision"]
        decision["referenceEligible"] = False
        if not decision.get("destination") and not decision.get("reviewDestination"):
            decision["preserveStaged"] = True
        source_parts = pathlib.PurePosixPath(by_id[original["photoId"]]["source"]).parts
        if source_parts[0] != "Various" and source_parts[-2] == "gallery":
            result["routingProposal"] = dict(decision)
            result["decision"] = {
                **decision, "destination": None, "reviewDestination": None,
                "preserveStaged": True, "referenceEligible": False,
                "reason": "named Gallery scoring only; source ownership requires separate retirement",
            }
        results.append(result)
    return {
        "results": results, "clusters": [],
        "finalReferenceVersion": final["referenceVersion"],
        "retiredReferenceIds": final["retiredReferenceIds"],
        "retiredReferenceSHA256": final["retiredReferenceSHA256"],
    }


def _release_bands(bands):
    if (not isinstance(bands, (list, tuple)) or not bands
            or any(band not in ("red", "orange") for band in bands)
            or len(set(bands)) != len(bands)):
        raise ValueError("release bands must uniquely select red and/or orange")
    return tuple(sorted(bands))


def _retire_source_membership(updated, photo_id, owner, checksum, retired_anchors, retired_groups):
    record = updated["photos"].get(photo_id)
    if record and record["contentSha256"] != checksum:
        raise ValueError(f"{photo_id}: release catalogue content is stale")
    for person_id, person in updated["people"].items():
        if photo_id not in person["identityAnchors"]:
            continue
        if person["folder"] != owner:
            raise ValueError(f"{photo_id}: anchor belongs to another identity")
        person["identityAnchors"].remove(photo_id)
        retired_anchors.append({"photoId": photo_id, "personId": person_id})
    membership = (record or {}).get("membership", {})
    parent_id = membership.get("personId")
    if parent_id is not None and updated["people"][parent_id]["folder"] != owner:
        raise ValueError(f"{photo_id}: membership belongs to another identity")
    for group_id, group in updated.get("photoGroups", {}).items():
        if photo_id not in group["memberPhotoIds"] and photo_id not in group["referencePhotoIds"]:
            continue
        if membership.get("groupId") != group_id:
            raise ValueError(f"{photo_id}: conflicting group membership")
        group["memberPhotoIds"] = [pid for pid in group["memberPhotoIds"] if pid != photo_id]
        group["referencePhotoIds"] = [pid for pid in group["referencePhotoIds"] if pid != photo_id]
        retired_groups.append({"photoId": photo_id, "groupId": group_id})
    if record is None:
        record = {"contentSha256": checksum, "protected": False}
        updated["photos"][photo_id] = record
    record.pop("membership", None)


def retire_released_catalog(catalog, bindings, standard_names=None):
    """Prepare source membership retirement for an independently verified cohort.

    ``standard_names`` optionally maps photo IDs to inventory-verified standard
    filenames for sources whose descriptive filename does not encode the ID.
    """
    metadata.validate_catalog(catalog)
    standard_names = standard_names or {}
    updated = json.loads(json.dumps(catalog))
    seen, retired_anchors, retired_groups = set(), [], []
    for row in bindings:
        photo_id, source, checksum = row["photoId"], row["currentPath"], row["sha256"]
        path = pathlib.PurePosixPath(source)
        standard = standard_names.get(photo_id)
        if (photo_id in seen or not isinstance(source, str) or "\\" in source or ":" in source
                or path.is_absolute() or any(part in ("", ".", "..") for part in source.split("/"))
                or path.parts[0] not in {"Sisters", "Angels", "Models", "Prospects", "Potentials", "Various"}
                or len(path.parts) not in (3, 4) or path.parent.name not in ("gallery", "review")
                or (path.parts[0] == "Various") != (len(path.parts) == 3)
                or (metadata.photo_id_from_name(path.name) != photo_id
                    and (not isinstance(standard, str) or metadata.photo_id_from_name(standard) != photo_id))
                or not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-f]{64}", checksum)):
            raise ValueError(f"{photo_id}: invalid released source binding")
        seen.add(photo_id)
        _retire_source_membership(updated, photo_id, path.parent.parent.as_posix(), checksum,
                                  retired_anchors, retired_groups)
    metadata.validate_catalog(updated)
    return {"catalog": updated, "retiredAnchors": retired_anchors, "retiredGroups": retired_groups}


def red_release_hold_catalog(catalog, moves, snapshot_candidates, policy, *,
                             release_bands=("red",), include_unscored=False):
    """Prepare catalogue changes for checked red moves into the unassigned Review hold."""
    metadata.validate_catalog(catalog)
    selected_bands = _release_bands(release_bands)
    evidence = {row["photoId"]: row for row in snapshot_candidates}
    if len(evidence) != len(snapshot_candidates):
        raise ValueError("red hold snapshot has ambiguous photo IDs")
    updated = json.loads(json.dumps(catalog))
    seen, retired_anchors, retired_groups = set(), [], []
    for move in moves:
        photo_id = move["photoId"]
        row = evidence.get(photo_id)
        source = pathlib.PurePosixPath(move["source"])
        destination = pathlib.PurePosixPath(move["destination"])
        score_selected = (
            row is not None and (
                (row.get("score") is None and include_unscored)
                or (row.get("score") is not None and score_band(row["score"], policy) in selected_bands)
            )
        )
        if (row is None or photo_id in seen or not score_selected
                or source.is_absolute() or any(part in ("", ".", "..") for part in move["source"].split("/"))
                or "\\" in move["source"] or ":" in move["source"]
                or len(source.parts) != 4 or source.parts[0] not in
                {"Sisters", "Angels", "Models", "Prospects", "Potentials"}
                or row.get("currentPath") != move["source"] or row.get("nativeSha256") != move["sha256"]
                or source.parent.name != row.get("bucket")
                or source.parent.parent.as_posix() != row.get("owner")
                or metadata.photo_id_from_name(source.name) != photo_id
                or destination != pathlib.PurePosixPath("Various", "review", source.name)):
            raise ValueError(f"{photo_id}: unassigned hold differs from checked red evidence")
        seen.add(photo_id)
        _retire_source_membership(updated, photo_id, row["owner"], move["sha256"],
                                  retired_anchors, retired_groups)
    metadata.validate_catalog(updated)
    return {"catalog": updated, "retiredAnchors": retired_anchors, "retiredGroups": retired_groups}


def red_release_routed_catalog(catalog, moves, snapshot_candidates, policy, routing_plan):
    """Stage catalogue changes bound to every unblocked red routing decision."""
    version = routing_plan.get("referenceVersion")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9a-f]{64}", version):
        raise ValueError("red routing plan requires a reference version")
    move_ids = {move["photoId"] for move in moves}
    if (not moves or len({move["sha256"] for move in moves}) != len(moves)
            or routing_plan.get("planningOnly") is not True
            or routing_plan.get("candidateCount") != len(moves)
            or move_ids != {row["photoId"] for row in snapshot_candidates}
            or set(routing_plan.get("retiredReferenceIds", ())) != move_ids
            or set(routing_plan.get("retiredReferenceSHA256", ())) != {move["sha256"] for move in moves}):
        raise ValueError("red routing staging requires the complete retired snapshot candidate set")
    decisions = routing_plan.get("assignments", []) + routing_plan.get("held", [])
    by_id = {}
    for row in decisions:
        photo_id = row.get("photoId")
        if not photo_id or photo_id in by_id:
            raise ValueError("red routing plan has ambiguous candidate decisions")
        by_id[photo_id] = row
    if len(moves) != len(by_id) or move_ids != set(by_id):
        raise ValueError("red routing moves must conserve the complete decision set")
    normalized = []
    for move in moves:
        decision = by_id[move["photoId"]]
        source = pathlib.PurePosixPath(move["source"])
        if decision.get("preserveStaged") or decision.get("releaseBlocked"):
            raise ValueError(f'{move["photoId"]}: blocked decision cannot be staged')
        folder = decision.get("destination")
        review = decision.get("reviewDestination")
        if bool(folder) == bool(review):
            raise ValueError(f'{move["photoId"]}: decision requires exactly one destination')
        destination = f"{folder}/gallery" if folder else review
        parts = pathlib.PurePosixPath(destination).parts
        if not (
            destination == "Various/review"
            or (len(parts) == 3 and parts[0] in {"Sisters", "Angels", "Models", "Prospects", "Potentials"}
                and parts[1] not in ("", ".", "..") and parts[2] in ("gallery", "review")
                and "/".join(parts[:2]) != source.parent.parent.as_posix())
        ):
            raise ValueError(f'{move["photoId"]}: invalid red routing destination')
        if (decision.get("sourceFolder") != source.parent.parent.as_posix()
                or decision.get("sourceBucket", "").lower() != source.parent.name
                or decision.get("reason") != move.get("reason")
                or move["destination"] != f"{destination}/{source.name}"):
            raise ValueError(f'{move["photoId"]}: move differs from red routing decision')
        normalized.append({**move, "destination": f"Various/review/{source.name}"})
    result = red_release_hold_catalog(
        catalog, normalized, snapshot_candidates, policy,
        release_bands=routing_plan.get("releaseBands", ("red",)),
        include_unscored=routing_plan.get("includeUnscored", False),
    )
    updated = result["catalog"]
    people = {}
    for person_id, person in updated["people"].items():
        if person.get("mergedInto"):
            continue
        folder = person["folder"]
        if folder in people:
            raise ValueError(f"red routing destination has ambiguous catalogue identity: {folder}")
        people[folder] = person_id
    for move in moves:
        decision = by_id[move["photoId"]]
        destination = pathlib.PurePosixPath(move["destination"])
        if destination.parts[0] == "Various":
            if destination.parent.as_posix() != "Various/review":
                raise ValueError(f'{move["photoId"]}: invalid unassigned red destination')
            continue
        folder = destination.parent.parent.as_posix()
        person_id = people.get(folder)
        if person_id is None:
            raise ValueError(f'{move["photoId"]}: destination is not an existing catalogue identity')
        rejections.require_destination(catalog, move["photoId"], move["sha256"], person_id)
        old = catalog["photos"].get(move["photoId"], {}).get("membership", {})
        admission = decision.get("castAdmission")
        if (admission and admission["mode"] == "optimistic-gallery"
                and updated["photos"][move["photoId"]]["protected"]):
            raise ValueError(f'{move["photoId"]}: protected optimistic Gallery conflicts with metadata contract')
        tentative = destination.parent.name == "review" or bool(
            admission and admission["mode"] == "optimistic-gallery"
        )
        updated["photos"][move["photoId"]]["membership"] = {
            "personId": person_id, "groupId": None,
            "status": "tentative" if tentative else "supported",
            "coreUse": bool(not tentative and decision.get("referenceEligible")),
            "reason": decision["reason"], "referenceVersion": version,
            "assignmentDisposition": "provisional" if tentative else "supported",
            "sourcePersonIds": sorted(set(old.get("sourcePersonIds", ())) | (
                {old["personId"]} if old.get("personId") else set()
            )),
            **({"assignmentEvidence": {"castAdmission": admission}} if admission else {}),
        }
    metadata.validate_catalog(updated)
    return result


def _released_bindings(candidates, bindings):
    """Validate the caller-verified voting release cohort against planning inputs."""
    if not isinstance(bindings, list):
        raise ValueError("released bindings must be a list")
    by_id = {}
    for candidate in candidates:
        by_id.setdefault(candidate.get("photoId"), []).append(candidate)
    checked, paths = {}, set()
    for binding in bindings:
        if not isinstance(binding, dict) or set(binding) not in (
            {"photoId", "currentPath", "sha256"},
            {"photoId", "currentPath", "sha256", "trustedSourceFolder", "measurementSha256"},
        ):
            raise ValueError("invalid released candidate binding")
        photo_id, source, digest = binding["photoId"], binding["currentPath"], binding["sha256"]
        if (not isinstance(photo_id, str) or not photo_id or not isinstance(source, str)
                or not source or "\\" in source or ":" in source
                or any(part in ("", ".", "..") for part in source.split("/"))
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError("invalid released candidate binding")
        path = pathlib.PurePosixPath(source)
        matches = by_id.get(photo_id, [])
        standard = matches[0].get("releaseStandardName") if len(matches) == 1 else None
        trusted = "trustedSourceFolder" in binding
        if trusted:
            owner = binding["trustedSourceFolder"]
            measurement = binding["measurementSha256"]
            valid_path = (
                path.parts[0] == "Various" and (
                    len(path.parts) == 3 and seeded_folders.is_seed_name(path.parts[1])
                    or len(path.parts) == 4 and path.parts[2] in ("gallery", "review")
                    and seeded_folders.is_seed_name(path.parts[1])
                )
            )
            valid_owner = (
                isinstance(owner, str) and len(owner.split("/")) == 2
                and owner.split("/")[0] in {"Models", "Prospects", "Potentials"}
                and owner.split("/")[1] not in ("", ".", "..")
                and "\\" not in owner and ":" not in owner
            )
            if (not valid_path or not valid_owner or not isinstance(measurement, str)
                    or not re.fullmatch(r"[0-9a-f]{64}", measurement)
                    or len(matches) != 1 or matches[0].get("sourceFolder") != owner
                    or matches[0].get("measurementSha256") != measurement
                    or matches[0].get("trustedNamedSource") != source):
                raise ValueError(f"{photo_id}: invalid trusted named release binding")
        else:
            valid_path = (
                path.parts[0] in {"Sisters", "Angels", "Models", "Prospects", "Potentials", "Various"}
                and len(path.parts) in (3, 4)
                and (path.parts[0] == "Various") == (len(path.parts) == 3)
                and path.parent.name in ("gallery", "review")
            )
        if (path.is_absolute() or path.parts[0] not in
                {"Sisters", "Angels", "Models", "Prospects", "Potentials", "Various"}
                or not valid_path
                or (metadata.photo_id_from_name(path.name) != photo_id
                    and (not isinstance(standard, str) or metadata.photo_id_from_name(standard) != photo_id))
                or photo_id in checked or source.casefold() in paths):
            raise ValueError(f"{photo_id}: invalid or ambiguous released source binding")
        if (len(matches) != 1 or matches[0].get("sha256") != digest
                or (not trusted and matches[0].get("sourceFolder") != path.parent.parent.as_posix())
                or matches[0].get("sourceBucket") != "Pool"
                or matches[0].get("regroupReview") is not True
                or matches[0].get("rebaseCandidate") is not True):
            raise ValueError(f"{photo_id}: released binding differs from the intake candidate")
        checked[photo_id] = binding
        paths.add(source.casefold())
    return checked


def _rescore_released_holds(api, candidates, decisions, current, current_rows, retired_ids,
                            bindings, settings, policy, names_taken, locked, *, original_rows=None):
    """Individually assess guarded releases against independent final residuals."""
    guarded = [
        row for row in candidates
        if row["photoId"] in bindings and row.get("qualityEligible") is True
        and decisions[row["photoId"]].get("reason") ==
        "old lower core lost reference authority; hold instead of creating another fragment"
    ]
    if not guarded:
        return
    _validate_red_references(current, current_rows)
    retired_hashes = {
        row["sha256"] for inventory in (current_rows, original_rows or {})
        for rows in inventory.values() for row in rows
        if row["photoId"] in retired_ids
    }
    release_hashes = {binding["sha256"] for binding in bindings.values()}
    release_measurements = {
        binding["measurementSha256"] for binding in bindings.values() if "measurementSha256" in binding
    }
    # Never allow a released photo, identical content, or any departing reference
    # to be part of this final independent assessment.
    frozen, rows = refresh_references(
        current, current_rows, retire_ids=set(retired_ids) | set(bindings),
        retire_sha256=retired_hashes | release_hashes,
        retire_measurement_sha256=release_measurements,
    )
    counts_id, counts_hash = {}, {}
    for refs in rows.values():
        for ref in refs:
            counts_id[ref["photoId"]] = counts_id.get(ref["photoId"], 0) + 1
            counts_hash[ref["sha256"]] = counts_hash.get(ref["sha256"], 0) + 1
    if any(count != 1 for count in counts_id.values()) or any(count != 1 for count in counts_hash.values()):
        raise ValueError("released residual assessment has ambiguous reference IDs or content")
    for folder, refs in rows.items():
        if any(
            ref.get("qualityEligible") is not True or ref.get("rejectionMetadataStale")
            or folder in rejections.excluded_folders([ref], frozen)
            for ref in refs
        ):
            raise ValueError(f"{folder}: released residual assessment has ineligible reference evidence")
    independent_rows = {folder: protection._independent(refs, policy) for folder, refs in rows.items()}
    frozen, rows = refresh_references(frozen, independent_rows)
    ctx = context(frozen, rows, policy, locked=locked)
    ctx["deferGrouping"] = True
    ctx["redRelease"] = any(row.get("redRelease") and row.get("detachedOutlier") for row in guarded)
    for candidate in sorted(guarded, key=lambda row: row["photoId"]):
        excluded = rejections.excluded_folders([candidate], frozen)
        if candidate.get("detachedOutlier"):
            excluded.add(candidate["sourceFolder"])
        excluded.update(
            folder for folder in frozen if folder.split("/", 1)[0] in CAST
            and any(
                candidate["sourceFolder"] in pair and folder in pair and folder != candidate["sourceFolder"]
                for pair in policy["runtimeSettings"]["different"]
            )
        )
        vector = nz(np.asarray(candidate["vector"], dtype=float))
        comparisons = []
        for folder, core in frozen.items():
            if folder in excluded or core["side"] != candidate["side"]:
                continue
            comparisons.append({
                "folder": folder, "score": float(np.clip(vector @ core["vector"], -1., 1.)),
                "referencePhotoIds": [ref["photoId"] for ref in rows[folder]],
                "referenceSHA256": [ref["sha256"] for ref in rows[folder]],
            })
        comparisons.sort(key=lambda row: (-row["score"], row["folder"].casefold(), row["folder"]))
        report = api.plan_reconciliation(
            [candidate], frozen, assign=settings["assign"], margin=settings["margin"],
            cluster=policy["identityActions"]["identityClusterMinimumSimilarity"],
            minimum_cluster=settings["minCluster"], cast_merge=policy["identityActions"]["autoMergeMinimum"],
            names_taken=names_taken, name_factory=api.invent_name, policy=policy,
            admission_context=ctx,
        )
        result = report["assignments"] + report["held"]
        if (report.get("clusters") or len(result) != 1 or result[0].get("photoId") != candidate["photoId"]
                or result[0].get("sourceFolder") != candidate["sourceFolder"]
                or result[0].get("sourceBucket") != candidate["sourceBucket"]
                or result[0].get("destinationType") == "provisional"
                or (result[0].get("destination") and result[0].get("reviewDestination"))):
            raise ValueError(f'{candidate["photoId"]}: residual assessment did not conserve its candidate')
        proposed = result[0]
        destination = proposed.get("destination")
        review = proposed.get("reviewDestination")
        target = destination
        if review:
            parts = review.rsplit("/", 1)
            if len(parts) != 2 or parts[1] != "review":
                raise ValueError(f'{candidate["photoId"]}: invalid residual Review destination')
            target = parts[0]
        if target and (
            target not in frozen or target in excluded
            or frozen[target]["side"] != candidate["side"]
            or (destination and proposed.get("destinationType") != "existing")
        ):
            raise ValueError(f'{candidate["photoId"]}: invalid residual identity destination')
        mode = proposed.get("castAdmission", {}).get("mode")
        accepted = bool(proposed.get("destination") or proposed.get("reviewDestination"))
        if mode in ("optimistic-gallery", "ambiguous-review"):
            accepted = False
        accepted = accepted and not proposed.get("preserveStaged")
        evidence = {
            "binding": dict(bindings[candidate["photoId"]]),
            "referenceVersion": ctx["referenceVersion"], "comparisons": comparisons,
            "excludedReferenceIds": sorted(set(retired_ids) | set(bindings)),
            "excludedReferenceSHA256": sorted(retired_hashes | release_hashes),
            "assessmentReason": proposed.get("reason"), "castMode": mode,
            "outcome": "placement" if accepted else "held",
        }
        if accepted:
            decisions[candidate["photoId"]] = {
                **proposed, "normalAdmission": True, "referenceEligible": False,
                "referenceVersion": ctx["referenceVersion"], "residualScoring": evidence,
            }
        else:
            decisions[candidate["photoId"]]["residualScoring"] = evidence
            best = (
                f'{comparisons[0]["folder"]} {comparisons[0]["score"]:.8f}'
                if comparisons else "no eligible reference"
            )
            decisions[candidate["photoId"]]["reason"] += (
                f'; residual assessment did not yield an unambiguous placement; highest residual: {best}; '
                f'reference version: {ctx["referenceVersion"]}'
            )
            decisions[candidate["photoId"]] = unresolved_release_review(
                decisions[candidate["photoId"]], comparisons, locked=locked, policy=policy,
            )


def unresolved_release_review(decision, comparisons, *, locked=False, policy=None):
    """Send an unresolved released photo to its highest-scoring rival's Review, else Various Review.

    Review is not identity membership and grants no reference vote. ``comparisons``
    must already exclude rejected, cast-separated and retired evidence.
    """
    from .policy import default_policy, lower_photo_route

    policy = policy or default_policy()
    rivals = [
        row for row in comparisons
        if not (locked and row["folder"].split("/", 1)[0] in CAST)
        and (
            lower_photo_route(policy, row["folder"].split("/", 1)[0]) is None
            or row["score"] >= lower_photo_route(policy, row["folder"].split("/", 1)[0])["minimum"]
        )
    ]
    target = f'{rivals[0]["folder"]}/review' if rivals else "Various/review"
    return {
        **decision, "destination": None, "reviewDestination": target, "preserveStaged": False,
        "referenceEligible": False, "unresolvedReleaseReview": {
            "target": target, "basis": "highest-scoring rival" if rivals else "no eligible rival score",
            "score": rivals[0]["score"] if rivals else None,
        },
        "reason": decision.get("reason", "") + (
            f"; unresolved release sent to highest-scoring rival Review ({target})" if rivals
            else "; unresolved release held in Various Review (no eligible rival score)"
        ),
    }


def two_round_plan(api, candidates, cores, references, settings, policy, names_taken, *,
                   locked=False, released_bindings=None, named_folders=(), allow_reference_growth=True,
                   collect_unformed_groups=False, lower_category_routing=True, single_pass=False):
    """Resolve members first; optionally rescore caller-verified released guard holds.

    The caller must verify each binding's source bytes and supply only voting
    candidates. The optional final assessment never recruits or forms identities.
    Fixed-reference diagnostics can disable recruitment into existing cores.
    ``single_pass`` places every candidate once against the frozen snapshot:
    departures do not reduce cores mid-pass and no second round re-places holds.
    """
    if type(single_pass) is not bool:
        raise ValueError("single-pass admission must be explicit")
    release = _released_bindings(candidates, released_bindings) if released_bindings is not None else {}
    detached = {
        row["photoId"] for row in candidates if row.get("redRelease") and row.get("detachedOutlier")
    }
    if detached - set(release):
        raise ValueError("detached release candidates require bound source evidence")
    if type(lower_category_routing) is not bool:
        raise ValueError("lower-category photo routing must be explicit")
    initial = {folder: dict(core) for folder, core in cores.items()}
    original_rows = {folder: list(rows) for folder, rows in references.items()}
    current, current_rows = initial, original_rows
    by_id = {row["photoId"]: row for row in candidates}
    decisions, clusters, histories, unformed_groups = {}, [], [], []
    snapshots = {}

    def route(rows, frozen, ctx):
        return api.plan_reconciliation(
            rows, frozen, assign=settings["assign"], margin=settings["margin"],
            cluster=policy["identityActions"]["identityClusterMinimumSimilarity"],
            minimum_cluster=settings["minCluster"], cast_merge=policy["identityActions"]["autoMergeMinimum"],
            names_taken=names_taken, name_factory=api.invent_name, policy=policy,
            admission_context=ctx,
        )

    def owner(row):
        return row.get("destination") or (
            row["reviewDestination"].rsplit("/", 1)[0] if row.get("reviewDestination") else None
        )

    def leaving(rows):
        return {
            row["photoId"] for row in rows
            if owner(row) and (
                owner(row) != row["sourceFolder"] or row.get("reviewDestination")
            )
        }

    def pool_candidate(row):
        return row["sourceFolder"] == "Various" or row.get("regroupReview")

    pending = list(candidates)
    final_round = 1 if single_pass else 2
    for round_index in (1, 2):
        ctx = context(
            current, current_rows, policy, locked=locked,
            lower_category_routing=lower_category_routing,
        )
        ctx["namedFolders"] = set(named_folders)
        ctx["redRelease"] = bool(detached)
        ctx["deferGrouping"] = round_index < final_round
        ctx["collectUnformedGroups"] = collect_unformed_groups
        snapshots[str(round_index)] = {
            "referenceVersion": ctx["referenceVersion"],
            "photoIds": {folder: list(core["corePhotoIds"]) for folder, core in sorted(current.items())},
        }
        round_rows, retired_ids, retired_folders, recomputed_folders = [], set(), set(), set()
        existing = [row for row in pending if not pool_candidate(row)]
        arrivals = [row for row in pending if pool_candidate(row)]
        deferred = []
        for batch in (existing, arrivals):
            report = route(batch, current, {**ctx, "castOnly": True})
            terminal = report["assignments"] + [row for row in report["held"] if not row.get("lowerDeferred")]
            deferred.extend(by_id[row["photoId"]] for row in report["held"] if row.get("lowerDeferred"))
            round_rows.extend(terminal)
            retired_ids.update(leaving(terminal))
        for batch in (
            [row for row in deferred if not pool_candidate(row)],
            [row for row in deferred if pool_candidate(row)],
        ):
            # IU13: a departing member's identity is recomputed from its remaining
            # members; only an identity left with no members loses its core.
            affected = set() if single_pass else {
                folder for folder, core in current.items()
                if folder.split("/", 1)[0] not in CAST and retired_ids.intersection(core["corePhotoIds"])
            }
            recomputed, recomputed_rows = refresh_references(
                {folder: current[folder] for folder in affected},
                {folder: current_rows.get(folder, []) for folder in affected},
                retire_ids=retired_ids,
            )
            retired_folders.update(affected - set(recomputed))
            recomputed_folders.update(recomputed)
            retained = {
                folder: recomputed.get(folder, core) for folder, core in current.items()
                if folder not in retired_folders
            }
            retained_rows = {
                folder: recomputed_rows.get(folder, current_rows.get(folder, [])) for folder in retained
            }
            eligible = []
            for candidate in batch:
                # Bound releases never vote mid-run: a recomputed former home still
                # sends them to the final residual assessment, as before IU13.
                held_folders = retired_folders | (affected if candidate["photoId"] in release else set())
                retired_score = max((
                    float(candidate["vector"] @ current[folder]["vector"]) for folder in held_folders
                ), default=-1.)
                retained_score = max((
                    float(candidate["vector"] @ core["vector"]) for folder, core in retained.items()
                    if folder.split("/", 1)[0] not in CAST and folder not in held_folders
                ), default=-1.)
                if retired_score >= max(retained_score, policy["photoRouting"]["reviewMinimum"]):
                    round_rows.append({
                        "photoId": candidate["photoId"], "sourceFolder": candidate["sourceFolder"],
                        "sourceBucket": candidate["sourceBucket"], "preserveStaged": True,
                        "reason": "old lower core lost reference authority; hold instead of creating another fragment",
                    })
                else:
                    eligible.append(candidate)
            report = route(eligible, retained, {**ctx, "skipCast": True, "references": retained_rows})
            rows = report["assignments"] + report["held"]
            round_rows.extend(rows)
            retired_ids.update(leaving(rows))
            clusters.extend(report.get("clusters", []))
            unformed_groups.extend(report.get("unformedDiagnosticGroups", []))
        for row in round_rows:
            row["normalAdmission"] = True
            row.setdefault("referenceVersion", ctx["referenceVersion"])
            if row.get("destinationType") == "provisional":
                row["referenceEligible"] = any(
                    row["photoId"] in group["corePhotoIds"]
                    for group in clusters if group["destination"] == row.get("destination")
                )
            decisions[row["photoId"]] = row
        histories.append({
            "round": round_index, "candidateCount": len(pending),
            "existingFirst": True, "retiredReferenceIds": sorted(retired_ids),
            "retiredLowerCores": sorted(retired_folders),
            "recomputedCores": sorted(recomputed_folders - retired_folders),
        })
        next_rows = {
            folder: [row for row in rows if row["photoId"] not in retired_ids]
            for folder, rows in current_rows.items()
        }
        for decision in sorted(round_rows, key=lambda row: row["photoId"]):
            target = decision.get("destination")
            if not target or target not in current or decision.get("castAdmission", {}).get("mode") == "optimistic-gallery":
                continue
            if not allow_reference_growth:
                decision["referenceEligible"] = False
                continue
            if "trustedSourceHashes" in current[target]:
                decision["referenceEligible"] = False
                continue
            candidate = by_id[decision["photoId"]]
            if candidate["sourceFolder"] == target or not candidate.get("qualityEligible"):
                continue
            if not reference_quality(candidate):
                # Match-only (dominant-face) admissions never become reference votes.
                decision["referenceEligible"] = False
                continue
            rules = policy["categoryPolicies"][target.split("/", 1)[0]]
            prior = [
                row for row in ctx["independent"].get(target, [])
                if row["photoId"] != candidate["photoId"] and row["sha256"] != candidate["sha256"]
                and float(candidate["vector"] @ row["vector"]) >= rules["identityCoreMinimumSimilarity"]
            ]
            minimum = policy["castAdmission"]["minimumIndependentReferences"] if target.split("/", 1)[0] in CAST else 1
            present = next_rows.setdefault(target, [])
            independent = (
                len(prior) >= minimum and all(
                    row["sha256"] != candidate["sha256"]
                    and float(candidate["vector"] @ row["vector"]) <= policy["identityActions"]["independentEvidenceMaximumSimilarity"]
                    for row in present
                )
            )
            decision["referenceEligible"] = independent
            if independent:
                present.append({
                    "photoId": candidate["photoId"], "sha256": candidate["sha256"],
                    "vector": candidate["vector"], "qualityEligible": True,
                })
        if round_index == final_round:
            if release:
                _rescore_released_holds(
                    api, candidates, decisions, current, current_rows,
                    {photo_id for history in histories for photo_id in history["retiredReferenceIds"]},
                    release, settings, policy, names_taken, locked, original_rows=original_rows,
                )
            break
        current, current_rows = refresh_references(initial, next_rows)
        pending = [
            by_id[photo_id] for photo_id, row in decisions.items()
            if not row.get("destination")
        ]
    assignments = [row for row in decisions.values() if row.get("destination")]
    held = [row for row in decisions.values() if not row.get("destination")]
    result = {
        "assignments": sorted(assignments, key=lambda row: row["photoId"]),
        "held": sorted(held, key=lambda row: row["photoId"]), "clusters": clusters,
        "candidateCount": len(candidates), "assignedCount": len(assignments), "heldCount": len(held),
        "matchingRounds": histories, "referenceSnapshots": snapshots,
        "referenceRefreshCount": 0 if single_pass else 1, "singlePass": single_pass,
        "passCapReached": any(
            row.get("reviewDestination") or row.get("preserveStaged")
            for row in held
        ) or any(row.get("castAdmission", {}).get("mode") == "optimistic-gallery" for row in assignments),
    }
    if collect_unformed_groups:
        result["unformedDiagnosticGroups"] = unformed_groups
    return result


def validate_move(move, policy):
    """Recheck publication semantics against the bound final-round evidence."""
    data = move["castAdmission"]
    parts = move["destination"].split("/")
    if "/".join(parts[:-2]) != data["winner"] or parts[0] not in CAST:
        raise ValueError("cast admission evidence does not own its destination")
    rules = policy["categoryPolicies"][parts[0]]
    gallery = parts[-2] == "gallery"
    if gallery:
        floor = rules.get("galleryAdmissionMinimumSimilarity", rules["photoRouteMinimum"])
        if data["score"] < floor or len(set(move.get("supportPhotoIds", ()))) < policy["castAdmission"]["minimumIndependentReferences"]:
            raise ValueError("cast Gallery lacks bound score or independent support")
        blockers = [
            row["folder"] for row in data["alternatives"]
            if data["score"] - row["score"] < rules["photoRouteMargin"]
        ]
        if data["mode"] == "optimistic-gallery":
            approved = {frozenset(pair) for pair in policy["castAdmission"]["approvedClosePairs"]}
            if not blockers or any(frozenset((data["winner"], rival)) not in approved for rival in blockers):
                raise ValueError("optimistic Gallery has an unapproved blocking rival")
            if move.get("referenceEligible"):
                raise ValueError("optimistic Gallery cannot grant reference authority")
        elif data["mode"] != "supported-gallery" or blockers:
            raise ValueError("cast Gallery retains an unresolved distinct-identity rival")
    elif (
        parts[-2] != "review" or data["mode"] not in ("ambiguous-review", "named-review")
        or data["score"] < policy["castAdmission"]["reviewMinimum"]
        or move.get("referenceEligible")
    ):
        raise ValueError("invalid provisional cast Review disposition")


SETTLE_IDENTITY_CATEGORIES = frozenset(("Sisters", "Angels", "Models", "Prospects", "Potentials"))
SETTLE_RELEASE_BANDS = ("red", "orange")


def settle_location(entry, decision):
    """Planned (folder, bucket) for one settle entry, mirroring ``maintenance.proposed_moves``."""
    if decision is None:
        return entry["sourceLocation"]
    if decision.get("destination"):
        return decision["destination"], "gallery"
    if decision.get("reviewDestination"):
        folder, bucket = decision["reviewDestination"].rsplit("/", 1)
        return folder, bucket
    if decision.get("preserveStaged"):
        return entry["sourceLocation"]
    if decision.get("clusterId") and decision.get("sourceBucket") != "Review":
        return "Various", "review"
    return entry["sourceLocation"]


def _settle_members(entries, decisions):
    members = {}
    for entry in entries:
        folder, bucket = settle_location(entry, decisions.get(entry["photoId"]))
        if bucket == "gallery" and folder.split("/", 1)[0] in SETTLE_IDENTITY_CATEGORIES:
            members.setdefault(folder, []).append(entry)
    return members


def _settle_voters(members, decisions, released=(), *, identity_meta=None):
    """One reference vote per content among single-face, voting, non-optimistic members."""
    voters = {}
    for folder, rows in sorted(members.items()):
        trusted = (identity_meta or {}).get(folder, {}).get("trustedSourceHashes")
        measurements = (identity_meta or {}).get(folder, {}).get("trustedMeasurementHashes")
        allowed_voters = (identity_meta or {}).get(folder, {}).get("trustedVotingPhotoIds")
        seen = {}
        seen_measurements = set()
        for entry in sorted(rows, key=lambda row: row["photoId"]):
            decision = decisions.get(entry["photoId"]) or {}
            if trusted is not None:
                if entry["photoId"] not in trusted:
                    continue
                if trusted[entry["photoId"]] != entry["sha256"]:
                    raise ValueError(f'{folder}: trusted source {entry["photoId"]} changed during settle')
                if measurements is not None and (
                    measurements.get(entry["photoId"]) != entry.get("measurementSha256")
                ):
                    raise ValueError(f'{folder}: trusted measurement {entry["photoId"]} changed during settle')
            if (not entry["voter"] or entry["photoId"] in released
                    or allowed_voters is not None and entry["photoId"] not in allowed_voters
                    or (decision.get("castAdmission") or {}).get("mode") == "optimistic-gallery"
                    or entry["sha256"] in seen
                    or measurements is not None and entry["measurementSha256"] in seen_measurements):
                continue
            seen[entry["sha256"]] = entry
            if measurements is not None:
                seen_measurements.add(entry["measurementSha256"])
        voters[folder] = list(seen.values())
    return voters


def _settle_scores(members, voters, policy):
    """Leave-one-out own score: each member against its identity's other voters (content excluded)."""
    scores = {}
    for folder, rows in sorted(members.items()):
        for entry in rows:
            score = band = None
            if entry["scorable"] and entry["vector"] is not None:
                others = [
                    row["vector"] for row in voters.get(folder, [])
                    if row["photoId"] != entry["photoId"] and row["sha256"] != entry["sha256"]
                    and (not entry.get("measurementSha256")
                         or row.get("measurementSha256") != entry["measurementSha256"])
                ]
                if others:
                    center = nz(np.sum(others, axis=0))
                    if np.linalg.norm(center):
                        score = float(np.clip(entry["vector"] @ center, -1., 1.))
                        band = score_band(score, policy)
            scores[entry["photoId"]] = {"identity": folder, "score": score, "band": band}
    return scores


def _settle_cores(voters, identity_meta):
    cores, refs = {}, {}
    for folder, rows in sorted(voters.items()):
        if not rows:
            continue
        vector = nz(np.mean([row["vector"] for row in rows], axis=0))
        if not np.linalg.norm(vector):
            continue
        meta = identity_meta.get(folder) or {
            "side": "Prospects", "category": folder.split("/", 1)[0],
            "personIds": [], "identityProtected": False,
        }
        cores[folder] = {**meta, "vector": vector, "corePhotoIds": [row["photoId"] for row in rows]}
        refs[folder] = [
            {"photoId": row["photoId"], "sha256": row["sha256"], "vector": row["vector"],
             "qualityEligible": True,
             **({"measurementSha256": row["measurementSha256"]}
                if "measurementSha256" in row else {}),
             **{key: row["candidateState"][key] for key in ("rejectedPersonIds", "rejectionMetadataStale")
                if key in row.get("candidateState", {})}}
            for row in rows
        ]
    return cores, refs


def _settle_rivals(entry, cores, policy, *, locked, exclude=()):
    blocked = set(rejections.excluded_folders([entry.get("candidateState", {})], cores)) | set(exclude)
    for pair in policy["runtimeSettings"]["different"]:
        if entry["sourceFolder"] in pair:
            blocked.update(folder for folder in pair if folder != entry["sourceFolder"])
    if locked:
        blocked.update(folder for folder in cores if folder.split("/", 1)[0] in CAST)
    return sorted(
        ({"folder": folder, "score": float(np.clip(entry["vector"] @ core["vector"], -1., 1.))}
         for folder, core in cores.items() if folder not in blocked and core.get("side") == "Prospects"),
        key=lambda row: (-row["score"], row["folder"].casefold(), row["folder"]),
    )


def settle_passes(entries, decisions, clusters, identity_meta, policy, *, locked=False, max_passes=1, clock=None):
    """Nonmoving audit of planned Gallery members; settlement no longer moves photos.

    ``entries`` are every measured planned photo: ``photoId``, ``sha256``,
    centered ``vector``, ``sourceFolder``, ``sourceLocation`` (folder, bucket
    when no decision moves it), ``voter`` (single-face voting content),
    ``scorable`` (match quality), ``exemptReason``, ``stayExemptReason`` and
    ``seedOf`` (cast seed identity), with optional ``candidateState`` and
    ``candidate`` evidence. ``decisions`` maps photo ID to its planned decision.
    One pass (``max_passes`` 0 disables it) rescores every planned Gallery
    member leave-one-out against its identity's other voters (one vote per
    content; match-only, non-voters, optimistic and Review placements never
    vote) and flags red/orange members with their best rival. Decisions and
    clusters are never changed: the user corrects sources and reruns. Provisional
    groups below the minimum usable size are reported. Deterministic; no I/O.
    """
    import time

    clock = clock or time.perf_counter
    by_id = {entry["photoId"]: entry for entry in entries}
    if len(by_id) != len(entries):
        raise ValueError("settle entries have ambiguous photo IDs")
    entries = [by_id[photo_id] for photo_id in sorted(by_id)]
    core_photo_ids = set()

    def exempt(entry, folder):
        photo_id = entry["photoId"]
        candidate = entry.get("candidate") or {}
        decision = decisions.get(photo_id) or {}
        if photo_id in core_photo_ids:
            return "core reference member; audit flag only"
        if (identity_meta.get(folder, {}).get("identityProtected")
                or candidate.get("identityProtected") or decision.get("identityProtected")):
            return "protected identity retained"
        if candidate.get("protected") or decision.get("protected"):
            return "protected photo retained"
        if entry.get("seedOf") == folder:
            return "cast seed member (exempt)"
        if entry.get("exemptReason"):
            return entry["exemptReason"]
        if (entry.get("stayExemptReason")
                and settle_location(entry, decisions.get(entry["photoId"])) == entry["sourceLocation"]):
            return entry["stayExemptReason"]
        return None

    members = _settle_members(entries, decisions)
    voters = _settle_voters(members, decisions, identity_meta=identity_meta)
    scores = _settle_scores(members, voters, policy)
    core_photo_ids.update(row["photoId"] for voter_rows in voters.values() for row in voter_rows)
    core_photo_ids.update(photo_id for cluster in clusters for photo_id in cluster.get("corePhotoIds", ()))
    core_photo_ids.update(photo_id for photo_id, decision in decisions.items() if decision.get("referenceEligible"))
    minimum_identity_by_category = {
        rule["category"]: rule["minimumUsablePhotos"] for rule in policy["categoryAssignmentRules"]
    }
    provisional = {cluster["destination"] for cluster in clusters if cluster.get("destination")}
    passes, timings = [], []
    if max_passes:
        started = clock()
        flagged = sorted(pid for pid, row in scores.items() if row["band"] in SETTLE_RELEASE_BANDS)
        passes.append({
            "pass": 1, "memberCount": len(scores),
            "scoredCount": sum(row["score"] is not None for row in scores.values()),
            "flaggedCount": len(flagged), "releasedCount": 0, "released": [],
            "newIdentities": [], "singlePhotoReductions": [],
            "retainedUnderMinimum": [
                {"identity": folder, "photoIds": sorted(entry["photoId"] for entry in rows),
                 "minimumUsablePhotos": minimum_identity_by_category[folder.split("/", 1)[0]]}
                for folder, rows in sorted(members.items())
                if folder in provisional and folder.split("/", 1)[0] in minimum_identity_by_category
                and len(rows) < minimum_identity_by_category[folder.split("/", 1)[0]]
            ],
            "movedCount": 0, "movedPhotoIds": [], "remainingFlaggedCount": len(flagged),
        })
        timings.append(clock() - started)
    final_cores, _final_refs = _settle_cores(voters, identity_meta)
    did_not_settle = []
    for pid, row in sorted(scores.items()):
        if row["band"] not in SETTLE_RELEASE_BANDS:
            continue
        entry = by_id[pid]
        reason = exempt(entry, row["identity"]) or (
            "score unavailable; retained for audit" if row["score"] is None
            else "nonmoving audit; correct the source and rerun if this is the wrong identity"
        )
        rivals = (_settle_rivals(entry, final_cores, policy, locked=locked, exclude={row["identity"]})
                  if entry["vector"] is not None else [])
        best_rival = rivals[0] if rivals else None
        did_not_settle.append({
            "photoId": pid, "identity": row["identity"], "score": row["score"], "band": row["band"],
            "reason": reason, "releasedInPasses": [],
            "bestRival": best_rival["folder"] if best_rival else None,
            "bestRivalScore": best_rival["score"] if best_rival else None,
            "rivalLead": (
                best_rival["score"] - row["score"]
                if best_rival and row["score"] is not None else None
            ),
        })
    return {
        "maximumPasses": max_passes, "passCount": len(passes), "converged": True,
        "passes": passes, "didNotSettle": did_not_settle, "releasedPhotoIds": [],
        "finalScores": {pid: dict(row) for pid, row in sorted(scores.items())},
    }, timings
