"""Where an art card lives and where its image ends up: one rule, shared by the generators and the validator.

Every card is filed under the pipeline PHASE its prompt belongs to (phase_path), then a FAMILY; the card file, the prompt and the
ComfyUI output folder all use the same folders:

  data/art/_sets/<group>/[<division>/]<slug>/<phase folders...>/<artId>.json
  prompts/<group>/[<division>/]<Hero>/<phase folders...>/<Hero>_<Stage>_<Name>.txt
  ComfyUI output: <group>/[<division>/]<Hero>/<phase folders...>/<Hero>_<Engine>_<Stage>_<Name>_00001_.png

(1_Alpha, 2_Studies, 3_Layers, 4_Wardrobe, 5_Scenes, 6_Finish, 7_Video; brand and card art keep <stage>/<family>.)
A group listed in data/art/_settings/groups.json (angel-primes) has a division folder (female, male, pets, units ...) between the group and the hero.

The family comes from the card, never from a hand-typed folder, so a new card cannot end up in the wrong place.
Hair and motion cards already carry their own family folders and are left as they are.
"""
import functools
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

THEMES = {p.parent.name for p in (ROOT / "data/art/themes").rglob("theme.json")}
LAYOUT_STAGES = {"edit", "scene", "pose", "head", "clothing", "armor", "showcase", "brand", "card", "alpha", "polish", "final"}
STAGE_FOLDER = {"pose": "poses"}
BRAND_FAMILIES = {"key-art": "key-art", "title": "title", "plate": "plate", "logo": "logo", "icon": "icon", "harmonize": "edit"}
# Sister scenes are grouped into a few broad buckets. A folder only exists to hold closely related cards: a shiny or
# holo edition sits beside its signature card, and one-card groups stay flat in the stage folder.
# The Angel Primes test bed follows the sisters (signature, glamour, story and one folder per theme).
SCENE_GROUPS = {"drakn-sisters", "angel-primes", "sovereign-females", "sovereign-males"}
SCENE_BUCKETS = {
    "signature": ["signature", "lineup"],
    "glamour": ["glamour", "glamour-test", "elegant-casting", "robe"],
    "story": ["the-dawn", "battle", "bond"],
}


def _character_scene_ids():
    """Scenes that come from a hero's own character (alignment, element, class), named in data/art/_settings/scene-recipes.json; they share one folder, 5_Scenes/character/."""
    path = ROOT / "data/art/_settings/scene-recipes.json"
    if not path.exists():
        return []
    recipes = json.loads(path.read_text(encoding="utf-8"))
    return [r["id"] for kind in ("duty", "quiet") for r in recipes.get(kind, [])] + ["domain", "craft"]


SCENE_BUCKETS["character"] = _character_scene_ids()


def _realm_scene_ids():
    """The realm series (a hero's homeland, by role) and her haunt share 5_Scenes/realm/."""
    path = ROOT / "data/art/_settings/scene-recipes.json"
    if not path.exists():
        return []
    recipes = json.loads(path.read_text(encoding="utf-8"))
    return [r["id"] for r in recipes.get("realm", [])] + ([recipes["haunt"]["id"]] if recipes.get("haunt") else [])


SCENE_BUCKETS["realm"] = _realm_scene_ids()


# Real-world photo showcases group by mood; showcases on a studio backdrop group by kind (celestial armor, elemental magic, studio display, editorial).
SHOWCASE_STUDIO = {"armor-stand", "runway-flair"}
SHOWCASE_ELEMENTAL = {"elemental-casting", "elemental-dance", "spell-calling", "mirror-spirit", "ancestral-fire", "earthen-casting",
                      "spirit-dance", "stone-ward", "totem-calling"}
