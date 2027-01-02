"""Standalone ComfyUI custom nodes; not imported by repository tooling."""

import json
import logging
import time
from pathlib import Path

from nodes import LoadImage

from .batch import EVENT, BatchBoard, batch_request
from .adaptations import CATALOGUE_FILE
from .prompt_nodes import STAdaptations, STPrompt, published
from .resolved_prompt import STResolvedPrompt
from .folders import ALL, CAP, MAX_CAP, folder_images, person_category, queue_folders
from .jobs import finished_job, queued_job, running_workflow, summarize
from . import naming
from .naming import DEFAULT_LAYOUT, DEFAULT_TEMPLATE, LAYOUT_CHOICES, LAYOUTS, resolve_prefix, source_stamp, summary, trace_source
from .upgrade import UpgradeError, new_run
from .upgrade import apply as upgrade_workflows
from .workflow_versions import versions as workflow_versions


LOGGER = logging.getLogger(__name__)
WEB_DIRECTORY = "./web"
HISTORY_ITEMS = 3000  # finished jobs the ST Jobs summary looks back over


def input_root():
    import folder_paths

    return folder_paths.get_input_directory()


def input_category(*names: str) -> str:
    """The input folder's category for a person whose image is outside one (a root photo), or ""."""
    try:
        return person_category(input_root(), *names)
    except (ImportError, OSError):
        return ""


WORKSPACE_FILE = "st-workspace.json"  # {"workspace": "Sovereign Test"}, published per install by comfy-nodes and deploy


def workspace_name(user_dir: Path, base: Path) -> tuple[str, bool]:
    """(the install's workspace name, whether it was published): the published name, else the install folder's name
    (the folder holding ComfyUI)."""
    try:
        name = json.loads((Path(user_dir) / "default" / WORKSPACE_FILE).read_text(encoding="utf-8")).get("workspace")
        if isinstance(name, str) and name.strip():
            return name.strip(), True
    except (OSError, ValueError, AttributeError):
        pass
    base = Path(base)
    return (base.parent.name if base.name.casefold() == "comfyui" else base.name), False


def install_workspace() -> tuple[str, bool]:
    try:
        import folder_paths

        return workspace_name(folder_paths.get_user_directory(), folder_paths.base_path)
    except (ImportError, AttributeError, TypeError):
        return "", False


def install_workflows():
    """The install's saved-workflows folder, where a stamped workflow's neighbours are listed; None outside ComfyUI."""
    try:
        import folder_paths

        return Path(folder_paths.get_user_directory()) / "default" / "workflows"
    except (ImportError, AttributeError, TypeError):
        return None


naming.WORKFLOWS_ROOT = install_workflows()


def read_prompt(image: str):
    """The ComfyUI prompt saved inside a generated PNG chosen in a loader ("name.png [output]" or an input path), or None."""
    try:
        import folder_paths
        from PIL import Image

        with Image.open(folder_paths.get_annotated_filepath(image)) as picture:
            text = picture.info.get("prompt")
        return json.loads(text) if text else None
    except Exception:  # an unreadable or foreign file only ends the trace
        return None


class STLoadImage(LoadImage):
    CATEGORY = "Sovereign"
    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "STRING")
    RETURN_NAMES = ("image", "mask", "filename", "selected")
    FUNCTION = "load_with_filename"
    DESCRIPTION = ("Core LoadImage behavior. 'filename' is the original the image came from: for a generated image, the photo its "
                   "chain started with (read from the prompt saved in each PNG); otherwise the selection itself, with its folders. "
                   "'selected' is always the selection. To batch a folder, use the ST Folder Queue node.")

    def load_with_filename(self, image: str):
        loaded_image, mask = super().load_image(image)
        source = trace_source(image, read_prompt)
        if source != image:
            LOGGER.info("ST Load Image: %s was made from %s", image, source)
        return loaded_image, mask, source, image

    @classmethod
    def INPUT_TYPES(cls):
        # Core LoadImage lists only the input folder's top level; the batch tabs set category images
        # ("Sisters/Drakness/x.png"), which ComfyUI's pre-run check would otherwise call missing.
        types = super().INPUT_TYPES()
        try:
            extra = folder_images(input_root(), ALL, 10**9)
        except (ImportError, OSError):
            return types
        files, options = types["required"]["image"]
        known = set(files)
        types["required"]["image"] = (list(files) + [f for f in extra if f not in known], options)
        return types


