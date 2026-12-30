"""Pure filename parsing and prefix construction for the standalone ComfyUI POC."""

from dataclasses import dataclass, replace
import hashlib
import json
from pathlib import Path
import re
from string import Formatter


# The Custom text starts as the preferred preset; editing it never changes the named presets below. Every preset names
# the engine, so each engine's renders (Qwen's included) sit in a folder of their own.
DEFAULT_TEMPLATE = "{group}/{category}/{character}/{stage}/{engine}/{name}_{Engine}_{label}_{id}"
CUSTOM = "Custom"
LAYOUTS = {
    "Character folder, person file": "{group}/{character}/{stage}/{engine}/{name}_{Engine}_{label}_{id}",
    "Character folder and file": "{group}/{character}/{stage}/{engine}/{character}_{Engine}_{label}_{name}_{id}",
    "Category and character folders": DEFAULT_TEMPLATE,
    "Person folder": "{group}/{character}/{name}/{stage}/{engine}/{Engine}_{label}_{id}",
    "Variant below engine": "{group}/{category}/{character}/{stage}/{engine}/{variant}/{name}_{Engine}_{label}_{id}",
    "Engine before stage": "{group}/{category}/{character}/{engine}/{stage}/{name}_{Engine}_{label}_{id}",
    "Engine first": "{group}/{engine}/{category}/{character}/{stage}/{name}_{Engine}_{label}_{id}",
}
LAYOUT_CHOICES = [CUSTOM, *LAYOUTS]
# The tags in the default template's order; {engine} is the folder form (qwen21) and {Engine} the name form (Qwen21).
FIELDS = ("group", "category", "character", "stage", "engine", "Engine", "variant", "name", "label", "id", "source_stem")
# A template without {variant} keeps the variant as the last stage folder; an empty variant drops its separator.
EMPTY_VARIANT = re.compile(r"/\{variant\}(?=/)|\{variant\}/|_\{variant\}|\{variant\}_")
# Input layout: <Category>/<Character or person folder>/<person>_image_<id>_944x1104.png (Models use the person as the folder).
CATEGORIES = ("Sisters", "Angels", "Models", "Prospects", "Potentials", "Artists", "Various")
LOADERS = ("LoadImage", "STPOCLoadImage")
GENERIC_NAMES = {
    "alpha", "facebook", "female", "image", "input", "male", "output",
    "photo", "pic", "shot", "unknown", "various",
}
MARKER = re.compile(r"^(.*?)_(image|shot|photo|pic)(?:_(.*))?$", re.IGNORECASE)


def _engine_labels() -> list[str]:
    """Engine name forms from the generated web/engines.js shipped beside this module (Qwen, Qwen21, FireRed, ...)."""
    try:
        text = (Path(__file__).with_name("web") / "engines.js").read_text(encoding="utf-8")
        engines = json.loads(text[text.index("{"):text.rindex("}") + 1])["engines"]
        return [e["label"] for e in engines.values()]
    except (OSError, ValueError, KeyError, TypeError):
        return ["Qwen", "FireRed"]


# A saved render: <name>_<Engine>_<label>_<counter>; Qwen21 and later engines save without the trailing underscore.
QWEN_OUTPUT = re.compile(
    rf"^(.+?)_(?:{'|'.join(sorted(map(re.escape, _engine_labels()), key=len, reverse=True))})_(.+)_[0-9]{{5,}}_?$",
    re.IGNORECASE)
# pic_<8 hex> is the library's canonical content id for photos without a Facebook or screenshot id (originals.py writes <name>_pic_<8 hex>).
OUTPUT_ID = re.compile(r"[0-9]{10,}|file-[0-9a-f]{12}|pic_[0-9a-f]{8}", re.IGNORECASE)
TRAILING_ID = re.compile(rf"^(.*?)_({OUTPUT_ID.pattern})$", re.IGNORECASE)
RESERVED = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.IGNORECASE)
INVALID_COMPONENT = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


@dataclass(frozen=True)
class Identity:
    name: str
    image_id: str
    source_stem: str
    warnings: tuple[str, ...]
    character: str = ""
    category: str = ""


def clean_filename(filename: str) -> str:
    return re.sub(r" \[(?:input|output|temp)\]$", "", filename.strip().strip("\"'").strip())


def is_generated(filename: str) -> bool:
    """An image ComfyUI saved (an [output] or [temp] selection, or a ..._Qwen_..._00001_ name)."""
    text = filename.strip().strip("\"'").strip()
    stem = clean_filename(text).replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
    return bool(re.search(r" \[(?:output|temp)\]$", text) or QWEN_OUTPUT.fullmatch(stem))


def path_folder(filename: str) -> tuple[str, str]:
    """(category, character) from <Category>/<Folder>/... anywhere in the path, else ("", "")."""
    parts = [p for p in clean_filename(filename).replace("\\", "/").split("/")[:-1] if p]
    known = {c.casefold(): c for c in CATEGORIES}
    for i, part in enumerate(parts[:-1]):
        if part.casefold() in known:
            return known[part.casefold()], safe_component(parts[i + 1])
    return "", ""


