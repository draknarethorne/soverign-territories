"""Batch-queue many workflows x many input images in a running ComfyUI workspace (NT11), from the command line.

Preview (default) reads the workspace's saved workflows and input folders and prints the jobs. --apply sends that exact
plan to the running ComfyUI; the ST Queue panel in an open browser on that workspace asks once, queues every workflow x
image through its "ST Queue" tab (so subgraphs and custom nodes work as by hand) and reports back here.

    batch_queue.py -w "Sovereign Test" --list
    batch_queue.py -w "Sovereign Test" --images Models Angels Sisters --workflows Female/0_Edit/background --engines qwen21
    batch_queue.py -w "Sovereign Test" --images Models --workflows Female/0_Edit Female/1_Alpha --apply
"""

import argparse
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "sovereign_territories_nodes"))
sys.path.insert(0, str(HERE.parent / "generators"))
import comfy_workflows as cw  # noqa: E402
from folders import CAP, MAX_CAP, folder_images, queue_folders  # noqa: E402
from batch import MAX_RUNS  # noqa: E402
from source_naming import ENGINE_FOLDERS as GENERATED_ENGINES, REGISTRY, STANDARD  # noqa: E402
from workflow_versions import versions as saved_versions  # noqa: E402

# Mirrors sovereign_territories_nodes/web/batch_queue.js; test_batch_queue.py checks both give the same answers.
ORIGINAL = STANDARD
ENGINE_FOLDERS = tuple(GENERATED_ENGINES.values())
ENGINE_KEYS = tuple(REGISTRY["engines"])
BASELINE = REGISTRY["baseline"]
STANDARD_BY_VERSION = REGISTRY["standardByVersion"]
STAGE_FOLDER = re.compile(r"^\d+[a-z]?_(.+)$")
HIDDEN = re.compile(r"^(_templates|_archive|zz_|\.)", re.IGNORECASE)
DEFAULT_URL = "http://127.0.0.1:8188"


def visible(path: str) -> bool:
    return path.endswith(".json") and not any(HIDDEN.match(part) for part in path.split("/"))


def version_in(path: str, choices) -> str:
    """A workflow's template version: its stamp as choices['versions'] lists it (by path), else the baseline."""
    return ((choices or {}).get("versions") or {}).get(path, BASELINE)


def _engine_folder(path: str, version: str):
    folders = path.split("/")[:-1]
    folder = folders[-1].lower() if folders else ""
    if folder in ENGINE_FOLDERS:
        return folder
    return folder if version != BASELINE and folder in ENGINE_KEYS else None


def engine_of(path: str, version: str = BASELINE) -> str:
    """The engine folder, else the version's standard engine (Qwen for V2, Qwen21 for V3)."""
    return _engine_folder(path, version) or STANDARD_BY_VERSION.get(version, ORIGINAL)


def engine_in(path: str, choices) -> str:
    return engine_of(path, version_in(path, choices))


def standard_in(path: str, choices) -> str:
    return STANDARD_BY_VERSION.get(version_in(path, choices), ORIGINAL)


def in_engine_folder(path: str, choices) -> bool:
    return _engine_folder(path, version_in(path, choices)) is not None


def workflow_folders(paths, choices=None) -> list[str]:
    folders = set()
    for path in filter(visible, paths):
        parts = path.split("/")[:-1]
        if in_engine_folder(path, choices):
            parts.pop()
        folders.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))
    return sorted(folders)


def _prefixes(folders) -> tuple[str, ...]:
    return tuple(f"{f}/" for f in ([folders] if isinstance(folders, str) else folders))


def engine_path(path: str, engine: str, label: str):
    """A Qwen workflow's copy for another engine (D/Hero_Qwen_X.json -> D/firered/Hero_FireRed_X.json), as compose.js enginePath."""
    *parts, name = path.split("/")
    if not re.match(r"^[^_]+_Qwen_.+\.json$", name):
        return None
    return "/".join([*parts, engine, re.sub(r"^([^_]+)_Qwen_", rf"\g<1>_{label}_", name)])


