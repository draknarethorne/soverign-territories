"""Preview and separately apply reviewed duplicate evidence for a source tree."""
import argparse
import collections
import csv
import datetime
import html
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "art"))
sys.path.insert(0, str(ROOT / "tools" / "workflows"))
import originals  # noqa: E402
import comfy_workflows as cw  # noqa: E402
from duplicates import name_kind, sha  # noqa: E402

OFFLINE_OR_LINKED = 0x1000 | 0x400000 | 0x400
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff", ".heic"}


def photo_id(name):
    for pattern, _ in originals.RULES[:4]:
        if pattern.match(name):
            return cw.photo_key(originals.standard_name(name, "various", digest="00000000"))
    return cw.photo_key(name)


def digest(path):
    before = path.stat(follow_symlinks=False)
    if getattr(before, "st_file_attributes", 0) & OFFLINE_OR_LINKED or path.is_symlink():
        raise ValueError(f"offline or linked file: {path}")
    checksum = sha(path)
    after = path.stat(follow_symlinks=False)
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (
        after.st_size, after.st_mtime_ns, after.st_ino
    ):
        raise ValueError(f"file changed while hashing: {path}")
    return checksum, before


def inventory(root):
    rows, errors = [], []

    def failed(error):
        errors.append(str(error))

    for current, dirs, names in os.walk(root, topdown=True, followlinks=False, onerror=failed):
        parent = pathlib.Path(current)
        for name in sorted(dirs):
            path = parent / name
            try:
                info = path.lstat()
                if getattr(info, "st_file_attributes", 0) & OFFLINE_OR_LINKED or path.is_symlink():
                    dirs.remove(name)
                    errors.append(f"offline or linked directory: {path}")
            except OSError as exc:
                dirs.remove(name)
                errors.append(str(exc))
        dirs.sort(key=str.casefold)
        for name in sorted(names, key=str.casefold):
            path = parent / name
            try:
                info = path.lstat()
                if getattr(info, "st_file_attributes", 0) & OFFLINE_OR_LINKED or path.is_symlink():
                    raise ValueError(f"offline or linked file: {path}")
                rows.append({
                    "path": str(path.relative_to(root)), "id": photo_id(name),
                    "nameKind": name_kind(name), "bytes": info.st_size,
                    "mtimeNs": info.st_mtime_ns,
                    "mtimeLocal": datetime.datetime.fromtimestamp(info.st_mtime).astimezone().isoformat(),
                })
            except (OSError, ValueError) as exc:
                errors.append(str(exc))
    return rows, errors


def decisions(rows):
    """Keep the best direct match; never use transitive similarity as proof."""
    ordered = sorted(rows, key=lambda row: (
        row["nameKind"] != "original-style", -row["mtimeNs"], row["path"].casefold(), row["path"]
    ))
    keepers, result = [], []
    for row in ordered:
        matches = [
            keep for keep in keepers
            if row["sha256"] == keep["sha256"] or row["id"] and row["id"] == keep["id"]
        ]
        if not matches:
            keepers.append(row)
            result.append({**row, "decision": "keep", "keeper": "", "basis": ""})
            continue
        keep = matches[0]
        exact = row["sha256"] == keep["sha256"]
        tied = (row["nameKind"] == "original-style") == (keep["nameKind"] == "original-style") \
            and row["mtimeNs"] == keep["mtimeNs"]
        if tied:
            keepers.append(row)
            result.append({**row, "decision": "hold", "keeper": keep["path"],
                           "basis": ("exact SHA-256" if exact else "same ID; bytes differ") + "; time tie"})
        else:
            result.append({
                **row, "decision": "proposed move", "keeper": keep["path"],
                "basis": "exact SHA-256" if exact else "same ID; bytes differ",
            })
    return result


