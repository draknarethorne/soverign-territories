#!/usr/bin/env python3
"""A picture gallery of everyone in the photo library, with up to nine photos per person.

  python tools/art/people_gallery.py                 write <work>\\_reports\\library\\people_gallery.html and .md; full Angel candidate rankings go under comparisons\\pairings
  Artists have a separate read-only browser: bin\\artists-gallery.cmd.
  python tools/art/people_gallery.py --out DIR       write somewhere else

Which photo stands for a person:
  Angels and Sisters  the photo you chose for her in workspaces.json (marked "chosen"); when there is none, the best guess below.
  Everyone else       the photo with the most promise as a Prime start. Its score is a photo-suitability heuristic, not an identity match:
                        0.35 how typical it is of her (the face against the centre of her other photos; a lone photo gets 0.5)
                        0.20 how large the face is (the face's size, up to 300 px)
                        0.25 a likely full-length framing (face height is at most 14% of the clean photo; a heuristic)
                        0.15 how sharp it is, against her sharpest photo
                        0.05 a clean headshot can be cut from it (the face is big enough and clear of a phone's app bars)
                        minus 0.15 for a second face, minus 0.10 for a landscape picture
The featured photo is shown first. Every thumbnail opens its original; the photo count opens that person's gallery folder.
"""
import argparse
import base64
import datetime
import html
import json
import math
import os
import pathlib
import re
import statistics
import sys
import types
from urllib.parse import urlencode

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/workflows"))
sys.path.insert(0, str(ROOT / "tools/art"))
import comfy_workflows as cw  # noqa: E402
import likeness  # noqa: E402
import originals  # noqa: E402
import people  # noqa: E402
from likeness_library import domains, fictional_relationships, gallery_chrome, group_views, identity_names, preparation_provenance, protection, report_assets  # noqa: E402
from likeness_library.audit import audit_person, catalog_photo_flags, identity_order_key, membership_excluded, trusted_voter_ids  # noqa: E402
from likeness_library.cross_reference import CATEGORY_ORDER, rank_identity_centroids, score_band  # noqa: E402
from likeness_library.metadata import (  # noqa: E402
    content_sha256, load_catalog, path_for_root, photo_id_from_name, with_configured_anchors,
)
from likeness_library.policy import (  # noqa: E402
    default_policy,
    display_band,
    load_policy,
    render_policy_panel,
    render_score_legend,
)
from likeness_library.derivatives import thumbnail  # noqa: E402
from likeness_library.overview_photos import MAX_PHOTOS, arrange_workflow_photo, top_gallery_photos  # noqa: E402
from likeness_library import fast_preparation, verification_reads  # noqa: E402

THUMB = (176, 220)  # match the review gallery's 4:5 portrait framing
SECTIONS = [
    (category, "Artists' people" if category == "Artists" else category)
    for category in CATEGORY_ORDER
]
WEIGHTS = {"typical": 0.35, "size": 0.20, "full": 0.25, "sharp": 0.15, "head": 0.05}
FULL_LENGTH_FACE_MAX = 0.14


def prime_score(typical, px, full, sharp, head, faces=1, landscape=False):
    """The promise of a photo as a Prime start (see the module doc). Every input is 0..1 except px (the face's size in pixels) and faces (how many)."""
    score = (WEIGHTS["typical"] * typical + WEIGHTS["size"] * min(px, 300) / 300 + WEIGHTS["full"] * (1.0 if full else 0.0)
             + WEIGHTS["sharp"] * sharp + WEIGHTS["head"] * (1.0 if head else 0.0))
    return score - (0.15 if faces > 1 else 0) - (0.10 if landscape else 0)


def sharpness(img):
    """The energy of an image's fine detail (variance of a Laplacian over a small grey copy)."""
    import numpy as np
    from PIL import ImageOps
    g = np.asarray(ImageOps.grayscale(img).resize((236, 276)), dtype=float)
    lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(lap.var())


def copies(folder, stem, size):
    """(headshot path or None, body path or None) of an original, from its scaled copies (also where originals.cmd has not yet moved them)."""
    w, h = size

    def find(kind, name):
        return next((d / name for d in cw.gallery_derivative_dirs(folder, kind, size) if (d / name).exists()), None)

    return find("head", f"{stem}_head_{w}x{h}.png"), find("full", f"{stem}_{w}x{h}.png")


def thumb_bytes(path, box=None, framing="chest", kind="JPEG"):
    return thumbnail(path, framing, box, THUMB)[0]


def inspect(path, box):
    """(is the framing likely full-length, is it landscape), using face size as a heuristic."""
    from PIL import Image, ImageOps
    import screens
    try:
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
    except Exception:  # noqa: BLE001
        return False, False
    if not box:
        return False, im.width > im.height
    reel = screens.is_reel_ui(im)
    if reel and not screens.head_clear(box):
        return False, im.width > im.height
    if reel:
        x0, y0, x1, y1 = screens.clean_box(im.size)
        width, height = im.size
        box = ((box[0] * width - x0) / (x1 - x0), (box[1] * height - y0) / (y1 - y0),
               box[2] * width / (x1 - x0), box[3] * height / (y1 - y0))
    return box[3] <= FULL_LENGTH_FACE_MAX, im.width > im.height


def sister_matches(space, key, limit=3):
    """Rank the closest usable sister-folder centroids to this person's face centroid."""
    get_centroid = getattr(space, "centroid", None)
    if not callable(get_centroid):
        return []
    centroid = get_centroid(key)
    if centroid is None:
        return []
    ranked = []
    for sister in getattr(space, "keys", []):
        if not likeness.is_sister(sister):
            continue
        other = get_centroid(sister)
        if other is not None:
            ranked.append({"key": sister, "name": sister.split("/")[-1], "score": float(centroid @ other)})
    return sorted(ranked, key=lambda match: (-match["score"], match["name"].casefold()))[:limit]


def configured_pairs(st):
    pairs = dict(likeness.PAIRS)
    pairs.update((st or {}).get("pairs", {}))
    return pairs


def hero_hair_color(key):
    group, name = key.split("/", 1)
    if group != "Angels":
        return ""
    path = ROOT / "data" / "art" / "heroes" / "angel-primes" / "female" / f"{slug(name)}.json"
    if not path.is_file():
        return ""
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("art", {}).get("palette", {}).get("hairColor", "")


def angel_candidates(space, cfg, st, sister, limit=3, rend=None):
    """Eligible Prospect folders ranked by fit to the current sister pairing target."""
    sister_key = next((key for key in getattr(space, "keys", [])
                       if likeness.is_sister(key) and key.split("/")[-1].casefold() == sister.casefold()), None)
    if sister_key is None:
        return []
    sister_identity = likeness.identity(space, cfg, st, rend, sister_key)
    sister_core = likeness.identity_vec(likeness.folder_core(space, sister_key, sister_identity)[3], sister_identity)
    minimum = st.get("pairMinPhotos", 5)
    minimum_cohesion = st.get("pairMinCohesion", 0.45)
    low, high = st.get("pairLow", 0.15), st.get("pairHigh", 0.40)
    target = st.get("pairTarget", 0.28)
    ranked = []
    for key in getattr(space, "keys", []):
        if not key.startswith("Prospects/") or likeness.candidate_photo_count(space, key, st) < minimum:
            continue
        ident = likeness.identity(space, cfg, st, rend, key)
        photos, scores, _core, core = likeness.folder_core(space, key, ident)
        cohesion = float(sum(scores) / len(scores)) if len(photos) > 1 else 0.0
        if cohesion < minimum_cohesion:
            continue
        vector = likeness.identity_vec(core, ident)
        score = float(vector @ sister_core)
        usable_count = likeness.candidate_photo_count(space, key, st)
        score_parts = likeness.pairing_candidate_score(score, usable_count, target, low, high)
        ranked.append({"key": key, "name": key.split("/", 1)[1], "score": score,
                       "photos": usable_count, "cohesion": cohesion, **score_parts})
    ordered = sorted(ranked, key=lambda candidate: (candidate["cost"], -candidate["photos"], candidate["name"].casefold()))
    return ordered if limit is None else ordered[:limit]


def person_anchor(status, name):
    return f"person-{slug(status)}-{slug(name)}"


def person_name(folder, status):
    """Return the recorded person name for Angel and Sister cards."""
    if status not in ("Angels", "Sisters"):
        return None
    return people.name_of(folder)


