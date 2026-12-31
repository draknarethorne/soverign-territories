"""The one naming rule of the source-driven art pipeline (docs/design/art-workflow-generation.md, naming and identity standard).

A source JSON's path decides everything; there is no separate ID, alias or output declaration:

  data/(art|animation)/_sets/<group>/[<division>/]<hero-folder>/<dirs...>/<hero-folder>-<words>.json
  prompt:        prompts/<group>/[<division>/]<Hero>/<Hero>_<Words>.txt        (flat below the Hero)
  workflow:      <Hero>_<Engine>_<Words>[_<Flow>]
  installed:     [<division>/]<hero-folder>/<dirs...>/                         (relative to a workspace's workflow root)
  render prefix: <group>/[<division>/]<hero-folder>/<dirs...>/[<subsection>/]<workflow>

<Hero> joins the capitalised hero-folder words (zephyr-galeheart -> ZephyrGaleheart). <Words> are the stem's words after the hero
folder, each capitalised (a word with a digit, or a single letter, is upper-cased: 3qg -> 3QG, a -> A), joined by underscores. A source
inside a numbered sub-phase (1_Alpha/1_Prime/...) carries that number after its first word: angelica-alpha-prime -> Angelica_Alpha_1_Prime.
The subsection keeps sibling workflows that share an output folder apart (add_output_subsections, in the shared
tools/naming/prefix_naming.py that the ST filename prefix node also uses).
"""
import dataclasses
import json
import pathlib
import re
import sys

import art_layout
import base_sets

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "naming"))
from prefix_naming import add_output_subsections, word  # noqa: E402,F401  (the shared naming rules)

SETS = {"art": ("data", "art", "_sets"), "animation": ("data", "animation", "_sets")}
ENGINES_CONFIG = pathlib.Path(__file__).resolve().parents[2] / "workflows" / "workspaces.json"


def engine_registry(engines, versions):
    """The engines of workspaces.json `engines` (their one home) and its `versions` block (which engine is standard in
    each template version, TV-Q3) as everything else reads them: {"standard": the baseline's standard key, "baseline",
    "active", "standardByVersion": {version: key}, "engines": {key: {"label", "folder", "video", "models"}}} in
    configured order. folder is the engine folder the baseline's generated workflows and renders get below their source
    folders ("" for the standard engine and folder: false); engine_dirs gives another version's."""
    baseline, active = versions.get("baseline"), versions.get("active") or []
    if baseline not in active or not 1 <= len(active) <= 2 or len(set(active)) != len(active):
        raise ValueError(f"workspaces.json versions: the baseline ({baseline}) must be among one or two distinct active "
                         f"versions, not {active}")
    standard = {v: (versions.get(v) or {}).get("standard") for v in active}
    for version, key in standard.items():
        if key not in engines or engines[key].get("video"):
            raise ValueError(f"workspaces.json versions: {version} needs one standard image engine from engines, not {key}")
    return {"standard": standard[baseline], "baseline": baseline, "active": list(active), "standardByVersion": standard,
            "engines": {key: {"label": conf["label"], "folder": _folder(key, conf, standard[baseline]),
                              "video": bool(conf.get("video")), "models": list(conf["models"])}
                        for key, conf in engines.items()}}


def _folder(key, conf, standard):
    return "" if key == standard or conf.get("folder") is False else key


_CONFIG = json.loads(ENGINES_CONFIG.read_text(encoding="utf-8"))
REGISTRY = engine_registry(_CONFIG["engines"], _CONFIG["versions"])
STANDARD = REGISTRY["standard"]
ENGINES = {key: e["label"] for key, e in REGISTRY["engines"].items()}
# An engine that shares its source folders with the standard one keeps its workflows and renders in a folder of its own below them.
ENGINE_FOLDERS = {key: e["folder"] for key, e in REGISTRY["engines"].items() if e["folder"]}
SUB_PHASE = re.compile(r"^(\d+[a-z]?)_")
PHASE = re.compile(r"^\d+_")
STEM = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def hero_name(folder):
    """zephyr-galeheart -> ZephyrGaleheart."""
    return art_layout.pascal(folder)


def engine_dirs(engine, version=None):
    """The folders an engine adds below a source's folders in a template version (the baseline by default): its own
    folder (firered, qwen21, ...), or () for that version's standard engine and MiniMax. In V3, Qwen21 is standard and
    Qwen gets a folder like FireRed."""
    version = version or REGISTRY["baseline"]
    if version not in REGISTRY["standardByVersion"]:
        raise ValueError(f"{version} is not an active template version ({', '.join(REGISTRY['active'])})")
    conf = _CONFIG["engines"].get(engine)
    folder = _folder(engine, conf, REGISTRY["standardByVersion"][version]) if conf else ""
    return (folder,) if folder else ()


