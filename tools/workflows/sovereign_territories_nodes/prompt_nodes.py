"""ST Prompt and ST Adaptations, the V3 prompt nodes (docs/design/st-comfyui-panels.md, "Prompt slots in the nodes and
panels"). The swap and render logic is in adaptations.py; this module is only the ComfyUI node surface."""

import logging
from pathlib import Path

from .adaptations import CATALOGUE_FILE, SLOTS, USE_CURRENT, adapt, option_values, read_json
from .naming import prompt_engine, source_stamp
from .slot_negatives import swap_negative

LOGGER = logging.getLogger(__name__)
ENGINE_CHOICES_FILE = "st-engine-choices.json"  # published per install by deploy: the engines' prompt rules ("compose")


def user_file(name: str):
    """A file the install publishes next to its workflows folder (ComfyUI/user/default), or None outside ComfyUI."""
    try:
        import folder_paths

        return Path(folder_paths.get_user_directory()) / "default" / name
    except (ImportError, AttributeError, TypeError):
        return None


def published(name: str):
    path = user_file(name)
    return read_json(path) if path else None


def published_key(*names: str) -> str:
    """Size and modification time of each published file ('-' when missing): changes when deploy republishes it."""
    parts = []
    for name in names:
        path = user_file(name)
        try:
            stat = path.stat()
            parts.append(f"{name}:{stat.st_size}:{stat.st_mtime_ns}")
        except (AttributeError, OSError):
            parts.append(f"{name}:-")
    return "|".join(parts)


class STPrompt:
    """The complete prompt as written: the only place a V3 workflow's prompt is edited."""

    CATEGORY = "Sovereign"
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("prompt", "negative")
    FUNCTION = "texts"
    DESCRIPTION = ("The complete prompt, generated or written by hand: edit it here. ST Adaptations swaps the chosen "
                   "options in 'prompt'; 'negative' goes to the engine when it takes one.")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "prompt": ("STRING", {"default": "", "multiline": True}),
            "negative": ("STRING", {"default": "", "multiline": True}),
        }}

    def texts(self, prompt: str, negative: str):
        return (prompt, negative)


class STAdaptations:
    """Swaps the chosen options (slots in code) in ST Prompt's text, then renders it for the engine that runs it."""

    CATEGORY = "Sovereign"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("prompt", "variant", "summary", "negative")  # negative last: saved links keep their slots
    FUNCTION = "adapt"
    DESCRIPTION = ("Adaptations off ('Use current prompt') passes the prompt through unchanged. On, each option set to a "
                   "choice replaces that option's lines (Pose: Stance, Head and Pose); 'Use current' keeps the "
                   "prompt's own text. The prompt is then written the way the running engine needs it. 'variant' is the "
                   "swapped choice, for the filename prefix; blank when nothing is swapped. 'negative' is ST Prompt's "
                   "negative with the chosen option's negative line in place of the current one.")

    @classmethod
    def INPUT_TYPES(cls):
        catalogue = published(CATALOGUE_FILE)
        return {
            "required": {
                "prompt": ("STRING", {"forceInput": True}),
                # No label_on/label_off: unlabelled, the frontend draws a switch, as the stock templates' toggles.
                "adaptations": ("BOOLEAN", {"default": False, "tooltip": (
                    "Off (Use current prompt): queue the prompt as written. On: apply the options below.")}),
                # web/adaptations.js shows each choice's group and name; the saved value is the choice id.
                "pose": (option_values(catalogue, "pose"), {"default": USE_CURRENT, "tooltip": (
                    "Use current: the prompt's own pose. A choice replaces its Stance, Head and Pose lines.")}),
            },
            "optional": {
                "override": ("STRING", {"default": "", "multiline": True, "advanced": True, "tooltip": (
                    "'Keyword: value' lines applied after the choices, e.g. 'Pose: arms raised.' Gives no variant.")}),
                "set": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "The art set whose choices the picker offers; filled, it overrides the workflow's set stamp "
                    "(extra.st_set, written by the generator). Blank and unstamped: the whole catalogue.")}),
                "engine": ("STRING", {"default": "", "advanced": True, "tooltip": (
                    "The engine to write the prompt for. Blank: the model the workflow loads.")}),
                "negative": ("STRING", {"forceInput": True, "tooltip": (
                    "ST Prompt's negative. The chosen option's negative line replaces the current one.")}),
            },
            # "queued": the whole queued prompt (its model loader names the engine); the node's own text is "prompt".
            "hidden": {"queued": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
        }

    @classmethod
    def VALIDATE_INPUTS(cls, **_):
        # A choice another install has not published yet is reported by name at run time, not as a bare list error.
        return True

    @classmethod
    def IS_CHANGED(cls, **_):
        # The swap reads the published choices at run time, so a republished catalogue must not reuse a cached swap.
        return published_key(CATALOGUE_FILE, ENGINE_CHOICES_FILE)

    def adapt(self, prompt: str, adaptations: bool = False, pose: str = USE_CURRENT, override: str = "",
              set: str = "", engine: str = "", negative: str = "", queued=None, extra_pnginfo=None,  # noqa: A002
              **_):
        # The cache key: web/stamp.js adds st_key (path stamp and model files), as on the prefix node.
        picks = dict(zip(SLOTS, (pose,)))
        catalogue = published(CATALOGUE_FILE)
        text, variant, note = adapt(prompt, adaptations, picks, override, catalogue,
                                    engine.strip() or prompt_engine(queued), published(ENGINE_CHOICES_FILE),
                                    source_stamp(extra_pnginfo))
        negative, negative_note = swap_negative(negative or "", adaptations, picks, catalogue)
        note = "\n".join(n for n in (note, negative_note) if n)
        LOGGER.info("ST Adaptations: %s", note.replace("\n", "; "))
        return (text, variant, note, negative)
