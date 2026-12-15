"""Shared HTML rendering helpers for SIMPLE recap pages, plus the rebase-recap.cmd entry point.

normal_recap.py builds recap and audit pages from saved SIMPLE receipts and reuses the helpers here: path/bucket
parsing, change and placement classification, score text, person/photo/destination links, identity continuity, flow,
comparison and every-photo sections, page STYLE and atomic report writes. Nothing here changes library files.

Usage: rebase-recap.cmd SIMPLE-RECEIPT.json [--dry-run | --apply | --check] (normal_recap.py options follow).
Saved legacy sandbox-rebase run directories (RUN-DIR with run.json) are retired and are no longer rendered.
"""

import collections
import hashlib
import html
import os
import pathlib
import sys
import urllib.parse

if not __package__:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

CAST = ("Angels", "Sisters")
MULTIFACE_NOTE = (
    "<p class=muted>Saved 2+ faces labels reflect the detector's observations. "
    "Detector observations are not confirmed people counts; inspect the photo before deciding. "
    "The saved label and quality hold are unchanged.</p>"
)
SIMPLE_ONLY = ("recap photo helpers render SIMPLE receipt data only (normalReport); "
               "legacy sandbox-rebase run rendering is retired")
NOT_A_RECEIPT = ("rebase-recap: expected a SIMPLE receipt JSON as the first argument, e.g. "
                 "rebase-recap.cmd RECEIPT.json [--apply | --check]. Saved legacy sandbox-rebase run "
                 "directories (RUN-DIR with run.json) are retired and are no longer rendered.")


def person_and_bucket(relative):
    """("Angels/Camaris", "gallery") for Angels/Camaris/gallery/x.jpg; ("Various", "review") for Various/review/x."""
    parts = pathlib.PurePosixPath(relative).parts
    for index, part in enumerate(parts[:-1]):
        if part in ("gallery", "review"):
            return "/".join(parts[:index]), part
    return "/".join(parts[:-1]), ""


def change_kind(row):
    old_person, old_bucket = person_and_bucket(row["source"])
    old_person = row.get("oldFolder") or old_person
    new_person, new_bucket = person_and_bucket(row["destination"])
    if old_person != new_person:
        return "moved-to-review" if new_bucket == "review" else "moved"
    if old_bucket != new_bucket:
        return "to-review" if new_bucket == "review" else "from-review"
    if row["source"] != row["destination"]:
        old_path = pathlib.PurePosixPath(row["source"])
        new_path = pathlib.PurePosixPath(row["destination"])
        if old_path.stem != new_path.stem:
            return "renamed"
        if old_path.suffix.lower() != new_path.suffix.lower():
            return "converted"
        return "path-changed"
    return "stayed"


def _placement_kind(source, destination, old_person, new_person, old_bucket, new_bucket):
    source_path = pathlib.PurePosixPath(source)
    destination_path = pathlib.PurePosixPath(destination)
    if old_person != new_person and old_bucket != new_bucket:
        return "Identity move and Review transition"
    if old_person != new_person:
        return "Identity move"
    if old_bucket != new_bucket:
        return "Review transition"
    if source == destination:
        return "No change"
    changes = []
    if source_path.stem != destination_path.stem:
        changes.append("Rename")
    if source_path.suffix.lower() != destination_path.suffix.lower():
        changes.append("Format conversion")
    if changes:
        return " + ".join(changes)
    return "Path change"


def _href(target, out_dir):
    try:
        relative = os.path.relpath(target, out_dir).replace(os.sep, "/")
    except ValueError:
        return pathlib.Path(os.path.abspath(target)).as_uri()
    return urllib.parse.quote(relative, safe="/._-~")


def _score(value):
    return "" if value is None else f"{value:.3f}"


def _score_text(value):
    return "unavailable (not recorded)" if value is None else _score(value)


