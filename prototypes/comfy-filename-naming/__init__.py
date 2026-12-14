"""Standalone ComfyUI custom nodes; not imported by repository tooling."""

import logging

from nodes import LoadImage

from .naming import DEFAULT_TEMPLATE, LAYOUTS, build_prefix


LOGGER = logging.getLogger(__name__)


class STPOCLoadImage(LoadImage):
    CATEGORY = "Sovereign/Prototype"
    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("image", "mask", "filename")
    FUNCTION = "load_with_filename"
    DESCRIPTION = "Core LoadImage behavior, plus the selected filename for output naming."

    def load_with_filename(self, image: str):
        loaded_image, mask = super().load_image(image)
        return loaded_image, mask, image


class STPOCFilenamePrefix:
    CATEGORY = "Sovereign/Prototype"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("filename_prefix", "person_name", "image_id", "status")
    FUNCTION = "make_prefix"
    DESCRIPTION = "Build a safe SaveImage prefix from the source filename. Does not discover the workflow filename."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "filename": ("STRING", {"forceInput": True}),
                "layout": (list(LAYOUTS) + ["Custom"],),
                "custom_template": ("STRING", {"default": DEFAULT_TEMPLATE, "multiline": True}),
                "fallback_name": ("STRING", {"default": "Unknown"}),
                "fallback_id": ("STRING", {"default": ""}),
            },
        }

    def make_prefix(
        self,
        filename: str,
        layout: str,
        custom_template: str,
        fallback_name: str,
        fallback_id: str,
    ):
        prefix, identity = build_prefix(filename, layout, custom_template, fallback_name, fallback_id)
        for warning in identity.warnings:
            LOGGER.warning("Sovereign filename POC: %s", warning)
        status = "\n".join(identity.warnings) if identity.warnings else "Name and image ID recognized."
        return prefix, identity.name, identity.image_id, status


NODE_CLASS_MAPPINGS = {
    "STPOCLoadImage": STPOCLoadImage,
    "STPOCFilenamePrefix": STPOCFilenamePrefix,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "STPOCLoadImage": "ST POC Load Image + Filename",
    "STPOCFilenamePrefix": "ST POC Filename Prefix",
}
