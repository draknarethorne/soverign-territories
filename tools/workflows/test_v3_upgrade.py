"""v3_upgrade.py: the Python twin of web/v3_upgrade.js, checked against the fixture the JS test also uses."""

import copy
import json
from pathlib import Path
import unittest

import v3_upgrade

CASES = Path(__file__).resolve().parent / "sovereign_territories_nodes" / "tests" / "v3_upgrade_cases.json"


class V3UpgradeTests(unittest.TestCase):
    def test_every_shared_case_upgrades_as_the_js_does(self):
        shared = json.loads(CASES.read_text(encoding="utf-8"))
        for case in shared["cases"]:
            with self.subTest(case["name"]):
                before = copy.deepcopy(case["workflow"])
                self.assertEqual(v3_upgrade.upgrade_to_v3(case["workflow"], shared["catalogue"]), case["expected"])
                self.assertEqual(case["workflow"], before, "the input is never changed")

    def test_the_js_line_rule_is_the_shared_slot_text_rule(self):
        import re

        js = (CASES.parents[1] / "web" / "v3_upgrade.js").read_text(encoding="utf-8")
        source = re.search(r"export const LINE = /(.+)/gm;", js).group(1)
        self.assertEqual(source, re.sub(r"\?P<\w+>", "", v3_upgrade.LINE.pattern))


class V3TemplateTests(unittest.TestCase):
    def test_v3_templates_are_current_upgrades_of_their_v2_twins(self):
        import contextlib
        import io

        import v3_templates
        from prompt_link import prompt_texts
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(v3_templates.build_templates(apply=False), [],
                             "run: python tools/workflows/v2_workflows.py templates --apply")
        for name in v3_templates.V3_TEMPLATES:
            v2 = json.loads((v3_templates.TEMPLATES / f"{name}_V2.json").read_text(encoding="utf-8"))
            v3 = json.loads((v3_templates.TEMPLATES / f"{name}_V3.json").read_text(encoding="utf-8"))
            self.assertEqual(v3["extra"]["st_version"], "V3")
            self.assertEqual(prompt_texts(v3), v3_upgrade.instance_prompts(v3_upgrade.prompt_instance(v2)))


