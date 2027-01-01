"""Tests for prefix_audit.py on a small synthetic install (plan SC13h); scratch stays under tmp/."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prefix_audit  # noqa: E402
from prefix_naming import DEFAULT_LAYOUT, DEFAULT_TEMPLATE  # noqa: E402

SCRATCH = HERE.parents[1] / "tmp"


def workflow(group="", save="old/folder/name", unet="qwen_image_edit_2509_fp8_e4m3fn.safetensors"):
    return {"nodes": [
        {"id": 1, "type": "UNETLoader", "widgets_values": [unet, "default"]},
        {"id": 2, "type": "STFilenamePrefix",
         "widgets_values": [DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "", group, "", "", "", "", ""]},
        {"id": 3, "type": "SaveImage", "widgets_values": [save]}], "links": []}


class PrefixAuditTest(unittest.TestCase):
    FILES = {
        "Drakness/1_Alpha/Drakness_Qwen_Alpha_Bare.json": workflow("sovereign-females"),
        "Sarazin/1_Alpha/Sarazin_Qwen_Alpha_Bare.json": workflow("sovereign-females"),
        "_dynamic/1_Alpha/Qwen_Alpha_Figure.json": workflow(save="sovereign-females/drakness/zz_Old/x"),
        "_originals/1_Alpha/Qwen_Alpha_Figure.json": workflow(),
        "_custom/Curated/2_Scene/Curated_Drakness_Qwen_Scene_Battle.json": workflow(),
        "_custom/Curated/2_Scene/Drakness_Qwen_Scene_Battle.json": workflow(),
        "_originals/Drakness/2_Scene/Drakness_Qwen_Scene_Eclipse.json": workflow(),
        "_raw/Downloaded.json": workflow(),
        "brand/icon/Brand_Qwen_Brand_Icon_Fire.json": {"nodes": [{"id": 1, "type": "SaveImage",
                                                                  "widgets_values": ["brand/icon/fire"]}], "links": []},
    }

    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="prefix-audit-", dir=SCRATCH))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        for rel, graph in self.FILES.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(graph), encoding="utf-8")
        self.snapshot = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        node = prefix_audit.load_naming(prefix_audit.REPO_NODE, "prefix_audit_test_naming")
        self.report = prefix_audit.audit(self.root, "Fixture Test", node, node)
        self.rows = {row["rel"]: row for row in self.report["rows"]}

    def test_findings_on_a_synthetic_install_change_no_files(self):
        self.assertEqual(self.report["skipped"], {"protected folder or _static mirror": 1})
        self.assertNotIn("_raw/Downloaded.json", self.rows)
        generated = self.rows["Drakness/1_Alpha/Drakness_Qwen_Alpha_Bare.json"]
        self.assertEqual(generated["after"],
                         "sovereign-females/Sisters/Drakness/1_Alpha/qwen/drakness_Qwen_Alpha_Bare_7500527121164427158")
        self.assertTrue(self.rows["_dynamic/1_Alpha/Qwen_Alpha_Figure.json"]["after"].startswith("fixture-test/"))
        self.assertIn("zz_Old", self.rows["_dynamic/1_Alpha/Qwen_Alpha_Figure.json"]["dropped_folders"])
        # Hand-made branches never share output (_dynamic and _originals copies stay apart); two names in one folder
        # that resolve alike do. Hero twins (Drakness and Sarazin copies of one generated workflow) are kept apart by
        # the input's character and not listed.
        shared = [sorted(rels) for rels in self.report["shared_output_folders"].values()]
        self.assertEqual(shared, [["_custom/Curated/2_Scene/Curated_Drakness_Qwen_Scene_Battle.json",
                                   "_custom/Curated/2_Scene/Drakness_Qwen_Scene_Battle.json"]])
        # Renames: every leading folder or collection word is dropped (here onto an existing name), a hero too when
        # its own folder is in the path; a hero-led name elsewhere is kept.
        self.assertEqual(self.rows["_custom/Curated/2_Scene/Curated_Drakness_Qwen_Scene_Battle.json"]["rename"],
                         "Drakness_Qwen_Scene_Battle")
        self.assertIsNone(self.rows["_custom/Curated/2_Scene/Drakness_Qwen_Scene_Battle.json"]["rename"])
        self.assertEqual(self.rows["_originals/Drakness/2_Scene/Drakness_Qwen_Scene_Eclipse.json"]["rename"],
                         "Qwen_Scene_Eclipse")
        self.assertEqual(list(self.report["rename_duplicates"].values()),
                         [["_custom/Curated/2_Scene/Curated_Drakness_Qwen_Scene_Battle.json",
                           "_custom/Curated/2_Scene/Drakness_Qwen_Scene_Battle.json"]])
        self.assertEqual(generated["short"], "Alpha_Bare")
        self.assertEqual(self.report["at30"]["duplicates"], {})
        self.assertEqual(self.report["at30"]["collisions"], {})
        # A generated text-only workflow without a prefix node is audited as the default node, AT30 view too.
        self.assertIn("brand/icon/Brand_Qwen_Brand_Icon_Fire.json",
                      [row["rel"] for row in self.report["at30"]["rows"]])
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, self.snapshot)

    def test_the_rename_drops_every_leading_word_its_path_already_shows(self):
        engines = {"qwen": "Qwen"}
        for rel, expected in (("_originals/Drakness/4_Wardrobe/Curated_Drakness_Qwen_Armor_Raven_Stance.json",
                               "Qwen_Armor_Raven_Stance"),
                              ("_originals/Drakness/4_Wardrobe/Drakness_Qwen_Armor_Raven.json", "Qwen_Armor_Raven"),
                              ("_originals/9_Heroes/Drakness_Qwen_Elegant.json", None),
                              ("_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json", None)):
            with self.subTest(rel=rel):
                self.assertEqual(prefix_audit.proposed_name(pathlib.PurePosixPath(rel), engines, ("Curated",))[0],
                                 expected)

    def test_short_names_drop_what_the_folders_above_show_and_keep_their_own_folder(self):
        for rel, expected in (("sarazin/1_Alpha/1_Prime/Sarazin_Qwen_Alpha_1_Prime.json", "1_Prime"),
                              ("Female/0_Edit/enhance/Female_Qwen_Edit_Enhance_Enhance.json", "Enhance_Enhance"),
                              ("Female/0_Edit/enhance/firered/Female_FireRed_Edit_Enhance.json", "Enhance"),
                              ("Female/3_Layers/athletic/Female_Qwen_Layer_Sports.json", "Sports"),
                              ("Female/2_Studies/body/Female_Qwen_View_Back.json", "View_Back"),
                              ("Female/5_Scenes/glamour/Female_Qwen_Denoise_Scene_Glamour.json", "Denoise_Scene_Glamour"),
                              ("Female/1_Alpha/Female_Qwen_Alpha.json", "Alpha"),
                              ("_custom/0_Edit/0b_Background_Basic.json", None)):
            with self.subTest(rel=rel):
                self.assertEqual(prefix_audit.short_name(pathlib.PurePosixPath(rel)), expected)

    def test_short_name_rules_name_each_dropped_word_and_why(self):
        rel = pathlib.PurePosixPath("Female/4_Wardrobe/showcase/photo/daily/Female_Qwen_Showcase_Photo_Bathroom_Selfie.json")
        self.assertEqual(prefix_audit.short_name_steps(rel),
                         ("Bathroom_Selfie", ["-Female: hero", "-Qwen: engine", "-Showcase: folder above (showcase)",
                                              "-Photo: folder above (photo)"]))
        text = prefix_audit.at30_rules(self.report)
        self.assertIn("| `Drakness/1_Alpha` | `Drakness_Qwen_Alpha_Bare` | `Alpha_Bare` | "
                      "`drakness_Qwen_Alpha_Bare_7500527121164427158` | -Drakness: hero; -Qwen: engine |", text)

    def test_blank_fields_compare_on_the_generated_workflows_own_hero(self):
        sarazin = self.rows["Sarazin/1_Alpha/Sarazin_Qwen_Alpha_Bare.json"]
        self.assertEqual(sarazin["character_field"], "Sarazin")
        self.assertIn("/Sisters/Sarazin/1_Alpha/", sarazin["after"])
        for rel, saved, expected in (("Female/1_Alpha/Female_Qwen_Alpha.json", "", ""),
                                     ("_originals/Drakness/2_Scene/Drakness_Qwen_Scene_Eclipse.json", "", ""),
                                     ("Sarazin/1_Alpha/Sarazin_Qwen_Alpha_Bare.json", "Nizaras", "Nizaras")):
            with self.subTest(rel=rel):
                self.assertEqual(prefix_audit.run_character(pathlib.PurePosixPath(rel), saved), expected)

    def test_markdown_and_compare_list_the_changes(self):
        text = prefix_audit.markdown(self.report)
        self.assertIn("output folders shared by more than one workflow", text)
        previous = json.loads(json.dumps(self.report))
        previous["rows"][0]["after"] = "elsewhere/x"
        changed = prefix_audit.compare(self.report, previous)
        self.assertEqual(len(changed), 1)

    def test_compare_reports_a_renamed_workflow_as_removed_and_added(self):
        previous = json.loads(json.dumps(self.report))
        row = previous["rows"][0]
        current = json.loads(json.dumps(self.report))
        current["rows"][0] = {**current["rows"][0], "rel": "Renamed/" + row["rel"]}
        self.assertEqual(prefix_audit.compare(current, previous), [])
        removed, added = prefix_audit.added_and_removed(current, previous)
        self.assertEqual([r["rel"] for r in removed], [row["rel"]])
        self.assertEqual(removed[0]["taken_by"], ["Renamed/" + row["rel"]])
        self.assertEqual([a["rel"] for a in added], ["Renamed/" + row["rel"]])


if __name__ == "__main__":
    unittest.main()