def loader_images(prompt) -> list[str]:
    """The distinct images the loaders of a saved ComfyUI prompt (API format) read."""
    found = []
    if isinstance(prompt, dict):
        for node in prompt.values():
            if isinstance(node, dict) and node.get("class_type") in LOADERS:
                image = (node.get("inputs") or {}).get("image")
                if isinstance(image, str) and image not in found:
                    found.append(image)
    return found


def trace_source(image: str, read_prompt, limit: int = 8) -> str:
    """Follow a generated image back through the prompts embedded in each saved PNG to the image the chain started from.

    read_prompt(image) returns that image's saved prompt or None. The walk stops at an image without a
    prompt (an original photo), at a prompt with no loader or several different loaders, or at a loop."""
    seen = {image}
    for _ in range(limit):
        if not is_generated(image):
            break
        found = loader_images(read_prompt(image))
        if len(found) != 1 or found[0] in seen:
            break
        image = found[0]
        seen.add(image)
    return image


def safe_component(value: str) -> str:
    value = INVALID_COMPONENT.sub("-", value.strip()).rstrip(". ")
    if not value or value in {".", ".."}:
        raise ValueError("A filename component must contain usable characters.")
    if RESERVED.match(value):
        value = "_" + value
    return value


def parse_identity(filename: str, fallback_name: str = "Unknown", fallback_id: str = "", character: str = "") -> Identity:
    """Person name and image ID from the filename; category and character from the input folder.

    character: an explicit character (filled in per workflow) wins over the folder; without either, a generated
    image's leading word (Sarazin_Qwen_...) and then the person name stand in, so Models file under the person."""
    category, folder = path_folder(filename)
    filename = clean_filename(filename)
    basename = filename.replace("\\", "/").rsplit("/", 1)[-1]
    if not basename:
        raise ValueError("Select an image filename before building an output prefix.")
    stem = basename.rsplit(".", 1)[0] if "." in basename else basename
    source_stem = safe_component(stem)
    generated = QWEN_OUTPUT.fullmatch(stem)
    candidate = ""
    image_id = ""
    if generated:
        candidate, label = generated.groups()
        legacy = TRAILING_ID.fullmatch(candidate)
        if legacy and legacy.group(1):
            candidate, image_id = legacy.groups()
        trailing = TRAILING_ID.fullmatch("_" + label)
        if trailing:
            image_id = trailing.group(2)
        if image_id.casefold().startswith("pic_"):
            image_id = image_id.lower()
    elif match := MARKER.fullmatch(stem):
        candidate, marker, tail = match.group(1), match.group(2).lower(), match.group(3) or ""
        if marker == "pic":
            id_match = re.match(r"^([0-9a-f]{8})(?:_|$)", tail, re.IGNORECASE)
            if id_match:
                image_id = "pic_" + id_match.group(1).lower()
        else:
            id_match = re.match(r"^([0-9]+)(?:_|$)", tail)
            if id_match:
                image_id = id_match.group(1)
    elif re.fullmatch(r"[0-9]+(?:_[0-9]+x[0-9]+)?", stem):
        image_id = stem.split("_", 1)[0]

    generic = all(part in GENERIC_NAMES or part.isdecimal() for part in candidate.casefold().split("_"))
    name = safe_component(candidate) if not generic and any(c.isalpha() for c in candidate) else ""
    warnings = []
    character = safe_component(character) if character.strip() else folder or (name if generated else "")
    if not name:
        name = safe_component(fallback_name)
        warnings.append(f"No reliable person name in {basename!r}; using {name!r}.")
    if not image_id:
        image_id = safe_component(fallback_id) if fallback_id.strip() else (
            "file-" + hashlib.sha256(basename.encode("utf-8")).hexdigest()[:12]
        )
        warnings.append(f"No reliable image ID in {basename!r}; using {image_id!r}.")
    return Identity(name, image_id, source_stem, tuple(warnings), character or name, category)


def split_engine(stage: str, label: str, engine: str = "", variant: str = "") -> tuple[str, str, str, str]:
    """(stage, Engine, variant, label) with the engine kept out of the stage folders and the label.

    An older workflow has no engine field: its label starts with the engine (Qwen21_Edit_Background) and, for engines
    other than Qwen, its stage has the engine folder with the render variant after it (themes/qwen21/Alchemist)."""
    parts = [p for p in stage.replace("\\", "/").split("/") if p]
    engine, label, variant = engine.strip(), label.strip(), variant.strip().replace("\\", "/").strip("/")
    if not engine:
        head, _, rest = label.partition("_")
        if head and rest:
            engine, label = head, rest
    elif label.casefold().startswith(engine.casefold() + "_"):
        label = label[len(engine) + 1:]
    at = next((i for i, p in enumerate(parts) if engine and p.casefold() == engine.casefold()), None)
    if at is not None:
        variant = variant or "/".join(parts[at + 1:])
        parts = parts[:at]
    return "/".join(parts), engine, variant, label


