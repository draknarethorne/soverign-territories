"""Build st-slot-choices.json, the slot catalogue the ST Adaptations node and the panels read.

Phase 1a publishes Pose only: every motion file with a pose (after `extends`): the shared library data/art/motion
grouped by folder, then theme and hero motion folders grouped by owner; and per set the poses its cards reference (a table
card's {row.pose} counts every row of its scene recipe). Pose text written inline is counted, not published: it has to
move into a motion folder first (tools/art/extract_literals.py --slot pose).

  python tools/prompts/build_slot_choices.py [--out PATH]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slot_registry import Registry, SlotError  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data/art/_settings/prompt-slots.json"
MOTION = ROOT / "data/art/motion"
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
    of its motion folder (themes/eastern/ninja, heroes/drakn-sisters/drakness)."""
    if path.is_relative_to(MOTION):
        return path.parent.relative_to(MOTION).as_posix()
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


def pose_choices() -> tuple[list[dict], dict[str, str]]:
    """Pose entries (shared groups first, then owners; id order within a group) and {motion file path: choice id}."""
    entries, by_path, seen = [], {}, {}
    for path in motion_files():
        data = _resolved(path)
        if not data.get("pose"):
            continue
        cid = path.stem
        if cid in seen:
            raise SlotError(f"pose choice id '{cid}' is not unique ({seen[cid]}, {_rel(path)})")
        seen[cid] = _rel(path)
        group = pose_group(path)
        lines = {key: data[field].strip() for key, field in POSE_FIELDS.items() if data.get(field)}
        entries.append({"id": cid, "name": data.get("name", cid), "group": group, "source": _rel(path), "lines": lines})
        by_path[_rel(path)] = cid
    shared = {pose_group(p) for p in MOTION.rglob("*.json")}
    entries.sort(key=lambda e: (e["group"] not in shared, e["group"], e["id"]))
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
    """The card's pose references; a table card's {row.<field>} stands for that field of every row of its recipe."""
    refs = []
    for ref in (card.get("pose"), (card.get("components") or {}).get("pose")):
        if not (isinstance(ref, str) and ref):
            continue
        section = (card.get("tableRecipe") or {}).get("section")
        if section and ref.startswith("{row.") and ref.endswith("}"):
            refs += [row[ref[5:-1]] for row in _recipe_rows(section) if isinstance(row, dict) and row.get(ref[5:-1])]
        else:
            refs.append(ref)
    return refs


def set_poses(by_path: dict[str, str]) -> tuple[dict[str, dict], dict[str, Counter]]:
    """{set: {"pose": [ids]}} from the cards' pose references, and per set the inline and unknown counts."""
    sets: dict[str, set] = defaultdict(set)
    other: dict[str, Counter] = defaultdict(Counter)
    for path in sorted(SETS.rglob("*.json")) + sorted(BASE_SETS.rglob("*.json")):
        set_name = set_key(path)
        for ref in _pose_refs(_read(path)):
            if ref in by_path:
                sets[set_name].add(by_path[ref])
            elif ref.startswith("data/art/"):
                other[set_name]["unpublished"] += 1
            else:
                other[set_name]["inline"] += 1
    return {s: {"pose": sorted(ids)} for s, ids in sorted(sets.items())}, other


def build() -> tuple[dict, dict[str, Counter]]:
    registry = Registry.from_file(REGISTRY)
    entries, by_path = pose_choices()
    sets, other = set_poses(by_path)
    groups = [{"id": g, "label": group_label(g)} for g in dict.fromkeys(e["group"] for e in entries)]
    catalogue = {"version": 1, "slots": registry.published(), "groups": {"pose": groups},
                 "choices": {"pose": entries}, "sets": sets}
    return catalogue, other


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    catalogue, other = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    poses = catalogue["choices"]["pose"]
    print(f"{_rel(args.out) if args.out.is_relative_to(ROOT) else args.out}: {len(poses)} poses in "
          f"{len(catalogue['groups']['pose'])} groups, {len(catalogue['sets'])} sets")
    for set_name, counts in sorted(other.items()):
        print(f"  {set_name}: " + ", ".join(f"{n} {kind} pose card(s)" for kind, n in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