def add_pairing_navigation(rows, sections=None):
    """Link each Sister to her paired Angel and share ranked Prospect fits across the gallery."""
    sisters = {row["folder"].casefold(): row for row in rows if row["status"] == "Sisters"}
    angels = [row for row in rows if row["status"] == "Angels"]
    prospects = {row["folder"].casefold(): row for row in rows if row["status"] == "Prospects"}
    fits_by_prospect = {name: [] for name in prospects}

    for sister in sisters.values():
        sister["paired_angel"] = None
        sister["candidate_prospects"] = []
    for prospect in prospects.values():
        prospect["best_angel_match"] = None

    for angel in angels:
        sister = sisters.get(angel.get("paired_sister", "").casefold())
        angel["best_candidate_cost"] = angel["candidate_rankings"][0]["cost"] if angel.get("candidate_rankings") else None
        if sister is not None:
            sister["paired_angel"] = angel
            sister["candidate_prospects"] = angel.get("candidate_prospects", [])
        for rank, candidate in enumerate(angel.get("candidate_rankings", []), 1):
            prospect = prospects.get(candidate["name"].casefold())
            if prospect is not None:
                fits_by_prospect[candidate["name"].casefold()].append(
                    {"angel": angel, "candidate": candidate, "rank": rank}
                )

    for name, matches in fits_by_prospect.items():
        if matches:
            prospects[name]["best_angel_match"] = min(
                matches,
                key=lambda match: (match["candidate"]["cost"], match["rank"], match["angel"]["folder"].casefold()),
            )

    order = {
        section: index
        for index, (section, _title) in enumerate(sections or SECTIONS)
    }

    def sort_key(row):
        section = row["status"]
        if section == "Angels":
            return order[section], row["folder"].casefold()
        if section == "Sisters":
            return order[section], row["folder"].casefold()
        if section == "Prospects":
            return order[section], -row["photos"], row["folder"].casefold()
        return order.get(section, 9), -row["photos"], row["folder"].casefold()

    rows.sort(key=sort_key)


def collect(cfg, st, work, space, groups, rend=None, catalog=None, policy=None):
    """Build one row per person, with at most nine original-photo thumbnails."""
    from likeness_library import cast_workflow

    cfg = cast_workflow.effective_for_root(cfg, work)
    domains.require_general_space(space)
    st = st or likeness.SETTINGS
    policy = policy or default_policy()
    sections = [
        (category, "Artists' people" if category == "Artists" else category)
        for category in policy["categoryOrder"] if category != "Artists"
    ]
    catalog = with_configured_anchors(
        catalog if catalog is not None else load_catalog(path_for_root(work)),
        cfg, getattr(space, "photos", []),
    )
    size = tuple(cfg.get("standardSize") or (944, 1104))
    chosen = likeness.chosen_keys(cfg)
    people_rows = []
    policy_centroids = {}
    folders = [
        (key, folder) for key, folder in likeness.library_people(cfg, st, work)
        if likeness.status_of(key) in groups and key.split("/", 1)[0] != "Artists"
    ]
    source_records = []
    for _key, folder in folders:
        for bucket in ("gallery", "review"):
            for path in originals.images(folder / bucket):
                photo_id = photo_id_from_name(path.name)
                source_records.append((
                    photo_id,
                    content_sha256(path) if photo_id in catalog["photos"] else None,
                ))
    protected_ids, stale_ids, ambiguous_ids = catalog_photo_flags(source_records, catalog)
    membership_exclusions = membership_excluded(catalog)
    catalog_by_folder = {}
    for person_id, record in catalog["people"].items():
        catalog_by_folder.setdefault(record["folder"], []).append((person_id, record))

    for key, folder in folders:
        status = likeness.status_of(key)
        ps = space.by_key.get(key, [])
        all_originals = originals.images(folder / "gallery")
        usable = [photo for photo in ps if photo.usable(st.get("minFace", 60))]
        ids = [photo_id_from_name(photo.name) for photo in usable]
        person_records = catalog_by_folder.get(key, [])
        conflict = len(person_records) > 1
        person = person_records[0][1] if len(person_records) == 1 else None
        anchors = set(person["identityAnchors"]) if person and not conflict else set()
        category_policy = policy["categoryPolicies"].get(status, {})
        audit = audit_person(
            [photo.vec for photo in usable],
            ids,
            anchor_ids=anchors,
            retained_ids=trusted_voter_ids(
                catalog, person_records[0][0] if person else None,
                [photo_id_from_name(photo.name) for photo in usable
                 if getattr(photo, "faces", -1) == 1 and getattr(photo, "f2", 0.) <= st.get("multiFace", 0.3)],
                stale_ids=stale_ids, ambiguous_ids=ambiguous_ids,
            ),
            excluded_ids=membership_exclusions,
            stale_ids=stale_ids,
            ambiguous_ids=ambiguous_ids,
            minimum_core=category_policy.get("minimumUsablePhotosForOutlierActions", 3),
            core_minimum=category_policy.get("identityCoreMinimumSimilarity", 0.3),
            seed_floor=category_policy.get("identityCoreMinimumSimilarity", 0.3),
        )
        if audit["core_vector"] is not None:
            policy_centroids[key] = audit["core_vector"]
        identity_by_name = {}
        for index, photo in enumerate(usable):
            photo_id = ids[index]
            is_anchor = (
                photo_id in anchors and photo_id not in stale_ids and photo_id not in ambiguous_ids
                and photo_id not in membership_exclusions
            )
            score = audit["scores"][index]
            is_core = index in audit["core_indices"]
            identity_by_name[photo.name] = {
                "score": score,
                "anchor": is_anchor,
                "priority": identity_order_key(is_anchor, is_core, score, photo.name),
            }
        row = {"status": status, "folder": key.split("/", 1)[1], "key": key, "photos": len(all_originals), "review": len(originals.images(folder / "review")),
               "chosen": False, "score": None, "source": "", "tags": people.profile(folder),
               "gallery_path": folder / "gallery", "source_path": None, "z_path": people.find(folder),
               "person_name": person_name(folder, status),
               "identity_protected": bool(
                   (person and person.get("protected")) or category_policy.get("identityProtectedByDefault")
               )}
        row["identityNames"] = identity_names.presentation(person, folder, catalog=catalog)
        row["appearanceGroups"] = [
            group for group in catalog.get("photoGroups", {}).values()
            if person_records and group.get("personId") == person_records[0][0]
        ] if not conflict else []
        row["identityProtectionInfo"] = protection.describe(person)
        row["settleWarning"] = (person or {}).get("settleWarning") if not conflict else None
        min_face = st.get("minFace", likeness.SETTINGS["minFace"])
        photos = [p for p in getattr(space, "photos", []) if p.key == key]
        row["usable"] = sum(p.usable(min_face) for p in photos)
        row["no_face"] = sum(p.faces == 0 for p in photos)
        row["too_small"] = sum(p.faces > 0 and p.raw is not None and p.px < min_face for p in photos)
        row["unreadable"] = sum(p.raw is None and p.faces != 0 for p in photos)
        row["full_length"] = 0
        row["median_face_px"] = int(statistics.median(p.px for p in photos if p.usable(min_face))) if row["usable"] else 0
        row["sister_matches"] = sister_matches(space, key) if status in ("Prospects", "Potentials") else []
        row["paired_sister"] = ""
        row["paired_angel"] = None
        row["hair_color"] = ""
        row["candidate_prospects"] = []
        row["candidate_rankings"] = []
        row["best_angel_match"] = None
        row["best_candidate_cost"] = None
        if status == "Angels":
            row["paired_sister"] = next((sister for angel, sister in configured_pairs(st).items()
                                         if angel.casefold() == row["folder"].casefold()), "")
            row["hair_color"] = hero_hair_color(key)
            if row["paired_sister"]:
                row["candidate_rankings"] = angel_candidates(space, cfg, st, row["paired_sister"], limit=None, rend=rend)
                row["candidate_prospects"] = row["candidate_rankings"][:3]
        pick = None
        if ps:
            c = space.centroid(key) if len(ps) >= 2 else None
            scored = []
            for p in ps:
                head, body = copies(folder, p.path.stem, size)
                sharp = 0.0
                if body:
                    try:
                        from PIL import Image
                        with Image.open(body) as im:
                            sharp = sharpness(im.convert("RGB"))
                    except Exception:  # noqa: BLE001
                        sharp = 0.0
                scored.append([p, head, body, sharp])
            top = max((s[3] for s in scored), default=0.0) or 1.0
            full_length = 0
            for s in scored:
                p, head, body, sharp = s
                typical = float(p.vec @ c) if c is not None and p.vec is not None else 0.5
                full, landscape = inspect(p.path, p.box)
                full_length += full
                s.append(prime_score(max(typical, 0.0), p.px, full, sharp / top, head is not None, p.faces, landscape))
            row["full_length"] = full_length
            for s in scored:
                if likeness.cw.photo_key(s[0].name) in chosen:
                    pick = s
                    row["chosen"] = True
            best = max(scored, key=lambda s: s[4])
            pick = pick or best
            row["score"] = pick[4]
            row["source"] = pick[0].name
        elif all_originals:
            row["source"] = all_originals[0].name
            row["source_path"] = all_originals[0]
        if pick:
            row["source_path"] = pick[0].path
            row["source_identity_score"] = (
                identity_by_name.get(row["source"], {}).get("score")
            )
        scores_by_name = {entry[0].name: entry[4] for entry in scored} if ps else {}
        boxes_by_name = {entry[0].name: entry[0].box for entry in scored} if ps else {}
        face_data_by_name = {photo.name: (photo.faces, photo.px) for photo in photos}
        identity_scores = {
            name: values["score"] for name, values in identity_by_name.items()
        }
        identity_priorities = {
            name: values["priority"] for name, values in identity_by_name.items()
        }
        ordered = top_gallery_photos(
            all_originals,
            scores_by_name,
            identity_scores=identity_scores,
            priorities=identity_priorities,
        )
        score_ordered = top_gallery_photos(
            all_originals,
            scores_by_name,
            identity_scores=identity_scores,
            priorities=identity_priorities,
            sort_mode="score",
        )
        ordered_union = list(dict.fromkeys(ordered + score_ordered))
        if row["chosen"] and row["source_path"] not in ordered_union:
            ordered_union.append(row["source_path"])
        gallery_photos = []
        for photo in ordered_union:
            face_box = boxes_by_name.get(photo.name)
            face_count, face_px = face_data_by_name.get(photo.name, (None, None))
            stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", photo.stem).strip("._") or "photo"
            asset_base = f"people_gallery_review_files/{stem}"
            chest_data, chest_key, chest_diagnostic = thumbnail(
                photo, "chest", face_box, px=face_px, faces=face_count,
            )
            head_data, head_key, head_diagnostic = thumbnail(
                photo, "head", face_box, px=face_px, faces=face_count,
            )
            framing_info = [message[6:] for message in (chest_diagnostic, head_diagnostic)
                            if message and message.startswith("INFO: ")]
            actual_diagnostics = [message for message in (chest_diagnostic, head_diagnostic)
                                  if message and not message.startswith("INFO: ")]
            gallery_photos.append({
                "name": photo.name,
                "path": photo,
                "score": scores_by_name.get(photo.name),
                "identity_score": identity_scores.get(photo.name),
                "identity_priority": identity_priorities.get(
                    photo.name, identity_order_key(False, False, None, photo.name)
                )[0],
                "identity_anchor": identity_by_name.get(photo.name, {}).get("anchor", False),
                "thumbnail": f"{asset_base}_chest_{chest_key}.jpg",
                "thumbnail_head": f"{asset_base}_head_{head_key}.jpg",
                "thumb": chest_data,
                "thumb_head": head_data,
                "derivative_diagnostic": "; ".join(actual_diagnostics),
                "framing_unavailable": "; ".join(framing_info),
                "processing_profile": "fast" if fast_preparation.deferred(photo) else "standard",
                "appearance": group_views.describe(catalog, photo_id_from_name(photo.name)),
            })
            photo_id = photo_id_from_name(photo.name)
            photo_record = catalog.get("photos", {}).get(photo_id, {})
            protection_info = protection.describe(photo_record)
            photo_is_protected = photo_id in protected_ids
            provenance = photo_record.get("protectionProvenance", {})
            protection_rule = provenance.get("rule")
            protection_band = provenance.get("band")
            gallery_photos[-1].update({
                "photoProtected": photo_is_protected,
                "photoProtectionInfo": (
                    "Protection ignored · stale metadata" if photo_id in stale_ids else
                    "Protection ignored · ambiguous photo ID" if photo_id in ambiguous_ids else
                    protection_info
                ),
                "photoEntryInfo": group_views.entry_text(photo_record.get("membership")),
                "photoProtectionLabel": (
                    "Protected · A15 rival move · " + str(protection_band)
                    if photo_is_protected and protection_rule == "trustedNamedIntake"
                    and provenance.get("movedFromFolder") else
                    "Protected · trusted named intake · " + str(protection_band)
                    if photo_is_protected and protection_rule == "trustedNamedIntake" else
                    "Protected" if photo_is_protected else
                    "Unprotected"
                ),
            })
        row["gallery_photos"] = gallery_photos
        row["gallery_photos_identity"] = ordered
        row["gallery_photos_score"] = score_ordered
        people_rows.append(row)
    add_pairing_navigation(people_rows, sections)
    rankings = rank_identity_centroids(
        space,
        [row["key"] for row in people_rows],
        categories={row["key"]: row["status"] for row in people_rows},
        centroids=policy_centroids,
        category_order=policy["categoryOrder"],
    )
    for row in people_rows:
        row["identity_rankings"] = rankings[row["key"]]
        closest_by_category = {}
        for match in row["identity_rankings"]:
            closest_by_category.setdefault(match["category"], match)
        row["identity_matches_by_category"] = list(closest_by_category.values())
    return people_rows


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def caption(r):
    bits = []
    if r["review"]:
        bits.append(f"{r['review']} in review")
    if r["chosen"]:
        bits.append("chosen source photo")
    else:
        bits.append(
            f"Prime-start photo score {r['score']:.2f}"
            if r["score"] is not None else "no usable face" if r["photos"] else "no gallery photos"
        )
    return bits


