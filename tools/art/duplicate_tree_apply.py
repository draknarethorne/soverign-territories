"""Move a reviewed duplicate-tree plan on Windows, with an append-only receipt."""
import datetime
import hashlib
import json
import os
import pathlib
import re

import duplicate_tree as tree
from duplicates import sha

RECEIPTS = "_duplicate-receipts"
RUN_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def append(stream, event, **values):
    stream.write(json.dumps({"event": event, **values}, ensure_ascii=False) + "\n")
    stream.flush()
    os.fsync(stream.fileno())


def relative_path(value):
    path = pathlib.Path(value)
    if path.is_absolute() or path.drive or not path.parts or any(part in (".", "..") for part in path.parts):
        raise ValueError(f"unsafe relative path: {value}")
    if path.parts[0].casefold() == RECEIPTS.casefold():
        raise ValueError(f"reserved receipt path: {value}")
    return path


def validate_run_id(run_id):
    if not RUN_ID.fullmatch(run_id) or run_id in (".", ".."):
        raise ValueError("invalid run ID")


def checked_file(root, row):
    path = root / relative_path(row["path"])
    tree.checked_path(path)
    value, stat = tree.digest(path)
    if (value, stat.st_size, stat.st_mtime_ns) != (row["sha256"], row["bytes"], row["mtimeNs"]):
        raise ValueError(f"source or keeper changed: {path}")
    return path


def apply(root, destination, output, preview_sha, run_id):
    if os.name != "nt":
        raise ValueError("atomic no-overwrite move is supported only on Windows")
    validate_run_id(run_id)
    plan_path = output / "duplicates-preview.json"
    if not re.fullmatch(r"[a-fA-F0-9]{64}", preview_sha) or sha(plan_path) != preview_sha.lower():
        raise ValueError("preview SHA-256 does not match")
    if tree.report(root, destination, output, check=True) != 0:
        raise ValueError("reviewed preview no longer matches; no files moved")
    if sha(plan_path) != preview_sha.lower():
        raise ValueError("preview changed during revalidation")
    plan_bytes = plan_path.read_bytes()
    if hashlib.sha256(plan_bytes).hexdigest() != preview_sha.lower():
        raise ValueError("preview changed while reading")
    plan = json.loads(plan_bytes)
    rows = {row["path"]: row for row in plan["rows"]}
    moves = [row for row in plan["rows"] if row["decision"] == "proposed move"]
    if not moves:
        raise ValueError("preview contains no proposed moves")
    if len(rows) != len(plan["rows"]):
        raise ValueError("duplicate paths in preview")
    for row in moves:
        relative = relative_path(row["path"])
        keeper = rows.get(row["keeper"])
        if not keeper or keeper["decision"] not in ("keep", "hold"):
            raise ValueError(f"missing retained keeper for {relative}")
        if str(destination / relative) != row["destination"]:
            raise ValueError(f"destination does not match relative path: {relative}")
        tree.checked_path(root / relative)
        tree.checked_path(root / relative_path(keeper["path"]))
        tree.checked_path(destination / relative)
        if os.path.lexists(destination / relative):
            raise ValueError(f"destination already exists: {destination / relative}")

    receipt_dir = destination / RECEIPTS / run_id
    tree.checked_path(receipt_dir)
    if os.path.lexists(receipt_dir):
        raise ValueError(f"run receipt already exists: {receipt_dir}")
    destination.mkdir(parents=True, exist_ok=True)
    if root.stat().st_dev != destination.stat().st_dev:
        raise ValueError("source and destination must be on the same volume")
    receipt_dir.mkdir(parents=True, exist_ok=False)
    saved_plan = receipt_dir / "preview.json"
    with saved_plan.open("xb") as stream:
        stream.write(plan_bytes)
        stream.flush()
        os.fsync(stream.fileno())
    if sha(saved_plan) != preview_sha.lower():
        raise ValueError(f"receipt plan verification failed: {saved_plan}")

    journal_path = receipt_dir / "moves.jsonl"
    with journal_path.open("x", encoding="utf-8", newline="\n") as journal:
        append(journal, "started", previewSha256=preview_sha.lower(), source=str(root),
               destination=str(destination), planned=len(moves),
               at=datetime.datetime.now().astimezone().isoformat())
        for index, row in enumerate(moves, 1):
            src = root / relative_path(row["path"])
            dst = destination / relative_path(row["path"])
            keeper = rows[row["keeper"]]
            renamed = False
            try:
                checked_file(root, row)
                checked_file(root, keeper)
                tree.checked_path(dst)
                if os.path.lexists(dst):
                    raise ValueError(f"destination already exists: {dst}")
                append(journal, "intent", path=row["path"], keeper=row["keeper"], sha256=row["sha256"])
                dst.parent.mkdir(parents=True, exist_ok=True)
                tree.checked_path(dst)
                if dst.parent.stat().st_dev != root.stat().st_dev:
                    raise ValueError(f"destination is on a different volume: {dst}")
                os.rename(src, dst)
                renamed = True
                value, stat = tree.digest(dst)
                if value != row["sha256"] or stat.st_size != row["bytes"] or os.path.lexists(src):
                    raise ValueError(f"post-move verification failed: {dst}")
                checked_file(root, keeper)
                append(journal, "moved", path=row["path"])
                if index % 100 == 0:
                    print(f"verified {index}/{len(moves)} moves", flush=True)
            except (OSError, ValueError) as exc:
                recovery = "not moved"
                if renamed:
                    try:
                        if os.path.lexists(src):
                            raise ValueError(f"source path occupied: {src}")
                        os.rename(dst, src)
                        recovery = "restored source"
                    except (OSError, ValueError) as restore_error:
                        recovery = f"manual recovery required: {restore_error}"
                append(journal, "failed", path=row["path"], error=str(exc), recovery=recovery)
                raise ValueError(f"stopped at {src}: {exc}; {recovery}; receipt: {journal_path}") from exc
        append(journal, "complete", moved=len(moves))
    print(f"moved {len(moves)} files; receipt: {receipt_dir}", flush=True)
    return 0


