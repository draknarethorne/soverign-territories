import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

from tools.art import universe_creation as universe


class UniverseCreationTests(unittest.TestCase):
    def setUp(self):
        scratch = pathlib.Path(__file__).resolve().parents[2] / "tmp"
        self.temporary = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temporary.cleanup)
        self.base = pathlib.Path(self.temporary.name)
        self.parent = self.base / "Sovereign Territories Universes"
        self.parent.mkdir()
        self.source = self.base / "originals"
        self.source.mkdir()
        self.production = self.base / "Production"
        self.production.mkdir()
        self.sandbox = self.base / "Main Sandbox"
        self.sandbox.mkdir()
        self.roots = (self.production, self.sandbox)

    def preview(self, name="example", source=None, library_type="female"):
        return universe.preview(self.parent, name, library_type, source, self.roots)

    def apply(self, plan):
        return universe.apply(plan, plan["planSha256"], self.roots)

    def test_populated_creation_copies_tree_and_preserves_source(self):
        folder = self.source / "Drakness"
        folder.mkdir()
        (folder / "photo.jpg").write_bytes(b"original")
        (folder / "z_molly_duval.txt").write_bytes(b"old history\r\n")
        (folder / "empty").mkdir()
        (self.source / "Various 1").mkdir()
        plan = self.preview(source=self.source)
        self.assertFalse((self.parent / "example").exists())
        result = self.apply(plan)
        intake = pathlib.Path(result["workingRoot"]) / "Intake"
        self.assertEqual((intake / "Drakness" / "photo.jpg").read_bytes(), b"original")
        self.assertEqual((intake / "Drakness" / "z_molly_duval.txt").read_bytes(), b"old history\r\n")
        self.assertTrue((intake / "Drakness" / "empty").is_dir())
        self.assertTrue((intake / "Various 1").is_dir())
        self.assertEqual((folder / "photo.jpg").read_bytes(), b"original")
        self.assertEqual(universe.check(self.parent, "example", self.roots)["status"], "checked")

    def test_empty_creation_supports_later_manual_population(self):
        self.apply(self.preview())
        intake = self.parent / "example" / "Sovereign Territories Sandbox" / "Working" / "Intake"
        (intake / "Manual").mkdir()
        (intake / "Manual" / "photo.jpg").write_bytes(b"user addition")
        result = universe.check(self.parent, "example", self.roots)
        self.assertEqual(result["status"], "checked")
        self.assertEqual(result["additionalFiles"], ["Manual/photo.jpg"])

    def test_created_files_modified_or_deleted_are_reported(self):
        folder = self.source / "Person"
        folder.mkdir()
        (folder / "photo.jpg").write_bytes(b"original")
        self.apply(self.preview(source=self.source))
        copied = self.parent / "example" / "Sovereign Territories Sandbox" / "Working" / "Intake" / "Person" / "photo.jpg"
        copied.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "creation snapshot"):
            universe.check(self.parent, "example", self.roots)
        copied.unlink()
        with self.assertRaisesRegex(ValueError, "creation snapshot"):
            universe.check(self.parent, "example", self.roots)

    def test_source_change_after_preview_is_rejected_without_destination(self):
        folder = self.source / "Person"
        folder.mkdir()
        image = folder / "photo.jpg"
        image.write_bytes(b"before")
        plan = self.preview(source=self.source)
        image.write_bytes(b"after")
        with self.assertRaisesRegex(ValueError, "preview"):
            self.apply(plan)
        self.assertFalse((self.parent / "example").exists())

    def test_apply_requires_matching_preview_digest(self):
        plan = self.preview()
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            universe.apply(plan, "0" * 64, self.roots)
        self.assertFalse((self.parent / "example").exists())

    def test_invalid_inputs_and_existing_destinations_are_rejected(self):
        for value in ("female", "male", "creature", "artist"):
            plan = self.preview(name=value, library_type=value)
            self.apply(plan)
            self.assertEqual(universe.check(self.parent, value, self.roots)["libraryType"], value)
        for value in ("", "unknown"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.preview(library_type=value)
        with self.assertRaises(ValueError):
            self.preview(name="../escape")
        (self.source / "loose.jpg").write_bytes(b"photo")
        with self.assertRaisesRegex(ValueError, "top-level"):
            self.preview(source=self.source)
        (self.source / "loose.jpg").unlink()
        with self.assertRaises(ValueError):
            self.preview(source=self.production)
        self.apply(self.preview())
        with self.assertRaises(FileExistsError):
            self.preview()
        self.assertEqual(universe.check(self.parent, "example", self.roots)["status"], "checked")

    def test_linked_source_entry_is_rejected_before_destination_is_created(self):
        folder = self.source / "Person"
        folder.mkdir()
        original = universe._linked
        with mock.patch.object(universe, "_linked", side_effect=lambda path: path == folder or original(path)):
            with self.assertRaisesRegex(ValueError, "linked"):
                self.preview(source=self.source)
        self.assertFalse((self.parent / "example").exists())

    def test_new_source_file_during_copy_leaves_incomplete_destination(self):
        folder = self.source / "Person"
        folder.mkdir()
        (folder / "photo.jpg").write_bytes(b"photo")
        plan = self.preview(source=self.source)
        original = universe._copy_file

        def copy_then_add(source, destination, expected):
            original(source, destination, expected)
            (folder / "new.jpg").write_bytes(b"new")

        with mock.patch.object(universe, "_copy_file", side_effect=copy_then_add):
            with self.assertRaisesRegex(ValueError, "source changed during creation"):
                self.apply(plan)
        with self.assertRaisesRegex(ValueError, "receipt"):
            universe.check(self.parent, "example", self.roots)

    def test_copy_failure_leaves_explicit_incomplete_destination(self):
        folder = self.source / "Person"
        folder.mkdir()
        (folder / "photo.jpg").write_bytes(b"photo")
        plan = self.preview(source=self.source)
        with mock.patch.object(universe, "_copy_file", side_effect=OSError("copy failed")):
            with self.assertRaisesRegex(OSError, "copy failed"):
                self.apply(plan)
        self.assertTrue((self.parent / "example").is_dir())
        with self.assertRaisesRegex(ValueError, "receipt"):
            universe.check(self.parent, "example", self.roots)
        self.assertEqual((folder / "photo.jpg").read_bytes(), b"photo")

    def test_check_refuses_unsafe_receipt_paths(self):
        self.apply(self.preview())
        receipt = self.parent / "example" / "creation.json"
        payload = json.loads(receipt.read_text(encoding="utf-8"))
        payload["files"] = [{"path": "../outside", "bytes": 1, "sha256": "a" * 64}]
        payload["planSha256"] = universe._plan_digest(payload)
        receipt.write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            universe.check(self.parent, "example", self.roots)

    @unittest.skipUnless(os.name == "nt", "Windows launcher")
    def test_menu_reaches_preview_without_creating_universe(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        steps = [
            (b"Choice: ", b"UC\r\n"),
            (b"Existing Sovereign Territories Universes parent: ", os.fsencode(self.parent) + b"\r\n"),
            (b"New Universe name: ", b"menu-preview\r\n"),
            (b"Library type (female, male, creature, artist): ", b"female\r\n"),
            (b"Source folder (blank for empty): ", b"\r\n"),
            (b"Press any key to continue . . . ", b"x\r\n"),
            (b"Choice: ", b"Q\r\n"),
        ]
        process = subprocess.Popen(
            ["cmd", "/c", str(root / "bin" / "menu.cmd")], cwd=root,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            bufsize=0,
        )
        output = bytearray()

        def dialogue():
            for prompt, answer in steps:
                matched = bytearray()
                while not matched.endswith(prompt):
                    char = process.stdout.read(1)
                    if not char:
                        return
                    output.extend(char)
                    matched.extend(char)
                process.stdin.write(answer)
                process.stdin.flush()
            output.extend(process.stdout.read())

        reader = threading.Thread(target=dialogue, daemon=True)
        reader.start()
        try:
            returncode = process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            self.fail("Universe menu preview did not complete")
        finally:
            reader.join(timeout=2)
            process.stdin.close()
            process.stdout.close()
        self.assertEqual(returncode, 0, bytes(output)[-1000:])
        self.assertIn(b'"previewOnly": true', output)
        self.assertFalse((self.parent / "menu-preview").exists())

    @unittest.skipUnless(os.name == "nt", "Windows launcher")
    def test_launcher_preview_apply_check_and_no_overwrite(self):
        folder = self.source / "Person"
        folder.mkdir()
        (folder / "photo.jpg").write_bytes(b"photo")
        root = pathlib.Path(__file__).resolve().parents[2]
        command = [
            "cmd", "/c", str(root / "bin" / "universe-create.cmd"),
            "--parent", str(self.parent), "--name", "cli",
            "--library-type", "female", "--source", str(self.source),
        ]
        env = dict(os.environ, PATH=str(pathlib.Path(sys.executable).parent) + os.pathsep + os.environ["PATH"])
        result = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True, check=True)
        plan = json.loads(result.stdout)
        self.assertEqual(plan["sourceFolders"], ["Person"])
        self.assertEqual(plan["fileCount"], 1)
        self.assertFalse((self.parent / "cli").exists())
        applied = subprocess.run(
            [*command, "--apply", "--sha256", plan["planSha256"]],
            cwd=root, env=env, text=True, capture_output=True, check=True,
        )
        self.assertTrue(pathlib.Path(json.loads(applied.stdout)["receipt"]).is_file())
        checked = subprocess.run(
            ["cmd", "/c", str(root / "bin" / "universe-create.cmd"),
             "--parent", str(self.parent), "--name", "cli", "--check"],
            cwd=root, env=env, text=True, capture_output=True, check=True,
        )
        self.assertEqual(json.loads(checked.stdout)["status"], "checked")
        repeated = subprocess.run(
            [*command, "--apply", "--sha256", plan["planSha256"]],
            cwd=root, env=env, text=True, capture_output=True, check=False,
        )
        self.assertNotEqual(repeated.returncode, 0)
        self.assertIn("already exists", repeated.stderr)

    @unittest.skipUnless(os.name == "nt" or hasattr(os, "symlink"), "symlinks unavailable")
    def test_linked_source_is_rejected(self):
        target = self.base / "target"
        target.mkdir()
        link = self.source / "linked"
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"cannot create fixture symlink: {error}")
        with self.assertRaisesRegex(ValueError, "linked"):
            self.preview(source=self.source)


if __name__ == "__main__":
    unittest.main()
