"""ST Resolved Prompt (resolved_prompt.py): the shown text, and its copy in the workflow the image saves."""

from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from resolved_prompt import STResolvedPrompt, record, resolved_text  # noqa: E402


class ResolvedPromptTests(unittest.TestCase):
    def test_the_negative_follows_under_its_header_only_when_linked_and_filled(self):
        self.assertEqual(resolved_text("Pose: A.\n"), "Pose: A.\n")
        self.assertEqual(resolved_text("Pose: A.", "  "), "Pose: A.")
        self.assertEqual(resolved_text("Pose: A.\n", "blurry"), "Pose: A.\n\nNegative:\nblurry")

    def test_the_run_writes_the_text_into_the_saved_workflow_and_the_display(self):
        info = {"workflow": {"nodes": [{"id": 7, "widgets_values": ["old"]}, {"id": 9, "widgets_values": ["x"]}]}}
        out = STResolvedPrompt().show("Pose: A.", "blurry", text="old", unique_id="7", extra_pnginfo=info)
        self.assertEqual(out, {"ui": {"text": ["Pose: A.\n\nNegative:\nblurry"]}})
        self.assertEqual(info["workflow"]["nodes"][0]["widgets_values"], ["Pose: A.\n\nNegative:\nblurry"])
        self.assertEqual(info["workflow"]["nodes"][1]["widgets_values"], ["x"])

    def test_the_named_values_newer_frontends_load_from_are_written_too(self):
        info = {"workflow": {"nodes": [{"id": 7, "widgets_values": [""], "widgets_values_named": {"text": ""}}]}}
        self.assertTrue(record(info, "7", "Pose: A."))
        self.assertEqual(info["workflow"]["nodes"][0]["widgets_values_named"], {"text": "Pose: A."})

    def test_a_subgraph_id_or_missing_workflow_writes_nothing(self):
        info = {"workflow": {"nodes": [{"id": 7, "widgets_values": ["old"]}]}}
        self.assertFalse(record(info, "3:7", "new"))
        self.assertFalse(record(None, "7", "new"))
        self.assertFalse(record({"workflow": {"nodes": []}}, "7", "new"))
        self.assertEqual(info["workflow"]["nodes"][0]["widgets_values"], ["old"])

    def test_it_runs_on_every_queue(self):
        self.assertTrue(math.isnan(STResolvedPrompt.IS_CHANGED()))


if __name__ == "__main__":
    unittest.main()