def profile_summary(tags):
    """Return a compact profile summary of at most six words."""
    values = []
    seen = set()
    for key in ("type", "roles", "elements", "tier", "tags"):
        for value in (tags or {}).get(key, []):
            value = value.strip()
            if value and value.casefold() not in seen:
                seen.add(value.casefold())
                values.append(value)
    words = []
    for value in values:
        for word in value.split():
            if len(words) == 6:
                words[-1] = "..."
                return " ".join(words)
            words.append(word)
    return " ".join(words)


def b64(data):
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii")


CSS = """h2{margin:32px 0 10px;border-bottom:2px solid var(--st-line);padding-bottom:5px;scroll-margin-top:12px}.page-note{font-size:.84em;color:var(--st-muted)}
.category-nav{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 4px}.category-nav a{text-decoration:none;padding:5px 11px;border:1px solid var(--st-line);border-radius:999px;background:var(--st-card)}.category-nav a:hover{background:var(--st-accent-soft)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:14px}
.card{background:var(--st-card);border:1px solid var(--st-line);border-radius:8px;padding:9px;margin:0;box-shadow:var(--st-shadow)}.photos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px}.photos a:nth-child(n+10){display:none}
.photos img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:3px;background:#eee}.person-title-top{margin-bottom:7px}
.photos a.assignment-optimistic,.photos a.assignment-ambiguous{display:block;position:relative;box-sizing:border-box;border-radius:3px}.photos a.assignment-optimistic{border:5px solid #65416f}.photos a.assignment-ambiguous{border:4px dashed #9a6a22}
.assignment-badge{position:absolute;top:5px;left:5px;z-index:1;max-width:calc(100% - 20px);padding:3px 6px;border-radius:3px;background:#49314f;color:#fff;font-size:.72em;font-weight:700;line-height:1.2;overflow-wrap:anywhere}.assignment-ambiguous .assignment-badge{background:#5b431e}
.assignment-evidence{margin:7px 0;padding:6px 8px;border-left:4px solid #65416f;background:var(--st-accent-soft);font-size:.84em;overflow-wrap:anywhere}.assignment-evidence.assignment-ambiguous{border-left-style:dashed;border-left-color:#9a6a22}.assignment-evidence p{margin:4px 0}.assignment-evidence ul{margin:4px 0;padding-left:22px}
.photos a{position:relative}.photo-protection-badge{position:absolute;bottom:5px;left:5px;z-index:1;max-width:calc(100% - 10px);padding:3px 6px;border-radius:3px;background:#1f5535;color:#fff;font-size:.68em;font-weight:700;line-height:1.15;overflow-wrap:anywhere}.photo-protection-badge.unprotected{background:rgba(31,42,51,.82)}
.photos a.workflow-photo{outline:5px solid #8b6d32;outline-offset:-5px;border-radius:3px;background:transparent;color:inherit}.photos a.workflow-photo.workflow-extra{outline-style:dashed}.photos a.workflow-photo.score-green{outline-color:#2e7d32}.photos a.workflow-photo.score-yellow{outline-color:#b38b00}.photos a.workflow-photo.score-orange{outline-color:#c46b16}.photos a.workflow-photo.score-red{outline-color:#a52d2d}.photos a.workflow-photo.score-purple{outline-color:#6a2c9e}
.card b{font-size:1.05em}.meta{color:#666;font-size:.85em;margin-top:4px}.chosen{background:#2e7d32;color:#fff;border-radius:3px;padding:0 5px;font-size:.8em}.status{color:#888;font-size:.8em}.identity{font-size:.82em;color:#34495e;margin-top:4px}
.summary{color:#555;font-size:.9em;margin-top:3px}.readiness{color:#555;font-size:.82em;margin-top:5px}.matches,.pairing{font-size:.82em;margin-top:5px}.relationship-row{margin:3px 0}.gallery-jump{margin-left:5px;text-decoration:none;font-weight:700}.pairing-subsection{margin-top:9px;padding-top:7px;border-top:1px solid #e7e0d4}.fit-detail{margin-left:4px}.noimg{display:flex;align-items:center;justify-content:center;aspect-ratio:4/5;background:#eee;color:#999;font-size:.8em}.gallery-controls{display:flex;justify-content:flex-end;gap:12px;flex-wrap:wrap;margin:12px 0}.person-title{display:flex;align-items:center;gap:5px}.identity-tags{display:flex;align-items:center;gap:5px;flex-wrap:wrap;margin-top:5px}.settle-warning-badge{background:#fdebd0;color:#8a4b08}.source-photo{margin-left:5px}.full-details{font-size:.82em;margin-top:5px}.full-details ol{margin:4px 0;padding-left:24px}.preparation-evidence{font-size:.8em;margin-top:6px;overflow-wrap:anywhere}.preparation-evidence summary{cursor:pointer;color:#34495e}.preparation-evidence ul{padding-left:20px}.preparation-evidence li{margin:5px 0}.preparation-evidence code{overflow-wrap:anywhere}.policy-panel{margin:10px 0;padding:8px 10px;background:var(--st-card);border:1px solid var(--st-line);border-radius:6px;font-size:.84em}.policy-panel summary{cursor:pointer;font-weight:600;color:#34495e}.policy-panel pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:520px;overflow:auto;background:#f5f3ee;padding:10px;border-radius:4px;font-size:.9em}body[data-detail-level="summary"] .full-details{display:none}"""


