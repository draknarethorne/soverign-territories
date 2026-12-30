"""Pure filename parsing and prefix construction for the standalone ComfyUI POC."""

from dataclasses import dataclass, replace
import hashlib
import json
from pathlib import Path
import re
from string import Formatter


# The default layout is the preferred preset, and the Custom text starts as its pattern; editing that text never changes
# the named presets below. Every preset names the engine, so each engine's renders (Qwen's included) sit in a folder of
# their own, and the variant, straight after the stage folders unless the preset says otherwise.
DEFAULT_LAYOUT = "Category and character folders"
DEFAULT_TEMPLATE = "{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}"
CUSTOM = "Custom"
LAYOUTS = {
    "Character folder, person file": "{group}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}",
    "Character folder and file": "{group}/{character}/{stage}/{variant}/{engine}/{character}_{Engine}_{label}_{name}_{id}",
    DEFAULT_LAYOUT: DEFAULT_TEMPLATE,
    "Person folder": "{group}/{character}/{name}/{stage}/{variant}/{engine}/{Engine}_{label}_{id}",
    "Variant below engine": "{group}/{category}/{character}/{stage}/{engine}/{variant}/{name}_{Engine}_{label}_{id}",
    "Engine before stage": "{group}/{category}/{character}/{engine}/{stage}/{variant}/{name}_{Engine}_{label}_{id}",
    "Engine first": "{group}/{engine}/{category}/{character}/{stage}/{variant}/{name}_{Engine}_{label}_{id}",
}
LAYOUT_CHOICES = [CUSTOM, *LAYOUTS]
# The shape for a prompt queued without the workflow path stamp (another tool or the API) whose stage or label is blank.
NO_SOURCE_TEMPLATE = "{category}/{character}/{name}_{Engine}_{id}"
# The tags in the default template's order; {engine} is the folder form (qwen21) and {Engine} the name form (Qwen21).
FIELDS = ("group", "category", "character", "stage", "engine", "Engine", "variant", "name", "label", "id", "source_stem")
# A stage folder's leading order code: 0_Edit, 0b_Background, 4_Wardrobe.
STAGE_CODE = re.compile(r"^[0-9]+[a-z]?_", re.IGNORECASE)
MODEL_LOADERS = ("UNETLoader", "UnetLoaderGGUF", "CheckpointLoaderSimple")
MODEL_INPUTS = ("unet_name", "ckpt_name")
# Input layout: <Category>/<Character or person folder>/<person>_image_<id>_944x1104.png (Models use the person as the folder).
CATEGORIES = ("Sisters", "Angels", "Models", "Prospects", "Potentials", "Artists", "Various")
LOADERS = ("LoadImage", "STPOCLoadImage")
GENERIC_NAMES = {
    "alpha", "facebook", "female", "image", "input", "male", "output",
    "photo", "pic", "shot", "unknown", "various",
}
MARKER = re.compile(r"^(.*?)_(image|shot|photo|pic)(?:_(.*))?$", re.IGNORECASE)


def _engine_registry() -> dict:
    """{engine key: {"label", "models", ...}} from the generated web/engines.js shipped beside this module."""
    try:
        text = (Path(__file__).with_name("web") / "engines.js").read_text(encoding="utf-8")
        engines = json.loads(text[text.index("{"):text.rindex("}") + 1])["engines"]
        if isinstance(engines, dict) and all(isinstance(e.get("label"), str) for e in engines.values()):
            return engines
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return {"qwen": {"label": "Qwen", "models": ["qwen"]}, "firered": {"label": "FireRed", "models": ["firered"]}}


ENGINES = _engine_registry()


def _engine_labels() -> list[str]:
    """Engine name forms (Qwen, Qwen21, FireRed, ...)."""
    return [e["label"] for e in ENGINES.values()]


# Engine folder and name forms, casefolded, to the name form: qwen21 and Qwen21 -> Qwen21.
ENGINE_WORDS = {form.casefold(): e["label"] for key, e in ENGINES.items() for form in (key, e["label"])}
# Model-name parts to the engine's name form, the most specific first (web/compose.js graphEngine).
MODEL_ENGINES = tuple(sorted(((m.casefold(), e["label"]) for e in ENGINES.values() for m in e.get("models") or ()),
                             key=lambda pair: -len(pair[0])))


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


def split_engine(stage: str, label: str, engine: str = "", variant: str = "",
                 engine_from_label: bool = True) -> tuple[str, str, str, str]:
    """(stage, Engine, variant, label) with the engine kept out of the stage folders and the label.

    An older workflow has no engine field: its label starts with the engine (Qwen21_Edit_Background) and, for engines
    other than Qwen, its stage has the engine folder with the render variant after it (themes/qwen21/Alchemist).
    engine_from_label=False: the label was derived from the workflow's path, so its first word is never the engine."""
    parts = [p for p in stage.replace("\\", "/").split("/") if p]
    engine, label, variant = engine.strip(), label.strip(), variant.strip().replace("\\", "/").strip("/")
    if not engine and engine_from_label:
        head, _, rest = label.partition("_")
        if head and rest:
            engine, label = head, rest
    elif engine and label.casefold().startswith(engine.casefold() + "_"):
        label = label[len(engine) + 1:]
    at = next((i for i, p in enumerate(parts) if engine and p.casefold() == engine.casefold()), None)
    if at is not None:
        variant = variant or "/".join(parts[at + 1:])
        parts = parts[:at]
    return "/".join(parts), engine, variant, label


