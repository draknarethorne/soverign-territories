#!/usr/bin/env python3
"""Add first-shot Alpha cards to every female hero that has a Prime card (re-runnable; existing cards are kept).

The Prime (1_Prime) is one way to start from the original photo: a head-to-toe A-pose in her swimsuit. The first-shot variants live in 1_Alpha/2_Bare/
with separate folders so the outputs in ComfyUI never mix:

  bare-base      the bare figure straight from the photo, her own build from the art data (Alpha_2_BareBase; stored in 2_Bare/base). It is the body master: no Bare Figure step after it.
  bare-neutral   a skin-tone base layer with the standard slender figure like the Prime (Alpha_2_BareNeutral; stored in 2_Bare/neutral); Alpha 2 Bare Figure follows and sets her own build.
  bare-preserve  the Alpha 2 Bare preservation variant, retaining the incoming Prime appearance while building the bare result.

  python tools/generators/scaffold_first_shots.py            write the missing cards
  python tools/generators/scaffold_first_shots.py --check    list what would be written
Then generate prompts and repository workflows for the new variants.

What each card wears is not set here: the template's {{BARE_BASE}} and {{BASE_LAYER}} tags take their piece from the slot defaults in gen_prompt.py (SLOT_DEFAULTS), a hero's own
art.defaultBareBase / art.defaultBaseLayer when she has one, and a card's components.<slot> when it sets one, like every other tag.
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import art_layout  # noqa: E402
from template_paths import template_path  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
SETS = ROOT / "data/art/_sets"

# (card suffix, prompt stem, template, figure profile, note, components, name).
KINDS = [
    ("bare-base", "BareBase", "bare-base-human.txt", None,
     "Alpha Bare Base: the first shot as a bare figure, her own build from the art data. It is the body master; no Bare Figure step after it.",
     None, None),
    ("bare-neutral", "BareNeutral", "bare-neutral-human.txt", "standard",
     "Alpha Bare Neutral: a skin-tone base layer on the standard figure; Alpha 2 Bare Figure follows.",
     None, None),
    ("bare-preserve", "Bare_Preserve", "bare-preserve-prime-human.txt", None,
     "A/B comparison variant for Alpha 2 Bare: same Prime input, bare result and individual build as Bare Figure, but omit character-specific positive eye and skin details and preserve the incoming Prime appearance.",
     {"wearing": "data/art/wardrobe/swimwear/base/edit/bare-skin-study-prime-match.json"},
     "Bare edit: preserve Prime face and skin"),
]


def cards():
    """[(slug folder, prime card)] of every female hero's Prime."""
    out = []
    for p in sorted(SETS.rglob("*-alpha-prime.json")):
        prime = json.loads(p.read_text(encoding="utf-8"))
        hero = json.loads((ROOT / prime["heroArt"]).read_text(encoding="utf-8"))
        if "bust" not in hero.get("art", {}).get("physique", {}):
            continue
        out.append((p.parents[2], prime))  # <slug>/1_Alpha/1_Prime/<card>.json
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="list what would be written, write nothing")
    args = ap.parse_args(argv)
    made = kept = 0
    for slug_dir, prime in cards():
        slug = prime["artId"][: -len("-alpha-prime")]
        group, division, hero, _dirs, _file = art_layout.split_output(prime["output"])
        for suffix, stem, template, profile, note, components, name in KINDS:
            art_id = f"{slug}-alpha-{suffix}"
            card = {"artId": art_id, "kind": "base-set", "stage": "alpha", "heroArt": prime["heroArt"], "template": template_path(template),
                    "output": "", "denoise": "~1.0", "notes": note}
            if profile:
                card["figureProfile"] = profile
            if components:
                card["components"] = dict(components)
            if name:
                card["name"] = name
            card["output"] = art_layout.output_for(card, group, hero, f"{hero}_Alpha_2_{stem}", ROOT, division)
            path = slug_dir.joinpath(*art_layout.card_dirs(card, group, ROOT), f"{art_id}.json")
            if path.exists():
                kept += 1
                continue
            made += 1
            print(f"  {'would write' if args.check else 'wrote'}  {path.relative_to(ROOT).as_posix()}")
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"first shots: {made} card(s) {'to write' if args.check else 'written'}, {kept} already there")


if __name__ == "__main__":
    main()