def _cast_reference_table(references, data, out_dir):
    if not isinstance(references, list) or not references:
        return '<span class=muted>unavailable (not recorded)</span>'
    items = [item for item in references if isinstance(item, dict) and item.get("folder")][:3]
    if not items:
        return '<span class=muted>unavailable (not recorded)</span>'
    return '<ol>' + "".join(
        f'<li>{_person_link(str(item["folder"]), data, out_dir)}: '
        f'<span class="score-badge {_score_class(item.get("score"), data)}">'
        f'{_score_text(item.get("score"))}</span></li>' for item in items
    ) + '</ol>'


def _final_cast_by_source(data):
    audit = data.get("finalMembershipAudit")
    if not isinstance(audit, dict):
        return {}
    return {item["source"]: item["castReferences"] for item in audit.get("rows", [])
            if isinstance(item, dict) and item.get("source") and "castReferences" in item}


def _score_class(value, data):
    bands = data.get("scoreBands")
    if value is None or not isinstance(bands, dict):
        return ""
    for band in ("green", "yellow", "orange"):
        minimum = bands.get(band, {}).get("minimum")
        if isinstance(minimum, (int, float)) and value >= minimum:
            return f"score-{band}"
    return "score-red"


def _anchor(prefix, value):
    digest = hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:12]
    return f"{prefix}-{digest}"


def _working_target(relative, data):
    raw = str(relative)
    path = pathlib.PurePosixPath(raw)
    if not raw or path.is_absolute() or "\\" in raw or ".." in path.parts:
        return None
    root = pathlib.Path(data["workingRoot"]).resolve()
    target = root.joinpath(*path.parts)
    try:
        target.resolve().relative_to(root)
    except (OSError, ValueError):
        return None
    return target


def _safe_link(target, label, out_dir, *, new_tab=False):
    href = html.escape(_href(target, out_dir), quote=True)
    attrs = ' target="_blank" rel="noopener noreferrer"' if new_tab else ""
    return f'<a href="{href}"{attrs}>{html.escape(label)}</a>'


def _detail_link(anchor, label):
    return (f'<a href="#{html.escape(anchor, quote=True)}" target="_blank" rel="noopener noreferrer">'
            f'{html.escape(label)}</a>')


def _person_link(person, data, out_dir, *, bucket=None):
    person = str(person or "")
    label = html.escape(person or "not recorded")
    if person == "_duplicates" and data.get("duplicateArchives"):
        return _detail_link("content-archives" if data.get("contentArchives") else "collisions", person)
    valid = data.setdefault("_person_path_validity", {})
    if person not in valid:
        valid[person] = _working_target(person, data) is not None
    if not valid[person]:
        return label
    if "_person_folders" not in data:
        data["_person_folders"] = {row["newPerson"] for row in data["rows"]}
        data["_old_person_folders"] = {row["oldPerson"] for row in data["rows"]}
        data["_gallery_person_folders"] = {
            row["newPerson"] for row in data["rows"] if row["newBucket"] == "gallery"
        }
    if person not in data["_person_folders"]:
        if person in data["_old_person_folders"]:
            return _detail_link(_anchor("continuity", person), person)
        return label
    if data["status"] != "applied":
        if person.startswith(CAST):
            anchor = _anchor("cast", person)
        elif person in data["_gallery_person_folders"] and not person.startswith("Various"):
            anchor = _anchor("id", person)
        else:
            anchor = "review"
        return _detail_link(anchor, person)
    if "_review_page" not in data:
        library = pathlib.Path(data.get("libraryRoot", pathlib.Path(data["workingRoot"]) / "_reports" / "library"))
        review = library / "people_gallery_review.html"
        data["_review_page"] = (review, review.is_file())
    review, available = data["_review_page"]
    if not available:
        return label + ' <span class=muted>(Photo review unavailable)</span>'
    params = {"person": person}
    if bucket in {"gallery", "review"}:
        params["bucket"] = bucket.title()
    href = _href(review, out_dir) + "?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    return f'<a href="{html.escape(href, quote=True)}" target="_blank" rel="noopener noreferrer">{label}</a>'


