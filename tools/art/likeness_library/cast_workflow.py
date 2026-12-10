"""Run-local cast workflow selections and deterministic replacement plans."""
import copy
import hashlib
import json
import pathlib
import re

from . import metadata


def local_replacement_plan(cfg, proposals):
    """Bind Sandbox cast selections to eligible planned Gallery destinations."""
    from . import actions, derivatives

    if tuple(cfg.get("standardSize") or derivatives.SIZE) != derivatives.SIZE:
        raise ValueError("local workflow selections require the maintained standard derivative size")
    bindings, scopes = [], set()
    for proposal in proposals:
        owner = proposal["identity"]
        parts = pathlib.PurePosixPath(owner).parts
        if len(parts) != 2 or parts[0] not in ("Angels", "Sisters"):
            continue
        replacement = proposal["replacement"]
        if not replacement:
            raise ValueError(f"{owner}: no eligible Gallery workflow replacement")
        path = pathlib.PurePosixPath(replacement["finalPath"])
        if (len(path.parts) != 4 or path.parts[:3] != (*parts, "gallery")
                or any(part in ("", ".", "..") or "\\" in part or ":" in part for part in path.parts)
                or metadata.photo_id_from_name(path.name) != replacement["photoId"]):
            raise ValueError(f"{owner}: invalid replacement Gallery binding")
        filename = derivatives.relative_target(path, "padded").name
        same_photo = replacement["photoId"] == proposal["photoId"]
        if same_photo and (
            proposal.get("finalPath") != path.as_posix()
            or pathlib.PurePosixPath(proposal.get("currentPath", "")).parts[:3] != (*parts, "gallery")
        ):
            raise ValueError(f"{owner}: same-photo workflow rename lacks its source binding")
        for binding in actions.workflow_replacement_bindings(
            cfg, proposal["photoId"], parts[1], filename, allow_same_photo=same_photo,
        ):
            scope = (binding["hero"].casefold(), (binding["flow"] or "").casefold())
            if scope in scopes:
                raise ValueError(f"{owner}: competing workflow replacements for the same scope")
            scopes.add(scope)
            bindings.append({**binding, "photoId": replacement["photoId"], "photoPath": path.as_posix()})
    return bindings


def _selection_path(cfg, root):
    from tools.workflows import comfy_workflows
    from . import normal_transaction, sandbox

    root = pathlib.Path(root).resolve()
    if not sandbox.is_sandbox_working_path(root):
        raise ValueError("local workflow selections require Sandbox Working")
    storage = comfy_workflows.storage_root(cfg, "likeness", root)
    relative = (storage / "sandbox-workflow-selections.json").relative_to(root).as_posix()
    return relative, normal_transaction.safe(root, relative)