def flow_suffix(flow):
    """A configured flow key as the suffix of its workflow names: tight-crop -> TightCrop."""
    return "".join(w.capitalize() for w in re.split(r"[-_ ]+", flow) if w)


@dataclasses.dataclass(frozen=True)
class SourceName:
    kind: str
    group: str
    division: str | None
    folder: str
    dirs: tuple
    stem: str

    @property
    def hero(self):
        return hero_name(self.folder)

    @property
    def words(self):
        parts = [word(w) for w in self.stem[len(self.folder) + 1:].split("-")]
        if len(self.dirs) > 1 and PHASE.match(self.dirs[0]):
            number = SUB_PHASE.match(self.dirs[1])
            if number:
                parts.insert(1, word(number.group(1)))
        return parts

    @property
    def prompt(self):
        return "_".join([self.hero, *self.words])

    @property
    def prompt_path(self):
        return "/".join(["prompts", self.group, *([self.division] if self.division else []), self.hero, self.prompt + ".txt"])

    @property
    def source_path(self):
        return "/".join([*SETS[self.kind], self.output_dir, self.stem + ".json"])

    def workflow(self, engine, flow=None):
        return "_".join([self.hero, ENGINES[engine], *self.words, *([flow_suffix(flow)] if flow else [])])

    @property
    def install_dir(self):
        return "/".join([*([self.division] if self.division else []), self.folder, *self.dirs])

    @property
    def output_dir(self):
        return "/".join([self.group, self.install_dir])


def parse(path):
    """The SourceName of a source JSON path (repository-relative, or anything containing data/<art|animation>/_sets)."""
    parts = pathlib.PurePath(path).parts
    for kind, marker in SETS.items():
        for i in range(len(parts) - len(marker) + 1):
            if tuple(parts[i:i + len(marker)]) == marker:
                below = parts[i + len(marker):]
                break
        else:
            continue
        if len(below) < 3 or not below[-1].endswith(".json"):
            raise ValueError(f"not a source under <group>/[<division>/]<hero>/: {path}")
        group, division, folder, dirs, file = art_layout.split_under(below)
        stem = file[:-len(".json")]
        if not stem.startswith(folder + "-") or len(stem) == len(folder) + 1:
            raise ValueError(f"source {stem!r} must be named <{folder}>-<words>.json: {path}")
        if not STEM.fullmatch(stem):
            raise ValueError(f"source stem must be lowercase kebab case: {path}")
        return SourceName(kind, group, division, folder, tuple(dirs), stem)
    raise ValueError(f"not under data/art/_sets or data/animation/_sets: {path}")


def scan(root, kinds=("art", "animation")):
    """Discover sources, rejecting ambiguous case-insensitive prompt names and stems per kind."""
    found, prompts, stems = {}, {}, {}
    for kind in kinds:
        base = pathlib.Path(root, *SETS[kind])
        found_paths = {p for p in base.rglob("*.json") if not base_sets.is_set_file(p)}
        if kind == "art":
            found_paths.update(base_sets.paths(root))
        for path in sorted(found_paths):
            rel = path.relative_to(root).as_posix()
            name = parse(rel)
            key = (kind, name.prompt.casefold())
            if key in prompts:
                raise ValueError(f"{rel} and {prompts[key]} both name {name.prompt}")
            prompts[key] = rel
            key = (kind, name.stem.casefold())
            if key in stems:
                raise ValueError(f"{rel} and {stems[key]} both use source stem {name.stem}")
            stems[key] = rel
            found[rel] = name
    return found


def art_source_paths(sources: dict[str, SourceName]) -> dict[str, str]:
    """Resolve art stems from a collision-checked source scan."""
    return {source.stem: path for path, source in sources.items() if source.kind == "art"}


def resolve_art_source(stem: object, art_sources: dict[str, str]) -> str:
    if not isinstance(stem, str) or not STEM.fullmatch(stem):
        raise ValueError(f"expected an art source filename stem, got {stem!r}")
    if stem not in art_sources:
        raise ValueError(f"art source stem {stem!r} does not exist")
    return art_sources[stem]


def render_prefixes(variants, engine):
    """{workflow name: render prefix} for one engine's variants, each a SourceName or a (SourceName, flow) pair, with sibling
    subsections applied. Pass every variant sharing an output folder together: subsections depend on the siblings."""
    items = []
    for variant in variants:
        name, flow = variant if isinstance(variant, tuple) else (variant, None)
        wf = name.workflow(engine, flow)
        items.append({"hero": name.hero, "stem": name.prompt + (f"_{flow_suffix(flow)}" if flow else ""),
                      "dirs": list(name.dirs), "prefix": "/".join([name.output_dir, *engine_dirs(engine), wf]), "name": wf})
    return {item["name"]: item["prefix"] for item in add_output_subsections(items)}