def candidates(paths, choices=None) -> list[str]:
    """The installed workflows plus where a composable engine (choices['compose']) would have its copy of a Qwen workflow that has none."""
    real = [p for p in paths if visible(p)]
    have, out = set(real), list(real)
    for engine, rule in ((choices or {}).get("compose") or {}).items():
        for path in real:
            copy = engine_path(path, engine, rule["label"]) if engine_in(path, choices) == ORIGINAL else None
            if copy and copy not in have:
                have.add(copy)
                out.append(copy)
    return out


def composed(path: str, paths) -> bool:
    return path not in paths


def _under(paths, folders, choices):
    prefixes = _prefixes(folders)
    return [p for p in candidates(paths, choices) if p.startswith(prefixes) and offered(p, choices)]


def select_workflows(paths, folders, engines, choices=None) -> list[str]:
    """Workflows under any of the folders (overlapping folders list a workflow once) whose engine is chosen and offered for its stage;
    composed ones included."""
    return sorted({p for p in _under(paths, folders, choices) if engine_in(p, choices) in engines})


def engines_under(paths, folders, choices=None) -> list[str]:
    found = {engine_in(p, choices) for p in _under(paths, folders, choices)}
    return [e for e in (ORIGINAL, *ENGINE_FOLDERS) if e in found]


def preselected_under(paths, folders, choices=None) -> list[str]:
    """The engines used when none are named: those pre-selected for the stage of at least one workflow under the folders;
    when none of them has workflows there, each workflow's standard engine (Qwen, or Qwen21 for V3) where it has one."""
    under = _under(paths, folders, choices)
    found = {engine_in(p, choices) for p in under
             if choices is None or engine_in(p, choices) in choices_for(p, choices)["preselect"]}
    if not found:
        found = {engine_in(p, choices) for p in under if engine_in(p, choices) == standard_in(p, choices)}
    return [e for e in (ORIGINAL, *ENGINE_FOLDERS) if e in found]


def stage_of(path: str, choices: dict) -> str:
    """The workflow's stage from its file name, with the engine and stage words of the engine choices (as comfy_workflows.stage_of);
    a later version's short name (Background.json) takes its stage folder's word (0_Edit -> edit)."""
    m = re.match(rf"^[^_]+_(?:{'|'.join(choices['engineWords'])})_(.+?)(?:\.json)?$", path.split("/")[-1])
    if not m:
        return "other" if version_in(path, choices) == BASELINE else _folder_stage(path, choices)
    parts = m.group(1).split("_")
    if parts[0] == "X":
        return "head" if len(parts) > 1 and parts[1] == "Head" else "poses"
    return choices["stageWords"].get(parts[0], parts[0].lower())


def _folder_stage(path: str, choices: dict) -> str:
    word = next((m.group(1) for m in map(STAGE_FOLDER.match, path.split("/")[:-1]) if m), None)
    return choices["stageWords"].get(word, word.lower()) if word else "other"


def choices_for(path: str, choices: dict) -> dict:
    return choices["stages"].get(stage_of(path, choices), choices["default"])


def offered(path: str, choices) -> bool:
    return choices is None or engine_in(path, choices) in choices_for(path, choices)["offer"]


def saved_workflows(root: pathlib.Path) -> list[str]:
    """Workflow paths relative to the workspace's workflows folder, as ComfyUI's /userdata lists them."""
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*.json") if p.is_file())


