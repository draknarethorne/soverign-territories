import importlib.util
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).parent
TMP = HERE.parents[1] / "tmp"
spec = importlib.util.spec_from_file_location("duplicate_preview", HERE / "duplicate_tree.py")
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)
import duplicate_tree_apply as apply_tree  # noqa: E402


class PreviewTests(unittest.TestCase):
    def row(self, path, ident, sha, timestamp, kind="other"):
        return {"path": path, "id": ident, "sha256": sha, "mtimeNs": timestamp, "nameKind": kind}

    def test_normalizes_facebook_and_screenshot_ids(self):
        self.assertEqual(preview.photo_id("facebook_example_12345.jpg"), "image_12345")
        self.assertEqual(preview.photo_id("screenshot_20260101_120000.jpg"), "shot_20260101120000")
        self.assertEqual(preview.photo_id("Mary_image_12345.jpg"), "image_12345")
        self.assertIsNone(preview.photo_id("IMG_001.jpg"))

    def test_original_name_wins_then_latest_and_equal_time_holds(self):
        rows = [
            self.row("mary_image_1.jpg", "image_1", "a", 9, "character-style"),
            self.row("facebook_one_1.jpg", "image_1", "b", 1, "original-style"),
        ]
        result = preview.decisions(rows)
        self.assertEqual(result[0]["path"], "facebook_one_1.jpg")
        self.assertEqual(result[1]["basis"], "same ID; bytes differ")
        rows = [self.row("a", "image_1", "a", 5), self.row("b", "image_1", "b", 5)]
        self.assertEqual(preview.decisions(rows)[1]["decision"], "hold")
        rows[1]["mtimeNs"] = 6
        self.assertEqual(preview.decisions(rows)[0]["path"], "b")
        rows[1]["sha256"], rows[1]["mtimeNs"] = "a", 5
        self.assertEqual(preview.decisions(rows)[1]["decision"], "hold")

    def test_leading_dot_facebook_is_preferred_over_newer_character_version(self):
        rows = [
            self.row(".facebook_1_100.jpg", "image_100", "original", 1,
                     preview.name_kind(".facebook_1_100.jpg")),
            self.row("haniya_image_100.jpg", "image_100", "modified", 2,
                     preview.name_kind("haniya_image_100.jpg")),
        ]
        result = preview.decisions(rows)
        self.assertEqual(result[0]["path"], ".facebook_1_100.jpg")
        self.assertEqual(result[1]["decision"], "proposed move")
        self.assertEqual(result[1]["basis"], "same ID; bytes differ")

    def test_byte_bridge_never_proposes_a_nonmatching_move(self):
        rows = [
            self.row("a", "image_1", "same", 3),
            self.row("b", "image_2", "same", 2),
            self.row("c", "image_2", "different", 1),
        ]
        result = preview.decisions(rows)
        self.assertEqual([r["decision"] for r in result], ["keep", "proposed move", "keep"])
        self.assertEqual(result[1]["basis"], "exact SHA-256")

    def test_end_to_end_and_destination_collision(self):
        with tempfile.TemporaryDirectory(dir=TMP) as name:
            base = pathlib.Path(name)
            source, destination, output = base / "source", base / "destination", base / "output"
            source.mkdir()
            destination.mkdir()
            (source / "facebook_one_99.jpg").write_bytes(b"same")
            (source / "person_image_99.jpg").write_bytes(b"same")
            (source / "different_image_99.jpg").write_bytes(b"different")
            (source / "unique.mp4").write_bytes(b"video")
            (destination / "person_image_99.jpg").write_bytes(b"existing")
            self.assertEqual(preview.report(source, destination, output), 0)
            data = json.loads((output / "duplicates-preview.json").read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["totalFiles"], 4)
            self.assertEqual(data["summary"]["destinationCollisions"], 1)
            rows = {r["path"]: r for r in data["rows"]}
            self.assertEqual(rows["person_image_99.jpg"]["decision"], "hold")
            self.assertEqual(rows["different_image_99.jpg"]["basis"], "same ID; bytes differ")
            self.assertEqual((source / "person_image_99.jpg").read_bytes(), b"same")
            self.assertEqual((destination / "person_image_99.jpg").read_bytes(), b"existing")
            self.assertEqual(preview.report(source, destination, output, check=True), 0)
            (source / "different_image_99.jpg").write_bytes(b"changed")
            self.assertEqual(preview.report(source, destination, output, check=True), 2)

    def test_refuses_overlapping_roots(self):
        with tempfile.TemporaryDirectory(dir=TMP) as name:
            root = pathlib.Path(name)
            self.assertEqual(preview.main([
                "--root", str(root), "--destination", str(root / "duplicates"),
                "--output", str(TMP / "unused-preview"),
            ]), 2)

    def test_apply_moves_reviewed_files_and_verifies_receipt(self):
        with tempfile.TemporaryDirectory(dir=TMP) as name:
            base = pathlib.Path(name)
            source, destination, output = base / "source", base / "destination", base / "output"
            source.mkdir()
            (source / "named").mkdir()
            keeper = source / "facebook_a_12.jpg"
            duplicate = source / "named" / "person_image_12.jpg"
            variant = source / "named" / "other_image_12.jpg"
            keeper.write_bytes(b"same")
            duplicate.write_bytes(b"same")
            variant.write_bytes(b"variant")
            os.utime(keeper, ns=(1_700_000_001_000_000_000, 1_700_000_001_000_000_000))
            os.utime(duplicate, ns=(1_700_000_002_000_000_000, 1_700_000_002_000_000_000))
            os.utime(variant, ns=(1_700_000_003_000_000_000, 1_700_000_003_000_000_000))
            self.assertEqual(preview.report(source, destination, output), 0)
            bound = apply_tree.sha(output / "duplicates-preview.json")
            self.assertEqual(apply_tree.apply(source, destination, output, bound, "run-1"), 0)
            self.assertEqual(keeper.read_bytes(), b"same")
            self.assertFalse(duplicate.exists())
            self.assertFalse(variant.exists())
            self.assertEqual((destination / "named" / duplicate.name).read_bytes(), b"same")
            self.assertEqual((destination / "named" / variant.name).read_bytes(), b"variant")
            self.assertEqual(apply_tree.verify(source, destination, "run-1"), 0)
            (destination / "named" / duplicate.name).write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "moved bytes differ"):
                apply_tree.verify(source, destination, "run-1")

    def test_apply_rejects_stale_preview_and_destination_collision(self):
        with tempfile.TemporaryDirectory(dir=TMP) as name:
            base = pathlib.Path(name)
            source, destination, output = base / "source", base / "destination", base / "output"
            source.mkdir()
            keeper = source / "facebook_a_12.jpg"
            extra = source / "person_image_12.jpg"
            keeper.write_bytes(b"same")
            extra.write_bytes(b"same")
            self.assertEqual(preview.report(source, destination, output), 0)
            bound = apply_tree.sha(output / "duplicates-preview.json")
            extra.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "no files moved"):
                apply_tree.apply(source, destination, output, bound, "stale")
            self.assertTrue(extra.exists())
            self.assertFalse(destination.exists())

    def test_apply_stops_and_records_rename_failure(self):
        with tempfile.TemporaryDirectory(dir=TMP) as name:
            base = pathlib.Path(name)
            source, destination, output = base / "source", base / "destination", base / "output"
            source.mkdir()
            (source / "facebook_a_12.jpg").write_bytes(b"same")
            extra = source / "person_image_12.jpg"
            extra.write_bytes(b"same")
            self.assertEqual(preview.report(source, destination, output), 0)
            bound = apply_tree.sha(output / "duplicates-preview.json")
            with mock.patch.object(apply_tree.os, "rename", side_effect=OSError("injected")):
                with self.assertRaisesRegex(ValueError, "injected"):
                    apply_tree.apply(source, destination, output, bound, "interrupted")
            self.assertTrue(extra.exists())
            self.assertFalse((destination / extra.name).exists())
            journal = destination / apply_tree.RECEIPTS / "interrupted" / "moves.jsonl"
            self.assertEqual(json.loads(journal.read_text(encoding="utf-8").splitlines()[-1])["event"], "failed")
            with self.assertRaisesRegex(ValueError, "incomplete"):
                apply_tree.verify(source, destination, "interrupted")

    def test_apply_restores_source_if_post_move_verification_fails(self):
        with tempfile.TemporaryDirectory(dir=TMP) as name:
            base = pathlib.Path(name)
            source, destination, output = base / "source", base / "destination", base / "output"
            source.mkdir()
            (source / "facebook_a_12.jpg").write_bytes(b"same")
            extra = source / "person_image_12.jpg"
            extra.write_bytes(b"same")
            self.assertEqual(preview.report(source, destination, output), 0)
            bound = apply_tree.sha(output / "duplicates-preview.json")
            real_digest = apply_tree.tree.digest

            def faulty_digest(path):
                checksum, info = real_digest(path)
                return ("bad", info) if destination in pathlib.Path(path).parents else (checksum, info)

            with mock.patch.object(apply_tree.tree, "digest", side_effect=faulty_digest):
                with self.assertRaisesRegex(ValueError, "restored source"):
                    apply_tree.apply(source, destination, output, bound, "post-failure")
            self.assertEqual(extra.read_bytes(), b"same")
            self.assertFalse((destination / extra.name).exists())


if __name__ == "__main__":
    unittest.main()
