"""Shared base sets: recipes under data/art/_base_sets/<base>/ that every hero of a composing set gets at generation.

A set file data/art/_sets/<group>/<group>.json names the set's shared bases; each hero's folder holds a _hero.json naming
its identity (set membership). Neither is a card:

  data/art/_sets/<group>/<group>.json:                            {"kind": "set", "bases": ["human"]}
  data/art/_sets/<group>/[<division>/]<hero-folder>/_hero.json:  {"identity": "data/art/heroes/.../<hero>.json"}

config() gives each set its "heroes" map ({"[<division>/]<hero-folder>": identity}) from those files. A _hero.json may also
carry "castCategory" (the likeness cast folder, Sisters or Angels), which the likeness tools read.

Each hero also gets the base named by its sex (art.physique.bust -> female, chest -> male), after the listed bases, unless the
list already names it. "{sex}" in a listed base is the hero's sex, so ["human", "{sex}", "<group>/{sex}"] puts a set's own
per-sex layer after the shared sex base. A base recipe
data/art/_base_sets/<base>/<dirs...>/<words>.json becomes, in memory, the card a per-hero copy would be:
data/art/_sets/<group>/[<division>/]<hero-folder>/<dirs...>/<hero-folder>-<words>.json, with artId and heroArt filled in and
every "{hero}" in its strings replaced by the hero folder, "{Hero}" by the folder capitalised and "{HERO_DIR}" by the hero's
own piece folder. A component may list pieces: the hero gets the first one that exists, and a list ending in null leaves the
slot out when none exists (wings only for a hero who has them). A recipe may "extend" a recipe of an earlier base, holding only
what it changes, merged as a set card's "extends" is (see resolve). So names, prompts and workflows follow source_naming
unchanged.
A later base wins over an earlier one at the same path, and a real hero file at that path wins over every base.
See docs/design/art-base-sets.md.
"""
import copy
import json
import os
import pathlib

import scene_tables

BASES = ("data", "art", "_base_sets")
SETS = ("data", "art", "_sets")
SET_KIND = "set"
HERO_FILE = "_hero.json"
HERO_IDENTITY = "identity"
TABLE_RECIPE = "tableRecipe"
HERO = "{hero}"
HERO_TITLE = "{Hero}"
HERO_DIR = "{HERO_DIR}"
SEX = "{sex}"
SEXES = {"bust": "female", "chest": "male"}

_CACHE = {}
_ROOTS = {}
_WARNINGS = {}
_ERRORS = {}


def _load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def set_file(root, group):
    return pathlib.Path(root, *SETS, group, f"{group}.json")


def is_set_file(path):
    """True for the set data that every source scan skips because it is not a card: data/art/_sets/<group>/<group>.json and
    a hero's _hero.json and _scene_picks.json."""
    parts = pathlib.PurePath(path).parts
    if parts and parts[-1] in (scene_tables.PICKS_FILE, HERO_FILE) and "/".join(SETS[1:]) in "/".join(parts):
        return True
    return (len(parts) >= 4 and parts[-4:-2] == SETS[1:] and parts[-1] == f"{parts[-2]}.json")


def hero_files(root, group):
    """{"[<division>/]<hero-folder>": (path, data)} for each _hero.json of a set (a hero folder is one or two levels deep)."""
    folder = pathlib.Path(root, *SETS, group)
    found = sorted([*folder.glob(f"*/{HERO_FILE}"), *folder.glob(f"*/*/{HERO_FILE}")])
    return {path.parent.relative_to(folder).as_posix(): (path, _load(path)) for path in found}


def config(root):
    """{group: set file, with "heroes" from its _hero.json files} for every set that has one."""
    out = {}
    sets = pathlib.Path(root, *SETS)
    for folder in sorted(sets.iterdir()) if sets.is_dir() else ():
        path = set_file(root, folder.name)
        if folder.is_dir() and path.is_file():
            entry = _load(path)
            where = path.relative_to(root).as_posix()
            if entry.get("kind") != SET_KIND:
                raise ValueError(f"{where} must have \"kind\": \"{SET_KIND}\"")
            if "heroes" in entry:
                raise ValueError(f"{where}: heroes are listed by each hero's {HERO_FILE}, not the set file")
            heroes = {}
            for key, (hero_path, data) in hero_files(root, folder.name).items():
                if not isinstance(data.get(HERO_IDENTITY), str):
                    raise ValueError(f"{hero_path.relative_to(root).as_posix()} must name its \"{HERO_IDENTITY}\"")
                heroes[key] = data[HERO_IDENTITY]
            out[folder.name] = {**entry, "heroes": heroes}
    return out