def _file_verification(target, expected, data):
    """Cached SHA-256 check. SIMPLE pages deliberately never call it (photos are labelled "not rehashed");
    test_normal_recap patches it to fail loudly as a guard against reintroducing a native hash campaign."""
    if not expected:
        return "unverified"
    target = pathlib.Path(target)
    cache = data.setdefault("_sha256_cache", {})
    key = str(target.resolve())
    if key not in cache:
        try:
            cache[key] = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
        except OSError:
            cache[key] = None
    actual = cache[key]
    return "missing" if actual is None else "verified" if actual == expected else "mismatch"


def _destination_links(row, data, out_dir):
    if data.get("normalReport"):
        if data["status"] != "applied":
            source = _working_target(row["source"], data)
            link = (_safe_link(source, "Source photo (not rehashed)", out_dir, new_tab=True)
                    if source is not None and source.is_file()
                    else '<span class=muted>Source photo unavailable.</span>')
            return link + ' · <span class=muted>Planned destination; not certified installed.</span>'
        if row.get("supersededVersion"):
            return '<span class=muted>Superseded source version unavailable in current report.</span>'
        target = _working_target(row["destination"], data)
        if target is None or not target.is_file():
            return '<span class=muted>Current destination unavailable; saved movement evidence retained.</span>'
        if row.get("duplicateArchive"):
            return _safe_link(target, "Archived photo (not rehashed)", out_dir, new_tab=True)
        link = _safe_link(target, "Current photo (not rehashed)", out_dir, new_tab=True)
        if data.get("auditPageName"):
            href = data["auditPageName"] + "#photo-" + hashlib.sha256(row["destination"].encode("utf-8")).hexdigest()
            link += (' · <a href="' + html.escape(href, quote=True) + '" target="_blank" '
                     'rel="noopener noreferrer">Photo audit / scores</a>')
        return link
    raise ValueError(SIMPLE_ONLY)


def _thumb(row, data, out_dir):
    if data.get("normalReport"):
        if data["status"] == "applied" and row.get("supersededVersion"):
            return '<span class=muted>Superseded source version unavailable in current report.</span>'
        preview_run = data["status"] != "applied"
        if preview_run:
            parts = []
            source = _working_target(row["source"], data)
            if source is not None and source.is_file():
                href = html.escape(_href(source, out_dir), quote=True)
                parts.append(f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
                             f'<img class=source-photo loading="lazy" src="{href}" alt="Source photo"></a>'
                             '<br><span class=muted>Source photo (not rehashed)</span>')
            else:
                parts.append('<span class=muted>Source photo unavailable.</span>')
            prepared = row.get("preparedPreview")
            if prepared and (row.get("preparedAssetVerified") or pathlib.Path(prepared).is_file()):
                href = html.escape(_href(prepared, out_dir), quote=True)
                label = html.escape(str(row.get("preparedSelection", "unavailable")))
                verification = ("preview verified at generation" if row.get("preparedAssetVerified")
                                else "not rehashed")
                parts.append(f'<br><a href="{href}" target="_blank" rel="noopener noreferrer">'
                             f'<img class=prepared-photo loading="lazy" src="{href}" alt="Selected prepared photo"></a>'
                             f'<br><span class=muted>Selected preparation: {label} '
                             f'({verification}; not installed)</span>')
            elif prepared or row.get("preparedPreviewNote"):
                parts.append('<br><span class=muted>Selected prepared photo unavailable.</span>')
            return "".join(parts)
        target = _working_target(row["source"] if preview_run else row["destination"], data)
        if target is None or not target.is_file():
            return '<span class=muted>Current photo unavailable.</span>'
        preview = row.get("preview")
        image = (pathlib.Path(preview) if preview and pathlib.Path(preview).is_file()
                 else target)
        label = "Current photo (not rehashed)"
        return (f'<a href="{html.escape(_href(target, out_dir), quote=True)}" target="_blank" '
                f'rel="noopener noreferrer" title="{label}"><img loading="lazy" '
                f'src="{html.escape(_href(image, out_dir), quote=True)}" alt="{label}"></a>'
                f'<br><span class=muted>{label}</span>')
    raise ValueError(SIMPLE_ONLY)


def compare_runs(data, other):
    """Placement differences among safely paired source paths or unique photo IDs."""
    pairs, _, _ = _comparison_rows(data, other)
    return [(mine, theirs) for mine, theirs in pairs
            if (mine["newPerson"], mine["newBucket"]) != (theirs["newPerson"], theirs["newBucket"])]


