#!/usr/bin/env python3
"""Preview or add pose variants for existing humanoid Alpha assemblies."""
import argparse
import copy
import json
import pathlib
import re

import art_layout

ROOT = pathlib.Path(__file__).resolve().parents[2]
GROUPS = ("angel-primes", "drakn-sisters", "sovereign-females", "sovereign-males")
CONSTRUCT = {
    "pose-female-human.txt", "pose-male-human.txt",
    "base-bare-human.txt", "base-neutral-human.txt", "alpha-reference-human.txt",
}
PRESERVE = {
    "bare-human.txt", "bare-male-human.txt", "bare-preserve-prime-human.txt",
    "footwear-preserve-reference-human.txt", "celestial-experiment-human.txt",
}
POSES = {
    "a": ("A-pose", "A", "data/art/studio/views/body/standing-a-pose.json"),
    "3qr": ("relaxed three-quarter", "3QR", "data/art/studio/views/body/relaxed-three-quarter.json"),
    "3qg": ("grounded three-quarter", "3QG", "data/art/studio/views/body/three-quarter-studio.json"),
    "crouch": ("crouch", "Crouch", "data/art/studio/views/body/crouched-forward-camera.json"),
}
BAREFOOT_A = "data/art/wardrobe/footwear/barefoot/barefoot-a-pose.json"
BAREFOOT_FLEXIBLE = "data/art/wardrobe/footwear/barefoot/barefoot-flexible.json"
SUFFIXES = ("-pose-a", "-pose-3q", "-pose-relaxed", "-studio-a-pose", "-studio-three-quarter")


def source_cards(root, groups):
    for group in groups:
        for path in sorted((root / "data/art/_sets" / group).rglob("*.json")):
            if "_archive" in path.parts or "1_Alpha" not in path.parts:
                continue
            card = json.loads(path.read_text(encoding="utf-8"))
            if card.get("poseSource"):
                if not (root / card["poseSource"]).is_file():
                    raise FileNotFoundError(f"Pose source does not exist: {card['poseSource']} ({path})")
                continue
            if card.get("stage") == "alpha" and not card["artId"].endswith(SUFFIXES):
                yield group, path, card


def variants_for(card):
    template = pathlib.PurePosixPath(card["template"]).name
    if template in PRESERVE:
        return tuple(POSES)
    if template not in CONSTRUCT:
        raise ValueError(f"Unsupported Alpha template: {card['template']}")
    if "gesture" in card.get("components", {}):
        return ()
    view = card.get("components", {}).get("view", "")
    poses = ("3qr", "3qg", "crouch") if not view or "a-pose" in view else tuple(POSES)
    return tuple(pose for pose in poses if POSES[pose][2] != view)


def variant(root, group, path, source, pose):
    card = copy.deepcopy(source)
    label, suffix, view = POSES[pose]
    base_id = re.sub(r"-audition(?=-|$)", "", card["artId"])
    card["artId"] = base_id + "-" + pose
    output = pathlib.PurePosixPath(card["output"])
    stem = output.stem.replace("_Audition", "")
    stem += "_" + suffix
    card["output"] = str(output.with_name(stem + ".txt"))
    components = card.setdefault("components", {})
    template = pathlib.PurePosixPath(card["template"]).name
    if "custom_view" in components or card.get("customAnchors", {}).get("view"):
        raise ValueError(f"Review custom view before creating a pose variant: {path}")
    components["view"] = view
    if pose == "crouch":
        for slot in ("footwear", "legs_feet"):
            if components.get(slot) == BAREFOOT_A:
                components[slot] = BAREFOOT_FLEXIBLE
    if "edit_name" in card:
        card["edit_name"] = (re.sub(r"\s+audition\b", "", card["edit_name"], flags=re.I) + " - " + label
                             if template in PRESERVE else "Studio " + label)
    if template != "alpha-reference-human.txt":
        components.setdefault("background", "data/art/backgrounds/studio/light-grey-seamless.json")
        components.setdefault("lighting", "data/art/studio/lighting/neutral-frontal.json")
        components.setdefault("camera", "data/art/edits/policies/framing-full-length.json")
        if template in PRESERVE:
            components.setdefault("photo_style", "data/art/studio/photography/beauty-85mm.json")
    notes = (label.capitalize() + " variant of " + path.relative_to(root).as_posix() +
             ". The selected view requests this pose from the incoming image.")
    card.pop("notes", None)
    card = {"artId": card.pop("artId"), "notes": notes,
            "poseSource": path.relative_to(root).as_posix(), **card}
    expected = art_layout.card_dirs(card, group, root)
    source_phase = list(path.parts[path.parts.index("1_Alpha"): -1])
    if expected != source_phase:
        raise ValueError(f"Variant routes to {expected}, not {source_phase}: {path}")
    return path.with_name(card["artId"] + ".json"), card