class STFolderQueue:
    """Browser-only batch control: its Queue folder button (web/folder_queue_button.js) sets the workflow's image loader to
    each file in turn and queues it. It never runs: it has no outputs, and the browser leaves it out of the job."""

    CATEGORY = "Sovereign"
    RETURN_TYPES = ()
    FUNCTION = "noop"
    DESCRIPTION = ("Queue this workflow once per image in queue_folder: at most max_images_per_character per character "
                   "(Category/Character folder, subfolders included, first by name), runs_per_image times each. "
                   "The workflow needs exactly one image loader. A normal Run ignores this node.")

    @classmethod
    def INPUT_TYPES(cls):
        try:
            folders = queue_folders(input_root())
        except OSError:
            folders = [ALL]
        return {"required": {
            "queue_folder": (folders, {"default": ALL, "tooltip": (
                "The input folder to walk, subfolders included: all categories, a category or a character folder.")}),
            "max_images_per_character": ("INT", {"default": CAP, "min": 1, "max": MAX_CAP, "tooltip": (
                "The most images queued for each character (its subfolders included), first by name.")}),
            "runs_per_image": ("INT", {"default": 1, "min": 1, "max": 64, "tooltip": "How many runs to queue for each image."}),
        }}

    @classmethod
    def VALIDATE_INPUTS(cls, **_):
        # A saved folder another workspace lacks never blocks anything.
        return True

    def noop(self, **_):
        return ()


