"""Convert standard ComfyUI workflows to the filename-naming nodes, and back (preview by default).

Deploy uses convert(), revert() and sync_fields() for workspaces with "v2": true (see workflows/README.md).
The command line is for one-off folders (the SC13k migration of _custom, _dynamic and _originals):

upgrade -w WS [FOLDER...] ST Upgrade's command-line twin (bin\\st-upgrade.cmd): a workspace's hand-made _ folders (or
                          the chosen ones) upgraded in place, each file backed up into the install's workflow-backups
copy    SRC DEST          write converted copies of SRC's workflows under DEST, same relative paths
inplace ROOT --backup-dir convert ROOT's workflows in place after backing each one up
templates                 (re)build workflows/_templates/<name>_V2.json from each standard template in V2_TEMPLATES and
                          V2_TEXT_TEMPLATES, then the V3 twins in v3_templates.V3_TEMPLATES from those

Only graphs with exactly one top-level LoadImage and one SaveImage, SaveImageAdvanced or SaveVideo, or text-to-image
graphs with no image loader and one SaveImage, are converted; a
V2 workflow's prefix node is normalized instead. Both follow the shared rule (prefix_naming.converted_prefix): the
default layout or the node's preset, blank fields, the group left to the workspace. The preview lists what the node
derives from each workflow's path (give --root, the install's workflows folder, when SRC is below it) and anything it
cannot. _raw, _templates and _archive folders are never touched; everything else in the graph is unchanged.
upgrade, copy and inplace take --version (default the baseline in workflows/workspaces.json versions): V3 then adds ST
Prompt and ST Adaptations by the shared rule (v3_upgrade.py) and lists the options each prompt already holds.
"""

import argparse
import copy
import datetime
import fnmatch
import functools
import json
import pathlib
import re
import shutil
import sys
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "naming"))
from prefix_naming import (DEFAULT_LAYOUT, DEFAULT_TEMPLATE, OLD_DEFAULT_TEMPLATE,  # noqa: E402,F401  (the shared rule)
                           converted_prefix, derive_workflow, engine_words as registry_words)
from prefix_naming import PREFIX_WIDGETS as WIDGETS  # noqa: E402
from prefix_naming import folder_key  # noqa: E402
import v3_upgrade  # noqa: E402  (the shared V2-to-V3 rule)

LOADER = "STLoadImage"
PREFIX = "STFilenamePrefix"
LOADER_TITLE, PREFIX_TITLE = "ST Load Image", "ST Filename Prefix"
# The node types before the SC13k rename (no longer registered): a workflow saved with them is renamed before it is
# converted, so an early V2 file found outside the installs still converts (SC16a).
OLD_TYPES = {"STPOCLoadImage": LOADER, "STPOCFilenamePrefix": PREFIX}
OLD_TITLES = {"ST POC Load Image + Filename": LOADER_TITLE, "ST POC Filename Prefix": PREFIX_TITLE}
PREVIEW = "PreviewAny"  # core "Preview as Text": shows the resolved prefix after a run
QUEUE = "STFolderQueue"  # browser-only batch control; never part of a job
QUEUE_WIDGETS = (("queue_folder", "COMBO", "(all categories)"), ("max_images_per_character", "INT", 10),
                 ("runs_per_image", "INT", 1))
TEMPLATE_FILE = re.compile(r"^ST\d+_.*\.json$", re.IGNORECASE)
# Folders conversion never touches: downloaded originals, deploy's templates and archives (as upgrade.py).
PROTECTED = {"_raw", "_templates", "_archive"}
LAYOUT_TEMPLATE = pathlib.Path(__file__).resolve().parents[2] / "workflows" / "_templates" / "ST2_Qwen_Edit_V2.json"
# The engine registry (workflows/workspaces.json engines), for the conversion preview's derived values.
ENGINES_CONFIG = pathlib.Path(__file__).resolve().parents[2] / "workflows" / "workspaces.json"
# The prefix node's outputs (sovereign_territories_nodes/__init__.py RETURN_NAMES); older nodes had the first six names on the right.
OUTPUTS = ("filename_prefix", "summary", "group", "category", "character", "stage", "engine", "variant", "name", "label",
           "id", "source_stem", "status")
RENAMED_OUTPUTS = {"person_name": "name", "image_id": "id"}
PREVIEW_TITLE = "ST Resolved Filename"
SAVERS = ("SaveImage", "SaveImageAdvanced", "SaveVideo")  # SaveImageAdvanced: the Qwen polish template's saver
TEMPLATES = pathlib.Path(__file__).resolve().parents[2] / "workflows" / "_templates"
# The stage templates the generator uses that have a source image; each gets a <name>_V2.json twin for manual V2 work.
# ST2_Qwen_Edit_V2 is the hand-arranged layout master, so it is not regenerated.
V2_TEMPLATES = ("ST1_Qwen_A_Pose", "ST3_FireRed_Final", "ST4_Qwen_Polish", "ST6_MiniMax_Match", "ST6_MiniMax_Reel",
                "ST2_Ideogram_Edit", "ST2_Qwen21_Edit", "ST2_SenseNova_Edit")  # last three: candidate models (art candidate-templates plan)
