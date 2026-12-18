"""Manual cast-slot transfers: promote, demote or swap whole identities with exact undo.

A transfer moves complete identity trees between a character slot (Angels/<Character> or
Sisters/<Character>) and the ordinary categories. Character markers (x_) stay with their slot,
person histories (z_) travel with the person and gain a dated line, retained preparation sets
follow their photos through a journal, and workflow selections are re-pointed where the root
allows it. One catalogue batch records every moved person so undo restores exact bytes.
"""
import base64
import copy
import datetime
import hashlib
import json
import pathlib
import uuid

from . import actions, cast_markers, identity_names, metadata, person_rename, retained_preparation

ACTION = "person-transferred"
STAGING_PREFIX = ".identity-transfer-"
ORDINARY = person_rename.CATEGORIES
CAST = person_rename.CAST_CATEGORIES


def _b64(data):
    return None if data is None else base64.b64encode(data).decode("ascii")


def _unb64(text):
    return None if text is None else base64.b64decode(text, validate=True)


def _active(catalog):
    return {pid: person for pid, person in catalog["people"].items() if not person.get("mergedInto")}


def _kit(kits, spec):
    category, _, character = str(spec).replace("\\", "/").partition("/")
    if category not in CAST or not character or "/" in character:
        raise ValueError(f"{spec}: a character slot is Angels/<Character> or Sisters/<Character>")
    for slug, kit in kits.items():
        if kit["category"] == category and kit["character"].casefold() == character.casefold():
            return slug, kit
    raise ValueError(f"{spec}: no {category} character kit is named {character}")


def _kit_slug(kit, kits_root):
    base = pathlib.Path(kits_root) if kits_root is not None else actions.ROOT
    if kits_root is not None:
        path = base / ("angel-primes" if kit["category"] == "Angels" else "") / kit["kit"]
    else:
        path = base / kit["kit"]
    return json.loads(path.read_text(encoding="utf-8"))["slug"]


def _slot(root, catalog, kits, spec, kits_root):
    slug, kit = _kit(kits, spec)
    folder = f"{kit['category']}/{kit['character']}"
    holders = [pid for pid, person in _active(catalog).items() if person["folder"].casefold() == folder.casefold()]
    if len(holders) > 1:
        raise ValueError(f"{folder}: more than one catalogue identity holds this slot")
    path = pathlib.Path(root) / kit["category"] / kit["character"]
    if not holders and path.exists():
        raise ValueError(f"{folder}: slot folder exists without a catalogue identity; register or clear it first")
    if holders and catalog["people"][holders[0]]["folder"] != folder:
        raise ValueError(f"{folder}: slot folder spelling differs from the character kit")
    marker = None
    if holders:
        markers = cast_markers._marker_files(path)
        if len(markers) > 1:
            raise ValueError(f"{folder}: more than one x_ character marker")
        if markers:
            marker = (markers[0].name, markers[0].read_bytes())
    if marker is None:
        marker = (f"x_{_kit_slug(kit, kits_root)}.txt", b"")
    return {
        "folder": folder, "category": kit["category"], "character": kit["character"],
        "holder": holders[0] if holders else None, "marker": marker,
    }


def _person(catalog, reference):
    reference = str(reference).replace("\\", "/")
    active = _active(catalog)
    if reference in active:
        matches = [reference]
    elif "/" in reference:
        matches = [pid for pid, person in active.items() if person["folder"].casefold() == reference.casefold()]
    else:
        matches = [
            pid for pid, person in active.items()
            if person["folder"].split("/")[0] in ORDINARY and reference.casefold() in (
                person["folder"].split("/", 1)[1].casefold(),
                ((person.get("names") or {}).get("currentName") or "").casefold())
        ]
    if len(matches) != 1:
        raise ValueError(f"{reference}: expected exactly one active catalogue identity, found {len(matches)}")
    pid = matches[0]
    if active[pid]["folder"].split("/")[0] not in ORDINARY:
        raise ValueError(f"{active[pid]['folder']}: only Models, Prospects or Potentials identities can be promoted")
    return pid


def _person_name(root, person):
    import people

    names = person.get("names") or {}
    name = names.get("currentName") or people.name_of(pathlib.Path(root) / person["folder"])
    if not name and person["folder"].split("/")[0] in ORDINARY:
        name = person["displayName"]
    if not name or not person_rename.valid_name(name):
        raise ValueError(f"{person['folder']}: the person has no usable recorded name; rename it first")
    return name


def _supported_count(catalog, pid):
    return sum(
        1 for photo in catalog["photos"].values()
        if (photo.get("membership") or {}).get("personId") == pid
        and photo["membership"].get("status") == "supported"
    )


