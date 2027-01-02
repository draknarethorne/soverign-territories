"""Build st-slot-choices.json, the slot catalogue the ST Adaptations node and the panels read.

Pose: every motion file with a pose (after `extends`): the shared library data/art/motion
grouped by folder, then the studio body views (data/art/studio/views/body, the Pose: line of edit, Alpha and studio
cards), then theme and hero motion folders grouped by owner; and per set the poses its cards reference (`pose` and
body `view`; a table card's {row.pose} counts every row of its scene recipe). Pose text written inline is counted, not
published: it has to move into a motion folder first (tools/art/extract_literals.py --slot pose). Head views are
not poses and are not published.

Wearing and Footwear (1b wearing pilot): every `wearing` and `legs_feet` piece under data/art/wardrobe, grouped by
folder; per set the pieces its effective cards use (docs/design/art-prompt-slots.md, "Wearing slot").

Lighting (the second option for trying the ST Queue group tiles): every studio lighting file (data/art/studio/lighting),
its description as the Lighting: line, as the generator writes it.

  python tools/prompts/build_slot_choices.py [--out PATH]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "generators"))
from slot_registry import Registry, SlotError  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data/art/_settings/prompt-slots.json"
MOTION = ROOT / "data/art/motion"
STUDIO = ROOT / "data/art/studio"
VIEWS = STUDIO / "views/body"
LIGHTING = STUDIO / "lighting"
SETS = ROOT / "data/art/_sets"
BASE_SETS = ROOT / "data/art/_base_sets"
RECIPES = ROOT / "data/art/_settings/scene-recipes.json"
DEFAULT_OUT = ROOT / "tools/prompts/samples/st-slot-choices.json"
# Motion file field -> pose slot line. `body` is the body angle; it becomes the Stance: line (Body: is the physique).
POSE_FIELDS = {"stance": "body", "head": "head", "pose": "pose"}


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _resolved(path: Path, seen: tuple = ()) -> dict:
    data = _read(path)
    base = data.get("extends")
    if not base:
        return data
    if path in seen:
        raise SlotError(f"{path}: extends loop")
    return {**_resolved(ROOT / base, seen + (path,)), **{k: v for k, v in data.items() if k != "extends"}}


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def pose_group(path: Path) -> str:
    """The panel group of a motion file: its folder in the shared library (standing, walking, ...), else the owner
    of its motion folder (themes/eastern/ninja, heroes/drakn-sisters/drakness); a studio view: views/body."""
    if path.is_relative_to(MOTION):
        return path.parent.relative_to(MOTION).as_posix()
    if path.is_relative_to(STUDIO):
        return path.parent.relative_to(STUDIO).as_posix()
    rel = path.relative_to(ROOT / "data/art").as_posix()
    return rel.split("/motion/")[0]


def group_label(group: str) -> str:
    """The picker label of a pose group: its folders title-cased and joined with ' ? ', without the heroes/ or
    themes/ kind (scene/story -> Scene › Story, heroes/drakn-sisters/draknara -> Drakn Sisters › Draknara)."""
    parts = group.split("/")
    if parts[0] in ("heroes", "themes") and len(parts) > 1:
        parts = parts[1:]
    return " \u203a ".join(part.replace("-", " ").replace("_", " ").title() for part in parts)


def motion_files() -> list[Path]:
    """The shared library first, then theme and hero motion folders (sets never own motion files)."""
    shared = sorted(MOTION.rglob("*.json"))
    owned = sorted(p for p in (ROOT / "data/art").glob("**/motion/**/*.json")
                   if not p.is_relative_to(MOTION) and "_sets" not in p.relative_to(ROOT / "data/art").parts[0])
    return shared + owned


def _pose_lines(path: Path, data: dict) -> dict[str, str]:
    """A motion file's pose lines; a studio view is one Pose: line (its description)."""
    if path.is_relative_to(VIEWS):
        return {"pose": data["description"].strip()} if data.get("description") else {}
    if not data.get("pose"):
        return {}
    return {key: data[field].strip() for key, field in POSE_FIELDS.items() if data.get(field)}