class V3WorkflowTests(unittest.TestCase):
    """make --version V3 (v3_workflows): the generated workflow is its V3 template refilled, short-named and repeat-safe."""

    def setUp(self):
        import argparse

        import comfy_workflows as cw
        import v3_workflows
        self.cw, self.v3 = cw, v3_workflows
        self.cfg = cw.load_cfg()
        self.args = argparse.Namespace(group=None, hero=None, stage=None, match="Pose_Relaxed_Front", create=True,
                                       dry_run=False, verbose=False, input=None)

    def test_generated_workflow_is_its_template_with_the_prompt_and_stamps(self):
        from prompt_link import prompt_instance, prompt_texts
        item = next(i for i in self.v3.items(self.cfg) if i["name"].endswith("_Edit_Pose_Relaxed_Front"))
        template = self.cw.read_wf(self.v3.template_path(self.cfg, item["engine"]))
        wf = self.v3.build(self.cfg, item, self.args, set(), template)
        key = lambda g: sorted((n["id"], n["type"]) for n in g["nodes"])  # noqa: E731
        self.assertEqual(key(wf), key(template))
        self.assertEqual((wf["extra"]["st_version"], wf["extra"]["st_set"]), ("V3", "sovereign-females"))
        self.assertTrue(prompt_texts(wf)[0].startswith("Pose:"))
        self.assertEqual(prompt_instance(wf)["widgets_values"][0], "", "the linked subgraph prompt is emptied")
        self.assertEqual(self.v3.relative_path(item).as_posix(), "0_Edit/pose/Pose_Relaxed_Front.json",
                         "the standard engine sits in the main folder and the name carries no engine word")
        self.assertEqual(self.v3.relative_path({**item, "engine": "qwen"}).as_posix(),
                         "0_Edit/pose/qwen/Pose_Relaxed_Front.json")

    def test_make_writes_by_path_and_a_second_run_changes_nothing(self):
        import contextlib
        import io
        import shutil
        import tempfile
        root = Path(tempfile.mkdtemp(dir=self.cw.ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, root, True)
        with contextlib.redirect_stdout(io.StringIO()):
            first = self.v3.make(self.cfg, self.args, set(), root)
            second = self.v3.make(self.cfg, self.args, set(), root)
        self.assertEqual(first["created"], 1)
        self.assertEqual((second["created"], second["updated"], second["unchanged"]), (0, 0, 1))
        self.assertEqual(list(self.v3.repo_workflows(root)),
                         ["sovereign-females/Female/0_Edit/pose/Pose_Relaxed_Front.json"])

    def test_pose_copies_collapse_into_one_workflow_and_retire(self):
        import argparse
        import contextlib
        import io
        import shutil
        import tempfile
        from prompt_link import prompt_texts
        root = Path(tempfile.mkdtemp(dir=self.cw.ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, root, True)
        poses = self.v3.Poses()
        every = argparse.Namespace(**{**vars(self.args), "match": "_Edit_Pose_"})
        with contextlib.redirect_stdout(io.StringIO()):
            self.v3.make(self.cfg, self.args, set(), root, poses)  # a lone copy from an earlier --match run
            first = self.v3.make(self.cfg, every, set(), root, poses)
            second = self.v3.make(self.cfg, every, set(), root, poses)
        folder = "sovereign-females/Female/0_Edit/pose/"
        self.assertEqual(list(self.v3.repo_workflows(root)),
                         [folder + n for n in ("Pose.json", "Pose_Custom.json")],
                         "pose negatives swap with the pose; a copy with no published pose stays separate")
        self.assertEqual(first["retired"], 1, "the earlier copy is removed")
        self.assertEqual((second["created"], second["updated"], second["retired"]), (0, 0, 0))
        pose = self.cw.read_wf(root / folder / "Pose.json")
        default = poses.choice(poses.lines_of(prompt_texts(pose)[0]))
        self.assertIsNotNone(default, "the default is a published pose")
        self.assertEqual(prompt_texts(pose)[1].splitlines()[0], poses.negative[default], "with its own negative line")
        self.assertTrue(self.cw.save_node(pose)["widgets_values"][0].endswith("/Female_Qwen21_Edit_Pose"))

    def test_outfits_of_one_type_collapse_into_the_type_workflow_with_the_hero_tokens(self):
        import argparse
        import contextlib
        import io
        import shutil
        import tempfile
        from prompt_link import prompt_texts
        root = Path(tempfile.mkdtemp(dir=self.cw.ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, root, True)
        choices = self.v3.Choices()
        backless = argparse.Namespace(**{**vars(self.args), "group": "sovereign-females",
                                         "match": "_4_Outfit_(Strapless_Plunge_Bodysuit|Backless_Halter_One_Piece)"
                                                  "(_3QG|_3QR|_Crouch)?$"})
        with contextlib.redirect_stdout(io.StringIO()):
            self.v3.make(self.cfg, backless, set(), root, choices)
        folder = "sovereign-females/Female/1_Alpha/4_Outfits/backless/"
        self.assertIn(folder + "Backless.json", list(self.v3.repo_workflows(root)))
        self.assertFalse([p for p in self.v3.repo_workflows(root) if p.startswith(folder) and p.count("/") > 5],
                         "no per-outfit copy is left in the type's outfit folders")
        wf = self.cw.read_wf(root / folder / "Backless.json")
        tokens = wf["extra"][self.v3.TOKENS_KEY]
        self.assertEqual(sorted(tokens), sorted(n for n in choices.token_names() if tokens.get(n)))
        self.assertIn("PRIMARY", tokens)
        picked = choices.picks(prompt_texts(wf)[0], tokens)
        order = [c["id"] for c in choices.wardrobe["wearing"]]
        template = self.cw.read_wf(self.v3.template_path(self.cfg, "qwen21"))
        types = {choices.picks(prompt_texts(self.v3.build(self.cfg, i, backless, set(), template))[0], tokens)
                 .get("wearing") for i in self.v3.items(self.cfg)
                 if self.v3.target_path(i, root).as_posix().startswith((root / folder).as_posix())}
        types.discard(None)
        self.assertGreater(len(types), 1)
        self.assertEqual(picked["wearing"], min(types, key=order.index), "the type's first outfit in catalogue order")
        self.assertEqual(sorted(picked), ["footwear", "pose", "wearing"])
        self.assertTrue(self.cw.save_node(wf)["widgets_values"][0].endswith("_Backless"))


if __name__ == "__main__":
    unittest.main()
