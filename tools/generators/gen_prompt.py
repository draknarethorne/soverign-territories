#!/usr/bin/env python3
"""Generate a prompt .txt from an art-source card + hero card + stage template.

Reads a card (data/art/_sets/<group>/<slug>/<phase folders>/<name>.json), pulls traits
from the referenced hero def, fills the {{TOKEN}} slots in the template, and writes the
prompt .txt named by the card's path (source_naming):
prompts/<group>/[<division>/]<Hero>/<Hero>_<Words>.txt. Model-agnostic — the output feeds
any ComfyUI workflow.

Usage:
    python tools/generators/gen_prompt.py                                   # everything
    python tools/generators/gen_prompt.py --group drakn-sisters             # one group
    python tools/generators/gen_prompt.py --group drakn-sisters --slug drakness
    python tools/generators/gen_prompt.py --group drakn-sisters --slug drakness --stage hair
    python tools/generators/gen_prompt.py --group drakn-sisters --slug drakness --stage hair --family down
    python tools/generators/gen_prompt.py --cleanup                         # regenerate prompts, then preview orphan deletion
    python tools/generators/gen_prompt.py --cleanup --yes                   # regenerate prompts, then delete orphans
Filters compose (all default to "any"); omitting all of them generates every card under
data/art/_sets/. After regenerating the selected prompts, --cleanup lists .txt files
that no longer match a current card's prompt; add --yes to actually delete them.
Cleanup is scoped to directories touched by the run, skips prompts/_archive/, and
does not run if generation fails. Successful writes before an error remain in place.
"""
import argparse
import collections
import fnmatch
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import art_layout  # noqa: E402
import base_sets  # noqa: E402
import source_naming  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def load_card(card_path):
    """A source card: its file (resolved when it extends a base recipe), or the base-set recipe expanded at that path when the hero has no file of its own."""
    path = ROOT / card_path
    return base_sets.resolve(ROOT, path, load_json(path)) if path.exists() else base_sets.read(ROOT, path)


_SLOT = re.compile(r"\[\[([A-Za-z0-9_]+)\]\]")


def piece_slots(text):
    """Names of the [[SLOT]] markers in a piece's text."""
    return set(_SLOT.findall(text)) if isinstance(text, str) else set()


def _load_chain(path, _seen=()):
    path = pathlib.Path(path)
    piece = load_json(path)
    base_ref = piece.get("extends") if isinstance(piece, dict) else None
    if not base_ref:
        return piece
    if str(path) in _seen:
        sys.exit(f"ERROR: {path} extends itself through {' -> '.join(_seen)}")
    base_path = ROOT / base_ref
    if not base_path.exists():
        sys.exit(f"ERROR: {path} extends {base_ref}, which does not exist")
    base = _load_chain(base_path, _seen + (str(path),))
    out = {k: v for k, v in base.items() if k not in ("id", "name", "notes", "tags")}
    for key, val in piece.items():
        if key in ("extends", "vars", "varsFrom"):
            continue
        if key == "negatives":
            val = list(dict.fromkeys(list(base.get("negatives", [])) + list(val)))
        elif isinstance(val, str) and isinstance(base.get(key), str):
            if "{{BASE}}" in val:
                val = val.replace("{{BASE}}", base[key].rstrip())
            elif val.startswith("+"):
                tail = val[1:].strip()
                val = base[key].rstrip() + ("" if tail[:1] in ",;.:" else " ") + tail
        out[key] = val
    design = load_json(ROOT / piece["varsFrom"]).get("vars", {}) if piece.get("varsFrom") else {}
    if "vars" in base or design or "vars" in piece:
        out["vars"] = {**base.get("vars", {}), **design, **piece.get("vars", {})}
    return out


def load_piece(path):
    """A reusable art piece with its `extends` chain resolved.

    A piece may name a base piece ("extends": "data/art/...json") and then only carry what is different, so a hero's own necklace is the library necklace plus her details
    instead of a second full description. Its own fields replace the base's; in a text field `{{BASE}}` is replaced by the base's text (put the base wherever it reads best),
    and a value starting with "+" is the base's text followed by the rest (no space is added when the rest starts with , ; . or :, so "+, with fine engraving" continues the base's sentence);
    `negatives` are the base's plus its own. Bases may extend further bases; a cycle is an error.

    A base can also be a frame with named gaps, `[[SLOT]]` in its text; a piece that extends it fills them with `"vars": {"SLOT": "text"}`, so ten heroes share one frame and
    each writes only her own metal, shape or engraving. `"varsFrom": "data/art/...json"` takes the values from a design file (kind `design`) so several pieces of one hero
    share one set of values. Every slot of a derived piece must be filled.

    A set piece has `"includes": [piece, piece, ...]` instead of a description: its description is theirs joined with "; " (a jewellery set is a real ring, earring and necklace)."""
    piece = _load_chain(path)
    if not isinstance(piece, dict):
        return piece
    if piece.get("includes"):  # a set: the description is the included pieces' descriptions in order
        piece = dict(piece)
        parts = [load_piece(ROOT / ref).get("description", "") for ref in piece.pop("includes")]
        piece["description"] = "; ".join(p.strip().rstrip(".;") for p in parts if p)
    derived = bool(load_json(path).get("extends"))
    values = piece.pop("vars", {})
    if not derived and not values:
        return piece

    def fill(text):
        return _SLOT.sub(lambda m: str(values[m.group(1)]) if m.group(1) in values else m.group(0), text)

    out = {k: fill(v) if isinstance(v, str) else [fill(x) if isinstance(x, str) else x for x in v] if isinstance(v, list) else v for k, v in piece.items()}
    left = sorted(set().union(*(piece_slots(v) for v in out.values() if isinstance(v, str))))
    if derived and left:
        sys.exit(f"ERROR: {path} leaves slot(s) {', '.join(left)} unfilled; add them to its \"vars\"")
    return out

_CARD_INDEX = None


def card_index():
    """cardId -> parsed gameplay card, for every card under data/cards/. Built once.
    Gameplay cards are the primary record of a card; art identities link to them by
    cardId and pull identity attributes (name, element, sex, ...) from here rather
    than duplicating them."""
    global _CARD_INDEX
    if _CARD_INDEX is None:
        _CARD_INDEX = {}
        for p in sorted((ROOT / "data/cards").rglob("*.json")):
            d = load_json(p)
            if isinstance(d, dict) and "cardId" in d:
                _CARD_INDEX[d["cardId"]] = d
    return _CARD_INDEX


def load_identity(rel_path):
    """Load an art identity (data/art/heroes|dragons/**) and resolve its cardId link.
    The card-owned attributes become fields of the returned dict (name, element, sex,
    race, class) so callers see one merged view; the identity's own fields (palette,
    physique, description) are never overwritten by the card. A test-bed identity
    (testBed: true) has no card and carries its own name. A dangling cardId is a hard
    error -- a broken link must never silently produce a prompt."""
    ident = load_json(ROOT / rel_path)
    if ident.get("kind") in ("brand", "cardart"):
        return ident  # no gameplay card of its own: brand names heroes and the world; cardart styles many gameplay cards
    cid = ident.get("cardId")
    if cid is None:
        if not ident.get("testBed"):
            sys.exit(f"ERROR: {rel_path} has no cardId and is not a testBed identity")
        return ident
    card = card_index().get(cid)
    if card is None:
        sys.exit(f"ERROR: {rel_path} links to cardId '{cid}' but no such card exists under data/cards/")
    for field in ("name", "element", "sex", "race", "class"):
        if field in card:
            ident.setdefault(field, card[field])
    return ident


def decap(s):
    """Lower-case the first letter for mid-sentence injection."""
    return (s[0].lower() + s[1:]) if s else s


_PHRASES = None


def phrases():
    """data/art/_settings/phrases.json: every sentence the generator adds to a hero prompt on its own, so none is hidden in code."""
    global _PHRASES
    if _PHRASES is None:
        _PHRASES = load_json(ROOT / "data/art/_settings/phrases.json")
    return _PHRASES


def cleanup(text):
    """Collapse artifacts left by empty tokens (e.g. an empty HERO_NEG between two
    literal commas): ', , ' -> ', ', and an empty token right before the trailing
    period (', .' -> '.', when HERO_NEG is the last item in a negative list)."""
    while ", ," in text:
        text = text.replace(", ,", ",")
    while ", ." in text:
        text = text.replace(", .", ".")
    return text