def score_badge(score, title="Likeness score"):
    return (
        f'<span class="score-badge score-{display_band(score)}" '
        f'title="{html.escape(title, quote=True)}">{score:.2f}</span>'
    )


def fit_badge(cost, title="Adjusted fit cost; lower is better"):
    band = "green" if cost <= 0.05 else "yellow" if cost <= 0.10 else "orange" if cost <= 0.20 else "red"
    return (
        f'<span class="score-badge score-{band}" '
        f'title="{html.escape(title, quote=True)}">{cost:.3f}</span>'
    )


def identity_match_score(row, category, name):
    return next((
        match["score"] for match in row.get("identity_rankings", [])
        if match.get("category") == category and match.get("name", "").casefold() == name.casefold()
    ), None)


def relationship_link(category, name, review_href, score=None):
    key = f"{category}/{name}"
    review_url = f'{review_href}?{urlencode({"person": key, "bucket": "Gallery", "sort": "identity"})}'
    if score is None:
        icon, icon_class, icon_title = "↗", "", "Jump to this person in the overview"
    else:
        band = display_band(score)
        icon = "▲" if band == "green" else "▶" if band == "yellow" else "▼"
        icon_class = f" score-{band}"
        icon_title = f"Jump to this person · likeness {score:.2f}"
    return (
        f'<a href="{html.escape(review_url, quote=True)}" target="_blank" rel="noopener noreferrer">'
        f'{html.escape(category)}: {html.escape(name)}</a> '
        f'<a class="gallery-jump{icon_class}" href="#{person_anchor(category, name)}" '
        f'aria-label="Stay in People gallery at {html.escape(name, quote=True)}" '
        f'title="{html.escape(icon_title, quote=True)}">{icon}</a>'
    )


def cast_admission(appearance):
    membership = (appearance or {}).get("membership") or {}
    evidence = membership.get("assignmentEvidence") or {}
    admission = evidence.get("castAdmission") or {}
    mode = admission.get("mode")
    if mode not in ("optimistic-gallery", "ambiguous-review"):
        return None
    return mode, admission


def admission_score(value):
    try:
        score = float(value)
    except (OverflowError, TypeError, ValueError):
        return "unavailable"
    return f"{score:.2f}" if math.isfinite(score) else "unavailable"


def admission_identity_link(folder, review_href, score=None):
    folder = str(folder or "")
    category, separator, name = folder.partition("/")
    if separator and category and name:
        score_value = None
        try:
            score_value = float(score)
        except (OverflowError, TypeError, ValueError):
            pass
        if score_value is not None and math.isfinite(score_value):
            return relationship_link(category, name, review_href, score_value)
        return relationship_link(category, name, review_href)
    return html.escape(folder or "identity unavailable")


def render_admission_details(photo, review_href):
    admission_data = cast_admission(photo.get("appearance"))
    if not admission_data:
        return ""
    mode, admission = admission_data
    optimistic = mode == "optimistic-gallery"
    label = "High rival / unconfirmed" if optimistic else "Tentative / ambiguous review"
    css_class = "assignment-optimistic" if optimistic else "assignment-ambiguous"
    winner = admission.get("winner")
    winner_html = admission_identity_link(winner, review_href, admission.get("score"))
    score = admission_score(admission.get("score"))
    margin = admission_score(admission.get("margin"))
    alternatives = []
    candidates = admission.get("alternatives", [])
    if not isinstance(candidates, list):
        candidates = []
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        candidate_folder = candidate.get("folder")
        candidate_score = candidate.get("score")
        candidate_html = admission_identity_link(candidate_folder, review_href, candidate_score)
        alternatives.append(
            f'<li>{candidate_html} · score {html.escape(admission_score(candidate_score))}</li>'
        )
    alternatives_html = (
        "<div>Rival alternatives:</div><ul>" + "".join(alternatives) + "</ul>"
        if alternatives else "<div>No rival alternatives recorded.</div>"
    )
    explanation = (
        "Provisional Gallery assignment only: not confirmed, not core-authoritative, "
        "and not protected. Explicit confirmation is required before core/reference use "
        "or protection."
        if optimistic else
        "Tentative Review placement: not confirmed and never a core/reference vote; "
        "the best-cast candidate and alternatives remain provisional."
    )
    winner_detail = (
        f'Best cast candidate: {winner_html} · score {html.escape(score)} · '
        f'lead {html.escape(margin)}.'
        if winner else
        f'Best-candidate score: {html.escape(score)} · lead {html.escape(margin)}.'
    )
    return (
        f'<div class="assignment-evidence {css_class}">'
        f'<strong>{label}</strong><div>{winner_detail}</div>'
        f'{alternatives_html}<p>{explanation}</p></div>'
    )