PHOTO_MOODS = {
    "glamour": ["catwalk", "grand-staircase", "rooftop-sunset", "portrait-closeup", "infinity-pool"],
    "romantic": ["bed-sitting", "bed-lying", "window-light", "beach-sunset", "orchard-blossom"],
    "daily": ["beach-walk", "city-street", "bathroom-selfie", "cafe-table", "poolside", "morning-coffee", "downtown-stroll",
              "park-bench", "lakeside-dock"],
    # The generic Female "Model Portfolio" moods.
    "fashion": ["runway-walk", "runway-finale", "red-carpet", "gallery-opening", "street-style"],
    "fitness": ["yoga-flow", "gym-session", "trail-hike"],
    "travel": ["airport-lounge", "ski-lodge", "waterfall", "sailboat", "lavender-field", "villa-balcony", "santorini-terrace",
               "overwater-villa", "desert-dunes"],
    "work": ["news-anchor", "corner-office", "diner-waitress", "parlor-maid", "flight-attendant", "design-atelier"],
    "evening": ["date-night", "wine-bar", "ballroom-gown", "casino-night", "hotel-suite", "cocktail-lounge"],
}


def showcase_family(art_id):
    rest = art_id.split("-showcase-", 1)[1] if "-showcase-" in art_id else art_id
    if rest.startswith("photo-"):
        name = rest[len("photo-"):]
        return next((["photo", mood] for mood, names in PHOTO_MOODS.items() if name in names), ["photo"])
    if rest.startswith("celestial-"):
        return ["celestial"]
    if rest.startswith("editorial-"):
        return ["editorial"]
    if rest.startswith("backstage-"):
        return ["backstage"]
    if rest in SHOWCASE_STUDIO:
        return ["studio"]
    return ["elemental"] if rest in SHOWCASE_ELEMENTAL else []


# Scene ids '<hero>-scene-<prefix>-<name>' file under the prefix's folder in any set (modern/backstage for every hero,
# the rest mostly for the generic Female "Model Portfolio").
SCENE_PREFIX_FAMILIES = ("modern", "backstage", "life", "genre", "world", "nightlife", "work")


def scene_family(art_id, group):
    rest = art_id.split("-scene-", 1)[1] if "-scene-" in art_id else art_id
    prefix = rest.split("-", 1)[0]
    if prefix in SCENE_PREFIX_FAMILIES and "-" in rest:
        return [prefix]
    if group not in SCENE_GROUPS:
        return []
    if rest.removeprefix("staged-") in THEMES:
        return ["themes"]
    if rest.startswith("signature-"):
        return ["signature"]
    if "enchanted-evening" in rest:
        return ["glamour"]
    for bucket, names in SCENE_BUCKETS.items():
        if rest in names:
            return [bucket]
    return []


def brand_family(art_id):
    """Brand art (title, key art, plate, logo, icons) groups by what it is: <slug>-brand-<family>-<name>."""
    rest = art_id.split("-brand-", 1)[1] if "-brand-" in art_id else art_id
    for prefix, fam in BRAND_FAMILIES.items():
        if rest == prefix or rest.startswith(prefix + "-"):
            return [fam]
    return []


def wearing_family(card):
    """Library clothing groups by its family (dresses, gowns, sets) and library armor shares one folder; signature items stay flat."""
    wear = card.get("components", {}).get("wearing", "")
    if wear.startswith("data/art/themes/"):
        return ["themes"]
    parts = wear.split("/")
    if not (wear.startswith("data/art/wardrobe/") and len(parts) >= 6):
        return []
    return ["wardrobe"] if card["stage"] == "armor" else [parts[4]]


def alpha_outfit_family(card, root):
    """Keep general source outfits flat and group explicit outfit studies by family."""
    art_id = card["artId"]
    if "-alpha-outfit-celestial-" in art_id:
        name = art_id.split("-alpha-outfit-celestial-", 1)[1]
        kind = "platefitted" if name == "plate-fitted" or name.startswith("plate-fitted-") else name.split("-", 1)[0]
        return ["outfits", "celestial", kind]
    wear = card.get("components", {}).get("wearing", "")
    if wear.startswith("data/art/wardrobe/"):
        return ["outfits", *wearing_family(card)]
    if wear.startswith("data/art/reference/wardrobe/"):
        tags = set(json.loads((pathlib.Path(root) / wear).read_text(encoding="utf-8")).get("tags", []))
        for tag, folder in (("gown", "gowns"), ("dress", "dresses"), ("two-piece", "sets")):
            if tag in tags:
                return ["outfits", folder]
    return ["outfits"]


