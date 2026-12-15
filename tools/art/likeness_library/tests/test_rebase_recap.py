#!/usr/bin/env python3
"""Tests for the shared recap helpers and the SIMPLE-only rebase-recap.cmd entry point."""
import contextlib
import io
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tools.art.likeness_library import normal_recap, rebase_recap


def _row(source, destination, *, reason="saved reason", sha256=None, photo_id=None):
    old, old_bucket = rebase_recap.person_and_bucket(source)
    new, new_bucket = rebase_recap.person_and_bucket(destination)
    source_name, new_name = pathlib.PurePosixPath(source), pathlib.PurePosixPath(destination)
    return {
        "source": source, "destination": destination, "oldPerson": old, "oldBucket": old_bucket,
        "newPerson": new, "newBucket": new_bucket,
        "kind": rebase_recap.change_kind({"source": source, "destination": destination}),
        "placementKind": rebase_recap._placement_kind(source, destination, old, new, old_bucket, new_bucket),
        "renamed": source_name.stem != new_name.stem,
        "converted": source_name.suffix.lower() != new_name.suffix.lower(),
        "reason": reason, "sha256": sha256, "photoId": photo_id, "topCast": [], "groupSize": None,
        "bestScore": None, "detail": None, "preview": None,
    }


class SharedRecapHelperTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.working = pathlib.Path(directory.name) / "Working"
        self.library = self.working / "_reports" / "library"
        self.out = self.library / "rebase-recap" / "run1.html"
        self.out.parent.mkdir(parents=True)
        self.data = {
            "normalReport": True, "status": "applied", "run": str(self.working / "run1.json"),
            "workingRoot": str(self.working), "libraryRoot": str(self.library),
            "castSeedPolicy": "saved SIMPLE reference policy", "emptiedIdentities": ["Prospects/Old"],
            "rows": [
                _row("Angels/Ava/gallery/ava_a.jpg", "Angels/Ava/gallery/ava_a.jpg", sha256="h0", photo_id="p:a"),
                _row("Prospects/Old/gallery/old_b.jpg", "Angels/Ava/review/ava_b.png", sha256="h1", photo_id="p:b"),
                _row("Various/gallery/c.jpg", "Models/Nia Vale/gallery/nia_vale_c.png", sha256="h2"),
                _row("Various/gallery/d.jpg", "Various/review/d.png", sha256="h3"),
            ],
        }

    def test_path_bucket_change_and_placement_classification(self):
        self.assertEqual(rebase_recap.person_and_bucket("Angels/Ava/gallery/x.jpg"), ("Angels/Ava", "gallery"))
        self.assertEqual(rebase_recap.person_and_bucket("Various/review/x.jpg"), ("Various", "review"))
        self.assertEqual([row["kind"] for row in self.data["rows"]],
                         ["stayed", "moved-to-review", "moved", "to-review"])
        self.assertEqual([row["placementKind"] for row in self.data["rows"]], [
            "No change", "Identity move and Review transition", "Identity move", "Review transition"])
        self.assertEqual(rebase_recap._placement_kind("A/gallery/a.jpg", "A/gallery/b.png", "A", "A", "gallery",
                                                      "gallery"), "Rename + Format conversion")
        self.assertEqual(rebase_recap.change_kind({"source": "A/gallery/a.jpg", "destination": "A/gallery/a.png"}),
                         "converted")
        self.assertEqual(rebase_recap._score_text(None), "unavailable (not recorded)")
        self.assertEqual(rebase_recap._score_text(0.4712), "0.471")

    def test_person_links_filter_current_review_and_keep_old_identity_continuity(self):
        review = self.library / "people_gallery_review.html"
        review.write_text("review", encoding="utf-8")
        link = rebase_recap._person_link("Angels/Ava", self.data, self.out.parent, bucket="review")
        self.assertIn("people_gallery_review.html?person=Angels%2FAva&amp;bucket=Review", link)
        self.assertIn('target="_blank" rel="noopener noreferrer"', link)
        old_anchor = rebase_recap._anchor("continuity", "Prospects/Old")
        self.assertIn(f'href="#{old_anchor}"', rebase_recap._person_link("Prospects/Old", self.data, self.out.parent))
        self.assertNotIn("<a ", rebase_recap._person_link("../outside", self.data, self.out.parent))
        self.assertNotIn("<a ", rebase_recap._person_link("Models/Unknown", self.data, self.out.parent))
        review.unlink()
        self.data.pop("_review_page")
        self.assertIn("Photo review unavailable", rebase_recap._person_link("Angels/Ava", self.data, self.out.parent))
        self.data["duplicateArchives"] = 1
        self.assertIn('href="#collisions"', rebase_recap._person_link("_duplicates", self.data, self.out.parent))

    def test_preview_person_links_use_planned_page_anchors(self):
        self.data["status"] = "preview"
        for person, anchor in (("Angels/Ava", rebase_recap._anchor("cast", "Angels/Ava")),
                               ("Models/Nia Vale", rebase_recap._anchor("id", "Models/Nia Vale")),
                               ("Various", "review")):
            with self.subTest(person=person):
                self.assertIn(f'href="#{anchor}" target="_blank"',
                              rebase_recap._person_link(person, self.data, self.out.parent))

    def test_continuity_counts_distinguish_gallery_arrivals_and_review_departures(self):
        page = rebase_recap._continuity_section(self.data, self.out.parent)
        for person, expected in {
            "Angels/Ava": ["1", "1", "0", "0", "1", "1"],
            "Prospects/Old": ["1", "0", "0", "1", "0", "0"],
            "Various": ["2", "0", "0", "2", "0", "1"],
        }.items():
            anchor = rebase_recap._anchor("continuity", person)
            row = re.search(rf'<tr id="{anchor}">(.*?)</tr>', page).group(1)
            self.assertEqual(re.findall(r"<td>(\d+)</td>", row), expected)
        self.assertIn("Empty final identities", page)
        flows = rebase_recap._flow_section(self.data, self.out.parent)
        self.assertIn("Where photos went", flows)
        self.assertIn("(review)", flows)

    def test_comparison_distinguishes_identical_and_partial_inputs(self):
        other = {**self.data, "run": str(self.working / "prior.json"), "status": "applied",
                 "rows": [dict(row) for row in self.data["rows"]]}
        self.assertTrue(rebase_recap._same_inputs(self.data, other))
        other["rows"][1]["sha256"] = "prior-bytes"
        other["rows"][2]["source"] = "Production/gallery/c.jpg"
        other["rows"][3].update(source="Various/gallery/removed.jpg", photoId="p:removed")
        other["rows"][0]["newPerson"] = "Sisters/Sia"
        self.assertFalse(rebase_recap._same_inputs(self.data, other))
        pairs, added, removed = rebase_recap._comparison_rows(self.data, other)
        self.assertEqual((len(pairs), len(added), len(removed)), (2, 2, 2))
        self.assertEqual(len(rebase_recap.compare_runs(self.data, other)), 1)
        page = rebase_recap._comparison_section(self.data, [other], self.out.parent)
        self.assertIn("prior.json (applied, cast seeds saved SIMPLE reference policy): 1 photos placed differently",
                      page)
        self.assertIn("Partial source/photo-ID comparison", page)
        self.assertIn("1 paired source/byte signatures changed", page)
        self.assertIn('href="prior.json.html"', page)
        self.assertNotIn("Historical", page)
        self.assertEqual(rebase_recap._comparison_section(self.data, [], self.out.parent), "")

    def test_every_photo_table_explains_multiface_labels_and_blocked_preview_headers(self):
        self.assertNotIn("Detector observations are not confirmed people counts",
                         rebase_recap._all_rows(self.data, self.out.parent))
        self.data["rows"][3]["reason"] = "quality hold: 2+ faces: someone else is in the picture"
        page = rebase_recap._all_rows(self.data, self.out.parent)
        self.assertEqual(page.count("Detector observations are not confirmed people counts"), 1)
        self.assertIn("<th>Change state</th>", page)
        self.data.update(status="preview", trustedSourceAssessmentPublicationBlocked=True)
        page = rebase_recap._all_rows(self.data, self.out.parent)
        self.assertIn("<th>Provisional change</th>", page)
        self.assertIn("<th>Provisional destination (publication blocked)</th>", page)

    def test_photo_helpers_refuse_non_simple_data(self):
        self.data.pop("normalReport")
        row = self.data["rows"][0]
        for helper in (rebase_recap._thumb, rebase_recap._destination_links):
            with self.subTest(helper=helper.__name__), self.assertRaisesRegex(ValueError, "SIMPLE receipt data only"):
                helper(row, self.data, self.out.parent)

    def test_write_replaces_atomically_without_leaving_temporary_file(self):
        target = self.out.parent / "nested" / "page.html"
        rebase_recap._write(target, "first\n", newline="\n")
        rebase_recap._write(target, "second\n", newline="\n")
        self.assertEqual(target.read_bytes(), b"second\n")
        self.assertFalse(target.with_suffix(".tmp").exists())


