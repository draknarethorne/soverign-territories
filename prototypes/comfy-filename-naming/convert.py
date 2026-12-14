"""Convert static ComfyUI workflows to the filename-naming nodes (prototype, preview by default).

copy    SRC DEST          write converted copies of SRC's workflows under DEST, same relative paths
inplace ROOT --backup-dir convert ROOT's workflows in place after backing each one up

Only graphs with exactly one top-level LoadImage and one SaveImage are converted. The
SaveImage prefix becomes a {name}/{id} template; everything else in the graph is unchanged.
"""

import argparse
import copy
import datetime
import fnmatch
import json
import pathlib
import re
import shutil
import sys

LOADER = "STPOCLoadImage"
PREFIX = "STPOCFilenamePrefix"
TEMPLATE_FILE = re.compile(r"^ST\d+_.*\.json$", re.IGNORECASE)


class Skip(Exception):
    pass


def guess_hero(stem, prefix):
    """The workflow filename's first part, if it is a word that the static prefix also uses."""
    head = stem.split("_", 1)[0]
    parts = prefix.replace("\\", "/").split("/")
    used = {part.casefold() for part in parts[:-1]} | {parts[-1].split("_", 1)[0].casefold()}
    return head if head.isalpha() and head.casefold() in used else ""


def name_template(prefix, hero):
    """Turn a static SaveImage prefix into a {name}/{id} template."""
    *folders, filename = prefix.replace("\\", "/").split("/")
    if not filename:
        raise Skip("empty SaveImage filename")
    key = hero.casefold() if hero else None
    replaced = [("{name}" if key and part.casefold() == key else part) for part in folders]
    if "{name}" not in replaced:
        replaced.insert(0, "{name}")
    head, _, rest = filename.partition("_")
    filename = "{name}_" + (rest if key and head.casefold() == key and rest else filename)
    return "/".join(replaced + [filename + "_{id}"])


def top(workflow, kind):
    return [node for node in workflow.get("nodes", []) if node.get("type") == kind]


def convert(workflow, hero=None, stem=""):
    """Return (converted copy, template, warnings); raise Skip when the graph is not eligible."""
    if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
        raise Skip("not a ComfyUI graph")
    if top(workflow, PREFIX) or top(workflow, LOADER):
        raise Skip("already converted")
    loaders, savers = top(workflow, "LoadImage"), top(workflow, "SaveImage")
    if len(loaders) != 1 or len(savers) != 1:
        raise Skip(f"needs one top-level LoadImage and SaveImage (found {len(loaders)} and {len(savers)})")
    result = copy.deepcopy(workflow)
    loader, saver = top(result, "LoadImage")[0], top(result, "SaveImage")[0]
    prefix = (saver.get("widgets_values") or [None])[0]
    if not isinstance(prefix, str):
        raise Skip("unsupported SaveImage prefix")
    if len(loader.get("outputs", [])) != 2:
        raise Skip("unexpected LoadImage outputs")
    slot = next((i for i, item in enumerate(saver.get("inputs", [])) if item.get("name") == "filename_prefix"), None)
    if slot is not None and saver["inputs"][slot].get("link") is not None:
        raise Skip("SaveImage prefix is already linked")
    warnings = ["prefix has %...% placeholders; linked prefixes skip frontend expansion"] if "%" in prefix else []
    template = name_template(prefix, hero if hero is not None else guess_hero(stem, prefix))

    nodes = result["nodes"]
    node_id = max([result.get("last_node_id", 0)] + [n["id"] for n in nodes]) + 1
    link_ids = [link[0] for link in result.get("links", [])]
    first_link = max([result.get("last_link_id", 0)] + link_ids) + 1
    to_prefix, to_saver = first_link, first_link + 1

    loader["type"] = LOADER
    loader.setdefault("properties", {})["Node name for S&R"] = LOADER
    if loader.get("title") in (None, "Load Image"):
        loader["title"] = "ST POC Load Image + Filename"
    loader["outputs"].append({"name": "filename", "type": "STRING", "links": [to_prefix]})

    if slot is None:
        saver.setdefault("inputs", []).append({
            "localized_name": "filename_prefix", "name": "filename_prefix", "type": "STRING",
            "widget": {"name": "filename_prefix"}, "link": None,
        })
        slot = len(saver["inputs"]) - 1
    saver["inputs"][slot]["link"] = to_saver

    x, y = (loader.get("pos") or [0, 0])[:2]
    height = (loader.get("size") or [0, 320])[1]
    values = ["Custom", template, "Unknown", ""]
    nodes.append({
        "id": node_id, "type": PREFIX, "title": "ST POC Filename Prefix",
        "pos": [x, y + height + 60], "size": [480, 310], "flags": {}, "order": len(nodes), "mode": 0,
        "inputs": [{"name": "filename", "type": "STRING", "link": to_prefix}] + [
            {"name": name, "type": kind, "widget": {"name": name}, "link": None}
            for name, kind in (("layout", "COMBO"), ("custom_template", "STRING"),
                               ("fallback_name", "STRING"), ("fallback_id", "STRING"))
        ],
        "outputs": [{"name": "filename_prefix", "type": "STRING", "links": [to_saver]}] + [
            {"name": name, "type": "STRING", "links": None} for name in ("person_name", "image_id", "status")
        ],
        "properties": {"Node name for S&R": PREFIX},
        "widgets_values": values,
        "widgets_values_named": dict(zip(("layout", "custom_template", "fallback_name", "fallback_id"), values)),
    })
    result.setdefault("links", []).extend([
        [to_prefix, loader["id"], 2, node_id, 0, "STRING"],
        [to_saver, node_id, 0, saver["id"], slot, "STRING"],
    ])
    result["last_node_id"], result["last_link_id"] = node_id, to_saver
    return result, template, warnings