def apply_optional_lines(template, toks):
    """A template line starting with '?' is optional: kept (without the '?') only if every token
    in it has a non-empty value, otherwise dropped. Lets a template offer slots like Headwear that
    most cards never fill, without printing an empty 'Headwear: .' line."""
    out, dropped = [], False
    for line in template.split("\n"):
        if line.startswith("?"):
            names = re.findall(r"{{(\w+)}}", line)
            if all(toks.get(n) for n in names):
                out.append(line[1:])
            else:
                dropped = True
            continue
        out.append(line)
    text = "\n".join(out)
    if dropped:
        while "\n\n\n" in text:
            text = text.replace("\n\n\n", "\n\n")
    return text


def resolve_hair(pal):
    """Base hair colour, plus an optional highlight-style piece (hairHighlights) whose
    {{HIGHLIGHT_COLOR}} is filled from hairHighlightColor. No highlights -> hairColor unchanged."""
    base = pal["hairColor"]
    if "hairHighlights" in pal:
        style = load_json(ROOT / pal["hairHighlights"])["description"]
        base += ", " + style.replace("{{HIGHLIGHT_COLOR}}", pal["hairHighlightColor"])
    return base


def resolve_hairstyle(pal):
    """HAIRSTYLE comes either from a referenced component (data/art/hair/*.json,
    field 'aPoseStyle') or, for back-compat, a plain 'hairStyle' string on the hero.
    A component reference lets a hero carry a unique/signature A-pose hairstyle
    with a one-line swap, instead of every hero inlining the same text."""
    if "hairStyleComponent" in pal:
        component = load_json(ROOT / pal["hairStyleComponent"])
        return component["a_pose_style"]
    return pal.get("hairStyle") or "keep the incoming hairstyle, length and texture"


def resolve_breeze(pal):
    """The hair piece's own 'breeze' line (a very slight lift ...), so the template never hard-codes it."""
    if "hairStyleComponent" in pal:
        return load_json(ROOT / pal["hairStyleComponent"]).get("breeze", phrases()["defaultBreeze"])
    return phrases()["defaultBreeze"]


def resolve_hairstyle_negatives(pal):
    """Optional 'a_pose_negatives' list on the hair component (e.g. ponytail, bun) so a
    style that must fully replace the source photo's hair can ban what leaks through."""
    if "hairStyleComponent" in pal:
        component = load_json(ROOT / pal["hairStyleComponent"])
        return ", ".join(component.get("a_pose_negatives", []))
    return ""


def soft_eye(glamour):
    """Iris colour only (e.g. 'Deep violet irises'), dropping striations/limbal-ring detail.
    Used by stages that preserve the incoming eyes, where the full glamour line over-emphasises them.
    A hero that keeps the reference image's own eyes names no colour, so the soft form is plain 'eye colour'
    (the eye effects read 'fading to the natural {{EYE_SOFT}} at the rim')."""
    if "own eye colour" in glamour:
        return "eye colour"
    m = re.match(r"(.*?\biris(?:es)?)\b", glamour)
    return decap(m.group(1) if m else glamour)


# A template token that a card does not fill (components.<slot>) falls back to a default
# piece, chosen by the card's stage and, where it differs, the hero's sex. Templates stay thin
# shells; the proven text lives in data/art pieces. Override per card with components.<slot>
# (a piece path, a literal, or '+literal' to extend).
SLOT_DEFAULTS = {
    "eye_effect": {"*": "data/art/wardrobe/effects/eyes/partial-glow.json"},
    "background": {
        stage: "data/art/backgrounds/studio/grey-even.json"
        for stage in ("pose", "head", "hair", "motion", "armor", "clothing")
    },
    "realm": {"scene": "data/art/realms/fantasy.json"},
    "photo_style": {"scene": "data/art/studio/photography/scene-full-body-85mm.json"},
    "framing": {"*": "data/art/studio/framing/bust-up.json"},
    "view": {
        "head": "data/art/studio/views/head/front.json",
        "pose": "data/art/studio/views/body/front.json",
    },
    "expression": {
        "head": "data/art/motion/expressions/studio/studio-soft-smile.json",
        "pose": {
            "female": "data/art/motion/expressions/studio/studio-soft-smile.json",
            "male": "data/art/motion/expressions/studio/studio-confident-soft-smile.json",
        },
    },
    "underlayer": {
        "pose": {
            "female": "data/art/wardrobe/swimwear/bikini/triangle-bikini.json",
            "male": "data/art/wardrobe/swimwear/trunks/swim-brief.json",
        },
    },
    # The Footwear: line of the Alpha pose templates (it was once nested inside the swimwear pieces); males wear none.
    "footwear": {
        "pose": {"female": "data/art/wardrobe/footwear/heels/matching-open-toed-heels.json"},
    },
    # Surface finish of metallic pieces (wardrobe/finishes/*); swimwear pieces embed {{SHEEN}}.
    "sheen": {
        "pose": {"female": "data/art/wardrobe/finishes/satin.json"},
    },
    # First-shot base variants in 2_Bare still start from the original photo.
    # A hero can carry her own (art.defaultBaseLayer, art.defaultBareBase); a card's components.<slot> wins over both.
    "base_layer": {
        "alpha": {"female": "data/art/wardrobe/swimwear/base/skin-tone-base-layer.json"},
    },
    "bare_base": {
        "alpha": {
            "female": "data/art/wardrobe/swimwear/base/edit/bare-skin-study.json",
            "male": "data/art/wardrobe/swimwear/base/edit/bare-skin-study-male.json",
        },
    },
}


BAREFOOT_A_POSE = "data/art/wardrobe/footwear/barefoot/barefoot-a-pose.json"
BAREFOOT_FLEXIBLE = "data/art/wardrobe/footwear/barefoot/barefoot-flexible.json"

# The alpha stage (the hero's creation chain) uses the same slot defaults as the pose stage.
for _entry in SLOT_DEFAULTS.values():
    if "pose" in _entry:
        _entry["alpha"] = _entry["pose"]


def studio_defaults():
    return json.loads((ROOT / "data/art/_settings/studio.json").read_text(encoding="utf-8"))


def group_of(card_path):
    """The set group (angel-primes, drakn-sisters ...) of a card file under data/art/_sets."""
    parts = pathlib.PurePath(str(card_path).replace("\\", "/")).parts
    return parts[parts.index("_sets") + 1] if "_sets" in parts else None


def default_slot(slot, stage, sex):
    entry = SLOT_DEFAULTS[slot]
    value = entry.get(stage, entry.get("*"))
    if isinstance(value, dict):
        value = value.get(sex)
    return value

# One shared studio face-styling line for every studio-backdrop stage, so makeup stays
# present-but-subtle and identical from the full-body shot to the close-up.
def face_style(female, eyeshadow, blush, brow=None):
    p = phrases()["faceStyle"]
    brows = p["brows"].format(brow=brow) if brow else p["browsDefault"]
    blush_text = p["blush"].format(blush=blush) if blush else p["blushDefault"]
    return p["female" if female else "male"].format(eyeshadow=eyeshadow, blush=blush_text, brows=brows)


# Fidelity line (phrases.json keepLine) for every stage that takes in an A-pose; stages that need more re-assert it per card
# with keyDetails (the Critical details block).

# Details a stage can call out up front in one Critical details block; the later lines then do not repeat them.
# A card picks its own with "keyDetails"; a template without a card choice uses its default here (none = no block).
# "bust" is the shared enlarging line (phrases.json bustKey); "ownBust" is the hero's own physique bust line.
KEY_LABELS = {"hair": "Hair", "bust": "Bust", "ownBust": "Bust", "chest": "Chest", "eyes": "Eyes", "skin": "Skin", "legs": "Legs"}
DENOISE_RANGE = re.compile(r"~?(\d(?:\.\d+)?)(?:-(\d(?:\.\d+)?))?")
DENOISE_LINE = re.compile(r"Denoise (~?\d(?:\.\d+)?(?:-\d(?:\.\d+)?)?)\.")