# The text-to-image templates (no source image): their V2 twin's prefix node names the render from the workflow alone.
V2_TEXT_TEMPLATES = ("ST0_Qwen_Text",)
# Every master with an arranged V2 twin; the twin's arrangement is the layout for the master and everything built from it.
V2_MASTERS = ("ST2_Qwen_Edit",) + V2_TEMPLATES + V2_TEXT_TEMPLATES
# Optional stem -> number of source folders below the hero (deploy sets it), so a render variant after them (a scene's
# Beach) becomes the variant even for an engine without a folder of its own (Qwen, MiniMax).
source_depth = None
# Optional () -> the casefolded engine name words (deploy sets it from source_naming.ENGINES), so a label such as
# Scene_Two, whose first word is no engine, keeps that word.
engine_words = None


class Skip(Exception):
    pass


def split_prefix(prefix, hero, depth=None):
    """(group, stage, label, engine, variant) of a generated prefix <group>/<hero folder>/<stage...>[/<engine>][/<variant>]/
    <Hero>_<Engine>_<label>, or None for any other shape. depth: the number of stage folders, when known. The hero folder
    matches loosely (folder_key: sovereign-territories for SovereignTerritories)."""
    *folders, filename = prefix.replace("\\", "/").split("/")
    head, _, label = filename.partition("_")
    if not hero or len(folders) < 3 or folder_key(folders[1]) != folder_key(hero) or head.casefold() != hero.casefold() or not label:
        return None
    dirs = folders[2:]
    engine, _, rest = label.partition("_")
    known = engine_words() if engine_words else None
    if not rest or (known is not None and engine.casefold() not in known):
        return folders[0], "/".join(dirs), label, "", ""
    at = next((i for i, part in enumerate(dirs) if part.casefold() == engine.casefold()), None)
    if at is not None:
        stage, variant = dirs[:at], dirs[at + 1:]
    elif depth is None and source_depth:
        depth = source_depth(filename)
    if at is None:
        cut = depth if depth is not None and 0 < depth <= len(dirs) else len(dirs)
        stage, variant = dirs[:cut], dirs[cut:]
    return folders[0], "/".join(stage), rest, engine, "/".join(variant)


def placement(template):
    """{type: (id, pos, size)} for the loader, saver, prefix, preview and folder-queue nodes of an arranged V2 template."""
    out = {}
    for node in (template or {}).get("nodes", []):
        if node.get("type") in (LOADER, "SaveImage", PREFIX, PREVIEW, QUEUE):
            out[node["type"]] = (node["id"], list(node.get("pos") or []), list(node.get("size") or []))
    return out


def node_key(node):
    """(id, type) with the V2 loader counted as the LoadImage it replaces, so a master and its V2 twin match node for node."""
    kind = node.get("type")
    return node.get("id"), "LoadImage" if kind == LOADER else kind


def signature(workflow):
    """The top-level nodes a standard workflow shares with its master (the nodes a conversion adds are left out)."""
    return frozenset(node_key(n) for n in workflow.get("nodes") or [] if n.get("type") not in (PREFIX, PREVIEW, QUEUE))


def apply_layout(workflow, arranged):
    """Copy an arranged template's node pos/size (same id and type; a node the conversion adds, by type), group boxes
    (by title) and canvas view onto workflow; returns it."""
    nodes = arranged.get("nodes") or []
    by_key = {node_key(n): n for n in nodes}
    added = {n.get("type"): n for n in nodes if n.get("type") in (PREFIX, PREVIEW, QUEUE)}
    for node in workflow.get("nodes") or []:
        prior = by_key.get(node_key(node)) or added.get(node.get("type"))
        if prior:
            for key in ("pos", "size"):
                if key in prior:
                    node[key] = copy.deepcopy(prior[key])
    boxes = {g.get("title"): g.get("bounding") for g in arranged.get("groups") or [] if g.get("bounding")}
    for group in workflow.get("groups") or []:
        if group.get("title") in boxes:
            group["bounding"] = copy.deepcopy(boxes[group["title"]])
    ds = (arranged.get("extra") or {}).get("ds")
    if ds is not None:
        workflow.setdefault("extra", {})["ds"] = copy.deepcopy(ds)
    return workflow


def arrangements(folder=TEMPLATES):
    """{master signature: arranged V2 twin} for each V2 master; masters with the same nodes (ST1/ST2) share the first twin."""
    out = {}
    for name in V2_MASTERS:
        master, twin = folder / f"{name}.json", folder / f"{name}_V2.json"
        if master.is_file() and twin.is_file():
            out.setdefault(signature(json.loads(master.read_text(encoding="utf-8"))), json.loads(twin.read_text(encoding="utf-8")))
    return out


def add_queue(workflow, pos, size=None):
    """Append an ST Folder Queue node with its defaults at pos; return it."""
    nodes = workflow["nodes"]
    node_id = max([workflow.get("last_node_id", 0)] + [n["id"] for n in nodes]) + 1
    node = {
        "id": node_id, "type": QUEUE, "title": "ST Folder Queue",
        "pos": list(pos), "size": list(size or [400, 170]), "flags": {}, "order": len(nodes), "mode": 0,
        "inputs": [{"name": name, "type": kind, "widget": {"name": name}, "link": None} for name, kind, _ in QUEUE_WIDGETS],
        "outputs": [],
        "properties": {"Node name for S&R": QUEUE},
        "widgets_values": [value for _, _, value in QUEUE_WIDGETS],
    }
    nodes.append(node)
    workflow["last_node_id"] = node_id
    return node


