"""Standalone ComfyUI custom nodes; not imported by repository tooling."""

import json
import logging

from nodes import LoadImage

from .naming import CUSTOM, DEFAULT_TEMPLATE, LAYOUT_CHOICES, LAYOUTS, LEGACY_LAYOUTS, build_prefix, trace_source


LOGGER = logging.getLogger(__name__)
WEB_DIRECTORY = "./web"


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
                   "'selected' is always the selection.")

    def load_with_filename(self, image: str):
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
                    "presets": {**LAYOUTS, **LEGACY_LAYOUTS},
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
