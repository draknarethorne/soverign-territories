"""Requalify previously asserted voters against the current independent cores."""
import pathlib

import numpy as np

from .scoring import nz, trusted_orange_rival_safe


def restore(space, catalog, cores, policy, *, photo_id_fn, content_sha256_fn, workflow_ids,
            measurement_sha256_fn=None, strict_folders=(), ambiguous_ids=(), diagnostics=None):
    """Conservatively recheck bound non-cast voters without altering catalogue membership."""
    def note(message):
        if diagnostics is not None:
            diagnostics.append(message)

    if workflow_ids is None or policy is None:
        note("trusted voter requalification skipped: workflow or policy evidence unavailable")
        return []
    if not any((record.get("membership") or {}).get("assignmentEvidence", {}).get("trustedSourceVote")
               for record in catalog.get("photos", {}).values()):
        return []
    identities = {"Sisters", "Angels", "Models", "Prospects", "Potentials"}
    unavailable = sorted(folder for folder in space.by_key
                         if folder.split("/", 1)[0] in identities and folder not in cores)
    if unavailable:
        note("trusted voter requalification skipped: reference cores unavailable: " + ", ".join(unavailable))
        return []
    active_cores = {folder: core for folder, core in cores.items() if folder.split("/", 1)[0] in identities}
    photos = {photo_id_fn(photo.name): photo for photo in space.photos
              if photo_id_fn(photo.name) not in ambiguous_ids}
    checksums = {}

    def checksum(photo):
        if photo.path not in checksums:
            checksums[photo.path] = (measurement_sha256_fn or content_sha256_fn)(photo.path)
        return checksums[photo.path]

    def quality(photo):
        return (photo.usable(space.st["minFace"]) and photo.faces == 1
                and getattr(photo, "f2", 0.) <= space.st["multiFace"]
                and photo.vec is not None and np.isfinite(photo.vec).all()
                and np.isclose(np.linalg.norm(photo.vec), 1.))

    members = {}
    for folder, core in active_cores.items():
        ids = core["corePhotoIds"]
        if any(photo_id not in photos or not quality(photos[photo_id]) for photo_id in ids):
            note(f"{folder}: trusted voter requalification skipped: existing reference voter missing or ineligible")
            return []
        members[folder] = [photos[photo_id] for photo_id in ids]
    original_hashes = {checksum(photo) for rows in members.values() for photo in rows}
    candidates = []
    for folder, rows in sorted(space.by_key.items()):
        if (folder not in active_cores or folder in strict_folders
                or folder.split("/", 1)[0] not in ("Models", "Prospects", "Potentials")
                or cores[folder].get("identityProtected")):
            continue
        current = set(cores[folder]["corePhotoIds"])
        for photo in rows:
            photo_id = photo_id_fn(photo.name)
            record = catalog.get("photos", {}).get(photo_id, {})
            membership = record.get("membership") or {}
            vote = (membership.get("assignmentEvidence") or {}).get("trustedSourceVote")
            if photo_id in current or not vote:
                continue
            reason = None
            if photo_id in ambiguous_ids:
                reason = "ambiguous photo ID"
            elif photo_id in workflow_ids:
                reason = "workflow selected"
            elif pathlib.Path(photo.path).parent.name != "gallery":
                reason = "not in Gallery"
            elif record.get("protected"):
                reason = "photo protected"
            elif record.get("rejectedPersonIds"):
                reason = "rejection history"
            elif membership.get("status") != "supported" or membership.get("coreUse") is not True:
                reason = "membership is not a supported voter"
            elif membership.get("personId") not in cores[folder].get("personIds", ()):
                reason = "membership owner differs"
            elif not quality(photo):
                reason = "ineligible face quality or measurement"
            if reason:
                note(f"{folder}: trusted voter {photo_id} not requalified: {reason}")
                continue
            digest = checksum(photo)
            if record.get("contentSha256") != content_sha256_fn(photo.path):
                reason = "native content binding changed"
            elif vote.get("measurementSha256") != digest:
                reason = "measurement binding changed"
            elif vote.get("referenceVersion") != membership.get("referenceVersion"):
                reason = "reference binding changed"
            elif digest in original_hashes:
                reason = "measurement already votes"
            if reason:
                note(f"{folder}: trusted voter {photo_id} not requalified: {reason}")
                continue
            candidates.append((folder, photo_id, photo, digest))
    digest_counts = {}
    for _, _, _, digest in candidates:
        digest_counts[digest] = digest_counts.get(digest, 0) + 1

    def comparison(photo, rows):
        independent = [other.vec for other in rows
                       if photo_id_fn(other.name) != photo_id_fn(photo.name)
                       and checksum(other) != checksum(photo)]
        if not independent:
            return None
        vector = nz(np.sum(independent, axis=0))
        if not np.linalg.norm(vector):
            return None
        return float(np.clip(photo.vec @ vector, -1., 1.))

    def margin(folder):
        return max(policy["categoryPolicies"][folder.split("/", 1)[0]]["photoRouteMargin"],
                   policy["photoRouting"]["minimumMargin"], policy["photoRouting"]["minimumOwnCoreLead"])

    def bound_trusted_member(photo, folder):
        photo_id = photo_id_fn(photo.name)
        record = catalog.get("photos", {}).get(photo_id, {})
        membership = record.get("membership") or {}
        vote = (membership.get("assignmentEvidence") or {}).get("trustedSourceVote") or {}
        source_hash = vote.get("sourceSha256")
        return (
            photo_id not in ambiguous_ids and photo_id not in workflow_ids
            and pathlib.Path(photo.path).parent.name == "gallery"
            and not record.get("protected") and not record.get("rejectedPersonIds")
            and membership.get("status") == "supported" and membership.get("coreUse") is True
            and membership.get("personId") in cores[folder].get("personIds", ())
            and isinstance(source_hash, str) and len(source_hash) == 64
            and all(char in "0123456789abcdef" for char in source_hash)
            and record.get("contentSha256") == content_sha256_fn(photo.path)
            and vote.get("measurementSha256") == checksum(photo)
            and vote.get("referenceVersion") == membership.get("referenceVersion")
            and bool(vote.get("referenceVersion"))
        )

    restored = []
    for folder, photo_id, photo, digest in sorted(candidates, key=lambda row: (row[0], row[1])):
        if digest_counts[digest] != 1:
            note(f"{folder}: trusted voter {photo_id} not requalified: measurement shared by candidates")
            continue
        if digest in original_hashes:
            note(f"{folder}: trusted voter {photo_id} not requalified: measurement already votes")
            continue
        trial_rows = members[folder] + [photo]
        vector = nz(np.sum([item.vec for item in trial_rows], axis=0))
        if not np.linalg.norm(vector):
            note(f"{folder}: trusted voter {photo_id} not requalified: trial core has no direction")
            continue
        reason = None
        for item in trial_rows:
            own = comparison(item, trial_rows)
            item_id = photo_id_fn(item.name)
            if own is None:
                reason = f"trial voter {item_id} lacks independent home support"
                break
            floor = policy["scoreBands"]["orange"]["minimum"]
            if own < floor:
                reason = f"trial voter {item_id} scores {own:.3f} below orange floor {floor:.3f}"
                break
            for other, core in active_cores.items():
                if other == folder:
                    continue
                rival = float(item.vec @ core["vector"])
                required = margin(folder)
                acceptable = (
                    trusted_orange_rival_safe(
                        own, rival, floor, policy["scoreBands"]["yellow"]["minimum"], required,
                    ) if bound_trusted_member(item, folder) else own >= rival + required
                )
                if not acceptable:
                    reason = (f"trial voter {item_id} home {own:.3f}, rival {other} {rival:.3f}; "
                              f"required lead {required:.3f}")
                    break
            if reason:
                break
        if reason:
            note(f"{folder}: trusted voter {photo_id} not requalified: {reason}")
            continue
        for other, rows in members.items():
            if other == folder:
                continue
            for item in rows:
                own = comparison(item, rows)
                previous = float(item.vec @ cores[folder]["vector"])
                proposed = float(item.vec @ vector)
                if own is None:
                    if proposed > previous + 1e-12:
                        reason = f"would increase rival {other} voter {photo_id_fn(item.name)} pressure without independent support"
                        break
                    continue
                required = margin(other)
                if (own < proposed + required
                        and (own >= previous + required or proposed > previous + 1e-12)):
                    reason = (f"would weaken rival {other} voter {photo_id_fn(item.name)}; "
                              f"own {own:.3f}, old rival {previous:.3f}, new rival {proposed:.3f}, "
                              f"required lead {required:.3f}")
                    break
            if reason:
                break
        if reason:
            note(f"{folder}: trusted voter {photo_id} not requalified: {reason}")
            continue
        members[folder] = trial_rows
        original_hashes.add(digest)
        cores[folder]["vector"] = vector
        cores[folder]["corePhotoIds"].append(photo_id)
        for item in space.by_key[folder]:
            item_id = photo_id_fn(item.name)
            if item_id in cores[folder]["corePhotoIds"]:
                score = comparison(item, trial_rows)
            elif item.vec is not None:
                score = float(np.clip(item.vec @ vector, -1., 1.))
            else:
                score = None
            cores[folder]["photoScores"][item.name] = score
        rival_scores = [float(photo.vec @ core["vector"]) for other, core in active_cores.items() if other != folder]
        restored.append({
            "folder": folder, "photoId": photo_id, "ownScore": comparison(photo, trial_rows),
            "bestRivalScore": max(rival_scores) if rival_scores else None, "requiredMargin": margin(folder),
        })
    return restored