def ensure_queue(workflow):
    """Give a converted workflow its folder-queue node if it lacks one (below the prefix preview); return True if added."""
    if not is_v2(workflow) or top(workflow, QUEUE) or len(top(workflow, LOADER)) != 1:
        return False
    anchor = (top(workflow, PREVIEW) or top(workflow, PREFIX))[0]
    x, y = (anchor.get("pos") or [0, 0])[:2]
    add_queue(workflow, [x, y + (anchor.get("size") or [0, 140])[1] + 40])
    return True


def guess_hero(stem, prefix):
    """The workflow filename's first part, if it is a word that the static prefix also uses."""
    head = stem.split("_", 1)[0]
    parts = prefix.replace("\\", "/").split("/")
    used = {part.casefold() for part in parts[:-1]} | {parts[-1].split("_", 1)[0].casefold()}
    return head if head.isalpha() and head.casefold() in used else ""


def top(workflow, kind):
    """Top-level nodes of a type."""
    return [node for node in workflow.get("nodes", []) if node.get("type") == kind]


def savers(workflow):
    """Top-level nodes that name the output: SaveImage or SaveImageAdvanced for stills, SaveVideo for animations."""
    return [node for node in workflow.get("nodes", []) if node.get("type") in SAVERS]


def loader_node(workflow):
    """The first top-level image loader, standard or filename-naming."""
    return next((node for node in workflow.get("nodes", []) if node.get("type") in ("LoadImage", LOADER)), None)


def is_v2(workflow):
    return bool(top(workflow, PREFIX))


def rename_old_nodes(workflow):
    """Give nodes saved under the pre-SC13k type names (OLD_TYPES) their current type, search name and title, in the
    graph and its subgraphs; returns how many were renamed (0 leaves the workflow untouched)."""
    groups = [workflow.get("nodes") or []] + [g.get("nodes") or [] for g in (workflow.get("definitions") or {}).get("subgraphs") or []]
    renamed = 0
    for node in (n for nodes in groups for n in nodes if isinstance(n, dict)):
        kind = OLD_TYPES.get(node.get("type"))
        if not kind:
            continue
        node["type"] = kind
        properties = node.get("properties")
        if isinstance(properties, dict) and properties.get("Node name for S&R") in OLD_TYPES:
            properties["Node name for S&R"] = kind
        if node.get("title") in OLD_TITLES:
            node["title"] = OLD_TITLES[node["title"]]
        renamed += 1
    return renamed


def upgrade_prefix(workflow, node):
    """Bring a prefix node saved before the group or engine fields up to date: the missing widgets (blank), the old
    default template replaced, and the outputs in today's order with their links moved by name (the preview shows the
    summary). Returns True if anything changed; a node already current is untouched."""
    changed = False
    values = node.get("widgets_values")
    if isinstance(values, list) and 4 <= len(values) < len(WIDGETS):
        values.extend([""] * (len(WIDGETS) - len(values)))
        if values[1] == OLD_DEFAULT_TEMPLATE:
            values[1] = DEFAULT_TEMPLATE
        if isinstance(node.get("widgets_values_named"), dict):
            node["widgets_values_named"] = dict(zip(WIDGETS, values))
        have = {item.get("name") for item in node.get("inputs") or []}
        node.setdefault("inputs", []).extend(
            {"name": name, "type": "STRING", "widget": {"name": name}, "link": None} for name in WIDGETS if name not in have)
        changed = True
    outputs = node.get("outputs") or []
    if [out.get("name") for out in outputs] != list(OUTPUTS):
        nodes = {n["id"]: n for n in workflow.get("nodes", [])}
        links = {link[0]: link for link in workflow.get("links", [])}
        fresh = [{"name": name, "type": "STRING", "links": None} for name in OUTPUTS]
        dropped = set()
        for out in outputs:
            for link_id in out.get("links") or []:
                link = links.get(link_id)
                if not link:
                    continue
                name = RENAMED_OUTPUTS.get(out.get("name"), out.get("name"))
                target = nodes.get(link[3]) or {}
                if name == "filename_prefix" and target.get("type") == PREVIEW:
                    name = "summary"
                    if target.get("title") == "Resolved filename prefix":
                        target["title"] = PREVIEW_TITLE
                if name not in OUTPUTS:
                    dropped.add(link_id)
                    continue
                link[2] = OUTPUTS.index(name)
                fresh[link[2]]["links"] = (fresh[link[2]]["links"] or []) + [link_id]
        if dropped:
            workflow["links"] = [link for link in workflow.get("links", []) if link[0] not in dropped]
            for other in nodes.values():
                for item in other.get("inputs") or []:
                    if item.get("link") in dropped:
                        item["link"] = None
        node["outputs"] = fresh
        changed = True
    return changed


