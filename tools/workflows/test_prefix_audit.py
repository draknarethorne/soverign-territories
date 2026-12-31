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
        {"id": 2, "type": "STPOCFilenamePrefix",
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
        # Renames: a collection word is dropped (here onto an existing name), a hero-led name is kept.
        self.assertEqual(self.rows["_custom/Curated/2_Scene/Curated_Drakness_Qwen_Scene_Battle.json"]["rename"],
                         "Drakness_Qwen_Scene_Battle")
        self.assertIsNone(self.rows["_originals/Drakness/2_Scene/Drakness_Qwen_Scene_Eclipse.json"]["rename"])
        self.assertEqual(list(self.report["rename_duplicates"].values()),
                         [["_custom/Curated/2_Scene/Curated_Drakness_Qwen_Scene_Battle.json",
                           "_custom/Curated/2_Scene/Drakness_Qwen_Scene_Battle.json"]])
        self.assertEqual(generated["short"], "Bare")
        self.assertEqual(self.report["at30"]["duplicates"], {})
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, self.snapshot)

    def test_markdown_and_compare_list_the_changes(self):
        text = prefix_audit.markdown(self.report)
        self.assertIn("output folders shared by more than one workflow", text)
        previous = json.loads(json.dumps(self.report))
        previous["rows"][0]["after"] = "elsewhere/x"
        changed = prefix_audit.compare(self.report, previous)
        self.assertEqual(len(changed), 1)


if __name__ == "__main__":
    unittest.main()
