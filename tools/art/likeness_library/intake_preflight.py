"""Read-only intake preflight: find run-stopping source conflicts in seconds, before a long rebase.

The trusted-intake rebase stops on the same bytes or the same stable photo ID
under two different people, and holds photos its preparation recipe refuses.
This reports those cases for a staged intake tree (``DIR\\<Name>\\...``) using
the rebase's own image listing, ID and refusal rules. It never writes.
"""
import argparse
import collections
import concurrent.futures
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.art import image_preparation, originals  # noqa: E402
from tools.art.likeness_library import metadata, normal_import  # noqa: E402

POOL_NAMES = {"gallery", "various"}


def _files(source):
    """[(owner, path)] as the empty-universe intake stages them: named folders plus the general pool."""
    found = [("Various", path) for path in originals.images(source)]
    for folder in sorted((p for p in source.iterdir() if p.is_dir()), key=lambda p: p.name.casefold()):
        if folder.name.startswith(("_", ".")):
            continue
        owner = "Various" if folder.name.casefold() in POOL_NAMES else folder.name
        paths = list(originals.images(folder))
        for bucket in ("gallery", "review"):
            if (folder / bucket).is_dir():
                paths.extend(originals.images(folder / bucket))
        found.extend((owner, path) for path in paths)
    return found


def _inspect(item):
    owner, path = item
    try:
        photo_id = metadata.photo_id_from_name(normal_import._arrival_name(path, originals, metadata))
        error = None
    except (OSError, ValueError) as exc:
        photo_id, error = None, str(exc)
    return {
        "owner": owner, "path": str(path), "photoId": photo_id,
        "sha256": metadata.content_sha256(path),
        "unprocessable": error or image_preparation.source_unsupported_reason(path),
    }


def preflight(source, *, workers=8):
    source = pathlib.Path(source).resolve()
    if not source.is_dir():
        raise ValueError(f"intake folder does not exist: {source}")
    items = _files(source)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(_inspect, items))
    named = [row for row in rows if row["owner"] != "Various"]

    def cross_owner(key):
        groups = collections.defaultdict(list)
        for row in named:
            if row[key]:
                groups[row[key]].append(row)
        return [
            {key: value, "owners": sorted({row["owner"] for row in group}),
             "paths": sorted(row["path"] for row in group)}
            for value, group in sorted(groups.items())
            if len({row["owner"] for row in group}) > 1
        ]

    shared_bytes = cross_owner("sha256")
    shared_hashes = {group["sha256"] for group in shared_bytes}
    shared_ids = [group for group in cross_owner("photoId")
                  if not {row["sha256"] for row in named if row["photoId"] == group["photoId"]} <= shared_hashes]
    same_owner_versions = []
    by_owner_id = collections.defaultdict(list)
    for row in named:
        by_owner_id[(row["owner"], row["photoId"])].append(row)
    for (owner, photo_id), group in sorted(by_owner_id.items(), key=lambda item: (item[0][0], str(item[0][1]))):
        if photo_id and len(group) > 1:
            same_owner_versions.append({
                "owner": owner, "photoId": photo_id,
                "exactCopies": len({row["sha256"] for row in group}) == 1,
                "paths": sorted(row["path"] for row in group),
            })
    unprocessable = [
        {"owner": row["owner"], "path": row["path"], "reason": row["unprocessable"]}
        for row in rows if row["unprocessable"] and not row["unprocessable"].startswith("unreadable")
    ]
    unreadable = [
        {"owner": row["owner"], "path": row["path"], "reason": row["unprocessable"]}
        for row in rows if row["unprocessable"] and row["unprocessable"].startswith("unreadable")
    ]
    ignored = collections.Counter(
        path.suffix.lower() or "(none)" for path in source.rglob("*")
        if path.is_file() and path not in {item[1] for item in items}
    )
    return {
        "kind": "intake-preflight", "source": str(source),
        "people": len({row["owner"] for row in named}), "images": len(rows),
        "poolImages": len(rows) - len(named),
        "ignoredFiles": dict(sorted(ignored.items())),
        "stops": {"sharedBytesAcrossPeople": shared_bytes, "sharedIdAcrossPeople": shared_ids,
                  "unreadable": unreadable},
        "warnings": {"unprocessableHeld": unprocessable},
        "info": {"sameIdWithinPerson": same_owner_versions},
    }


def _print(report, limit):
    print(f"Intake preflight: {report['source']}")
    print(f"  {report['images']} image(s), {report['people']} named folder(s), {report['poolImages']} pool image(s)")
    if report["ignoredFiles"]:
        print("  ignored non-image files: " + ", ".join(f"{k} {v}" for k, v in report["ignoredFiles"].items()))
    sections = [
        ("STOP  same bytes under different people", report["stops"]["sharedBytesAcrossPeople"]),
        ("STOP  same photo ID, different bytes, under different people", report["stops"]["sharedIdAcrossPeople"]),
        ("STOP  cannot be opened; preparation would stop the run", report["stops"]["unreadable"]),
        ("WARN  cannot be prepared; the run holds these in place", report["warnings"]["unprocessableHeld"]),
        ("INFO  same ID within one person; the run keeps one and archives the rest",
         report["info"]["sameIdWithinPerson"]),
    ]
    for title, rows in sections:
        print(f"{title}: {len(rows)}")
        for row in rows[:limit]:
            if "paths" in row:
                print("    " + "  =  ".join(row["paths"]))
            else:
                print(f"    {row['path']}: {row['reason']}")
        if len(rows) > limit:
            print(f"    ... {len(rows) - limit} more (see --json)")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, action="append", help="staged intake folder; repeatable")
    parser.add_argument("--json", help="optional report path under the repository tmp folder")
    parser.add_argument("--limit", type=int, default=40, help="rows printed per section")
    args = parser.parse_args(argv)
    reports = [preflight(source) for source in args.source]
    for report in reports:
        _print(report, args.limit)
    if args.json:
        output = pathlib.Path(args.json).resolve()
        if ROOT / "tmp" not in output.parents:
            raise SystemExit("--json must be under the repository tmp folder")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(reports, indent=2), encoding="utf-8")
    return 1 if any(any(report["stops"].values()) for report in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
