"""Lossless archive experiment, isolated under ignored repository tmp."""
import contextlib
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import unittest
import uuid
import warnings
import zipfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import library_backup as backup
import library_backup_archive as archive


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.root = backup.ROOT / "tmp" / ("backup-archive-tests-" + uuid.uuid4().hex)
        archive.output_path(self.root)
        self.root.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.root, True)
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)
        self.work = self.root / "work"
        gallery = self.work / "People" / "Example" / "gallery"
        gallery.mkdir(parents=True)
        (gallery / "a.jpg").write_bytes(b"identical image payload")
        (gallery / "b.png").write_bytes(b"identical image payload")
        (self.work / "notes.json").write_bytes(b'{"recovery":"keep exact bytes"}\r\n')
        (self.work / "empty").mkdir()
        for path in self.work.rglob("*"):
            os.utime(path, ns=(1_700_000_000_123456700, 1_700_000_000_123456700))
        os.utime(gallery / "b.png", ns=(1_700_000_000_987654300, 1_700_000_000_987654300))
        self.snapshot = backup.create_backup(self.work, stamp="fixture", apply=True)
        self.bundle = self.root / "bundle"

    def pack(self, kind="hybrid"):
        return archive.pack(self.snapshot, self.bundle, kind=kind, apply=True)

    def reseal(self):
        receipt_path = self.bundle / "receipt.json"
        receipt = json.loads(receipt_path.read_bytes())
        receipt["archiveSha256"] = archive.file_hash(self.bundle / "payload.zip")
        receipt["archiveBytes"] = (self.bundle / "payload.zip").stat().st_size
        receipt.pop("sealSha256")
        receipt["sealSha256"] = archive.sha(archive.canonical(receipt))
        receipt_path.write_bytes(archive.canonical(receipt))

    def rewrite_zip(self, transform):
        path = self.bundle / "payload.zip"
        with zipfile.ZipFile(path) as src:
            members = [(info, src.read(info)) for info in src.infolist()]
        members = transform(members)
        with zipfile.ZipFile(path, "w", allowZip64=True) as dst:
            for info, payload in members:
                dst.writestr(info, payload)
        self.reseal()

    def assert_no_stage(self):
        self.assertFalse(self.bundle.exists())
        self.assertFalse(self.bundle.with_name("bundle.packing").exists())

    def test_roundtrip_exact_snapshot_and_original_restore(self):
        original = archive.inventory(self.snapshot)
        manifest_bytes = (self.snapshot / "manifest.json").read_bytes()
        receipt = self.pack()
        self.assertLess(receipt["metrics"]["uniquePayloads"], receipt["metrics"]["fileCount"])
        self.assertLess(receipt["metrics"]["uniqueBytes"], receipt["metrics"]["logicalBytes"])
        # Independent check must not consult even the original directory.
        shutil.rmtree(self.snapshot)
        checked, index = archive.check_bundle(self.bundle)
        self.assertEqual(receipt, checked)
        self.assertEqual(original, index)
        materialized = self.root / "materialized"
        archive.restore(self.bundle, materialized)
        self.assertFalse(materialized.exists())
        archive.restore(self.bundle, materialized, apply=True)
        self.assertEqual(archive.inventory(materialized), original)
        self.assertEqual((materialized / "manifest.json").read_bytes(), manifest_bytes)
        self.assertTrue(backup.verify_backup(materialized))
        recovered = backup.restore_backup(materialized, self.root / "recovered", apply=True)
        for row in original["files"]:
            if row["path"] == "manifest.json":
                continue
            actual = recovered / row["path"]
            self.assertEqual(archive.file_hash(actual), row["sha256"])
            self.assertEqual(actual.stat().st_mtime_ns, row["mtimeNs"])
        self.assertTrue((materialized / "work-root" / "empty").is_dir())
        with self.assertRaisesRegex(ValueError, "NEW"):
            archive.restore(self.bundle, materialized, apply=True)

    def test_real_regenerable_metadata_and_derivatives_survive(self):
        from PIL import Image
        from likeness_library import derivatives
        work = self.root / "derivative-work"
        source = work / "People" / "Photo" / "gallery" / "source.png"
        source.parent.mkdir(parents=True)
        Image.new("RGB", (80, 120), (70, 95, 160)).save(source)
        derivatives.maintain(source, None, 0, apply=True)
        target = source.parent.parent / derivatives.relative_target(source, "padded")
        expected = target.read_bytes()
        mtime = target.stat().st_mtime_ns
        report = work / "_reports" / "artists"
        report.mkdir(parents=True)
        page = b"generated browser, recover from retained metadata"
        (report / "artists_gallery.html").write_bytes(page)
        report_manifest = {
            "formatVersion": 1, "recipe": "artists-gallery-v1",
            "files": {"artists_gallery.html": archive.sha(page)},
            "inputs": [{"source": source.relative_to(work).as_posix()}],
        }
        (report / "gallery-manifest.json").write_text(json.dumps(report_manifest), encoding="utf-8")
        for full in (False, True):
            with self.subTest(full=full):
                tag = "full" if full else "routine"
                snapshot = backup.create_backup(work, stamp=tag, apply=True, include_regenerable=full)
                manifest = (snapshot / "manifest.json").read_bytes()
                self.assertEqual(len(json.loads(manifest)["regenerable"]), 1)
                self.assertEqual(len(json.loads(manifest)["generatedReports"]), 0 if full else 1)
                bundle = self.root / f"{tag}-bundle"
                archive.pack(snapshot, bundle, apply=True)
                shutil.rmtree(snapshot)
                archive.check_bundle(bundle)
                materialized = archive.restore(bundle, self.root / f"{tag}-materialized", apply=True)
                self.assertEqual((materialized / "manifest.json").read_bytes(), manifest)
                self.assertTrue(backup.verify_backup(materialized))
                recovered = backup.restore_backup(materialized, self.root / f"{tag}-recovered", apply=True)
                restored = recovered / "work-root" / target.relative_to(work)
                self.assertEqual(restored.read_bytes(), expected)
                self.assertEqual(restored.stat().st_mtime_ns, mtime)
                self.assertEqual(json.loads((recovered / "work-root" / "_reports" / "artists" /
                                            "gallery-manifest.json").read_bytes()), report_manifest)
                if full:
                    self.assertEqual((recovered / "work-root" / "_reports" / "artists" /
                                      "artists_gallery.html").read_bytes(), page)

    def test_legacy_snapshot_omits_proven_derivative_and_restores_exactly(self):
        from PIL import Image
        from likeness_library import derivatives

        work = self.root / "legacy-work"
        original = work / "People" / "Photo" / "gallery" / "source.png"
        original.parent.mkdir(parents=True)
        Image.new("RGB", (37, 53), (70, 95, 160)).save(original)
        derivatives.maintain(original, None, 0, apply=True)
        derivative = original.parent.parent / derivatives.relative_target(original, "padded")
        unproven = derivative.parent / "unproven.png"
        unproven.write_bytes(b"edited or unowned")
        edited_original = original.parent / "edited-source.png"
        Image.new("RGB", (43, 61), (90, 50, 20)).save(edited_original)
        derivatives.maintain(edited_original, None, 0, apply=True)
        edited = edited_original.parent.parent / derivatives.relative_target(edited_original, "padded")
        edited.write_bytes(b"edited managed derivative")
        with mock.patch.object(backup, "derivative_omissions", return_value={}):
            snapshot = backup.create_backup(work, stamp="legacy", apply=True)
        original_manifest = (snapshot / "manifest.json").read_bytes()
        derivative_path = "work-root/" + derivative.relative_to(work).as_posix()
        unproven_path = "work-root/" + unproven.relative_to(work).as_posix()
        edited_path = "work-root/" + edited.relative_to(work).as_posix()
        index = archive.inventory(snapshot)
        files = {row["path"]: row for row in index["files"]}
        self.assertEqual(index["recipe"], archive.REGENERATING_RECIPE)
        self.assertEqual([proof["backup"] for proof in index["archiveRegenerable"]], [derivative_path])
        bundle = self.bundle
        snapshot_source = snapshot / "work-root" / original.relative_to(work)
        source_bytes, source_stat = snapshot_source.read_bytes(), snapshot_source.stat()
        build_zip = archive.build_zip

        def build_with_source_drift(*args):
            build_zip(*args)
            snapshot_source.write_bytes(b"changed after proof")

        with mock.patch.object(archive, "build_zip", side_effect=build_with_source_drift):
            with self.assertRaisesRegex(ValueError, "snapshot manifest/payload mismatch"):
                archive.pack(snapshot, bundle, apply=True)
        self.assert_no_stage()
        snapshot_source.write_bytes(source_bytes)
        os.utime(snapshot_source, ns=(source_stat.st_atime_ns, source_stat.st_mtime_ns))
        archive.pack(snapshot, bundle, apply=True)
        with zipfile.ZipFile(bundle / "payload.zip") as packed:
            self.assertNotIn("payload/" + files[derivative_path]["sha256"], packed.namelist())
            self.assertIn("payload/" + files[unproven_path]["sha256"], packed.namelist())
            self.assertIn("payload/" + files[edited_path]["sha256"], packed.namelist())
        self.assertEqual(archive.pack(snapshot, bundle, apply=True)["recipe"], archive.REGENERATING_RECIPE)
        shutil.rmtree(snapshot)
        shutil.rmtree(work)
        self.assertEqual(archive.check_bundle(bundle)[1], index)
        if os.name == "nt":
            result = subprocess.run(
                ["cmd", "/c", str(backup.ROOT / "bin" / "backup-archive.cmd"), "--check", str(bundle)],
                cwd=backup.ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        materialized = archive.restore(bundle, self.root / "legacy-materialized", apply=True)
        self.assertEqual(archive.inventory(materialized), index)
        self.assertEqual((materialized / "manifest.json").read_bytes(), original_manifest)
        self.assertTrue(backup.verify_backup(materialized))
        self.assertEqual((materialized / unproven_path).read_bytes(), b"edited or unowned")
        self.assertEqual((materialized / edited_path).read_bytes(), b"edited managed derivative")
        recovered = backup.restore_backup(materialized, self.root / "legacy-recovered", apply=True)
        archive.recovery_check(materialized, recovered, index)
        self.assertEqual(archive.pack(materialized, self.root / "repacked", apply=False), index)

        def tamper_proof(members):
            rewritten = []
            for info, payload in members:
                if info.filename == "snapshot.json":
                    forged = json.loads(payload)
                    forged["archiveRegenerable"][0]["framing"] = "head"
                    payload = archive.canonical(forged)
                    receipt_path = bundle / "receipt.json"
                    receipt = json.loads(receipt_path.read_bytes())
                    receipt["indexSha256"] = archive.sha(payload)
                    receipt_path.write_bytes(archive.canonical(receipt))
                rewritten.append((info, payload))
            return rewritten

        self.rewrite_zip(tamper_proof)
        with self.assertRaisesRegex(ValueError, "invalid archive derivative proof"):
            archive.check_bundle(bundle)

    def test_legacy_archive_keeps_preparation_dependent_derivative(self):
        from PIL import Image, ImageDraw
        from likeness_library import derivatives, retained_preparation

        work = self.root / "prepared-work"
        original = work / "People" / "Photo" / "gallery" / "source.png"
        original.parent.mkdir(parents=True)
        image = Image.new("RGB", (100, 800), (80, 110, 150))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 740, 99, 756), fill="black")
        draw.rectangle((0, 772, 99, 799), fill="white")
        image.save(original)
        with mock.patch.object(retained_preparation, "source_is_prepared", return_value=True):
            derivatives.maintain(original, None, 0, apply=True)
            output = original.parent.parent / derivatives.relative_target(original, "padded")
            expected = output.read_bytes()
            with mock.patch.object(backup, "derivative_omissions", return_value={}):
                snapshot = backup.create_backup(work, stamp="prepared-legacy", apply=True)
        relative = "work-root/" + output.relative_to(work).as_posix()
        index = archive.inventory(snapshot)
        row = next(row for row in index["files"] if row["path"] == relative)
        self.assertNotIn(relative, {proof["backup"] for proof in index.get("archiveRegenerable", [])})
        archive.pack(snapshot, self.bundle, apply=True)
        with zipfile.ZipFile(self.bundle / "payload.zip") as packed:
            self.assertIn("payload/" + row["sha256"], packed.namelist())
        shutil.rmtree(work)
        materialized = archive.restore(self.bundle, self.root / "prepared-materialized", apply=True)
        self.assertEqual((materialized / relative).read_bytes(), expected)

    def test_existing_v1_archive_of_legacy_derivatives_remains_usable(self):
        from PIL import Image
        from likeness_library import derivatives

        work = self.root / "legacy-v1-work"
        original = work / "People" / "Photo" / "gallery" / "source.png"
        original.parent.mkdir(parents=True)
        Image.new("RGB", (37, 53), (70, 95, 160)).save(original)
        derivatives.maintain(original, None, 0, apply=True)
        with mock.patch.object(backup, "derivative_omissions", return_value={}):
            snapshot = backup.create_backup(work, stamp="legacy-v1", apply=True)
        real_inventory = archive.inventory
        bundle = self.root / "legacy-v1"
        with mock.patch.object(
            archive, "inventory",
            side_effect=lambda path, **kwargs: real_inventory(path, omit_derivatives=False),
        ):
            archive.pack(snapshot, bundle, apply=True)
        self.assertEqual(archive.pack(snapshot, bundle, apply=True)["recipe"], archive.RECIPE)
        restored = archive.restore(bundle, self.root / "legacy-v1-restored", apply=True)
        self.assertTrue(backup.verify_backup(restored))
        recovered = backup.restore_backup(restored, self.root / "legacy-v1-recovered", apply=True)
        archive.recovery_check(restored, recovered, archive.check_bundle(bundle)[1])

    def test_review_derivative_framings_regenerate_from_archive(self):
        from PIL import Image
        from likeness_library import derivatives

        work = self.root / "review-work"
        original = work / "People" / "Photo" / "review" / "source.png"
        original.parent.mkdir(parents=True)
        Image.new("RGB", (640, 960), (70, 95, 160)).save(original)
        # head/chest made before the Review rule (Dec 8) are kept, so their archive regeneration still matters
        with mock.patch.object(derivatives, "review_source", return_value=False):
            derivatives.maintain(original, [.3, .2, .3, .35], 200, apply=True, faces=1)
        paths = [original.parent.parent / derivatives.relative_target(original, framing)
                 for framing in ("padded", "head", "chest")]
        self.assertTrue(all(path.is_file() for path in paths))
        with mock.patch.object(backup, "derivative_omissions", return_value={}):
            snapshot = backup.create_backup(work, stamp="review", apply=True)
        index = archive.inventory(snapshot)
        self.assertEqual(len(index["archiveRegenerable"]), 3)
        bundle = self.root / "review-bundle"
        archive.pack(snapshot, bundle, apply=True)
        shutil.rmtree(snapshot)
        materialized = archive.restore(bundle, self.root / "review-materialized", apply=True)
        for path in paths:
            self.assertEqual(
                (materialized / "work-root" / path.relative_to(work)).read_bytes(), path.read_bytes()
            )

    def test_materialize_reads_unique_archive_payloads_once_in_physical_order(self):
        self.pack()
        _, index = archive.check_bundle(self.bundle)
        reads = []
        copy_payload = archive.copy_payload

        def capture(src, dst, size):
            if isinstance(src, zipfile.ZipExtFile):
                reads.append(src.name)
            return copy_payload(src, dst, size)

        with mock.patch.object(archive, "copy_payload", side_effect=capture):
            restored = archive.restore(self.bundle, self.root / "ordered-materialized", apply=True)
        self.assertEqual(reads, ["payload/" + digest for digest in sorted({
            row["sha256"] for row in index["files"]})])
        self.assertLess(len(reads), len(index["files"]))
        self.assertEqual(archive.inventory(restored), index)

    def test_independent_check_reads_payloads_in_physical_order(self):
        receipt = self.pack()
        _, index = archive.check_bundle(self.bundle)
        reads = []
        real_open = zipfile.ZipFile.open

        def capture(packed, member, *args, **kwargs):
            reads.append(member.filename if isinstance(member, zipfile.ZipInfo) else member)
            return real_open(packed, member, *args, **kwargs)

        with mock.patch.object(zipfile.ZipFile, "open", capture):
            archive.checked_archive(self.bundle / "payload.zip", receipt["indexSha256"], receipt["format"])
        manifest = next(row for row in index["files"] if row["path"] == "manifest.json")
        self.assertEqual(reads, [
            "snapshot.json",
            *["payload/" + digest for digest in sorted({row["sha256"] for row in index["files"]})],
            "payload/" + manifest["sha256"],
        ])

    def test_preview_and_idempotent_repeat(self):
        original = archive.inventory(self.snapshot)
        archive.pack(self.snapshot, self.bundle)
        self.assert_no_stage()
        first = self.pack()
        before = (self.bundle / "payload.zip").stat().st_mtime_ns
        second = self.pack()
        self.assertEqual(first, second)
        self.assertEqual((self.bundle / "payload.zip").stat().st_mtime_ns, before)
        self.assertEqual(archive.inventory(self.snapshot), original)
        with self.assertRaisesRegex(ValueError, "format"):
            self.pack(kind="stored")

    def library_mode(self):
        state = {key: getattr(archive, key) for key in (
            "LIBRARY_ROOT", "MAX_FILES", "MAX_DIRS", "MAX_BYTES",
            "MAX_METADATA", "MAX_ARCHIVE_BYTES")}
        patch = mock.patch.multiple(archive, **state)
        patch.start()
        self.addCleanup(patch.stop)
        archive.configure_library(self.work)
        self.bundle = self.work / "_backup" / "_packed" / "fixture"

    def proofs(self):
        self.pack()
        materialized, recovered = self.root / "materialized", self.root / "recovered"
        archive.restore(self.bundle, materialized, apply=True)
        backup.restore_backup(materialized, recovered, apply=True)
        return materialized, recovered

    def test_library_large_profile_durable_roundtrip_and_explicit_prune(self):
        # Older production manifests have exclude_backup, without newer optional fields.
        path = self.snapshot / "manifest.json"
        manifest = json.loads(path.read_bytes())
        for row in manifest["sources"]:
            row["exclude_backup"] = row.pop("exclude_library_storage")
        for key in ("regenerable", "generatedReports", "configurationReceipt"):
            manifest.pop(key, None)
        path.write_text(json.dumps(manifest), encoding="utf-8")
        latest = backup.create_backup(self.work, stamp="zz-latest", apply=True)
        latest_hash = archive.file_hash(latest / "manifest.json")
        self.library_mode()
        materialized, recovered = self.proofs()
        before = archive.inventory(self.snapshot)
        archive.prune_source(self.snapshot, self.bundle, materialized, recovered)
        self.assertEqual(archive.inventory(self.snapshot), before)
        archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertFalse(self.snapshot.exists())
        self.assertFalse(pathlib.Path(str(self.snapshot) + ".retiring").exists())
        self.assertEqual(archive.file_hash(latest / "manifest.json"), latest_hash)
        self.assertEqual(archive.inventory(materialized), before)
        archive.check_bundle(self.bundle)
        # Completed checks remain independent after disposable recovery proof removal.
        shutil.rmtree(materialized)
        shutil.rmtree(recovered)
        result = archive.prune_source(self.snapshot, self.bundle, materialized, recovered)
        self.assertEqual(result["status"], "complete")
        self.assertTrue(result["permanentDeletionExplicit"])

    def test_derivative_omitting_archive_supports_verified_retirement(self):
        from PIL import Image
        from likeness_library import derivatives

        original = self.work / "People" / "Photo" / "gallery" / "source.png"
        original.parent.mkdir(parents=True)
        Image.new("RGB", (37, 53), (70, 95, 160)).save(original)
        derivatives.maintain(original, None, 0, apply=True)
        with mock.patch.object(backup, "derivative_omissions", return_value={}):
            self.snapshot = backup.create_backup(self.work, stamp="legacy-derivatives", apply=True)
        backup.create_backup(self.work, stamp="zz-latest", apply=True)
        self.library_mode()
        materialized, recovered = self.proofs()
        self.assertEqual(archive.check_bundle(self.bundle)[1]["recipe"], archive.REGENERATING_RECIPE)
        archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertFalse(self.snapshot.exists())
        self.assertTrue(backup.verify_backup(materialized))
        archive.check_bundle(self.bundle)

    def test_existing_v1_derivative_archive_supports_verified_retirement(self):
        from PIL import Image
        from likeness_library import derivatives

        original = self.work / "People" / "Photo" / "gallery" / "source.png"
        original.parent.mkdir(parents=True)
        Image.new("RGB", (37, 53), (70, 95, 160)).save(original)
        derivatives.maintain(original, None, 0, apply=True)
        with mock.patch.object(backup, "derivative_omissions", return_value={}):
            self.snapshot = backup.create_backup(self.work, stamp="legacy-v1", apply=True)
        backup.create_backup(self.work, stamp="zz-latest", apply=True)
        self.library_mode()
        real_inventory = archive.inventory
        with mock.patch.object(
            archive, "inventory",
            side_effect=lambda path, **kwargs: real_inventory(path, omit_derivatives=False),
        ):
            self.pack()
        self.assertEqual(archive.check_bundle(self.bundle)[1]["recipe"], archive.RECIPE)
        materialized, recovered = self.root / "v1-materialized", self.root / "v1-recovered"
        archive.restore(self.bundle, materialized, apply=True)
        backup.restore_backup(materialized, recovered, apply=True)
        archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertFalse(self.snapshot.exists())
        archive.check_bundle(self.bundle)

    def test_library_prune_refuses_only_or_latest_snapshot(self):
        self.library_mode()
        materialized, recovered = self.proofs()
        with self.assertRaisesRegex(ValueError, "newest or sole"):
            archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertTrue(self.snapshot.exists())

    def test_library_prune_refuses_live_reference_and_bad_recovery(self):
        backup.create_backup(self.work, stamp="zz-latest", apply=True)
        self.library_mode()
        materialized, recovered = self.proofs()
        reference = self.work / "_actions" / "active.json"
        reference.parent.mkdir()
        reference.write_text(json.dumps({"backup": str(self.snapshot)}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "live metadata reference"):
            archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        reference.unlink()
        (recovered / "work-root" / "notes.json").write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "recovered bytes"):
            archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertTrue(self.snapshot.exists())

    def test_library_profile_does_not_authorize_active_sources_or_arbitrary_outputs(self):
        self.library_mode()
        with self.assertRaisesRegex(ValueError, "direct library"):
            archive.pack(self.work, self.bundle, apply=True)
        with self.assertRaisesRegex(ValueError, "tmp"):
            archive.output_path(backup.ROOT / "data" / "gallery" / "oops")
        for value in ("relative", self.root):
            with self.assertRaises(ValueError):
                archive.configure_library(value)

    def test_interrupted_permanent_prune_resumes_only_indexed_remaining_files(self):
        backup.create_backup(self.work, stamp="zz-latest", apply=True)
        self.library_mode()
        materialized, recovered = self.proofs()
        unlink = pathlib.Path.unlink
        failed = False

        def interrupt(path, *args, **kwargs):
            nonlocal failed
            if ".retiring" in str(path) and not failed:
                failed = True
                unlink(path, *args, **kwargs)
                raise OSError("injected partial deletion")
            return unlink(path, *args, **kwargs)

        with mock.patch.object(pathlib.Path, "unlink", interrupt):
            with self.assertRaisesRegex(OSError, "partial deletion"):
                archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        retiring = pathlib.Path(str(self.snapshot) + ".retiring")
        self.assertTrue(retiring.exists())
        extra = retiring / "unexpected.txt"
        extra.write_bytes(b"do not delete")
        with self.assertRaisesRegex(ValueError, "unexpected"):
            archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertEqual(extra.read_bytes(), b"do not delete")
        extra.unlink()
        archive.prune_source(self.snapshot, self.bundle, materialized, recovered, apply=True)
        self.assertFalse(retiring.exists())
        archive.check_bundle(self.bundle)

    def test_stored_control_and_hybrid_images(self):
        self.pack()
        receipt, index = archive.check_bundle(self.bundle)
        with zipfile.ZipFile(self.bundle / "payload.zip") as packed:
            for row in index["files"]:
                info = packed.getinfo("payload/" + row["sha256"])
                expected = zipfile.ZIP_DEFLATED if row["path"].endswith(".json") else zipfile.ZIP_STORED
                self.assertEqual(info.compress_type, expected)
        stored = self.root / "stored"
        archive.pack(self.snapshot, stored, kind="stored", apply=True)
        archive.check_bundle(stored)
        with zipfile.ZipFile(stored / "payload.zip") as packed:
            self.assertTrue(all(info.compress_type == zipfile.ZIP_STORED for info in packed.infolist()))
        self.assertEqual(receipt["metrics"], archive.check_bundle(stored)[0]["metrics"])

    def test_corrupt_archive_and_receipt(self):
        self.pack()
        payload = self.bundle / "payload.zip"
        with payload.open("r+b") as stream:
            stream.seek(80)
            byte = stream.read(1)
            stream.seek(80)
            stream.write(bytes([byte[0] ^ 1]))
        with self.assertRaisesRegex(ValueError, "checksum"):
            archive.check_bundle(self.bundle)
        self.reseal()
        with self.assertRaises((ValueError, zipfile.BadZipFile)):
            archive.check_bundle(self.bundle)
        receipt_path = self.bundle / "receipt.json"
        receipt = json.loads(receipt_path.read_bytes())
        receipt["source"] = "changed"
        receipt_path.write_bytes(archive.canonical(receipt))
        with self.assertRaisesRegex(ValueError, "seal"):
            archive.check_bundle(self.bundle)

    def test_extra_missing_duplicate_and_traversal_archive_members(self):
        for variant in ("extra", "missing", "duplicate", "traversal", "case"):
            with self.subTest(variant=variant):
                self.bundle = self.root / ("bundle-" + variant)
                self.pack()
                def change(rows):
                    if variant == "missing":
                        return rows[:-1]
                    if variant == "duplicate":
                        return rows + [rows[-1]]
                    if variant == "case":
                        info, payload = rows[-1]
                        return rows + [(zipfile.ZipInfo(info.filename.upper()), payload)]
                    extra = "../escape" if variant == "traversal" else "unexpected"
                    return rows + [(zipfile.ZipInfo(extra), b"extra")]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    self.rewrite_zip(change)
                with self.assertRaises((ValueError, KeyError)):
                    archive.check_bundle(self.bundle)
                with self.assertRaises((ValueError, KeyError)):
                    archive.restore(self.bundle, self.root / "unsafe-restore", apply=True)
                self.assertFalse((self.root / "unsafe-restore").exists())

    def test_missing_extra_and_unsafe_original_snapshot(self):
        extra = self.snapshot / "extra"
        extra.write_bytes(b"not owned")
        with self.assertRaisesRegex(ValueError, "coverage"):
            self.pack()
        extra.unlink()
        image = next((self.snapshot / "work-root").rglob("a.jpg"))
        image.unlink()
        with self.assertRaisesRegex(ValueError, "mismatch"):
            self.pack()
        self.assert_no_stage()

    def test_unreadable_directory_is_an_error_not_an_incomplete_inventory(self):
        with mock.patch.object(archive.os, "scandir", side_effect=PermissionError("denied directory")):
            with self.assertRaisesRegex(PermissionError, "denied directory"):
                archive.inventory(self.snapshot)

    def test_source_mutation_refuses_atomic_publication(self):
        real = archive.build_zip
        def mutate(*args):
            real(*args)
            path = next((self.snapshot / "work-root").rglob("a.jpg"))
            path.write_bytes(b"changed")
        with mock.patch.object(archive, "build_zip", side_effect=mutate):
            with self.assertRaisesRegex(ValueError, "mismatch|changed"):
                self.pack()
        self.assert_no_stage()

    def test_atomic_build_and_publish_failures_clean_owned_stage(self):
        with mock.patch.object(archive, "build_zip", side_effect=OSError("injected")):
            with self.assertRaisesRegex(OSError, "injected"):
                self.pack()
        self.assert_no_stage()
        with mock.patch.object(archive.os, "rename", side_effect=OSError("publish failure")):
            with self.assertRaisesRegex(OSError, "publish failure"):
                self.pack()
        self.assert_no_stage()
        stage = self.bundle.with_name("bundle.packing")
        stage.mkdir()
        sentinel = stage / "do-not-touch"
        sentinel.write_bytes(b"pre-existing")
        with self.assertRaises(FileExistsError):
            self.pack()
        self.assertEqual(sentinel.read_bytes(), b"pre-existing")

    def test_stream_copy_and_hash_refuse_growth_and_truncation(self):
        for data, size in ((b"too long", 3), (b"short", 20)):
            with self.assertRaisesRegex(ValueError, "grew|truncated"):
                archive.copy_payload(io.BytesIO(data), io.BytesIO(), size)
        path = self.root / "growing"
        path.write_bytes(b"longer than expected")
        with self.assertRaisesRegex(ValueError, "bounded size"):
            archive.file_hash(path, max_bytes=1)

    def test_invalid_manifest_paths_and_recovery_collisions_refused(self):
        manifest_path = self.snapshot / "manifest.json"
        original = json.loads(manifest_path.read_bytes())
        for path in ("../escape", "C:\\escape", "work-root\\CON"):
            manifest = json.loads(json.dumps(original))
            manifest["entries"][0]["backup"] = path
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsafe"):
                self.pack()
        manifest = json.loads(json.dumps(original))
        manifest["regenerable"] = [{
            "backup": "work-root/empty",
            "sourceBackup": "work-root/notes.json",
        }]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "recovery target"):
            self.pack()
        self.assert_no_stage()

    def test_materialize_failure_does_not_publish(self):
        self.pack()
        destination = self.root / "restore-failure"
        with mock.patch.object(backup, "verify_backup", side_effect=OSError("verify failure")):
            with self.assertRaisesRegex(OSError, "verify failure"):
                archive.restore(self.bundle, destination, apply=True)
        self.assertFalse(destination.exists())
        self.assertFalse(destination.with_name("restore-failure.materializing").exists())

    def test_final_path_and_bundle_membership_sealed(self):
        self.pack()
        moved = self.root / "moved"
        shutil.copytree(self.bundle, moved)
        with self.assertRaisesRegex(ValueError, "final path"):
            archive.check_bundle(moved)
        extra = self.bundle / "additional"
        extra.write_bytes(b"extra")
        with self.assertRaisesRegex(ValueError, "membership"):
            archive.check_bundle(self.bundle)
        extra.unlink()
        (self.bundle / "receipt.json").unlink()
        with self.assertRaisesRegex(ValueError, "membership"):
            archive.check_bundle(self.bundle)

    def test_strict_names_case_parent_collisions_and_bounds(self):
        for unsafe in ("../escape", "/absolute", "a//b", "a\\b", "c:x",
                       "CON", "a/NUL.txt", "a.", "a ", "a/\x00x", "a/./b"):
            with self.subTest(name=unsafe), self.assertRaises(ValueError):
                archive.name(unsafe)
        index = archive.inventory(self.snapshot)
        duplicate = dict(index["files"][0])
        duplicate["path"] = duplicate["path"].upper()
        index["files"].append(duplicate)
        with self.assertRaisesRegex(ValueError, "collision|colliding"):
            archive.validate_rows(index)
        with mock.patch.object(archive, "MAX_FILES", 1):
            with self.assertRaisesRegex(ValueError, "bounds"):
                self.pack()
        with mock.patch.object(archive, "MAX_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "bounds"):
                self.pack()
        with mock.patch.object(archive, "MAX_METADATA", 1):
            with self.assertRaisesRegex(ValueError, "manifest"):
                self.pack()
        self.assert_no_stage()

    def test_absolute_ignored_outputs_only_and_overlap(self):
        for unsafe in ("tmp\\relative-bundle", backup.ROOT / "outside-tmp"):
            with self.assertRaisesRegex(ValueError, "absolute|tmp"):
                archive.pack(self.snapshot, unsafe)
        with self.assertRaisesRegex(ValueError, "overlap"):
            archive.pack(self.snapshot, self.snapshot / "nested-bundle")

    def test_archive_central_directory_bound_checked_before_parse(self):
        self.pack()
        with mock.patch.object(archive, "MAX_FILES", 1), \
                mock.patch.object(zipfile, "ZipFile", side_effect=AssertionError("must not parse")):
            with self.assertRaisesRegex(ValueError, "central-directory"):
                archive.check_bundle(self.bundle)

    @unittest.skipUnless(os.name == "nt", "Windows junction ancestor safety")
    def test_linked_source_output_and_bundle_member_refused(self):
        alias = self.root / "junction"
        result = subprocess.run(["cmd", "/c", "mklink", "/J", str(alias), str(self.snapshot)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.addCleanup(os.rmdir, alias)
        with self.assertRaisesRegex(ValueError, "linked/reparse"):
            archive.pack(alias, self.bundle, apply=True)
        with self.assertRaisesRegex(ValueError, "linked/reparse"):
            archive.pack(self.snapshot, alias / "new", apply=True)
        member = self.snapshot / "linked-directory"
        result = subprocess.run(["cmd", "/c", "mklink", "/J", str(member), str(self.work)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.addCleanup(os.rmdir, member)
        with self.assertRaisesRegex(ValueError, "linked/reparse"):
            self.pack()

    @unittest.skipUnless(os.name == "nt", "Windows launcher")
    def test_launcher_preview_apply_check_and_restore(self):
        launcher = str(backup.ROOT / "bin" / "backup-archive.cmd")
        calls = [
            [str(self.snapshot), "--out", str(self.bundle)],
            [str(self.snapshot), "--out", str(self.bundle), "--apply"],
            ["--check", str(self.bundle)],
            ["--restore", str(self.bundle), "--destination", str(self.root / "launcher-restore")],
            ["--restore", str(self.bundle), "--destination", str(self.root / "launcher-restore"), "--apply"],
        ]
        for index, arguments in enumerate(calls):
            result = subprocess.run(["cmd", "/c", launcher, *arguments],
                                    cwd=backup.ROOT, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            if index == 0:
                self.assertFalse(self.bundle.exists())
        self.assertTrue(backup.verify_backup(self.root / "launcher-restore"))


if __name__ == "__main__":
    unittest.main()