def make_plan(paths, input_root, image_folders, folders, engines, cap=CAP, runs=1, choices=None) -> dict:
    """The jobs to queue; ValueError when the choice selects nothing. Without engines, the pre-selected ones are used."""
    folders = [folders] if isinstance(folders, str) else list(dict.fromkeys(folders))
    missing = [f for f in folders if f not in workflow_folders(paths, choices)]
    if missing:
        raise ValueError(f"No workflow folder {', '.join(map(repr, missing))}; see --list.")
    available = engines_under(paths, folders, choices)
    engines = list(engines or preselected_under(paths, folders, choices))
    if not engines:
        raise ValueError(f"No engine is pre-selected under {', '.join(folders)}; name them with --engines ({', '.join(available)}).")
    unknown = [e for e in engines if e not in available]
    if unknown:
        raise ValueError(f"No {', '.join(unknown)} workflows {'offered ' if choices else ''}under {', '.join(folders)}; "
                         f"they have {', '.join(available) or 'none'}.")
    if not 1 <= cap <= MAX_CAP or not 1 <= runs <= MAX_RUNS:
        raise ValueError(f"--cap must be 1 to {MAX_CAP} and --runs 1 to {MAX_RUNS}.")
    workflows = select_workflows(paths, folders, engines, choices)
    images = list(dict.fromkeys(i for f in image_folders for i in folder_images(input_root, f, cap)))
    if not images:
        raise ValueError(f"No images in {', '.join(image_folders)}.")
    return {"workflows": workflows, "images": images, "runs": runs, "engines": engines,
            "composed": [w for w in workflows if composed(w, paths)],
            "jobs": len(workflows) * len(images) * runs, "folders": folders, "source": f"command line: {' '.join(image_folders)} x {' '.join(folders)}"}


def describe(plan, image_folders) -> str:
    return "\n".join([
        f"{len(plan['workflows'])} workflow(s) x {len(plan['images'])} image(s) x {plan['runs']} run(s) = {plan['jobs']} job(s)",
        f"Images from: {', '.join(image_folders)}   Engines: {', '.join(plan['engines'])}",
        f"Workflow folders: {', '.join(plan['folders'])}",
        "Workflows (* composed at queue time from the Qwen workflow):",
        *(f"  {'* ' if w in plan.get('composed', ()) else ''}{w}" for w in plan["workflows"])])


def call(url: str, method: str = "GET", body=None, timeout: float = 15):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        with error:
            try:
                return error.code, json.loads(error.read() or b"{}")
            except ValueError:
                return error.code, {"error": error.reason}