def workflows(root, match):
    for path in sorted(root.rglob("*.json")):
        rel = path.relative_to(root)
        if match and not fnmatch.fnmatch(rel.as_posix().casefold(), match.casefold()):
            continue
        yield path, rel


def plan(source_root, match, hero):
    for path, rel in workflows(source_root, match):
        if TEMPLATE_FILE.match(path.name):
            yield rel, None, None, "stage template", []
            continue
        try:
            workflow = json.loads(path.read_text(encoding="utf-8"))
            converted, template, warnings = convert(workflow, hero, path.stem)
            yield rel, converted, template, None, warnings
        except (Skip, ValueError) as error:
            yield rel, None, None, str(error), []


def write(path, workflow):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(workflow, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def run(args):
    source = pathlib.Path(args.source).resolve()
    if not source.is_dir():
        sys.exit(f"Not a folder: {source}")
    if args.command == "copy":
        dest = pathlib.Path(args.dest).resolve()
        if dest == source or source in dest.parents or dest in source.parents:
            sys.exit("DEST must not overlap SRC.")
    else:
        dest = source
        if args.apply and not args.backup_dir:
            sys.exit("--backup-dir is required to apply an in-place conversion.")
        if args.backup_dir:
            backup = pathlib.Path(args.backup_dir).resolve()
            if backup == source or source in backup.parents:
                sys.exit("--backup-dir must be outside the converted folder.")
            backup = backup / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    counts = {"convert": 0, "exists": 0, "skip": 0}
    for rel, converted, template, reason, warnings in plan(source, args.match, args.hero):
        target = dest / rel
        if converted is None:
            counts["skip"] += 1
            if args.verbose:
                print(f"  skip     {rel}  ({reason})")
            continue
        if args.command == "copy" and target.exists():
            counts["exists"] += 1
            print(f"  exists   {rel}  (kept)")
            continue
        counts["convert"] += 1
        print(f"  convert  {rel}\n           -> {template}" + "".join(f"\n           ! {w}" for w in warnings))
        if args.apply:
            if args.command == "inplace":
                (backup / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup / rel)
            write(target, converted)
    mode = "applied" if args.apply else "preview; add --apply to write"
    print(f"{counts['convert']} to convert, {counts['exists']} already present, {counts['skip']} skipped ({mode})")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("copy", "inplace"):
        p = sub.add_parser(name)
        p.add_argument("source")
        if name == "copy":
            p.add_argument("dest")
        else:
            p.add_argument("--backup-dir", help="required with --apply; must be outside the folder")
        p.add_argument("--hero", help="name to replace with {name}; default is each filename's first part")
        p.add_argument("--match", help="relative-path glob, for example '0_Edit/*'")
        p.add_argument("--apply", action="store_true")
        p.add_argument("--verbose", action="store_true", help="list skipped files and reasons")
    run(parser.parse_args(argv))


if __name__ == "__main__":
    main()