# A-pose underlayer tests group by what the piece is (its tags, first match wins).
UNDERLAYER_FAMILIES = [
    ("base", {"base"}),
    ("backless", {"backless"}),
    ("lingerie", {"lingerie", "sleepwear"}),
    ("athletic", {"athletic", "sporty", "dance"}),
    ("one-piece", {"one-piece", "bodysuit", "leotard"}),
    ("bikini", {"bikini", "sarong"}),
    ("swimwear", {"swimwear"}),
]


def underlayer_family(card, root):
    path = card.get("components", {}).get("underlayer", "")
    try:
        tags = set(json.loads((pathlib.Path(root) / path).read_text(encoding="utf-8")).get("tags", []))
    except (OSError, ValueError):
        return []
    return next(([name] for name, wanted in UNDERLAYER_FAMILIES if tags & wanted), [])


def family(card, group, root=None):
    """Folders below the stage for this card, or None when the stage keeps its own layout (hair, motion)."""
    stage, art_id, comps = card["stage"], card["artId"], card.get("components", {})
    if stage not in LAYOUT_STAGES:
        return None
    if stage == "scene":
        return scene_family(art_id, group)
    if stage == "brand":
        return brand_family(art_id)
    if stage == "card":
        return []  # mass card art sits flat in its stage folder
    if stage == "edit":
        ref = comps.get("edit_task", "")
        try:
            tags = set(json.loads((pathlib.Path(root or ROOT) / ref).read_text(encoding="utf-8")).get("tags", []))
        except (OSError, ValueError):
            return []
        return next(([name] for name in ("cleanup", "background", "deluxe", "enhance", "full", "pose") if name in tags), [])
    if stage == "alpha":
        if card.get("poseSource"):
            for suffix in ("-crouch", "-3qr", "-3qg", "-ar", "-a"):
                if art_id.endswith(suffix):
                    art_id = art_id.removesuffix(suffix)
                    break
        for suffix in ("-studio-three-quarter", "-studio-a-pose", "-pose-3q", "-pose-a", "-pose-relaxed"):
            if art_id.endswith(suffix):
                art_id = art_id.removesuffix(suffix)
                break
        # First-shot base variants retain their photo input even under 2_Bare.
        if art_id.endswith(("-alpha-barefoot", "-alpha-heels",
                            "-alpha-barefoot-prime-input-audition", "-alpha-heels-prime-input-audition",
                            "-alpha-barefoot-prime-input", "-alpha-heels-prime-input")):
            return ["footwear", "barefoot" if "-alpha-barefoot" in art_id else "heels"]
        if "-alpha-prime-ordered" in art_id:
            return ["prime", "ordered"]
        if "-alpha-outfit-" in art_id:
            return alpha_outfit_family(card, root or ROOT)
        if art_id.endswith(("-alpha-bare-base", "-alpha-bare-neutral")):
            return ["base", art_id.split("-alpha-", 1)[1]]
        if "-alpha-1b-" in art_id:
            legacy_family = art_id.split("-alpha-1b-", 1)[1]
            return ["base", "bare-neutral" if legacy_family == "neutral-base" else legacy_family]
        if "-alpha-2b-celestial" in art_id:
            return ["outfits", "celestial"]
        if "-alpha-bare-preserve" in art_id:
            return ["bare", "preserve"]
        return ["bare"] if "-alpha-bare-" in art_id else []
    if stage == "pose":
        if "view" in comps:
            return ["views"]
        return underlayer_family(card, root or ROOT) if "underlayer" in comps and not art_id.endswith("-x-pose") else []
    if stage == "showcase":
        return showcase_family(art_id)
    if stage == "head":
        return [] if art_id.endswith(("-head", "-head-denoise-audition")) else ["views"] if "view" in comps else ["closeups"]
    if stage in ("clothing", "armor"):
        return wearing_family(card)
    return []