def apply_denoise(template, card, card_path):
    """The template header's 'Denoise ~lo-hi.' line is the stage default; a card's "denoise" replaces it.
    Return the template and the denoise it now states (None when it states none)."""
    head, sep, body = template.partition("\nprompt:")
    line = DENOISE_LINE.search(head)
    if "denoise_hint" in card:
        sys.exit(f"ERROR: {card_path}: denoise_hint is retired; a card's \"denoise\" alone overrides its template's default")
    value = card.get("denoise")
    if value is None:
        return template, line.group(1) if line else None
    rng = DENOISE_RANGE.fullmatch(value) if isinstance(value, str) else None
    if not rng or not 0 <= float(rng.group(1)) <= float(rng.group(2) or rng.group(1)) <= 1:
        sys.exit(f"ERROR: {card_path}: denoise must be a range such as ~0.5-0.7 from 0 to 1, not {value!r}")
    if not line:
        sys.exit(f"ERROR: {card_path}: denoise has no effect because {card['template']} states no 'Denoise ~...' line; remove it")
    return head[:line.start(1)] + value + head[line.end(1):] + sep + body, value


TEMPLATE_KEY_DEFAULTS = {
    "pose-female-human.txt": ["hair", "bust", "eyes", "skin", "legs"],
    "bare-human.txt": ["hair", "ownBust", "eyes", "skin"],  # the Bare step re-asserts the likeness; the rest of the build is the Body line
    # The first-shot base variants retain their distinct figure profiles.
    "bare-base-human.txt": ["hair", "ownBust", "eyes", "skin"],
    "bare-neutral-human.txt": ["hair", "bust", "eyes", "skin", "legs"],
    # Footwear edits keep the outfit but restate the character's own attributes.
    "footwear-preserve-reference-human.txt": ["hair", "ownBust", "eyes", "skin", "legs"],
}
# The edit stages run at a high denoise (_templates/heroes/*.txt, 0.7 to 0.95), where the incoming image no longer pins the likeness, so they state it too: the same
# hair, eyes, skin and own-bust lines as the Prime and Bare steps. Hair edits do not restate the hair; a staged scene only restates the face.
for _t in ("wardrobe-human.txt", "scene-minimal-human.txt", "scene-complete-human.txt",
           "showcase-human.txt", "showcase-photo-human.txt", "pose-view-human.txt", "motion-human.txt"):
    TEMPLATE_KEY_DEFAULTS[_t] = ["hair", "ownBust", "eyes", "skin"]
TEMPLATE_KEY_DEFAULTS["head-human.txt"] = ["hair", "eyes", "skin"]
TEMPLATE_KEY_DEFAULTS["hair-human.txt"] = ["eyes", "skin"]
TEMPLATE_KEY_DEFAULTS["scene-staged-human.txt"] = ["eyes", "skin"]

# Physique fields that make the Figure line, in order (the female schema has bust and hips, the male chest and waist).
FIGURE_FIELDS_FEMALE = ("build", "torso", "bust", "arms", "hips", "legs")
FIGURE_FIELDS_MALE = ("build", "chest", "arms", "waist", "legs")


def apply_figure_profile(hero, profile):
    """figureProfile: standard swaps the hero's individual build for the standard figure (phrases.json standardFigure),
    keeping her bust; any other value keeps her own physique. Card overrides.physique still wins afterwards."""
    if profile != "standard":
        return
    phy = hero["art"]["physique"]
    sex = "female" if "bust" in phy else "male"
    std = phrases()["standardFigure"].get(sex)
    if not std:
        sys.exit(f"ERROR: figureProfile standard has no standardFigure for {sex} in _settings/phrases.json")
    own = set(FIGURE_FIELDS_FEMALE) | set(FIGURE_FIELDS_MALE)
    hero["art"]["physique"] = {**{k: v for k, v in phy.items() if k not in own or k == "bust"}, **std}


def element_tokens(hero):
    """{{ELEMENT_<FIELD>}} for each effects field of the hero's element (data/art/elements/<element>.json), with the hero's
    own art.elementEffects over it. The element is the gameplay card's (merged by load_identity), else the test-bed
    identity's profile.element, else Neutral."""
    element = hero.get("element") or (hero.get("profile") or {}).get("element") or "Neutral"
    path = ROOT / "data/art/elements" / f"{element.lower()}.json"
    if not path.is_file():
        sys.exit(f"ERROR: {hero.get('name')}: element '{element}' has no {path.relative_to(ROOT).as_posix()}")
    effects = {**load_json(path)["effects"], **hero["art"].get("elementEffects", {})}
    return {"ELEMENT_" + field.upper(): text for field, text in effects.items()}


def tokens_for(hero, keys=(), split_key_details=False):
    pal = hero["art"]["palette"]
    phy = hero["art"]["physique"]
    primary = pal["primaryColor"]
    accent = pal["accentColors"][0]
    eyeshadow = pal.get("eyeshadowColor", accent.split()[-1].lower())
    # The Figure line is the physique fields in this order, nothing added by the generator. Items promoted to the
    # Critical details block (bust, legs) are not repeated in it.
    order = FIGURE_FIELDS_FEMALE if "bust" in phy else FIGURE_FIELDS_MALE
    shown = set(keys) | ({"bust"} if "ownBust" in keys else set())
    figure = "; ".join([decap(phy[k]) for k in order if phy.get(k) and k not in shown] + list(phy.get("distinguishingMarks", [])))
    figure_frame = "; ".join([decap(phy[k]) for k in order if phy.get(k) and k not in shown and k != "bust"] + list(phy.get("distinguishingMarks", [])))
    skin = decap(pal["skinTone"])
    eye_neg = ", ".join(pal.get("eyeColorNegatives", []))
    skin_neg = ", ".join(pal.get("skinColorNegatives", []))
    # Generic, PERMANENT hero-specific negatives beyond eye/skin (e.g. a hero who must
    # never show wings/fangs/a tail). May be empty; cleanup() below removes the slack.
    hero_neg = ", ".join(hero["art"].get("negatives", []))
    key_text = {
        "hair": resolve_hair(pal),
        "bust": phrases()["bustKey"] if "bust" in phy else None,
        "ownBust": phy.get("bust"),
        "chest": phy.get("chest"),
        "eyes": pal["eyeColorGlamour"],
        "skin": pal["skinTone"],
        "legs": phy["legs"],
    }
    key_lines = [(k, f"{KEY_LABELS[k]}: {decap(key_text[k])}.") for k in keys if key_text.get(k)]
    split_at = next((i for i, (k, _) in enumerate(key_lines) if k in ("eyes", "skin")), len(key_lines))
    before = key_lines[:split_at] if split_key_details else key_lines
    after = key_lines[split_at:] if split_key_details else []
    hair_style = "{{HAIRSTYLE}}; " + decap(resolve_breeze(pal)).rstrip(".")
    return {
        "KEY_BLOCK": ("Critical details - these must be clearly visible:\n" + "\n".join(line for _, line in key_lines)) if key_lines else "",
        "KEY_BEFORE_BUST": ("Critical details - these must be clearly visible:\n" + "\n".join(line for _, line in before)).rstrip() if key_lines else "",
        "KEY_AFTER_BUST": "\n".join(line for _, line in after),
        "EYE_COLOR_PART": "" if "eyes" in keys else "{{EYE}}, ",
        "SKIN_LINE": "" if "skin" in keys else skin,
        "HERO": hero["name"],
        "PRIMARY": primary,
        "METAL": pal.get("metal", accent.split()[-1].lower()),
        "ACCENT_SOFT": accent.split()[-1].lower(),
        "NAIL": pal.get("nailColor", "Light " + primary.split()[-1]),
        "LIP": pal.get("lipColor", "berry"),
        "EYESHADOW": eyeshadow,
        "BLUSH": pal.get("blushColor", "natural"),
        "LASH": pal.get("lashColor", "black"),
        "BROW": pal.get("browColor", "natural"),
        "MAGIC": pal.get("magicColor", accent.split()[-1].lower()),
        "GEM": pal.get("gemColor", accent.split()[-1].lower()),
        "FIGURE": figure,
        "FIGURE_FRAME": figure_frame,
        "SKIN": skin,
        "EYE": decap(pal["eyeColorGlamour"]),
        "EYE_SOFT": soft_eye(pal["eyeColorGlamour"]),
        "HAIR": decap(resolve_hair(pal)),
        "HAIR_NEG": ", ".join(pal.get("hairColorNegatives", [])),
        "HAIRSTYLE": decap(resolve_hairstyle(pal)),
        "HAIRSTYLE_NEG": resolve_hairstyle_negatives(pal),
        # One hair block for the A-pose (colour, highlights, style, breeze); later stages keep it through KEEP_LINE.
        "HAIR_ESTABLISH": hair_style if "hair" in keys else "{{HAIR}}; " + hair_style,
        "KEEP_LINE": phrases()["keepLine"]["female" if "bust" in phy else "male"],
        "FACE_STYLE": face_style("bust" in phy, eyeshadow, pal.get("blushColor"), pal.get("browColor")),
        "FIGURE_NEG": phrases()["figureNegatives"]["female" if "bust" in phy else "male"],
        "LEGS": phy["legs"],
        "EYE_NEG": eye_neg,
        "SKIN_NEG": skin_neg,
        "HERO_NEG": hero_neg,
        **element_tokens(hero),
    }


