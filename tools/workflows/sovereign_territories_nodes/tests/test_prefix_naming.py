"""The shared naming module (tools/naming/prefix_naming.py): the node derives the subsections the generator writes."""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools" / "naming"))
sys.path.insert(0, str(ROOT / "tools" / "workflows" / "sovereign_territories_nodes"))
import naming  # noqa: E402
from prefix_naming import (  # noqa: E402
    add_output_subsections, engine_words, neighbour_variant, parse_workflow_name,
)

ENGINES = engine_words({"qwen": {"label": "Qwen"}, "qwen21": {"label": "Qwen21"}})


def variant(name, neighbours, directory="d"):
    return neighbour_variant(directory, parse_workflow_name(name, ENGINES), [f"{n}.json" for n in neighbours], ENGINES)


class PrefixNamingTests(unittest.TestCase):
    def test_names_are_read_as_generated_or_short_with_counters_and_copies_ignored(self):
        self.assertEqual(parse_workflow_name("Sarazin_Qwen21_Alpha_1_Prime", ENGINES).logical, "Sarazin_Alpha_1_Prime")
        short = parse_workflow_name("0b_Background_Basic", ENGINES)
        self.assertEqual((short.hero, short.engine, short.logical), ("", "", "0b_Background_Basic"))
        flagged = parse_workflow_name("0b_Background_Qwen21_Basic", ENGINES)
        self.assertEqual((flagged.engine, flagged.logical, flagged.engine_out_of_place), ("Qwen21", "0b_Background_Basic", True))
        self.assertEqual(parse_workflow_name("Angelica_Qwen_Alpha_2_Bare_Crop_00038_", ENGINES).words, ("Alpha", "2", "Bare", "Crop"))
        self.assertIsNone(parse_workflow_name("0b_Background_Basic - Copy", ENGINES))

    def test_short_name_variants_match_the_generator_subsections(self):
        folder = ["0b_Background", "0b_Background_Basic", "0b_Background_Custom_Bare", "0b_Background_Basic - Copy"]
        self.assertEqual(variant("0b_Background", folder), "")
        self.assertEqual(variant("0b_Background_Basic", folder), "Basic")
        self.assertEqual(variant("0b_Background_Custom_Bare", folder), "Custom-Bare")
        self.assertEqual(variant("0b_Background_Basic", []), "")  # alone in its folder
        # A generated folder: the same words the generator's add_output_subsections writes.
        names = ["Drakness_Qwen_Prime", "Drakness_Qwen_Prime_3QG", "Drakness_Qwen_Prime_Variant"]
        items = [{"hero": "Drakness", "stem": n.replace("_Qwen", ""), "dirs": [], "prefix": f"d/{n.replace('_Qwen', '')}"}
                 for n in names]
        expected = {item["stem"]: item["prefix"][2:].rpartition("/")[0] for item in add_output_subsections(items)}
        for name in names:
            self.assertEqual(variant(name, names), expected[name.replace("_Qwen", "")])

    def test_only_neighbours_with_the_same_hero_and_engine_count(self):
        folder = ["Drakness_Qwen_Prime", "Drakness_Qwen21_Prime_Bare", "Sarazin_Qwen_Prime_Bare"]
        self.assertEqual(variant("Drakness_Qwen_Prime", folder), "")
        self.assertEqual(variant("Drakness_Qwen21_Prime_Bare", folder), "")

    def test_a_shared_subsection_is_a_note_not_a_crash(self):
        found = naming.derive_source("_custom/C/0_Edit/x/X_Basic.json", ["X.json", "X_Basic.json", "X_basic.json"])
        self.assertEqual(found.variant, "")
        self.assertIn("would share the render subsection", found.note)

    def test_neighbours_are_listed_only_inside_the_workflows_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workflows"
            (root / "a").mkdir(parents=True)
            (root / "a" / "X.json").write_text("{}", encoding="utf-8")
            (Path(tmp) / "outside.json").write_text("{}", encoding="utf-8")
            with patch.object(naming, "WORKFLOWS_ROOT", root):
                self.assertEqual(naming.neighbour_files("a/X_Basic.json"), ["X.json"])
                self.assertEqual(naming.neighbour_files("../outside.json"), [])
                self.assertEqual(naming.neighbour_files(""), [])
            self.assertEqual(naming.neighbour_files("a/X_Basic.json"), [])  # outside ComfyUI


if __name__ == "__main__":
    unittest.main()
