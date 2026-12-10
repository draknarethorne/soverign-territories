"""Structural tests for shared base sets on a synthetic repository root."""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "generators"))
sys.path.insert(0, str(ROOT / "tools" / "validators"))

import base_sets  # noqa: E402
import source_naming  # noqa: E402
from validate_data import glob_match  # noqa: E402

GROUP = "sovereign-females"


class BaseSetsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        base_sets.clear()
        self.addCleanup(base_sets.clear)
        self.addCleanup(self.tmp.cleanup)
        self.write("data/art/heroes/test/she.json", {"art": {"physique": {"bust": "x"}}})
        self.write("data/art/heroes/test/he.json", {"art": {"physique": {"chest": "x"}}})
        self.write("data/art/_base_sets/sets.json", {"sets": {GROUP: {"bases": ["human"], "heroes": {
            "she": "data/art/heroes/test/she.json", "he": "data/art/heroes/test/he.json"}}}})
        self.write("data/art/_base_sets/human/0_Edit/edit-shared.json", {"from": "human", "pose": "{hero}/pose.png"})
        self.write("data/art/_base_sets/human/0_Edit/edit-sexed.json", {"from": "human"})
        self.write("data/art/_base_sets/female/0_Edit/edit-sexed.json", {"from": "female"})
        self.write("data/art/_base_sets/male/0_Edit/edit-male-only.json", {"from": "male"})

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def card(self, hero, words):
        return f"data/art/_sets/{GROUP}/{hero}/0_Edit/{hero}-{words}.json"

    def test_expansion_names_and_fills_identity(self):
        cards = base_sets.cards(self.root)
        card = cards[self.card("she", "edit-shared")]
        self.assertEqual(card["artId"], "she-edit-shared")
        self.assertEqual(card["heroArt"], "data/art/heroes/test/she.json")
        self.assertEqual(card["pose"], "she/pose.png")

    def test_sex_base_follows_physique_and_overrides_listed_base(self):
        cards = base_sets.cards(self.root)
        self.assertEqual(cards[self.card("she", "edit-sexed")]["from"], "female")
        self.assertEqual(cards[self.card("he", "edit-sexed")]["from"], "human")
        self.assertIn(self.card("he", "edit-male-only"), cards)
        self.assertNotIn(self.card("she", "edit-male-only"), cards)

    def test_hero_file_wins_over_bases(self):
        own = self.card("she", "edit-shared")
        self.write(own, {"artId": "she-edit-shared", "heroArt": "data/art/heroes/test/she.json", "from": "own"})
        self.assertNotIn(own, base_sets.cards(self.root))
        self.assertEqual(base_sets.read(self.root, own)["from"], "own")

    def test_read_returns_independent_copies(self):
        rel = self.card("she", "edit-shared")
        base_sets.read(self.root, rel)["pose"] = "changed"
        self.assertEqual(base_sets.read(self.root, self.root / rel)["pose"], "she/pose.png")

    def test_missing_base_is_reported(self):
        self.write("data/art/_base_sets/sets.json", {"sets": {GROUP: {"bases": ["absent"], "heroes": {
            "she": "data/art/heroes/test/she.json"}}}})
        with self.assertRaises(ValueError):
            base_sets.cards(self.root)

    def test_no_config_expands_nothing(self):
        (self.root / "data/art/_base_sets/sets.json").unlink()
        self.assertEqual(base_sets.cards(self.root), {})

    def test_scan_includes_expanded_sources(self):
        found = source_naming.scan(self.root, kinds=("art",))
        self.assertIn(self.card("she", "edit-shared"), found)
        self.assertIn(self.card("he", "edit-male-only"), found)

    def test_validator_glob_match(self):
        path = self.card("she", "edit-shared")
        self.assertTrue(glob_match(path, "data/art/_sets/**/*.json"))
        self.assertTrue(glob_match(path, "**/0_Edit/**/*.json"))
        self.assertTrue(glob_match("a/b.json", "**/b.json"))
        self.assertFalse(glob_match(path, "data/art/_sets/*.json"))
        self.assertFalse(glob_match(path, "**/1_Alpha/**/*.json"))


if __name__ == "__main__":
    unittest.main()