def verify(root, destination, run_id):
    validate_run_id(run_id)
    receipt_dir = destination / RECEIPTS / run_id
    tree.checked_path(receipt_dir)
    plan_path, journal_path = receipt_dir / "preview.json", receipt_dir / "moves.jsonl"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    events = [json.loads(line) for line in journal_path.read_text(encoding="utf-8").splitlines()]
    if not events or events[0]["event"] != "started" or events[-1]["event"] != "complete":
        raise ValueError(f"run is incomplete; inspect receipt: {receipt_dir}")
    if (sha(plan_path) != events[0]["previewSha256"] or
            events[0]["source"] != str(root) or events[0]["destination"] != str(destination)):
        raise ValueError("receipt binding differs")
    moves = [row for row in plan["rows"] if row["decision"] == "proposed move"]
    moved = [event["path"] for event in events if event["event"] == "moved"]
    if moved != [row["path"] for row in moves] or events[-1]["moved"] != len(moves):
        raise ValueError("receipt move sequence is incomplete")
    rows = {row["path"]: row for row in plan["rows"]}
    for row in moves:
        source = root / relative_path(row["path"])
        target = destination / relative_path(row["path"])
        tree.checked_path(target)
        if os.path.lexists(source):
            raise ValueError(f"moved source still exists: {source}")
        value, stat = tree.digest(target)
        if value != row["sha256"] or stat.st_size != row["bytes"]:
            raise ValueError(f"moved bytes differ: {target}")
        checked_file(root, rows[row["keeper"]])
    print(f"verified {len(moves)} moved files and their retained keepers; receipt: {receipt_dir}")
    return 0
