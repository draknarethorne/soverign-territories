"""Retire superseded Universes: keep their run receipts, then delete the Universe.

Preview by default: lists the receipt files that would be kept and the bytes freed.
``--apply`` copies each receipt without overwriting into
``<universes>\\_retired-receipts\\<name>`` (paths kept relative to the Universe's
working root), verifies every copy by SHA-256, writes ``retire-receipt.json`` and
only then deletes the Universe folder. ``--check`` re-hashes kept receipts.

Only direct children of the Universes root that carry a Universe manifest are
accepted, so a Sandbox Working, Production or source folder cannot be targeted.
Run documents keep their numbers; their Gallery links stop opening.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import shutil
import stat
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
for _path in (ROOT, ROOT / "tools" / "art", ROOT / "tools" / "workflows"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

KEPT = "_retired-receipts"
RECEIPT = "retire-receipt.json"
NESTED = pathlib.Path("Sovereign Territories Sandbox") / "Working"
MANIFEST = pathlib.Path("_reports") / "library" / "universe" / "universe-manifest.json"


def default_universes():
    from tools.art.likeness_library import universe_sandbox
    from tools.workflows import comfy_workflows as cw

    return pathlib.Path(universe_sandbox.default_paths(cw.load_cfg())["universes"])


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def working_root(universe):
    nested = universe / NESTED
    return nested if nested.is_dir() else universe


def current_library():
    """The configured current library (``paths.currentLibrary``), or None when it cannot be resolved."""
    try:
        from tools.workflows import comfy_workflows as cw

        return pathlib.Path(cw.production_root(cw.load_cfg())).resolve()
    except (OSError, ValueError, KeyError):
        return None


def validate(universes, name, *, protected=None):
    """Problems that stop retirement of ``name``; empty when it is safe to proceed.

    ``protected`` is the current library; by default it is read from configuration.
    """
    if not name or name != pathlib.Path(name).name or name.startswith(("_", ".")) or name.endswith(".universe-source"):
        return [f"{name!r} is not a plain Universe name"]
    universe = universes / name
    if not universe.is_dir():
        return [f"{universe} does not exist"]
    protected = current_library() if protected is None else pathlib.Path(protected).resolve()
    if protected is not None and universe.resolve() == protected:
        return [f"{universe} is the current library (paths.currentLibrary); refusing to retire it"]
    problems = []
    if not (working_root(universe) / MANIFEST).is_file():
        problems.append(f"{universe} has no Universe manifest; refusing a folder that is not a Universe")
    if (universes / KEPT / name).exists():
        problems.append(f"{universes / KEPT / name} already exists; refusing to overwrite kept receipts")
    return problems


def receipt_files(universe):
    """Relative paths (from the working root) of the run evidence kept on retirement."""
    work = working_root(universe)
    picked = []
    for relative in (".likeness-library.json", "README-universe.md", MANIFEST):
        if (work / relative).is_file():
            picked.append(pathlib.Path(relative))
    likeness = work / "_likeness"
    if likeness.is_dir():
        picked += [p.relative_to(work) for p in likeness.iterdir() if p.is_file() and p.suffix == ".json"]
    runs = work / "_reports" / "runs"
    if runs.is_dir():
        for entry in runs.iterdir():
            if entry.is_file():
                picked.append(entry.relative_to(work))
            elif entry.is_dir() and entry.name.startswith("console"):
                picked += [p.relative_to(work) for p in entry.rglob("*") if p.is_file()]
    return sorted(set(picked), key=lambda p: p.as_posix().lower())


def footprint(folder):
    count = size = 0
    for base, _dirs, files in os.walk(folder):
        for item in files:
            count += 1
            try:
                size += os.path.getsize(os.path.join(base, item))
            except OSError:
                pass
    return count, size


def _clear_readonly(func, path, _exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _long(path):
    text = str(path)
    return "\\\\?\\" + text if os.name == "nt" and not text.startswith("\\\\?\\") else text


def retire(universes, name, *, apply=False, out=print):
    problems = validate(universes, name)
    if problems:
        for row in problems:
            out(f"REFUSED {name}: {row}")
        return 2
    universe = universes / name
    work = working_root(universe)
    files = receipt_files(universe)
    count, size = footprint(universe)
    kept = sum((work / f).stat().st_size for f in files)
    out(f"{name}: keep {len(files)} receipt files ({kept / 2**20:.1f} MiB); delete {count} files "
        f"({size / 2**30:.2f} GiB)")
    for relative in files:
        out(f"   keep {relative.as_posix()}")
    if not apply:
        out("   preview only; add --apply to retire")
        return 0
    destination = universes / KEPT / name
    destination.mkdir(parents=True, exist_ok=False)
    entries = []
    for relative in files:
        source, target = work / relative, destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        expected = sha256(source)
        with open(source, "rb") as reader, open(target, "xb") as writer:
            shutil.copyfileobj(reader, writer, 1 << 20)
        if sha256(target) != expected:
            out(f"FAILED {name}: copy of {relative} does not match; Universe kept")
            return 1
        entries.append({"path": relative.as_posix(), "bytes": target.stat().st_size, "sha256": expected})
    record = {
        "universe": name,
        "layout": "nested" if work != universe else "flat",
        "retiredAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "deleted": {"files": count, "bytes": size},
        "kept": entries,
        "status": "receipts-verified",
    }
    receipt = destination / RECEIPT
    receipt.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    shutil.rmtree(_long(universe), onexc=_clear_readonly)
    if universe.exists():
        out(f"FAILED {name}: Universe folder still present after delete; receipts kept")
        return 1
    record["status"] = "retired"
    receipt.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    out(f"   retired; receipts in {destination}")
    return 0


def check(universes, name, *, out=print):
    receipt = universes / KEPT / name / RECEIPT
    if not receipt.is_file():
        out(f"MISSING {receipt}")
        return 1
    record = json.loads(receipt.read_text(encoding="utf-8"))
    bad = [row["path"] for row in record["kept"]
           if not (receipt.parent / row["path"]).is_file() or sha256(receipt.parent / row["path"]) != row["sha256"]]
    gone = not (universes / name).exists()
    out(f"{name}: {len(record['kept']) - len(bad)}/{len(record['kept'])} receipts verified; "
        f"status {record['status']}; Universe {'absent' if gone else 'STILL PRESENT'}")
    for path in bad:
        out(f"   MISMATCH {path}")
    return 0 if not bad and gone and record["status"] == "retired" else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--name", action="append", required=True, help="Universe name; repeatable")
    parser.add_argument("--universes", type=pathlib.Path, help="Universes root (default from config)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="copy, verify, then delete")
    mode.add_argument("--check", action="store_true", help="re-hash kept receipts (read-only)")
    args = parser.parse_args(argv)
    universes = args.universes or default_universes()
    if args.check:
        return max(check(universes, name) for name in args.name)
    if args.apply:
        refused = [row for name in args.name for row in validate(universes, name)]
        if refused:
            for row in refused:
                print(f"REFUSED: {row}")
            return 2
    status = 0
    for name in args.name:
        status = max(status, retire(universes, name, apply=args.apply))
        if status and args.apply:
            break
    return status


if __name__ == "__main__":
    sys.exit(main())