def demotion_category(rules, count):
    """Ordinary category whose usable-photo range holds ``count``; below every minimum uses the lowest rule."""
    for rule in rules:
        maximum = rule.get("maximumUsablePhotos")
        if rule["minimumUsablePhotos"] <= count and (maximum is None or count <= maximum):
            return rule["category"], None
    lowest = min(rules, key=lambda rule: rule["minimumUsablePhotos"])
    return lowest["category"], (
        f"{count} supported photo(s) is below every category minimum; returning to {lowest['category']}")


def _history_edit(root, person, name, line):
    import people

    folder = pathlib.Path(root) / person["folder"]
    found = people.find(folder)
    if found is None:
        relative = f"gallery/z_{people.slug(name)}.txt"
        return relative, None, f"name: {name}\n{line}\n".encode("utf-8")
    before = found.read_bytes()
    newline = b"\r\n" if b"\r\n" in before else b"\n"
    separator = b"" if not before or before.endswith((b"\n", b"\r")) else newline
    return found.relative_to(folder).as_posix(), before, before + separator + line.encode("utf-8") + newline


def _marker_edits(root, folder, keep=None):
    """Delete every x_ marker carried in a leaving tree; add ``keep`` (name, bytes) for the arriving slot."""
    path = pathlib.Path(root) / folder
    edits = [(marker.name, marker.read_bytes(), None) for marker in cast_markers._marker_files(path)]
    if keep is not None:
        edits = [edit for edit in edits if edit[0] != keep[0]]
        existing = path / keep[0]
        if existing.is_file():
            if existing.read_bytes() != keep[1]:
                edits.append((keep[0], existing.read_bytes(), keep[1]))
        else:
            edits.append((keep[0], None, keep[1]))
    return edits


def _photo_files(folder):
    for bucket in ("gallery", "review"):
        directory = folder / bucket
        if directory.is_dir():
            for path in sorted(directory.iterdir()):
                if path.is_file() and metadata.photo_id_from_name(path.name):
                    yield path


def _retained(root, moves):
    """Plan journal transfers for every retained set; refuse owners holding anything else."""
    root = pathlib.Path(root).resolve()
    transfers = []
    vacated = {move["source"] for move in moves}
    for move in moves:
        source = root / move["source"]
        planned = []
        for photo in _photo_files(source):
            relative = photo.relative_to(root).as_posix()
            if not retained_preparation.claims_photo(root, relative):
                continue
            destination = f"{move['destination']}/{photo.relative_to(source).as_posix()}"
            transfer = retained_preparation.plan_transfer(root, relative, destination)
            if transfer is None:
                raise ValueError(f"{relative}: retained preparation disappeared during transfer planning")
            planned.append(transfer)
        prefix = retained_preparation._processing_prefix(root)
        owner = retained_preparation._safe(root, f"{prefix}/{move['source']}")
        if owner.exists():
            expected = {row["source"] for transfer in planned for row in transfer["files"]}
            actual = set()
            for path in owner.rglob("*"):
                relative = path.relative_to(root).as_posix()
                retained_preparation._safe(root, relative)
                if path.is_file():
                    actual.add(relative)
                elif not path.is_dir():
                    raise ValueError(f"{relative}: unsupported retained preparation entry")
            if actual != expected:
                raise ValueError(
                    f"{move['source']}: retained preparation holds historical or unowned files; transfer held")
        target = retained_preparation._safe(root, f"{prefix}/{move['destination']}")
        if planned and target.exists() and move["destination"] not in vacated:
            raise ValueError(f"{move['destination']}: retained preparation destination owner already exists")
        transfers.extend(planned)
    retained_preparation.validate_transfers(root, transfers)
    return transfers


def _candidate(root, catalog, pid, folder):
    """Highest own-score supported core Gallery photo with a padded derivative; None when unavailable."""
    from . import derivatives

    path = pathlib.Path(root) / folder
    gallery = path / "gallery"
    if not gallery.is_dir():
        return None
    ranked = []
    for photo in sorted(gallery.iterdir()):
        photo_id = metadata.photo_id_from_name(photo.name) if photo.is_file() else None
        record = catalog["photos"].get(photo_id) if photo_id else None
        membership = (record or {}).get("membership") or {}
        if membership.get("personId") != pid or membership.get("status") != "supported" or not membership.get("coreUse"):
            continue
        scaled = path / derivatives.relative_target(pathlib.Path("gallery") / photo.name, "padded")
        if not scaled.is_file():
            continue
        score = (record.get("protectionProvenance") or {}).get("ownScore")
        ranked.append((-(score if isinstance(score, (int, float)) else -1.0), photo.name, photo_id, scaled))
    if not ranked:
        return None
    _score, name, photo_id, scaled = min(ranked)
    return {"name": name, "photoId": photo_id, "scaledRelative": scaled.relative_to(path).as_posix()}