def sex_of(root, hero_art):
    physique = _load(pathlib.Path(root, hero_art)).get("art", {}).get("physique", {})
    return next((sex for key, sex in SEXES.items() if key in physique), None)


def hero_dir(hero_art, folder):
    """The hero's own piece folder: the identity's folder plus the hero folder (heroes/drakn-sisters/drakness)."""
    return f"{hero_art.rsplit('/', 1)[0]}/{folder}"


def _substitute(value, folder, own_dir):
    if isinstance(value, dict):
        return {k: _substitute(v, folder, own_dir) for k, v in value.items()}
    if isinstance(value, list):
        return [_substitute(v, folder, own_dir) for v in value]
    if isinstance(value, str):
        return value.replace(HERO_DIR, own_dir).replace(HERO_TITLE, folder[:1].upper() + folder[1:]).replace(HERO, folder)
    return value


def _merge(out, card):
    """card's own fields over out. Components merge in out's order (order shapes the prompt): a replaced slot keeps its place,
    a new slot follows and a null slot is removed."""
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


def _base_recipe(root, ref, where):
    parts = pathlib.PurePosixPath(ref).parts
    if tuple(parts[:3]) != BASES or not pathlib.Path(root, ref).is_file():
        raise ValueError(f"{where}: extends {ref}, which is not a base recipe under {'/'.join(BASES)}")
    return pathlib.Path(root, ref)


def recipe_card(root, path, folder, hero_art):
    """A base recipe as one hero's card, without artId or heroArt. A component that lists pieces takes the first the hero
    has (own piece first, shared fallback last); none existing is an error unless the list ends in null, which drops the slot."""
    card = _substitute(_load(path), folder, hero_dir(hero_art, folder))
    if TABLE_RECIPE in card:
        raise ValueError(f"{pathlib.Path(path).as_posix()}: a table recipe cannot be extended; "
                         f"put the hero's picks in {scene_tables.PICKS_FILE} beside her scenes instead")
    if card.get("extends"):
        parent = _base_recipe(root, card["extends"], pathlib.Path(path).as_posix())
        card = _merge(recipe_card(root, parent, folder, hero_art), card)
    return _choose_pieces(root, card, path, folder)


def _choose_pieces(root, card, path, folder):
    for slot, pieces in list(card.get("components", {}).items()):
        if isinstance(pieces, list):
            found = next((p for p in pieces if p is not None and pathlib.Path(root, p).is_file()), None)
            if found is None and pieces and pieces[-1] is None:
                del card["components"][slot]
                continue
            if found is None:
                raise ValueError(f"{pathlib.Path(path).as_posix()}: {folder} has none of the {slot} pieces {pieces}")
            card["components"][slot] = found
    return card


def recipes(root, base):
    """{relative path below the base: file} of one base."""
    folder = pathlib.Path(root, *BASES, base)
    if not folder.is_dir():
        raise ValueError(f"base set {base} does not exist ({folder.relative_to(root).as_posix()})")
    return {path.relative_to(folder): path for path in sorted(folder.rglob("*.json"))}


def bases_for(root, entry, hero_art):
    sex = sex_of(root, hero_art)
    names = [name.replace(SEX, sex) if sex else name for name in entry.get("bases", [])]
    if sex and sex not in names:
        names.append(sex)
    return names


