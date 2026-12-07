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
The subsection keeps sibling workflows that share an output folder apart (add_output_subsections).
"""
import collections
import dataclasses
import pathlib
import re

import art_layout
import reference_prompt_bindings

SETS = {"art": ("data", "art", "_sets"), "animation": ("data", "animation", "_sets")}
ENGINES = {"qwen": "Qwen", "firered": "FireRed", "minimax": "MiniMax"}
SUB_PHASE = re.compile(r"^(\d+[a-z]?)_")
PHASE = re.compile(r"^\d+_")


def word(text):
    """One source word as it appears in names: 3qg -> 3QG, a -> A, prime -> Prime."""
    if len(text) == 1 or any(ch.isdigit() for ch in text):
        return text.upper()
    return text[:1].upper() + text[1:]


def hero_name(folder):
    """zephyr-galeheart -> ZephyrGaleheart."""
    return art_layout.pascal(folder)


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
        return SourceName(kind, group, division, folder, tuple(dirs), stem)
    raise ValueError(f"not under data/art/_sets or data/animation/_sets: {path}")


def scan(root, kinds=("art", "animation")):
    """{repository-relative source path: SourceName} for every source of the given kinds under root. Prompt names must be unique
    per kind, case-insensitively, and must not take the name of a hand-made reference prompt; a collision raises."""
    reserved = {pathlib.PurePosixPath(path).stem.casefold(): f"{reference_prompt_bindings.PROMPT_ROOT}/{path}"
                for path in (*reference_prompt_bindings.SHARED_PROMPTS.values(), *reference_prompt_bindings.RETAINED_PROMPTS)}
    found, seen = {}, {}
    for kind in kinds:
        base = pathlib.Path(root, *SETS[kind])
        for path in sorted(base.rglob("*.json")):
            rel = path.relative_to(root).as_posix()
            name = parse(rel)
            key = (kind, name.prompt.casefold())
            if key in seen or name.prompt.casefold() in reserved:
                raise ValueError(f"{rel} and {seen.get(key) or reserved[name.prompt.casefold()]} both name {name.prompt}")
            seen[key] = rel
            found[rel] = name
    return found


def render_prefixes(variants, engine):
    """{workflow name: render prefix} for one engine's variants, each a SourceName or a (SourceName, flow) pair, with sibling
    subsections applied. Pass every variant sharing an output folder together: subsections depend on the siblings."""
    items = []
    for variant in variants:
        name, flow = variant if isinstance(variant, tuple) else (variant, None)
        wf = name.workflow(engine, flow)
        items.append({"hero": name.hero, "stem": name.prompt + (f"_{flow_suffix(flow)}" if flow else ""),
                      "dirs": list(name.dirs), "prefix": f"{name.output_dir}/{wf}", "name": wf})
    return {item["name"]: item["prefix"] for item in add_output_subsections(items)}


# ---------- subsections: sibling workflows in one output folder each get their own subdirectory ----------

SUBSECTION_WORD_BOUNDARY = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|_")
SUBSECTION_QUARTER_ALIAS = re.compile(r"^(\d+)Q(?=[A-Z])")


def _workflow_name_tokens(name):
    tokens = []
    start = 0
    for boundary in SUBSECTION_WORD_BOUNDARY.finditer(name):
        token = name[start:boundary.start()]
        if token:
            tokens.append((token, start))
        start = boundary.end()
    token = name[start:]
    if token:
        tokens.append((token, start))
    return tokens


def _common_workflow_name_prefix(names):
    token_lists = [_workflow_name_tokens(name) for name in sorted(names)]
    common = []
    for position in range(min(map(len, token_lists))):
        column = [tokens[position][0] for tokens in token_lists]
        if len(set(column)) != 1:
            break
        common.append(column[0])
    return common


def _contains_token_sequence(tokens, candidate):
    return any(
        tokens[position:position + len(candidate)] == candidate
        for position in range(len(tokens) - len(candidate) + 1)
    )


def _directory_component_names(component):
    name = "".join(
        token[:1].upper() + token[1:]
        for token in re.split(r"[-_ ]+", component)
        if token
    )
    names = [name]
    if name.endswith("ies") and len(name) > 3:
        names.append(name[:-3] + "y")
    elif name.endswith("es") and len(name) > 2:
        names.append(name[:-2])
    elif name.endswith("s") and len(name) > 1:
        names.append(name[:-1])
    return names


def _token_keys(name):
    return [token.casefold() for token, _ in _workflow_name_tokens(name)]


def _strip_directory_prefix(value, component):
    tokens, want = _workflow_name_tokens(value), _token_keys(component)
    if not want or [token.casefold() for token, _ in tokens[:len(want)]] != want:
        return value
    return value[tokens[len(want)][1]:] if len(tokens) > len(want) else ""


def _strip_directory_suffix(value, component):
    tokens, want = _workflow_name_tokens(value), _token_keys(component)
    if not want or len(tokens) < len(want) or [token.casefold() for token, _ in tokens[-len(want):]] != want:
        return value
    return value[:tokens[-len(want)][1]].rstrip("_")


def _subsection_label(tail, title_case=False):
    tokens = []
    for token in tail.split("_"):
        if not token:
            continue
        token = SUBSECTION_QUARTER_ALIAS.sub(r"\1", token)
        if title_case:
            token = token[:1].upper() + token[1:]
        tokens.append(token)
    return "-".join(tokens)


def _fallback_subsection(name, common_prefix, dirs):
    name_tokens = _workflow_name_tokens(name)
    if len(common_prefix) >= len(name_tokens):
        return None

    tail = name[name_tokens[len(common_prefix)][1]:]
    for directory in dirs[1:]:
        for directory_name in _directory_component_names(directory):
            directory_tokens = [token for token, _ in _workflow_name_tokens(directory_name)]
            if _contains_token_sequence(common_prefix, directory_tokens):
                continue
            if re.sub(r"[^a-z0-9]", "", tail.casefold()) == re.sub(
                    r"[^a-z0-9]", "", directory_name.casefold()):
                tail = ""
                break
            tail = _strip_directory_prefix(tail, directory_name)
            tail = _strip_directory_suffix(tail, directory_name)
        if not tail:
            break
    return _subsection_label(tail, title_case=True) if tail else None


def _prompt_logical_name(item):
    hero_prefix = item["hero"] + "_"
    if not item["stem"].startswith(hero_prefix):
        raise ValueError(f"Prompt stem {item['stem']!r} does not start with hero {item['hero']!r}")
    return item["stem"][len(hero_prefix):]


def add_output_subsections(items):
    """Insert a subsection folder into each item's prefix ({hero, stem, dirs, prefix}) when siblings share its output folder.
    A base workflow whose name starts its siblings' names keeps the folder itself; the others get <tail after the base>, or
    the part of their name not already said by the common prefix and the folders."""
    by_directory = collections.defaultdict(list)
    for item in items:
        directory = item["prefix"].rsplit("/", 1)[0]
        by_directory[directory].append(item)

    subsections = {}
    for directory, entries in by_directory.items():
        names = {_prompt_logical_name(item) for item in entries}
        base_names = {
            name for name in names
            if any(other.startswith(name + "_") for other in names)
        }
        common_prefix = _common_workflow_name_prefix(names)
        for item in entries:
            name = _prompt_logical_name(item)
            subsection = None
            if len(names) > 1 and name not in base_names:
                matching_bases = [base for base in base_names if name.startswith(base + "_")]
                if matching_bases:
                    base = max(matching_bases, key=len)
                    subsection = _subsection_label(name[len(base) + 1:])
                else:
                    subsection = _fallback_subsection(name, common_prefix, item["dirs"])
            if subsection:
                subsections[(directory, name)] = subsection

    result = []
    for item in items:
        directory = item["prefix"].rsplit("/", 1)[0]
        subsection = subsections.get((directory, _prompt_logical_name(item)))
        if subsection:
            parent, filename = item["prefix"].rsplit("/", 1)
            item = {**item, "prefix": f"{parent}/{subsection}/{filename}"}
        result.append(item)
    return result