class STFilenamePrefix:
    CATEGORY = "Sovereign"
    # The prefix, then a readable list of every tag's value, then each tag in the default template's order.
    RETURN_NAMES = ("filename_prefix", "summary", "group", "category", "character", "stage", "engine", "variant",
                    "name", "label", "id", "source_stem", "status")
    RETURN_TYPES = ("STRING",) * len(RETURN_NAMES)
    FUNCTION = "make_prefix"
    DESCRIPTION = ("Build a safe SaveImage prefix. Group is the only field you might set; leave the rest blank. "
                   "From the input: {name} {id} {source_stem}, {category} and {character} "
                   "(the <Category>/<Folder>/ the image sits in, or for a root photo the one category holding its person's "
                   "folder). From this workflow: {group} (blank: the workspace name, e.g. sovereign-test), and "
                   "{stage} {variant} {label} from the workflow's saved path and {engine}/{Engine} from the model it "
                   "loads. The advanced inputs override any of these when filled. A text-to-image workflow leaves "
                   "filename unlinked: its render is named from the workflow, without an image ID. The summary output "
                   "lists every tag's value after a run.")

    @classmethod
    def INPUT_TYPES(cls):
        # New widgets go after the December 14 ones so saved workflows keep their values in place.
        return {
            "required": {
                # web/presets.js reads "presets" to show the chosen pattern in custom_template.
                "layout": (LAYOUT_CHOICES, {
                    "default": DEFAULT_LAYOUT,
                    "presets": dict(LAYOUTS),
                    "tooltip": "Picking a preset copies its pattern into custom_template; editing that text switches to Custom.",
                }),
                "custom_template": ("STRING", {"default": DEFAULT_TEMPLATE, "multiline": True}),
                # Advanced: rarely changed, so they sit behind "Show advanced inputs" (user, January 1, 2027).
                "fallback_name": ("STRING", {"default": "Unknown", "advanced": True, "tooltip": (
                    "{name} when the input gives none")}),
                "fallback_id": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "{id} when the input gives none")}),
            },
            "optional": {
                # Unlinked in a text-to-image workflow (no input image): the render is named from the workflow.
                "filename": ("STRING", {"forceInput": True}),
                "group": ("STRING", {"default": "", "tooltip": (
                    "{group}: the output group folder. Blank: the workspace name, e.g. sovereign-test")}),
                "stage": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "{stage}: the stage folders, e.g. 0_Edit/0b_Background. Blank: from the workflow's saved path")}),
                "label": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "{label}: the workflow label, e.g. 0b_Background_Basic. Blank: from the workflow's file name, "
                    "led by the last stage folder's word when the name lacks it")}),
                "character": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "{character}: leave blank to use the input's folder (Angels/Angelica -> Angelica)")}),
                "engine": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "{Engine} as written (Qwen21) and {engine} in lower case (qwen21). Blank: the model the workflow "
                    "loads")}),
                "variant": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "{variant}: the render variant, e.g. Basic. Blank: from the workflow's name against the other "
                    "workflows in its folder; none leaves no folder")}),
            },
            "hidden": {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
        }

    def make_prefix(self, filename: str = "", layout: str = DEFAULT_LAYOUT, custom_template: str = DEFAULT_TEMPLATE,
                    fallback_name: str = "Unknown", fallback_id: str = "",
                    group: str = "", stage: str = "", label: str = "", character: str = "", engine: str = "",
                    variant: str = "", prompt=None, extra_pnginfo=None):
        # No IS_CHANGED (ComfyUI calls it without the hidden inputs): the front end adds an undeclared st_key input
        # (web/stamp.js: the path stamp and model files) to the queued prompt, which ComfyUI's cache signature includes.
        workspace, published = ("", True) if group.strip() else install_workspace()
        prefix, identity, values = resolve_prefix(filename, layout, custom_template, fallback_name, fallback_id,
                                                  group, stage, label, character, engine, variant,
                                                  find_category=input_category, source=source_stamp(extra_pnginfo),
                                                  prompt=prompt, workspace=workspace)
        warnings = identity.warnings
        if not published and workspace:
            warnings += (f"No published workspace name ({WORKSPACE_FILE}); group from the install folder {workspace!r}.",)
        for warning in warnings:
            LOGGER.warning("ST Filename Prefix: %s", warning)
        recognized = "Name and image ID recognized." if values["id"] or values["source_stem"] else (
            "No input image: named from the workflow.")
        status = "\n".join(warnings) if warnings else recognized
        status += f"\nEngine: {values['Engine'] or '(none found)'}"
        return (prefix, summary(values, prefix), values["group"], values["category"], values["character"],
                values["stage"], values["Engine"], values["variant"], values["name"], values["label"], values["id"],
                values["source_stem"], status)


NODE_CLASS_MAPPINGS = {
    "STLoadImage": STLoadImage,
    "STFilenamePrefix": STFilenamePrefix,
    "STFolderQueue": STFolderQueue,
    "STPrompt": STPrompt,
    "STAdaptations": STAdaptations,
    "STResolvedPrompt": STResolvedPrompt,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "STLoadImage": "ST Load Image",
    "STFilenamePrefix": "ST Filename Prefix",
    "STFolderQueue": "ST Folder Queue",
    "STPrompt": "ST Prompt",
    "STAdaptations": "ST Adaptations",
    "STResolvedPrompt": "ST Resolved Prompt",
}


def queue_folder_listing(folder: str, cap=CAP) -> tuple[dict, int]:
    """The /sovereign/queue_folder answer: the images the button queues, or an error."""
    try:
        cap = int(cap)
        if not 1 <= cap <= MAX_CAP:
            raise ValueError(f"max_images_per_character must be 1 to {MAX_CAP}, not {cap}.")
        return {"folder": folder, "cap": cap, "images": folder_images(input_root(), folder, cap)}, 200
    except (ValueError, OSError) as error:
        return {"error": str(error)}, 400


