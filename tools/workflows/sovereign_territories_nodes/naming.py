"""Pure filename parsing and prefix construction for the ST filename nodes."""

from dataclasses import dataclass, replace
import hashlib
import json
from pathlib import Path
import re
from string import Formatter
import sys

try:  # installed: bin\comfy-nodes.cmd copies the shared module into this package
    from .prefix_naming import (CUSTOM, DEFAULT_LAYOUT, DEFAULT_TEMPLATE, LAYOUTS, STAGE_CODE, Derived, derive_workflow,
                                engine_words, with_variant)
except ImportError:  # the repository: tools/naming/prefix_naming.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "naming"))
    from prefix_naming import (CUSTOM, DEFAULT_LAYOUT, DEFAULT_TEMPLATE, LAYOUTS, STAGE_CODE, Derived,  # noqa: F401
                               derive_workflow, engine_words, with_variant)


# The layouts live in the shared module: the default is the preferred preset, and the Custom text starts as its
# pattern; editing that text never changes the named presets. Every preset names the engine, so each engine's renders
# (Qwen's included) sit in a folder of their own, and the variant, straight after the stage folders unless the preset
# says otherwise.
LAYOUT_CHOICES = [CUSTOM, *LAYOUTS]
# The shape for a prompt queued without the workflow path stamp (another tool or the API) whose stage or label is blank.
NO_SOURCE_TEMPLATE = "{category}/{character}/{name}_{Engine}_{id}"
# The tags in the default template's order; {engine} is the folder form (qwen21) and {Engine} the name form (Qwen21).
FIELDS = ("group", "category", "character", "stage", "engine", "Engine", "variant", "name", "label", "id", "source_stem")
MODEL_LOADERS = ("UNETLoader", "UnetLoaderGGUF", "CheckpointLoaderSimple")
MODEL_INPUTS = ("unet_name", "ckpt_name")
# Input layout: <Category>/<Character or person folder>/<person>_image_<id>_944x1104.png (Models use the person as the folder).
CATEGORIES = ("Sisters", "Angels", "Models", "Prospects", "Potentials", "Artists", "Various")
# The ST node types.
LOADERS = ("LoadImage", "STLoadImage")
PREFIX_TYPES = ("STFilenamePrefix",)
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
ENGINE_WORDS = engine_words(ENGINES)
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


def no_input_identity(character: str, hero: str, fallback_name: str, fallback_id: str) -> Identity:
    """The identity of a workflow with no input image (a text-to-image prompt): named by the character field, else the
    generated workflow's hero, else the fallback name; the id is the fallback id or none, and there is no category."""
    who = safe_component(character) if character.strip() else safe_component(hero) if hero.strip() else ""
    name = who or (safe_component(fallback_name) if fallback_name.strip() else "")
    image_id = safe_component(fallback_id) if fallback_id.strip() else ""
    return Identity(name, image_id, "", (), who, "")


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
    if at is None:  # an engine folder for another engine than the model's (the mismatch is noted by resolve_prefix)
        at = next((i for i, p in enumerate(parts) if p.casefold() in ENGINE_WORDS), None)
    if at is not None:
        variant = variant or "/".join(parts[at + 1:])
        parts = parts[:at]
    return "/".join(parts), engine, variant, label


def without_variant(stage: str, variant: str) -> str:
    """A filled stage without trailing folders that repeat the variant exactly ({stage} never holds the variant): the
    older node added the variant to the stage as it was. A source folder that only differs in case (enhance beside the
    Enhance variant) stays."""
    parts = [p for p in stage.split("/") if p]
    tail = [p for p in variant.split("/") if p]
    if tail and len(parts) >= len(tail) and parts[len(parts) - len(tail):] == tail:
        parts = parts[:len(parts) - len(tail)]
    return "/".join(parts)


def without_character(stage: str, identity) -> str:
    """A path-derived stage without folders naming the input's character or person ({character} already shows it):
    _originals/Drakness/4_Wardrobe for a Drakness input is _originals/4_Wardrobe (user, December 30)."""
    own = {v.casefold() for v in (identity.character, identity.name) if v}
    return "/".join(p for p in stage.split("/") if p and p.casefold() not in own)


def drop_field(template: str, field: str) -> str:
    """The template without an empty tag and its separator, so an empty value leaves no empty folder or double '_'."""
    tag = re.escape("{%s}" % field)
    return re.sub(rf"/{tag}(?=/)|{tag}/|_{tag}|{tag}_", "", template)


def workflow_values(template: str, group: str, stage: str, label: str, engine: str = "", variant: str = "",
                    engine_from_label: bool = True, stage_filled: bool = True) -> dict:
    """The workflow's tags for a template: stage, engine, variant and label arranged so the engine and variant
    appear once, wherever the template puts them. A template without an engine tag gets no engine folder; a filled
    stage never ends with the variant's folders (one from the path never holds them)."""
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
    stage = without_variant(stage, variant) if stage_filled else stage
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


