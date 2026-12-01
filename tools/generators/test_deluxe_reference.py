#!/usr/bin/env python3
"""Focused tests for the Deluxe bedroom audition cards."""
import json
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_prompt as gp  # noqa: E402


ROOT = pathlib.Path(__file__).resolve().parents[2]
CARD_DIR = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/deluxe")
VARIANTS = ("seated", "reclining", "side-resting", "resting")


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
        self.assertTrue(all(path.is_file() for path in paths))

        for path in paths:
            card = json.loads(path.read_text(encoding="utf-8"))
            relative = path.relative_to(ROOT).as_posix()
            with self.subTest(card=card["artId"]):
                self.assertEqual(card["artId"], path.stem)
                self.assertEqual(card["stage"], "edit")
                tokens = gp.generate(relative, tokens_only=True)
                template = (ROOT / card["template"]).read_text(encoding="utf-8")
                required = set(re.findall(r"{{(\w+)}}", gp.apply_optional_lines(template, tokens)))
                self.assertEqual(required - tokens.keys(), set())
                self.assertEqual(tokens["DENOISE"], card["denoise"])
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
                labels = ("Pose:", "Background:", "Lighting:", "Camera:",
                          "Edit the incoming image:", "Result:", "Hair:", "Body:",
                          "Likeness:", "Wearing:", "Footwear:")
                positions = [positive.index(label) for label in labels if label in positive]
                self.assertEqual(positions, sorted(positions))
                self.assertNotIn("{{", positive + negative)

    def test_source_inspired_deluxe_auditions_use_high_angle_without_level_conflict(self):
        for variant in ("side-propped", "relaxed-edge", "resting-propped", "seated-edge"):
            path = CARD_DIR / f"female-edit-deluxe-{variant}-audition.json"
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
        roots = (
            ROOT / "data/art/_sets/angel-primes/female",
            ROOT / "data/art/_sets/angel-primes/male",
            ROOT / "data/art/_sets/drakn-sisters",
        )
        variants = ("side-propped", "relaxed-edge", "resting-propped", "seated-edge")
        for root in roots:
            for seed in root.rglob("*-edit-deluxe-seated.json"):
                slug = seed.name.removesuffix("-edit-deluxe-seated.json")
                for variant in variants:
                    path = seed.with_name(f"{slug}-edit-deluxe-{variant}-audition.json")
                    card = json.loads(path.read_text(encoding="utf-8"))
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
                    if "male" in root.parts:
                        self.assertNotIn("Bust:", positive)

    def test_original_named_deluxe_uses_character_frame_and_source_light(self):
        roots = (
            ROOT / "data/art/_sets/angel-primes/female",
            ROOT / "data/art/_sets/angel-primes/male",
            ROOT / "data/art/_sets/drakn-sisters",
        )
        for root in roots:
            for seed in root.rglob("*-edit-deluxe-seated.json"):
                slug = seed.name.removesuffix("-edit-deluxe-seated.json")
                for variant in ("reclining", "resting", "seated", "side-resting"):
                    path = seed.with_name(f"{slug}-edit-deluxe-{variant}.json")
                    card = json.loads(path.read_text(encoding="utf-8"))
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
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as tmp:
            path = pathlib.Path(tmp) / "card.json"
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
