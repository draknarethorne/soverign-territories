"""Pure filename parsing and prefix construction for the standalone ComfyUI POC."""

from dataclasses import dataclass
import hashlib
import re
from string import Formatter


DEFAULT_TEMPLATE = "POC/{name}/1_Alpha/1_Prime/{name}_{id}_Qwen_Image"
LAYOUTS = {
    "Prime study": DEFAULT_TEMPLATE,
    "By source image": "POC/{name}/{id}/{name}_{id}_Qwen_Image",
}
GENERIC_NAMES = {
    "alpha", "facebook", "female", "image", "input", "male", "output",
    "photo", "pic", "shot", "unknown", "various",
}
MARKER = re.compile(r"^(.*?)_(image|shot|photo|pic)(?:_(.*))?$", re.IGNORECASE)
QWEN_OUTPUT = re.compile(r"^(.+?)_(?:qwen|firered)_(.+)_[0-9]{5,}_$", re.IGNORECASE)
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


def safe_component(value: str) -> str:
    value = INVALID_COMPONENT.sub("-", value.strip()).rstrip(". ")
    if not value or value in {".", ".."}:
        raise ValueError("A filename component must contain usable characters.")
    if RESERVED.match(value):
        value = "_" + value
    return value


def parse_identity(filename: str, fallback_name: str = "Unknown", fallback_id: str = "") -> Identity:
    filename = re.sub(r" \[(?:input|output|temp)\]$", "", filename.strip().strip("\"'").strip())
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
    if not name:
        name = safe_component(fallback_name)
        warnings.append(f"No reliable person name in {basename!r}; using {name!r}.")
    if not image_id:
        image_id = safe_component(fallback_id) if fallback_id.strip() else (
            "file-" + hashlib.sha256(basename.encode("utf-8")).hexdigest()[:12]
        )
        warnings.append(f"No reliable image ID in {basename!r}; using {image_id!r}.")
    return Identity(name, image_id, source_stem, tuple(warnings))


def build_prefix(
    filename: str,
    layout: str = "Prime study",
    custom_template: str = DEFAULT_TEMPLATE,
    fallback_name: str = "Unknown",
    fallback_id: str = "",
) -> tuple[str, Identity]:
    if layout == "Custom":
        template = custom_template
    elif layout in LAYOUTS:
        template = LAYOUTS[layout]
    else:
        raise ValueError(f"Unknown prefix layout: {layout!r}.")

    identity = parse_identity(filename, fallback_name, fallback_id)
    values = {"name": identity.name, "id": identity.image_id, "source_stem": identity.source_stem}
    for _, field, format_spec, conversion in Formatter().parse(template):
        if field is not None and (field not in values or format_spec or conversion):
            raise ValueError("Use only {name}, {id} and {source_stem}, without formatting or conversions.")
    prefix = template.format_map(values).replace("\\", "/")
    parts = prefix.split("/")
    if any(
        not part or part in {".", ".."} or part != part.strip() or part.endswith(".")
        or INVALID_COMPONENT.search(part) or RESERVED.match(part)
        for part in parts
    ):
        raise ValueError("The prefix must be a safe relative path with a filename, not an absolute or traversal path.")
    return prefix, identity