def _workflow_mode(cfg, root):
    from . import cast_workflow

    root = pathlib.Path(root).resolve()
    try:
        if root == pathlib.Path(actions.cw.work_root(cfg)).resolve():
            return "shared"
    except (KeyError, ValueError, TypeError):
        pass
    try:
        if cast_workflow.automatic_replacement_allowed(cfg, root):
            return "local"
    except ValueError:
        return "report"
    return "report"


def _workflow_plan(root, catalog, cfg, slots, mode):
    """Selection changes per changed slot; ``slots`` maps slot folder -> (new holder id, tree source folder)."""
    from . import cast_workflow

    notes, changes = [], []
    effective = cast_workflow.effective_for_root(cfg, root) if mode == "local" else cfg
    for folder, (pid, source) in sorted(slots.items()):
        hero = folder.split("/", 1)[1]
        current = effective.get("photos", {}).get(hero)
        flows = {
            flow: spec["photos"][hero] for flow, spec in effective.get("flows", {}).items()
            if hero in (spec.get("photos") or {})
        }
        if current is None and not flows:
            notes.append(f"{hero}: no configured workflow selection")
            continue
        candidate = _candidate(root, catalog, pid, source) if pid else None
        if candidate is None:
            notes.append(f"{hero}: {'empty slot' if pid is None else 'no supported core photo with a padded copy'}; "
                         "workflow selection left unchanged")
            changes.append({"hero": hero, "folder": folder, "candidate": None, "current": current, "flows": flows})
            continue
        after = pathlib.PurePosixPath(candidate["scaledRelative"]).name
        same = [flow for flow, name in flows.items()
                if current is not None and actions.cw.photo_key(name) == actions.cw.photo_key(current)]
        for flow in sorted(set(flows) - set(same)):
            notes.append(f"{hero}: flow {flow} uses a different photo; review it after the transfer")
        changes.append({
            "hero": hero, "folder": folder, "candidate": candidate, "current": current,
            "flows": {flow: flows[flow] for flow in same}, "after": after,
        })
        if mode == "report":
            notes.append(f"{hero}: suggested workflow photo {after} (currently {current}); "
                         "this root cannot change workflow selections, so choose it with bin\\inputs.cmd if wanted")
        else:
            notes.append(f"{hero}: workflow photo {current} -> {after} ({mode})")
        if mode == "shared" and same:
            notes.append(f"{hero}: flow input(s) {', '.join(sorted(same))} keep their framed photo; "
                         f"refresh with bin\\inputs.cmd after the transfer")
    return changes, notes


def _local_selection_bytes(cfg, root, changes):
    from . import cast_workflow

    relative, path = cast_workflow._selection_path(cfg, root)
    before = path.read_bytes() if path.exists() else None
    base = cast_workflow._selection_base_config(cfg)
    previous = json.loads(before.decode("utf-8"))["selections"] if before else []
    records = {(row["hero"].casefold(), (row["flow"] or "").casefold()): row for row in previous}
    for change in changes:
        hero = change["hero"]
        for key in [key for key in records if key[0] == hero.casefold()]:
            del records[key]
        candidate = change["candidate"]
        if candidate is None:
            continue
        photo_path = f"{change['folder']}/gallery/{candidate['name']}"
        for flow in ([None] if change["current"] is not None else []) + sorted(change["flows"]):
            records[(hero.casefold(), (flow or "").casefold())] = {
                "hero": hero, "flow": flow, "base": cast_workflow._scope_photos(base, hero, flow)[hero],
                "after": change["after"], "photoId": candidate["photoId"], "photoPath": photo_path,
                "sha256": None,
            }
    return relative, before, records, base


def _finish_local(root, cfg, relative, records, base):
    from . import cast_workflow, normal_transaction

    for row in records.values():
        if row["sha256"] is None:
            row["sha256"] = metadata.content_sha256(normal_transaction.safe(root, row["photoPath"]))
    data = {
        "schemaVersion": 1, "baseConfigSha256": cast_workflow._selection_config_hash(base),
        "selections": [records[key] for key in sorted(records)],
    }
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")


