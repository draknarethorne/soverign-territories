"""Staging moves, hard-linked products and superseded preparation retirement."""
import hashlib
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.art.likeness_library import file_links, metadata, normal_transaction, preparation_retention


ROOT = pathlib.Path(__file__).resolve().parents[4]


class StorageReuseTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp" / "storage-reuse"
        scratch.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temporary.cleanup)
        self.base = pathlib.Path(self.temporary.name)

    def put(self, path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return path

    def test_link_or_copy_links_and_falls_back_to_an_exclusive_copy(self):
        source = self.put(self.base / "a" / "native.png", b"native")
        linked = self.base / "b" / "native.png"
        linked.parent.mkdir()
        self.assertTrue(file_links.link_or_copy(source, linked))
        self.assertTrue(os.path.samefile(source, linked))
        copied = self.base / "b" / "copy.png"
        with mock.patch.object(file_links.os, "link", side_effect=OSError("cross-volume")):
            self.assertFalse(file_links.link_or_copy(source, copied))
        self.assertEqual(copied.read_bytes(), b"native")
        self.assertFalse(os.path.samefile(source, copied))
        with self.assertRaises(FileExistsError):
            file_links.link_or_copy(source, linked)

    def test_consumed_stage_moves_files_and_removes_empty_staging(self):
        root = self.base / "Sovereign Territories Sandbox" / "Working"
        source = self.put(root / "Various" / "gallery" / "arrival.jpg", b"original")
        stage = root / "_reports" / "run" / "publication"
        staged = self.put(stage / "Potentials" / "Owner" / "gallery" / "owner.jpg", b"output")
        identity = os.stat(staged).st_ino
        relative = source.relative_to(root).as_posix()
        journal = normal_transaction.publish(
            root, stage, [relative], journal=stage.parent / "journal.json", bindings={}, profile="lean",
            run_id="consume", expected_sources={relative: metadata.content_sha256(source)},
            disposable_no_backup=True, consume_stage=True,
        )
        live = root / "Potentials" / "Owner" / "gallery" / "owner.jpg"
        self.assertEqual(live.read_bytes(), b"output")
        self.assertEqual(os.stat(live).st_ino, identity)
        self.assertFalse(stage.exists())
        self.assertEqual(normal_transaction.verify(root, journal)["status"], "applied")

    def test_moved_swap_returns_to_staging_when_bytes_differ(self):
        staged = self.put(self.base / "stage" / "owner.jpg", b"output")
        destination = self.put(self.base / "live" / "owner.jpg", b"before")
        with self.assertRaisesRegex(OSError, "copy changed"):
            normal_transaction._replace(staged, destination, "0" * 64, move=True)
        self.assertEqual(staged.read_bytes(), b"output")
        self.assertEqual(destination.read_bytes(), b"before")
        self.assertEqual(list(destination.parent.iterdir()), [destination])

    def test_move_falls_back_to_copy_when_rename_is_unavailable(self):
        staged = self.put(self.base / "stage" / "owner.jpg", b"output")
        destination = self.base / "live" / "owner.jpg"
        checksum = hashlib.sha256(b"output").hexdigest()
        with mock.patch.object(normal_transaction.os, "rename", side_effect=OSError("cross-volume")):
            normal_transaction._replace(staged, destination, checksum, move=True, exclusive=True)
        self.assertEqual(destination.read_bytes(), b"output")
        self.assertTrue(staged.is_file())
        self.assertEqual(list(destination.parent.iterdir()), [destination])

    def _rebase_run(self, root, runs, run_id, *, output=None):
        owner = runs / f"normal-rebase-{run_id}-preview"
        selected = owner / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
        if output is None:
            for name in ("index.html", "manifest.json", "photos/a/control.png", "candidates/a.png"):
                self.put(selected / name, name.encode())
            self.put(owner / "preparation" / "inputs" / "Models" / "A" / "gallery" / "a.jpg", b"frozen")
        receipt = runs / f"normal-rebase-{run_id}.json"
        receipt.write_text(json.dumps({
            "kind": "normal-rebase-receipt", "status": "applied", "runId": run_id, "root": str(root),
            "plan": {"preparationRoot": str(output or selected)},
        }), encoding="utf-8")
        return receipt, selected

    def test_newer_rebase_apply_retires_only_superseded_own_preparation(self):
        root = self.base / "Working"
        runs = root / "_reports" / "runs"
        runs.mkdir(parents=True)
        _old, old = self._rebase_run(root, runs, "old")
        _shared, shared = self._rebase_run(root, runs, "shared")
        current, _unused = self._rebase_run(root, runs, "current", output=shared)
        self._rebase_run(root, runs, "foreign", output=old.parent / "elsewhere")

        results = preparation_retention.retire_superseded(root, current, "rebase")

        self.assertEqual([row["runId"] for row in results], ["old"])
        self.assertEqual(results[0]["removedFiles"], 3)
        self.assertEqual(sorted(path.name for path in old.parents[3].rglob("*") if path.is_file()),
                         ["index.html", "manifest.json"])
        self.assertTrue((old.parents[4] / preparation_retention.MARKER).is_file())
        self.assertTrue((shared / "candidates" / "a.png").is_file())
        self.assertEqual(preparation_retention.retire_superseded(root, current, "rebase"), [])

    def test_import_retirement_keeps_the_latest_batch(self):
        root = self.base / "Working"
        runs = root / "_reports" / "runs"
        receipts = {}
        for run_id in ("first", "second"):
            owner = runs / ("n-" + hashlib.sha256(run_id.encode()).hexdigest()[:16])
            selected = owner / "inputs" / "_reports" / "preparation" / "selected"
            for name in ("index.html", "manifest.json", "photos/a/control.png"):
                self.put(selected / name, name.encode())
            receipts[run_id] = runs / f"normal-import-{run_id}.json"
            receipts[run_id].write_text(json.dumps({
                "kind": "normal-import-receipt", "status": "applied", "runId": run_id, "root": str(root),
                "preparationReport": str(selected / "index.html"),
            }), encoding="utf-8")

        results = preparation_retention.retire_superseded(root, receipts["second"], "import")

        self.assertEqual([(row["runId"], row["removedFiles"]) for row in results], [("first", 1)])
        second = runs / ("n-" + hashlib.sha256(b"second").hexdigest()[:16])
        self.assertTrue((second / "inputs" / "_reports" / "preparation" / "selected" / "photos" / "a"
                         / "control.png").is_file())


if __name__ == "__main__":
    unittest.main()