def without_variant(stage: str, variant: str) -> str:
    """The stage without trailing folders that repeat the variant ({stage} never holds the variant)."""
    parts = [p for p in stage.split("/") if p]
    tail = [p.casefold() for p in variant.split("/") if p]
    if tail and len(parts) >= len(tail) and [p.casefold() for p in parts[len(parts) - len(tail):]] == tail:
        parts = parts[:len(parts) - len(tail)]
    return "/".join(parts)


def with_variant(template: str) -> str:
    """An older template without {variant} gets it straight after {stage}, where the variant folder used to appear."""
    if "{variant}" in template or "{stage}" not in template:
        return template
    return template.replace("{stage}", "{stage}/{variant}", 1)


def drop_field(template: str, field: str) -> str:
    """The template without an empty tag and its separator, so an empty value leaves no empty folder or double '_'."""
    tag = re.escape("{%s}" % field)
    return re.sub(rf"/{tag}(?=/)|{tag}/|_{tag}|{tag}_", "", template)


def workflow_values(template: str, group: str, stage: str, label: str, engine: str = "", variant: str = "",
                    engine_from_label: bool = True) -> dict:
    """The workflow's tags for a template: stage, engine, variant and label arranged so the engine and variant
    appear once, wherever the template puts them. A template without an engine tag gets no engine folder; the stage
    never ends with the variant's folders."""
    used = {field for _, field, _, _ in Formatter().parse(template) if field}
    stage = stage.strip().replace("\\", "/").strip("/")
    if used & {"engine", "Engine"}:
        stage, engine, variant, label = split_engine(stage, label, engine, variant, engine_from_label)
    elif engine.strip():
        engine, label = engine.strip(), label.strip()
        if not label.casefold().startswith(engine.casefold() + "_"):
            label = f"{engine}_{label}" if label else engine
    else:
        label = label.strip()
    variant = variant.strip().replace("\\", "/").strip("/")
    stage = without_variant(stage, variant)
    return {"group": group.strip().strip("/\\"), "stage": stage, "engine": engine.strip().lower(),
            "Engine": engine.strip(), "variant": variant, "label": label}


def prompt_engine(prompt) -> str:
    """The engine (name form) a queued ComfyUI prompt runs, from its model loader's file name, or ""."""
    for node in (prompt or {}).values() if isinstance(prompt, dict) else ():
        if not isinstance(node, dict) or node.get("class_type") not in MODEL_LOADERS:
            continue
        inputs = node.get("inputs") or {}
        model = next((v for k in MODEL_INPUTS if isinstance(v := inputs.get(k), str)), "").casefold()
        found = next((engine for key, engine in MODEL_ENGINES if key in model), "")
        if found:
            return found
    return ""


def source_stamp(extra_pnginfo) -> str:
    """The workflow path the front end stamps into a queued workflow (workflow.extra.st_source), or ""."""
    workflow = extra_pnginfo.get("workflow") if isinstance(extra_pnginfo, dict) else None
    extra = workflow.get("extra") if isinstance(workflow, dict) else None
    source = extra.get("st_source") if isinstance(extra, dict) else None
    return source.strip() if isinstance(source, str) else ""


def workspace_group(workspace: str) -> str:
    """The group for a workflow that names none: the workspace name in lower case with dashes (Viper UI -> viper-ui)."""
    slug = re.sub(r"\s+", "-", workspace.strip()).lower()
    return INVALID_COMPONENT.sub("-", slug).strip("-.")


@dataclass(frozen=True)
class Derived:
    stage: str = ""
    label: str = ""
    variant: str = ""
    engine: str = ""