def pose_choices() -> tuple[list[dict], dict[str, str]]:
    """Pose entries (shared motion groups, then studio views, then owners; id order within a group) and
    {pose file path: choice id}."""
    entries, by_path, seen = [], {}, {}
    for path in motion_files() + sorted(VIEWS.glob("*.json")):
        data = _resolved(path)
        lines = _pose_lines(path, data)
        if not lines:
            continue
        cid = path.stem
        if cid in seen:
            raise SlotError(f"pose choice id '{cid}' is not unique ({seen[cid]}, {_rel(path)})")
        seen[cid] = _rel(path)
        group = pose_group(path)
        entry = {"id": cid, "name": data.get("name", cid), "group": group, "source": _rel(path), "lines": lines}
        if path.is_relative_to(VIEWS) and data.get("negatives"):
            entry["negatives"] = list(data["negatives"])  # the view's negative line, swapped by ST Adaptations
        entries.append(entry)
        by_path[_rel(path)] = cid
    shared = {pose_group(p) for p in MOTION.rglob("*.json")}
    views = pose_group(VIEWS / "x.json")
    entries.sort(key=lambda e: (0 if e["group"] in shared else 1 if e["group"] == views else 2, e["group"], e["id"]))
    return entries, by_path


def set_key(path: Path) -> str:
    """The set a card belongs to, as the generator stamps it on a workflow: the first folder under _sets, or
    _base_sets/<first folder> for a base set (provisional, agreed with the nodes' `set` stamp)."""
    if path.is_relative_to(BASE_SETS):
        return "_base_sets/" + path.relative_to(BASE_SETS).parts[0]
    return path.relative_to(SETS).parts[0]


def _recipe_rows(section: str) -> list[dict]:
    rows = _read(RECIPES).get(section, [])
    return rows if isinstance(rows, list) else [rows] if "id" in rows else list(rows.values())


def _pose_refs(card: dict) -> list[str]:
    """The card's pose references (`pose`, and a `view` that is a body view); a table card's {row.<field>} stands for
    that field of every row of its recipe."""
    refs = []
    components = card.get("components") or {}
    views = [v for v in (card.get("view"), components.get("view"))
             if isinstance(v, str) and v.startswith(_rel(VIEWS) + "/")]
    for ref in (card.get("pose"), components.get("pose"), *views):
        if not (isinstance(ref, str) and ref):
            continue
        section = (card.get("tableRecipe") or {}).get("section")
        if section and ref.startswith("{row.") and ref.endswith("}"):
            refs += [row[ref[5:-1]] for row in _recipe_rows(section) if isinstance(row, dict) and row.get(ref[5:-1])]
        else:
            refs.append(ref)
    return refs


def set_pose_uses(by_path: dict[str, str]) -> tuple[dict[str, Counter], dict[str, Counter]]:
    """{set: Counter(choice id: cards using it)} and per set the inline and unknown counts. A set counts its effective
    cards, as the generator builds them: its own cards (resolved through `extends`) and the base-set cards each hero
    gets (base_sets.cards); a base set counts its own recipes."""
    uses: dict[str, Counter] = defaultdict(Counter)
    other: dict[str, Counter] = defaultdict(Counter)
    for path, card in _effective_cards():
        set_name = set_key(path)
        for ref in _pose_refs(card):
            if ref in by_path:
                uses[set_name][by_path[ref]] += 1
            elif ref.startswith("data/art/"):
                other[set_name]["unpublished"] += 1
            else:
                other[set_name]["inline"] += 1
    return uses, other


def set_poses(by_path: dict[str, str]) -> tuple[dict[str, dict], dict[str, Counter]]:
    """{set: {"pose": [ids]}} from the sets' effective cards (set_pose_uses), and per set the inline and unknown counts."""
    uses, other = set_pose_uses(by_path)
    return {s: {"pose": sorted(ids)} for s, ids in sorted(uses.items())}, other