def tokens_for_brand(ident, card):
    """Tokens for the brand templates (data/art/_templates/brand): the lineup of heroes in key-art order, the shared light and
    world, and, for an element icon card (card 'element'), that element's motif with its hero's colour and metal."""
    b = ident["brand"]
    rows = {"front": [], "back": []}
    for i, e in enumerate(b["lineup"], 1):
        if not (ROOT / f"data/art/heroes/drakn-sisters/{e['hero']}-thorne.json").exists():
            sys.exit(f"ERROR: brand lineup hero '{e['hero']}' has no identity under data/art/heroes/drakn-sisters/")
        rows[e["row"]].append(f"{i}) a woman in {e['look']}")
    sky, light = b["sky"], b["light"]
    toks = {
        "NAME": b["name"], "NAME_UPPER": b["name"].upper(), "TAGLINE": b["tagline"], "RIDGE": b["ridge"], "LIGHT": light,
        "LIGHT_SENTENCE": light[0].upper() + light[1:], "SKY": sky, "SKY_SENTENCE": sky[0].upper() + sky[1:],
        "WORLD": b.get("world", ""),
        "LINEUP_FRONT": "; ".join(rows["front"]) + ".", "LINEUP_BACK": "; ".join(rows["back"]) + ".",
    }
    element = card.get("element")
    if element:
        match = next((e for e in b["elements"] if e["element"] == element), None)
        if match is None:
            sys.exit(f"ERROR: brand has no element '{element}' (card {card['artId']})")
        pal = load_json(ROOT / f"data/art/heroes/drakn-sisters/{match['hero']}-thorne.json")["art"]["palette"]
        toks.update({"ELEMENT": element, "MOTIF": match["motif"], "ELEMENT_COLOR": pal["primaryColor"], "ELEMENT_METAL": pal.get("metal", "gold")})
    return toks


def tokens_for_cardart(ident, card):
    """Tokens for the card-art template: the gameplay card's name, element and lore, the shared style, and the category framing."""
    ca = ident["cardart"]
    gp = card_index().get(card["cardId"])
    if gp is None:
        sys.exit(f"ERROR: card-art card {card['artId']} names cardId '{card['cardId']}' but no such card exists under data/cards/")
    cat = ca["categories"].get(card["category"])
    el = ca["elements"].get(gp.get("element", "Neutral"))
    if cat is None or el is None:
        sys.exit(f"ERROR: card-art card {card['artId']}: unknown category '{card['category']}' or element '{gp.get('element')}'")
    return {
        "NAME": gp.get("creatureType") or gp["name"], "LORE": gp.get("lore", "").strip(), "STYLE": ca["style"],
        "FRAMING": cat["framing"][0].upper() + cat["framing"][1:], "BACKGROUND": cat["background"],
        "ELEMENT_LINE": f"Colour palette of {el['color']}, with {el['fx']} around the subject.",
        "GRANDEUR": phrases()["grandeur"].get(gp.get("rarity", {}).get("tier", "Common"), ""),
    }


def tokens_for_dragon(dragon):
    """A dragon identity (data/art/dragons/elder-dragons/*.json) has no 'art' section
    -- no palette/physique, since it's not a humanoid hero. Its tokens are its
    name/element (pulled from its gameplay card by load_identity) and its own
    description, for the dragon archetype's text-to-image templates (no incoming
    reference image to edit -- a dragon is generated entirely from its description,
    unlike a hero's img2img pipeline)."""
    morphology = phrases()["dragonMorphology"]
    fields = {k: label for k, label in morphology.items() if k not in ("notes", "headFields") and dragon.get(k)}

    def line(keys):
        return " ".join(label.format(decap(dragon[k]).rstrip(".")) for k, label in fields.items() if k in keys)

    return {
        "DRAGON": dragon["name"],
        "DESCRIPTION": dragon["description"],
        "MORPHOLOGY": line(fields),
        "MORPHOLOGY_HEAD": line(morphology["headFields"]),
        "ELEMENT": dragon.get("element", ""),
    }


_COMPONENT_META_KEYS = {"id", "kind", "name", "compatibleStages", "sourceVariant", "status", "notes", "mood", "element", "tags", "backgroundRealm", "target", "mode"}
_CUSTOM_POLICY_CONTENT = {"description", "negatives"}


def custom_policy_problems(policy):
    """Problems with a resolved custom policy. Through `extends` it may reuse another
    piece's description and negatives, but no other content field it could not emit."""
    problems = []
    extra = sorted(set(policy) - _COMPONENT_META_KEYS - _CUSTOM_POLICY_CONTENT)
    if extra:
        problems.append(f"custom policy can only use description and negatives, but it has {', '.join(extra)}")
    if policy.get("mode") == "replace" and not str(policy.get("description", "")).strip():
        problems.append("replacement policy needs a nonempty description (its own or inherited)")
    return problems


# A motion's own default gaze/expression are stored under these names so the
# slot/field they describe (gaze, expression) stays a distinct, independently
# overridable concern -- not baked into "motion" itself. See data/art/README.md
# "Field-name vocabulary" and data/art/_schema/field-vocabulary.json.
_FIELD_ALIASES = {"defaultGaze": "gaze", "defaultExpression": "expression"}

_FIELD_VOCAB = load_json(ROOT / "data/art/_schema/field-vocabulary.json")


def _resolve_field_value(key, val):
    """A field's value (e.g. a motion's defaultGaze/defaultExpression) may itself
    be a path to a shared motion/gaze or motion/expressions piece -- for a default
    that's genuinely reused across several motions -- instead of inline literal
    text -- for a one-off default unique to that motion. Resolve a path reference
    down to its own plain-text value; a literal string passes through unchanged.
    This is the read-side counterpart to _is_literal_ref (the write/override side
    used by components.<slot>) -- same path-or-literal duality, single source of
    truth instead of copy-pasted duplicate text drifting apart over time."""
    if not (isinstance(val, str) and val.lower().endswith(".json") and (ROOT / val).exists()):
        return val
    canonical = _FIELD_ALIASES.get(key, key)
    piece = load_piece(ROOT / val)
    return piece.get(canonical, val)


def resolve_component_tokens(card):
    """A base-set card may reference a reusable component (data/art/hair/*.json,
    data/art/motion/*.json, ...). Every non-metadata field becomes a token of the
    same name, UPPERCASED (snake_case fields -> TOKEN_NAME; defaultGaze/
    defaultExpression -> GAZE/EXPRESSION, their canonical alias); list fields
    (e.g. 'extras') join with newlines. Lets Hair/Motion/Armor stages compose a
    prompt from hero data + a reusable, hero-agnostic component."""
    ref = card.get("component")
    if not ref:
        return {}
    component = load_piece(ROOT / ref)
    toks = {}
    for key, val in component.items():
        if key in _COMPONENT_META_KEYS:
            continue
        token = _FIELD_ALIASES.get(key, key).upper()
        val = _resolve_field_value(key, val)
        toks[token] = "\n".join(val) if isinstance(val, list) else val
    return toks


def _is_literal_ref(ref):
    """A components.<slot> value is either a path to a piece JSON, or -- for a
    quick final tweak, or a one-off scene authored entirely from scratch -- a
    literal inline string used directly as that slot's own content."""
    path = ROOT / ref
    return not (ref.lower().endswith(".json") and path.exists())


_EXTEND_PREFIX = "+"
# components.<slot>: "off" empties a slot (and its default), so the template's optional line drops.
_OFF = "off"