def register_routes():
    try:
        from aiohttp import web
        from server import PromptServer
    except ImportError:  # outside ComfyUI
        return
    if getattr(PromptServer, "instance", None) is None:
        return

    @PromptServer.instance.routes.get("/sovereign/queue_folder")
    async def queue_folder(request):
        body, status = queue_folder_listing(request.query.get("folder", ALL), request.query.get("cap", CAP))
        return web.json_response(body, status=status)

    @PromptServer.instance.routes.get("/sovereign/slot_choices")
    async def slot_choices(request):
        catalogue = published(CATALOGUE_FILE)
        if catalogue is None:
            return web.json_response({"error": f"No {CATALOGUE_FILE}; run bin\\comfy-nodes.cmd --apply."}, status=404)
        return web.json_response(catalogue)

    board = BatchBoard()

    async def batch(request):
        server = PromptServer.instance
        parts = [p for p in request.match_info.get("rest", "").split("/") if p]
        body = None
        if request.method == "POST" and request.can_read_body:
            try:
                body = await request.json()
            except ValueError:
                return web.json_response({"error": "The body must be JSON."}, status=400)
        try:
            root = str(input_root())
        except (ImportError, OSError):
            root = ""
        answer, status, announce = batch_request(board, request.method, parts, body, root, len(server.sockets))
        if announce:
            await server.send_json(EVENT, {"id": announce, "jobs": answer["jobs"]})
        return web.json_response(answer, status=status)

    for method in ("GET", "POST"):
        PromptServer.instance.routes.route(method, "/sovereign/batch")(batch)
        PromptServer.instance.routes.route(method, "/sovereign/batch/{rest:.*}")(batch)

    @PromptServer.instance.routes.get("/sovereign/running_workflow")
    async def running(request):
        running, _ = PromptServer.instance.prompt_queue.get_current_queue_volatile()
        found = running_workflow(running, request.query.get("id"))
        if found is None:
            return web.json_response({"error": "No running job has a workflow to show."}, status=404)
        return web.json_response(found)

    @PromptServer.instance.routes.get("/sovereign/jobs")
    async def jobs(request):
        prompt_queue = PromptServer.instance.prompt_queue
        running, waiting = prompt_queue.get_current_queue_volatile()
        finished = prompt_queue.get_history(max_items=HISTORY_ITEMS, map_function=finished_job)
        now = time.time()
        midnight = time.mktime(time.localtime(now)[:3] + (0, 0, 0, 0, 0, -1))
        try:
            recent, upcoming = (min(int(request.query.get(k, 8)), 50) for k in ("recent", "upcoming"))
        except ValueError:
            return web.json_response({"error": "recent and upcoming must be numbers."}, status=400)
        return web.json_response(summarize([queued_job(i) for i in running], [queued_job(i) for i in waiting],
                                           list(finished.values()), round(now * 1000), round(midnight * 1000),
                                           recent, upcoming))

    @PromptServer.instance.routes.get("/sovereign/workflow_versions")
    async def versions(request):
        import folder_paths

        workflows = Path(folder_paths.get_user_directory()) / "default" / "workflows"
        return web.json_response({"versions": workflow_versions(workflows)})

    @PromptServer.instance.routes.post("/sovereign/upgrade")
    async def upgrade(request):
        import folder_paths

        try:
            body = await request.json()
        except ValueError:
            return web.json_response({"error": "The body must be JSON."}, status=400)
        comfy = Path(folder_paths.base_path)
        workflows = Path(folder_paths.get_user_directory()) / "default" / "workflows"
        try:
            done = upgrade_workflows(body, workflows, comfy, comfy.parent / ".sovereign" / "workflow-backups", new_run())
        except UpgradeError as error:
            return web.json_response({"error": str(error)}, status=400)
        logging.info("[ST Upgrade] wrote %d, moved away %d workflow(s); backups in %s", len(done["written"]),
                     len(done["removed"]), done["backupFolder"] or "(none needed)")
        return web.json_response(done)


register_routes()