# Wardrobe slots (1b wearing pilot): Wearing is every `wearing` piece in the library, Footwear every `legs_feet` piece
# (the template's Footwear: line); both grouped by their wardrobe folder. A card's `footwear` component fills the
# {{FOOTWEAR}} some wearing pieces end with, so it counts as a footwear use as well.
WARDROBE_SLOTS = {"wearing": ("wearing",), "footwear": ("legs_feet", "footwear")}
WARDROBE_KINDS = {"wearing": "wearing", "footwear": "legs_feet"}
NESTED = ("footwear", "sheen")  # tokens inside wearing pieces, expanded from the outfit cards that use the piece


def _generator():
    import gen_prompt  # tools/generators: the generator's own piece resolution, so the text matches its prompts

    return gen_prompt


def _piece_tokens(slot: str, ref: str) -> dict[str, str]:
    """{SLOT: text, SLOT_NEG: negatives} of one piece as the generator resolves it for components.<slot>."""
    return _generator().resolve_components_tokens({"components": {slot: ref}})


def _effective_cards() -> list[tuple[Path, dict]]:
    """Every card the generator builds, with the set it belongs to: set cards (through `extends`), the base-set cards
    each hero gets (base_sets.cards), then the base sets' own recipes."""
    import base_sets  # tools/generators: the generator's own expansion, so the lists match the generated workflows

    cards = [(path, base_sets.read(ROOT, path)) for path in sorted(SETS.rglob("*.json"))
             if not base_sets.is_set_file(path)]
    cards += [(ROOT / rel, card) for rel, card in sorted(base_sets.cards(ROOT).items())]
    cards += [(path, _read(path)) for path in sorted(BASE_SETS.rglob("*.json"))]
    return cards


def _defaults_by_wearing(cards: list[tuple[Path, dict]]) -> dict[str, dict[str, Counter]]:
    """{wearing piece: {footwear|sheen|legs_feet: Counter(piece)}} over the cards that wear it."""
    out: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
    for _, card in cards:
        components = card.get("components") or {}
        wearing = components.get("wearing")
        if not isinstance(wearing, str):
            continue
        for slot in (*NESTED, "legs_feet"):
            if isinstance(components.get(slot), str):
                out[wearing][slot][components[slot]] += 1
    return out


def _most_common(counts: Counter | None) -> str:
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if counts else ""


def wardrobe_choices(cards: list[tuple[Path, dict]]) -> tuple[dict[str, list[dict]], dict[str, dict[str, str]], Counter]:
    """({slot: entries}, {slot: {piece path: choice id}}, counts of unexpanded nested tokens). A wearing entry names the
    footwear its outfits use most as defaults.footwear (Footwear left on Use current follows it); colour tokens
    ({{PRIMARY}}, {{METAL}}, ...) stay, filled per hero when the workflow is adapted."""
    import re

    wardrobe = ROOT / "data/art/wardrobe"
    entries: dict[str, list[dict]] = {}
    by_path: dict[str, dict[str, str]] = {}
    for slot, kind in WARDROBE_KINDS.items():
        entries[slot], by_path[slot], seen = [], {}, {}
        pieces = [(p, _resolved(p)) for p in sorted(wardrobe.rglob("*.json"))]
        pieces = [(p, d) for p, d in pieces if d.get("kind") == kind]
        stems = Counter(p.stem for p, _ in pieces)
        for path, data in pieces:
            # A name two folders share is qualified by its folder, as the base set names its outfit folders
            # (swimwear/athletic and clothing/sets leggings-and-crop-top -> athletic-..., sets-...).
            cid = path.stem if stems[path.stem] == 1 else f"{path.parent.name}-{path.stem}"
            if cid in seen:
                raise SlotError(f"{slot} choice id '{cid}' is not unique ({seen[cid]}, {_rel(path)})")
            seen[cid] = _rel(path)
            toks = _piece_tokens(slot, _rel(path))
            entry = {"id": cid, "name": data.get("name", cid), "group": path.parent.relative_to(wardrobe).as_posix(),
                     "source": _rel(path), "lines": {slot: toks[slot.upper()].strip()}}
            if toks.get(slot.upper() + "_NEG"):
                entry["negatives"] = [t.strip() for t in toks[slot.upper() + "_NEG"].split(",") if t.strip()]
            entries[slot].append(entry)
            by_path[slot][_rel(path)] = cid
    defaults = _defaults_by_wearing(cards)
    unexpanded: Counter = Counter()
    for entry in entries["wearing"]:
        uses = defaults.get(entry["source"], {})
        text = entry["lines"]["wearing"]
        for token in NESTED:
            piece = _most_common(uses.get(token))
            if "{{" + token.upper() + "}}" in text and piece:
                text = text.replace("{{" + token.upper() + "}}", _piece_tokens(token, piece)[token.upper()].strip())
        unexpanded.update(t for t in re.findall(r"{{(\w+)}}", text) if t.lower() in NESTED)
        entry["lines"]["wearing"] = text
        footwear = by_path["footwear"].get(_most_common(uses.get("legs_feet")))
        if footwear:
            entry["defaults"] = {"footwear": footwear}
    return entries, by_path, unexpanded