def resolve_components_tokens(card, negative_slot_order=()):
    """A base-set card may compose a prompt from SEVERAL named-slot pieces instead
    of one complete component -- 'components': {'wearing': '<path>', 'jewelry':
    '<path>', 'back': '<path>', ...}. This is how a full outfit (armor/clothing) is
    assembled from small, independently reusable pieces (a necklace, a cape, a
    weapon) instead of re-describing jewelry inline in every complete-outfit file.
    The token takes the SLOT's name (not the piece file's own field name) -- e.g.
    components.jewelry -> {{JEWELRY}} -- so any interchangeable piece can fill that
    slot. Always exactly ONE token per slot, regardless of how many content fields
    the piece has (joined with spaces if more than one) -- this is what lets a
    scene reference a rich multi-field motion component (body/head/pose/...) for
    its 'pose' slot without exploding into a dozen new per-field template tokens.
    Keep the template's token surface flat and small; let pieces be rich.

    A slot's value may also be a literal inline string instead of a path (see
    _is_literal_ref) -- a quick scene-level tweak, or a fully from-scratch scene,
    without needing a reusable piece file at all.

    Field-name override rule: fields marked "overridable" in
    data/art/_schema/field-vocabulary.json (currently: gaze, expression) can be
    swapped independently of the piece that embeds them. If a slot's own content
    has a field whose canonical name (see _FIELD_ALIASES) matches the slot's own
    name -- e.g. components.expression -> a piece/literal with field 'expression'
    -- that value is registered as an override. Any OTHER slot's piece with a
    field of that same canonical name (e.g. a motion's own 'defaultExpression')
    gets it SUBSTITUTED IN PLACE, not just dropped -- so a motion's embedded
    default expression is silently replaced by an explicit components.expression
    override inside the motion's own joined {{POSE}} text, with no risk of both
    showing up and contradicting each other, and no template changes required.
    Non-overridable fields (body, head, pose, ...) can never be hijacked this way
    even if a future slot happens to share a field name -- only fields explicitly
    opted into the registry participate.

    Override vs extend: a literal override value that starts with "+" (e.g.
    "+teeth just visible, a faint smirk.") EXTENDS whatever the default would
    otherwise have been (the motion's own defaultExpression/defaultGaze, or
    another slot's value for that canonical field) instead of replacing it --
    appended after it. A plain literal or a piece reference (no "+") is a full
    replace, as before. Lets a scene reuse a proven, "validated" default and only
    tweak the one small thing that's different this time, instead of re-authoring
    the whole expression/gaze from scratch for a minor variation."""
    slots = card.get("components")
    if not slots:
        return {}

    piece_content = {}
    extensions = {}
    for slot, ref in slots.items():
        if ref == _OFF:
            piece_content[slot] = {slot: ""}
            continue
        if isinstance(ref, str) and ref.startswith(_EXTEND_PREFIX):
            extensions[slot] = ref[len(_EXTEND_PREFIX):].strip()
            continue
        if _is_literal_ref(ref):
            piece_content[slot] = {slot: ref}
            continue
        piece = load_piece(ROOT / ref)
        if piece.get("kind") == "custom-policy" and slot != "custom_" + piece.get("target", ""):
            sys.exit(f"ERROR: {ref} does not target components.{slot}")
        content = {k: v for k, v in piece.items() if k not in _COMPONENT_META_KEYS}
        for field in content:
            canonical = _FIELD_ALIASES.get(field, field)
            if canonical not in _FIELD_VOCAB:
                sys.exit(f"ERROR: unknown field '{field}' in {ref} -- "
                         f"add it to data/art/_schema/field-vocabulary.json")
        piece_content[slot] = {k: _resolve_field_value(k, v) for k, v in content.items()}

    # An extend-mode slot has no content of its own yet -- its base is whatever
    # other slot's piece carries that canonical field (e.g. the "pose" slot's
    # motion carries defaultExpression). No base found just falls back to the
    # fragment alone, which is harmless.
    for slot, fragment in extensions.items():
        base = ""
        for other_slot, content in piece_content.items():
            for field, val in content.items():
                if _FIELD_ALIASES.get(field, field) == slot:
                    base = val
        piece_content[slot] = {slot: (base + " " + fragment).strip() if base else fragment}

    overrides = {}
    for slot, content in piece_content.items():
        for field, val in content.items():
            canonical = _FIELD_ALIASES.get(field, field)
            if canonical == slot and _FIELD_VOCAB.get(canonical, {}).get("overridable"):
                overrides[canonical] = val

    seen_negatives = set()
    for slot in negative_slot_order:
        content = piece_content.get(slot.lower())
        if not content or "negatives" not in content:
            continue
        unique = []
        for term in content["negatives"]:
            key = " ".join(term.split()).casefold()
            if key not in seen_negatives:
                unique.append(term)
                seen_negatives.add(key)
        content["negatives"] = unique

    toks = {}
    for slot, content in piece_content.items():
        # A piece's 'negatives' list feeds a separate {{<SLOT>_NEG}} token, not the slot's own text.
        neg = content.pop("negatives", None)
        if neg is not None:
            toks[slot.upper() + "_NEG"] = ", ".join(neg)
        parts = []
        for key, val in content.items():
            canonical = _FIELD_ALIASES.get(key, key)
            if key != slot and canonical in overrides:
                val = overrides[canonical]
            parts.append("\n".join(val) if isinstance(val, list) else val)
        toks[slot.upper()] = " ".join(p for p in parts if p)
    return toks


def attach_custom_policy_lines(template, card, card_path):
    """Insert selected custom policies beside explicit positive template anchors."""
    components = card.get("components", {})
    custom = [(slot, ref) for slot, ref in components.items() if slot.startswith("custom_")]
    anchors = card.get("customAnchors", {})
    if not isinstance(anchors, dict) or any(
            not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", key)
            or not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", value)
            for key, value in anchors.items()):
        sys.exit(f"ERROR: {card_path}: customAnchors must map lowercase targets to lowercase template tokens")
    for target in anchors:
        if "custom_" + target not in components:
            sys.exit(f"ERROR: {card_path}: customAnchors.{target} has no selected policy")
    if not custom:
        return template

    lines = template.splitlines(keepends=True)
    prompt_lines = [i for i, line in enumerate(lines) if line.strip() == "prompt:"]
    negative_lines = [i for i, line in enumerate(lines) if line.strip() == "negative prompt:"]
    if len(prompt_lines) != 1 or len(negative_lines) != 1 or prompt_lines[0] >= negative_lines[0]:
        sys.exit(f"ERROR: {card_path}: custom policies require one positive and one negative prompt block")

    replacements = set()
    for slot, ref in reversed(custom):
        target = slot[len("custom_"):]
        token = slot.upper()
        if ref.startswith("+"):
            sys.exit(f"ERROR: {card_path}: {slot} cannot use +literal; select a custom policy or literal")
        policy = None
        if ref.lower().endswith(".json"):
            path = ROOT / ref
            if not path.is_file():
                sys.exit(f"ERROR: {card_path}: {slot} policy {ref} does not exist")
            policy = load_piece(path)
            if policy.get("kind") != "custom-policy" or policy.get("target") != target:
                sys.exit(f"ERROR: {card_path}: {ref} does not target {slot}")
            if card["stage"] not in policy.get("compatibleStages", []):
                sys.exit(f"ERROR: {card_path}: {ref} does not support stage {card['stage']}")
            if policy.get("mode", "append") not in ("append", "replace"):
                sys.exit(f"ERROR: {card_path}: {ref} has an invalid custom policy mode")
            if policy.get("mode") == "replace" and not policy.get("description", "").strip():
                sys.exit(f"ERROR: {card_path}: replacement policy {ref} needs a nonempty description")
            for problem in custom_policy_problems(policy):
                sys.exit(f"ERROR: {card_path}: {ref}: {problem}")
            if policy.get("mode") == "replace":
                anchor = anchors.get(target, target)
                if anchor in replacements:
                    sys.exit(f"ERROR: {card_path}: multiple replacement policies target {anchor}")
                replacements.add(anchor)

        positive_start = next(i for i, line in enumerate(lines) if line.strip() == "prompt:")
        negative_start = next(i for i, line in enumerate(lines) if line.strip() == "negative prompt:")
        native = [i for i in range(positive_start + 1, negative_start) if "{{" + token + "}}" in lines[i]]
        if native:
            if target in anchors:
                sys.exit(f"ERROR: {card_path}: {slot} already has a template position; remove its custom anchor")
            if sum(lines[i].count("{{" + token + "}}") for i in native) != 1:
                sys.exit(f"ERROR: {card_path}: {slot} has multiple template positions")
            if policy and policy.get("mode") == "replace":
                anchor_token = "{{" + target.upper() + "}}"
                if sum(line.count(anchor_token) for line in lines[positive_start + 1:negative_start]) != 1:
                    sys.exit(f"ERROR: {card_path}: replacement {slot} requires one {target.upper()} anchor")
            if policy and policy.get("negatives") and not any(
                    "{{" + token + "_NEG}}" in line for line in lines[negative_start + 1:]):
                sys.exit(f"ERROR: {card_path}: template has no negative position for {slot}")
            continue

        anchor = anchors.get(target, target).upper()
        matching = [i for i in range(positive_start + 1, negative_start)
                    if "{{" + anchor + "}}" in lines[i]]
        occurrences = sum(lines[i].count("{{" + anchor + "}}") for i in matching)
        if occurrences != 1:
            sys.exit(f"ERROR: {card_path}: template does not support {slot}: "
                     f"anchor {anchor} occurs {occurrences} times in its positive prompt")
        lines.insert(matching[0] + 1, "?{{" + token + "}}\n")
        negative_start = next(i for i, line in enumerate(lines) if line.strip() == "negative prompt:")
        insert_at = negative_start + 1
        while insert_at < len(lines) and not lines[insert_at].strip():
            insert_at += 1
        lines.insert(insert_at, "?{{" + token + "_NEG}},\n")
    return "".join(lines)