def _comparison_rows(data, other):
    mine, theirs = list(data["rows"]), list(other["rows"])
    pairs = []
    for field in ("source", "photoId"):
        mine_counts = collections.Counter(row.get(field) for row in mine)
        their_counts = collections.Counter(row.get(field) for row in theirs)
        lookup = {row.get(field): row for row in theirs if row.get(field) and their_counts[row.get(field)] == 1}
        matched_mine, matched_theirs = set(), set()
        for row in mine:
            key = row.get(field)
            if key and mine_counts[key] == 1 and key in lookup:
                counterpart = lookup[key]
                pairs.append((row, counterpart))
                matched_mine.add(id(row))
                matched_theirs.add(id(counterpart))
        mine = [row for row in mine if id(row) not in matched_mine]
        theirs = [row for row in theirs if id(row) not in matched_theirs]
    return pairs, mine, theirs


def _same_inputs(data, other):
    def signature(value):
        rows = value["rows"]
        if not rows or any(not row.get("source") or not row.get("sha256") for row in rows):
            return None
        return sorted((row["source"], row["sha256"]) for row in rows)
    first, second = signature(data), signature(other)
    return first is not None and first == second


def _comparison_section(data, others, out_dir):
    if not others:
        return ""
    parts = ["<h2 id=compare>Compared with other runs</h2>"]
    for other in others:
        differences = compare_runs(data, other)
        pairs, added, removed = _comparison_rows(data, other)
        changed_inputs = [(mine, theirs) for mine, theirs in pairs
                          if (mine["source"], mine.get("sha256")) != (theirs["source"], theirs.get("sha256"))]
        name = pathlib.Path(other["run"]).name
        parts.append(f"<h3>{html.escape(name)} ({html.escape(other['status'])}, cast seeds "
                     f"{html.escape(other['castSeedPolicy'])}): {len(differences)} photos placed differently</h3>")
        parts.append("<p>" + ("Identical inputs verified by photo source + sha256 signature."
                              if _same_inputs(data, other) else
                              "Partial source/photo-ID comparison: inputs differ or their byte signatures are "
                              "unavailable. A shared Source manifest does not verify identical working overlays.")
                     + f" {len(pairs)} paired; {len(added)} added in this run; {len(removed)} removed from this run; "
                     f"{len(changed_inputs)} paired source/byte signatures changed.</p>")
        for label, group in (("Added in this run", added), ("Removed from this run", removed)):
            if group:
                parts.append(f"<details><summary>{label}: {len(group)}</summary><ul>" + "".join(
                    f'<li>{html.escape(row["source"])} → {html.escape(row["destination"])}</li>' for row in group
                ) + "</ul></details>")
        if changed_inputs:
            parts.append("<details><summary>Changed paired inputs</summary><ul>" + "".join(
                f'<li>{html.escape(mine["source"])} [{html.escape(str(mine.get("sha256") or "unavailable"))}] '
                f'↔ {html.escape(theirs["source"])} [{html.escape(str(theirs.get("sha256") or "unavailable"))}]</li>'
                for mine, theirs in changed_inputs
            ) + "</ul></details>")
        flows = collections.Counter(
            (mine["newPerson"], mine["newBucket"], theirs["newPerson"], theirs["newBucket"])
            for mine, theirs in differences)
        parts.append("<table><tr><th>This run</th><th>" + html.escape(name) + "</th><th>Photos</th></tr>")
        parts.extend(
            f"<tr><td>{_person_link(a, data, out_dir, bucket=ab)} ({html.escape(ab)})</td>"
            f"<td>{_safe_link(out_dir / _run_page_name(other), b, out_dir, new_tab=True)}"
            f" ({html.escape(bb)})</td><td>{count}</td></tr>"
            for (a, ab, b, bb), count in flows.most_common(60))
        parts.append("</table>")
    return "".join(parts)


