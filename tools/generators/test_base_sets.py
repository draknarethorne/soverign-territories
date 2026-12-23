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
        self.write_set({"kind": "set", "bases": ["human"], "heroes": {
            "she": "data/art/heroes/test/she.json", "he": "data/art/heroes/test/he.json"}})
        self.write("data/art/_base_sets/human/0_Edit/edit-shared.json", {"from": "human", "pose": "{hero}/pose.png"})
        self.write("data/art/_base_sets/human/0_Edit/edit-sexed.json", {"from": "human"})
        self.write("data/art/_base_sets/female/0_Edit/edit-sexed.json", {"from": "female"})
        self.write("data/art/_base_sets/male/0_Edit/edit-male-only.json", {"from": "male"})

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def write_set(self, data):
        """The set file, with any "heroes" written as each hero's _hero.json (replacing earlier ones)."""
        data = dict(data)
        for old in (self.root / f"data/art/_sets/{GROUP}").glob(f"**/{base_sets.HERO_FILE}"):
            old.unlink()
        for key, identity in data.pop("heroes", {}).items():
            self.write(f"data/art/_sets/{GROUP}/{key}/{base_sets.HERO_FILE}", {"identity": identity})
        self.write(f"data/art/_sets/{GROUP}/{GROUP}.json", data)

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
        self.write_set({"kind": "set", "bases": ["absent"], "heroes": {"she": "data/art/heroes/test/she.json"}})
        with self.assertRaises(ValueError):
            base_sets.cards(self.root)

    def test_set_file_needs_set_kind(self):
        self.write_set({"bases": ["human"], "heroes": {}})
        with self.assertRaises(ValueError):
            base_sets.config(self.root)

    def test_no_set_file_expands_nothing(self):
        (self.root / f"data/art/_sets/{GROUP}/{GROUP}.json").unlink()
        self.assertEqual(base_sets.cards(self.root), {})

    def test_scan_includes_expanded_sources_and_skips_the_set_file(self):
        found = source_naming.scan(self.root, kinds=("art",))
        self.assertIn(self.card("she", "edit-shared"), found)
        self.assertIn(self.card("he", "edit-male-only"), found)
        self.assertNotIn(f"data/art/_sets/{GROUP}/{GROUP}.json", found)

    def test_only_the_group_named_file_is_a_set_file(self):
        self.assertTrue(base_sets.is_set_file(f"data/art/_sets/{GROUP}/{GROUP}.json"))
        self.assertTrue(base_sets.is_set_file(f"data/art/_sets/{GROUP}/she/_hero.json"))
        self.assertFalse(base_sets.is_set_file(f"data/art/_sets/{GROUP}/she/she.json"))
        self.assertFalse(base_sets.is_set_file(f"data/art/_sets/{GROUP}/other.json"))

    def test_heroes_come_from_hero_files_not_the_set_file(self):
        self.write(f"data/art/_sets/{GROUP}/she/{base_sets.HERO_FILE}",
                   {"identity": "data/art/heroes/test/she.json", "castCategory": "Sisters"})
        self.assertEqual(base_sets.config(self.root)[GROUP]["heroes"],
                         {"he": "data/art/heroes/test/he.json", "she": "data/art/heroes/test/she.json"})
        self.write(f"data/art/_sets/{GROUP}/{GROUP}.json", {"kind": "set", "bases": ["human"], "heroes": {}})
        with self.assertRaisesRegex(ValueError, "_hero.json"):
            base_sets.config(self.root)

    def test_hero_file_needs_identity(self):
        self.write(f"data/art/_sets/{GROUP}/she/{base_sets.HERO_FILE}", {"castCategory": "Sisters"})
        with self.assertRaisesRegex(ValueError, "identity"):
            base_sets.config(self.root)

    def test_extends_merges_components_in_base_order(self):
        self.write("data/art/_base_sets/female/0_Edit/edit-ordered.json",
                   {"denoise": "~0.9", "components": {"a": "1", "b": "2", "c": "3"}})
        own = self.card("she", "edit-ordered")
        self.write(own, {"extends": "data/art/_base_sets/female/0_Edit/edit-ordered.json", "denoise": "~0.8",
                         "components": {"c": None, "a": "changed", "d": "new"}})
        base_sets.clear()
        card = base_sets.read(self.root, own)
        self.assertEqual(list(card["components"].items()), [("a", "changed"), ("b", "2"), ("d", "new")])
        self.assertEqual(card["denoise"], "~0.8")
        self.assertEqual((card["artId"], card["heroArt"]), ("she-edit-ordered", "data/art/heroes/test/she.json"))
        self.assertNotIn("extends", card)

    def test_listed_pieces_take_the_heros_own_first_then_the_shared_fallback(self):
        self.write("data/art/_base_sets/female/1_Alpha/alpha-heels.json", {"components": {
            "footwear": ["{HERO_DIR}/footwear/signature-heels.json", "data/art/wardrobe/stiletto-pumps.json"]}})
        self.write("data/art/wardrobe/stiletto-pumps.json", {})
        self.write("data/art/heroes/test/other.json", {"art": {"physique": {"bust": "x"}}})
        self.write("data/art/heroes/test/she/footwear/signature-heels.json", {})
        self.write_set({"kind": "set", "bases": ["human"], "heroes": {
            "she": "data/art/heroes/test/she.json", "other": "data/art/heroes/test/other.json"}})
        cards = base_sets.cards(self.root)
        piece = lambda hero: cards[f"data/art/_sets/{GROUP}/{hero}/1_Alpha/{hero}-alpha-heels.json"]["components"]["footwear"]
        self.assertEqual(piece("she"), "data/art/heroes/test/she/footwear/signature-heels.json")
        self.assertEqual(piece("other"), "data/art/wardrobe/stiletto-pumps.json")

    def test_listed_pieces_with_none_existing_is_an_error(self):
        self.write("data/art/_base_sets/female/1_Alpha/alpha-heels.json",
                   {"components": {"footwear": ["{HERO_DIR}/footwear/signature-heels.json"]}})
        with self.assertRaises(ValueError):
            base_sets.cards(self.root)

    def test_listed_pieces_ending_in_null_drop_the_slot_when_none_exists(self):
        self.write("data/art/_base_sets/female/1_Alpha/alpha-wings.json", {"components": {
            "pose": "p", "back": ["{HERO_DIR}/wings/{hero}-wings.json", None], "background": "b"}})
        self.write("data/art/heroes/test/other.json", {"art": {"physique": {"bust": "x"}}})
        self.write("data/art/heroes/test/she/wings/she-wings.json", {})
        self.write_set({"kind": "set", "bases": ["human"], "heroes": {
            "she": "data/art/heroes/test/she.json", "other": "data/art/heroes/test/other.json"}})
        cards = base_sets.cards(self.root)
        slots = lambda hero: cards[f"data/art/_sets/{GROUP}/{hero}/1_Alpha/{hero}-alpha-wings.json"]["components"]
        self.assertEqual(list(slots("she").items()),
                         [("pose", "p"), ("back", "data/art/heroes/test/she/wings/she-wings.json"), ("background", "b")])
        self.assertEqual(list(slots("other").items()), [("pose", "p"), ("background", "b")])

    def test_set_layer_recipe_extends_the_sex_base_recipe(self):
        self.write("data/art/_base_sets/female/0_Edit/edit-chained.json",
                   {"name": "{Hero}", "components": {"a": "1", "b": ["{HERO_DIR}/b.json", "data/art/shared-b.json"], "c": "3"}})
        self.write("data/art/shared-b.json", {})
        self.write("data/art/_base_sets/sets/female/0_Edit/edit-chained.json",
                   {"extends": "data/art/_base_sets/female/0_Edit/edit-chained.json",
                    "components": {"a": "{hero}-a", "c": None}})
        self.write_set({"kind": "set", "bases": ["human", "{sex}", "sets/{sex}"], "heroes": {
            "she": "data/art/heroes/test/she.json"}})
        card = base_sets.cards(self.root)[self.card("she", "edit-chained")]
        self.assertEqual(card["name"], "She")
        self.assertEqual(list(card["components"].items()), [("a", "she-a"), ("b", "data/art/shared-b.json")])
        self.assertNotIn("extends", card)

    def test_recipe_extending_a_missing_recipe_is_an_error(self):
        self.write("data/art/_base_sets/female/0_Edit/edit-broken.json",
                   {"extends": "data/art/_base_sets/female/0_Edit/absent.json"})
        with self.assertRaises(ValueError):
            base_sets.cards(self.root)

    def test_set_layer_named_by_sex_follows_the_sex_base(self):
        self.write("data/art/_base_sets/sets/female/0_Edit/edit-sexed.json", {"from": "set female", "name": "{Hero}'s"})
        self.write("data/art/_base_sets/sets/male/0_Edit/edit-set-male.json", {"from": "set male"})
        self.write_set({"kind": "set", "bases": ["human", "{sex}", "sets/{sex}"], "heroes": {
            "she": "data/art/heroes/test/she.json", "he": "data/art/heroes/test/he.json"}})
        cards = base_sets.cards(self.root)
        self.assertEqual(cards[self.card("she", "edit-sexed")], {
            "from": "set female", "name": "She's", "artId": "she-edit-sexed", "heroArt": "data/art/heroes/test/she.json"})
        self.assertEqual(cards[self.card("he", "edit-sexed")]["from"], "human")
        self.assertIn(self.card("he", "edit-male-only"), cards)
        self.assertIn(self.card("he", "edit-set-male"), cards)
        self.assertNotIn(self.card("she", "edit-set-male"), cards)

    def table_fixture(self):
        self.write("data/art/heroes/test/she.json", {"art": {"physique": {"bust": "x"}},
                                                     "profile": {"alignmentRank": 5, "element": "Fire"}})
        self.write("data/art/heroes/test/he.json", {"art": {"physique": {"chest": "x"}}, "profile": {"alignmentRank": 11}})
        self.write("data/art/_settings/materials.json", {"byElement": {"Fire": "dancing flame"}})
        self.write("data/art/_settings/scene-recipes.json", {"duty": [
            {"id": "vigil", "name": "Vigil", "ranks": [1, 3], "wearing": "armor"},
            {"id": "blessing", "name": "Blessing", "ranks": [4, 5], "wearing": "gown", "effects": "{mat} rise"}]})
        self.write("data/art/_base_sets/human/5_Scenes/character/scene-duty.json", {
            "stage": "scene", "name": "{row.name}", "notes": "rank {key}, {element}",
            "tableRecipe": {"section": "duty", "key": "alignmentRank", "output": "scene-{row.id}"},
            "components": {"wearing": {"by": "wearing", "gown": "{HERO_DIR}/{hero}-gown.json"},
                           "headwear": {"by": "wearing", "gown": None, "*": "crown.json"},
                           "effects": "{row.effects}", "background": "{pick}", "realm": "{row.realm}"}})

    def test_table_recipe_becomes_the_scene_its_row_picks(self):
        self.table_fixture()
        self.write_set({"kind": "set", "bases": ["human"], "heroes": {"she": "data/art/heroes/test/she.json"}})
        self.write(f"data/art/_sets/{GROUP}/she/5_Scenes/character/_scene_picks.json",
                   {"blessing": {"background": "hall.json", "holding": "lute.json"}})
        cards = base_sets.cards(self.root)
        card = cards[f"data/art/_sets/{GROUP}/she/5_Scenes/character/she-scene-blessing.json"]
        self.assertEqual(card, {
            "stage": "scene", "name": "Blessing", "notes": "rank 5, fire", "artId": "she-scene-blessing",
            "heroArt": "data/art/heroes/test/she.json",
            "components": {"wearing": "data/art/heroes/test/she/she-gown.json", "effects": "Dancing flame rise",
                           "background": "hall.json", "holding": "lute.json"}})
        self.assertEqual(list(card["components"]), ["wearing", "effects", "background", "holding"])
        self.assertEqual(base_sets.warnings(self.root), [])

    def test_table_recipe_errors_for_an_uncovered_key_and_warns_for_a_missing_or_unused_pick(self):
        self.table_fixture()
        self.write(f"data/art/_sets/{GROUP}/she/5_Scenes/character/_scene_picks.json", {"vigil": {"background": "x.json"}})
        cards = base_sets.cards(self.root)
        self.assertIn(f"data/art/_sets/{GROUP}/she/5_Scenes/character/she-scene-blessing.json", cards)
        self.assertNotIn(f"data/art/_sets/{GROUP}/she/5_Scenes/character/_scene_picks.json", cards)
        self.assertFalse(any("/he/5_Scenes/" in path for path in cards))
        self.assertEqual(len(base_sets.errors(self.root)), 1)
        self.assertIn("alignmentRank 11", base_sets.errors(self.root)[0])
        notes = "\n".join(base_sets.warnings(self.root))
        self.assertIn("no scene-blessing pick for background", notes)
        self.assertIn("vigil is not a table scene she gets here", notes)
        self.assertTrue(base_sets.is_set_file(f"data/art/_sets/{GROUP}/she/5_Scenes/character/_scene_picks.json"))

    def test_table_recipe_cannot_be_extended(self):
        self.table_fixture()
        self.write_set({"kind": "set", "bases": ["human"], "heroes": {"she": "data/art/heroes/test/she.json"}})
        own = self.card("she", "edit-own")
        self.write(own, {"extends": "data/art/_base_sets/human/5_Scenes/character/scene-duty.json"})
        with self.assertRaisesRegex(ValueError, "_scene_picks.json"):
            base_sets.read(self.root, own)

    def test_extends_must_name_a_base_recipe(self):
        own = self.card("she", "edit-bad")
        self.write("data/art/policies/not-a-base.json", {"components": {}})
        self.write(own, {"extends": "data/art/policies/not-a-base.json"})
        with self.assertRaises(ValueError):
            base_sets.read(self.root, own)

    def test_scaffold_writer_skips_cards_a_base_set_supplies(self):
        import scaffold_sister_studio
        from unittest import mock
        with mock.patch.object(scaffold_sister_studio, "ROOT", self.root), \
                mock.patch.object(scaffold_sister_studio.art_layout, "card_dirs", return_value=None):
            wr = scaffold_sister_studio.Writer(self.root / f"data/art/_sets/{GROUP}/she", GROUP, dry_run=True)
            wr.write("0_Edit", "she-edit-shared", {})
            wr.write("0_Edit", "she-edit-unshared", {})
        self.assertEqual((wr.skipped, wr.made), (1, 1))

    def test_validator_glob_match(self):
        path = self.card("she", "edit-shared")
        self.assertTrue(glob_match(path, "data/art/_sets/**/*.json"))
        self.assertTrue(glob_match(path, "**/0_Edit/**/*.json"))
        self.assertTrue(glob_match("a/b.json", "**/b.json"))
        self.assertFalse(glob_match(path, "data/art/_sets/*.json"))
        self.assertFalse(glob_match(path, "**/1_Alpha/**/*.json"))


if __name__ == "__main__":
    unittest.main()