def normalize(workflow, group=""):
    """Apply the shared conversion rule (prefix_naming.converted_prefix) to a V2 workflow's prefix node, upgrading an
    older node first: (changed, replaced template or ""). Raises Skip unless it has exactly one top-level prefix node."""
    nodes = top(workflow, PREFIX)
    if len(nodes) != 1:
        raise Skip(f"needs one filename prefix node (found {len(nodes)})")
    node = nodes[0]
    upgraded = upgrade_prefix(workflow, node)
    values = node.get("widgets_values")
    if not isinstance(values, list):
        raise Skip("its filename prefix node has no values")
    try:
        fresh, replaced = converted_prefix(values, group)
    except ValueError as error:
        raise Skip(f"its filename prefix node has unexpected values ({error})") from None
    named = node.get("widgets_values_named")
    if fresh == values and not (isinstance(named, dict) and named != dict(zip(WIDGETS, fresh))):
        return upgraded, replaced
    node["widgets_values"] = fresh
    if isinstance(named, dict):
        node["widgets_values_named"] = dict(zip(WIDGETS, fresh))
    return True, replaced


def sync_fields(workflow, hero):
    """Deploy's refresh of a generated V2 workflow's prefix node: the shared conversion rule (normalize) with its set's
    group, the first folder of its generated SaveImage prefix (blank for another shape). Returns True if it changed."""
    saver, nodes = (savers(workflow) or [None])[0], top(workflow, PREFIX)
    prefix = ((saver or {}).get("widgets_values") or [None])[0] if saver and len(nodes) == 1 else None
    if not isinstance(prefix, str) or not prefix:
        return False
    parts = split_prefix(prefix, hero)
    try:
        return normalize(workflow, parts[0] if parts else "")[0]
    except Skip:
        return False


def revert(workflow):
    """Return a standard-node copy of a converted workflow, keeping its input, prompts and every other edit; raise Skip if not eligible."""
    if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
        raise Skip("not a ComfyUI graph")
    prefixes, loaders = top(workflow, PREFIX), top(workflow, LOADER)
    if not prefixes and not loaders:
        raise Skip("not converted")
    text = not loaders and len(prefixes) == 1 and not top(workflow, "LoadImage") and not any(
        item.get("name") == "filename" and item.get("link") is not None for item in prefixes[0].get("inputs") or [])
    if not text and (len(prefixes) != 1 or len(loaders) != 1):
        raise Skip(f"needs one filename loader and one prefix node (found {len(loaders)} and {len(prefixes)})")
    result = copy.deepcopy(workflow)
    loader, prefix = (None if text else top(result, LOADER)[0]), top(result, PREFIX)[0]
    links = {link[0]: link for link in result.get("links", [])}
    prefix_out = {link_id for out in prefix.get("outputs", []) for link_id in (out.get("links") or [])}
    previews = {links[i][3] for i in prefix_out if i in links and next(
        (n for n in result["nodes"] if n["id"] == links[i][3] and n.get("type") == PREVIEW), None)}
    added = [out for out in (loader or {}).get("outputs", []) if out.get("name") in ("filename", "selected")]
    for out in added:
        for link_id in out.get("links") or []:
            if link_id in links and links[link_id][3] != prefix["id"]:
                raise Skip("the loader's filename output feeds another node")
    dropped = {prefix["id"], *previews, *(n["id"] for n in top(result, QUEUE))}
    gone = {link_id for link_id, link in links.items() if link[1] in dropped or link[3] in dropped}
    gone |= {link_id for out in added for link_id in (out.get("links") or [])}
    result["nodes"] = [n for n in result["nodes"] if n["id"] not in dropped]
    result["links"] = [link for link in result.get("links", []) if link[0] not in gone]
    if loader is not None:
        loader["type"] = "LoadImage"
        loader.setdefault("properties", {})["Node name for S&R"] = "LoadImage"
        if loader.get("title") == LOADER_TITLE:
            del loader["title"]
        loader["outputs"] = [out for out in loader.get("outputs", []) if out not in added]
    for node in result["nodes"]:
        for item in node.get("inputs", []) or []:
            if item.get("link") in gone:
                item["link"] = None
        for out in node.get("outputs", []) or []:
            if out.get("links"):
                out["links"] = [i for i in out["links"] if i not in gone] or None
    return result