def report(root, destination, output, *, check=False):
    rows, errors = inventory(root)
    sizes, ids = collections.Counter(row["bytes"] for row in rows), collections.Counter(
        row["id"] for row in rows if row["id"]
    )
    candidates = [row for row in rows if sizes[row["bytes"]] > 1 or row["id"] and ids[row["id"]] > 1]
    hashed = []
    for index, row in enumerate(candidates, 1):
        try:
            checksum, stat = digest(root / row["path"])
            if (stat.st_size, stat.st_mtime_ns) != (row["bytes"], row["mtimeNs"]):
                raise ValueError(f"file changed after inventory: {row['path']}")
            hashed.append({**row, "sha256": checksum})
        except (OSError, ValueError) as exc:
            errors.append(str(exc))
        if index % 500 == 0:
            print(f"hashed {index}/{len(candidates)} candidates", flush=True)

    by_id, by_hash = collections.defaultdict(list), collections.defaultdict(list)
    for row in hashed:
        if row["id"]:
            by_id[row["id"]].append(row)
        by_hash[row["sha256"]].append(row)
    related = [group for group in (*by_id.values(), *by_hash.values()) if len(group) > 1]
    parent = {row["path"]: row["path"] for group in related for row in group}

    def find(path):
        while parent[path] != path:
            parent[path] = parent[parent[path]]
            path = parent[path]
        return path

    for group in related:
        first = find(group[0]["path"])
        for row in group[1:]:
            parent[find(row["path"])] = first
    groups = collections.defaultdict(list)
    for row in hashed:
        if row["path"] in parent:
            groups[find(row["path"])].append(row)

    results = []
    for number, group in enumerate(sorted(groups.values(), key=lambda g: min(r["path"].casefold() for r in g)), 1):
        for row in decisions(group):
            target = destination / row["path"]
            exists = os.path.lexists(target)
            if row["decision"] == "proposed move" and any(
                pathlib.Path(path).suffix.casefold() not in IMAGE_EXTENSIONS
                for path in (row["path"], row["keeper"])
            ):
                row["decision"] = "hold"
                row["basis"] += "; non-photo file involved"
            if row["decision"] == "proposed move" and exists:
                row["decision"] = "hold"
                row["basis"] += "; destination exists"
            row.update(group=number, destination=str(target), destinationExists=exists)
            results.append(row)
    fields = ("group", "decision", "basis", "path", "keeper", "id", "nameKind",
              "bytes", "mtimeLocal", "mtimeNs", "sha256", "destination", "destinationExists")
    csv_path, json_path, html_path = output / "duplicates-preview.csv", output / "duplicates-preview.json", output / "duplicates-preview.html"
    summary = {
        "source": str(root), "destination": str(destination), "totalFiles": len(rows),
        "hashCandidates": len(candidates), "hashed": len(hashed), "groups": len(groups),
        "decisions": dict(collections.Counter(row["decision"] for row in results)),
        "moveByBasis": dict(collections.Counter(row["basis"] for row in results if row["decision"] == "proposed move")),
        "destinationCollisions": sum(row["destinationExists"] for row in results if "destination exists" in row["basis"]),
        "errors": errors,
    }
    evidence = {"summary": summary, "inventory": rows, "rows": results}
    if check:
        recorded = json.loads(json_path.read_text(encoding="utf-8"))
        if errors or recorded != evidence:
            print("duplicate preview check FAILED: source, destination, or evidence changed", file=sys.stderr)
            return 2
        print("duplicate preview check passed: source inventory, destinations and candidate hashes match", flush=True)
        return 0
    output.mkdir(parents=True, exist_ok=True)
    if any(os.path.lexists(path) for path in (csv_path, json_path, html_path)):
        raise ValueError(f"refusing to overwrite an existing preview in {output}")
    with csv_path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    with json_path.open("x", encoding="utf-8") as stream:
        json.dump(evidence, stream, indent=2)
    with html_path.open("x", encoding="utf-8") as stream:
        stream.write("<!doctype html><meta charset='utf-8'><title>Originals duplicate preview</title>")
        stream.write("<style>body{font:14px sans-serif;margin:2em}table{border-collapse:collapse}"
                     "td,th{border:1px solid #bbb;padding:.4em;vertical-align:top}th{position:sticky;top:0;background:#eee}"
                     ".hold{background:#ffdfaa}.diff{background:#fff3cb}code{overflow-wrap:anywhere}</style>")
        stream.write("<h1>Originals duplicate preview</h1><p>Read-only: no photos were moved. "
                     "Same ID with different bytes is a possible version, not proven identical content. "
                     "Timestamp ties are held. Names are classified heuristically; review before any move.</p>")
        stream.write("<pre>" + html.escape(json.dumps(summary, indent=2)) + "</pre>")
        stream.write("<table><tr>" + "".join("<th>" + html.escape(field) + "</th>" for field in fields) + "</tr>")
        for row in results:
            style = "hold" if row["decision"] == "hold" else "diff" if row["basis"] == "same ID; bytes differ" else ""
            stream.write("<tr class='" + style + "'>" + "".join(
                "<td>" + html.escape(str(row[field])) + "</td>" for field in fields
            ) + "</tr>")
        stream.write("</table>")
    print(json.dumps(summary, indent=2), flush=True)
    print(f"HTML: {html_path}\nCSV: {csv_path}\nJSON: {json_path}", flush=True)
    return 2 if errors else 0


def checked_path(path):
    path = pathlib.Path(os.path.abspath(path))
    for candidate in (path, *path.parents):
        try:
            info = candidate.lstat()
        except FileNotFoundError:
            continue
        if candidate.is_symlink() or getattr(info, "st_file_attributes", 0) & OFFLINE_OR_LINKED:
            raise ValueError(f"refusing linked or offline path component: {candidate}")
    return path.resolve()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=pathlib.Path, required=True)
    parser.add_argument("--destination", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="read-only recheck of an existing preview")
    mode.add_argument("--apply-sha256", help="apply the reviewed preview with this SHA-256 (Windows, same volume)")
    mode.add_argument("--verify-run", help="read-only verification of an applied run ID")
    parser.add_argument("--run-id", help="new unique receipt ID, required for --apply-sha256")
    args = parser.parse_args(argv)
    try:
        root = checked_path(args.root)
        destination = checked_path(args.destination)
        output = checked_path(args.output)
        if not root.is_dir() or root in destination.parents or destination in root.parents or root == destination:
            raise ValueError("source and destination must be separate, non-overlapping directories")
        if ROOT / "tmp" not in output.parents:
            raise ValueError("preview output must be under the repository's ignored tmp directory")
        if root == output or root in output.parents or destination == output or destination in output.parents:
            raise ValueError("preview output must not be within source or destination")
        if args.apply_sha256:
            if not args.run_id:
                raise ValueError("--run-id is required to apply")
            import duplicate_tree_apply
            return duplicate_tree_apply.apply(root, destination, output, args.apply_sha256, args.run_id)
        if args.verify_run:
            import duplicate_tree_apply
            return duplicate_tree_apply.verify(root, destination, args.verify_run)
        if args.run_id:
            raise ValueError("--run-id is only valid with --apply-sha256")
        return report(root, destination, output, check=args.check)
    except (OSError, ValueError) as exc:
        print(f"duplicate preview failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
