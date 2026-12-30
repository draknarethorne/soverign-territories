"""Tests for negation_audit.py: what counts as a negation in a positive prompt, and what is left alone."""
import collections
import contextlib
import io
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import negation_audit as na  # noqa: E402

RULES = {"allow": [{"paths": "prompts/*_Video_*", "why": "video"}]}


class PositivePartTests(unittest.TestCase):
    def test_only_the_positive_prompt_is_read(self):
        text = "=== header: do not repeat ===\nIncoming image.\n\nprompt:\nKeep her eyes.\n\nnegative prompt:\nblue eyes, no text"
        body = na.positive_part(text)
        self.assertIn("Keep her eyes", body)
        self.assertNotIn("do not repeat", body)
        self.assertNotIn("blue eyes", body)

    def test_a_file_without_a_prompt_marker_is_skipped(self):
        self.assertEqual(na.positive_part("just notes"), "")


class PathExclusionTests(unittest.TestCase):
    def test_allowlist_matches_by_path(self):
        self.assertEqual(na.allowed_by("prompts/drakn-sisters/X/X_Video_Scene_Dawn.txt", RULES["allow"]), "video")
        self.assertIsNone(na.allowed_by("prompts/drakn-sisters/X/X_Scene_Dawn.txt", RULES["allow"]))


class AdvisoryAuditTests(unittest.TestCase):
    def test_phrase_matches_do_not_fail_the_audit(self):
        found = {
            kind: {"example wording": [1, {"prompts/example.txt"}]}
            for kind in ("command", "flip", "review")
        }
        with mock.patch.object(na, "scan", return_value=(found, collections.Counter(), 1)):
            with mock.patch.object(sys, "argv", ["negation_audit.py", "--no-sources"]):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    self.assertEqual(na.main(), 0)
        self.assertIn("Advisory only", output.getvalue())


if __name__ == "__main__":
    unittest.main()