def plan(root, groups):
    proposed = []
    paths = {}
    outputs = {}
    for group, source_path, source in source_cards(root, groups):
        for pose in variants_for(source):
            target, card = variant(root, group, source_path, source, pose)
            for value, seen in ((target, paths), (card["output"], outputs)):
                if value in seen:
                    raise ValueError(f"Variant collision: {source_path} and {seen[value]} -> {value}")
                seen[value] = source_path
            proposed.append((source_path, target, card))
    for path in (root / "data/art/_sets").rglob("*.json"):
        if "_archive" in path.parts:
            continue
        card = json.loads(path.read_text(encoding="utf-8"))
        output = card.get("output")
        if output in outputs and path != next(item[1] for item in proposed if item[2]["output"] == output):
            raise ValueError(f"Output already belongs to {path}: {output}")
    for _, target, card in proposed:
        if target.exists():
            existing = json.loads(target.read_text(encoding="utf-8"))
            if not existing.get("poseSource"):
                metadata = {"artId", "notes", "output", "edit_name", "poseSource"}
                if ({k: v for k, v in existing.items() if k not in metadata} ==
                        {k: v for k, v in card.items() if k not in metadata}):
                    continue
                raise ValueError(f"Existing assembly conflicts with variant: {target}")
            for key in ("artId", "stage", "heroArt", "template", "output", "poseSource"):
                if existing.get(key) != card.get(key):
                    raise ValueError(f"Existing variant has different {key}: {target}")
            if existing.get("components", {}).get("view") != card["components"]["view"]:
                raise ValueError(f"Existing variant has a different view: {target}")
        elif (root / card["output"]).exists():
            raise ValueError(f"Output already exists without the variant: {card['output']}")
    return proposed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=GROUPS, action="append", help="limit to one or more groups")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="create missing variants, never overwrite")
    mode.add_argument("--check", action="store_true", help="fail if any planned variant is missing")
    args = parser.parse_args(argv)
    planned = plan(ROOT, args.group or GROUPS)
    for _, source, card in source_cards(ROOT, args.group or GROUPS):
        if not variants_for(card):
            print(f"review gesture: {source.relative_to(ROOT)}")
    missing = 0
    for source, target, card in planned:
        exists = target.exists()
        if not exists:
            missing += 1
        mode_name = "kept" if exists else "create" if args.apply else "missing"
        template = pathlib.PurePosixPath(card["template"]).name
        if template in PRESERVE:
            input_hint = "Prime role; select the intended source image"
        elif "3_Footwear" in source.parts:
            input_hint = "Bare role"
        elif "2_Bare" in source.parts and template == "alpha-reference-human.txt":
            input_hint = "Prime role"
        else:
            input_hint = "photo role"
        pose = next(label for key, (label, _, _) in POSES.items() if card["artId"].endswith("-" + key))
        print(f"{mode_name}: {source.relative_to(ROOT)} -> {target.relative_to(ROOT)}"
              f" -> {card['output']} (pose: {pose}; input: {input_hint}, where configured)")
        if args.apply and not exists:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8", newline="\n") as out:
                json.dump(card, out, indent=2, ensure_ascii=False)
                out.write("\n")
    print(f"Alpha pose variants: {len(planned)} planned, {missing} {'created' if args.apply else 'missing'}")
    if args.check and missing:
        raise SystemExit("Alpha pose variants are incomplete.")


if __name__ == "__main__":
    main()
