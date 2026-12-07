#!/usr/bin/env python3
"""Preview or add missing Edit assemblies for the existing character sets."""
import argparse
import copy
import json
import pathlib

import art_layout

ROOT = pathlib.Path(__file__).resolve().parents[2]
GROUPS = ("sovereign-females", "angel-primes", "drakn-sisters")
FAMILIES = ("background", "cleanup", "enhance", "full", "deluxe", "pose")
LADDER = ("", "bust", "basic", "enhance", "plus", "custom")
POSES = ("relaxed-front", "standing-hip-hair-touch",
         "standing-stepping-hands-on-hips", "crouched-forward-camera")
TARGETS = ("background", "edit_task", "result", "wearing")
GENERIC = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit")
OUTFIT = "data/art/reference/wardrobe/existing-outfit.json"
ADAPTED = "data/art/edits/variants/adapted-source-fabric.json"
PLUS = {"female": "data/art/edits/variants/plus-string-same-fabric.json",
        "male": "data/art/edits/variants/plus-trunks-same-fabric.json"}
FACE = "data/art/reference/appearance/preserve-face-shape.json"
SCAFFOLD_NOTE = "Scaffolded Edit recipe; visual acceptance remains open."
DELUXE_OUTFITS = {
    "deluxe-seated-upright": "seated",
    "deluxe-seated-edge": "seated-edge",
    "deluxe-supine-resting": "resting",
    "deluxe-side-resting": "side-resting",
    "deluxe-side-propped": "side-propped",
    "deluxe-relaxed-recline": "reclining",
    "deluxe-resting-propped": "resting-propped",
    "deluxe-relaxed-edge": "relaxed-edge",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def assembly_path(path):
    """Return a slot's audition-suffixed source when only that exists."""
    audition = path.with_name(f"{path.stem}-audition.json")
    return audition if not path.exists() and audition.exists() else path


def policy_path(family, target):
    return pathlib.Path("data/art/policies/custom") / f"edit-custom-{family}-{target.replace('_', '-')}.json"


def policy(family, target):
    return {
        "id": f"edit-custom-{family}-{target.replace('_', '-')}",
        "kind": "custom-policy",
        "name": f"{family.capitalize()} Custom: {target.replace('_', ' ')}",
        "target": target,
        "mode": "append",
        "compatibleStages": ["edit"],
        "description": "",
    }


def character_sources(root, groups):
    for group in groups:
        base = root / "data/art/_sets" / group
        identities = {}
        for path in sorted(base.rglob("*-edit-background.json")):
            if "_archive" in path.parts or path.parent.name != "background":
                continue
            card = load(path)
            identity_path = card["heroArt"]
            if identity_path in identities:
                raise ValueError(f"Multiple Edit anchors for {identity_path}")
            identity = load(root / identity_path)
            physique = identity["art"]["physique"]
            sex = "female" if "bust" in physique else "male"
            field = "bust" if sex == "female" else "chest"
            if not physique.get(field):
                raise ValueError(f"Identity lacks physique.{field}: {identity_path}")
            identities[identity_path] = (group, path, card, sex)
        defined = set()
        for path in (root / "data/art/heroes" / group).rglob("*.json"):
            if "_archive" in path.parts:
                continue
            data = load(path)
            if "palette" in data.get("art", {}) and "physique" in data["art"]:
                defined.add(path.relative_to(root).as_posix())
        if defined != set(identities):
            raise ValueError(f"{group}: identities without Edit anchors: {sorted(defined - set(identities))}; "
                             f"anchors without definitions: {sorted(set(identities) - defined)}")
        yield from identities.values()


def source_card(root, family, anchor, slug):
    if family == "background":
        card = copy.deepcopy(anchor)
        if card["components"].get("wearing") == "data/art/edits/policies/clothing-only-preserve-if-present.json":
            card["components"]["wearing"] = OUTFIT
        return card
    if family == "cleanup":
        return load(root / GENERIC / "cleanup/female-edit-cleanup.json")
    if family in ("enhance", "full"):
        card = load(root / GENERIC / "full/female-edit-full.json")
        if family == "enhance":
            card["components"]["edit_task"] = "data/art/edits/enhance/source-outfit.json"
            card["components"]["wearing"] = ADAPTED
        return card
    if family == "deluxe":
        return load(pathlib.Path(anchor["_path"]).parent.parent / "deluxe" / f"{slug}-edit-deluxe-seated.json")
    return load(assembly_path(root / GENERIC / "pose/female-edit-pose-grounded-three-quarter.json"))


def character_appearance(card, sex, level):
    components = card["components"]
    for slot in ("key_block", "key_after_bust", "bust", "body", "skin_edit",
                 "hair", "eye", "skin", "hair_policy", "eye_detail", "gaze"):
        components.pop(slot, None)
    if level == "bust":
        card["keyDetails"] = ["ownBust" if sex == "female" else "chest"]
        components["hair_policy"] = "data/art/edits/policies/hair-preserve.json"
        components["skin_edit"] = "data/art/reference/appearance/preserve-skin-tone.json"
        components["likeness"] = "data/art/reference/appearance/preserve-features.json"
    else:
        card["keyDetails"] = ["hair", "eyes", "skin"]
        if level == "basic":
            card["keyDetails"].insert(1, "ownBust" if sex == "female" else "chest")
        else:
            components["body"] = "{{FIGURE}}"
        components["likeness"] = FACE


def make_card(root, group, anchor_path, anchor, sex, family, variant):
    slug = anchor["artId"][:-len("-edit-background")]
    source = dict(anchor, _path=str(anchor_path))
    card = source_card(root, family, source, slug)
    card.pop("_path", None)
    card["heroArt"] = anchor["heroArt"]
    suffix = "-" + variant if variant else ""
    card["artId"] = f"{slug}-edit-{family}{suffix}"
    hero = pathlib.PurePosixPath(anchor["output"]).stem.split("_Edit_", 1)[0]
    stem = f"{hero}_Edit_{family.capitalize()}"
    if variant:
        stem += "_" + "_".join(part.capitalize() for part in variant.split("-"))
    output_dir = pathlib.PurePosixPath(anchor["output"]).parent.parent / family
    card["output"] = str(output_dir / (stem + ".txt"))
    card["edit_name"] = family.capitalize() + (" " + variant.replace("-", " ").title() if variant else "")
    card["notes"] = SCAFFOLD_NOTE
    components = card["components"]
    if family in ("pose", "deluxe"):
        if family == "pose" and variant != "custom":
            original = load(assembly_path(root / GENERIC / "pose" / f"female-edit-pose-{variant}.json"))
            components["view"] = original["components"]["view"]
        if family == "pose":
            components["background"] = "data/art/reference/background/preserve-scenery.json"
            components["edit_task"] = "data/art/edits/pose/source-pose.json"
        else:
            components.pop("legs_feet", None)
        components.pop("result_outfit", None)
        components["wearing"] = ADAPTED
        character_appearance(card, sex, "enhance")
    elif variant in ("bust", "basic", "enhance", "plus"):
        character_appearance(card, sex, variant)
        if variant == "plus":
            components["wearing"] = PLUS[sex]
            components.pop("result_outfit", None)
            if family == "full":
                components["edit_task"] = "data/art/edits/full/source-extension-selected-outfit.json"
    if family == "deluxe":
        align_deluxe(card, sex)
    if variant == "custom":
        if family in FAMILIES[:4]:
            components["view"] = "data/art/edits/policies/pose-selected-hands.json"
        for target in TARGETS:
            components["custom_" + target] = policy_path(family, target).as_posix()
    expected = art_layout.card_dirs(card, group, root)
    if expected != ["0_Edit", family]:
        raise ValueError(f"Edit recipe routes to {expected}: {card['artId']}")
    return card


def align_deluxe(card, sex):
    components = card["components"]
    view = pathlib.PurePosixPath(components["view"]).stem
    if view not in DELUXE_OUTFITS:
        raise ValueError(f"Unrecognized Deluxe pose in {card['artId']}: {view}")
    pose = DELUXE_OUTFITS[view]
    character_appearance(card, sex, "enhance")
    components["background"] = "data/art/backgrounds/modern/bedroom-source-informed.json"
    components["lighting"] = "data/art/studio/lighting/source-informed-bedroom.json"
    components["edit_task"] = f"data/art/edits/deluxe/task-{pose}.json"
    components["result"] = f"data/art/edits/deluxe/result-{pose}.json"
    components["wearing"] = f"data/art/edits/deluxe/outfit-{pose}.json"
    components.pop("result_outfit", None)
    if sex == "male":
        components.pop("legs_feet", None)


def aligned_card(card, sex, family, variant):
    original = card
    card = copy.deepcopy(card)
    components = card["components"]
    if variant == "custom" and card.get("notes") != SCAFFOLD_NOTE:
        return card
    if variant == "custom" and family in FAMILIES[:4]:
        components["view"] = "data/art/edits/policies/pose-selected-hands.json"
    if family == "pose":
        character_appearance(card, sex, "enhance")
        components["edit_task"] = "data/art/edits/pose/source-pose.json"
        components["background"] = "data/art/reference/background/preserve-scenery.json"
        components["wearing"] = ADAPTED
        components.pop("result_outfit", None)
    elif family == "deluxe":
        align_deluxe(card, sex)
    elif variant == "pose":
        retained = {slot: components[slot] for slot in ("eye_detail", "gaze") if slot in components}
        character_appearance(card, sex, "enhance")
        components.update(retained)
        if family == "enhance":
            components["edit_task"] = "data/art/edits/enhance/selected-pose-outfit.json"
            components["result"] = "data/art/edits/full/source-result.json"
            components["wearing"] = ADAPTED
            components.pop("result_outfit", None)
    elif variant in ("bust", "basic", "enhance", "plus"):
        character_appearance(card, sex, variant)
        if family == "enhance":
            components["edit_task"] = "data/art/edits/enhance/source-outfit.json"
            components["result"] = "data/art/edits/full/source-result.json"
            components["view"] = "data/art/edits/policies/pose-preserve.json"
            components["background"] = "data/art/reference/background/preserve-scenery.json"
            components["wearing"] = ADAPTED
            components.pop("result_outfit", None)
        if variant == "plus":
            components["wearing"] = PLUS[sex]
            components.pop("result_outfit", None)
            if family == "full":
                components["edit_task"] = "data/art/edits/full/source-extension-selected-outfit.json"
    if components.get("wearing") == "data/art/edits/policies/clothing-only-preserve-if-present.json":
        components["wearing"] = OUTFIT
    note = "Edit alignment supersedes earlier notes about appearance, outfit and setting; visual acceptance remains open."
    if card != original and card.get("notes") != SCAFFOLD_NOTE and note not in card.get("notes", ""):
        card["notes"] = (card.get("notes", "") + " " + note).strip()
    return card


def alignment_plan(root, groups):
    proposed = []
    for group, anchor_path, anchor, sex in character_sources(root, groups):
        slug = anchor["artId"][:-len("-edit-background")]
        base = anchor_path.parent.parent
        for family in FAMILIES:
            for path in sorted((base / family).glob("*.json")):
                prefix = f"{slug}-edit-{family}"
                if path.stem != prefix and not path.stem.startswith(prefix + "-"):
                    continue
                variant = path.stem[len(prefix):].lstrip("-").removesuffix("-audition")
                if family in FAMILIES[:4] and variant not in (*LADDER, "pose") and not (
                        family == "background" and variant == "frame" and sex == "male"):
                    continue
                before = path.read_bytes()
                card = json.loads(before)
                if card.get("artId") != path.stem or card.get("heroArt") != anchor["heroArt"]:
                    raise ValueError(f"Existing assembly conflicts with character: {path}")
                updated = aligned_card(card, sex, family, variant)
                if updated != card:
                    proposed.append((path, before, updated))
    return proposed


def plan(root, groups):
    proposed = []
    outputs = {}
    for path in (root / "data/art/_sets").rglob("*.json"):
        if "_archive" not in path.parts:
            card = load(path)
            output = card.get("output")
            if output:
                if output in outputs:
                    raise ValueError(f"Duplicate existing output: {output}")
                outputs[output] = path
    for group, anchor_path, anchor, sex in character_sources(root, groups):
        slug = anchor["artId"][:-len("-edit-background")]
        base = anchor_path.parent.parent
        variants = [(family, variant) for family in FAMILIES[:4] for variant in LADDER]
        variants += [("deluxe", "custom"), ("pose", "custom")]
        variants += [("pose", pose) for pose in POSES]
        for family, variant in variants:
            target = assembly_path(base / family / f"{slug}-edit-{family}{'-' + variant if variant else ''}.json")
            if target.exists():
                existing = load(target)
                if existing.get("artId") != target.stem or existing.get("heroArt") != anchor["heroArt"]:
                    raise ValueError(f"Existing assembly conflicts with character: {target}")
                continue
            card = make_card(root, group, anchor_path, anchor, sex, family, variant)
            if card["output"] in outputs or (root / card["output"]).exists():
                raise ValueError(f"Output already exists: {card['output']}")
            outputs[card["output"]] = target
            proposed.append((target, card))
    policies = []
    for family in FAMILIES:
        for target in TARGETS:
            path = root / policy_path(family, target)
            if path.exists():
                existing = load(path)
                if (existing.get("kind") != "custom-policy" or existing.get("target") != target
                        or "edit" not in existing.get("compatibleStages", [])
                        or existing.get("mode", "append") not in ("append", "replace")
                        or (existing.get("mode") == "replace" and not existing.get("description", "").strip())):
                    raise ValueError(f"Existing custom policy conflicts with target: {path}")
            else:
                policies.append((path, policy(family, target)))
    return policies, proposed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", action="append", choices=GROUPS)
    parser.add_argument("--summary", action="store_true", help="print counts instead of each proposed path")
    parser.add_argument("--align", action="store_true", help="align existing standard Edit recipes instead of adding missing files")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="create missing files, never overwrite")
    mode.add_argument("--check", action="store_true", help="fail if planned files are missing")
    args = parser.parse_args(argv)
    if args.align:
        changes = alignment_plan(ROOT, args.group or GROUPS)
        for path, before, _ in changes:
            if path.read_bytes() != before:
                raise ValueError(f"Assembly changed since preview: {path}")
        for path, before, card in changes:
            if not args.summary:
                print(f"{'align' if args.apply else 'would align'}: {path.relative_to(ROOT)}")
            if args.apply:
                if path.read_bytes() != before:
                    raise ValueError(f"Assembly changed since preview: {path}")
                path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Edit alignment: {len(changes)} assemblies {'updated' if args.apply else 'pending'}")
        if args.check and changes:
            raise SystemExit("Edit alignment is incomplete; review the preview before applying.")
        return
    policies, cards = plan(ROOT, args.group or GROUPS)
    for path, data in policies + cards:
        if not args.summary:
            print(f"{'create' if args.apply else 'missing'}: {path.relative_to(ROOT)}")
        if args.apply:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="\n") as out:
                json.dump(data, out, indent=2, ensure_ascii=False)
                out.write("\n")
    print(f"Edit scaffold: {len(policies)} policies and {len(cards)} assemblies "
          f"{'created' if args.apply else 'missing'}")
    if args.check and (policies or cards):
        raise SystemExit("Edit scaffold is incomplete; review the preview before applying.")


if __name__ == "__main__":
    main()
