"""Standalone ComfyUI custom nodes; not imported by repository tooling."""

import json
import logging

from nodes import LoadImage

from .folders import ALL, CAP, folder_images, queue_folders
from .naming import CUSTOM, DEFAULT_TEMPLATE, LAYOUT_CHOICES, LAYOUTS, build_prefix, trace_source


LOGGER = logging.getLogger(__name__)
WEB_DIRECTORY = "./web"


def input_root():
    import folder_paths

    return folder_paths.get_input_directory()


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


class STPOCLoadImage(LoadImage):
    CATEGORY = "Sovereign/Prototype"
    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "STRING")
    RETURN_NAMES = ("image", "mask", "filename", "selected")
    FUNCTION = "load_with_filename"
    DESCRIPTION = ("Core LoadImage behavior. 'filename' is the original the image came from: for a generated image, the photo its "
                   "chain started with (read from the prompt saved in each PNG); otherwise the selection itself, with its folders. "
                   "'selected' is always the selection. The 'Queue folder' button queues this workflow once per image in "
                   f"queue_folder (the first {CAP} by name in each folder), runs_per_image times each.")

    @classmethod
    def INPUT_TYPES(cls):
        # Optional and after the core widgets, so workflows saved before these existed load unchanged.
        types = super().INPUT_TYPES()
        try:
            folders = queue_folders(input_root())
        except OSError:
            folders = [ALL]
        types.setdefault("optional", {}).update({
            "queue_folder": (folders, {"default": ALL, "tooltip": (
                f"For the Queue folder button only: the input folder to walk (subfolders included, first {CAP} images "
                "per folder). A normal Run uses the image above.")}),
            "runs_per_image": ("INT", {"default": 1, "min": 1, "max": 64, "tooltip": (
                "For the Queue folder button only: how many runs to queue for each image.")}),
        })
        return types

    @classmethod
    def IS_CHANGED(cls, image, **_):
        return super().IS_CHANGED(image)

    @classmethod
    def VALIDATE_INPUTS(cls, image, queue_folder=ALL, runs_per_image=1):
        # Taking queue_folder here skips the list check, so a saved folder another workspace lacks never blocks a run.
        return super().VALIDATE_INPUTS(image)

    def load_with_filename(self, image: str, queue_folder: str = ALL, runs_per_image: int = 1):
        loaded_image, mask = super().load_image(image)
        source = trace_source(image, read_prompt)
        if source != image:
            LOGGER.info("Sovereign filename POC: %s was made from %s", image, source)
        return loaded_image, mask, source, image


class STPOCFilenamePrefix:
    CATEGORY = "Sovereign/Prototype"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("filename_prefix", "person_name", "image_id", "status", "character", "category")
    FUNCTION = "make_prefix"
    DESCRIPTION = ("Build a safe SaveImage prefix. From the input: {name} {id} {source_stem}, {category} and {character} "
                   "(the <Category>/<Folder>/ the image sits in; the character field wins when filled). From this workflow: "
                   "{group} {stage} {label}, filled in when the workflow is made and editable here.")

    @classmethod
    def INPUT_TYPES(cls):
        # New widgets go after the December 14 ones so saved workflows keep their values in place.
        return {
            "required": {
                "filename": ("STRING", {"forceInput": True}),
                # web/presets.js reads "presets" to show the chosen pattern in custom_template.
                "layout": (LAYOUT_CHOICES, {
                    "default": CUSTOM,
                    "presets": dict(LAYOUTS),
                    "tooltip": "Picking a preset copies its pattern into custom_template; editing that text switches to Custom.",
                }),
                "custom_template": ("STRING", {"default": DEFAULT_TEMPLATE, "multiline": True}),
                "fallback_name": ("STRING", {"default": "Unknown"}),
                "fallback_id": ("STRING", {"default": ""}),
            },
            "optional": {
                "group": ("STRING", {"default": "", "tooltip": "{group}: the output group folder, e.g. sovereign-females"}),
                "stage": ("STRING", {"default": "", "tooltip": "{stage}: the stage folders, e.g. 0_Edit/background"}),
                "label": ("STRING", {"default": "", "tooltip": "{label}: the workflow label, e.g. Qwen_Edit_Background"}),
                "character": ("STRING", {"default": "", "tooltip": "{character}: leave blank to use the input's folder (Angels/Angelica -> Angelica)"}),
            },
        }

    def make_prefix(self, filename: str, layout: str, custom_template: str, fallback_name: str, fallback_id: str,
                    group: str = "", stage: str = "", label: str = "", character: str = ""):
        prefix, identity = build_prefix(filename, layout, custom_template, fallback_name, fallback_id,
                                        group, stage, label, character)
        for warning in identity.warnings:
            LOGGER.warning("Sovereign filename POC: %s", warning)
        status = "\n".join(identity.warnings) if identity.warnings else "Name and image ID recognized."
        return prefix, identity.name, identity.image_id, status, identity.character, identity.category


NODE_CLASS_MAPPINGS = {
    "STPOCLoadImage": STPOCLoadImage,
    "STPOCFilenamePrefix": STPOCFilenamePrefix,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "STPOCLoadImage": "ST POC Load Image + Filename",
    "STPOCFilenamePrefix": "ST POC Filename Prefix",
}


def queue_folder_listing(folder: str) -> tuple[dict, int]:
    """The /sovereign/queue_folder answer: the images the button queues, or an error."""
    try:
        return {"folder": folder, "cap": CAP, "images": folder_images(input_root(), folder)}, 200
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
        body, status = queue_folder_listing(request.query.get("folder", ALL))
        return web.json_response(body, status=status)


register_routes()