def plan(root, catalog, cfg, rules, *, promote=None, to=None, demote=None, swap=None, kits_root=None, today=None):
    """Build a preview: moves with exact edits, catalogue updates and workflow selection changes."""
    root = pathlib.Path(root).resolve()
    kits = cast_markers.character_kits(kits_root)
    day = (today or datetime.date.today()).isoformat()
    moves, notes, updates = [], [], {}
    slot_changes = {}

    def demotion(slot):
        pid = slot["holder"]
        person = catalog["people"][pid]
        name = _person_name(root, person)
        category, warning = demotion_category(rules, _supported_count(catalog, pid))
        if warning:
            notes.append(f"{name}: {warning}")
        destination = f"{category}/{name}"
        line = f"{day} returned from {slot['folder']} to {destination}"
        return pid, name, destination, line

    if promote is not None:
        if not to:
            raise ValueError("--promote requires --to Angels/<Character> or Sisters/<Character>")
        slot = _slot(root, catalog, kits, to, kits_root)
        pid = _person(catalog, promote)
        source = catalog["people"][pid]["folder"]
        if slot["holder"]:
            holder, name, destination, line = demotion(slot)
            moves.append({"personId": holder, "source": slot["folder"], "destination": destination,
                          "historyName": name, "historyLine": line, "keepMarker": None, "role": "demoted"})
        moves.append({
            "personId": pid, "source": source, "destination": slot["folder"],
            "historyName": _person_name(root, catalog["people"][pid]),
            "historyLine": f"{day} promoted to {slot['folder']} from {source}",
            "keepMarker": slot["marker"], "role": "promoted", "slot": slot,
        })
        slot_changes[slot["folder"]] = (pid, source)
    elif demote is not None:
        slot = _slot(root, catalog, kits, demote, kits_root)
        if not slot["holder"]:
            raise ValueError(f"{slot['folder']}: slot is empty")
        holder, name, destination, line = demotion(slot)
        moves.append({"personId": holder, "source": slot["folder"], "destination": destination,
                      "historyName": name, "historyLine": line, "keepMarker": None, "role": "demoted"})
        slot_changes[slot["folder"]] = (None, None)
    elif swap is not None:
        first, second = (_slot(root, catalog, kits, spec, kits_root) for spec in swap)
        if first["folder"] == second["folder"]:
            raise ValueError("swap requires two different character slots")
        if not first["holder"] or not second["holder"]:
            raise ValueError("swap requires two occupied slots; use --promote or --demote for an empty slot")
        for leaving, arriving in ((first, second), (second, first)):
            pid = leaving["holder"]
            moves.append({
                "personId": pid, "source": leaving["folder"], "destination": arriving["folder"],
                "historyName": _person_name(root, catalog["people"][pid]),
                "historyLine": f"{day} swapped from {leaving['folder']} to {arriving['folder']}",
                "keepMarker": arriving["marker"], "role": "swapped", "slot": arriving,
            })
            slot_changes[arriving["folder"]] = (pid, leaving["folder"])
    else:
        raise ValueError("choose --promote, --demote or --swap")

    sources = {move["source"] for move in moves}
    moved_ids = [move["personId"] for move in moves]
    for move in moves:
        destination = move["destination"]
        if destination.split("/")[0] in ORDINARY:
            if not person_rename.valid_name(destination.split("/", 1)[1]):
                raise ValueError(f"{destination}: unsafe folder name")
            person_rename._check_name_available(root, catalog, destination.split("/", 1)[1], moved_ids)
        if (root / destination).exists() and destination not in sources:
            raise ValueError(f"{destination}: destination folder already exists")
        source_path = person_rename._folder(root, move["source"])
        if not source_path.is_dir():
            raise ValueError(f"{move['source']}: identity folder is missing")
        move["beforeTreeSha256"] = person_rename.tree_hash(source_path)
        person = catalog["people"][move["personId"]]
        history = _history_edit(root, person, move["historyName"], move["historyLine"])
        edits = _marker_edits(root, move["source"], move["keepMarker"])
        edits = [edit for edit in edits if edit[0] != history[0]] + [history]
        move["edits"] = edits
        updated = copy.deepcopy(person)
        names = identity_names.snapshot(person, root / person["folder"], catalog=catalog)
        if names:
            updated["names"] = names
        updated["folder"] = destination
        updated["folderHistory"] = [*person.get("folderHistory", []), move["source"]]
        if destination.split("/")[0] in CAST:
            slot = move["slot"]
            updated["displayName"] = slot["character"]
            updated["cast"] = {
                "category": slot["category"], "character": slot["character"],
                "markerSHA256": hashlib.sha256(slot["marker"][1]).hexdigest(),
                "runId": "pending",
            }
        else:
            updated["displayName"] = destination.split("/", 1)[1]
            updated.pop("cast", None)
        updates[move["personId"]] = updated
    for move in moves:
        if any(other["destination"] == move["destination"] for other in moves if other is not move):
            raise ValueError(f"{move['destination']}: two identities would share one folder")
    transfers = _retained(root, moves)
    mode = _workflow_mode(cfg, root)
    workflow, workflow_notes = _workflow_plan(root, catalog, cfg, slot_changes, mode)
    return {
        "root": root, "moves": moves, "updates": updates, "notes": notes + workflow_notes,
        "transfers": transfers, "workflowMode": mode, "workflow": workflow,
    }