class EntryPointTests(unittest.TestCase):
    def test_non_json_argument_is_rejected_with_clear_message(self):
        with tempfile.TemporaryDirectory() as directory:
            run = pathlib.Path(directory) / "run1"
            run.mkdir()
            (run / "run.json").write_text("{}", encoding="utf-8")
            for arguments in ([str(run)], [str(run), "--check"], []):
                with self.subTest(arguments=arguments):
                    stderr = io.StringIO()
                    with mock.patch.object(normal_recap, "main") as delegate, contextlib.redirect_stderr(stderr):
                        self.assertEqual(rebase_recap.main(arguments), 2)
                    delegate.assert_not_called()
                    self.assertIn("expected a SIMPLE receipt JSON", stderr.getvalue())
                    self.assertIn("RUN-DIR with run.json) are retired", stderr.getvalue())
            self.assertEqual(sorted(path.name for path in run.iterdir()), ["run.json"])

    def test_json_receipt_delegates_to_simple_recap(self):
        with mock.patch.object(normal_recap, "main", return_value=7) as delegate:
            self.assertEqual(rebase_recap.main(["RECEIPT.JSON", "--apply"]), 7)
        delegate.assert_called_once_with(["RECEIPT.JSON", "--apply"])

    def test_direct_script_entry_point_supports_launcher_help(self):
        result = subprocess.run(
            [sys.executable, str(pathlib.Path(rebase_recap.__file__).resolve()), "--help"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SIMPLE-RECEIPT.json", result.stdout)
        self.assertIn("--apply", result.stdout)
        self.assertIn("--check", result.stdout)


if __name__ == "__main__":
    unittest.main()
