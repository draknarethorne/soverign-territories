"""Workflow and render naming shared by the art generator, deploy conversion and the ST filename prefix node
(docs/design/st-filename-prefix.md, shared naming module).

One home for the rules that turn a workflow's location and name into its output folders, so a value the generator
pre-populates is the value the prefix node derives at run time. Standard library only and no file access:
bin\\comfy-nodes.cmd copies this file unchanged into each install's node package; edit it here.

- word: one source word as names show it (3qg -> 3QG).
- add_output_subsections: the generator's subsection rule; sibling workflows in one output folder each get their own
  subfolder, so outputs never share a folder.
- parse_workflow_name / derive_workflow: a workflow's hero, engine, stage, label and variant from its saved path and
  the other workflow files in its folder (its neighbours), by the same subsection rule.
"""
import collections
import dataclasses
import re

# A stage folder's leading order code: 0_Edit, 0b_Background, 4_Wardrobe.
STAGE_CODE = re.compile(r"^[0-9]+[a-z]?_", re.IGNORECASE)
# A ComfyUI save counter left in a hand-saved workflow's name: Angelica_Qwen_Alpha_2_Bare_Crop_00038_.
COUNTER = re.compile(r"_[0-9]{5,}_?$")
# A workflow name the rules read: words of letters and digits joined by single underscores (copies such as
# "Name (2)" or "Name - Copy" are not neighbours).
WORKFLOW_NAME = re.compile(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*")
SUBSECTION_WORD_BOUNDARY = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|_")
SUBSECTION_QUARTER_ALIAS = re.compile(r"^(\d+)Q(?=[A-Z])")


def word(text):
    """One source word as it appears in names: 3qg -> 3QG, a -> A, prime -> Prime."""
    if len(text) == 1 or any(ch.isdigit() for ch in text):
        return text.upper()
    return text[:1].upper() + text[1:]


def engine_words(engines):
    """{casefolded engine folder or name form: name form} for an engine registry ({key: {"label", ...}}):
    qwen21 and Qwen21 -> Qwen21."""
    return {form.casefold(): conf["label"] for key, conf in engines.items() for form in (key, conf["label"])}


# ---------- subsections: sibling workflows in one output folder each get their own subdirectory ----------

def _words(name):
    return [w for w in SUBSECTION_WORD_BOUNDARY.split(name) if w]


def _key(words):
    return [w.casefold() for w in words]


def _prompt_logical_name(item):
    if not item["hero"]:  # a short name without a hero (0b_Background_Basic): the whole name
        return item["stem"]
    hero_prefix = item["hero"] + "_"
    if not item["stem"].startswith(hero_prefix):
        raise ValueError(f"Prompt stem {item['stem']!r} does not start with hero {item['hero']!r}")
    return item["stem"][len(hero_prefix):]


def add_output_subsections(items):
    """Insert a subsection folder into each item's prefix ({hero, stem, dirs, prefix}) when siblings share its output folder.
    One base keeps the folder itself: the workflow with no words after the siblings' shared start (Prime among Prime_3QG,
    Prime_Variant), or else the one whose remaining words are the folder's own name (Scene_Glamour in glamour/). Every other
    workflow gets all its remaining words (Variant-3G, Balconette-Set), so each folder holds one workflow's renders.
    hero may be "" for a short name, whose stem is then its whole name."""
    by_directory = collections.defaultdict(list)
    for item in items:
        by_directory[item["prefix"].rsplit("/", 1)[0]].append(item)

    subsections = {}
    for directory, entries in by_directory.items():
        names = sorted({_prompt_logical_name(item) for item in entries})
        if len(names) < 2:
            continue
        split = {name: _words(name) for name in names}
        common = 0
        while all(len(w) > common for w in split.values()) and len({_key(w[common:common + 1])[0] for w in split.values()}) == 1:
            common += 1
        tails = {name: words[common:] for name, words in split.items()}
        folder = _key(re.split(r"[-_ ]+", directory.rsplit("/", 1)[-1]))
        base = next((n for n in names if not tails[n]), None) or next((n for n in names if _key(tails[n]) == folder), None)
        labels = {}
        for name in names:
            if name == base:
                continue
            label = "-".join(SUBSECTION_QUARTER_ALIAS.sub(r"\1", w) for w in tails[name])
            if label.casefold() in labels:
                raise ValueError(f"{directory}: {name} and {labels[label.casefold()]} would share the render subsection {label}")
            labels[label.casefold()] = name
            subsections[(directory, name)] = label

    result = []
    for item in items:
        directory, filename = item["prefix"].rsplit("/", 1)
        subsection = subsections.get((directory, _prompt_logical_name(item)))
        result.append({**item, "prefix": f"{directory}/{subsection}/{filename}"} if subsection else item)
    return result


# ---------- workflows: names and paths ----------

@dataclasses.dataclass(frozen=True)
class WorkflowName:
    """A workflow file name read by the generator's naming: <Hero>_<Engine>_<words> when generated, otherwise its words
    (an engine word anywhere else is taken out and flagged for the rename audit)."""
    hero: str
    engine: str
    words: tuple
    engine_out_of_place: bool = False

    @property
    def logical(self):
        """The name the subsection rule compares: Hero_words, or the words of a name without a hero."""
        return "_".join([self.hero, *self.words] if self.hero else self.words)


def parse_workflow_name(stem, engines):
    """The WorkflowName of a file stem (no .json), or None when it is not a name the rules read (a copy, spaces).
    engines: engine_words(...). A trailing ComfyUI save counter is ignored."""
    stem = COUNTER.sub("", stem)
    if not WORKFLOW_NAME.fullmatch(stem):
        return None
    words = stem.split("_")
    if len(words) > 2 and words[1].casefold() in engines:
        return WorkflowName(words[0], engines[words[1].casefold()], tuple(words[2:]))
    found = [w for w in words if w.casefold() in engines]
    if found and len(found) < len(words):
        return WorkflowName("", engines[found[0].casefold()], tuple(w for w in words if w.casefold() not in engines), True)
    return WorkflowName("", "", tuple(words))


def neighbour_variant(directory, name, neighbours, engines):
    """The variant (subsection) of the workflow `name` in `directory` among the workflow files there (`neighbours`, file
    names), by add_output_subsections: only neighbours with the same hero (or none) and engine word (or none) count.
    "" when it keeps the folder itself. Raises ValueError when two of them would share one subsection."""
    same = {name.logical: name}
    for file in neighbours:
        if not file.casefold().endswith(".json"):
            continue
        other = parse_workflow_name(file[:-len(".json")], engines)
        if other and other.hero.casefold() == name.hero.casefold() and other.engine.casefold() == name.engine.casefold():
            same.setdefault(other.logical, other)
    items = [{"hero": n.hero, "stem": logical, "dirs": [], "prefix": f"{directory}/{logical}"} for logical, n in same.items()]
    own = next(item for item in add_output_subsections(items) if item["stem"] == name.logical)
    return own["prefix"][len(directory) + 1:].rpartition("/")[0]


@dataclasses.dataclass(frozen=True)
class Derived:
    stage: str = ""
    label: str = ""
    variant: str = ""
    engine: str = ""
    name_engine: str = ""  # the engine word in the file name itself, checked against the model's engine
    note: str = ""
    hero: str = ""  # a generated workflow's hero (Angelica in Angelica_Qwen_...), which names a text-only render


def folder_key(text):
    """A folder or hero name compared loosely: corin-tidewalker, Corin_Tidewalker and CorinTidewalker match."""
    return re.sub(r"[-_ ]+", "", text).casefold()


def names_stage(words, folder):
    """Whether a workflow name's words already show the stage folder: its whole name (0b_Background) or its word
    (Wardrobe), a trailing s aside (Scene in 5_Scenes), so the user can tell the stage from the file name."""
    have = [w.casefold().rstrip("s") for w in words]
    whole = [w.casefold().rstrip("s") for w in folder.split("_") if w]
    word = [w.casefold().rstrip("s") for w in STAGE_CODE.sub("", folder).split("_") if w]
    return any(seq and any(have[i:i + len(seq)] == seq for i in range(len(have))) for seq in (whole, word))


def derive_workflow(source, neighbours, engines):
    """Stage, label, variant and engine from a workflow's path relative to the install's workflows folder.

    stage: every folder up to an engine folder, including a hand-made root (_custom, _originals ...) and any folder
    below it (Curated); only a generated workflow's hero folder (named like the file, loosely) and any folders above it
    are left out. engine: that folder, or an engine word in the name.
    variant: folders below the engine folder, then the neighbour rule (neighbour_variant) among `neighbours`, the file
    names in the workflow's folder. label: the name without a hero and the engine, led by the last stage folder's word
    when the name does not already hold that folder (names_stage: Armor_Raven in 4_Wardrobe -> Wardrobe_Armor_Raven;
    0b_Background_Basic in 0b_Background stays) and is not a Hero_Engine_label name."""
    parts = [p for p in source.replace("\\", "/").split("/") if p and p != "."]
    if not parts or not parts[-1].casefold().endswith(".json"):
        return Derived()
    directory, stem = "/".join(parts[:-1]), parts.pop()[:-len(".json")]
    name = parse_workflow_name(stem, engines) or WorkflowName(
        "", "", tuple(w for w in COUNTER.sub("", stem).split("_") if w))
    engine, below = name.engine, []
    at = next((i for i, p in enumerate(parts) if p.casefold() in engines), None)
    if at is not None:
        engine, parts, below = engines[parts[at].casefold()], parts[:at], parts[at + 1:]
    # A hand-made branch (_custom, _dynamic, _originals ...) keeps every folder, so copies in different branches never
    # share an output folder (user, December 30). Only a generated workflow's hero folder is left out, with any deploy
    # folders above it (Angel Primes' female/Angelica) and matched loosely (Drakn Bound's corin-tidewalker for
    # CorinTidewalker); it sits before the first stage folder.
    if name.hero and parts and not parts[0].startswith("_"):
        coded = next((i for i, p in enumerate(parts) if STAGE_CODE.match(p)), len(parts))
        at = next((i for i, p in enumerate(parts[:coded]) if folder_key(p) == folder_key(name.hero)), None)
        if at is not None:
            parts = parts[at + 1:]
    note = ""
    try:
        subsection = neighbour_variant(directory, name, neighbours, engines)
    except ValueError as error:
        subsection, note = "", f"No variant: {error}."
    variant = "/".join([*below, *([subsection] if subsection else [])])
    label = "_".join(name.words)
    coded = next((p for p in reversed(parts) if STAGE_CODE.match(p)), "")
    if coded and label and not name.hero and not names_stage(name.words, coded):
        label = f"{STAGE_CODE.sub('', coded)}_{label}"
    return Derived("/".join(parts), label, variant, engine, name.engine, note, name.hero)


# The prefix node's layouts (sovereign_territories_nodes/naming.py re-exports them; web/compose.js keeps a copy that the node tests
# check against these). Every preset names {variant} straight after {stage} (Variant below engine after {engine}).
DEFAULT_LAYOUT = "Category and character folders"
DEFAULT_TEMPLATE = "{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}"
# The default before the engine field; a node still holding it takes the current default.
OLD_DEFAULT_TEMPLATE = "{group}/{category}/{character}/{stage}/{name}_{label}_{id}"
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
# The prefix node's widgets_values order.
PREFIX_WIDGETS = ("layout", "custom_template", "fallback_name", "fallback_id", "group", "stage", "label", "character",
                  "engine", "variant")
TAG = re.compile(r"\{[A-Za-z_]+\}")


def with_variant(template):
    """An older template without {variant} gets it straight after {stage}, where the variant folder used to appear."""
    if "{variant}" in template or "{stage}" not in template:
        return template
    return template.replace("{stage}", "{stage}/{variant}", 1)


def converted_prefix(values, group=""):
    """The conversion rule ST Upgrade, compose and deploy share (docs/design/st-filename-prefix.md, Conversion):
    (values, replaced template or "") for a prefix node's widgets_values of any age (4, 8 or 10 values).

    A preset keeps its pattern. A Custom template is given {variant} after {stage} and shown as the preset it then
    matches; one with literal text (a folder or word written out, such as an older node's copy of a SaveImage prefix)
    is replaced by the default preset, since the workflow's path now gives those folders. Stage, label, character,
    engine and variant are cleared; group is `group` (deploy passes a generated workflow's set group, else "").
    The fallback name and id stay. Raises ValueError for a node with another number of values."""
    values = list(values)
    if not 4 <= len(values) <= len(PREFIX_WIDGETS):
        raise ValueError(f"a prefix node with {len(values)} values")
    layout, template = values[0], values[1]
    replaced = ""
    if layout in LAYOUTS:
        template = LAYOUTS[layout]
    else:
        template = DEFAULT_TEMPLATE if template == OLD_DEFAULT_TEMPLATE else with_variant(str(template or ""))
        if not template or TAG.sub("", template).strip("/_"):
            replaced, template = str(values[1] or ""), DEFAULT_TEMPLATE
        layout = next((name for name, pattern in LAYOUTS.items() if pattern == template), CUSTOM)
    return [layout, template, values[2] or "Unknown", values[3], group, "", "", "", "", ""], replaced