def render_html(rows, stamp, counts, pairing_report_href="../comparisons/pairings/angel-prospect-candidates.md",
                review_href="people_gallery_review.html", thumbnail_dir=None,
                identity_report_href="identity-rankings.md", policy=None, reports_prefix="../",
                section_links=None):
    policy = policy or default_policy()
    sections = [
        (category, "Artists' people" if category == "Artists" else category)
        for category in policy["categoryOrder"]
    ]
    policy_panel = render_policy_panel(policy)
    photo_count = sum(row.get("photos", 0) for row in rows)
    people_label = "person" if len(rows) == 1 else "people"
    photos_label = "photo" if photo_count == 1 else "photos"
    out = ["<!doctype html>", '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>People gallery</title>',     f'<style>{gallery_chrome.CSS}{CSS}</style></head><body id="top">',
               gallery_chrome.masthead(
                   "People", reports_prefix, "People library",
                   section_links=section_links,
               ),
               '<div class="site-page">',
               '<header class="page-header"><div><h1>People gallery</h1>'
           f'<p class="meta">Generated {html.escape(stamp)} · {len(rows)} {people_label} · {photo_count} {photos_label}</p>'
           f'           <p class="page-note">Names open Review; score markers jump within Gallery · <a href="{html.escape(identity_report_href, quote=True)}">Full library rankings</a> · <a href="{html.escape(review_href, quote=True)}?person=Various">Unassigned Various holds (all locations)</a> · Up to nine photos per person</p></div>'
           '<div class="header-side"><div class="header-label">Likeness</div>'
           f'<div class="score-legend">{render_score_legend(policy)}</div></div></header>',
           gallery_chrome.navigation([
               (label, review_href if label == "Photo review" else href)
               for label, href in gallery_chrome.PEOPLE_LINKS
           ], "Overview"),
           policy_panel,
           '<div class="gallery-controls"><label>Details <select id="detail-level"><option value="summary">Summary</option><option value="full">Full details</option></select></label> '
           '<label>Photo order <select id="gallery-sort"><option value="identity">Core identity first</option><option value="high">Highest identity score</option></select></label> '
           '<label>Thumbnail <select id="thumbnail-framing"><option value="chest">Chest-up</option><option value="head">Head</option></select></label></div>',
           '<nav class="category-nav" aria-label="Categories">' + " ".join(f'<a href="#{slug(s)}">{html.escape(t)} ({counts.get(s, 0)})</a>' for s, t in sections if counts.get(s)) + "</nav>"]
    current = None
    for r in rows:
        if r["status"] != current:
            if current:
                out.append("</div>")
            current = r["status"]
            title = dict(sections)[current]
            out.append(f'<h2 id="{slug(current)}">{html.escape(title)} ({counts[current]})</h2><div class="grid">')
        imgs = []
        display_photos, workflow_pinned = arrange_workflow_photo(
            r["gallery_photos"], r["source"] if r["chosen"] else None,
        )
        for photo in display_photos:
            assignment = cast_admission(photo.get("appearance"))
            href = html.escape(pathlib.Path(photo["path"]).resolve().as_uri(), quote=True)
            score_title = (
                f' · Identity score {photo["identity_score"]:.3f}'
                if photo.get("identity_score") is not None else
                f' · Prime-start score {photo["score"]:.3f}' if photo.get("score") is not None else ""
            )
            appearance = photo.get("appearance")
            if appearance:
                membership = appearance["membership"]
                score_title += (f' · {appearance["label"]}'
                                f' · {membership.get("status", "unrecorded")}'
                                f' · core use {membership.get("coreUse", False)}'
                                f' · {membership.get("reason", "")}')
            title = html.escape(
                photo["name"] + score_title
                + (" " + photo["derivative_diagnostic"] if photo.get("derivative_diagnostic") else "")
                + (" Intentional framing exclusion: " + photo["framing_unavailable"]
                   if photo.get("framing_unavailable") else ""),
                quote=True,
            )
            chest_path = thumbnail_dir / photo["thumbnail"] if thumbnail_dir and photo.get("thumbnail") else None
            head_path = thumbnail_dir / photo["thumbnail_head"] if thumbnail_dir and photo.get("thumbnail_head") else None
            chest_src = (
                html.escape(pathlib.Path(photo["thumbnail"]).as_posix(), quote=True)
                if chest_path and chest_path.is_file() else b64(photo["thumb"])
            )
            head_src = (
                html.escape(pathlib.Path(photo["thumbnail_head"]).as_posix(), quote=True)
                if head_path and head_path.is_file() else b64(photo.get("thumb_head", photo["thumb"]))
            )
            is_workflow_photo = r["chosen"] and photo["name"] == r["source"]
            workflow_score_class = (
                f' score-{display_band(photo.get("identity_score"))}'
                if is_workflow_photo and photo.get("identity_score") is not None else ""
            )
            workflow_class = (
                f' class="workflow-photo{workflow_score_class}{" workflow-extra" if workflow_pinned else ""}"'
                if is_workflow_photo else ""
            )
            assignment_class = ""
            assignment_badge = ""
            if assignment:
                assignment_mode = assignment[0]
                assignment_class = (
                    " assignment-optimistic" if assignment_mode == "optimistic-gallery"
                    else " assignment-ambiguous"
                )
                assignment_label = (
                    "High rival / unconfirmed" if assignment_mode == "optimistic-gallery"
                    else "Tentative / ambiguous review"
                )
                thumbnail_label = "High rival" if assignment_mode == "optimistic-gallery" else "Tentative"
                assignment_badge = (
                    f'<span class="assignment-badge" title="{assignment_label}">{thumbnail_label}</span>'
                )
            protection_badge = ""
            if photo.get("photoProtectionInfo"):
                protection_class = "protected" if photo.get("photoProtected") else "unprotected"
                protection_title = " · ".join(
                    part for part in (photo["photoProtectionInfo"], photo.get("photoEntryInfo")) if part)
                protection_badge = (
                    f'<span class="photo-protection-badge {protection_class}" '
                    f'title="{html.escape(protection_title, quote=True)}">'
                    f'{html.escape(photo.get("photoProtectionLabel", "Unprotected"))}</span>'
                )
            if workflow_class:
                workflow_class = workflow_class[:-1] + assignment_class + '"'
            elif assignment_class:
                workflow_class = f' class="{assignment_class.strip()}"'
            image_title = (
                "Workflow photo (shown last; outside current top nine)"
                if is_workflow_photo and workflow_pinned else
                "Workflow photo" if is_workflow_photo else html.escape(photo["name"], quote=True)
            )
            imgs.append(
                f'<a{workflow_class} href="{href}" target="_blank" rel="noopener noreferrer"'
                f' title="{image_title}">'
                f'<img src="{chest_src}" data-head="{head_src}" '
                f'data-identity-priority="{photo.get("identity_priority", 3)}" '
                f'data-identity-score="{photo.get("identity_score") if photo.get("identity_score") is not None else ""}" '
                f'data-prime-score="{photo.get("score") if photo.get("score") is not None else ""}" '
                f'data-photo-name="{html.escape(photo["name"], quote=True)}" '
                f'alt="{title}" title="{title}">{assignment_badge}{protection_badge}</a>'
            )
        if not imgs:
            imgs.append('<div class="noimg">no photos</div>')
        flag = '<span class="chosen">workflow</span>' if r["chosen"] else ""
        name = html.escape(r["folder"])
        key = r.get("key", f'{r["status"]}/{r["folder"]}')
        review_url = f'{review_href}?{urlencode({"person": key, "bucket": "Gallery", "sort": "identity"})}'
        name = f'<a class="person-review-link" href="{html.escape(review_url, quote=True)}" target="_blank" rel="noopener noreferrer" title="Open this person in Review">{name}</a>'
        history_link = ""
        if r.get("z_path"):
            href = html.escape(pathlib.Path(r["z_path"]).resolve().as_uri(), quote=True)
            history_link = f' <a class="history" href="{href}" target="_blank" rel="noopener noreferrer">history</a>'
        count = f'<span class="category-badge photo-count">{r["photos"]} photo{"s" if r["photos"] != 1 else ""}</span>'
        if r["review"]:
            review_only_url = f'{review_href}?{urlencode({"person": key, "bucket": "Review", "sort": "identity"})}'
            count += (
                f' <a class="badge review-count" href="{html.escape(review_only_url, quote=True)}" '
                f'target="_blank" rel="noopener noreferrer" title="Open Review photos for this person">'
                f'{r["review"]} in review</a>'
            )
        summary = profile_summary(r["tags"])
        summary_html = f'<div class="summary">{html.escape(summary)}</div>' if summary else ""
        if r.get("appearanceGroups"):
            summary_html += '<p class="detail">Appearance groups (within this identity): ' + ", ".join(
                html.escape(str(group.get("name") or group.get("id") or "unnamed"))
                + " (" + html.escape(str(group.get("status", ""))) + ")"
                + " · reason: " + html.escape(str(group.get("reason", "")))
                + " · source identities: " + html.escape(", ".join(map(str, group.get("sourcePersonIds", []))))
                for group in r["appearanceGroups"]
            ) + '</p><p><a href="photo-groups/index.html">Browse original-backed groups and lineage</a></p>'
        if r.get("identityProtectionInfo"):
            summary_html += '<p class="detail protection-info">' + html.escape(r["identityProtectionInfo"]) + "</p>"
        names = r.get("identityNames", {})
        if names:
            name_rows = [
                ("Character name", names.get("characterName")),
                ("Current person name", names.get("currentPersonName")),
                ("Original person name", names.get("originalPersonName")),
                ("Original-name source", names.get("originalNameSource")),
                ("Fictional family surname (creative, not biological)", names.get("familySurname")),
            ]
            summary_html += '<dl class="identity-names">' + "".join(
                f'<dt>{label}</dt><dd>{html.escape(str(value or "Not recorded"))}</dd>'
                for label, value in name_rows if label != "Character name" or value
            ) + "</dl>"
            if names.get("familyReason"):
                summary_html += '<p class="detail">' + html.escape(names["familyReason"]) + "</p>"
        guidance = gallery_chrome.CARD_USE_GUIDANCE.get(r["status"])
        if guidance:
            summary_html += (
                f'<p class="card-use-guidance">{html.escape(guidance)} '
                'Not a rarity rule or automatic assignment.</p>'
            )
        category_matches = r.get("identity_matches_by_category", [])
        if category_matches:
            match_parts = "".join(
                f'<div class="relationship-row">{relationship_link(m["category"], m["name"], review_href, m["score"])}'
                f'{score_badge(m["score"])}</div>'
                for m in category_matches
            )
            matches_html = '<div class="matches">Closest by category:<br>' + match_parts + "</div>"
        else:
            matches_html = ""
        readiness_html = ""
        pairing_html = ""
        card_id = person_anchor(r["status"], r["folder"])
        full_rankings = r.get("identity_rankings", [])
        if full_rankings:
            ranking_items = "".join(
                f'<li>{relationship_link(m["category"], m["name"], review_href, m["score"])}{score_badge(m["score"])}</li>'
                for m in full_rankings
            )
            matches_html += (
                f'<details class="full-details"><summary>Full library rankings ({len(full_rankings)})</summary>'
                f'<ol>{ranking_items}</ol></details>'
            )
        if r["status"] in ("Prospects", "Potentials"):
            readiness = f"Usable faces: {r.get('usable', 0)}/{r['photos']} · Review: {r['review']}"
            issues = [f"{r.get('no_face', 0)} no face", f"{r.get('too_small', 0)} too small", f"{r.get('unreadable', 0)} unreadable"]
            readiness_html = f'<div class="readiness">{html.escape(readiness)}<span class="full-details"> · Unusable: {html.escape(", ".join(issues))} · Full-length: {r.get("full_length", 0)} · Median face: {r.get("median_face_px", 0)}px</span></div>'
            if r.get("sister_matches"):
                sisters = "".join(
                    f'<div class="relationship-row">{relationship_link("Sisters", m["name"], review_href, m["score"])}'
                    f'{score_badge(m["score"])}</div>'
                    for m in r["sister_matches"]
                )
                matches_html += f'<div class="matches">Closest Sisters:<br>{sisters}</div>'
            best_match = r.get("best_angel_match")
            if best_match:
                angel = best_match["angel"]
                candidate = best_match["candidate"]
                angel_score = candidate.get("score")
                fit_link = relationship_link(
                    "Angels", angel["folder"], review_href, angel_score
                )
                angel_score_badge = (
                    " " + score_badge(angel_score, "Best Angel likeness score")
                    if angel_score is not None else ""
                )
                pairing_html = (
                    f'<div class="pairing">Best Angel: {fit_link}{angel_score_badge} '
                    f'<span class="score-badge">#{best_match["rank"]}</span> '
                    f'Fit {fit_badge(candidate["cost"])}</div>'
                )
        elif r["status"] == "Angels":
            parts = []
            if r.get("paired_sister"):
                sister_score = identity_match_score(r, "Sisters", r["paired_sister"])
                sister_link = relationship_link(
                    "Sisters", r["paired_sister"], review_href, sister_score
                )
                sister_score_badge = (
                    " " + score_badge(sister_score, "Paired Sister likeness score")
                    if sister_score is not None else ""
                )
                parts.append(f"Paired Sister: {sister_link}{sister_score_badge}")
            candidates = r.get("candidate_prospects", [])
            if candidates:
                alts = "".join(
                    f'<div>{index}. {relationship_link("Prospects", c["name"], review_href, c["score"])} '
                    f'{score_badge(c["score"], "Prospect likeness to Sister")} '
                    f'<span class="fit-detail">Fit {fit_badge(c["cost"])} · '
                    f'Like {fit_badge(c["likeness_cost"], "Likeness fit cost; lower is better")} · '
                    f'Variety <span class="score-badge score-green" title="Variety bonus reduces adjusted fit cost">+{c["photo_bonus"]:.2f}</span> · '
                    f'{c["photos"]} photos</span></div>'
                    for index, c in enumerate(candidates, 1)
                )
                parts.append('<div class="pairing-subsection">Top Prospect alternatives:<br>' + alts + "</div>")
            if parts:
                parts.append(f'<a href="{html.escape(pairing_report_href, quote=True)}">Full Angel–Prospect rankings</a>')
                pairing_html = f'<div class="pairing">{"<br>".join(parts)}</div>'
        elif r["status"] == "Sisters":
            paired_angel = r.get("paired_angel")
            if paired_angel:
                angel_score = identity_match_score(r, "Angels", paired_angel["folder"])
                angel_link = relationship_link(
                    "Angels", paired_angel["folder"], review_href, angel_score
                )
                angel_score_badge = (
                    " " + score_badge(angel_score, "Current Angel likeness score")
                    if angel_score is not None else ""
                )
                parts = [f"Current Angel: {angel_link}{angel_score_badge}"]
                candidates = r.get("candidate_prospects", [])
                if candidates:
                    alternatives = "".join(
                        f'<div>{index}. {relationship_link("Prospects", c["name"], review_href, c["score"])} '
                        f'{score_badge(c["score"], "Prospect likeness to Sister")} '
                        f'<span class="fit-detail">Fit {fit_badge(c["cost"])} · '
                        f'Like {fit_badge(c["likeness_cost"], "Likeness fit cost; lower is better")} · '
                        f'Variety <span class="score-badge score-green" title="Variety bonus reduces adjusted fit cost">+{c["photo_bonus"]:.2f}</span> · '
                        f'{c["photos"]} photos</span></div>'
                        for index, c in enumerate(candidates, 1)
                    )
                    parts.append(f'<div class="pairing-subsection">Top Prospect alternatives:<br>{alternatives}</div>')
                parts.append(f'<a href="{html.escape(pairing_report_href, quote=True)}">Full Angel–Prospect rankings</a>')
                pairing_html = f'<div class="pairing">{"<br>".join(parts)}</div>'
        identity_html = (
            f'<div class="identity">Person: {html.escape(r["person_name"])}</div>'
            if r.get("person_name") else ""
        )
        caption_parts = [part for part in caption(r) if part != f'{r["review"]} in review']
        caption_html = " · ".join(html.escape(part) for part in caption_parts)
        preparation_counts = {
            state: sum(photo.get("preparationEvidence", {}).get("state") == state for photo in display_photos)
            for state in ("verified", "ambiguous", "stale", "unverified", "missing")
        }
        preparation_summary = " · ".join(
            f'{count} {state}' for state, count in preparation_counts.items() if count
        ) or "no displayed photos"
        preparation_html = "".join(
            f'<li><strong>{html.escape(photo["name"])}</strong>'
            f'{preparation_provenance.render_evidence(photo.get("preparationEvidence", {}))}</li>'
            for photo in display_photos
        )
        preparation_panel = (
            f'<details class="preparation-evidence"><summary>Preparation: {html.escape(preparation_summary)}</summary>'
            f'<ul>{preparation_html}</ul></details>'
            if display_photos else ""
        )
        assignment_panels = "".join(
            render_admission_details(photo, review_href)
            for photo in display_photos[:MAX_PHOTOS]
        )
        if r.get("chosen") and r.get("source_path"):
            source_href = html.escape(pathlib.Path(r["source_path"]).resolve().as_uri(), quote=True)
            visible_names = {photo["name"] for photo in display_photos[:MAX_PHOTOS]}
            source_label = "Workflow photo"
            source_link = (
                f'<a href="{source_href}" target="_blank" rel="noopener noreferrer">{source_label}</a>'
            )
            source_score = r.get("source_identity_score")
            source_badge = (
                " " + score_badge(source_score, "Workflow photo likeness score")
                if source_score is not None else ""
            )
            source_visibility = "(shown last; outside top nine)" if workflow_pinned else ""
            if r["source"] not in visible_names:
                source_visibility = "(not shown)"
            source_visibility = f' <span class="status workflow-visibility">{source_visibility}</span>'
            caption_html = " · ".join(
                source_link + source_badge + source_visibility
                if part == "chosen source photo" else html.escape(part)
                for part in caption_parts
            )
        category_class = slug(r["status"])
        protected_badge = (
            '<span class="category-badge protected-badge">Protected identity</span>'
            if r.get("identity_protected") else ""
        )
        settle_warning = r.get("settleWarning")
        if settle_warning:
            warning_title = html.escape(
                f'{settle_warning.get("reason", "")} (run {settle_warning.get("runId", "")})', quote=True
            )
            protected_badge += (
                f'<span class="category-badge settle-warning-badge" title="{warning_title}">'
                'Core warning</span>'
            )
        out.append(f'<figure class="card" id="{card_id}"><div class="person-title person-title-top"><b>{name}</b></div><div class="photos">{"".join(imgs)}</div><figcaption><div class="person-title"><b>{name}</b></div><div class="identity-tags"><span class="category-badge category-{category_class}">{html.escape(r["status"])}</span>{protected_badge}{flag}{history_link}{count}</div>'
                   f'{summary_html}{identity_html}{assignment_panels}{preparation_panel}'
                   f'<div class="meta">{caption_html}</div>{readiness_html}{matches_html}{pairing_html}</figcaption></figure>')
    if current:
        out.append("</div>")
    out.append("""<script>
document.getElementById("detail-level").addEventListener("change",event=>{
  document.body.dataset.detailLevel=event.target.value;
});
document.body.dataset.detailLevel="summary";
for(const image of document.querySelectorAll(".photos img[data-head]"))image.dataset.chest=image.src;
function galleryCompare(a,b,mode){
  if(mode==="identity"){
    return Number(a.dataset.identityPriority)-Number(b.dataset.identityPriority) ||
      (Number(b.dataset.identityScore||-Infinity)-Number(a.dataset.identityScore||-Infinity)) ||
      a.dataset.photoName.localeCompare(b.dataset.photoName);
  }
  return Number(b.dataset.identityScore||-Infinity)-Number(a.dataset.identityScore||-Infinity) ||
    a.dataset.photoName.localeCompare(b.dataset.photoName);
}
const gallerySort=document.getElementById("gallery-sort");
function applyGallerySort(mode){
  for(const grid of document.querySelectorAll(".photos")){
    const ordered=[...grid.querySelectorAll("a")].sort((a,b)=>galleryCompare(a.querySelector("img"),b.querySelector("img"),mode));
    const workflow=ordered.find(link=>link.classList.contains("workflow-photo"));
    const index=ordered.indexOf(workflow), pinned=index>=9;
    if(pinned)ordered.splice(8,0,ordered.splice(index,1)[0]);
    if(workflow){
      workflow.classList.toggle("workflow-extra",pinned);
      workflow.title=pinned?"Workflow photo (shown last; outside current top nine)":"Workflow photo";
    }
    const visibility=grid.closest(".card").querySelector(".workflow-visibility");
    if(visibility&&workflow)visibility.textContent=pinned?"(shown last; outside top nine)":"";
    ordered.forEach(link=>grid.append(link));
  }
  for(const link of document.querySelectorAll(".person-review-link")){
    const url=new URL(link.href,location.href);url.searchParams.set("sort",mode);link.href=url.toString();
  }
}
gallerySort.addEventListener("change",event=>applyGallerySort(event.target.value));
document.getElementById("thumbnail-framing").addEventListener("change",event=>{
  for(const image of document.querySelectorAll(".photos img[data-head]"))image.src=event.target.value==="head"?image.dataset.head:image.dataset.chest;
});
</script>""")
    out.append(gallery_chrome.footer("Review evidence only · Source changes require a separately applied manifest"))
    out.append("</div></body></html>")
    return "\n".join(out) + "\n"