def apply_custom_replacements(toks, template, card):
    """Replace only the chosen anchor and its matching negative, not other prompt text."""
    for slot, ref in card.get("components", {}).items():
        if not slot.startswith("custom_") or not ref.lower().endswith(".json"):
            continue
        policy = load_piece(ROOT / ref)
        if policy.get("mode") != "replace":
            continue
        target = slot[len("custom_"):]
        anchor = card.get("customAnchors", {}).get(target, target).upper()
        custom = slot.upper()
        toks[anchor] = toks[custom]
        toks[custom] = ""
        negative = template.split("negative prompt:", 1)[1]
        if "{{" + anchor + "_NEG}}" in negative:
            toks[anchor + "_NEG"] = toks.get(custom + "_NEG", "")
            toks[custom + "_NEG"] = ""


def generate(card_path, tokens_only=False, dry_run=False):
    card = load_card(card_path)
    hero = load_identity(card["heroArt"])
    if "art" in hero:
        apply_figure_profile(hero, card.get("figureProfile", "individual"))
    # Base-set card may override any palette/physique attribute from the hero definition.
    overrides = card.get("overrides", {})
    for section in ("palette", "physique"):
        if section in overrides:
            hero["art"][section].update(overrides[section])
    template = (ROOT / card["template"]).read_text(encoding="utf-8")
    template = attach_custom_policy_lines(template, card, card_path)
    template, denoise = apply_denoise(template, card, card_path)
    contour = card.get("components", {}).get("body_contour")
    default_contour = studio_defaults().get("bodyContour", "off")
    if isinstance(default_contour, dict):  # per-stage defaults with a "default" fallback
        default_contour = default_contour.get(card["stage"], default_contour.get("default", "off"))
    if contour == "off":  # a card can opt out of the global default
        card["components"].pop("body_contour")
    elif contour is None and "{{BODY_CONTOUR}}" in template and default_contour != "off" and "physique" in hero.get("art", {}):
        male = "bust" not in hero["art"]["physique"]  # male heroes use the <piece>-male variant
        piece = f"data/art/wardrobe/effects/contour/{default_contour}{'-male' if male else ''}.json"
        if (ROOT / piece).exists():
            card.setdefault("components", {})["body_contour"] = piece
    sex = None
    if "art" in hero:
        sex = "female" if "bust" in hero["art"]["physique"] else "male"
        # Footwear sources name the shoe slot footwear or legs_feet; either one fills {{FOOTWEAR}}.
        components = card.get("components", {})
        if "{{FOOTWEAR}}" in template and "{{LEGS_FEET}}" not in template and "legs_feet" in components:
            components.setdefault("footwear", components.pop("legs_feet"))
        if card["stage"] == "alpha" and "{{LIKENESS}}" in template:
            card.setdefault("components", {}).setdefault(
                "likeness", "data/art/reference/appearance/preserve-face-shape.json")
        template_name = pathlib.PurePosixPath(card["template"]).name
        if template_name in (
                "pose-female-human.txt", "pose-male-human.txt",
                "bare-base-human.txt", "bare-neutral-human.txt"):
            components = card.setdefault("components", {})
            if template_name in ("pose-female-human.txt", "pose-male-human.txt"):
                components.setdefault("view", f"data/art/studio/views/body/standing-a-pose-legacy-{sex}.json")
            components.setdefault("photo_style", f"data/art/studio/photography/base-{sex}-85mm.json")
            if card["stage"] == "alpha":
                components.setdefault("background", "data/art/backgrounds/studio/light-grey-seamless.json")
                components.setdefault("lighting", "data/art/studio/lighting/neutral-frontal.json")
                components.setdefault("camera", "data/art/edits/policies/framing-full-length.json")
        hero_defaults = {"underlayer": "defaultUnderlayer", "footwear": "defaultFootwear", "sheen": "defaultSheen", "realm": "defaultRealm",
                         "base_layer": "defaultBaseLayer", "bare_base": "defaultBareBase"}
        for slot in SLOT_DEFAULTS:
            # Sheen tokens live inside the underlayer pieces (and the neutral base layer), so any template with one needs it.
            uses_slot = "{{" + slot.upper() + "}}" in template or (slot == "sheen" and ("{{UNDERLAYER}}" in template or "{{BASE_LAYER}}" in template))
            if uses_slot:
                if (slot in ("view", "background", "lighting", "camera", "photo_style")
                        and "{{ALPHA_POSE_NEG}}" in template and slot not in card.get("components", {})):
                    continue
                default = default_slot(slot, card["stage"], sex)
                # The realm (how realistic the world looks) can be set for a whole group in _settings/studio.json realmByGroup, and a hero's art.defaultRealm wins over it.
                if slot == "realm":
                    default = studio_defaults().get("realmByGroup", {}).get(group_of(card_path), default)
                # A hero can carry her own default underlayer (her signature metallic look) and shoe.
                if hero["art"].get(hero_defaults.get(slot, "")):
                    default = hero["art"][hero_defaults[slot]]
                # One switch for every A-pose: _settings/studio.json aPoseFootwear = "barefoot" replaces each sister's heels.
                if slot == "footwear" and card["stage"] in ("pose", "alpha") and sex == "female" and studio_defaults().get("aPoseFootwear") == "barefoot":
                    view = card.get("components", {}).get("view", "")
                    default = BAREFOOT_FLEXIBLE if view.endswith("/crouched-forward-camera.json") else BAREFOOT_A_POSE
                if default:
                    card.setdefault("components", {}).setdefault(slot, default)
    # A dragon or brand identity has no 'art' section (not humanoid) -- its own, simpler token set.
    keys = card.get("keyDetails", TEMPLATE_KEY_DEFAULTS.get(pathlib.Path(card["template"]).name, []))
    unknown = [k for k in keys if k not in KEY_LABELS]
    if unknown:
        sys.exit(f"ERROR: {card_path}: unknown keyDetails {unknown}; use {sorted(KEY_LABELS)}")
    if "art" in hero:
        for key, field in (("ownBust", "bust"), ("chest", "chest")):
            if key in card.get("keyDetails", []) and not hero["art"]["physique"].get(field):
                sys.exit(f"ERROR: {card_path}: keyDetails {key} requires identity physique.{field}")
    split_key_details = False
    if "art" in hero:
        components = card.get("components", {})
        split_key_details = (
            "{{KEY_AFTER_BUST}}" in template
            and "{{BUST}}" in template
            and bool(components.get("bust"))
            and "key_block" not in components
        )
        toks = tokens_for(hero, keys, split_key_details=split_key_details)
    elif hero.get("kind") == "brand":
        toks = tokens_for_brand(hero, card)
    elif hero.get("kind") == "cardart":
        toks = tokens_for_cardart(hero, card)
    else:
        toks = tokens_for_dragon(hero)
    toks.update(resolve_component_tokens(card))
    negative_slot_order = ()
    if card["template"] in {
        "data/art/_templates/heroes/0_Edit/edit-cleanup-human.txt",
        "data/art/_templates/heroes/1_Alpha/alpha-reference-human.txt",
    } or ("{{ALPHA_POSE_NEG}}" in template and card.get("components", {}).get("view")):
        negative_section = template.split("negative prompt:", 1)[1]
        replaced = set()
        for slot, ref in card.get("components", {}).items():
            if slot.startswith("custom_") and ref.lower().endswith(".json"):
                policy = load_piece(ROOT / ref)
                if policy.get("mode") == "replace":
                    target = slot[len("custom_"):]
                    replaced.add(card.get("customAnchors", {}).get(target, target).upper())
        negative_slot_order = [slot for slot in re.findall(r"{{(\w+)_NEG}}", negative_section)
                               if slot not in replaced]
    component_tokens = resolve_components_tokens(card, negative_slot_order)
    if "{{WEARING}}" in template and "wearing" not in card.get("components", {}):
        legacy = [slot for slot in ("clothing_policy", "clothing")
                  if slot in card.get("components", {})]
        if len(legacy) > 1:
            sys.exit(f"ERROR: {card_path}: multiple legacy outfit slots; select components.wearing")
        if legacy:
            token = legacy[0].upper()
            component_tokens["WEARING"] = component_tokens[token]
            if token + "_NEG" in component_tokens:
                component_tokens["WEARING_NEG"] = component_tokens[token + "_NEG"]
    toks.update(component_tokens)
    if "{{ALPHA_HAIR}}" in template:
        toks["ALPHA_HAIR"] = toks.get("HAIR_POLICY") or "{{HAIR_ESTABLISH}}"
        if toks.get("HAIR_POLICY") and "{{HAIRSTYLE}}" not in toks["HAIR_POLICY"]:
            toks["HAIRSTYLE_NEG"] = ""
        elif not toks.get("HAIR_POLICY"):
            palette = hero["art"]["palette"]
            if palette.get("hairStyleComponent") or palette.get("hairStyle"):
                toks["ALPHA_HAIR"] += (" (fully replace the source photo's hairstyle)"
                                       if sex == "female" else " (override the source hairstyle)")
    if card["stage"] == "alpha" and "{{HAIR_POLICY}}" in template and not toks.get("HAIR_POLICY"):
        toks["HAIR_POLICY"] = "{{HAIRSTYLE}}"
        toks["HAIR_POLICY_NEG"] = "{{HAIRSTYLE_NEG}}"
    if "{{ORDERED_KEY_BLOCK}}" in template:
        toks["ORDERED_KEY_BLOCK"] = toks.get("KEY_BEFORE_BUST", "") if split_key_details else toks.get("KEY_BLOCK", "")
    if denoise is not None:
        toks["DENOISE"] = denoise
    for neg_token in ("FOOTWEAR_NEG", "UNDERLAYER_NEG", "WEARING_NEG", "EXPRESSION_NEG", "BASE_LAYER_NEG", "BARE_BASE_NEG", "PHOTO_STYLE_NEG"):
        if "{{" + neg_token + "}}" in template:
            toks.setdefault(neg_token, "")  # only a piece that carries negatives (barefoot, bareskin) fills it
    # A makeup piece (components.makeup) replaces the default studio face-styling line everywhere,
    # and also feeds scene templates through the optional {{MAKEUP_LINE}}.
    if toks.get("MAKEUP"):
        toks["MAKEUP_LINE"] = "Makeup: " + toks["MAKEUP"].rstrip(".") + "."
        toks["FACE_STYLE"] = toks["MAKEUP_LINE"]
    # Literal, per-card one-off strings that aren't reusable pieces on their own
    # (e.g. this specific composed outfit's display "name" or "aesthetic" line).
    _CARD_META_KEYS = {"artId", "kind", "stage", "heroArt", "component", "components", "customAnchors", "poseSource",
                        "template", "output", "workflowMode", "denoise", "overrides", "notes", "hairFrom", "keyDetails", "figureProfile"}
    # hairFrom: "incoming" makes a complete scene take hair from the incoming image instead of the hero's description.
    if card.get("hairFrom") == "incoming" and "HAIR" in toks:
        toks["HAIR"] = phrases()["hairFromIncoming"]
    for key, val in card.items():
        if key not in _CARD_META_KEYS and isinstance(val, str):
            toks[key.upper()] = val

    apply_custom_replacements(toks, template, card)

    if "{{ALPHA_POSE_NEG}}" in template:
        driven = bool(toks.get("VIEW"))
        footwear = "{{ALPHA_FOOTWEAR_EDIT}}" in template
        background, lighting = bool(toks.get("BACKGROUND")), bool(toks.get("LIGHTING"))
        toks["ALPHA_KEEP_POSE"] = "" if driven else " and pose"
        toks["ALPHA_BODY_KEEP"] = "height and facial identity" if driven else "height, head and pose"
        toks["ALPHA_KEEP_POSE_LIST"] = "" if driven else ", the pose"
        toks["ALPHA_KEEP_POSE_PLAIN"] = "" if driven else ", pose"
        toks["ALPHA_POSE_NEG"] = "" if driven or footwear else "changed pose, "
        if not driven and not background and not lighting:
            toks["ALPHA_KEEP_CONTEXT"] = ", the full-length framing from head to feet, the studio background and the lighting as in the incoming image"
            toks["ALPHA_PRIME_CONTEXT"] = ", full-length framing from head to feet, studio background and lighting exactly as in the incoming Prime"
            toks["ALPHA_REFERENCE"] = "Prime"
        else:
            preserve = []
            if not background:
                preserve.append("studio background")
            if not lighting:
                preserve.append("lighting")
            extras = ", " + " and ".join(preserve) if preserve else ""
            toks["ALPHA_KEEP_CONTEXT"] = extras + " as in the incoming image. Show the complete figure from head to feet"
            toks["ALPHA_PRIME_CONTEXT"] = extras + " exactly as in the incoming image. Show the complete figure from head to feet"
            toks["ALPHA_REFERENCE"] = "image"
        toks["ALPHA_FOOTWEAR_POSE"] = (
            "Show the complete figure from head to feet, adjusting the feet as needed for the selected footwear."
            if driven else "Pose: Preserve the incoming full-figure pose and framing, adjusting the feet\n"
                           "only as needed for the selected footwear."
        )
        toks["ALPHA_FOOTWEAR_BACKGROUND"] = (
            "Use the selected background and lighting." if background and lighting
            else "Use the selected background and preserve the incoming lighting." if background
            else "Preserve the incoming setting and use the selected lighting." if lighting
            else "Preserve the incoming setting and lighting."
        )
        toks["ALPHA_FOOTWEAR_EDIT"] = (
            "Replace the footwear with the selected result and adopt the selected pose."
            if driven else "Replace only the footwear with the selected result."
        )
        toks["ALPHA_FOOTWEAR_END"] = (
            ", while adopting the selected pose" if driven
            else " and pose except for the required foot adjustment"
        )
        if "{{ALPHA_KEEP_LINE}}" in template:
            bare = phrases()["alphaBare"]
            mode = "critical" if toks.get("KEY_BLOCK") else "preserve"
            toks["ALPHA_BARE_PURPOSE"] = bare["purpose"][mode]
            toks["ALPHA_KEEP_LINE"] = bare["keep"][mode].format(
                poseList=toks["ALPHA_KEEP_POSE_LIST"], posePlain=toks["ALPHA_KEEP_POSE_PLAIN"],
                keepContext=toks["ALPHA_KEEP_CONTEXT"], primeContext=toks["ALPHA_PRIME_CONTEXT"],
                reference=toks["ALPHA_REFERENCE"])

    # Pieces can embed hero-level tokens (e.g. {{PRIMARY}}, {{ACCENT_SOFT}}) in their
    # own text -- this is what makes a wardrobe/ piece genuinely reusable across every
    # hero (same piece file, each hero's own colour) instead of duplicated per-hero.
    # Two passes: a piece can embed {{FOOTWEAR}}, whose own text embeds {{PRIMARY}}.
    for _ in range(2):
        for key, val in toks.items():
            for other_key, other_val in toks.items():
                if other_key != key:
                    val = val.replace("{{" + other_key + "}}", other_val)
            toks[key] = val

    if tokens_only:
        return toks

    template = apply_optional_lines(template, toks)
    needed = set(re.findall(r"{{(\w+)}}", template))
    missing = needed - set(toks)
    if missing:
        sys.exit(f"ERROR: template needs tokens with no value: {sorted(missing)}")

    out = template
    for key, val in toks.items():
        out = out.replace("{{" + key + "}}", val)
    out = cleanup(out)
    if sex == "male":
        out = masculine(out)

    # Rare escape hatch: base-set card may still remove a specific negative term
    # that neither the universal template nor the hero's own data accounts for.
    for term in overrides.get("negativeRemove", []):
        out = out.replace(term + ", ", "").replace(", " + term, "")

    # Per-render addition: this specific card/stage bans something extra (e.g. an
    # armor variant that must never show bracers, or a crown-free stance).
    add = overrides.get("negativeAdd", [])
    if add:
        out = out.rstrip()
        if out.endswith("."):
            out = out[:-1] + ", " + ", ".join(add) + ".\n"

    leftover = re.findall(r"{{\w+}}", out)
    if leftover:
        sys.exit(f"ERROR: unresolved tokens remain: {leftover}")

    prompt = source_naming.parse(card_path).prompt_path
    write_prompt(prompt, out, dry_run)
    return prompt