def convert(workflow, hero=None, stem="", layout=None, arranged=None, group=None):
    """Return (converted copy, template, warnings); raise Skip when the graph is not eligible.

    The added prefix node has the default layout and blank fields (prefix_naming.converted_prefix): the path stamp
    names the stage, label and variant at run time. group: None takes a generated prefix's set group
    (<group>/<hero>/<stage>/<Hero>_<label>, blank for any other shape); "" leaves it to the workspace. layout:
    placement() of an arranged template. arranged: arrangements(); a workflow with exactly a V2 master's nodes takes
    that master's whole arranged V2 layout."""
    if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
        raise Skip("not a ComfyUI graph")
    if top(workflow, PREFIX) or top(workflow, LOADER):
        raise Skip("already converted")
    twin = (arranged or {}).get(signature(workflow))
    loaders, found = top(workflow, "LoadImage"), savers(workflow)
    # A text-to-image graph (ST0_Qwen_Text): no image loader anywhere, one SaveImage; its prefix node's filename stays
    # unlinked and it gets no folder queue (that queues input images).
    text = not loaders and len(found) == 1 and found[0].get("type") == "SaveImage" and not any(
        n.get("type") in ("LoadImage", LOADER) for g in ((workflow.get("definitions") or {}).get("subgraphs") or [])
        for n in g.get("nodes") or [])
    if not text and (len(loaders) != 1 or len(found) != 1):
        raise Skip(f"needs one top-level LoadImage and one SaveImage or SaveVideo, or no image loader and one SaveImage "
                   f"(found {len(loaders)} and {len(found)})")
    result = copy.deepcopy(workflow)
    loader, saver = (None if text else top(result, "LoadImage")[0]), savers(result)[0]
    prefix = (saver.get("widgets_values") or [None])[0]
    if not isinstance(prefix, str):
        raise Skip(f"unsupported {saver['type']} prefix")
    if loader is not None and len(loader.get("outputs", [])) != 2:
        raise Skip("unexpected LoadImage outputs")
    slot = next((i for i, item in enumerate(saver.get("inputs", [])) if item.get("name") == "filename_prefix"), None)
    if slot is not None and saver["inputs"][slot].get("link") is not None:
        raise Skip(f"{saver['type']} prefix is already linked")
    warnings = ["prefix has %...% placeholders; linked prefixes skip frontend expansion"] if "%" in prefix else []
    if group is None:
        parts = split_prefix(prefix, hero if hero is not None else guess_hero(stem, prefix))
        group = parts[0] if parts else ""
    values, _ = converted_prefix([DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", ""], group)
    template = DEFAULT_TEMPLATE

    nodes = result["nodes"]
    node_id = max([result.get("last_node_id", 0)] + [n["id"] for n in nodes]) + 1
    link_ids = [link[0] for link in result.get("links", [])]
    first_link = max([result.get("last_link_id", 0)] + link_ids) + 1
    to_prefix, to_saver, to_preview = first_link, first_link + 1, first_link + 2

    if loader is not None:
        loader["type"] = LOADER
        loader.setdefault("properties", {})["Node name for S&R"] = LOADER
        if loader.get("title") in (None, "Load Image"):
            loader["title"] = LOADER_TITLE
        loader["outputs"].append({"name": "filename", "type": "STRING", "links": [to_prefix]})
        loader["outputs"].append({"name": "selected", "type": "STRING", "links": None})

    if slot is None:
        saver.setdefault("inputs", []).append({
            "localized_name": "filename_prefix", "name": "filename_prefix", "type": "STRING",
            "widget": {"name": "filename_prefix"}, "link": None,
        })
        slot = len(saver["inputs"]) - 1
    saver["inputs"][slot]["link"] = to_saver

    anchor = loader or saver
    x, y = (anchor.get("pos") or [0, 0])[:2]
    height = (anchor.get("size") or [0, 320])[1]
    pos, size = [x, y + height + 60], [480, 430]
    arranged = layout or {}
    if loader is None:
        if arranged.get("SaveImage", (None,))[0] == saver["id"] and PREFIX in arranged:
            pos, size = list(arranged[PREFIX][1]), list(arranged[PREFIX][2])
    elif arranged.get(LOADER, (None,))[0] == loader["id"] and arranged.get("SaveImage", (None,))[0] == saver["id"]:
        for node, kind in ((loader, LOADER), (saver, "SaveImage")):
            node["pos"], node["size"] = list(arranged[kind][1]), list(arranged[kind][2])
        if PREFIX in arranged:
            pos, size = list(arranged[PREFIX][1]), list(arranged[PREFIX][2])
    preview_pos, preview_size = [pos[0], pos[1] + size[1] + 40], [size[0], 140]
    if PREVIEW in arranged:
        preview_pos, preview_size = list(arranged[PREVIEW][1]), list(arranged[PREVIEW][2])
    nodes.append({
        "id": node_id, "type": PREFIX, "title": PREFIX_TITLE,
        "pos": pos, "size": size, "flags": {}, "order": len(nodes), "mode": 0,
        "inputs": [{"name": "filename", "type": "STRING", "link": None if loader is None else to_prefix}] + [
            {"name": name, "type": "COMBO" if name == "layout" else "STRING", "widget": {"name": name}, "link": None}
            for name in WIDGETS
        ],
        "outputs": [{"name": name, "type": "STRING",
                     "links": [to_saver] if name == "filename_prefix" else [to_preview] if name == "summary" else None}
                    for name in OUTPUTS],
        "properties": {"Node name for S&R": PREFIX},
        "widgets_values": values,
        "widgets_values_named": dict(zip(WIDGETS, values)),
    })
    nodes.append({
        "id": node_id + 1, "type": PREVIEW, "title": PREVIEW_TITLE,
        "pos": preview_pos, "size": preview_size, "flags": {}, "order": len(nodes), "mode": 0,
        "inputs": [{"name": "source", "type": "*", "link": to_preview}],
        "outputs": [{"name": "STRING", "type": "STRING", "links": None}],
        "properties": {"Node name for S&R": PREVIEW},
        "widgets_values": [],
    })
    result.setdefault("links", []).extend([
        *([] if loader is None else [[to_prefix, loader["id"], 2, node_id, 0, "STRING"]]),
        [to_saver, node_id, 0, saver["id"], slot, "STRING"],
        [to_preview, node_id, OUTPUTS.index("summary"), node_id + 1, 0, "STRING"],
    ])
    result["last_node_id"], result["last_link_id"] = node_id + 1, to_preview
    queue_pos, queue_size = [preview_pos[0], preview_pos[1] + preview_size[1] + 40], None
    if QUEUE in arranged:
        queue_pos, queue_size = arranged[QUEUE][1], arranged[QUEUE][2]
    if loader is not None:
        add_queue(result, queue_pos, queue_size)
    if twin is not None:
        apply_layout(result, twin)
    return result, template, warnings


def make_template(standard, layout=None, name=""):
    """The V2 twin of a standard stage template: converted, with the prefix node's default layout and blank fields."""
    converted, _, _ = convert(standard, hero="", layout=layout, group="")
    if converted.get("id"):  # a stable id of its own (masters can share one), so ComfyUI never treats two templates as one workflow
        converted["id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sovereign-v2-template/{name or converted['id']}"))
    return converted


def template_text(workflow):
    return json.dumps(workflow, ensure_ascii=False, separators=(",", ":")) + "\n"


def keep_layout(built, existing):
    """Carry the user's arrangement from an existing V2 template onto a rebuilt one, so a rebuild from the master
    never undoes hand positioning."""
    return apply_layout(built, existing)


def master_text(workflow, previous):
    """A master's JSON in the layout its file already uses (indented or compact)."""
    if previous.startswith("{\n"):
        return json.dumps(workflow, ensure_ascii=False, indent=2) + "\n"
    return template_text(workflow)


def build_templates(apply, folder=TEMPLATES):
    """Give each V2 master its twin's arrangement, then write each V2 template whose content differs from its
    master's conversion (keeping any hand arrangement already in the V2 file); returns the names that differ."""
    changed = []
    for name in V2_MASTERS:
        master, twin = folder / f"{name}.json", folder / f"{name}_V2.json"
        if not (master.is_file() and twin.is_file()):
            continue
        before = master.read_text(encoding="utf-8")
        text = master_text(apply_layout(json.loads(before), json.loads(twin.read_text(encoding="utf-8"))), before)
        if text != before:
            print(f"  layout   {master.name}")
            changed.append(master.name)
            if apply:
                master.write_text(text, encoding="utf-8")
    template = folder / LAYOUT_TEMPLATE.name
    if template.is_file():
        before = template.read_text(encoding="utf-8")
        hand = json.loads(before)
        if top(hand, PREFIX) and normalize(hand)[0]:
            print(f"  upgrade  {template.name}")
            changed.append(template.name)
            if apply:
                template.write_text(master_text(hand, before), encoding="utf-8")
    layout = placement(json.loads(template.read_text(encoding="utf-8"))) if template.is_file() else None
    for name in V2_TEMPLATES + V2_TEXT_TEMPLATES:
        target = folder / f"{name}_V2.json"
        built = make_template(json.loads((folder / f"{name}.json").read_text(encoding="utf-8")), layout, f"{name}_V2")
        if target.is_file():
            built = keep_layout(built, json.loads(target.read_text(encoding="utf-8")))
        text = template_text(built)
        state = "current" if target.is_file() and target.read_text(encoding="utf-8") == text else (
            "update" if target.is_file() else "new")
        print(f"  {state:8} {target.name}")
        if state != "current":
            changed.append(target.name)
            if apply:
                target.write_text(text, encoding="utf-8")
    mode = "applied" if apply else "preview; add --apply to write"
    print(f"{len(changed)} template file(s) to write ({mode})")
    return changed


def workflows(root, match):
    for path in sorted(root.rglob("*.json")):
        rel = path.relative_to(root)
        if match and not fnmatch.fnmatch(rel.as_posix().casefold(), match.casefold()):
            continue
        yield path, rel


@functools.lru_cache(maxsize=1)
def engines():
    """{casefolded engine folder or name form: name form} from workflows/workspaces.json."""
    registry = json.loads(ENGINES_CONFIG.read_text(encoding="utf-8"))["engines"]
    return registry_words({key: {"label": conf["label"]} for key, conf in registry.items()})


@functools.lru_cache(maxsize=1)
def versions():
    """The template versions record (workflows/workspaces.json versions): {"baseline", "active", ...}."""
    return json.loads(ENGINES_CONFIG.read_text(encoding="utf-8"))["versions"]


@functools.lru_cache(maxsize=1)
def slot_catalogue():
    """The published ST Adaptations catalogue (tools/prompts/build_slot_choices.py), for the V3 preview's slot report."""
    import build_slot_choices  # tools/prompts, on the path through v3_upgrade

    return build_slot_choices.build()[0]


def to_version(workflow, version):
    """(workflow, changed, preview lines) brought to the chosen template version: V3 adds ST Prompt and ST Adaptations
    by the shared rule (v3_upgrade.upgrade_to_v3); the baseline V2 leaves it as it is. Raises Skip when it cannot."""
    if version != v3_upgrade.V3:
        return workflow, False, []
    result = v3_upgrade.upgrade_to_v3(workflow, slot_catalogue())
    if result["error"]:
        raise Skip(f"not upgradable to V3: {result['error']}")
    slots = ", ".join(f"{s['slot']} ({', '.join(s['lines'])})" for s in result["slots"]) or "none found"
    return result["workflow"], result["changed"], ([f"V3: ST Prompt and ST Adaptations added; options {slots}"]
                                                   if result["changed"] else [])


def derived_lines(stamp, neighbours):
    """The conversion preview for one workflow: what the node derives from its path stamp at run time, and a "!" line
    for anything it cannot (a file at the workflows root, or no stage folder)."""
    found = derive_workflow(stamp, neighbours, engines())
    lines = [f"derives  stage {found.stage or '-'}, label {found.label or '-'}, variant {found.variant or '-'}"
             f"{', engine ' + found.engine if found.engine else ''}"]
    if "/" not in stamp:
        lines.append("! not derivable: a file at the workflows root; fill in its stage or move it into a folder")
    elif not found.stage:
        lines.append("! not derivable: no stage folder in its path; fill in its stage or move it")
    if found.note:
        lines.append(f"! {found.note}")
    return lines


def plan(source_root, match, layout=None, arranged=None, stamp_root=None, version=None):
    """(rel, converted or None, action, reason or None, preview lines) per workflow below source_root: a standard
    workflow converted, a V2 one normalized by the shared rule (both with the group left to the workspace), with what
    the node derives from its path relative to stamp_root (default source_root, the install's workflows folder). With
    version "V3" each is then upgraded to V3 (to_version); the default, the baseline, leaves that out."""
    stamp_root = stamp_root or source_root
    for path, rel in workflows(source_root, match):
        if TEMPLATE_FILE.match(path.name):
            yield rel, None, "skip", "stage template", []
            continue
        if any(part.casefold() in PROTECTED for part in path.relative_to(stamp_root).parts[:-1]):
            yield rel, None, "skip", "a protected folder (_raw, _templates, _archive)", []
            continue
        try:
            workflow = json.loads(path.read_text(encoding="utf-8"))
            renamed = rename_old_nodes(workflow)
            if is_v2(workflow):
                converted, action = copy.deepcopy(workflow), "normalize"
                changed, replaced = normalize(converted)
                converted, upgraded, version_lines = to_version(converted, version)
                if not changed and not renamed and not upgraded:
                    raise Skip("already current")
                lines = [f"! custom template {replaced} replaced by the default layout"] if replaced else []
                if renamed:
                    lines.insert(0, f"! {renamed} node(s) renamed from the old ST POC types")
            else:
                converted, _, lines = convert(workflow, stem=path.stem, layout=layout, arranged=arranged, group="")
                action, lines = "convert", [f"! {w}" for w in lines]
                converted, _, version_lines = to_version(converted, version)
            stamp = path.relative_to(stamp_root).as_posix()
            neighbours = [p.name for p in path.parent.iterdir() if p.is_file()]
            yield rel, converted, action, None, derived_lines(stamp, neighbours) + lines + version_lines
        except (Skip, ValueError) as error:
            yield rel, None, "skip", str(error), []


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
    counts = {"convert": 0, "normalize": 0, "exists": 0, "skip": 0}
    layout = placement(json.loads(LAYOUT_TEMPLATE.read_text(encoding="utf-8"))) if LAYOUT_TEMPLATE.is_file() else None
    root = pathlib.Path(args.root).resolve() if args.root else source
    if root != source and root not in source.parents:
        sys.exit("--root must be SRC or a folder above it (the install's workflows folder).")
    for rel, converted, action, reason, lines in plan(source, args.match, layout, arrangements(), root, args.version):
        target, shown = dest / rel, rel.as_posix()
        if converted is None:
            counts["skip"] += 1
            if args.verbose:
                print(f"  skip     {shown}  ({reason})")
            continue
        if args.command == "copy" and target.exists():
            counts["exists"] += 1
            print(f"  exists   {shown}  (kept)")
            continue
        counts[action] += 1
        print(f"  {action:<8} {shown}" + "".join(f"\n           {line}" for line in lines))
        if args.apply:
            if args.command == "inplace":
                (backup / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup / rel)
            write(target, converted)
    mode = "applied" if args.apply else "preview; add --apply to write"
    print(f"{counts['convert']} to convert, {counts['normalize']} to normalize, {counts['exists']} already present, "
          f"{counts['skip']} skipped ({mode})")


def hand_made_folders(root, chosen=None):
    """The folders to upgrade below an install's workflows folder: those chosen (relative paths inside a hand-made _
    folder) or, by default, every top-level _ folder; _raw, _templates and _archive are refused or left out."""
    if not chosen:
        return [p.name for p in sorted(root.iterdir()) if p.is_dir() and p.name.startswith("_")
                and p.name.casefold() not in PROTECTED]
    out = []
    for folder in chosen:
        parts = pathlib.PurePosixPath(folder.replace("\\", "/")).parts
        if not parts or not parts[0].startswith("_") or any(p in ("", ".", "..") for p in parts) or any(
                p.casefold() in PROTECTED for p in parts):
            sys.exit(f"Only hand-made _ folders (not {', '.join(sorted(PROTECTED))}) are upgraded: {folder}")
        if not (root / pathlib.Path(*parts)).is_dir():
            sys.exit(f"No such folder in the workspace: {folder}")
        out.append("/".join(parts))
    return out


def upgrade(root, comfy, backups, folders, match=None, apply=False, verbose=False, now=None, version=None):
    """ST Upgrade's command-line twin: convert or normalize every workflow below the chosen folders of the install's
    workflows folder (root) in place by the shared rule, and with version "V3" upgrade it to V3. With apply, each file
    is first backed up as ST Upgrade does, into backups/<run>/ with its path mirrored from the ComfyUI folder (comfy).
    Returns {action: count} and the run."""
    counts = {"convert": 0, "normalize": 0, "skip": 0}
    run_name = (now or datetime.datetime.now()).strftime("%Y%m%d-%H%M%S-%f")
    layout = placement(json.loads(LAYOUT_TEMPLATE.read_text(encoding="utf-8"))) if LAYOUT_TEMPLATE.is_file() else None
    for folder in folders:
        for rel, converted, action, reason, lines in plan(root / folder, match, layout, arrangements(), root, version):
            target = root / folder / rel
            shown = f"{folder}/{rel.as_posix()}"
            if converted is None:
                counts["skip"] += 1
                if verbose:
                    print(f"  skip     {shown}  ({reason})")
                continue
            counts[action] += 1
            print(f"  {action:<8} {shown}" + "".join(f"\n           {line}" for line in lines))
            if apply:
                saved = backups / run_name / target.relative_to(comfy)
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, saved)
                write(target, converted)
    return counts, run_name