def describe(planned):
    lines = []
    for move in planned["moves"]:
        lines.append(f"{move['role']:9} {move['source']} -> {move['destination']}")
        for path, before, after in move["edits"]:
            action = "create" if before is None else "delete" if after is None else "update"
            lines.append(f"          {action} {path}")
    if planned["transfers"]:
        lines.append(f"retained preparation sets moved: {len(planned['transfers'])}")
    lines.extend(f"note: {note}" for note in planned["notes"])
    return lines


def _apply_edits(folder, edits, *, reverse=False):
    for path, before, after in edits:
        if reverse:
            before, after = after, before
        target = folder / pathlib.PurePosixPath(path)
        current = target.read_bytes() if target.exists() else None
        if current != before:
            raise ValueError(f"{target}: file changed since planning")
        if after is None:
            target.unlink()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(after)


def _execute(root, moves, token, *, reverse=False):
    """Evacuate every source to private staging, edit, then place; reverse each step on failure."""
    root = pathlib.Path(root).resolve()
    staging = root / f"{STAGING_PREFIX}{token}"
    if staging.exists():
        raise ValueError(f"{staging}: transfer staging already exists")
    done = []
    try:
        staging.mkdir()
        done.append(("staging", staging))
        for index, move in enumerate(moves):
            source = root / (move["destination"] if reverse else move["source"])
            expected = move["afterTreeSha256"] if reverse else move["beforeTreeSha256"]
            if person_rename.tree_hash(source) != expected:
                raise ValueError(f"{source}: identity tree changed since planning")
            stage = staging / str(index)
            source.rename(stage)
            done.append(("evacuated", source, stage))
        for index, move in enumerate(moves):
            stage = staging / str(index)
            _apply_edits(stage, move["edits"], reverse=reverse)
            done.append(("edited", stage, move["edits"]))
            digest = person_rename.tree_hash(stage)
            if reverse and digest != move["beforeTreeSha256"]:
                raise ValueError(f"{move['source']}: restored identity tree differs from its original")
            if not reverse:
                move["afterTreeSha256"] = digest
        for index, move in enumerate(moves):
            stage = staging / str(index)
            destination = root / (move["source"] if reverse else move["destination"])
            if destination.exists():
                raise ValueError(f"{destination}: destination appeared during transfer")
            destination.parent.mkdir(parents=True, exist_ok=True)
            stage.rename(destination)
            done.append(("placed", stage, destination))
        staging.rmdir()
        done.pop(0)
    except (OSError, ValueError) as exc:
        failures = []
        for step in reversed(done):
            try:
                if step[0] == "placed":
                    step[2].rename(step[1])
                elif step[0] == "edited":
                    _apply_edits(step[1], step[2], reverse=not reverse)
                elif step[0] == "evacuated":
                    step[2].rename(step[1])
                elif step[0] == "staging":
                    step[1].rmdir()
            except (OSError, ValueError) as restore:
                failures.append(f"{step[0]}: {restore}")
        if failures:
            raise OSError(f"transfer failed ({exc}); rollback also failed: {'; '.join(failures)}") from exc
        raise


def _newest_active(catalog):
    undone = {action["undoes"] for action in catalog["actions"] if action["type"] == "action-undone"}
    groups = {}
    for action in catalog["actions"]:
        if action["type"] != "action-undone" and action.get("batchId"):
            groups.setdefault(action["batchId"], []).append(action)
    active = [batch for batch, rows in groups.items() if any(row["id"] not in undone for row in rows)]
    return (active[-1] if active else None), groups, undone


def _backup(root, cfg, batch_id, planned, *, reverse=False, extra=()):
    import library_backup

    catalogue = metadata.path_for_root(root)
    sources = [("likeness-catalogue", catalogue)] if catalogue.is_file() else []
    for index, move in enumerate(planned["moves"]):
        folder = root / (move["destination"] if reverse else move["source"])
        for number, (path, before, after) in enumerate(move["edits"]):
            if (after if reverse else before) is not None:
                sources.append((f"identity-{index}-file-{number}", folder / pathlib.PurePosixPath(path)))
    for label, path in extra:
        if pathlib.Path(path).is_file():
            sources.append((label, path))
    return library_backup.create_backup(
        root, stamp=f"likeness-actions-{batch_id}", apply=True, scoped_sources=sources,
        recovery={
            "type": ACTION, "batchId": batch_id, "reverse": reverse,
            "note": "Identity trees move intact via private staging; only markers, histories, "
                    "retained-set paths, workflow selections and catalogue bytes change.",
            "members": [{
                "personId": move["personId"], "source": move["source"], "destination": move["destination"],
                "beforeTreeSha256": move["beforeTreeSha256"],
            } for move in planned["moves"]],
        },
    )


