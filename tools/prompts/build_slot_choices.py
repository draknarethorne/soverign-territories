"""Build st-slot-choices.json, the slot catalogue the ST Adaptations node and the panels read.

Phase 1a publishes Pose, and Lighting (every studio lighting file, data/art/studio/lighting) as the second option
for trying the ST Queue group tiles. Pose: every motion file with a pose (after `extends`): the shared library data/art/motion
grouped by folder, then the studio body views (data/art/studio/views/body, the Pose: line of edit, Alpha and studio
cards), then theme and hero motion folders grouped by owner; and per set the poses its cards reference (`pose` and
body `view`; a table card's {row.pose} counts every row of its scene recipe). Pose text written inline is counted, not
published: it has to move into a motion folder first (tools/art/extract_literals.py --slot pose). Head views are
not poses and are not published.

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
    import base_sets  # tools/generators: the generator's own expansion, so the lists match the generated workflows

    uses: dict[str, Counter] = defaultdict(Counter)
    other: dict[str, Counter] = defaultdict(Counter)
    cards = [(path, base_sets.read(ROOT, path)) for path in sorted(SETS.rglob("*.json"))
             if not base_sets.is_set_file(path)]
    cards += [(ROOT / rel, card) for rel, card in sorted(base_sets.cards(ROOT).items())]
    cards += [(path, _read(path)) for path in sorted(BASE_SETS.rglob("*.json"))]
    for path, card in cards:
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


def lighting_choices() -> list[dict]:
    """Lighting entries: every studio lighting file, its description as the Lighting: line (as the generator writes
    it), in id order, all in one group (studio, the folder's owner)."""
    entries = []
    for path in sorted(LIGHTING.glob("*.json")):
        data = _read(path)
        if not data.get("description"):
            continue
        entries.append({"id": path.stem, "name": data.get("name", path.stem), "group": "studio",
                        "source": _rel(path), "lines": {"lighting": data["description"].strip()}})
    return entries


def build() -> tuple[dict, dict[str, Counter]]:
    registry = Registry.from_file(REGISTRY)
    entries, by_path = pose_choices()
    sets, other = set_poses(by_path)
    choices = {"pose": entries}
    if "lighting" in registry.slots:
        choices["lighting"] = lighting_choices()
    groups = {slot: [{"id": g, "label": group_label(g)} for g in dict.fromkeys(e["group"] for e in items)]
              for slot, items in choices.items()}
    catalogue = {"version": 1, "slots": registry.published(), "groups": groups,
                 "choices": choices, "sets": sets}
    return catalogue, other


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    catalogue, other = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    poses = catalogue["choices"]["pose"]
    lighting = catalogue["choices"].get("lighting", [])
    print(f"{_rel(args.out) if args.out.is_relative_to(ROOT) else args.out}: {len(poses)} poses in "
          f"{len(catalogue['groups']['pose'])} groups, {len(lighting)} lighting choices, {len(catalogue['sets'])} sets")
    for set_name, counts in sorted(other.items()):
        print(f"  {set_name}: " + ", ".join(f"{n} {kind} pose card(s)" for kind, n in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