# The install's workflows folder (ComfyUI/user/default/workflows); __init__.py sets it inside ComfyUI. A stamped
# workflow's neighbours (the other files in its folder) are listed from it.
WORKFLOWS_ROOT = None


def neighbour_files(source: str) -> list[str]:
    """The file names in the stamped workflow's folder below WORKFLOWS_ROOT; [] outside ComfyUI or for a path that
    leaves that folder."""
    if WORKFLOWS_ROOT is None or not source.strip():
        return []
    try:
        root = Path(WORKFLOWS_ROOT).resolve()
        folder = (root / source.strip().replace("\\", "/")).parent.resolve()
        if folder != root and root not in folder.parents:
            return []
        return [p.name for p in folder.iterdir() if p.is_file()]
    except OSError:
        return []


def derive_source(source: str, neighbours=None) -> Derived:
    """Stage, label, variant and engine from a workflow's saved path (prefix_naming.derive_workflow). neighbours: the file
    names in its folder; None lists them from WORKFLOWS_ROOT."""
    return derive_workflow(source, neighbour_files(source) if neighbours is None else neighbours, ENGINE_WORDS)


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
    - stage, label and variant: the workflow's path (source, the queue-time stamp; derive_source, with the variant by
      the neighbour rule among the files in its folder), only when the stage or label is blank; without a path the
      prompt is named by NO_SOURCE_TEMPLATE;
    - engine: the model the prompt loads (prompt_engine), else an engine word leading a filled label, else the path;
      a label or path naming another engine than the model gives a note.
    A value still empty is left out of the path with a note; an empty variant silently.
    filename blank (a text-to-image workflow, no input image): no_input_identity names the render by the character
    field, else the generated workflow's hero, else the fallback name; category, character, id and source_stem are left
    out when empty.

    find_category(character, name) supplies the category for an image outside any category folder (a root photo)."""
    if layout == CUSTOM:
        template = custom_template
    elif layout in LAYOUTS:
        template = LAYOUTS[layout]
    else:
        raise ValueError(f"Unknown prefix layout: {layout!r}.")

    identity = None
    no_input = not clean_filename(filename)
    if not no_input:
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
    from_label, stage_filled = bool(label.strip()), bool(stage.strip())
    derived = derive_source(source) if source.strip() and (no_input or not (stage.strip() and label.strip())) else Derived()
    if no_input:
        identity = no_input_identity(character, derived.hero, fallback_name, fallback_id)
    stage, label = stage.strip() or without_character(derived.stage, identity), label.strip() or derived.label
    variant = variant.strip() or derived.variant
    if not source.strip() and any(f in used and not v for f, v in (("stage", stage), ("label", label))):
        template, used = NO_SOURCE_TEMPLATE, {"category", "character", "name", "Engine", "id"}
        notes.append("This prompt has no workflow path (st_source); named by " + NO_SOURCE_TEMPLATE + ".")
    head, _, rest = label.partition("_") if from_label else ("", "", "")
    label_engine = ENGINE_WORDS.get(head.casefold(), "") if rest else ""
    if label_engine:
        label = rest
    if derived.note:
        notes.append(derived.note)
    # The model wins over the engine a label, file name or folder says (SC13-D11); a mismatch is noted for a rename.
    named, model_engine = label_engine or derived.engine, prompt_engine(prompt)
    shown = engine.strip() or model_engine or named
    if not engine.strip() and model_engine and named and named.casefold() != model_engine.casefold():
        where = "label" if label_engine else "name or folder"
        notes.append(f"The model runs {model_engine} but the workflow's {where} says {named}; using {model_engine}. "
                     "Rename the workflow so they agree.")
    path_engine = shown if used & {"engine", "Engine"} else engine.strip() or label_engine
    values = {
        "name": identity.name, "id": identity.image_id, "source_stem": identity.source_stem,
        "character": identity.character, "category": "" if no_input else identity.category or "Unsorted",
        **workflow_values(template, group, stage, label, path_engine, variant, from_label, stage_filled),
    }
    if not values["variant"]:
        template = drop_field(template, "variant")
    if no_input:  # a text-to-image render: no input folder, person or image ID to show
        for field in ("category", "character", "name", "id", "source_stem"):
            if not values[field]:
                template = drop_field(template, field)
    for field in ("group", "stage", "engine", "label"):
        tags = ("engine", "Engine") if field == "engine" else (field,)
        if not values[field] and used & set(tags):
            for tag in tags:
                template = drop_field(template, tag)
            notes.append(f"No {field} for this workflow; left out of the path.")
    if shown and not values["Engine"]:  # a layout without an engine tag: the outputs and summary still show it
        values = {**values, "engine": shown.lower(), "Engine": shown}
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