def same_folder(a: str, b) -> bool:
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def send(url: str, plan: dict, input_root, ws: str, claim_timeout: float, wait_timeout: float,
         sleep=time.sleep, out=print, approved: bool = False) -> int:
    """Hands the plan to the running workspace and waits for the browser's result; the exit code. approved (--yes)
    skips the browser's confirmation; a large batch still asks there."""
    base = f"{url.rstrip('/')}/sovereign/batch"
    try:
        status, info = call(base)
    except (urllib.error.URLError, OSError) as error:
        out(f"No ComfyUI answers at {url} ({getattr(error, 'reason', error)}): start {ws} first.")
        return 2
    if status == 404:
        out(f"The ComfyUI at {url} has an older ST node: run comfy-nodes --apply, restart it and hard-refresh the browser.")
        return 2
    if status != 200:
        out(f"The ComfyUI at {url} refused the batch check: {info.get('error', status)}")
        return 2
    if not same_folder(info.get("input", ""), input_root):
        out(f"The ComfyUI at {url} uses {info.get('input') or 'another input folder'}, not {ws} ({input_root}); "
            "pass --url for that workspace.")
        return 2
    body = {k: plan[k] for k in ("workflows", "images", "runs", "source")}
    body["approved"] = approved
    status, batch = call(base, "POST", body)
    if status != 200:
        out(f"Not sent: {batch.get('error', status)}")
        return 2
    batch_id = batch["id"]
    out(f"Sent batch {batch_id} ({batch['jobs']} job(s)) to {batch['browsers']} open browser tab(s); "
        + ("queued there without asking (--yes)." if approved else "confirm it there."))
    waited, state, last = 0.0, "pending", None
    while True:
        status, info = call(f"{base}/{batch_id}")
        state = info.get("state", "unknown") if status == 200 else "unknown"
        if state != last:
            if state == "claimed":
                out("Claimed by a browser; queueing in its ST Queue tab (stay on that tab).")
            last = state
        if state == "done":
            result = info["result"]
            out(f"Queued {result['queued']} of {batch['jobs']} job(s).")
            for skipped in result["skipped"]:
                out(f"  skipped {skipped}")
            if result["stopped"]:
                out(f"Stopped: {result['stopped']}")
            return 0 if not result["stopped"] and not result["skipped"] else 1
        if state not in ("pending", "claimed"):
            out(f"Batch {batch_id} is {state}; check ComfyUI.")
            return 1
        if state == "pending" and waited >= claim_timeout:
            call(f"{base}/{batch_id}/cancel", "POST", {})
            out(f"No browser claimed it within {claim_timeout:g}s, so it was withdrawn. Open {ws} in the browser "
                "(hard-refresh after a node update) and retry.")
            return 1
        if waited >= wait_timeout:
            out(f"Still {state} after {wait_timeout:g}s; the browser carries on, check its ST Queue tab.")
            return 1
        sleep(1)
        waited += 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("-w", "--workspace", required=True, help='e.g. "Sovereign Test"')
    parser.add_argument("--list", action="store_true", help="list the input image folders and workflow folders, then stop")
    parser.add_argument("--images", nargs="+", metavar="FOLDER", help="input folders: Models Angels Sisters, or Models/catalina_moreno")
    parser.add_argument("--workflows", nargs="+", metavar="FOLDER",
                        help="workflow folder(s), subfolders included: Female/0_Edit/background Female/0_Edit/pose")
    parser.add_argument("--engines", nargs="+", metavar="ENGINE",
                        help=f"default: those the workspace pre-selects under the folder ({ORIGINAL}, {', '.join(ENGINE_FOLDERS)}; "
                             "workspaces.json engineChoices)")
    parser.add_argument("--cap", type=int, default=CAP, help=f"at most images per character (default {CAP})")
    parser.add_argument("--runs", type=int, default=1, help="runs per image (default 1)")
    parser.add_argument("--apply", action="store_true", help="send to the running workspace's ST Queue panel (default: preview)")
    parser.add_argument("--yes", action="store_true",
                        help="with --apply, queue without the browser's confirmation (unattended runs); a large batch still asks")
    parser.add_argument("--url", default=DEFAULT_URL, help=f"the workspace's ComfyUI (default {DEFAULT_URL})")
    parser.add_argument("--claim-timeout", type=float, default=60, help="seconds to wait for a browser to take it")
    parser.add_argument("--wait-timeout", type=float, default=3600, help="seconds to wait for the result")
    args = parser.parse_args(argv)

    cfg = cw.load_cfg()
    if args.workspace not in cfg["workspaces"]:
        parser.error(f"unknown workspace {args.workspace!r}")
    root, inputs = cw.install_dir(cfg, args.workspace), cw.input_dir(cfg, args.workspace)
    if not root.is_dir():
        parser.error(f"no workflows folder {root}")
    paths = saved_workflows(root)
    choices = {**cw.engine_choices_doc(cfg, args.workspace), "versions": saved_versions(root)}
    if args.list:
        print("Input image folders:")
        print("\n".join(f"  {f}" for f in queue_folders(inputs)[1:]))
        print("Workflow folders (engines offered; pre-selected marked *):")
        print("\n".join(f"  {f}  ({', '.join(e + ('*' if e in preselected_under(paths, f, choices) else '') for e in engines_under(paths, f, choices))})"
                        for f in workflow_folders(paths, choices)))
        return 0
    if not args.images or not args.workflows:
        parser.error("--images and --workflows are required (or --list)")
    try:
        plan = make_plan(paths, inputs, args.images, [f.strip("/") for f in args.workflows], args.engines, args.cap, args.runs,
                         choices)
    except ValueError as error:
        print(f"Nothing to queue: {error}")
        return 2
    print(describe(plan, args.images))
    if not args.apply:
        print("Preview only: add --apply to send it to the running workspace.")
        return 0
    return send(args.url, plan, inputs, args.workspace, args.claim_timeout, args.wait_timeout, approved=args.yes)


if __name__ == "__main__":
    sys.exit(main())
