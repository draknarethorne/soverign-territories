"""Shared base sets: recipes under data/art/_base_sets/<base>/ that every hero of a composing set gets at generation.

A set file data/art/_sets/<group>/<group>.json names the set's shared bases and its heroes; it is not a card:

  {"kind": "set", "bases": ["human"], "heroes": {"[<division>/]<hero-folder>": "data/art/heroes/.../<hero>.json"}}

Each hero also gets the base named by its sex (art.physique.bust -> female, chest -> male), after the listed bases. A base recipe
data/art/_base_sets/<base>/<dirs...>/<words>.json becomes, in memory, the card a per-hero copy would be:
data/art/_sets/<group>/[<division>/]<hero-folder>/<dirs...>/<hero-folder>-<words>.json, with artId and heroArt filled in and
every "{hero}" in its strings replaced by the hero folder. So names, prompts and workflows follow source_naming unchanged.
A later base wins over an earlier one at the same path, and a real hero file at that path wins over every base.
See docs/design/art-base-sets.md.
"""
import copy
import json
import pathlib

BASES = ("data", "art", "_base_sets")
SETS = ("data", "art", "_sets")
SET_KIND = "set"
HERO = "{hero}"
SEXES = {"bust": "female", "chest": "male"}

_CACHE = {}


def _load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def set_file(root, group):
    return pathlib.Path(root, *SETS, group, f"{group}.json")


def is_set_file(path):
    """True for data/art/_sets/<group>/<group>.json, the set file that every source scan skips."""
    parts = pathlib.PurePath(path).parts
    return (len(parts) >= 4 and parts[-4:-2] == SETS[1:] and parts[-1] == f"{parts[-2]}.json")


def config(root):
    """{group: set file} for every set that has one."""
    out = {}
    sets = pathlib.Path(root, *SETS)
    for folder in sorted(sets.iterdir()) if sets.is_dir() else ():
        path = set_file(root, folder.name)
        if folder.is_dir() and path.is_file():
            entry = _load(path)
            if entry.get("kind") != SET_KIND:
                raise ValueError(f"{path.relative_to(root).as_posix()} must have \"kind\": \"{SET_KIND}\"")
            out[folder.name] = entry
    return out


def sex_of(root, hero_art):
    physique = _load(pathlib.Path(root, hero_art)).get("art", {}).get("physique", {})
    return next((sex for key, sex in SEXES.items() if key in physique), None)


def _substitute(value, folder):
    if isinstance(value, dict):
        return {k: _substitute(v, folder) for k, v in value.items()}
    if isinstance(value, list):
        return [_substitute(v, folder) for v in value]
    if isinstance(value, str):
        return value.replace(HERO, folder)
    return value


def recipes(root, base):
    """{relative path below the base: file} of one base."""
    folder = pathlib.Path(root, *BASES, base)
    if not folder.is_dir():
        raise ValueError(f"base set {base} does not exist ({folder.relative_to(root).as_posix()})")
    return {path.relative_to(folder): path for path in sorted(folder.rglob("*.json"))}


def bases_for(root, entry, hero_art):
    names = list(entry.get("bases", []))
    sex = sex_of(root, hero_art)
    if sex and sex not in names:
        names.append(sex)
    return names


def expand(root):
    """{repository-relative source path: card} for every base recipe a hero gets without a source file of its own."""
    root = pathlib.Path(root)
    out = {}
    for group, entry in sorted(config(root).items()):
        for hero_dir, hero_art in sorted(entry.get("heroes", {}).items()):
            folder = hero_dir.rsplit("/", 1)[-1]
            chosen = {}
            for base in bases_for(root, entry, hero_art):
                chosen.update(recipes(root, base))
            for rel, path in sorted(chosen.items()):
                stem = f"{folder}-{rel.stem}"
                target = "/".join([*SETS, group, hero_dir, *rel.parent.parts, stem + ".json"])
                if (root / target).exists():
                    continue
                card = _substitute(_load(path), folder)
                card["artId"] = stem
                card["heroArt"] = hero_art
                out[target] = card
    return out


def cards(root):
    """expand(root), computed once per root in a process; clear() after changing base sets or hero files mid-process."""
    key = str(pathlib.Path(root).resolve())
    if key not in _CACHE:
        _CACHE[key] = expand(root)
    return _CACHE[key]


def clear():
    _CACHE.clear()


def paths(root):
    """Absolute paths of the expanded cards (they do not exist on disk)."""
    return [pathlib.Path(root, rel) for rel in cards(root)]


def read(root, path):
    """The card at a source path: the expanded base recipe when there is no file there, else the file (resolved when it extends a base recipe)."""
    path = pathlib.Path(path)
    if not path.is_absolute():
        path = pathlib.Path(root, path)
    try:
        rel = path.resolve().relative_to(pathlib.Path(root).resolve()).as_posix()
    except ValueError:
        rel = None
    card = cards(root).get(rel) if rel else None
    return copy.deepcopy(card) if card is not None else resolve(root, path, _load(path))


def _hero_of(root, path):
    """(hero folder, identity) for a source path of a set with a set file, else (None, None)."""
    parts = pathlib.Path(path).resolve().relative_to(pathlib.Path(root).resolve()).parts
    if parts[:3] != SETS or len(parts) < 6:
        return None, None
    heroes = config(root).get(parts[3], {}).get("heroes", {})
    for hero_dir, hero_art in heroes.items():
        if tuple(hero_dir.split("/")) == parts[4:4 + len(hero_dir.split("/"))]:
            return hero_dir.rsplit("/", 1)[-1], hero_art
    return None, None


def resolve(root, path, card):
    """A set card that names a base recipe in "extends": the recipe expanded for its hero, then the card's own fields.
    Components merge in the recipe's order (order shapes the prompt): a slot keeps its place when replaced, a new slot follows,
    and a null slot is removed. artId and heroArt come from expansion unless the card states them."""
    ref = card.get("extends") if isinstance(card, dict) else None
    if not ref:
        return card
    where = pathlib.PurePosixPath(ref).parts
    if tuple(where[:3]) != BASES or not pathlib.Path(root, ref).is_file():
        raise ValueError(f"{path}: extends {ref}, which is not a base recipe under {'/'.join(BASES)}")
    folder, hero_art = _hero_of(root, path)
    if folder is None:
        raise ValueError(f"{path}: extends a base recipe but is not a hero of a set file")
    out = _substitute(_load(pathlib.Path(root, ref)), folder)
    out["artId"] = pathlib.Path(path).stem
    out["heroArt"] = hero_art
    for key, value in card.items():
        if key == "extends":
            continue
        if key == "components" and isinstance(value, dict):
            merged = dict(out.get("components", {}))
            for slot, piece in value.items():
                if piece is None:
                    merged.pop(slot, None)
                else:
                    merged[slot] = piece
            out["components"] = merged
        else:
            out[key] = value
    return out
