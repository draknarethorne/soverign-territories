"""Create a fresh, single-source Universe without running likeness processing."""

import argparse
import hashlib
import json
import os
import pathlib
import re
import stat
import sys

from tools.workflows import comfy_workflows as workflows

LIBRARY_TYPES = ("female", "male", "creature", "artist")
CHUNK_SIZE = 1024 * 1024
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,100}$")


def _linked(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return path.is_symlink() or bool(
        getattr(info, "st_file_attributes", 0)
        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    )


def _existing_directory(value, label):
    path = pathlib.Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError(f"{label} must be absolute: {path}")
    for candidate in (path, *path.parents):
        if _linked(candidate):
            raise ValueError(f"refusing linked {label}: {candidate}")
    if not path.is_dir():
        raise ValueError(f"{label} does not exist or is not a directory: {path}")
    return path.resolve(strict=True)


def _overlap(first, second):
    return first == second or first in second.parents or second in first.parents


def _parent_and_target(parent, name, protected_roots):
    parent = _existing_directory(parent, "Universe parent")
    if parent.name.casefold() != "sovereign territories universes":
        raise ValueError("Universe parent must be named Sovereign Territories Universes")
    if not isinstance(name, str) or not NAME.fullmatch(name) or name.endswith("."):
        raise ValueError(f"invalid Universe name: {name!r}")
    if name.split(".", 1)[0].casefold() in {
        "con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)),
        *(f"lpt{i}" for i in range(1, 10)),
    }:
        raise ValueError(f"reserved Universe name: {name}")
    target = parent / name
    for root in protected_roots:
        root = pathlib.Path(root).expanduser().resolve(strict=False)
        if _overlap(target, root):
            raise ValueError(f"Universe destination overlaps a protected root: {root}")
    return parent, target


def _digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(CHUNK_SIZE), b""):
            result.update(block)
    return result.hexdigest()


def _inventory(root):
    directories = []
    files = []

    def failed(error):
        raise error

    for current, names, filenames in os.walk(root, followlinks=False, onerror=failed):
        current = pathlib.Path(current)
        names.sort(key=str.casefold)
        filenames.sort(key=str.casefold)
        for name in names:
            path = current / name
            if _linked(path) or not path.is_dir():
                raise ValueError(f"refusing linked or invalid directory: {path}")
            directories.append(path.relative_to(root).as_posix())
        for name in filenames:
            path = current / name
            if _linked(path) or not path.is_file():
                raise ValueError(f"refusing linked or invalid file: {path}")
            files.append({
                "path": path.relative_to(root).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": _digest(path),
            })
    return directories, files


def _plan_digest(plan):
    payload = {key: value for key, value in plan.items() if key != "planSha256"}
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("utf-8")).hexdigest()


def preview(parent, name, library_type, source, protected_roots):
    parent, target = _parent_and_target(parent, name, protected_roots)
    if target.exists() or _linked(target):
        raise FileExistsError(f"Universe already exists: {target}")
    if library_type not in LIBRARY_TYPES:
        raise ValueError(f"library type must be one of: {', '.join(LIBRARY_TYPES)}")
    directories, files = [], []
    if source is not None:
        source = _existing_directory(source, "source")
        for root in (*protected_roots, parent):
            if _overlap(source, pathlib.Path(root).resolve(strict=False)):
                raise ValueError(f"source overlaps a protected or Universe root: {root}")
        for entry in source.iterdir():
            if _linked(entry) or not entry.is_dir():
                raise ValueError(f"source contains a top-level file or linked entry: {entry}")
        directories, files = _inventory(source)
    working = target / "Sovereign Territories Sandbox" / "Working"
    plan = {
        "schemaVersion": 1,
        "kind": "clean-universe-creation",
        "parent": str(parent),
        "name": name,
        "workingRoot": str(working),
        "source": str(source) if source is not None else None,
        "libraryType": library_type,
        "directories": directories,
        "files": files,
    }
    plan["planSha256"] = _plan_digest(plan)
    return plan


def _copy_file(source, destination, expected):
    if _linked(source) or not source.is_file():
        raise ValueError(f"source file missing or linked: {source}")
    digest = hashlib.sha256()
    count = 0
    with source.open("rb") as incoming, destination.open("xb") as outgoing:
        for block in iter(lambda: incoming.read(CHUNK_SIZE), b""):
            outgoing.write(block)
            digest.update(block)
            count += len(block)
    if count != expected["bytes"] or digest.hexdigest() != expected["sha256"]:
        raise ValueError(f"source changed while copying: {source}")
    if destination.stat().st_size != count or _digest(destination) != expected["sha256"]:
        raise ValueError(f"copied file does not match source: {destination}")


def apply(plan, approved_sha256, protected_roots, progress=None):
    if approved_sha256 != plan.get("planSha256") or approved_sha256 != _plan_digest(plan):
        raise ValueError("preview SHA-256 does not match the approved plan")
    current = preview(plan["parent"], plan["name"], plan["libraryType"], plan["source"], protected_roots)
    if current["planSha256"] != approved_sha256:
        raise ValueError("source or destination changed since preview")
    target = pathlib.Path(plan["parent"]) / plan["name"]
    target.mkdir()
    intake = pathlib.Path(plan["workingRoot"]) / "Intake"
    try:
        intake.mkdir(parents=True)
        for relative in plan["directories"]:
            (intake / pathlib.PurePosixPath(relative)).mkdir()
        if plan["source"] is not None:
            source = pathlib.Path(plan["source"])
            for index, row in enumerate(plan["files"], 1):
                relative = pathlib.PurePosixPath(row["path"])
                _copy_file(source / relative, intake / relative, row)
                if progress and (index % 25 == 0 or index == len(plan["files"])):
                    progress(index, len(plan["files"]))
            if _inventory(source) != (plan["directories"], plan["files"]):
                raise ValueError("source changed during creation")
        receipt = target / "creation.json"
        with receipt.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(plan, stream, indent=2, ensure_ascii=True)
            stream.write("\n")
    except (OSError, ValueError) as error:
        raise type(error)(f"{error}; incomplete Universe retained at {target}") from error
    return {"workingRoot": str(intake.parent), "receipt": str(receipt)}