def expand(root):
    """{repository-relative source path: card} for every base recipe a hero gets without a source file of its own.
    A recipe with a "tableRecipe" becomes the scene its table row picks (see scene_tables): warnings() lists what it left out
    and errors() each hero that no table row covers, who gets no card (generation refuses to run while any remain)."""
    root = pathlib.Path(root)
    out = {}
    warned = _WARNINGS[str(_resolved(root))] = []
    failed = _ERRORS[str(_resolved(root))] = []
    for group, entry in sorted(config(root).items()):
        for hero_key, hero_art in sorted(entry.get("heroes", {}).items()):
            folder = hero_key.rsplit("/", 1)[-1]
            hero_root = pathlib.Path(root, *SETS, group, hero_key)
            sidecars = {p.parent: (p, _load(p)) for p in sorted(hero_root.rglob(scene_tables.PICKS_FILE))}
            used = set()
            chosen = {}
            for base in bases_for(root, entry, hero_art):
                chosen.update(recipes(root, base))
            for rel, path in sorted(chosen.items()):
                stem = f"{folder}-{rel.stem}"
                card = None
                recipe = _load(path)
                if TABLE_RECIPE in recipe:
                    where = pathlib.Path(path).relative_to(root).as_posix()
                    sidecar, picks = sidecars.get(hero_root / rel.parent, (None, {}))
                    try:
                        output, card, notes = scene_tables.build(
                            root, _substitute(recipe, folder, hero_dir(hero_art, folder)), hero_art, picks, where)
                    except scene_tables.NoRow as error:
                        failed.append(str(error))
                        continue
                    used.add((sidecar, output.removeprefix("scene-")))
                    stem = f"{folder}-{output}"
                target = "/".join([*SETS, group, hero_key, *rel.parent.parts, stem + ".json"])
                if (root / target).exists():
                    continue
                if card is not None:
                    warned.extend(notes)
                card = _choose_pieces(root, card, path, folder) if card else recipe_card(root, path, folder, hero_art)
                card["artId"] = stem
                card["heroArt"] = hero_art
                out[target] = card
            for sidecar, picks in sidecars.values():
                for output in picks:
                    if not output.startswith("_") and (sidecar, output) not in used:
                        warned.append(f"{sidecar.relative_to(root).as_posix()}: {output} is not a table scene {folder} gets here")
    return out


def _resolved(root):
    key = str(root)
    if key not in _ROOTS:
        _ROOTS[key] = pathlib.Path(root).resolve()
    return _ROOTS[key]


def _rel(root, path):
    """Posix path of an absolute path below root, else None. A lexical match avoids a filesystem resolve per card; links fall back to resolve."""
    prefix = _resolved(root).as_posix().rstrip("/") + "/"
    text = pathlib.Path(os.path.abspath(path)).as_posix()
    if text.startswith(prefix):
        return text[len(prefix):]
    try:
        return path.resolve().relative_to(_resolved(root)).as_posix()
    except ValueError:
        return None


def cards(root):
    """expand(root), computed once per root in a process; clear() after changing base sets or hero files mid-process."""
    key = str(_resolved(root))
    if key not in _CACHE:
        _CACHE[key] = expand(root)
    return _CACHE[key]


def clear():
    _CACHE.clear()
    _ROOTS.clear()
    _WARNINGS.clear()
    _ERRORS.clear()
    scene_tables.clear()


def warnings(root):
    """What table recipes left out for the expanded cards of root (a missing pick, a pick no table scene uses)."""
    cards(root)
    return list(_WARNINGS.get(str(_resolved(root)), []))


def errors(root):
    """Each hero of root whose lookup key no table row covers, so she would lose that scene."""
    cards(root)
    return list(_ERRORS.get(str(_resolved(root)), []))


def paths(root):
    """Absolute paths of the expanded cards (they do not exist on disk)."""
    return [pathlib.Path(root, rel) for rel in cards(root)]


def read(root, path):
    """The card at a source path: the expanded base recipe when there is no file there, else the file (resolved when it extends a base recipe)."""
    path = pathlib.Path(path)
    if not path.is_absolute():
        path = pathlib.Path(root, path)
    rel = _rel(root, path)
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
    recipe = _base_recipe(root, ref, path)
    folder, hero_art = _hero_of(root, path)
    if folder is None:
        raise ValueError(f"{path}: extends a base recipe but is not a hero of a set file")
    out = recipe_card(root, recipe, folder, hero_art)
    out["artId"] = pathlib.Path(path).stem
    out["heroArt"] = hero_art
    return _merge(out, card)
