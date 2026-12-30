import json
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

from tools.art.likeness_library import perf_run

ROOT = pathlib.Path(__file__).resolve().parents[4]


class PerfRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(dir=ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, self.tmp)

    def put(self, relative, data):
        path = self.tmp / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def test_plan_pins_workers_on_the_preview_and_apply_reuses_it(self):
        steps = dict(perf_run.plan("u1", self.tmp / "in", self.tmp / "u1", workers=3))
        self.assertEqual(list(steps), ["universe-apply", "universe-check", "preview", "apply",
                                       "receipt-check", "gallery-check"])
        preview = steps["preview"]
        self.assertEqual(preview[preview.index("--preparation-workers") + 1], "3")
        self.assertNotIn("--preparation-workers", steps["apply"])
        for label in ("preview", "apply"):
            self.assertIn("--disposable-no-backup", steps[label])
            self.assertEqual(steps[label][steps[label].index("--run-id") + 1], "u1")

    def test_existing_universe_and_short_memory_stop_the_run(self):
        root = self.tmp / "u1"
        root.mkdir()
        with mock.patch("image_preparation.available_memory_gb", return_value=1.0):
            problems, _free, required = perf_run.preconditions("u1", self.tmp, root, 4)
        self.assertTrue(any("already exists" in row for row in problems))
        self.assertTrue(any(f"need {required:g} GiB" in row for row in problems))

    def test_preserve_logs_copies_once_and_refuses_overwrite(self):
        logs = self.tmp / "logs"
        self.put("logs/apply.log", b"ok")
        perf_run.preserve_logs(logs, self.tmp / "kept")
        self.assertEqual((self.tmp / "kept" / "apply.log").read_bytes(), b"ok")
        self.put("logs/apply.log", b"changed")
        with self.assertRaises(FileExistsError):
            perf_run.preserve_logs(logs, self.tmp / "kept")
        self.assertEqual((self.tmp / "kept" / "apply.log").read_bytes(), b"ok")

    def test_compare_normalizes_run_ids_and_reports_placement_and_byte_changes(self):
        for name, run in (("a", "run-a"), ("b", "run-b")):
            self.put(f"{name}/Models/Ann/gallery/1.jpg", b"one")
            self.put(f"{name}/_duplicates/{run}/2.jpg", b"two")
            self.put(f"{name}/_reports/library/{run}/thumb.png", b"thumb")
            self.put(f"{name}/_processing/Models/Ann/set-{run}/1.png", b"set")
        same = perf_run.compare(self.tmp / "a", "run-a", self.tmp / "b", "run-b")
        self.assertTrue(perf_run.identical(same), same)

        (self.tmp / "b/Models/Ann/gallery/1.jpg").rename(self.tmp / "b/Models/Ann/review-1.jpg")
        self.put("b/_reports/library/run-b/thumb.png", b"other")
        changed = perf_run.compare(self.tmp / "a", "run-a", self.tmp / "b", "run-b")
        self.assertFalse(perf_run.identical(changed))
        self.assertEqual(changed["placementDifferences"],
                         ["Models/Ann/gallery/1.jpg", "Models/Ann/review-1.jpg"])
        self.assertEqual(changed["reportByteDifferences"], ["_reports/library/RUN/thumb.png"])
        with mock.patch.object(perf_run, "universes_root", return_value=self.tmp):
            self.assertEqual(perf_run.main(["compare", "a", "b", "--base-run-id", "run-a",
                                            "--new-run-id", "run-b"]), 1)

    def test_step_durations_sum_phase_log_steps(self):
        runs = self.tmp / "u1" / "_reports" / "runs"
        runs.mkdir(parents=True)
        (runs / "normal-rebase-u1.json").write_text(json.dumps({"plan": {"phaseLog": [
            {"step": "product and workflow staging", "durationSeconds": 10.5},
            {"nested": [{"step": "product and workflow staging", "durationSeconds": 2.0}]},
        ]}}), encoding="utf-8")
        with mock.patch.object(perf_run, "runs_folder", return_value=runs):
            self.assertEqual(perf_run.step_durations(self.tmp / "u1", "u1"),
                             {"product and workflow staging": 12.5})


if __name__ == "__main__":
    unittest.main()
