"""ST Adaptations (adaptations.py): pass-through, a Pose swap, the override, engine rendering and the variant."""

from pathlib import Path
import json
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from adaptations import USE_CURRENT, adapt, engine_rule, option_values, scene_of  # noqa: E402
from slot_registry import SlotError  # noqa: E402
from slot_negatives import swap_negative  # noqa: E402

CATALOGUE = {
    "slots": {"pose": {"label": "Pose", "primary": "pose", "lines": [
        {"key": "stance", "keyword": "Stance"}, {"key": "head", "keyword": "Head"}, {"key": "pose", "keyword": "Pose"}]}},
    "choices": {"pose": [
        {"id": "slow-walk", "name": "Slow walk", "group": "Walking",
         "lines": {"stance": "mid-stride.", "head": "level", "pose": "arms swinging."}},
        {"id": "hand-on-hip", "name": "Hand on hip", "group": "Standing", "lines": {"pose": "one hand on her hip."}}]},
    "sets": {"sovereign-females": {"pose": ["hand-on-hip"]}},
}
TEXT = ("Maintain strict fidelity to the incoming image.\n\n"
        "Environment: a moonlit garden.\n"
        "Stance: standing.\nHead: tilted.\nPose: arms folded.\nGaze: soft.\n")
FX = "Keep the lighting soft."
ENGINES = {"engineWords": ["Qwen", "FireRed", "Qwen21"],
           "compose": {"firered": {"label": "FireRed", "envFirst": ["Garden"], "fx": FX}}}
SOURCE = "Sovereign/0_Edit/Ava/Ava_Scene_Garden.json"


class AdaptTests(unittest.TestCase):
    def test_off_is_exact_pass_through_even_with_picks_and_override(self):
        out, variant, note = adapt(TEXT, False, {"pose": "slow-walk"}, "Pose: x", CATALOGUE)
        self.assertEqual((out, variant), (TEXT, ""))
        self.assertIn("off", note)

    def test_on_with_nothing_chosen_needs_no_catalogue(self):
        self.assertEqual(adapt(TEXT, True, {"pose": USE_CURRENT}, "", None)[:2], (TEXT, ""))

    def test_pose_swap_replaces_its_lines_and_gives_the_variant(self):
        out, variant, note = adapt(TEXT, True, {"pose": "slow-walk"}, "", CATALOGUE)
        self.assertIn("Stance: mid-stride.\nHead: level\nPose: arms swinging.\nGaze: soft.\n", out)
        self.assertEqual(variant, "slow-walk")
        self.assertIn("Pose: Slow walk", note)

    def test_unknown_choice_and_missing_catalogue_are_named_errors(self):
        with self.assertRaisesRegex(SlotError, "gone"):
            adapt(TEXT, True, {"pose": "gone"}, "", CATALOGUE)
        with self.assertRaisesRegex(SlotError, "comfy-nodes"):
            adapt(TEXT, True, {"pose": "slow-walk"}, "", None)

    def test_override_applies_without_a_variant(self):
        out, variant, _ = adapt(TEXT, True, {"pose": USE_CURRENT}, "Head: looking up", CATALOGUE)
        self.assertIn("Head: looking up\n", out)
        self.assertEqual(variant, "")

    def test_engine_rendering_by_key_or_label_and_idempotent(self):
        for engine in ("firered", "FireRed"):
            out = adapt(TEXT, False, {}, "", None, engine, ENGINES, SOURCE)[0]
            self.assertTrue(out.endswith("\n\n" + FX))
            self.assertIn("Background: replace the plain studio backdrop", out)
            self.assertEqual(adapt(out, False, {}, "", None, engine, ENGINES, SOURCE)[0], out)
        self.assertEqual(adapt(TEXT, False, {}, "", None, "Qwen", ENGINES, SOURCE)[0], TEXT)

    def test_engine_copy_stem_drops_its_engine_word(self):
        words = ENGINES["engineWords"]
        self.assertEqual(scene_of("a/Ava_Scene_Garden_FireRed.json", words), "Garden")
        self.assertEqual(scene_of("a\\Ava_Scene_Garden_Qwen21.json", words), "Garden")
        self.assertEqual(scene_of("a/Ava_Qwen_Alpha_1_Prime.json", words), "")
        self.assertEqual(scene_of("", words), "")
        self.assertEqual(engine_rule("", ENGINES), ("", None))

    def test_scene_and_render_match_the_shared_fixture_the_js_twins_use(self):
        from engine_render import render  # importable once adaptations has set up its shared modules
        cases = json.loads((HERE / "scene_render_cases.json").read_text(encoding="utf-8"))
        for path, scene in cases["scene"]:
            self.assertEqual(scene_of(path, cases["words"]), scene, path)
        for c in cases["render"]:
            self.assertEqual(render(c["text"], c["rule"], c["scene"]), c["expected"], c)


class OptionTests(unittest.TestCase):
    def test_values_list_the_whole_library_after_use_current(self):
        self.assertEqual(option_values(CATALOGUE, "pose"), [USE_CURRENT, "slow-walk", "hand-on-hip"])
        self.assertEqual(option_values(None, "pose"), [USE_CURRENT])


class NegativeTests(unittest.TestCase):
    """The chosen pose's negative line (Q-3747a11e71cd-12 (a)): found by matching a published line, no marker."""

    POSES = {"slots": {"pose": {"label": "Pose"}}, "choices": {"pose": [
        {"id": "crouched", "negatives": ["hidden face", "unbalanced stance"]},
        {"id": "grounded", "negatives": ["floating feet"]},
        {"id": "plain"}]}}
    WRITTEN = "hidden face, unbalanced stance,\nblurry, extra fingers"

    def swap(self, pose, negative=WRITTEN, on=True):
        return swap_negative(negative, on, {"pose": pose}, self.POSES)

    def test_off_or_use_current_passes_the_negative_through_byte_for_byte(self):
        self.assertEqual(self.swap("grounded", on=False), (self.WRITTEN, ""))
        self.assertEqual(self.swap(USE_CURRENT), (self.WRITTEN, ""))

    def test_a_chosen_pose_replaces_the_current_poses_line_and_keeps_the_rest(self):
        self.assertEqual(self.swap("grounded"), ("floating feet,\nblurry, extra fingers", "Pose negative: replaced"))
        self.assertEqual(self.swap("crouched")[1], "Pose negative: kept")

    def test_a_pose_without_negatives_or_none_removes_the_line(self):
        self.assertEqual(self.swap("plain"), ("blurry, extra fingers", "Pose negative: removed"))
        self.assertEqual(self.swap("None")[0], "blurry, extra fingers")

    def test_an_unmatched_negative_gets_the_line_added_first(self):
        self.assertEqual(self.swap("grounded", "blurry"), ("floating feet,\nblurry", "Pose negative: added"))
        self.assertEqual(self.swap("grounded", ""), ("floating feet,", "Pose negative: added"))
        self.assertEqual(self.swap("plain", "blurry"), ("blurry", ""))


if __name__ == "__main__":
    unittest.main()