PROMPT_CHANGES = collections.Counter()


def change_summary():
    return ", ".join(f"{PROMPT_CHANGES[k]} {k}" for k in ("created", "updated", "unchanged"))


def write_prompt(prompt, text, dry_run=False, note=""):
    """Write one generated prompt, or with dry_run only report what would change. Returns created/updated/unchanged."""
    dst = ROOT / prompt
    before = dst.read_text(encoding="utf-8") if dst.exists() else None
    change = "created" if before is None else ("unchanged" if before == text else "updated")
    PROMPT_CHANGES[change] += 1
    if dry_run:
        if change != "unchanged":
            print(f"would {change[:-1]} {prompt}{note}")
        return change
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")
    print(f"wrote {prompt}{note}")
    return change


_NOT_POSSESSIVE = r"(?:and|or|to|with|as|in|on|at|from|so|while|by|toward|towards|into|onto|of|for|than|but|then|when|until|if)"
_MASCULINE = [
    (r"\bherself\b", "himself"), (r"\bHerself\b", "Himself"), (r"\bhers\b", "his"), (r"\bShe\b", "He"), (r"\bshe\b", "he"),
    (rf"\bher(?=\s+(?!{_NOT_POSSESSIVE}\b)[A-Za-z-])", "his"), (rf"\bHer(?=\s+(?!{_NOT_POSSESSIVE}\b)[A-Za-z-])", "His"),
    (r"\bher\b", "him"), (r"\bHer\b", "Him"),
]