def render_md(rows, stamp, counts, files_dir, html_name, columns=3,
              pairing_report_href="../comparisons/pairings/angel-prospect-candidates.md",
              review_href="people_gallery_review.html",
              identity_report_href="identity-rankings.md", sections=None):
    """A Markdown table of three people per row; thumbnails sit in <report>_files next to it."""
    files_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        "# People gallery", "",
        f"Generated {stamp}. The HTML page is [{html_name}]({html_name}) and uses the sibling review-thumbnail cache; it shows up to nine photos per person.",
        f"Full library likeness rankings: [{identity_report_href}]({identity_report_href}). Scores are centroid similarities, not proof of identity.",
        "",
    ]
    current, cells = None, []

    def flush():
        nonlocal cells
        if not cells:
            return
        lines.append("| " + " | ".join(["  "] * columns) + " |")
        lines.append("| " + " | ".join(["---"] * columns) + " |")
        for i in range(0, len(cells), columns):
            chunk = cells[i:i + columns] + [""] * (columns - len(cells[i:i + columns]))
            lines.append("| " + " | ".join(chunk) + " |")
        lines.append("")
        cells = []

    for r in rows:
        if r["status"] != current:
            flush()
            current = r["status"]
            lines += [f"## {dict(sections or SECTIONS)[current]} ({counts[current]})", ""]
        parts = []
        display_photos, workflow_pinned = arrange_workflow_photo(
            r["gallery_photos"], r["source"] if r["chosen"] else None,
        )
        for index, photo in enumerate(display_photos[:MAX_PHOTOS], 1):
            thumbnail = photo.get("thumbnail")
            if not thumbnail or not (files_dir.parent / thumbnail).is_file():
                name = f"{slug(r['status'])}_{slug(r['folder'])}_{index}.jpg"
                (files_dir / name).write_bytes(photo["thumb"])
                thumbnail = f"{files_dir.name}/{name}"
            parts.append(f"[![{r['folder']} photo {index}]({thumbnail})]({pathlib.Path(photo['path']).resolve().as_uri()})")
        tags = [f'{r["photos"]} photo{"s" if r["photos"] != 1 else ""}']
        if r["chosen"]:
            tags.append("workflow")
        if r.get("z_path"):
            tags.append(f'[history]({pathlib.Path(r["z_path"]).resolve().as_uri()})')
        tag_line = " · ".join(tags)
        key = r.get("key", f'{r["status"]}/{r["folder"]}')
        review_link = f'{review_href}?{urlencode({"person": key, "bucket": "Gallery", "sort": "identity"})}'
        name = f"[{r['folder']}]({review_link})"
        summary = profile_summary(r["tags"])
        summary_text = f"<br>{summary}" if summary else ""
        closest = r.get("identity_matches_by_category", [])
        if closest:
            matches_text = "<br>Closest by category: " + "; ".join(
                f'{match["category"]}: {match["name"]} ({match["score"]:.2f})'
                for match in closest
            )
        else:
            matches_text = ""
        identity_label = f"<br>Person: {r['person_name']}" if r.get("person_name") else ""
        caption_parts = caption(r)
        if r.get("chosen") and r.get("source_path"):
            visible_names = {photo["name"] for photo in display_photos[:MAX_PHOTOS]}
            source_label = "workflow photo"
            if r.get("source_identity_score") is not None:
                source_label += f" · likeness {r['source_identity_score']:.2f}"
            if r["source"] not in visible_names:
                source_label += " (not shown)"
            elif workflow_pinned:
                source_label += " (shown last; outside top nine)"
            source_uri = pathlib.Path(r["source_path"]).resolve().as_uri()
            caption_parts = [
                f"[{source_label}]({source_uri})" if part == "chosen source photo" else part
                for part in caption_parts
            ]
        caption_text = " · ".join(caption_parts)
        pairing_text = ""
        candidates = r.get("candidate_prospects", [])
        if r["status"] == "Angels" and r.get("paired_sister"):
            sister_score = identity_match_score(r, "Sisters", r["paired_sister"])
            ranked = "<br>".join(
                f'{index}. {candidate["name"]} (adjusted {candidate["cost"]:.3f}, '
                f'{"likeness %.2f, " % candidate["score"] if candidate.get("score") is not None else ""}'
                f'fit {candidate["likeness_cost"]:.3f}, +{candidate["photo_bonus"]:.2f}, '
                f'{candidate["photos"]} photos)'
                for index, candidate in enumerate(candidates, 1)
            )
            pairing_text = f"<br>Paired Sister: {r['paired_sister']}"
            if sister_score is not None:
                pairing_text += f" ({sister_score:.2f})"
            if ranked:
                pairing_text += f"<br>Top Prospect alternatives:<br>{ranked}"
            pairing_text += f" ([full rankings]({pairing_report_href}))"
        elif r["status"] == "Sisters" and r.get("paired_angel"):
            ranked = "<br>".join(
                f'{index}. {candidate["name"]} ('
                f'{"likeness %.2f, " % candidate["score"] if candidate.get("score") is not None else ""}'
                f'fit {candidate["cost"]:.3f}, {candidate["photos"]} photos)'
                for index, candidate in enumerate(candidates, 1)
            )
            angel_name = r["paired_angel"]["folder"]
            angel_score = identity_match_score(r, "Angels", angel_name)
            pairing_text = f"<br>Current Angel: {angel_name}"
            if angel_score is not None:
                pairing_text += f" ({angel_score:.2f})"
            if ranked:
                pairing_text += f"<br>Top Prospect alternatives:<br>{ranked}"
            pairing_text += f" ([full rankings]({pairing_report_href}))"
        elif r["status"] in ("Prospects", "Potentials") and r.get("best_angel_match"):
            match = r["best_angel_match"]
            candidate = match["candidate"]
            pairing_text = (
                f'<br>Best Angel: {match["angel"]["folder"]} '
                f'({candidate["score"]:.2f} likeness, adjusted {candidate["cost"]:.3f}, '
                f'{candidate["photos"]} photos; '
                f'[full rankings]({pairing_report_href}))'
            )
        cells.append(" ".join(parts) + f"<br>**{name}**<br>{tag_line}{identity_label}{summary_text}<br>" + caption_text + matches_text + pairing_text)
    flush()
    return "\n".join(lines) + "\n"