def stage_folder(stage):
    return STAGE_FOLDER.get(stage, stage)


# The pipeline, in order: a card file, its prompt, a workflow and its ComfyUI output all sit under <Hero>/<phase>/..., so the folders read like the
# process. Motion studies remain point-in-time tests on any selected phase's image.
LAYER_TYPES = {"base", "backless", "lingerie", "athletic", "one-piece", "bikini", "swimwear"}


def phase_path(stage, family):
    """Folders below the hero for a workflow and its output, from the prompt's stage folder and family folders; None for stages outside the hero chain."""
    fam = list(family)
    if stage == "alpha":
        if fam[:1] == ["outfits"]:
            return ["1_Alpha", "4_Outfits", *fam[1:]]
        if fam[:1] == ["base"] and len(fam) > 1:
            first_shot = {"bare-base": "base", "bare-neutral": "neutral"}.get(fam[1], fam[1])
            return ["1_Alpha", "2_Bare", first_shot, *fam[2:]]
        if fam[:1] == ["bare"]:
            if fam[1:] == ["preserve"]:
                return ["1_Alpha", "2_Bare", "preserve"]
            return ["1_Alpha", "2b_Experiments", fam[1]] if len(fam) > 1 else ["1_Alpha", "2_Bare"]
        if fam[:1] == ["footwear"]:
            return ["1_Alpha", "3_Footwear", *fam[1:]]
        if fam[:1] == ["prime"]:
            return ["1_Alpha", "1_Prime", *fam[1:]]
        return ["1_Alpha", "1_Prime"]
    if stage == "edit":
        return ["0_Edit", *fam]
    if stage == "poses":
        if not fam:
            return ["1_Alpha"]
        return ["2_Studies", "body"] if fam == ["views"] else ["3_Layers", *fam]
    if stage in ("head", "hair"):
        return ["2_Studies", stage, *fam]
    if stage in ("clothing", "armor", "showcase"):
        return ["4_Wardrobe", stage, *fam]
    if stage == "scene":
        return ["5_Scenes", *fam]
    if stage in ("polish", "final"):
        return ["6_Finish", stage]
    if stage == "video":
        return ["7_Video", *fam]
    if stage == "motion":
        return ["2_Studies", "motions", *fam]
    return None


def dirs_for(stage_folder_name, fam):
    """Folders below the hero for a prompt stage folder and its family: the pipeline phase path, or <stage>/<family> outside the hero chain."""
    phased = phase_path(stage_folder_name, fam)
    return phased if phased is not None else [stage_folder_name, *fam]


def parse_dirs(dirs):
    """Inverse of dirs_for: (prompt stage folder, family) from the folders below the hero."""
    d = list(dirs)
    if not d:
        return "", []
    p, rest = d[0], d[1:]
    if p == "1_Alpha":
        if not rest:
            return "poses", []
        sub, tail = rest[0], rest[1:]
        if sub == "1_Prime":
            return "alpha", ["prime", *tail] if tail else []
        if sub == "1b_Experiments":
            legacy_tail = ["bare-neutral" if tail[:1] == ["neutral-base"] else tail[0], *tail[1:]] if tail else []
            return "alpha", ["base", *legacy_tail]
        if sub == "2_Bare":
            if tail[:1] == ["base"]:
                return "alpha", ["base", "bare-base", *tail[1:]]
            if tail[:1] == ["neutral"]:
                return "alpha", ["base", "bare-neutral", *tail[1:]]
            return "alpha", ["bare", *tail]
        if sub == "2b_Experiments":
            return "alpha", ["bare", *tail]
        if sub == "3_Footwear":
            return "alpha", ["footwear", *tail]
        if sub == "4_Outfits":
            return "alpha", ["outfits", *tail]
    elif p == "0_Edit":
        return "edit", rest
    elif p == "2_Studies" and rest:
        if rest[0] == "body":
            return "poses", ["views"]
        if rest[0] in ("head", "hair"):
            return rest[0], rest[1:]
        if rest[0] == "motions":
            return "motion", rest[1:]
    elif p == "3_Layers":
        return "poses", rest
    elif p == "4_Wardrobe" and rest:
        return rest[0], rest[1:]
    elif p == "5_Scenes":
        return "scene", rest
    elif p == "6_Finish" and rest:
        return rest[0], rest[1:]
    elif p == "7_Video":
        return "video", rest
    elif p == "Bench" and rest[:1] == ["motion"]:
        return "motion", rest[1:]
    return p, rest