def _continuity_state(old_person, rows):
    archival = any(row.get("duplicateArchive") for row in rows)
    if archival:
        rows = [row for row in rows if not row.get("duplicateArchive")]
        if not rows:
            return "duplicate archives only; no identity rename"
    destinations = {row["newPerson"] for row in rows}
    old_sources_by_target = collections.defaultdict(set)
    for row in rows:
        old_sources_by_target[row["newPerson"]].add(row["oldPerson"])
    states = []
    if len(destinations) > 1:
        states.append("split")
    merged_targets = sorted(person for person in destinations if len(old_sources_by_target[person]) > 1)
    if merged_targets:
        states.append("merged into " + ", ".join(merged_targets))
    if old_person not in destinations:
        if (len(destinations) == 1 and len(old_sources_by_target[next(iter(destinations))]) == 1
                and next(iter(destinations)) != old_person):
            states.append("one-to-one rename candidate (not ground truth)")
        else:
            states.append("emptied")
    if not states:
        states.append("name retained")
    if archival:
        states.append("duplicate copies archived")
    return "; ".join(states)


def _continuity_section(data, out_dir):
    rows = data["rows"]
    old_counts = collections.Counter(row["oldPerson"] for row in rows)
    final_gallery = collections.Counter(row["newPerson"] for row in rows if row["newBucket"] == "gallery")
    final_review = collections.Counter(row["newPerson"] for row in rows if row["newBucket"] == "review")
    archive_count = sum(bool(row.get("duplicateArchive")) for row in rows)
    archive_note = f" + {archive_count} duplicate archive(s)" if archive_count else ""
    junk_count = sum(bool(row.get("junkDisposition")) for row in rows)
    if junk_count:
        archive_note += f" + {junk_count} recoverable junk disposition(s)"
    outgoing = collections.defaultdict(list)
    for row in rows:
        outgoing[row["oldPerson"]].append(row)
    flows = collections.defaultdict(list)
    retained = collections.Counter()
    arrivals = collections.Counter()
    departures = collections.Counter()
    for row in rows:
        old, new, bucket = row["oldPerson"], row["newPerson"], row["newBucket"]
        flows[(old, new, bucket)].append(row)
        if bucket == "gallery":
            if old == new:
                retained[old] += 1
            else:
                arrivals[new] += 1
        if old != new or bucket == "review":
            departures[old] += 1
    parts = [
        "<h2 id=continuity>Identity membership and name continuity</h2>",
        f"<p>{len(rows)} source photo rows → {sum(final_gallery.values())} final Gallery + "
        f"{sum(final_review.values())} final Review{archive_note} = {len(rows)} accounted destinations. Counts are row counts, "
        "not verified identities. Saved reason text is evidence, not a continuity verdict.</p>",
        "<table><tr><th>Old identity</th><th>Old rows</th><th>Retained in Gallery</th><th>Arrivals</th>"
        "<th>Departures</th><th>Final Gallery</th><th>Final Review</th><th>Observed name flow</th></tr>",
    ]
    for person in sorted(old_counts, key=str.casefold):
        source_rows = outgoing[person]
        parts.append(
            f'<tr id="{_anchor("continuity", person)}"><td>{_person_link(person, data, out_dir)}'
            + ("<br>Final destinations: " + ", ".join(
                _person_link(target, data, out_dir) for target in sorted({r["newPerson"] for r in source_rows})
            ) if not final_gallery[person] and not final_review[person] else "")
            + "</td>"
            f"<td>{old_counts[person]}</td><td>{retained[person]}</td>"
            f"<td>{arrivals[person]}</td><td>{departures[person]}</td><td>{final_gallery[person]}</td>"
            f"<td>{final_review[person]}</td><td>{html.escape(_continuity_state(person, source_rows))}</td></tr>"
        )
    parts.append("</table><h3>Old identity → final destination counts</h3>"
                 "<table><tr><th>Old identity</th><th>Final identity / bucket</th><th>Photos</th>"
                 "<th>Saved reasons and destination links</th></tr>")
    for (old, new, bucket), group in sorted(flows.items(), key=lambda item: (-len(item[1]), item[0])):
        reasons = collections.Counter(row["reason"].split(";")[0] for row in group)
        reason_text = "; ".join(f"{html.escape(reason)} ({count})" for reason, count in reasons.most_common())
        links = _destination_links(group[0], data, out_dir)
        parts.append(f"<tr><td>{_person_link(old, data, out_dir)}</td>"
                     f"<td>{_person_link(new, data, out_dir, bucket=bucket)} ({html.escape(bucket)})</td>"
                     f"<td>{len(group)}</td><td>{reason_text}<br>{links}</td></tr>")
    parts.append("</table>")
    if data["emptiedIdentities"]:
        parts.append("<h3>Empty final identities</h3><ul>"
                     + "".join(f"<li>{_person_link(person, data, out_dir)} — no rows now land in this identity.</li>"
                               for person in data["emptiedIdentities"]) + "</ul>")
    return "".join(parts)