def apply(planned, catalog, cfg, *, backup_fn=None, save_fn=None, repoint_fn=None):
    """Back up, move, re-point and save one batch; restore everything on failure."""
    root = planned["root"]
    batch_id = "batch_" + uuid.uuid4().hex
    guard = actions._catalog_guard(root, catalog)
    selection = None
    if planned["workflowMode"] == "local":
        selection = _local_selection_bytes(cfg, root, planned["workflow"])
    extra = []
    if selection is not None:
        from . import normal_transaction

        extra.append(("workflow-selection", normal_transaction.safe(root, selection[0])))
    elif planned["workflowMode"] == "shared":
        extra.append(("workspaces", actions.ROOT / "workflows" / "workspaces.json"))
    backup = backup_fn(root, cfg, batch_id) if backup_fn else _backup(root, cfg, batch_id, planned, extra=extra)
    actions._revalidate_catalog(guard, catalog)
    retained_preparation.validate_transfers(root, planned["transfers"])

    journal = actions._retained_journal(root, batch_id, cfg) if planned["transfers"] else None
    journal_data = {"batchId": batch_id, "status": "applied", "transfers": planned["transfers"]}
    if journal:
        if journal.exists():
            raise ValueError("retained transfer journal already exists")
        actions._write_retained_journal(journal, {**journal_data, "status": "prepared"})
    token = batch_id[6:]
    moved = False
    selection_written = repointed = None
    transfers_done = []
    try:
        _execute(root, planned["moves"], token)
        moved = True
        for transfer in planned["transfers"]:
            retained_preparation.execute_transfer(root, transfer)
            transfers_done.append(transfer)
        workflow = None
        if selection is not None:
            relative, before, records, base = selection
            after = _finish_local(root, cfg, relative, records, base)
            from . import normal_transaction

            target = normal_transaction.safe(root, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(after)
            selection_written = (target, before)
            workflow = {"mode": "local", "path": relative, "beforeBase64": _b64(before), "afterBase64": _b64(after)}
        elif planned["workflowMode"] == "shared":
            renames = _shared_renames(root, planned)
            if renames:
                (repoint_fn or actions.cw.repoint_photos)(
                    cfg, {hero: (old, root / new) for hero, (old, _old_path, new) in renames.items()}, False)
                repointed = renames
                workflow = {"mode": "shared", "renames": [
                    {"hero": hero, "before": old, "beforePath": old_path, "afterPath": new}
                    for hero, (old, old_path, new) in sorted(renames.items())]}
        updated = _catalog_after(catalog, planned, batch_id, workflow)
        metadata.validate_catalog(updated)
        if journal:
            actions._write_retained_journal(journal, journal_data)
        (save_fn or metadata.save_catalog)(updated)
    except (OSError, ValueError) as exc:
        failures = []
        if repointed:
            try:
                _restore_shared(root, cfg, repointed, repoint_fn)
            except (OSError, ValueError) as restore:
                failures.append(f"workflow: {restore}")
        if selection_written:
            target, before = selection_written
            try:
                if before is None:
                    target.unlink()
                else:
                    target.write_bytes(before)
            except OSError as restore:
                failures.append(f"selection: {restore}")
        # Trees return first: a retained set verifies against its photo at the restored path.
        if moved:
            try:
                _execute(root, planned["moves"], token + "-rollback", reverse=True)
            except (OSError, ValueError) as restore:
                failures.append(f"trees: {restore}")
        if not failures:
            for transfer in reversed(transfers_done):
                try:
                    retained_preparation.execute_transfer(root, transfer, reverse=True)
                except (OSError, ValueError) as restore:
                    failures.append(f"retained: {restore}")
        elif transfers_done:
            failures.append(f"retained: {len(transfers_done)} set(s) left at the destination owner")
        if journal:
            actions._write_retained_journal(
                journal, {**journal_data, "status": "rollback-failed" if failures else "rolled-back"})
        if failures:
            raise OSError(f"transfer failed ({exc}); rollback also failed: {'; '.join(failures)}; "
                          f"verified backup: {backup}") from exc
        raise
    return batch_id, backup, updated


def _shared_renames(root, planned):
    """hero -> (old configured name, old scaled path relative to root after undo, new scaled path relative to root)."""
    from . import derivatives

    renames = {}
    for change in planned["workflow"]:
        candidate = change["candidate"]
        if candidate is None or change["current"] is None:
            continue
        old_path = None
        for move in planned["moves"]:
            if move["source"] != change["folder"]:
                continue
            for photo in _photo_files(root / move["destination"]):
                relative = derivatives.relative_target(pathlib.Path("gallery") / photo.name, "padded")
                if relative.name == change["current"]:
                    old_path = f"{move['source']}/{relative.as_posix()}"
        if old_path is None:
            continue
        renames[change["hero"]] = (
            change["current"], old_path, f"{change['folder']}/{candidate['scaledRelative']}")
    return renames


def _restore_shared(root, cfg, renames, repoint_fn=None):
    (repoint_fn or actions.cw.repoint_photos)(cfg, {
        hero: (pathlib.PurePosixPath(new).name, pathlib.Path(root) / old_path)
        for hero, (_old, old_path, new) in renames.items()
    }, False)


def _catalog_after(catalog, planned, batch_id, workflow):
    updated = copy.deepcopy(catalog)
    stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    for index, move in enumerate(planned["moves"]):
        pid = move["personId"]
        before = copy.deepcopy(catalog["people"][pid])
        after = copy.deepcopy(planned["updates"][pid])
        if "cast" in after:
            after["cast"]["runId"] = batch_id
        updated["people"][pid] = after
        state = {
            "beforeTreeSha256": move["beforeTreeSha256"], "afterTreeSha256": move["afterTreeSha256"],
            "edits": [{"path": path, "beforeBase64": _b64(old), "afterBase64": _b64(new)}
                      for path, old, new in move["edits"]],
            "retainedTransfers": sum(
                1 for transfer in planned["transfers"]
                if transfer["sourcePhoto"].startswith(move["source"] + "/")),
        }
        if index == 0 and workflow:
            state["workflow"] = workflow
        updated["actions"].append({
            "id": "action_" + uuid.uuid4().hex, "batchId": batch_id, "timestamp": stamp, "actor": "user",
            "type": ACTION, "photoIds": [], "personId": pid,
            "source": move["source"], "destination": move["destination"],
            "reason": f"{move['role']} by manual identity transfer",
            "beforeState": {"person": before, "photo": None},
            "afterState": {"person": after, "photo": None},
            "transferState": state,
        })
    return updated


def plan_undo(root, catalog, cfg, batch_id):
    """Rebuild the exact reverse of a transfer batch and verify nothing changed since."""
    root = pathlib.Path(root).resolve()
    newest, groups, undone = _newest_active(catalog)
    if newest is None:
        raise ValueError("there is no applied action batch to undo")
    if batch_id != newest:
        raise ValueError(f"only the newest active batch can be undone: {newest}")
    from gallery_maintenance import settled

    if settled(root).get(batch_id):
        raise ValueError(f"batch {batch_id} was settled for gallery maintenance; action undo is closed")
    rows = groups[batch_id]
    if any(row["type"] != ACTION for row in rows) or any(row["id"] in undone for row in rows):
        raise ValueError(f"batch {batch_id} is not a complete identity transfer batch")
    moves, workflow = [], None
    for row in rows:
        state = row["transferState"]
        person = catalog["people"].get(row["personId"])
        if person != row["afterState"]["person"]:
            raise ValueError(f"{row['destination']}: catalogue identity changed after the transfer")
        moves.append({
            "personId": row["personId"], "source": row["source"], "destination": row["destination"],
            "beforeTreeSha256": state["beforeTreeSha256"], "afterTreeSha256": state["afterTreeSha256"],
            "edits": [(edit["path"], _unb64(edit["beforeBase64"]), _unb64(edit["afterBase64"]))
                      for edit in state["edits"]],
            "role": "undo",
        })
        workflow = workflow or state.get("workflow")
        if person_rename.tree_hash(person_rename._folder(root, row["destination"])) != state["afterTreeSha256"]:
            raise ValueError(f"{row['destination']}: identity tree changed after the transfer")
    transfers = []
    if any(row["transferState"]["retainedTransfers"] for row in rows):
        journal = actions._retained_journal(root, batch_id, cfg)
        if not journal.exists():
            raise ValueError("retained transfer journal is missing")
        data = json.loads(journal.read_text(encoding="utf-8"))
        if data.get("batchId") != batch_id or data.get("status") != "applied":
            raise ValueError("retained transfer journal is not applied")
        transfers = data["transfers"]
        retained_preparation.validate_transfers(root, transfers, reverse=True)
    if workflow and workflow["mode"] == "local":
        from . import normal_transaction

        target = normal_transaction.safe(root, workflow["path"])
        if (target.read_bytes() if target.exists() else None) != _unb64(workflow["afterBase64"]):
            raise ValueError("Sandbox workflow selections changed after the transfer")
    return {"root": root, "batchId": batch_id, "rows": rows, "moves": moves,
            "transfers": transfers, "workflow": workflow}


def undo(reverse, catalog, cfg, *, backup_fn=None, save_fn=None, repoint_fn=None):
    root, batch_id = reverse["root"], reverse["batchId"]
    guard = actions._catalog_guard(root, catalog)
    planned = {"moves": reverse["moves"]}
    backup = backup_fn(root, cfg, batch_id) if backup_fn else _backup(root, cfg, batch_id, planned, reverse=True)
    actions._revalidate_catalog(guard, catalog)
    updated = copy.deepcopy(catalog)
    stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    for row in reverse["rows"]:
        updated["people"][row["personId"]] = copy.deepcopy(row["beforeState"]["person"])
        updated["actions"].append({
            "id": "action_" + uuid.uuid4().hex, "timestamp": stamp, "actor": "user", "type": "action-undone",
            "photoIds": [], "personId": row["personId"], "reason": f"undid action batch {batch_id}",
            "undoes": row["id"],
        })
    metadata.validate_catalog(updated)
    token = batch_id[6:] + "-undo"
    workflow = reverse["workflow"]
    shared = None
    if workflow and workflow["mode"] == "shared":
        shared = {item["hero"]: (item["before"], item["beforePath"], item["afterPath"])
                  for item in workflow["renames"]}
    trees = False
    transfers_done = []
    try:
        _execute(root, reverse["moves"], token, reverse=True)
        trees = True
        for transfer in reversed(reverse["transfers"]):
            retained_preparation.execute_transfer(root, transfer, reverse=True)
            transfers_done.append(transfer)
        if shared:
            _restore_shared(root, cfg, shared, repoint_fn)
        if workflow and workflow["mode"] == "local":
            from . import normal_transaction

            target = normal_transaction.safe(root, workflow["path"])
            before = _unb64(workflow["beforeBase64"])
            if before is None:
                target.unlink()
            else:
                target.write_bytes(before)
        (save_fn or metadata.save_catalog)(updated)
    except (OSError, ValueError) as exc:
        failures = []
        if workflow and workflow["mode"] == "local":
            from . import normal_transaction

            try:
                normal_transaction.safe(root, workflow["path"]).write_bytes(_unb64(workflow["afterBase64"]))
            except OSError as restore:
                failures.append(f"selection: {restore}")
        if shared:
            try:
                (repoint_fn or actions.cw.repoint_photos)(cfg, {
                    hero: (old, root / new) for hero, (old, _old_path, new) in shared.items()}, False)
            except (OSError, ValueError) as restore:
                failures.append(f"workflow: {restore}")
        if trees:
            try:
                _execute(root, reverse["moves"], token + "-rollback")
            except (OSError, ValueError) as restore:
                failures.append(f"trees: {restore}")
        if not failures:
            for transfer in reversed(transfers_done):
                try:
                    retained_preparation.execute_transfer(root, transfer)
                except (OSError, ValueError) as restore:
                    failures.append(f"retained: {restore}")
        elif transfers_done:
            failures.append(f"retained: {len(transfers_done)} set(s) left at the original owner")
        if failures:
            raise OSError(f"transfer undo failed ({exc}); rollback also failed: {'; '.join(failures)}; "
                          f"verified backup: {backup}") from exc
        raise
    return backup, updated


def run(args, cfg, root, *, kits_root=None):
    """CLI entry: preview by default, --apply to execute, --undo BATCH to reverse."""
    from . import policy as likeness_policy

    root = pathlib.Path(root).resolve()
    catalog = metadata.load_catalog(metadata.path_for_root(root))
    if args.undo:
        reverse = plan_undo(root, catalog, cfg, args.undo)
        for move in reverse["moves"]:
            print(f"undo      {move['destination']} -> {move['source']}")
        if not args.apply:
            print("preview only; add --apply to undo this transfer batch")
            return 0
        backup, _updated = undo(reverse, catalog, cfg)
        print(f"undid {args.undo}; verified backup: {backup}")
        return 0
    rules = likeness_policy.load_policy(args.policy)["categoryAssignmentRules"]
    planned = plan(root, catalog, cfg, rules, promote=args.promote, to=args.to, demote=args.demote,
                   swap=args.swap, kits_root=kits_root)
    for line in describe(planned):
        print(line)
    if not args.apply:
        print("preview only; add --apply to transfer (undo with --undo BATCH)")
        return 0
    batch_id, backup, _updated = apply(planned, catalog, cfg)
    print(f"applied {batch_id}; verified backup: {backup}")
    print(f"undo: bin\\likeness.cmd transfer --undo {batch_id} --apply")
    return 0