@functools.lru_cache(maxsize=8)
def _division_table(path, mtime_ns):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8")).get("divisions", {})


def divisions(group=None):
    """data/art/_settings/groups.json: the division folders of a group (or {group: [...]} for all); empty for a group without divisions. Cached per file version: it is asked for once per art file."""
    path = ROOT / "data/art/_settings/groups.json"
    try:
        table = _division_table(str(path), path.stat().st_mtime_ns)
    except OSError:
        table = {}
    return table.get(group, []) if group else table


def split_under(parts):
    """(group, division or None, hero, dirs, file) for parts that start at the group: <group>/[<division>/]<Hero>/<dirs...>/<file>."""
    group, rest = parts[0], list(parts[1:])
    division = rest.pop(0) if rest and rest[0] in divisions(group) else None
    return group, division, rest[0], rest[1:-1], rest[-1]


def split_output(path):
    """split_under for a card's output path (prompts/<group>/...)."""
    return split_under(pathlib.PurePosixPath(path).parts[1:])


def output_for(card, group, hero, stem, root=None, division=None):
    return "/".join(["prompts", group, *([division] if division else []), hero, *dirs_for(stage_folder(card["stage"]), family(card, group, root) or []), stem + ".txt"])


def card_dirs(card, group, root=None):
    """Folders below <slug>/ for a card file: the same as its prompt's folders below <Hero>/. Hair and motion cards keep the family their output names."""
    fam = family(card, group, root)
    if fam is None:
        return split_output(card["output"])[3]
    return dirs_for(stage_folder(card["stage"]), fam)


def pascal(kebab):
    """'key-art-poster' -> 'KeyArtPoster': a source file name part as it appears in prompt and workflow names."""
    return "".join(token[:1].upper() + token[1:] for token in kebab.split("-") if token)


def video_card(art_card, suffix=None):
    """Where the video of an art card lives (repo-relative data/animation/_sets path), mirroring the card's own source folder:
    the same <group>/[<division>/]<slug>/, then 7_Video/<its 5_Scenes family> ('poses' for an Alpha pose, the folder for anything else),
    named <slug>-video-<what it animates>[-<suffix>].json. A suffix tells apart several videos of one picture."""
    parts = pathlib.PurePosixPath(art_card).parts
    group, division, slug, dirs, file = split_under(parts[parts.index("_sets") + 1:])
    stage, rest = (dirs[0], dirs[1:]) if dirs else ("", [])
    fam = rest if stage == "5_Scenes" else ["poses"] if stage == "1_Alpha" else [stage] if stage else []
    stem = pathlib.PurePosixPath(file).stem
    tail = stem[len(slug) + 1:] if stem.startswith(slug + "-") else stem
    tail = tail.split("-", 1)[1] if "-" in tail else tail  # drop the art stage word (scene, alpha, brand ...)
    name = f"{slug}-video-{tail}" + (f"-{suffix}" if suffix else "")
    return "/".join(["data/animation/_sets", group, *([division] if division else []), slug, "7_Video", *fam, name + ".json"])