def derive_source(source: str) -> Derived:
    """Stage, label, variant and engine from a workflow's path relative to the install's workflows folder.

    stage: the folders after a workspace-only root (_custom, _originals ...) and its collection folder (Curated), or after
    a hero folder named like the file, up to an engine folder. engine: that folder, or an engine word in the file name.
    variant: the file name's words after its own folder's words (0b_Background_Basic in 0b_Background -> Basic;
    Relaxed_Front -> Relaxed-Front), else folders below the engine folder. label: the file name without a hero and the
    engine, led by the first stage folder's word (0_Edit -> Edit_0b_Background_Basic) unless it is a generated
    Hero_Engine_label name."""
    parts = [p for p in source.replace("\\", "/").split("/") if p and p != "."]
    if not parts or not parts[-1].casefold().endswith(".json"):
        return Derived()
    words = [w for w in parts.pop()[:-5].split("_") if w]
    engine, below, generated = "", [], False
    at = next((i for i, p in enumerate(parts) if p.casefold() in ENGINE_WORDS), None)
    if at is not None:
        engine, parts, below = ENGINE_WORDS[parts[at].casefold()], parts[:at], parts[at + 1:]
    if parts and parts[0].startswith("_"):
        parts = parts[1:]
        if len(parts) > 1 and not STAGE_CODE.match(parts[0]):
            parts = parts[1:]
    if len(words) > 2 and words[1].casefold() in ENGINE_WORDS:  # a generated name: Hero_Engine_label
        engine, hero, words, generated = engine or ENGINE_WORDS[words[1].casefold()], words[0], words[2:], True
        if parts and parts[0].casefold() == hero.casefold():
            parts = parts[1:]
    elif any(w.casefold() in ENGINE_WORDS for w in words) and not all(w.casefold() in ENGINE_WORDS for w in words):
        engine = engine or next(ENGINE_WORDS[w.casefold()] for w in words if w.casefold() in ENGINE_WORDS)
        words = [w for w in words if w.casefold() not in ENGINE_WORDS]
    variant = "/".join(below)
    own = [w.casefold() for w in parts[-1].split("_") if w] if parts else []
    lowered = [w.casefold() for w in words]
    end = next((i + len(own) for i in range(len(words) - len(own), -1, -1) if own and lowered[i:i + len(own)] == own), -1)
    if 0 <= end < len(words):
        variant = "-".join(words[end:])
    label = "_".join(words)
    word = STAGE_CODE.sub("", parts[0]) if parts and not generated else ""
    if word and label and not (label.casefold() + "_").startswith(word.casefold() + "_"):
        label = f"{word}_{label}"
    return Derived("/".join(parts), label, variant, engine)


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
    *,
    source: str = "",
    prompt=None,
    workspace: str = "",
) -> tuple[str, Identity]:
    """The SaveImage prefix (see resolve_prefix)."""
    prefix, identity, _ = resolve_prefix(filename, layout, custom_template, fallback_name, fallback_id, group, stage, label,
                                         character, engine, variant, find_category=find_category, source=source,
                                         prompt=prompt, workspace=workspace)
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
    *,
    source: str = "",
    prompt=None,
    workspace: str = "",
) -> tuple[str, Identity, dict]:
    """(prefix, identity, tag values): the template filled from the input (name, id, source_stem, character, category)
    and from the workflow (group, stage, engine, variant and label). A filled field is an override; a blank one comes
    from elsewhere, so a workflow needs no field filled in:
    - group: the workspace name as a slug (workspace_group);
    - stage, label and variant: the workflow's path (source, the queue-time stamp; derive_source), only when the stage
      or label is blank; without a path the prompt is named by NO_SOURCE_TEMPLATE;
    - engine: an engine word leading a filled label, the model the prompt loads (prompt_engine), the path, then a
      filled label's first word.
    A value still empty is left out of the path with a note; an empty variant silently.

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
    template = with_variant(template)
    used = {field for _, field, _, _ in Formatter().parse(template) if field}
    notes = []
    group = group.strip() or workspace_group(workspace)
    from_label = bool(label.strip())
    derived = derive_source(source) if source.strip() and not (stage.strip() and label.strip()) else Derived()
    stage, label = stage.strip() or derived.stage, label.strip() or derived.label
    variant = variant.strip() or derived.variant
    if not source.strip() and any(f in used and not v for f, v in (("stage", stage), ("label", label))):
        template, used = NO_SOURCE_TEMPLATE, {"category", "character", "name", "Engine", "id"}
        notes.append("This prompt has no workflow path (st_source); named by " + NO_SOURCE_TEMPLATE + ".")
    head = label.partition("_")[0].casefold() if from_label else ""
    if not engine.strip() and head not in ENGINE_WORDS and used & {"engine", "Engine"}:
        engine = prompt_engine(prompt) or derived.engine
    values = {
        "name": identity.name, "id": identity.image_id, "source_stem": identity.source_stem,
        "character": identity.character, "category": identity.category or "Unsorted",
        **workflow_values(template, group, stage, label, engine, variant, from_label),
    }
    if not values["variant"]:
        template = drop_field(template, "variant")
    for field in ("group", "stage", "engine", "label"):
        tags = ("engine", "Engine") if field == "engine" else (field,)
        if not values[field] and used & set(tags):
            for tag in tags:
                template = drop_field(template, tag)
            notes.append(f"No {field} for this workflow; left out of the path.")
    used = {field for _, field, _, _ in Formatter().parse(template) if field}
    if "category" in used and not identity.category:
        notes.append("No Sisters/Angels/Models... folder in the input path; using 'Unsorted'.")
    if notes:
        identity = replace(identity, warnings=identity.warnings + tuple(notes))
    prefix = template.format_map(values).replace("\\", "/")
    parts = prefix.split("/")
    if any(
        not part or part in {".", ".."} or part != part.strip() or part.endswith(".")
        or INVALID_COMPONENT.search(part) or RESERVED.match(part)
        for part in parts
    ):
        raise ValueError("The prefix must be a safe relative path with a filename, not an absolute or traversal path.")
    return prefix, identity, values
