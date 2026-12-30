"""Table-driven base recipes: one recipe that becomes each hero's scene from a row of data/art/_settings/scene-recipes.json.

A base recipe with a "tableRecipe" names a table section and the hero attribute that selects its row:

  {"kind": "base-set", "stage": "scene", "template": "...", "name": "{row.name}", "notes": "DUTY: {row.name} ... {key} ...",
   "tableRecipe": {"section": "duty", "key": "alignmentRank", "output": "scene-{row.id}"},
   "components": {"pose": "{row.pose}", "wearing": {"by": "wearing", "armor": "{HERO_DIR}/armor/{hero}-signature-armor.json"},
                  "background": "{pick}", "realm": "{row.realm}"}}

The key is read from the identity's profile, else from its gameplay card (element, class, alignmentRank). A row with "ranks"
[low, high] matches a number in that range; any other row matches when its own field named by the key equals the value.
"{row.<field>}" is the row's field, "{key}" the looked-up value, "{element}" the hero's element in lower case and "{mat}"
(inside a row's text) the element's material from data/art/_settings/materials.json. A component that is a map chooses by the
row field named in "by"; "*" is the fallback, null drops the slot. A text component (not a .json piece) starts with a capital.
"{pick}", or a row value the map does not cover, takes the hero's pick from the _scene_picks.json beside her table scenes
(data/art/_sets/<group>/<hero>/<recipe folder>/_scene_picks.json: {"<output id>": {"<slot>": piece}}), keyed by the output
name after "scene-" (blessing, domain ...). A pick replaces its slot in place, a new slot follows and a null pick drops it. A
slot left without a value warns and is left out. A hero whose key matches no row is an error (NoRow), so a scene never
disappears quietly. See docs/design/art-base-sets.md (G16).
"""
import json
import pathlib
import re

TABLE = "data/art/_settings/scene-recipes.json"
MATERIALS = "data/art/_settings/materials.json"
PICKS_FILE = "_scene_picks.json"
PICK = "{pick}"
ROW_TOKEN = re.compile(r"\{row\.([A-Za-z_]+)\}")

_TABLES = {}
_CARDS = {}


def _load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def table(root):
    key = str(root)
    if key not in _TABLES:
        _TABLES[key] = _load(pathlib.Path(root, TABLE))
    return _TABLES[key]


class NoRow(ValueError):
    """A hero whose lookup key no table row covers: she would silently lose the scene."""


def materials(root):
    """{element: material phrase} from MATERIALS."""
    key = ("materials", str(root))
    if key not in _TABLES:
        _TABLES[key] = _load(pathlib.Path(root, MATERIALS)).get("byElement", {})
    return _TABLES[key]


def _card_index(root):
    key = str(root)
    if key not in _CARDS:
        index = {}
        for path in sorted(pathlib.Path(root, "data", "cards").rglob("*.json")):
            data = _load(path)
            if isinstance(data, dict) and "cardId" in data:
                index[data["cardId"]] = data
        _CARDS[key] = index
    return _CARDS[key]


def clear():
    _TABLES.clear()
    _CARDS.clear()


def hero_value(root, hero_art, key):
    """The identity's profile value for key, else its gameplay card's."""
    ident = _load(pathlib.Path(root, hero_art))
    value = (ident.get("profile") or {}).get(key)
    if value is None and ident.get("cardId"):
        value = _card_index(root).get(ident["cardId"], {}).get(key)
    return value


def row_for(rows, key, value):
    for row in rows:
        if "ranks" in row:
            if isinstance(value, int) and row["ranks"][0] <= value <= row["ranks"][1]:
                return row
        elif row.get(key) == value:
            return row
    return None


def _cap(text):
    return text[:1].upper() + text[1:]


def _fill(text, row, context):
    def field(match):
        found = row.get(match.group(1))
        return "" if found is None else str(found)

    out = ROW_TOKEN.sub(field, text)
    for token, value in context.items():
        out = out.replace("{" + token + "}", value)
    return out


def _component(spec, row, context):
    """(piece, needs a pick). A map chooses by its "by" row field; text is filled from the row."""
    if isinstance(spec, dict):
        choice = row.get(spec.get("by"))
        if choice in spec:
            spec = spec[choice]
        elif "*" in spec:
            spec = spec["*"]
        else:
            return None, True
    if isinstance(spec, list):
        return [_fill(s, row, context) if isinstance(s, str) else s for s in spec], False
    if spec is None:
        return None, False
    if spec == PICK:
        return None, True
    filled = _fill(spec, row, context)
    if not filled:
        return None, False
    return (filled if filled.endswith(".json") else _cap(filled)), False


def build(root, recipe, hero_art, picks, where):
    """(output stem below the hero folder, card, warnings) for one hero; NoRow when no row matches.
    recipe has its {hero}/{HERO_DIR} already filled; picks is the hero's _scene_picks.json beside the scene."""
    spec = recipe["tableRecipe"]
    data = table(root)
    value = hero_value(root, hero_art, spec["key"])
    row = row_for(data.get(spec["section"], []), spec["key"], value)
    if row is None:
        raise NoRow(f"{where}: {hero_art} has {spec['key']} {value!r}, which no {spec['section']} row of {TABLE} covers")
    element = hero_value(root, hero_art, "element") or "Neutral"
    context = {"key": str(value), "element": element.lower(), "mat": materials(root).get(element, "{mat}")}
    output = _fill(spec.get("output", "scene-" + spec["section"]), row, context)
    own = (picks or {}).get(output.removeprefix("scene-"), {})
    warnings = []
    card = {}
    for field, raw in recipe.items():
        if field in ("tableRecipe", "components"):
            if field == "components":
                card["components"] = {}
            continue
        card[field] = _fill(raw, row, context) if isinstance(raw, str) else raw
    components = card.setdefault("components", {})
    for slot, raw in recipe.get("components", {}).items():
        piece, needs_pick = _component(raw, row, context)
        if slot in own:
            piece = own[slot]
        elif needs_pick:
            warnings.append(f"{where}: {hero_art} has no {output} pick for {slot}")
        if piece is not None:
            components[slot] = piece
    for slot, piece in own.items():
        if slot not in recipe.get("components", {}) and piece is not None:
            components[slot] = piece
    if not components:
        del card["components"]
    return output, card, warnings