def _flow_section(data, out_dir):
    flows = collections.Counter((row["oldPerson"], row["newPerson"], row["newBucket"])
                                for row in data["rows"] if row["kind"] != "stayed")
    parts = ["<h2 id=flows>Where photos went</h2><table><tr><th>From</th><th>To</th><th>Count</th></tr>"]
    for (old, new, bucket), count in flows.most_common():
        target = _person_link(new, data, out_dir, bucket=bucket) + (" (review)" if bucket == "review" else "")
        parts.append(f"<tr><td>{_person_link(old, data, out_dir)}</td><td>{target}</td><td>{count}</td></tr>")
    parts.append("</table>")
    if data["emptiedIdentities"]:
        parts.append("<h3>Identities emptied by the rebase</h3><ul>"
                     + "".join(f"<li>{_person_link(p, data, out_dir)}</li>"
                               for p in data["emptiedIdentities"]) + "</ul>")
    return "".join(parts)


def _all_rows(data, out_dir):
    final_cast = _final_cast_by_source(data)
    planned = data.get("normalReport") and data["status"] != "applied"
    blocked = planned and data.get("trustedSourceAssessmentPublicationBlocked")
    change_header = "Provisional change" if blocked else "Proposed change" if planned else "Change state"
    destination_header = (
        "Provisional destination (publication blocked)" if blocked
        else "Planned destination" if planned else "Final destination"
    )
    parts = ["<h2 id=all>Every photo</h2>"
             "<p class=muted>Saved <code>bestScore</code> is the planned group-to-frozen-core match score; "
             "<code>initialBestCastScore</code> is an INITIAL per-photo comparison. Recorded audit "
             "<code>castReferences</code> are FINAL photo-to-cast comparisons against frozen FINAL cores, "
             "including leave-one-out own-cast scores (singleton own scores unavailable). "
             "They are different evidence. Missing values are explicitly unmeasured/unavailable.</p>"
             "<p><input id=filter placeholder='Filter: name, person, reason...' size=50> "
             "<label><input type=checkbox id=changed checked> changed only</label></p>",
             f"<table id=photos><tr><th>Photo</th><th>{change_header}</th><th>Before</th>"
             f"<th>{destination_header}</th>"
             + "<th>Group size</th><th>Group-to-core score</th><th>Top three per-photo cast references</th>"
             "<th>Saved reason</th></tr>"]
    if any("2+ faces" in row["reason"] for row in data["rows"]):
        parts.insert(1, MULTIFACE_NOTE)
    for row in sorted(data["rows"], key=lambda r: (r["kind"] == "stayed", r["oldPerson"], r["source"])):
        distinctions = [row["placementKind"]]
        if row["renamed"] and "Rename" not in distinctions[0]:
            distinctions.append("filename renamed")
        if row["converted"]:
            distinctions.append("format converted")
        is_final = row["source"] in final_cast
        top = final_cast[row["source"]] if is_final else row["topCast"]
        refs = ("<b>FINAL photo-to-cast references</b>" if is_final else
                "<b>INITIAL per-photo cast references</b><p class=muted>FINAL references unavailable in this run.</p>")
        refs += _cast_reference_table(top, data, out_dir)
        if top and len(top) < 3:
            refs += '<p class=muted>Remaining cast references unavailable (only partial ranking saved).</p>'
        group_size = str(row["groupSize"]) if row["groupSize"] is not None else "unavailable (not recorded)"
        detail = f'<br>{_safe_link(row["detail"], "intake", out_dir, new_tab=True)}' if row["detail"] else ""
        parts.append(
            f'<tr id="{_anchor("diagnostic-photo", row["source"])}" data-kind="{row["kind"]}">'
            f'<td class=t>{_thumb(row, data, out_dir)}{detail}</td>'
            f'<td>{html.escape("; ".join(distinctions))}</td>'
            f'<td>{_person_link(row["oldPerson"], data, out_dir)}<br>{html.escape(row["source"])}</td>'
            f'<td>{_person_link(row["newPerson"], data, out_dir, bucket=row["newBucket"])}'
            f'<br>{html.escape(row["destination"])}<br>{_destination_links(row, data, out_dir)}</td>'
            + f'<td>{html.escape(group_size)}</td><td>{_score_text(row["bestScore"])}</td>'
            f'<td>{refs}</td><td>{html.escape(row["reason"])}</td></tr>')
    parts.append("</table>")
    return "".join(parts)


