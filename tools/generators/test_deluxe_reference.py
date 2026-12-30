#!/usr/bin/env python3
"""Focused tests for the Deluxe bedroom variant cards."""
import json
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import base_sets  # noqa: E402
import gen_prompt as gp  # noqa: E402


ROOT = pathlib.Path(__file__).resolve().parents[2]
CARD_DIR = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/deluxe")
VARIANTS = ("seated", "reclining", "side-resting", "resting")
NAMED_ROOTS = (
    "data/art/_sets/angel-primes/female",
    "data/art/_sets/angel-primes/male",
    "data/art/_sets/drakn-sisters",
)


def source_exists(relative):
    """A hero source card exists as a file or as a base-set recipe composed at that path."""
    relative = pathlib.PurePosixPath(relative).as_posix()
    return (ROOT / relative).is_file() or relative in base_sets.cards(ROOT)


def named_deluxe_seeds(root):
    """(slug, seed path) for every named hero under root with a Deluxe seated card, on disk or composed."""
    composed = (ROOT / rel for rel in base_sets.cards(ROOT) if rel.startswith(root + "/"))
    seeds = {*(ROOT / root).rglob("*-edit-deluxe-seated.json"), *composed}
    return sorted(
        (seed.name.removesuffix("-edit-deluxe-seated.json"), seed)
        for seed in seeds if seed.name.endswith("-edit-deluxe-seated.json")
    )


class DeluxeReferenceTests(unittest.TestCase):
    def assert_selected_tokens_rendered(self, positive, tokens, names):
        for name in names:
            with self.subTest(token=name):
                value = tokens[name].strip().rstrip(".")
                self.assertTrue(value)
                self.assertIn(value.lower(), positive.lower())

    def assert_optional_clothing_rendered(self, positive, tokens):
        for name, label in (("WEARING", "Wearing:"), ("LEGS_FEET", "Footwear:")):
            if tokens.get(name):
                self.assertIn(label, positive)
                self.assert_selected_tokens_rendered(positive, tokens, (name,))
            else:
                self.assertNotIn(label, positive)

    def test_original_neutral_bedroom_cards_use_shared_edit_controls(self):
        paths = [ROOT / CARD_DIR / f"female-edit-deluxe-{name}.json" for name in VARIANTS]
        self.assertTrue(all(source_exists(path.relative_to(ROOT)) for path in paths))

        for path in paths:
            relative = path.relative_to(ROOT).as_posix()
            card = gp.load_card(relative)
            with self.subTest(card=card["artId"]):
                self.assertEqual(card["artId"], path.stem)
                self.assertEqual(card["stage"], "edit")
                tokens = gp.generate(relative, tokens_only=True)
                template = (ROOT / card["template"]).read_text(encoding="utf-8")
                required = set(re.findall(r"{{(\w+)}}", gp.apply_optional_lines(template, tokens)))
                self.assertEqual(required - tokens.keys(), set())
                self.assertEqual(tokens["DENOISE"], card.get("denoise", gp.DENOISE_LINE.search(template).group(1)))
                self.assertTrue(tokens["VIEW"])

                with mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(relative)
                prompt = write.call_args.args[1]
                positive, negative = prompt.split("negative prompt:", 1)
                sections = ("VIEW", "BACKGROUND", "LIGHTING", "CAMERA",
                            "EDIT_TASK", "RESULT", "BUST", "BODY", "LIKENESS", "HAIR_POLICY")
                self.assert_selected_tokens_rendered(
                    positive, tokens, (name for name in sections if name in required)
                )
                self.assert_optional_clothing_rendered(positive, tokens)
                for label in ("Pose:", "Background:", "Lighting:", "Camera:",
                              "Edit the incoming image:", "Result:", "Likeness:"):
                    self.assertIn(label, positive)
                self.assertNotIn("{{", positive + negative)

    def test_source_inspired_deluxe_variants_use_high_angle_without_level_conflict(self):
        for variant in ("side-propped", "relaxed-edge", "resting-propped", "seated-edge"):
            path = CARD_DIR / f"female-edit-deluxe-{variant}.json"
            with self.subTest(variant=variant), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                tokens = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assert_selected_tokens_rendered(positive, tokens, ("VIEW", "CAMERA", "LIGHTING"))
            self.assert_optional_clothing_rendered(positive, tokens)
            self.assertNotIn("{{", positive + negative)

    def test_named_source_inspired_deluxe_uses_each_character_frame(self):
        variants = ("side-propped", "relaxed-edge", "resting-propped", "seated-edge")
        for root in NAMED_ROOTS:
            seeds = named_deluxe_seeds(root)
            self.assertTrue(seeds, root)
            for slug, seed in seeds:
                for variant in variants:
                    path = seed.with_name(f"{slug}-edit-deluxe-{variant}.json")
                    card = gp.load_card(path.relative_to(ROOT))
                    identity = gp.load_identity(card["heroArt"])
                    figure = gp.tokens_for(identity, ["hair", "eyes", "skin"])["FIGURE"]
                    with self.subTest(card=card["artId"]), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        tokens = gp.generate(path.relative_to(ROOT), tokens_only=True)
                        gp.generate(path.relative_to(ROOT))
                    positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                    self.assertEqual(tokens["BODY"], figure)
                    self.assert_selected_tokens_rendered(positive, tokens, ("BODY",))
                    self.assert_selected_tokens_rendered(positive, tokens, ("VIEW", "CAMERA", "LIGHTING"))
                    self.assert_optional_clothing_rendered(positive, tokens)
                    self.assertNotIn("{{", positive + negative)
                    if root.endswith("/male"):
                        self.assertNotIn("Bust:", positive)

    def test_original_named_deluxe_uses_character_frame_and_source_light(self):
        for root in NAMED_ROOTS:
            seeds = named_deluxe_seeds(root)
            self.assertTrue(seeds, root)
            for slug, seed in seeds:
                for variant in ("reclining", "resting", "seated", "side-resting"):
                    path = seed.with_name(f"{slug}-edit-deluxe-{variant}.json")
                    card = gp.load_card(path.relative_to(ROOT))
                    figure = gp.tokens_for(gp.load_identity(card["heroArt"]), ["hair", "eyes", "skin"])["FIGURE"]
                    with self.subTest(card=card["artId"]), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        tokens = gp.generate(path.relative_to(ROOT), tokens_only=True)
                        gp.generate(path.relative_to(ROOT))
                    positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                    self.assertEqual(tokens["BODY"], figure)
                    self.assert_selected_tokens_rendered(positive, tokens, ("BODY",))
                    self.assert_selected_tokens_rendered(positive, tokens, ("LIGHTING",))
                    self.assert_optional_clothing_rendered(positive, tokens)
                    self.assertNotIn("{{", positive + negative)

    def test_deluxe_can_explicitly_select_a_wearing_piece(self):
        source = ROOT / CARD_DIR / "female-edit-deluxe-seated.json"
        card = gp.load_card(source.relative_to(ROOT))
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as tmp:
            path = pathlib.Path(tmp) / CARD_DIR / source.name
            path.parent.mkdir(parents=True)
            piece = pathlib.Path(tmp) / "wearing.json"
            piece.write_text(json.dumps({
                "id": "test-wearing", "kind": "wardrobe", "name": "Test clothing",
                "compatibleStages": ["edit"], "description": "A selected clothing marker.",
            }), encoding="utf-8")
            card["components"]["wearing"] = str(piece)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, _ = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("Wearing: A selected clothing marker", positive)


if __name__ == "__main__":
    unittest.main(verbosity=1)