def set_wardrobe(cards: list[tuple[Path, dict]], by_path: dict[str, dict[str, str]]) -> dict[str, dict[str, list]]:
    """{set: {"wearing": [ids], "footwear": [ids]}}: the wardrobe pieces each set's effective cards use."""
    uses: dict[str, dict[str, set]] = defaultdict(lambda: defaultdict(set))
    for path, card in cards:
        components = card.get("components") or {}
        for slot, fields in WARDROBE_SLOTS.items():
            for field in fields:
                cid = by_path[slot].get(components.get(field)) if isinstance(components.get(field), str) else None
                if cid:
                    uses[set_key(path)][slot].add(cid)
    return {s: {slot: sorted(ids) for slot, ids in sorted(slots.items())} for s, slots in uses.items()}


def lighting_choices() -> list[dict]:
    """Lighting entries: every studio lighting file, its description as the Lighting: line, in id order, all in one
    group (studio, the folder's owner)."""
    entries = []
    for path in sorted(LIGHTING.glob("*.json")):
        data = _read(path)
        if data.get("description"):
            entries.append({"id": path.stem, "name": data.get("name", path.stem), "group": "studio",
                            "source": _rel(path), "lines": {"lighting": data["description"].strip()}})
    return entries


def _groups(entries: list[dict], label=group_label) -> list[dict]:
    return [{"id": g, "label": label(g)} for g in dict.fromkeys(e["group"] for e in entries)]


def build() -> tuple[dict, dict[str, Counter]]:
    registry = Registry.from_file(REGISTRY)
    entries, by_path = pose_choices()
    sets, other = set_poses(by_path)
    cards = _effective_cards()
    wardrobe, wardrobe_paths, unexpanded = wardrobe_choices(cards)
    for set_name, slots in set_wardrobe(cards, wardrobe_paths).items():
        sets.setdefault(set_name, {}).update(slots)
    if unexpanded:
        other["(library)"].update({f"wearing choices with {{{{{t}}}}} unexpanded": n for t, n in unexpanded.items()})
    choices = {"pose": entries, **wardrobe}
    if "lighting" in registry.slots:
        choices["lighting"] = lighting_choices()
    catalogue = {"version": 1, "slots": registry.published(),
                 "groups": {s: _groups(e) for s, e in choices.items()},
                 "choices": choices, "sets": dict(sorted(sets.items()))}
    return catalogue, other


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    catalogue, other = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    counts = ", ".join(f"{len(entries)} {slot} choices in {len(catalogue['groups'][slot])} groups"
                       for slot, entries in catalogue["choices"].items())
    print(f"{_rel(args.out) if args.out.is_relative_to(ROOT) else args.out}: {counts}; {len(catalogue['sets'])} sets")
    for set_name, kinds in sorted(other.items()):
        print(f"  {set_name}: " + ", ".join(f"{n} {kind}" + ("" if "choices" in kind else " pose card(s)")
                                            for kind, n in sorted(kinds.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