def _selection_config_hash(cfg):
    encoded = json.dumps(cfg, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    return hashlib.sha256(encoded).hexdigest()


def _scope_photos(cfg, hero, flow):
    photos = cfg.get("photos", {}) if flow is None else cfg.get("flows", {}).get(flow, {}).get("photos", {})
    if not isinstance(photos, dict) or hero not in photos:
        raise ValueError(f"local workflow selection scope is missing: {hero}/{flow}")
    return photos


def _selection_base_config(cfg):
    from tools.workflows import comfy_workflows
    from . import domains

    shared = comfy_workflows.load_cfg()
    for domain in ("general", "artists"):
        with domains.activate(domain, read_only=True):
            if cfg == domains.configuration(shared, comfy_workflows.PHOTO_ROOTS):
                return shared
    return cfg


def effective_local_selection(cfg, root):
    """Apply validated Sandbox-only selections without modifying shared config."""
    from . import derivatives, normal_transaction

    _, path = _selection_path(cfg, root)
    effective = copy.deepcopy(cfg)
    if not path.exists():
        return effective
    data = json.loads(path.read_text(encoding="utf-8"))
    base = _selection_base_config(cfg)
    if (not isinstance(data, dict) or data.get("schemaVersion") != 1
            or data.get("baseConfigSha256") != _selection_config_hash(base)
            or not isinstance(data.get("selections"), list)):
        raise ValueError("Sandbox workflow selections do not match the shared configuration")
    scopes = set()
    for row in data["selections"]:
        if (not isinstance(row, dict)
                or set(row) != {"hero", "flow", "base", "after", "photoId", "photoPath", "sha256"}
                or not all(isinstance(row[key], str) and row[key]
                           for key in ("hero", "base", "after", "photoId", "photoPath", "sha256"))
                or (row["flow"] is not None and (not isinstance(row["flow"], str) or not row["flow"]))
                or re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is None):
            raise ValueError("malformed Sandbox workflow selection")
        hero, flow = row["hero"], row["flow"]
        scope = (hero.casefold(), (flow or "").casefold())
        if scope in scopes:
            raise ValueError("duplicate Sandbox workflow selection scope")
        scopes.add(scope)
        parts = pathlib.PurePosixPath(row["photoPath"]).parts
        if (len(parts) != 4 or parts[0] not in ("Angels", "Sisters")
                or parts[1].casefold() != hero.casefold() or parts[2] != "gallery"
                or metadata.photo_id_from_name(parts[3]) != row["photoId"]
                or derivatives.relative_target(pathlib.PurePosixPath(row["photoPath"]), "padded").name != row["after"]):
            raise ValueError("invalid Sandbox workflow Gallery selection")
        photo = normal_transaction.safe(root, row["photoPath"])
        if not photo.is_file() or metadata.content_sha256(photo) != row["sha256"]:
            raise ValueError(f"Sandbox workflow selection photo changed or is missing: {row['photoPath']}")
        if _scope_photos(base, hero, flow)[hero] != row["base"]:
            raise ValueError("Sandbox workflow selection base changed")
        _scope_photos(effective, hero, flow)[hero] = row["after"]
    return effective


def effective_for_root(cfg, root):
    from . import sandbox

    if not sandbox.is_sandbox_working_path(root):
        return cfg
    _, path = _selection_path(cfg, root)
    if not path.exists():
        return cfg
    return effective_local_selection(cfg, root) if automatic_replacement_allowed(cfg, root) else cfg


def automatic_replacement_allowed(cfg, root):
    from tools.workflows import comfy_workflows
    from . import normal_transaction, sandbox

    if not sandbox.is_sandbox_working_path(root):
        return False
    root = pathlib.Path(root).resolve()
    if root == comfy_workflows.sandbox_work_root(cfg).resolve():
        return True
    relative = (
        comfy_workflows.storage_root(cfg, "reports", root=root).relative_to(root)
        / "library" / "universe" / "universe-manifest.json"
    ).as_posix()
    manifest = normal_transaction.safe(root, relative)
    if not manifest.exists():
        return False
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("universe manifest is malformed")
    if data.get("mode") != "snapshot":
        return False
    binding = data.get("snapshotBinding")
    if not isinstance(binding, dict):
        raise ValueError("snapshot universe selection binding is missing")
    digest = hashlib.sha256(
        json.dumps(binding, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if (data.get("kind") != "identity-universe-sandbox" or data.get("schemaVersion") != 1
            or data.get("workingRoot") != str(root) or binding.get("destination") != str(root)
            or binding.get("name") != data.get("name") or data.get("snapshotSHA256") != digest
            or data.get("localWorkflowSelections") is not True
            or binding.get("localWorkflowSelections") is not True):
        raise ValueError("snapshot universe selection binding is invalid")
    return True


def local_selection_hash(cfg, root):
    from . import sandbox

    if not sandbox.is_sandbox_working_path(root):
        return None
    _, path = _selection_path(cfg, root)
    return metadata.content_sha256(path) if path.exists() and automatic_replacement_allowed(cfg, root) else None


def stage_local_selection(cfg, root, stage, bindings):
    """Stage replacement selections for the enclosing normal transaction."""
    from . import normal_transaction

    relative, path = _selection_path(cfg, root)
    base = _selection_base_config(cfg)
    effective = effective_local_selection(cfg, root)
    previous = json.loads(path.read_text(encoding="utf-8"))["selections"] if path.exists() else []
    records = {(row["hero"].casefold(), (row["flow"] or "").casefold()): row for row in previous}
    for binding in bindings:
        hero, flow = binding["hero"], binding["flow"]
        if _scope_photos(effective, hero, flow)[hero] != binding["before"]:
            raise ValueError(f"Sandbox workflow selection changed during planning: {hero}/{flow}")
        staged = normal_transaction.safe(stage, binding["photoPath"])
        photo = staged if staged.is_file() else normal_transaction.safe(root, binding["photoPath"])
        if not photo.is_file():
            raise ValueError(f"Sandbox workflow replacement photo missing: {binding['photoPath']}")
        scope = (hero.casefold(), (flow or "").casefold())
        records[scope] = {
            "hero": hero, "flow": flow, "base": _scope_photos(base, hero, flow)[hero],
            "after": binding["after"], "photoId": binding["photoId"],
            "photoPath": binding["photoPath"], "sha256": metadata.content_sha256(photo),
        }
    for row in records.values():
        staged = normal_transaction.safe(stage, row["photoPath"])
        if staged.is_file():
            row["sha256"] = metadata.content_sha256(staged)
    data = {
        "schemaVersion": 1, "baseConfigSha256": _selection_config_hash(base),
        "selections": [records[key] for key in sorted(records)],
    }
    target = normal_transaction.safe(stage, relative)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return relative