def _safe_relative(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError(f"invalid receipt path: {value!r}")
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts) or value.startswith("/"):
        raise ValueError(f"invalid receipt path: {value!r}")
    return value


def check(parent, name, protected_roots):
    _, target = _parent_and_target(parent, name, protected_roots)
    _existing_directory(target, "Universe")
    receipt = target / "creation.json"
    if _linked(receipt) or not receipt.is_file():
        raise ValueError(f"missing or linked creation receipt: {receipt}")
    with receipt.open(encoding="utf-8") as stream:
        plan = json.load(stream)
    if not isinstance(plan, dict) or plan.get("planSha256") != _plan_digest(plan):
        raise ValueError("invalid creation receipt or SHA-256")
    working = target / "Sovereign Territories Sandbox" / "Working"
    if (plan.get("kind") != "clean-universe-creation" or plan.get("schemaVersion") != 1
            or plan.get("name") != name or not isinstance(plan.get("workingRoot"), str)
            or pathlib.Path(plan["workingRoot"]) != working
            or plan.get("libraryType") not in LIBRARY_TYPES):
        raise ValueError("creation receipt does not match this Universe")
    if not isinstance(plan.get("directories"), list) or not isinstance(plan.get("files"), list):
        raise ValueError("creation receipt must contain directory and file lists")
    intake = _existing_directory(working / "Intake", "Intake")
    expected_directories = {_safe_relative(item) for item in plan["directories"]}
    expected_files = {}
    for row in plan["files"]:
        if (not isinstance(row, dict) or set(row) != {"path", "bytes", "sha256"}
                or not isinstance(row["bytes"], int) or row["bytes"] < 0
                or not isinstance(row["sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])):
            raise ValueError("invalid file record in creation receipt")
        path = _safe_relative(row["path"])
        if path in expected_files:
            raise ValueError(f"duplicate file record in creation receipt: {path}")
        expected_files[path] = row
    if len(expected_directories) != len(plan["directories"]):
        raise ValueError("duplicate directory record in creation receipt")
    actual_directories, actual_files = _inventory(intake)
    actual = {row["path"]: row for row in actual_files}
    if (not expected_directories.issubset(actual_directories)
            or any(actual.get(path) != row for path, row in expected_files.items())):
        raise ValueError("creation snapshot differs from the copied files")
    return {
        "status": "checked",
        "workingRoot": str(working),
        "libraryType": plan["libraryType"],
        "verifiedFiles": len(expected_files),
        "additionalFiles": sorted(set(actual) - set(expected_files)),
        "additionalDirectories": sorted(set(actual_directories) - expected_directories),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True, help="existing Sovereign Territories Universes directory")
    parser.add_argument("--name", required=True, help="new Universe name")
    parser.add_argument("--library-type", choices=LIBRARY_TYPES)
    parser.add_argument("--source", help="one folder-organized originals location; omit for an empty Universe")
    parser.add_argument("--sha256", help="preview plan SHA-256, required with --apply")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="preview without writes (default)")
    mode.add_argument("--apply", action="store_true", help="create the previewed Universe")
    mode.add_argument("--check", action="store_true", help="verify the creation snapshot")
    args = parser.parse_args(argv)
    if args.check and (args.source or args.library_type or args.sha256):
        parser.error("--check uses only --parent and --name")
    if not args.check and not args.library_type:
        parser.error("--library-type is required for preview and apply")
    if args.apply and not args.sha256:
        parser.error("--apply requires the reviewed preview --sha256")
    if not args.apply and args.sha256:
        parser.error("--sha256 is only valid with --apply")
    try:
        cfg = workflows.load_cfg()
        protected = (workflows.production_root(cfg), workflows.sandbox_work_root(cfg))
        if args.check:
            print("Verifying creation snapshot...", file=sys.stderr, flush=True)
            result = check(args.parent, args.name, protected)
        else:
            print("Scanning source for the creation plan...", file=sys.stderr, flush=True)
            plan = preview(args.parent, args.name, args.library_type, args.source, protected)
            if args.apply:
                def progress(count, total):
                    print(f"Copied and verified {count}/{total} files", file=sys.stderr, flush=True)

                result = apply(plan, args.sha256, protected, progress=progress)
            else:
                result = {
                    "previewOnly": True,
                    "workingRoot": plan["workingRoot"],
                    "source": plan["source"],
                    "libraryType": plan["libraryType"],
                    "folderCount": len(plan["directories"]),
                    "sourceFolders": [path for path in plan["directories"] if "/" not in path],
                    "fileCount": len(plan["files"]),
                    "totalBytes": sum(row["bytes"] for row in plan["files"]),
                    "planSha256": plan["planSha256"],
                }
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    except (OSError, ValueError) as error:
        print(f"Universe creation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