def upgrade_workspace(args):
    import comfy_workflows  # the workspace's install paths (deferred: it loads the whole deploy tool)
    cfg = comfy_workflows.load_cfg()
    if args.workspace not in cfg["workspaces"]:
        sys.exit(f"Unknown workspace {args.workspace!r}.")
    root = comfy_workflows.install_dir(cfg, args.workspace)
    if not root.is_dir():
        sys.exit(f"No workflows folder for {args.workspace}: {root}")
    comfy = comfy_workflows.comfy_dir(cfg, args.workspace)
    backups = comfy_workflows.workspace_backup_root(cfg, args.workspace)
    folders = hand_made_folders(root, args.folder)
    print(f"{args.workspace}: {', '.join(folders) or '(no hand-made _ folders)'}")
    counts, run_name = upgrade(root, comfy, backups, folders, args.match, args.apply, args.verbose,
                               version=args.version)
    mode = (f"applied; backups in {backups / run_name}" if args.apply and counts["convert"] + counts["normalize"]
            else "applied" if args.apply else "preview; add --apply to write")
    print(f"{counts['convert']} to convert, {counts['normalize']} to normalize, {counts['skip']} skipped ({mode})")
    if not args.apply and counts["convert"] + counts["normalize"]:
        print("Close these workflows' ComfyUI tabs without saving before --apply, and reload them from disk after.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    up = sub.add_parser("upgrade", help="ST Upgrade from the command line: a workspace's hand-made _ folders in place")
    up.add_argument("-w", "--workspace", required=True, help="workspace name in workflows/workspaces.json")
    up.add_argument("folder", nargs="*", help="folders below its workflows folder, for example _custom/Curated "
                                              "(default: every hand-made _ folder)")
    up.add_argument("--match", help="relative-path glob inside each folder, for example '0_Edit/*'")
    up.add_argument("--apply", action="store_true", help="write, after backing each file up")
    up.add_argument("--verbose", action="store_true", help="list skipped files and reasons")
    version_help = ("template version to bring each workflow to (default: the baseline, {b}); V3 adds ST Prompt and ST "
                    "Adaptations").format(b=versions()["baseline"])
    up.add_argument("--version", choices=versions()["active"], default=versions()["baseline"], help=version_help)
    for name in ("copy", "inplace"):
        p = sub.add_parser(name)
        p.add_argument("source")
        if name == "copy":
            p.add_argument("dest")
        else:
            p.add_argument("--backup-dir", help="required with --apply; must be outside the folder")
        p.add_argument("--root", help="the install's workflows folder SRC sits in, for the path the node derives from "
                                      "(default SRC)")
        p.add_argument("--match", help="relative-path glob, for example '0_Edit/*'")
        p.add_argument("--apply", action="store_true")
        p.add_argument("--verbose", action="store_true", help="list skipped files and reasons")
        p.add_argument("--version", choices=versions()["active"], default=versions()["baseline"], help=version_help)
    sub.add_parser("templates").add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "templates":
        build_templates(args.apply)
        from v3_templates import build_templates as build_v3_templates  # V3 twins derive from the V2 ones just built
        build_v3_templates(args.apply)
        return
    if args.command == "upgrade":
        upgrade_workspace(args)
        return
    run(args)


if __name__ == "__main__":
    main()