def workflow_values(template: str, group: str, stage: str, label: str, engine: str = "", variant: str = "") -> dict:
    """The workflow's tags for a template: stage, engine, variant and label arranged so the engine and variant
    appear once, wherever the template puts them. A template without an engine tag gets no engine folder; one
    without {variant} keeps the variant as the last stage folder."""
    used = {field for _, field, _, _ in Formatter().parse(template) if field}
    stage = stage.strip().replace("\\", "/").strip("/")
    if used & {"engine", "Engine"}:
        stage, engine, variant, label = split_engine(stage, label, engine, variant)
    elif engine.strip():
        engine, label = engine.strip(), label.strip()
        if not label.casefold().startswith(engine.casefold() + "_"):
            label = f"{engine}_{label}" if label else engine
    else:
        label = label.strip()
    variant = variant.strip().replace("\\", "/").strip("/")
    if variant and "variant" not in used:
        stage = f"{stage}/{variant}" if stage else variant
    return {"group": group.strip().strip("/\\"), "stage": stage, "engine": engine.strip().lower(),
            "Engine": engine.strip(), "variant": variant, "label": label}


def summary(values: dict, prefix: str) -> str:
    """The resolved tags, one per line in the default template's order, then the prefix: what the node shows after a run."""
    lines = [f"{field}: {values.get(field) or '(blank)'}" for field in FIELDS]
    return "\n".join([*lines, f"prefix: {prefix}"])


def build_prefix(
    filename: str,
    layout: str = CUSTOM,
    custom_template: str = DEFAULT_TEMPLATE,
    fallback_name: str = "Unknown",
    fallback_id: str = "",
    group: str = "",
    stage: str = "",
    label: str = "",
    character: str = "",
    engine: str = "",
    variant: str = "",
    find_category=None,
) -> tuple[str, Identity]:
    """The SaveImage prefix (see resolve_prefix)."""
    prefix, identity, _ = resolve_prefix(filename, layout, custom_template, fallback_name, fallback_id, group, stage, label,
                                         character, engine, variant, find_category=find_category)
    return prefix, identity


def resolve_prefix(
    filename: str,
    layout: str = CUSTOM,
    custom_template: str = DEFAULT_TEMPLATE,
    fallback_name: str = "Unknown",
    fallback_id: str = "",
    group: str = "",
    stage: str = "",
    label: str = "",
    character: str = "",
    engine: str = "",
    variant: str = "",
    find_category=None,
) -> tuple[str, Identity, dict]:
    """(prefix, identity, tag values): the template filled from the input (name, id, source_stem, character, category)
    and from the workflow's own fields (group, stage, engine, variant and label, filled in per workflow and editable).

    find_category(character, name) supplies the category for an image outside any category folder (a root photo)."""
    if layout == CUSTOM:
        template = custom_template
    elif layout in LAYOUTS:
        template = LAYOUTS[layout]
    else:
        raise ValueError(f"Unknown prefix layout: {layout!r}.")

    identity = parse_identity(filename, fallback_name, fallback_id, character)
    if not identity.category and find_category:
        identity = replace(identity, category=find_category(identity.character, identity.name) or "")
    for _, field, format_spec, conversion in Formatter().parse(template):
        if field is not None and (field not in FIELDS or format_spec or conversion):
            raise ValueError("Use only " + ", ".join("{%s}" % f for f in FIELDS) + ", without formatting or conversions.")
    values = {
        "name": identity.name, "id": identity.image_id, "source_stem": identity.source_stem,
        "character": identity.character, "category": identity.category or "Unsorted",
        **workflow_values(template, group, stage, label, engine, variant),
    }
    if not values["variant"]:
        template = EMPTY_VARIANT.sub("", template)
    used = {field for _, field, _, _ in Formatter().parse(template) if field}
    empty = [f for f in ("group", "stage", "engine", "label") if (f in used or (f == "engine" and "Engine" in used))
             and not values[f]]
    if empty:
        raise ValueError("Fill in the node's " + ", ".join(empty) + " field(s); the template uses them.")
    if "category" in used and not identity.category:
        identity = replace(identity, warnings=identity.warnings + ("No Sisters/Angels/Models... folder in the input path; using 'Unsorted'.",))
    prefix = template.format_map(values).replace("\\", "/")
    parts = prefix.split("/")
    if any(
        not part or part in {".", ".."} or part != part.strip() or part.endswith(".")
        or INVALID_COMPONENT.search(part) or RESERVED.match(part)
        for part in parts
    ):
        raise ValueError("The prefix must be a safe relative path with a filename, not an absolute or traversal path.")
    return prefix, identity, values
