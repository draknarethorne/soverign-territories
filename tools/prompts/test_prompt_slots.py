"""Focused tests for the shared prompt slot module (tools/prompts).

  python tools/prompts/test_prompt_slots.py
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workflows"))
sys.path.insert(0, str(HERE.parent / "art"))

import build_slot_choices  # noqa: E402
from engine_render import render  # noqa: E402
sys.path.insert(0, str(HERE.parent / "naming"))
from scene_naming import scene_of  # noqa: E402
from slot_choices import NONE, choices_for, combo_values, entry, variant_of  # noqa: E402
from slot_registry import Registry, SlotError  # noqa: E402
from slot_text import slots_in, swap  # noqa: E402

REGISTRY = {"slots": {
    "pose": {"label": "Pose", "primary": "pose", "lines": [
        {"key": "stance", "keyword": "Stance", "legacy": ["Body angle"]},
        {"key": "head", "keyword": "Head"}, {"key": "pose", "keyword": "Pose"}]},
    "lighting": {"label": "Lighting", "omittable": True, "primary": "lighting",
                 "lines": [{"key": "lighting", "keyword": "Lighting"}]}}}

MOTION = ("Maintain strict fidelity to the incoming image.\n\n"
          "Stance: standing three-quarter to the camera.\n"
          "Head: tilted slightly toward the lens.\n"
          "Pose: one hand on her hip.\n"
          "Gaze: soft, toward the camera.\n"
          "Lighting: warm rim light.\n")

WALK = {"id": "slow-walk", "lines": {"stance": "mid-stride, body square to the camera.",
                                     "head": "level, chin up", "pose": "arms swinging naturally."}}


class SwapTests(unittest.TestCase):
    def setUp(self):
        self.reg = Registry(REGISTRY)

    def test_nothing_chosen_is_exact_pass_through(self):
        text = "odd  spacing\r\nPose: x\n\n"
        self.assertEqual(swap(text, self.reg, {}), (text, {}))

    def test_three_line_swap_keeps_other_lines(self):
        out, report = swap(MOTION, self.reg, {"pose": WALK})
        self.assertIn("Stance: mid-stride, body square to the camera.\n", out)
        self.assertIn("Head: level, chin up\n", out)
        self.assertIn("Pose: arms swinging naturally.\n", out)
        self.assertIn("Gaze: soft, toward the camera.\n", out)
        self.assertEqual(report["pose"]["folded"], [])
        self.assertEqual(variant_of(report), "slow-walk")

    def test_missing_part_lines_fold_into_primary(self):
        out, report = swap("Pose: old.\nGaze: g\n", self.reg, {"pose": WALK})
        self.assertEqual(out, "Pose: mid-stride, body square to the camera. level, chin up. arms swinging naturally.\n"
                              "Gaze: g\n")
        self.assertEqual(report["pose"]["folded"], ["stance", "head"])

    def test_missing_primary_line_is_an_error(self):
        with self.assertRaises(SlotError):
            swap("Stance: s\nHead: h\n", self.reg, {"pose": WALK})

    def test_none_only_where_omittable(self):
        out, _ = swap(MOTION, self.reg, {"lighting": None})
        self.assertNotIn("Lighting", out)
        self.assertTrue(out.endswith("Gaze: soft, toward the camera.\n"))
        with self.assertRaises(SlotError):
            swap(MOTION, self.reg, {"pose": None})

    def test_legacy_and_duplicate_lines_are_reported_and_keyword_kept(self):
        text = "Body angle: old\nPose: a\nPose: b\n"
        _, problems = slots_in(text, self.reg)
        self.assertEqual(len(problems), 2)
        with self.assertRaises(SlotError):
            swap(text, self.reg, {"pose": WALK})
        out, _ = swap("Body angle: old\nPose: a\n", self.reg, {"pose": WALK})
        self.assertTrue(out.startswith("Body angle: mid-stride"))

    def test_override_replaces_lines_and_gives_no_variant(self):
        out, report = swap(MOTION, self.reg, {}, override="Head: looking up\n\nLighting: cold\n")
        self.assertIn("Head: looking up\n", out)
        self.assertIn("Lighting: cold\n", out)
        self.assertEqual(variant_of(report), "")
        for bad in ("Mood: calm", "not a line", "Stance: x"):
            with self.assertRaises(SlotError):
                swap("Pose: p\n", self.reg, {}, override=bad)

    def test_several_swapped_slots_wait_for_the_variant_rule(self):
        with self.assertRaises(SlotError):
            variant_of({"pose": {"status": "swapped", "choice": "a"}, "lighting": {"status": "swapped", "choice": "b"}})


class CatalogueTests(unittest.TestCase):
    CAT = {"slots": {"pose": {"omittable": False}, "lighting": {"omittable": True}},
           "choices": {"pose": [{"id": "a"}, {"id": "b"}, {"id": "c"}], "lighting": [{"id": "warm"}]},
           "sets": {"s1": {"pose": ["c", "a"]}}}

    def test_set_narrows_in_library_order(self):
        self.assertEqual([e["id"] for e in choices_for(self.CAT, "pose", "s1")], ["a", "c"])
        self.assertEqual(len(choices_for(self.CAT, "pose", "other")), 3)
        self.assertEqual(combo_values(self.CAT, "lighting"), [NONE, "warm"])
        self.assertEqual(combo_values(self.CAT, "pose", "s1"), ["a", "c"])

    def test_entry_lookup(self):
        self.assertEqual(entry(self.CAT, "pose", "b"), {"id": "b"})
        self.assertIsNone(entry(self.CAT, "lighting", NONE))
        with self.assertRaises(SlotError):
            entry(self.CAT, "pose", "gone")

    def test_built_catalogue_is_consistent(self):
        catalogue, other = build_slot_choices.build()
        other.pop("(library)", None)  # wardrobe notes (a wearing piece no outfit card uses keeps its {{SHEEN}})
        self.assertEqual({s: dict(c) for s, c in other.items() if c}, {})  # every pose has one home; none written inline
        poses = catalogue["choices"]["pose"]
        ids = [e["id"] for e in poses]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all("pose" in e["lines"] for e in poses))
        for picks in catalogue["sets"].values():
            self.assertLessEqual(set(picks.get("pose", [])), set(ids))
        groups = catalogue["groups"]["pose"]
        self.assertEqual([g["id"] for g in groups], list(dict.fromkeys(e["group"] for e in poses)))
        labels = {g["id"]: g["label"] for g in groups}
        self.assertEqual(labels["scene/story"], "Scene › Story")
        self.assertEqual(labels["heroes/drakn-sisters/draknara"], "Drakn Sisters › Draknara")
        self.assertEqual(labels["themes/ancient/aztec"], "Ancient › Aztec")
        self.assertEqual(labels["views/body"], "Views › Body")
        front = next(e for e in poses if e["id"] == "relaxed-front")  # a studio body view is one Pose: line
        self.assertEqual(list(front["lines"]), ["pose"])
        self.assertEqual(front["negatives"], ["hidden face", "unbalanced stance"])  # the view's list, as written
        self.assertTrue(all("negatives" not in e for e in poses if e["group"] != front["group"]))
        self.assertIn("relaxed-front", catalogue["sets"]["sovereign-females"]["pose"])  # from its base set's cards
        self.assertNotIn("chin-up", ids)  # head views are not poses
        twirl = next(e for e in poses if e["id"] == "twirl-spin-preserve-outfit")  # resolved through `extends`
        self.assertTrue(twirl["lines"]["pose"])
        lighting = catalogue["choices"]["lighting"]  # the second option: studio lighting, its description as the line
        rim = next(e for e in lighting if e["id"] == "subtle-rim")
        self.assertEqual(rim["lines"], {"lighting": "Subtle rim lighting outlines the subject's silhouette."})
        self.assertEqual(catalogue["groups"]["lighting"], [{"id": "studio", "label": "Studio"}])
        self.assertEqual(catalogue["slots"]["lighting"]["group"], {"id": "scene", "label": "Scene"})
        (build_slot_choices.ROOT / "tmp").mkdir(exist_ok=True)
        tmp = Path(tempfile.mkdtemp(dir=build_slot_choices.ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, tmp, True)
        out = tmp / "c.json"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build_slot_choices.main(["--out", str(out)]), 0)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["choices"]["pose"], poses)
        self._check_wardrobe(catalogue)

    def _check_wardrobe(self, catalogue):
        wearing = {e["id"]: e for e in catalogue["choices"]["wearing"]}
        footwear = {e["id"] for e in catalogue["choices"]["footwear"]}
        bikini = wearing["halter-bikini"]["lines"]["wearing"]
        # nested pieces expanded from the outfit cards that wear it; colour tokens stay for the hero's values
        self.assertIn("in a lustrous satin-metallic finish", bikini)
        self.assertNotIn("bare feet", bikini)  # the feet are the Footwear slot's, never nested in Wearing
        self.assertTrue(all("{{FOOTWEAR}}" not in e["lines"]["wearing"] for e in wearing.values()))
        self.assertIn("{{PRIMARY}}", bikini)
        self.assertEqual(wearing["halter-bikini"]["defaults"], {"footwear": "barefoot-flexible"})
        self.assertLessEqual({e["defaults"]["footwear"] for e in wearing.values() if "defaults" in e}, footwear)
        self.assertIn("athletic-leggings-and-crop-top", wearing)  # a name two folders share takes its folder
        self.assertIn("sets-leggings-and-crop-top", wearing)
        self.assertEqual(wearing["halter-bikini"]["group"], "swimwear/bikini")
        for picks in catalogue["sets"].values():
            self.assertLessEqual(set(picks.get("wearing", [])), set(wearing))
            self.assertLessEqual(set(picks.get("footwear", [])), footwear)
        self.assertIn("halter-bikini", catalogue["sets"]["sovereign-females"]["wearing"])
        slots = catalogue["slots"]
        self.assertEqual(slots["wearing"]["group"], {"id": "wardrobe", "label": "Wardrobe"})
        self.assertEqual(slots["footwear"]["defaultFrom"], "wearing")


class RegistryTests(unittest.TestCase):
    def test_groups_publish_with_labels_and_default_from_is_checked(self):
        data = {"groups": [{"id": "wardrobe", "label": "Wardrobe"}], "slots": {
            "wearing": {"group": "wardrobe", "lines": [{"key": "wearing", "keyword": "Wearing"}]},
            "footwear": {"group": "wardrobe", "defaultFrom": "wearing",
                         "lines": [{"key": "footwear", "keyword": "Footwear"}]}}}
        published = Registry(data).published()
        self.assertEqual(published["footwear"]["group"], {"id": "wardrobe", "label": "Wardrobe"})
        self.assertEqual(published["footwear"]["defaultFrom"], "wearing")
        self.assertNotIn("defaultFrom", published["wearing"])
        self.assertEqual(Registry({"slots": published}).slots["footwear"].group, "wardrobe")  # a catalogue reads back
        bad_group = json.loads(json.dumps(data))
        bad_group["slots"]["wearing"]["group"] = "scene"
        bad_default = json.loads(json.dumps(data))
        bad_default["slots"]["footwear"]["defaultFrom"] = "hat"
        for bad in (bad_group, bad_default):
            with self.assertRaises(SlotError):
                Registry(bad)


class PoseHomeTests(unittest.TestCase):
    def test_clashing_names_take_the_scene_and_the_words_that_differ(self):
        from extract_literals import distinct_names
        texts = ["She rises through a great column of flowing water and spray.",
                 "She rises through a great column of dancing flame and embers."]
        self.assertEqual(distinct_names(texts, "the-dawn"),
                         {texts[0]: "the-dawn-flowing-water-spray", texts[1]: "the-dawn-dancing-flame-embers"})


class CheckerTests(unittest.TestCase):
    def test_reports_problems_missing_primary_dangling_and_odd_keywords(self):
        import check_slots
        reg = Registry({"slots": {"pose": REGISTRY["slots"]["pose"]}})
        text = ("Pose: a.\nPose: b.\nBody angle: square.\nLegs & feet: bare.\nStanding A-pose: upright.\n"
                "Scene: wearing a gown plunging diagonally from the, in a meadow; passers-by, woven in, near.\n")
        found, words = check_slots.check_text(text, reg)
        kinds = sorted(k for k, _ in found)
        self.assertEqual(kinds, ["dangling", "duplicate", "legacy"])
        self.assertEqual(words, ["Pose", "Pose", "Body angle", "Legs & feet", "Standing A-pose", "Scene"])
        self.assertEqual(sorted(k for k, _ in check_slots.check_text("Gaze: soft.\n", reg)[0]), ["no-primary"])

    def test_scans_prompt_files_and_workflow_strings_but_not_archives(self):
        import check_slots
        tmp = Path(tempfile.mkdtemp(dir=HERE.parents[1] / "tmp"))
        self.addCleanup(shutil.rmtree, tmp, True)
        for rel, body in {"prompts/set/A/A_Alpha_1.txt": "=== h ===\nNote: header\n\nprompt:\n\nPose: p\n\n"
                                                         "negative prompt:\n\nBlur: x\n",
                          "prompts/_archive/old.txt": "Pose: p\n"}.items():
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_text(body, encoding="utf-8")
        wf = {"nodes": [{"widgets_values": ["Gaze: x\nmore", 3]}],
              "definitions": {"subgraphs": [{"nodes": [{"widgets_values": ["no label here\n"]}]}]}}
        (tmp / "workflows/_custom/Set/S").mkdir(parents=True)
        (tmp / "workflows/_custom/Set/S/w.json").write_text(json.dumps(wf), encoding="utf-8")
        report = check_slots.check(tmp, Registry({"slots": {"pose": REGISTRY["slots"]["pose"]}}))
        self.assertEqual(report["texts"], {"prompts/set": 1, "workflows/_custom/Set": 1})
        self.assertEqual(report["findings"]["no-primary"]["byGroup"], {"workflows/_custom/Set": 1})
        self.assertEqual({k["keyword"] for k in report["keywords"]}, {"Pose", "Gaze"})


class RenderTests(unittest.TestCase):
    RULE = {"envFirst": ["Glamour"], "fx": "Add soft magic sparkles."}
    TEXT = "Maintain strict fidelity to her face.\n\nPose: p\nEnvironment: a moonlit garden\n\nLighting: l\n"

    def test_matches_the_generator_and_is_idempotent(self):
        import comfy_workflows
        cfg = {"engines": {"firered": self.RULE}}
        for stem in ("Hero_Qwen_Scene_Glamour", "Hero_Qwen_Scene_Storm", "Hero_Qwen_Alpha_1_Prime"):
            expected = comfy_workflows.engine_prompt(cfg, {"stem": stem, "engine": "firered"}, self.TEXT)
            once = render(self.TEXT, self.RULE, scene_of(stem))
            self.assertEqual(once, expected, stem)
            self.assertEqual(render(once, self.RULE, scene_of(stem)), once, stem)
        self.assertIn("Background: replace", render(self.TEXT, self.RULE, "Glamour"))
        self.assertTrue(render(self.TEXT, self.RULE, "Storm").endswith(self.RULE["fx"]))
        self.assertEqual(render(self.TEXT, self.RULE, ""), self.TEXT)
        self.assertEqual(render(self.TEXT, None, "Glamour"), self.TEXT)


if __name__ == "__main__":
    unittest.main()