def masculine(text):
    """Pieces and scene text are mostly written for women (a motion's "her hair", a hairstyle's "she"); a male hero's finished prompt gets he / his / him instead."""
    for pattern, repl in _MASCULINE:
        text = re.sub(pattern, repl, text)
    return text


def cleanup_orphans(expected_outputs, apply=False):
    """Two-phase plan/apply, like `terraform plan`/`apply`: always finds candidate
    orphans -- any .txt sitting in a directory that received at least one output THIS
    run, but which isn't itself one of the outputs just (re)generated (e.g. a stale
    file left behind after a card was renamed). Deliberately scoped to
    the EXACT directories touched (not the whole group) -- a narrow --slug/--stage run
    must never flag a sibling hero's untouched files as orphans just because they
    weren't part of this run. Video prompts share these directories but are
    generated by gen_animation, so they are not art-prompt cleanup candidates.
    Only DELETES when apply=True; otherwise a safe, side-effect-free preview.
    Never touches prompts/_archive/ (not generator-tracked)."""
    dirs_touched = {(ROOT / out).parent for out in expected_outputs}
    found = []
    for d in dirs_touched:
        for txt in d.glob("*.txt"):
            if re.match(r"^[^_]+_Video_", txt.stem, re.IGNORECASE):
                continue
            rel = str(txt.relative_to(ROOT)).replace("\\", "/")
            if rel not in expected_outputs:
                found.append((rel, txt))
    if apply:
        for _, txt in found:
            txt.unlink()
    return [rel for rel, _ in found]


def iter_card_paths(group="*", slug="*", stage="*", family=None):
    """Every card under data/art/_sets/<group>/<slug>/ (the folders below the slug are the pipeline phase and family), narrowed by the
    card's own stage (as written in the card or as its prompt folder, e.g. pose or poses) and by a family folder of its source path."""
    base = ROOT / "data/art/_sets"
    paths = {p for p in base.glob(f"{group}/**/*.json") if not base_sets.is_set_file(p)}
    paths.update(p for p in base_sets.paths(ROOT) if fnmatch.fnmatchcase(p.relative_to(base).parts[0], group))
    missing = base_sets.errors(ROOT)
    if missing:
        sys.exit("ERROR: a hero would lose a table scene; add a covering row to data/art/_settings/scene-recipes.json:\n  "
                 + "\n  ".join(missing))
    paths = sorted(paths)
    if slug != "*":  # the slug folder follows the group, or the group's division folder; a division named like the slug (female, male) is not a hero
        def hero_folder(p):
            parts = p.relative_to(base).parts
            return parts[2] if len(parts) > 2 and parts[1] in art_layout.divisions(parts[0]) else parts[1]
        paths = [p for p in paths if hero_folder(p).casefold() == slug.casefold()
                 or art_layout.pascal(hero_folder(p)).casefold() == slug.casefold()]
    if stage == "*" and not family:
        return paths
    keep = []
    stage_classes = json.loads((ROOT / "data/art/_schema/stages.json").read_text(encoding="utf-8"))["classes"]
    for p in paths:
        card = load_card(p)
        if stage != "*":
            folder = art_layout.stage_folder(card.get("stage", ""))
            if stage in stage_classes:
                if folder not in stage_classes[stage]:
                    continue
            elif stage not in (card.get("stage"), folder):
                continue
        if family and family not in art_layout.parse_dirs(list(source_naming.parse(p).dirs))[1]:
            continue
        keep.append(p)
    return keep


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--group", default="*", help="e.g. drakn-sisters, angel-primes")
    parser.add_argument("--slug", default="*", help="a hero/entity slug within the group")
    parser.add_argument("--stage", default="*", help="e.g. pose, head, hair, motion")
    parser.add_argument("--family", default=None, help="e.g. down, walking, romantic")
    parser.add_argument("--cleanup", action="store_true",
                        help="Regenerate selected prompts, then preview orphan .txt deletion in "
                             "their output directories. Pass --yes to delete; never touches "
                             "prompts/_archive/. Cleanup is skipped if generation fails.")
    parser.add_argument("--yes", action="store_true",
                        help="Combined with --cleanup, actually deletes the orphaned files found. "
                             "Without this, --cleanup only lists them (dry-run).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Render every selected prompt but write nothing; list prompts that would be created or "
                             "updated. Cleanup, if requested, only previews.")
    args = parser.parse_args()

    paths = iter_card_paths(args.group, args.slug, args.stage, args.family)
    if not paths:
        sys.exit("No cards matched the given filters.")

    ok = fail = 0
    expected_outputs = set()
    for p in paths:
        rel = str(p.relative_to(ROOT))
        try:
            out = generate(rel, dry_run=args.dry_run)
            expected_outputs.add(out)
            ok += 1
        except SystemExit as e:
            print(f"FAILED {rel}: {e}")
            fail += 1
    print(f"ok={ok} fail={fail}")
    if args.dry_run:
        print("prompts (dry run): " + change_summary())

    if fail:
        sys.exit(f"ERROR: {fail} prompt generation(s) failed; cleanup was not run.")

    if args.cleanup:
        apply = args.yes and not args.dry_run
        found = cleanup_orphans(expected_outputs, apply=apply)
        if found:
            verb = "removed" if apply else "would remove"
            print(f"cleanup: {verb} {len(found)} orphaned file(s):")
            for r in found:
                print(f"  - {r}")
            if not apply:
                print("cleanup: this was a preview -- re-run with --cleanup --yes to actually delete these.")
        else:
            print("cleanup: no orphaned files found")


if __name__ == "__main__":
    main()
