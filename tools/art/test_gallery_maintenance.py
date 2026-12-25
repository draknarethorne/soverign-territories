"""Local maintenance and derivative provenance integration regressions."""
import contextlib
import datetime
import hashlib
import io
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
from PIL import Image  # noqa: E402
import gallery_maintenance as upkeep  # noqa: E402
from likeness_library import actions, derivatives, fictional_relationships, metadata, person_rename, report_assets, review_gallery  # noqa: E402


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="maintenance-", dir=ROOT / "tmp")
        base = pathlib.Path(self.temporary.name)
        self.root = base / "library"
        self.folder = self.root / "Angels" / "Fixed Slot"
        self.gallery = self.folder / "gallery"
        self.gallery.mkdir(parents=True)
        self.photo = self.gallery / "other_image_123.jpg"
        Image.new("RGB", (400, 600), "red").save(self.photo)
        self.original = self.photo.read_bytes()
        self.box = [0.35, 0.2, 0.3, 0.25]
        self.cache = self.root / "cache.json"
        self.cache.write_text(json.dumps({"emb": {
            hashlib.sha1(self.original).hexdigest(): {"box": self.box, "px": 120}
        }}), encoding="utf-8")
        self.catalog = {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}
        (self.root / ".likeness-library.json").write_text(json.dumps(self.catalog), encoding="utf-8")
        self.cfg = upkeep.cw.load_cfg()
        self.cfg["paths"].update({
            "productionRoot": str(self.root),
            "sandboxWorkingRoot": str(base / "Sovereign Territories Sandbox" / "Working"),
            "inputsRoot": str(base / "inputs"),
            "outputRoot": str(base / "outputs"),
            "modelCacheRoot": str(base / "models"),
        })
        self.cfg.update({
            "installsRoot": str(base / "installs"),
            "sharedInput": str(base / "shared-input"),
            "sharedOutput": str(base / "shared-output"),
            "photos": {},
        })

    def tearDown(self):
        self.temporary.cleanup()

    def call(self, *args):
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), contextlib.redirect_stdout(io.StringIO()):
            return upkeep.main(["--root", str(self.root), "--cache", str(self.cache), "--no-reports", *args])

    def tree(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def test_reports_detect_changed_workflow_selection_and_domain_implementation(self):
        baseline = upkeep.report_state(self.root, [self.folder], self.cache, None)
        digest = upkeep.metadata.content_sha256
        for changed in ("cast_workflow.py", "domains.py"):
            def updated(path):
                return "0" * 64 if pathlib.Path(path).name == changed else digest(path)

            with self.subTest(changed=changed), mock.patch.object(upkeep.metadata, "content_sha256", side_effect=updated):
                self.assertNotEqual(baseline, upkeep.report_state(self.root, [self.folder], self.cache, None))

    def test_reports_only_never_runs_photo_housekeeping(self):
        import people_gallery
        import likeness
        from likeness_library import preparation_provenance

        before = self.tree()
        args = ["--root", str(self.root), "--cache", str(self.cache), "--reports-only"]
        output = self.root / "_reports" / "library"

        context = (self.cfg, {}, self.root, None, type("Space", (), {"photos": [], "keys": []})())
        provenance = object()

        def publish(_args, **kwargs):
            self.assertIs(kwargs["context"], context)
            self.assertIs(kwargs["provenance"], provenance)
            self.assertIsNotNone(upkeep.verification_reads.active())
            output.mkdir(parents=True, exist_ok=True)
            for name in ("people_gallery.html", "people_gallery_review.html"):
                (output / name).write_text("report", encoding="utf-8")
            generated = fictional_relationships.publish(self.catalog, output, library_root=self.root)
            report_assets.record(output, generated)
            return 0

        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), \
                mock.patch.object(upkeep.derivatives, "maintain", side_effect=AssertionError("maintenance")), \
                mock.patch.object(upkeep.derivatives, "prune", side_effect=AssertionError("prune")), \
                mock.patch.object(upkeep.library_backup, "create_backup", side_effect=AssertionError("backup")), \
                mock.patch.object(upkeep.originals, "standard_name", side_effect=AssertionError("rename")), \
                mock.patch.object(likeness, "build", return_value=context) as build, \
                mock.patch.object(preparation_provenance, "build_index", return_value=provenance) as index, \
                mock.patch.object(review_gallery, "main", side_effect=publish) as review, \
                mock.patch.object(people_gallery, "main", return_value=0) as overview, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(upkeep.main(args + ["--dry-run"]), 0)
            self.assertEqual(before, self.tree())
            review.assert_not_called()
            self.assertEqual(upkeep.main(args + ["--check"]), 1)
            self.assertEqual(upkeep.main(args + ["--apply"]), 0)
            self.assertEqual(upkeep.main(args + ["--check"]), 0)
            self.assertEqual(upkeep.main(args + ["--apply"]), 0)
            (output / "people_gallery.html").write_text("edited", encoding="utf-8")
            self.assertEqual(upkeep.main(args + ["--check"]), 1)
            self.assertEqual(review.call_count, 2)
            self.assertEqual(overview.call_count, 2)
            self.assertEqual(build.call_count, 2)
            self.assertEqual(index.call_count, 2)
        for relative, payload in before.items():
            self.assertEqual((self.root / relative).read_bytes(), payload)
        self.assertTrue(self.photo.exists())

    def test_check_and_noop_maintenance_require_current_fictional_relationship_report(self):
        output = self.root / "_reports" / "library"
        output.mkdir(parents=True)
        for name in ("people_gallery.html", "people_gallery_review.html"):
            (output / name).write_bytes(b"report")

        def publish_relationships():
            generated = fictional_relationships.publish(self.catalog, output, library_root=self.root)
            report_assets.record(output, generated)

        publish_relationships()
        state = {"inputs": upkeep.report_state(self.root, [self.folder], self.cache, None),
                 "reports": {name: derivatives.digest(output / name)
                             for name in ("people_gallery.html", "people_gallery_review.html")}}
        (output / ".gallery-maintenance-report-state.json").write_text(json.dumps(state), encoding="utf-8")
        args = ["--root", str(self.root), "--cache", str(self.cache)]
        relationship_report = output / fictional_relationships.PAGE
        receipt = output / "people-gallery-manifest.json"
        paths = (relationship_report, receipt)
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), \
                mock.patch.object(upkeep.derivatives, "maintain", return_value=([], [])), \
                mock.patch.object(upkeep.derivatives, "prune", return_value=([], [])), \
                mock.patch.object(upkeep.originals, "standard_name", side_effect=lambda name, *_: name), \
                mock.patch.object(upkeep, "refresh_reports", side_effect=lambda *_: publish_relationships()) as refresh, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(upkeep.main([*args, "--check"]), 0)
            for path in paths:
                with self.subTest(path=path):
                    original = path.read_bytes()
                    path.write_bytes(b"tampered")
                    self.assertEqual(upkeep.main([*args, "--reports-only", "--check"]), 1)
                    self.assertEqual(upkeep.main([*args, "--check"]), 1)
                    path.unlink()
                    self.assertEqual(upkeep.main([*args, "--reports-only", "--check"]), 1)
                    self.assertEqual(upkeep.main([*args, "--check"]), 1)
                    path.write_bytes(original)
                    self.assertEqual(upkeep.main([*args, "--check"]), 0)
            relationship_report.unlink()
            self.assertEqual(upkeep.main([*args, "--apply"]), 0)
            refresh.assert_called_once()
            self.assertEqual(upkeep.main([*args, "--check"]), 0)

    def test_failed_shared_report_build_does_not_publish_success_state(self):
        import likeness
        import people_gallery
        from likeness_library import preparation_provenance

        output = self.root / "_reports" / "library"
        context = (self.cfg, {}, self.root, None, None)

        def first(_args, **_kwargs):
            upkeep.verification_reads.sha256(self.photo)
            return 0

        def second(_args, **_kwargs):
            self.photo.write_bytes(b"tampered during continuous refresh")
            return 0

        with mock.patch.object(likeness, "build", return_value=context), \
                mock.patch.object(preparation_provenance, "build_index"), \
                mock.patch.object(review_gallery, "main", side_effect=first), \
                mock.patch.object(people_gallery, "main", side_effect=second), \
                self.assertRaisesRegex(ValueError, "content changed"):
            upkeep.refresh_reports(self.root, [self.folder], self.cache, None, output)
        self.assertFalse((output / ".gallery-maintenance-report-state.json").exists())
        self.assertIsNone(upkeep.verification_reads.active())

    def test_reports_only_cache_misses_defer_without_models_or_persisting_measurements(self):
        import likeness

        review = self.folder / "review" / "other_image_124.jpg"
        review.parent.mkdir()
        Image.new("RGB", (410, 610), "blue").save(review)
        self.cache.write_text('{"emb": {}}', encoding="utf-8")
        before = {path: path.read_bytes() for path in (self.photo, review, self.cache)}
        output = self.root / "_reports" / "library"
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), \
                mock.patch.object(likeness, "Embedder", side_effect=AssertionError("reports cannot initialize models")), \
                contextlib.redirect_stdout(io.StringIO()):
            upkeep.refresh_reports(self.root, [self.folder], self.cache, None, output)
        self.assertEqual({path: path.read_bytes() for path in before}, before)
        page = (output / "people_gallery_review.html").read_text(encoding="utf-8")
        self.assertIn(self.photo.name, page)
        self.assertIn(review.name, page)
        records = json.loads(page.split('<script id="review-data" type="application/json">', 1)[1].split("</script>", 1)[0])
        self.assertEqual(len(records), 2)
        self.assertTrue(all(record["score"] is None for record in records))

    def test_continuous_and_standalone_reports_are_byte_identical_with_one_build_and_history(self):
        import likeness
        import people_gallery
        from likeness_library import preparation_provenance

        class FixedDateTime(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 11, 6, 12, 0, tzinfo=tz)

        output = self.root / "_reports" / "library"
        args = ["--root", str(self.root), "--cache", str(self.cache), "--out", str(output), "--no-renders"]
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), \
                mock.patch.object(datetime, "datetime", FixedDateTime), \
                mock.patch.object(likeness, "build", wraps=likeness.build) as build, \
                mock.patch.object(preparation_provenance, "build_index",
                                  wraps=preparation_provenance.build_index) as index, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(review_gallery.main(args), 0)
            self.assertEqual(people_gallery.main(args), 0)
            baseline = {path: path.read_bytes() for path in output.rglob("*") if path.is_file()}
            self.assertEqual((build.call_count, index.call_count), (2, 2))
            build.reset_mock()
            index.reset_mock()
            upkeep.refresh_reports(self.root, [self.folder], self.cache, None, output)
            self.assertEqual((build.call_count, index.call_count), (1, 1))
            for path, payload in baseline.items():
                self.assertEqual(path.read_bytes(), payload, str(path))

    def test_reports_only_rejects_housekeeping_options(self):
        for option in ("--no-reports", "--settle-actions", "--preserve-action-undo"):
            with self.subTest(option=option), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit):
                upkeep.main(["--reports-only", option])

    def test_report_freshness_changes_with_reader_code_not_just_library_bytes(self):
        dependency = self.root / "reader.py"
        dependency.write_bytes(b"old reader")
        before = dependency.stat()
        with mock.patch.object(upkeep, "REPORT_IMPLEMENTATION", (dependency,)):
            original = upkeep.report_state(self.root, [self.folder], self.cache, None)
            dependency.write_bytes(b"new reader")
            import os
            os.utime(dependency, ns=(before.st_atime_ns, before.st_mtime_ns))
            changed = upkeep.report_state(self.root, [self.folder], self.cache, None)
            self.assertNotEqual(original, changed)
            dependency.unlink()
            with self.assertRaises(OSError):
                upkeep.report_state(self.root, [self.folder], self.cache, None)

    def test_derivative_framings_publish_one_manifest_and_preserve_partial_progress(self):
        with mock.patch.object(derivatives, "save", wraps=derivatives.save) as save:
            changes, messages = derivatives.maintain(self.photo, self.box, 120, apply=True)
        self.assertEqual(len(changes), 3)
        self.assertEqual(messages, [])
        self.assertEqual(save.call_count, 1)
        for framing in derivatives.KINDS:
            derivatives.verified(self.photo, framing, self.box)
        with mock.patch.object(derivatives, "save", wraps=derivatives.save) as save:
            self.assertEqual(derivatives.maintain(self.photo, self.box, 120, apply=True), ([], []))
            save.assert_not_called()
        other = self.gallery / "other_image_999999.jpg"
        other.write_bytes(self.original)
        render = derivatives.render

        def fail_second(source, framing, box):
            if framing == "head":
                raise OSError("injected render failure")
            return render(source, framing, box)

        with mock.patch.object(derivatives, "render", side_effect=fail_second), \
                self.assertRaisesRegex(OSError, "injected render failure"):
            derivatives.maintain(other, self.box, 120, apply=True)
        derivatives.verified(other, "padded", self.box)
        with self.assertRaisesRegex(ValueError, "Missing maintained head"):
            derivatives.verified(other, "head", self.box)
        changes, messages = derivatives.maintain(other, self.box, 120, apply=True)
        self.assertEqual(len(changes), 2)
        self.assertEqual(messages, [])

    def test_derivative_size_must_match_the_library_marker(self):
        marker = self.root / upkeep.cw.STANDARD_SIZE_MARKER
        self.addCleanup(derivatives._SIZE_MARKERS.clear)
        derivatives._SIZE_MARKERS.clear()
        with mock.patch.object(derivatives, "SIZE", (1248, 1664)):
            with self.assertRaises(derivatives.SizeMismatch):
                derivatives.maintain(self.photo, self.box, 120, apply=True)
            marker.write_text(json.dumps({"standardSize": [1248, 1664]}), encoding="utf-8")
            derivatives._SIZE_MARKERS.clear()
            changes, messages = derivatives.maintain(self.photo, self.box, 120, apply=True)
            # a 375px head crop needs 4.4x at 1664 high: kept only with real detail, and this flat photo has none
            self.assertEqual(len(changes), 2)
            self.assertTrue(messages and all(row.startswith("INFO:") and "would be enlarged" in row for row in messages), messages)
            textured = self.gallery / "textured_image_456.jpg"
            Image.effect_noise((400, 600), 80).convert("RGB").save(textured, quality=95)
            changes, messages = derivatives.maintain(textured, self.box, 120, apply=True)
            self.assertEqual((len(changes), messages), (3, []))
            self.assertTrue(all(pathlib.Path(path).relative_to(self.folder).parts[0] == "1248x1664" for path in changes))
            target, _record = derivatives.verified(self.photo, "padded", self.box)
            with Image.open(target) as image:
                self.assertEqual(image.size, (1248, 1664))
        with self.assertRaises(derivatives.SizeMismatch):
            derivatives.maintain(self.photo, self.box, 120, apply=True)
        self.assertFalse((self.folder / "944x1104").exists())

    def test_any_standard_size_folder_is_a_derivative_root_not_a_seed(self):
        from likeness_library import seeded_folders
        self.assertEqual(upkeep.cw.parse_standard_size("1248x1664"), (1248, 1664))
        with self.assertRaises(ValueError):
            upkeep.cw.parse_standard_size("1248x1644")
        for name in ("944x1104", "1248x1664"):
            self.assertFalse(seeded_folders.is_seed_name(name), name)
        self.assertTrue(seeded_folders.is_seed_name("Mauve Duval"))

    def test_derivative_pixels_preserve_exif_orientation(self):
        source = self.gallery / "oriented.jpg"
        image = Image.new("RGB", (600, 400), "red")
        image.paste("blue", (0, 0, 200, 200))
        exif = Image.Exif()
        exif[274] = 6
        image.save(source, exif=exif)
        from PIL import ImageOps
        with Image.open(source) as raw:
            oriented = ImageOps.exif_transpose(raw).convert("RGB")
        normalized = self.gallery / "normalized.png"
        oriented.save(normalized)
        for framing in derivatives.KINDS:
            with self.subTest(framing=framing):
                actual = derivatives.render_pixels(source, framing, self.box, prepared=False)
                expected = derivatives.render_pixels(normalized, framing, self.box, prepared=True)
                self.assertEqual(actual, expected)

    def test_derivative_pixels_preserve_screenshot_cleanup_and_exclusions(self):
        import screens

        source = self.gallery / "screenshot.png"
        image = Image.new("RGB", (400, 900), (200, 30, 30))
        image.paste((0, 0, 0), (0, 810, 400, 864))
        image.paste((232, 232, 236), (0, 864, 400, 900))
        image.save(source)
        self.assertTrue(screens.is_reel_ui(image))
        box = [0.3, 0.3, 0.2, 0.2]
        x0, y0, x1, y1 = screens.clean_box(image.size)
        width, height = image.size
        clean_box = [(box[0] * width - x0) / (x1 - x0), (box[1] * height - y0) / (y1 - y0),
                     box[2] * width / (x1 - x0), box[3] * height / (y1 - y0)]
        cleaned = self.gallery / "cleaned.png"
        screens.clean(image).save(cleaned)
        for framing in derivatives.KINDS:
            with self.subTest(framing=framing):
                actual = derivatives.render_pixels(source, framing, box, prepared=False)
                expected = derivatives.render_pixels(cleaned, framing, clean_box, prepared=True)
                self.assertEqual(actual, expected)

        under_bar = [0.3, 0.11, 0.2, 0.1]
        self.assertFalse(screens.head_clear(under_bar))
        for framing in ("head", "chest"):
            with self.subTest(framing=framing), self.assertRaises(ValueError):
                derivatives.render_pixels(source, framing, under_bar, prepared=False)
        self.assertEqual(
            derivatives.render_pixels(source, "padded", under_bar, prepared=False),
            derivatives.render_pixels(source, "padded", under_bar, prepared=True),
        )

    def test_preview_and_check_are_read_only_and_apply_is_repeat_safe(self):
        before = self.tree()
        self.assertEqual(self.call("--dry-run"), 0)
        self.assertEqual(self.call("--check"), 1)
        self.assertEqual(before, self.tree())
        self.assertEqual(self.call("--apply"), 0)
        source = self.gallery / "fixed_slot_image_123.jpg"
        self.assertEqual(source.read_bytes(), self.original)
        self.assertFalse(self.photo.exists())
        for framing in ("padded", "head", "chest"):
            target, _ = derivatives.verified(source, framing, self.box)
            with Image.open(target) as image:
                self.assertEqual(image.size, derivatives.SIZE)
        self.assertEqual(self.call("--check"), 0)
        target, _ = derivatives.verified(source, "chest", self.box)
        timestamp = target.stat().st_mtime_ns
        self.assertEqual(self.call("--apply"), 0)
        self.assertEqual(target.stat().st_mtime_ns, timestamp)
        self.assertEqual(self.cache.read_text(encoding="utf-8"), before["cache.json"].decode())

    def test_review_only_and_artist_nested_folders_are_maintained(self):
        review = self.root / "Artists" / "Painter" / "Person" / "review"
        review.mkdir(parents=True)
        photo = review / "different_image_987.jpg"
        photo.write_bytes(self.original)
        self.assertEqual(self.call("--apply"), 0)
        source = review / "person_image_987.jpg"
        self.assertTrue(source.exists())
        target, _ = derivatives.verified(source, "padded")
        self.assertEqual(target.parent.relative_to(source.parent.parent).as_posix(), "944x1104/review/full")
        self.assertEqual(sorted(p.name for p in (source.parent.parent / "944x1104").rglob("*.png")), [target.name],
                         "a Review photo gets only its full version")
        self.assertEqual(self.call("--check"), 0, "the Review rule is not pending work")

    def test_gallery_derivatives_land_in_the_gallery_folder_of_layout_a(self):
        self.assertEqual(self.call("--apply"), 0)
        source = self.gallery / "fixed_slot_image_123.jpg"
        for framing, kind in (("padded", "full"), ("head", "head"), ("chest", "chest")):
            target, _ = derivatives.verified(source, framing, self.box)
            self.assertEqual(target.parent.relative_to(self.folder).as_posix(), f"944x1104/gallery/{kind}")
        self.assertEqual(sorted(derivatives.load(self.folder)["entries"]), sorted(
            f"944x1104/gallery/{kind}/fixed_slot_image_123{suffix}_944x1104.png"
            for kind, suffix in (("full", ""), ("head", "_head"), ("chest", "_chest"))))
        self.assertEqual(upkeep.folders(self.cfg, self.root), [self.folder], "944x1104/gallery is not an identity folder")

    def review_photo(self):
        review = self.folder / "review"
        review.mkdir()
        source = review / "fixed_slot_image_555.jpg"
        Image.new("RGB", (400, 600), (230, 10, 10)).save(source)
        cache = json.loads(self.cache.read_text(encoding="utf-8"))
        cache["emb"][hashlib.sha1(source.read_bytes()).hexdigest()] = {"box": self.box, "px": 120}
        self.cache.write_text(json.dumps(cache), encoding="utf-8")
        return source

    def test_review_photo_gets_only_its_full_version_with_an_informational_reason(self):
        source = self.review_photo()
        changes, messages = derivatives.maintain(source, self.box, 120, apply=True, faces=1)
        self.assertEqual([pathlib.Path(change).relative_to(self.folder).as_posix() for change in changes],
                         ["944x1104/review/full/fixed_slot_image_555_944x1104.png"])
        self.assertEqual(messages, [f"INFO: {source}: {derivatives.REVIEW_REASON}"])
        for framing in ("head", "chest"):
            self.assertEqual(derivatives.expected_unavailability(source, framing, self.box, 120, 1), derivatives.REVIEW_REASON)
            self.assertIsNone(derivatives.expected_unavailability(source, framing, self.box, 120, 1, review_policy=False))
            with self.assertRaisesRegex(ValueError, "Missing maintained"):
                derivatives.verified(source, framing, self.box)
        self.assertIsNone(derivatives.expected_unavailability(source, "padded", self.box, 120, 1))
        self.assertEqual(derivatives.maintain(source, self.box, 120, apply=True, faces=1)[0], [], "repeat-safe")
        output = io.StringIO()
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), contextlib.redirect_stdout(output):
            self.assertEqual(upkeep.main(["--root", str(self.root), "--cache", str(self.cache), "--no-reports", "--apply"]), 0)
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), contextlib.redirect_stdout(output):
            self.assertEqual(upkeep.main(["--root", str(self.root), "--cache", str(self.cache), "--no-reports", "--check"]), 0)
        self.assertIn("0 actionable diagnostic(s)", output.getvalue())

    def test_review_viewer_shows_the_full_version_for_head_and_chest(self):
        source = self.review_photo()
        derivatives.maintain(source, self.box, 120, apply=True, faces=1)
        full, full_key, _ = derivatives.thumbnail(source, "padded", self.box)
        for framing in ("chest", "head"):
            data, key, diagnostic = derivatives.thumbnail(source, framing, self.box, px=120, faces=1)
            self.assertTrue(diagnostic.startswith("INFO: " + derivatives.REVIEW_REASON), diagnostic)
            self.assertIn("full standard-size version", diagnostic)
            with Image.open(io.BytesIO(data)) as image:
                self.assertEqual(image.size, (320, 400))
                red, green, blue = image.convert("RGB").getpixel((160, 200))
            self.assertGreater(red, 180, "the full version's pixels, not the unavailable tile")
            self.assertLess(green, 80)
            self.assertNotEqual(key, full_key)
        photo = type("Photo", (), {"path": source, "box": self.box, "px": 120, "faces": 1, "sha": "not-used"})()
        item = {"folder": "Angels/Fixed Slot", "group": "Angels", "bucket": "Review", "name": source.name,
                "score": None, "state": "Review", "comparison": "not scored", "reason": "", "_photo": photo}
        rendered, _ = review_gallery.write_thumbnails([item], self.root)
        self.assertEqual(rendered[0]["derivativeDiagnostics"], [])
        self.assertTrue(any(derivatives.REVIEW_REASON in value for value in rendered[0]["framingUnavailable"]))
        with Image.open(self.root / rendered[0]["thumbnail"]) as image:
            self.assertGreater(image.convert("RGB").getpixel((160, 200))[0], 180)
        # The full version itself must verify: an edited full copy is a genuine defect, never hidden by the fallback.
        target, _ = derivatives.verified(source, "padded")
        target.write_bytes(b"edited")
        _, _, diagnostic = derivatives.thumbnail(source, "chest", self.box, px=120, faces=1)
        self.assertFalse(diagnostic.startswith("INFO:"), diagnostic)
        self.assertIn("Stale or edited maintained padded", diagnostic)

    def test_existing_verified_review_head_and_chest_are_left_alone(self):
        source = self.review_photo()
        with mock.patch.object(derivatives, "review_source", return_value=False):
            derivatives.maintain(source, self.box, 120, apply=True, faces=1)
        made = {framing: derivatives.verified(source, framing, self.box)[0] for framing in ("head", "chest")}
        stamps = {framing: path.stat().st_mtime_ns for framing, path in made.items()}
        changes, messages = derivatives.maintain(source, self.box, 120, apply=True, faces=1)
        self.assertEqual((changes, messages), ([], []))
        self.assertEqual({framing: path.stat().st_mtime_ns for framing, path in made.items()}, stamps)
        _, _, diagnostic = derivatives.thumbnail(source, "chest", self.box)
        self.assertIsNone(diagnostic, "an existing verified chest is shown as itself")
        self.assertEqual(derivatives.prune(self.folder, self.root, apply=True), ([], []))
        made["chest"].write_bytes(b"hand edited")
        _, messages = derivatives.maintain(source, self.box, 120, apply=True, faces=1)
        self.assertEqual(len(messages), 1)
        self.assertIn("Stale or edited maintained chest remains for a Review photo", messages[0])
        self.assertEqual(made["chest"].read_bytes(), b"hand edited", "never overwritten or deleted")

    def test_a_review_photo_moved_into_the_gallery_gets_head_and_chest(self):
        source = self.review_photo()
        derivatives.maintain(source, self.box, 120, apply=True, faces=1)
        accepted = self.gallery / source.name
        source.replace(accepted)
        changes, messages = derivatives.maintain(accepted, self.box, 120, apply=True, faces=1)
        self.assertEqual(messages, [])
        self.assertEqual(sorted(pathlib.Path(change).relative_to(self.folder).as_posix() for change in changes), [
            "944x1104/gallery/chest/fixed_slot_image_555_chest_944x1104.png",
            "944x1104/gallery/full/fixed_slot_image_555_944x1104.png",
            "944x1104/gallery/head/fixed_slot_image_555_head_944x1104.png"])
        for framing in ("padded", "head", "chest"):
            derivatives.verified(accepted, framing, self.box)
        changes, _ = derivatives.prune(self.folder, self.root, apply=True)
        self.assertEqual([pathlib.Path(change).relative_to(self.folder).as_posix() for change in changes],
                         ["944x1104/review/full/fixed_slot_image_555_944x1104.png"], "the Review copy is archived, not deleted")

    def test_a_derivative_in_the_nov2_layout_is_reported_until_originals_moves_it(self):
        self.assertEqual(self.call("--apply"), 0)
        source = self.gallery / "fixed_slot_image_123.jpg"
        data = derivatives.load(self.folder)
        target, _ = derivatives.verified(source, "chest", self.box)
        old = self.folder / "944x1104" / "chest" / target.name
        old.parent.mkdir(parents=True)
        target.replace(old)
        key = target.relative_to(self.folder).as_posix()
        data["entries"]["944x1104/chest/" + target.name] = data["entries"].pop(key)
        derivatives.save(self.folder, data)
        _, messages = derivatives.prune(self.folder, self.root)
        self.assertEqual(messages, [f"Derivative still in a former layout; run bin\\originals.cmd to move it: {old.resolve()}"])
        import originals
        self.assertEqual(originals.migrate_layout(self.folder, derivatives.SIZE, apply=True), (2, []))
        self.assertEqual(derivatives.verified(source, "chest", self.box)[0], target)
        self.assertEqual(derivatives.prune(self.folder, self.root), ([], []))

    def test_thumbnail_changes_with_recipe_box_or_derivative_and_never_recrops_original(self):
        self.call("--apply")
        source = self.gallery / "fixed_slot_image_123.jpg"
        data, first, diagnostic = derivatives.thumbnail(source, "chest", self.box)
        self.assertIsNone(diagnostic)
        altered = [0.2, 0.2, 0.3, 0.25]
        _, second, diagnostic = derivatives.thumbnail(source, "chest", altered)
        self.assertNotEqual(first, second)
        self.assertIn("Stale", diagnostic)
        photo = type("Photo", (), {"path": source, "box": self.box, "sha": "not-used"})()
        with mock.patch.object(derivatives, "crop_thumbnail", side_effect=AssertionError("original crop")):
            items, _ = review_gallery.write_thumbnails([{"_photo": photo}], self.root)
        self.assertEqual(items[0]["derivativeDiagnostics"], [])
        self.assertEqual((self.root / items[0]["thumbnail"]).read_bytes(), data)

    def test_hand_edited_and_unowned_derivatives_are_preserved_and_backed_up(self):
        target = self.folder / derivatives.relative_target(self.photo, "chest")
        target.parent.mkdir(parents=True)
        target.write_bytes(b"manual image")
        before = target.read_bytes()
        changes, messages = derivatives.maintain(self.photo, self.box, 120, apply=True)
        self.assertTrue(messages)
        self.assertEqual(target.read_bytes(), before)
        backup = upkeep.library_backup.create_backup(self.root, stamp="manual-test")
        self.assertTrue((backup / "work-root" / target.relative_to(self.root)).is_file())
        self.assertTrue(upkeep.library_backup.verify_backup(backup))

    def test_missing_and_unprocessable_faces_are_explicit(self):
        _, messages = derivatives.maintain(self.photo, None, 0, apply=True)
        self.assertEqual(len(messages), 2)
        _, _, diagnostic = derivatives.thumbnail(self.photo, "head", None, px=0, faces=0)
        self.assertIn("INFO: no face detected", diagnostic)
        _, _, diagnostic = derivatives.thumbnail(self.photo, "head", self.box, px=120, faces=1)
        self.assertIn("Missing maintained head", diagnostic)

    def test_quality_exclusions_are_informational_but_stale_derivatives_are_not(self):
        samples = (
            ("small_image_101.jpg", "green", {"faces": 1, "box": [0.35, 0.2, 0.3, 0.1], "px": 56}),
            ("no_face_image_102.jpg", "blue", {"faces": 0, "px": 0}),
            ("short_head_image_103.jpg", "yellow", {"faces": 1, "box": [0.35, 0.2, 0.3, 0.1], "px": 100}),
        )
        cache = json.loads(self.cache.read_text(encoding="utf-8"))
        for name, color, face in samples:
            path = self.gallery / name
            Image.new("RGB", (400, 600), color).save(path)
            cache["emb"][hashlib.sha1(path.read_bytes()).hexdigest()] = face
        self.cache.write_text(json.dumps(cache), encoding="utf-8")

        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(upkeep.main([
                "--root", str(self.root), "--cache", str(self.cache), "--no-reports", "--apply",
            ]), 0)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(upkeep.main([
                    "--root", str(self.root), "--cache", str(self.cache), "--no-reports", "--check",
                ]), 0)
        self.assertIn("5 intentional framing exclusion(s)", output.getvalue())
        self.assertIn("0 actionable diagnostic(s)", output.getvalue())
        self.assertIn("below the 331.2px minimum", output.getvalue())

        current = self.gallery / "fixed_slot_image_123.jpg"
        stale = self.folder / derivatives.relative_target(current, "head")
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.write_bytes(b"unexpected stale output")
        _, messages = derivatives.maintain(current, None, 0, faces=0)
        self.assertTrue(any("Stale maintained head remains" in message for message in messages))
        self.assertFalse(any(message.startswith("INFO:") and "head" in message for message in messages))

    def test_review_gallery_separates_expected_missing_frames_from_derivative_defects(self):
        photo = type("Photo", (), {
            "path": self.photo, "box": None, "px": 0, "faces": 0, "sha": "not-used",
        })()
        derivatives.maintain(self.photo, None, 0, faces=0, apply=True)
        item = {
            "folder": "Angels/Fixed Slot", "group": "Angels", "bucket": "Review",
            "name": self.photo.name, "score": None, "state": "No face",
            "comparison": "not scored", "reason": "No face found", "_photo": photo,
        }
        rendered, _ = review_gallery.write_thumbnails([item], self.root)
        self.assertEqual(rendered[0]["derivativeDiagnostics"], [])
        self.assertTrue(any(value.startswith("head: no face detected")
                            for value in rendered[0]["framingUnavailable"]))

    def test_adopts_only_exact_regeneration_and_preserves_changed_owned_files(self):
        self.assertEqual(self.call("--apply"), 0)
        source = self.gallery / "fixed_slot_image_123.jpg"
        target, _ = derivatives.verified(source, "chest", self.box)
        manifest = derivatives.manifest_path(self.folder)
        manifest.unlink()
        timestamp = target.stat().st_mtime_ns
        changes, messages = derivatives.maintain(source, self.box, 120, apply=True)
        self.assertEqual(len(changes), 3)
        self.assertEqual(messages, [])
        self.assertEqual(target.stat().st_mtime_ns, timestamp)
        target.write_bytes(b"hand edited")
        _, messages = derivatives.maintain(source, self.box, 120, apply=True)
        self.assertIn("Preserved unowned/edited asset", messages[0])
        self.assertEqual(target.read_bytes(), b"hand edited")

    def test_orphan_pruning_is_exact_and_respects_workflow_choices(self):
        self.call("--apply")
        source = self.gallery / "fixed_slot_image_123.jpg"
        target, _ = derivatives.verified(source, "chest", self.box)
        manual = target.parent / "manual_944x1104.png"
        manual.write_bytes(b"manual")
        source.unlink()
        changes, messages = derivatives.prune(
            self.folder, self.root, apply=True, protected_names={target.name.casefold()})
        self.assertEqual(len(changes), 2)
        self.assertIn("workflow-selected", messages[0])
        self.assertTrue(target.is_file())
        self.assertEqual(manual.read_bytes(), b"manual")

    def test_backup_failure_does_not_settle_actions_or_rename(self):
        record = {"type": "person-renamed", "id": "a1", "batchId": "b1"}
        catalog = {**self.catalog, "actions": [record]}
        before = self.tree()
        with mock.patch.object(upkeep.metadata, "load_catalog", return_value=catalog), \
                mock.patch.object(upkeep.library_backup, "create_backup", side_effect=OSError("failed backup")):
            self.assertEqual(self.call("--apply", "--settle-actions"), 2)
        self.assertEqual(self.tree(), before)

    def test_isolated_cache_and_output_must_stay_inside_root(self):
        self.cfg["paths"]["productionRoot"] = str(self.root / "configured-production")
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg):
            self.assertEqual(upkeep.main([
                "--root", str(self.root), "--cache", str(self.root.parent / "cache.json"), "--check"]), 2)
            self.assertEqual(upkeep.main([
                "--root", str(self.root), "--cache", str(self.cache),
                "--out", str(self.root.parent / "reports"), "--check"]), 2)

    def test_actual_launcher_preview_apply_check_and_missing_reports(self):
        import subprocess
        command = [str(ROOT / "bin" / "people-gallery.cmd"), "--root", str(self.root),
                   "--cache", str(self.cache), "--no-reports"]
        before = self.tree()
        preview = subprocess.run([*command, "--dry-run"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
        self.assertEqual(before, self.tree())
        applied = subprocess.run([*command, "--apply"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        checked = subprocess.run([*command, "--check"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(upkeep.main(["--root", str(self.root), "--cache", str(self.cache), "--check"]), 1)

    def test_full_reports_refresh_and_check_share_provenance_without_matching(self):
        import likeness
        cache = json.loads(self.cache.read_text(encoding="utf-8"))
        for face in cache["emb"].values():
            face.update({"faces": 1, "v": [1.0, 0.0, 0.0], "s": 0.9, "t": 1})
        self.cache.write_text(json.dumps(cache), encoding="utf-8")
        arguments = ["--root", str(self.root), "--cache", str(self.cache)]
        with mock.patch.object(upkeep.cw, "load_cfg", return_value=self.cfg), \
                mock.patch.object(likeness, "Embedder", return_value=mock.Mock(spec=[],
                    side_effect=AssertionError("must use the cached detector result"))), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(upkeep.main([*arguments, "--apply"]), 0)
            self.assertEqual(upkeep.main([*arguments, "--check"]), 0)
        report = self.root / "_reports" / "library" / "people_gallery_review.html"
        self.assertIn("thumbnailProvenance", report.read_text(encoding="utf-8"))
        self.assertIn("chest_944x1104", report.read_text(encoding="utf-8"))
        output = report.parent
        self.assertTrue(fictional_relationships.reports_current(output))
        self.assertIn("not biological relationships", (output / fictional_relationships.PAGE).read_text(encoding="utf-8"))
        for name in ("people_gallery.html", "people_gallery_review.html"):
            self.assertIn('href="fictional_relationships.html"', (output / name).read_text(encoding="utf-8"))
        self.assertFalse((self.root / fictional_relationships.DATA_FILE).exists())

    def test_collision_holds_original_names_but_maintains_both_derivatives(self):
        other = self.gallery / "fixed_slot_image_123.jpg"
        other.write_bytes(self.original)
        self.assertEqual(self.call("--dry-run"), 0)
        self.assertEqual(self.call("--apply"), 1)
        self.assertEqual(other.read_bytes(), self.original)
        self.assertEqual(self.photo.read_bytes(), self.original)
        derivatives.verified(self.photo, "chest", self.box)
        derivatives.verified(other, "chest", self.box)
        self.assertEqual(self.call("--check"), 1)
        self.assertEqual(self.call("--apply"), 1)

    def test_non_id_base_collisions_are_explicit_holds_not_destructive_renames(self):
        first, second = self.gallery / "mia_wolfe_base.jpg", self.gallery / "other_person_base.jpg"
        first.write_bytes(self.original)
        second.write_bytes(self.original)
        (self.root / "Prospects" / "Mia Wolfe" / "gallery").mkdir(parents=True)
        (self.root / "Prospects" / "Other Person" / "gallery").mkdir(parents=True)
        self.assertEqual(self.call("--apply"), 1)
        self.assertEqual(first.read_bytes(), self.original)
        self.assertEqual(second.read_bytes(), self.original)
        derivatives.verified(first, "padded")
        derivatives.verified(second, "padded")

    def test_active_action_requires_explicit_settlement_and_undo_points_to_backup(self):
        record = {"type": "person-renamed", "id": "a1", "batchId": "b1"}
        catalog = {**self.catalog, "actions": [record]}
        with mock.patch.object(upkeep.metadata, "load_catalog", return_value=catalog):
            before = self.tree()
            self.assertEqual(self.call("--apply"), 2)
            self.assertEqual(self.tree(), before)
            self.assertEqual(self.call("--apply", "--settle-actions"), 0)
        errors, _, _ = actions.plan_undo(catalog, self.root)
        self.assertIn("explicitly settled", errors[0])
        settlement = upkeep.settled(self.root)["b1"]
        backup = pathlib.Path(settlement["backup"])
        self.assertTrue(upkeep.library_backup.verify_backup(backup))
        self.assertEqual(
            (backup / "work-root" / self.photo.relative_to(self.root)).read_bytes(), self.original)

    def test_real_cast_rename_full_restore_then_exact_action_undo(self):
        history = self.gallery / "z_fixed_slot.txt"
        history.write_text("name: Original Person\n", encoding="utf-8")
        person_id = "person_" + "a" * 32
        self.catalog["people"][person_id] = {
            "id": person_id, "folder": "Angels/Fixed Slot", "displayName": "Fixed Slot",
            "folderHistory": [], "protected": True,
        }
        path = self.root / ".likeness-library.json"
        path.write_text(json.dumps(self.catalog), encoding="utf-8")
        original_tree = person_rename.tree_hash(self.folder)
        decision, reason = person_rename.decision(
            self.root, "Angels/Fixed Slot", person_id, self.catalog["people"][person_id], self.cfg)
        self.assertEqual(reason, "")
        document = {"manifestVersion": 1, "generatedAt": "2026-10-23T14:00:00Z",
                    "source": "people-gallery-review", "actions": [{**decision, "newName": "New Person"}]}
        batch, _ = actions.apply_actions(
            document, self.root, self.catalog, self.cfg, "Various",
            backup_fn=lambda *_: "verified-test-backup",
            save_fn=lambda value: path.write_text(json.dumps(value), encoding="utf-8"))
        self.assertEqual(self.call("--apply"), 2)
        before_held = person_rename.tree_hash(self.folder)
        unaffected = self.root / "Prospects" / "Unaffected" / "gallery"
        unaffected.mkdir(parents=True)
        (unaffected / "other_image_456.jpg").write_bytes(self.original)
        self.assertEqual(self.call("--apply", "--preserve-action-undo"), 1)
        self.assertEqual(person_rename.tree_hash(self.folder), before_held)
        self.assertTrue((unaffected / "unaffected_image_456.jpg").is_file())
        self.assertFalse((self.root / upkeep.SETTLEMENT).exists())
        errors, selected, _ = actions.plan_undo(metadata.load_catalog(path), self.root, cfg=self.cfg)
        self.assertEqual(errors, [])
        self.assertEqual(selected, batch)
        self.assertEqual(self.call("--apply", "--settle-actions"), 0)
        recovery = pathlib.Path(upkeep.settled(self.root)[batch]["backup"]) / "work-root"
        restored = self.root.parent / "restored"
        try:
            materialized = restored.with_name(restored.name + "-snapshot")
            upkeep.library_backup.restore_backup(recovery.parent, materialized, apply=True)
            shutil.move(str(materialized / "work-root"), str(restored))
            shutil.rmtree(materialized)
            restored_catalog = metadata.load_catalog(restored / ".likeness-library.json")
            actions.undo_actions(
                restored_catalog, restored, self.cfg, "Various", batch_id=batch,
                backup_fn=lambda *_: "verified-test-backup",
                save_fn=lambda value: (restored / ".likeness-library.json").write_text(
                    json.dumps(value), encoding="utf-8"))
            self.assertEqual(person_rename.tree_hash(restored / "Angels" / "Fixed Slot"), original_tree)
            self.assertEqual(
                (restored / "Angels" / "Fixed Slot" / "gallery" / self.photo.name).read_bytes(), self.original)
        finally:
            shutil.rmtree(restored, ignore_errors=True)

    def test_backup_omits_only_proven_derivatives_and_restores_exact_tree(self):
        self.assertEqual(self.call("--apply"), 0)
        source = self.gallery / "fixed_slot_image_123.jpg"
        chest, _ = derivatives.verified(source, "chest", self.box)
        chest.write_bytes(b"hand edited")
        manual = chest.parent / "manual_944x1104.png"
        manual.write_bytes(b"manual")
        expected = {p.relative_to(self.root).as_posix(): p.read_bytes()
                    for p in self.root.rglob("*") if p.is_file() and "_backup" not in p.parts}
        backup = upkeep.library_backup.create_backup(self.root, stamp="omission-proof")
        manifest = json.loads((backup / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["regenerable"]), 2)
        self.assertTrue((backup / "work-root" / chest.relative_to(self.root)).is_file())
        self.assertTrue((backup / "work-root" / manual.relative_to(self.root)).is_file())
        destination = self.root / "restored"
        upkeep.library_backup.restore_backup(backup, destination)
        self.assertFalse(destination.exists())
        upkeep.library_backup.restore_backup(backup, destination, apply=True)
        actual = {p.relative_to(destination / "work-root").as_posix(): p.read_bytes()
                  for p in (destination / "work-root").rglob("*") if p.is_file()}
        self.assertEqual(actual, expected)
        with self.assertRaises(ValueError):
            upkeep.library_backup.restore_backup(backup, destination, apply=True)

    def test_full_backup_regenerates_proven_derivatives(self):
        self.assertEqual(self.call("--apply"), 0)
        source = self.gallery / "fixed_slot_image_123.jpg"
        chest, _ = derivatives.verified(source, "chest", self.box)
        chest.write_bytes(b"hand edited")
        expected = {p.relative_to(self.root).as_posix(): p.read_bytes()
                    for p in self.root.rglob("*") if p.is_file() and "_backup" not in p.parts}
        backup = upkeep.library_backup.create_backup(self.root, stamp="full-omission", include_regenerable=True)
        manifest = json.loads((backup / "manifest.json").read_text(encoding="utf-8"))
        self.assertGreater(len(manifest["regenerable"]), 0)
        self.assertEqual((backup / "work-root" / chest.relative_to(self.root)).read_bytes(), b"hand edited")
        for entry in manifest["regenerable"]:
            self.assertFalse((backup / pathlib.PurePath(entry["backup"])).exists())
        destination = self.root / "restored-full"
        upkeep.library_backup.restore_backup(backup, destination, apply=True)
        actual = {p.relative_to(destination / "work-root").as_posix(): p.read_bytes()
                  for p in (destination / "work-root").rglob("*") if p.is_file()}
        self.assertEqual(actual, expected)

    def test_backup_keeps_unknown_recipe_and_fails_if_regeneration_recipe_changes(self):
        self.call("--apply")
        backup = upkeep.library_backup.create_backup(self.root, stamp="recipe-proof")
        with mock.patch.object(derivatives, "RECIPE", "unsupported-next-version"):
            with self.assertRaises(OSError):
                upkeep.library_backup.verify_backup(backup)
            self.assertEqual(upkeep.library_backup.derivative_omissions(self.root), {})

    def test_omitted_source_tampering_refuses_restore_without_publishing_destination(self):
        self.call("--apply")
        backup = upkeep.library_backup.create_backup(self.root, stamp="tampered-source")
        source = backup / "work-root" / "Angels" / "Fixed Slot" / "gallery" / "fixed_slot_image_123.jpg"
        source.write_bytes(b"tampered original")
        destination = self.root / "must-not-exist"
        with self.assertRaises(OSError):
            upkeep.library_backup.restore_backup(backup, destination, apply=True)
        self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