STYLE = """.recap-content{max-width:1680px;margin:auto;padding:18px 24px 8px}
.recap-content>section{margin:12px 0;padding:16px 20px;background:var(--st-card);border:1px solid var(--st-line);
border-radius:var(--st-radius);box-shadow:var(--st-shadow);overflow:auto}
table{border-collapse:collapse;width:100%;margin:8px 0}td,th{border:1px solid var(--st-line);padding:6px 8px;
font-size:13px;vertical-align:top;text-align:left}th{background:var(--st-accent-soft);position:sticky;top:0;z-index:1}
.muted{color:var(--st-muted)}.warn{background:#fde2e2}.grid{display:flex;flex-wrap:wrap;gap:8px}
figure{margin:0;width:160px;font-size:12px;overflow-wrap:anywhere}figure img{width:150px;height:150px;
object-fit:cover;border:1px solid var(--st-line);border-radius:6px}
.photo-comparison{margin:12px 0}.photo-comparison img{width:110px;height:130px;object-fit:cover;border-radius:6px}
td.t img{width:80px;height:94px;object-fit:cover;border:1px solid var(--st-line)}
.recap-content img.source-photo,.recap-content img.prepared-photo{object-fit:contain}
details{margin:8px 0;padding:8px 12px;border:1px solid var(--st-line);border-radius:var(--st-radius);background:var(--st-card)}
summary{cursor:pointer;margin:4px 0;font-weight:600}.cards{display:flex;gap:10px;flex-wrap:wrap}
.summary-cards>div{border:1px solid var(--st-line);padding:8px 12px;border-radius:var(--st-radius);background:var(--st-card)}
.summary-cards b{font-size:20px;display:block}.person-nav{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.person-nav a,.destination-links a{display:inline-block;margin:2px}.paired-images{display:flex;gap:8px;min-width:280px}
.paired-images>div{display:flex;flex-direction:column;gap:3px;max-width:130px}.paired-images img{width:110px;height:110px;
object-fit:cover;border:1px solid var(--st-line);border-radius:6px}.paired-images small{overflow-wrap:anywhere}
ol{margin:0;padding-left:22px}.score-badge{white-space:nowrap}#photos td{min-width:120px}
@media(max-width:760px){.recap-content{padding:10px}.recap-content>section{padding:12px}}
"""


def _run_page_name(data):
    return f"{pathlib.Path(data['run']).name}.html"


def _write(path, text, *, newline=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8", newline=newline)
    os.replace(temporary, path)


def main(argv=None):
    """rebase-recap.cmd entry point: render a saved SIMPLE receipt through normal_recap; nothing else."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] in ("-h", "--help"):
        print(__doc__.strip() + "\n")
    elif not arguments or pathlib.Path(arguments[0]).suffix.lower() != ".json":
        print(NOT_A_RECEIPT, file=sys.stderr)
        return 2
    from tools.art.likeness_library import normal_recap

    return normal_recap.main(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