def render_identity_report(rows, stamp):
    lines = [
        "# Full library likeness rankings",
        "",
        f"Generated {stamp}. Each identity is ranked against every other identity included in this gallery. Scores compare folder centroids and are likeness evidence, not same-person verification or family confirmation.",
        "",
    ]
    for row in rows:
        lines += [
            f"## {row['status']}: {row['folder']}",
            "",
            "| Rank | Category | Identity | Similarity |",
            "| ---: | --- | --- | ---: |",
        ]
        matches = row.get("identity_rankings", [])
        for index, match in enumerate(matches, 1):
            lines.append(
                f"| {index} | {match['category']} | {match['name']} | {match['score']:.3f} |"
            )
        if not matches:
            lines.append("| - | - | No other scored identity | - |")
        lines.append("")
    return "\n".join(lines)


def render_pairing_report(rows, stamp):
    lines = [
        "# Angel–Prospect candidates by sister pairing",
        "",
        f"Generated {stamp}. Each eligible candidate is scored against the configured counterpart using the shared pairing score function.",
        "Stage 1 requires at least five usable photos and 0.45 folder cohesion. Stage 2 combines likeness fit with a bounded variety bonus: +0.02 at 10 photos, +0.04 at 15, and +0.06 at 20. The bonus subtracts from fit cost; it lets a larger, coherent group edge ahead when likeness fits are reasonably close, but does not remove the preferred likeness band.",
        "The target similarity is 0.28 (preferred band 0.15–0.40). Candidates are ranked independently per Angel, so the same Prospect may appear more than once. Scores are relative likeness evidence, not verified identity. No files or assignments are changed.",
        "",
    ]
    for angel in (row for row in rows if row["status"] == "Angels" and row.get("paired_sister")):
        lines += [
            f"## {angel['folder']} → {angel['paired_sister']}",
            "",
            f"Current hair color: {angel.get('hair_color') or 'not specified in canonical identity data'}",
            "",
            "| Rank | Prospect | Similarity | Usable photos | Cohesion | Likeness cost | Variety bonus | Adjusted cost |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        candidates = angel.get("candidate_rankings", [])
        for index, candidate in enumerate(candidates, 1):
            lines.append(
                f"| {index} | {candidate['name']} | {candidate['score']:.3f} | {candidate['photos']} | "
                f"{candidate['cohesion']:.3f} | {candidate['likeness_cost']:.3f} | {candidate['photo_bonus']:.2f} | {candidate['cost']:.3f} |"
            )
        if not candidates:
            lines.append("| - | No eligible Prospect folders | - | - | - | - |")
        lines.append("")
    return "\n".join(lines)


def main(argv=None, space=None, *, context=None, provenance=None):
    with domains.activate("general", read_only=True):
        return _main(argv, space, context=context, provenance=provenance)


def _main(argv=None, space=None, *, context=None, provenance=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--artists", action="store_true", help="retired: use artists-gallery.cmd")
    ap.add_argument("--out", help="report folder under the configured reports root (relative paths start there)")
    ap.add_argument("--root", help="the photo library folder (default: workspaces.json paths.productionRoot)")
    ap.add_argument("--cache", help="embedding cache file (default: the user-local likeness cache)")
    ap.add_argument("--policy", help="versioned likeness policy JSON")
    ap.add_argument("--no-renders", action="store_true", help="ignore saved ComfyUI face renders")
    args = ap.parse_args(argv)
    if args.artists:
        ap.error("--artists no longer mixes Artists into people pages; use bin\\artists-gallery.cmd")
    policy = load_policy(args.policy)
    groups = [
        category
        for category in policy["categoryOrder"]
        if category != "Artists"
    ]
    if context is not None:
        cfg, st, work, cache, space = context
        domains.require_general_space(space)
        rend = None
    elif space is None:
        cfg, st, work, cache, space = likeness.build(types.SimpleNamespace(
            root=args.root, cache=args.cache, embedder=None, policy=args.policy,
        ))
        rend = None if args.no_renders else likeness.Renders(cfg, cache, likeness.Embedder(), st, space)
    else:
        domains.require_general_space(space)
        cfg, st, work = space.cfg, space.st, space.work
        rend = None if args.no_renders else getattr(space, "renders", None)
    reports = cw.storage_root(cfg, "reports", root=work)
    out = cw.storage_output_path(cfg, "reports", args.out or "library", root=work)
    out.mkdir(parents=True, exist_ok=True)
    with verification_reads.session(work, label="Overview inputs", reuse=context is not None):
        rows = collect(cfg, st, work, space, groups, rend=rend, policy=policy)
        provenance_sources = [
            (photo["path"], photo_id_from_name(photo["name"]))
            for row in rows for photo in row["gallery_photos"]
        ]
        if provenance is None:
            provenance = preparation_provenance.build_index(work, out, provenance_sources, "general")
        history = provenance.history_html().encode("utf-8")
        for row in rows:
            for photo in row["gallery_photos"]:
                photo["preparationEvidence"] = provenance.evidence(
                    photo["path"], photo_id_from_name(photo["name"]),
                )
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    pairing_dir = reports / "comparisons" / "pairings"
    pairing_dir.mkdir(parents=True, exist_ok=True)
    pairing_report = pairing_dir / "angel-prospect-candidates.md"
    pairing_report.write_text(render_pairing_report(rows, stamp), encoding="utf-8")
    identity_report = out / "identity-rankings.md"
    identity_report.write_text(render_identity_report(rows, stamp), encoding="utf-8")
    report_href = pathlib.Path("..") / "comparisons" / "pairings" / pairing_report.name if out == reports / "library" else pathlib.Path(os.path.relpath(pairing_report, out))
    gallery_chrome.publish_banner(reports)
    (out / "people_gallery.html").write_text(
        render_html(
            rows, stamp, counts, report_href.as_posix(), thumbnail_dir=out,
            identity_report_href=identity_report.name, policy=policy,
            reports_prefix=gallery_chrome.reports_prefix(out, reports),
            section_links=gallery_chrome.configured_sections(work, cfg),
        ),
        encoding="utf-8",
    )
    (out / "people_gallery.md").write_text(render_md(rows, stamp, counts, out / "people_gallery_review_files", "people_gallery.html",
                                                     pairing_report_href=report_href.as_posix(),
                                                     identity_report_href=identity_report.name,
                                                     sections=[
                                                         (category, "Artists' people" if category == "Artists" else category)
                                                         for category in policy["categoryOrder"]
                                                     ]), encoding="utf-8")
    generated = {name: (out / name).read_bytes()
                 for name in ("people_gallery.html", "people_gallery.md", "identity-rankings.md")}
    catalog = load_catalog(path_for_root(work))
    sources = [
        (photo_id_from_name(photo.name), photo)
        for _, folder in likeness.library_people(cfg, st, work)
        for bucket in ("gallery", "review")
        for photo in originals.images(folder / bucket)
    ]
    generated.update(group_views.publish(catalog, sources, out, source_root=work))
    generated.update(fictional_relationships.publish(
        catalog, out, library_root=work,
        reports_prefix=gallery_chrome.reports_prefix(out, reports),
        section_links=gallery_chrome.configured_sections(work, cfg),
    ))
    (out / "intake_runs.html").write_bytes(history)
    generated["intake_runs.html"] = history
    for row in rows:
        for photo in row["gallery_photos"]:
            generated[photo["thumbnail"]] = photo["thumb"]
            generated[photo["thumbnail_head"]] = photo["thumb_head"]
    report_assets.record(out, generated)
    size_mb = (out / "people_gallery.html").stat().st_size / 1e6
    print(f"people gallery: {len(rows)} people ({', '.join(f'{v} {k}' for k, v in counts.items())}); chosen photos {sum(r['chosen'] for r in rows)}, best guesses {sum(1 for r in rows if not r['chosen'] and r['score'] is not None)}")
    print(f"  {out / 'people_gallery.html'}  ({size_mb:.1f} MB, thumbnails in people_gallery_review_files)\n  {out / 'people_gallery.md'}  (uses the shared people_gallery_review_files cache)")
    print(f"  {pairing_report}")
    print(f"  {identity_report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
