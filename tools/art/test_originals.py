#!/usr/bin/env python3
"""The originals tool: names follow the folder, copies are scaled, copies of removed originals are archived. Run: python tools/art/test_originals.py"""
import contextlib
import io
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
try:
    from PIL import Image
except ImportError:  # the tool itself says: pip install pillow
    Image = None
import originals  # noqa: E402
import comfy_workflows as cw  # noqa: E402

CFG = {"standardSize": [94, 110], "photos": {}, "workspaces": {}}


def jpeg(path, size=(60, 30), orientation=None):
    img = Image.new("RGB", size, (0, 0, 255))
    if orientation:
        exif = Image.Exif()
        exif[0x0112] = orientation
        img.save(path, "JPEG", exif=exif)
    else:
        img.save(path, "JPEG")


@unittest.skipIf(Image is None, "Pillow is not installed")
class OriginalsTests(unittest.TestCase):
    def test_selected_framing_keeps_names_unselected_images_and_derivatives(self):
        gallery = self.gallery("Prospects", "Known")
        selected = gallery / "oldprefix_image_123456.jpg"
        other = gallery / "other_image_234567.jpg"
        jpeg(selected)
        jpeg(other)
        derivatives = gallery.parent / "94x110" / "gallery" / "full"
        derivatives.mkdir(parents=True)
        stale = derivatives / "unrelated_94x110.png"
        Image.new("RGB", (94, 110), (1, 2, 3)).save(stale)
        original_hashes = {path.name: path.read_bytes() for path in (selected, other, stale)}

        self.run_tool("--photo-id", "photo:image_123456")

        self.assertTrue((derivatives / "oldprefix_image_123456_94x110.png").is_file())
        self.assertFalse((derivatives / "other_image_234567_94x110.png").exists())
        for path in (selected, other, stale):
            self.assertEqual(path.read_bytes(), original_hashes[path.name])
        self.assertNotIn("OUT OF SYNC", self.run_tool("--photo-id", "photo:image_123456", "--check", apply=False))

    def test_selected_framing_rejects_ambiguous_or_missing_photo_before_writing(self):
        for name in ("One", "Two"):
            jpeg(self.gallery("Prospects", name) / f"{name.lower()}_image_123456.jpg")
        for photo_id in ("photo:image_123456", "photo:image_999999"):
            with self.subTest(photo_id=photo_id), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    self.run_tool("--photo-id", photo_id)
        self.assertFalse(list(self.lib.rglob("*94x110.png")))

    def test_selected_framing_surfaces_renderer_failure(self):
        gallery = self.gallery("Prospects", "Known")
        jpeg(gallery / "known_image_123456.jpg")
        with mock.patch.object(originals, "fit", side_effect=OSError("write failed")):
            with self.assertRaisesRegex(OSError, "selected framing failed"):
                self.run_tool("--photo-id", "photo:image_123456")

    def test_explicit_cleanup_bypass_preserves_native_padding_and_head_framing(self):
        source = self.tmp / "prepared.png"
        Image.new("RGB", (400, 900), (120, 50, 25)).save(source)
        box = [.25, .2, .2, .2]
        with mock.patch.object(originals.screens, "is_reel_ui", return_value=True) as detect, \
                mock.patch.object(originals.screens, "clean", side_effect=AssertionError("no source cleanup")), \
                mock.patch.object(originals.screens, "clean_box", side_effect=AssertionError("no source cleanup")):
            padded = io.BytesIO()
            originals.fit(source, padded, (94, 110), box, cleanup=False)
            head = io.BytesIO()
            self.assertTrue(originals.headshot(source, head, (94, 110), box, cleanup=False))
            detect.assert_not_called()
        with Image.open(padded) as image:
            self.assertEqual(image.size, (94, 110))
        with Image.open(head) as image:
            self.assertEqual(image.size, (94, 110))

    def test_scoped_refresh_only_generates_artist_derivatives_without_retargeting(self):
        general = self.gallery("Prospects", "General")
        artist = self.gallery("Artists/Painter", "Artist")
        jpeg(general / "general_image_1.jpg")
        jpeg(artist / "artist_image_2.jpg")
        before = (general / "general_image_1.jpg").read_bytes()
        cfg = {**CFG, "paths": {"photoRoots": ["Artists"]}}
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(cw, "reconcile_photos") as repoint:
            originals.main(["--root", str(self.lib), "--apply", "--no-repoint", "--no-headshots"],
                           configuration=cfg)
        repoint.assert_not_called()
        self.assertTrue((artist.parent / "94x110/gallery/full/artist_image_2_94x110.png").is_file())
        self.assertFalse((general.parent / "94x110/gallery/full").exists())
        self.assertEqual((general / "general_image_1.jpg").read_bytes(), before)

    def test_scoped_refresh_requires_no_repoint_before_mutating_any_image(self):
        artist = self.gallery("Artists/Painter", "Artist")
        jpeg(artist / "unrenamed_image_2.jpg")
        cfg = {**CFG, "paths": {"photoRoots": ["Artists"]}}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            originals.main(["--root", str(self.lib), "--apply", "--no-headshots"], configuration=cfg)
        self.assertTrue((artist / "unrenamed_image_2.jpg").exists())
        self.assertFalse((artist.parent / "94x110/gallery/full").exists())

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.lib = self.tmp / "lib"
        for r in ("Angels", "Prospects"):
            (self.lib / r).mkdir(parents=True)
        self.patch = mock.patch.object(cw, "load_cfg", lambda: CFG)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def gallery(self, root, name):
        g = self.lib / root / name / "gallery"
        g.mkdir(parents=True, exist_ok=True)
        return g

    def run_tool(self, *args, apply=True, faces=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            originals.main([*(["--apply"] if apply else []), "--root", str(self.lib), "--no-repoint", *([] if faces else ["--no-headshots"]), *args], faces=faces)
        return out.getvalue()

    def test_layout_move_is_rename_only_merges_identical_and_keeps_conflicts(self):
        import json
        folder = self.lib / "Angels" / "Angelica"
        files = {"gallery_944x1104/a_944x1104.png": b"a", "headshot_944x1104/a_head_944x1104.png": b"h",
                 "review_chest_944x1104/r_chest_944x1104.png": b"c", "gallery_944x1104/same_944x1104.png": b"s",
                 "gallery_944x1104/diff_944x1104.png": b"old", "944x1104/full/same_944x1104.png": b"s",
                 "944x1104/full/diff_944x1104.png": b"new", "944x1104/chest/b_chest_944x1104.png": b"bc",
                 "944x1104/review/full/r_944x1104.png": b"rf"}
        for relative, data in files.items():
            (folder / relative).parent.mkdir(parents=True, exist_ok=True)
            (folder / relative).write_bytes(data)
        legacy = folder / ".photo-derivatives.json"
        legacy.write_text(json.dumps({"entries": {"gallery_944x1104/a_944x1104.png": {"source": "gallery/a.jpg"},
                                                  "gallery_944x1104/diff_944x1104.png": {"source": "gallery/diff-old.jpg"}}}), encoding="utf-8")
        current = folder / "944x1104/.photo-derivatives.json"
        current.write_text(json.dumps({"entries": {"944x1104/full/diff_944x1104.png": {"source": "gallery/diff.jpg"},
                                                   "944x1104/chest/b_chest_944x1104.png": {"source": "gallery/b.jpg"},
                                                   "944x1104/review/full/r_944x1104.png": {"source": "review/r.jpg"}}}), encoding="utf-8")
        before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        moved, conflicts = originals.migrate_layout(folder, (944, 1104), apply=False)
        self.assertEqual((moved, len(conflicts)), (9, 1), "a preview counts the moves (7 files, 2 manifests) and the conflict")
        self.assertIn("gallery_944x1104", conflicts[0], "a preview sees the Nov-2 copy that would land first")
        self.assertEqual({p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}, before, "a preview changes nothing")
        moved, conflicts = originals.migrate_layout(folder, (944, 1104), apply=True)
        self.assertEqual(len(conflicts), 1)
        self.assertIn("diff_944x1104.png", conflicts[0])
        self.assertEqual((folder / "944x1104/gallery/full/a_944x1104.png").read_bytes(), b"a")
        self.assertEqual((folder / "944x1104/gallery/head/a_head_944x1104.png").read_bytes(), b"h")
        self.assertEqual((folder / "944x1104/gallery/chest/b_chest_944x1104.png").read_bytes(), b"bc", "the Nov-2 layout moves in")
        self.assertEqual((folder / "944x1104/review/chest/r_chest_944x1104.png").read_bytes(), b"c")
        self.assertEqual((folder / "944x1104/review/full/r_944x1104.png").read_bytes(), b"rf", "review copies stay put")
        self.assertEqual((folder / "944x1104/gallery/full/same_944x1104.png").read_bytes(), b"s")
        self.assertEqual((folder / "944x1104/gallery/full/diff_944x1104.png").read_bytes(), b"new", "an existing different file is never overwritten")
        self.assertEqual(sorted(p.name for p in (folder / "gallery_944x1104").iterdir()), ["diff_944x1104.png"], "the conflicting copy stays put")
        for gone in ("headshot_944x1104", "944x1104/full", "944x1104/chest", "review_chest_944x1104"):
            self.assertFalse((folder / gone).exists(), f"an emptied old folder is removed: {gone}")
        self.assertFalse(legacy.exists())
        manifest = json.loads(current.read_text(encoding="utf-8"))
        self.assertEqual(sorted(manifest["entries"]), sorted([
            "944x1104/gallery/full/a_944x1104.png", "944x1104/gallery/full/diff_944x1104.png",
            "944x1104/gallery/chest/b_chest_944x1104.png", "944x1104/review/full/r_944x1104.png",
            "gallery_944x1104/diff_944x1104.png"]), "manifest keys follow their files; a conflicting file keeps its key")
        self.assertEqual(originals.migrate_layout(folder, (944, 1104), apply=True), (0, conflicts), "a second run changes nothing")

    def test_layout_move_from_the_nov2_layout_rekeys_the_manifest_and_follows_with_readers(self):
        import json
        folder = self.lib / "Angels" / "Angelica"
        for relative in ("944x1104/full/a_944x1104.png", "944x1104/head/a_head_944x1104.png", "944x1104/chest/a_chest_944x1104.png"):
            (folder / relative).parent.mkdir(parents=True, exist_ok=True)
            (folder / relative).write_bytes(relative.encode())
        (folder / "gallery").mkdir()
        (folder / "944x1104/.photo-derivatives.json").write_text(json.dumps({"version": 1, "entries": {
            "944x1104/full/a_944x1104.png": {"framing": "padded"}, "944x1104/head/a_head_944x1104.png": {"framing": "head"}}}), encoding="utf-8")
        cfg = {"standardSize": [944, 1104], "photos": {}, "workspaces": {}, "paths": {"photoRoots": ["Angels"]}}
        self.assertEqual([p.name for _, p in cw.photo_library(cfg, self.lib)], ["a_944x1104.png"], "readers still find an unmoved copy")
        self.assertEqual(originals.migrate_layout(folder, (944, 1104), apply=True), (4, []))
        self.assertEqual(sorted(p.relative_to(folder).as_posix() for p in (folder / "944x1104").rglob("*.png")), [
            "944x1104/gallery/chest/a_chest_944x1104.png", "944x1104/gallery/full/a_944x1104.png", "944x1104/gallery/head/a_head_944x1104.png"])
        manifest = json.loads((folder / "944x1104/.photo-derivatives.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], 1)
        self.assertEqual(sorted(manifest["entries"]), ["944x1104/gallery/full/a_944x1104.png", "944x1104/gallery/head/a_head_944x1104.png"])
        self.assertEqual([p.name for _, p in cw.headshot_library(cfg, self.lib)], ["a_head_944x1104.png"])
        self.assertEqual([name for _, name, _ in cw.photo_folders(cfg, self.lib)], ["Angelica"], "944x1104/gallery is not a person")

    def test_check_reports_the_old_layout_and_a_run_moves_it_without_remaking(self):
        g = self.gallery("Angels", "Angelica")
        jpeg(g / "angelica_image_1.jpg")
        self.run_tool()
        folder = g.parent
        (folder / "gallery_94x110").mkdir()
        copy = folder / "94x110/gallery/full/angelica_image_1_94x110.png"
        copy.replace(folder / "gallery_94x110/angelica_image_1_94x110.png")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(originals.main(["--check", "--root", str(self.lib), "--no-headshots"]), 1)
        self.assertIn("1 scaled copies to move", out.getvalue())
        self.assertIn("0 to make", out.getvalue(), "a copy still in the old folder is not remade")
        again = self.run_tool()
        self.assertIn("MOVED 1 scaled copy into 94x110/", again)
        self.assertIn("0 made", again)
        self.assertEqual(self.names("Angels", "Angelica"), ["angelica_image_1_94x110.png"])
        self.assertFalse((folder / "gallery_94x110").exists())

    def test_headshots_are_the_face_cropped_at_the_standard_shape_and_pruned_with_the_original(self):
        g = self.gallery("Angels", "Angelica")
        Image.new("RGB", (400, 600), (200, 100, 50)).save(g / "angelica_image_1.jpg")
        Image.new("RGB", (400, 600), (50, 100, 200)).save(g / "angelica_image_2.jpg")
        Image.new("RGB", (60, 60), (0, 0, 0)).save(g / "angelica_image_3.jpg")

        class Fake:
            def of(self, path):
                return {"angelica_image_1.jpg": ([0.35, 0.2, 0.3, 0.2], 120), "angelica_image_2.jpg": ([0.35, 0.2, 0.3, 0.2], 30)}.get(path.name, (None, 0))

            def save(self):
                pass
        out = self.run_tool(faces=Fake())
        self.assertEqual(self.names("Angels", "Angelica", "94x110/gallery/head"), ["angelica_image_1_head_94x110.png"], "a tiny face and a photo with no face get none")
        self.assertEqual(cw.image_size(self.lib / "Angels/Angelica/94x110/gallery/head/angelica_image_1_head_94x110.png"), (94, 110))
        self.assertIn("2 skipped", out)
        (g / "angelica_image_1.jpg").unlink()
        self.run_tool(faces=Fake())
        self.assertEqual(self.names("Angels", "Angelica", "94x110/gallery/head"), [])
        self.assertEqual(self.names("Angels", "Angelica", "headshot_94x110_org"), ["angelica_image_1_head_94x110.png"], "kept, not deleted")

    def test_partial_body_photos_do_not_create_retired_frame_inputs(self):
        g = self.gallery("Prospects", "Rhea Ives")
        Image.new("RGB", (400, 600), (200, 30, 30)).save(g / "rhea_ives_image_1.jpg")   # head and shoulders: face 0.3 of the height
        Image.new("RGB", (400, 600), (30, 30, 200)).save(g / "rhea_ives_image_2.jpg")   # full length: face 0.08 of the height

        class Fake:
            def of(self, path):
                return ([0.35, 0.2, 0.3, 0.3] if path.name.endswith("_1.jpg") else [0.45, 0.05, 0.1, 0.08]), 120

            def save(self):
                pass
        out = self.run_tool(faces=Fake())
        self.assertFalse((self.lib / "Prospects/Rhea Ives/frame_94x110").exists())
        self.assertNotIn("frame", out.lower())

    def test_check_says_out_of_sync_until_every_gallery_has_its_copies(self):
        g = self.gallery("Angels", "Angelica")
        Image.new("RGB", (400, 600), (200, 100, 50)).save(g / "angelica_image_1.jpg")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = originals.main(["--check", "--root", str(self.lib), "--no-headshots"])
        self.assertEqual(code, 1, out.getvalue())
        self.assertIn("OUT OF SYNC: 1 scaled copies to make", out.getvalue())
        self.assertEqual(self.names("Angels", "Angelica", "94x110/gallery/full"), [], "a check changes nothing")
        self.run_tool("--no-headshots")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = originals.main(["--check", "--root", str(self.lib), "--no-headshots"])
        self.assertEqual((code, "IN SYNC" in out.getvalue()), (0, True), out.getvalue())

    def test_the_headshot_crop_stays_inside_the_picture_and_keeps_the_shape(self):
        for box in ([0.0, 0.0, 0.2, 0.1], [0.8, 0.9, 0.2, 0.1], [0.1, 0.1, 0.8, 0.8]):
            x0, y0, x1, y1 = originals.headshot_box((400, 600), box, (94, 110))
            self.assertTrue(0 <= x0 < x1 <= 400 and 0 <= y0 < y1 <= 600, (box, (x0, y0, x1, y1)))
            self.assertAlmostEqual((x1 - x0) / (y1 - y0), 94 / 110, delta=0.02)

    def test_archive_old_moves_the_org_folders_into_a_mirrored_archive_and_can_be_undone(self):
        for sub in ("gallery_94x110_org", "headshot_94x110_org", "gallery_org"):
            d = self.lib / "Angels" / "Angelica" / sub
            d.mkdir(parents=True)
            (d / f"a_{sub}.png").write_bytes(b"x")
        out = self.run_tool("--archive-old", apply=False)
        self.assertIn("2 folder(s)", out)
        self.assertTrue((self.lib / "Angels/Angelica/gallery_org").exists(), "a preview moves nothing")
        self.run_tool("--archive-old")
        self.assertEqual(
            [path.name for path in (self.lib / "Angels/Angelica").glob("*_org")],
            ["gallery_org"], "retained originals remain beside the active person",
        )
        retained = self.lib / "Angels/Angelica/gallery_org/a_gallery_org.png"
        self.assertEqual(retained.read_bytes(), b"x")
        self.assertEqual(self.names("Angels", "Angelica", "gallery_94x110_org"), ["a_gallery_94x110_org.png"])
        self.assertFalse((self.lib / "_archive/Angels/Angelica/gallery_org").exists())
        self.run_tool("--undo-archive")
        self.assertTrue((self.lib / "Angels/Angelica/gallery_94x110_org/a_gallery_94x110_org.png").exists())
        self.assertEqual(
            (self.lib / "Angels/Angelica/headshot_94x110_org/a_headshot_94x110_org.png").read_bytes(), b"x",
        )
        self.assertEqual(retained.read_bytes(), b"x")

    def reel(self, path, size=(400, 900)):
        """A picture that looks like a phone screenshot of a Facebook reel: a red picture, the black comment bar and the light navigation bar along the bottom."""
        img = Image.new("RGB", size, (200, 30, 30))
        w, h = size
        img.paste((0, 0, 0), (0, int(h * 0.90), w, int(h * 0.96)))
        img.paste((232, 232, 236), (0, int(h * 0.96), w, h))
        img.save(path)

    def test_a_reel_screenshot_is_cut_down_to_the_picture_and_a_head_under_the_bars_gets_no_headshot(self):
        import screens
        g = self.gallery("Prospects", "Rhea Ives")
        self.reel(g / "rhea_ives_shot_20261010124258.png")
        Image.new("RGB", (400, 900), (200, 30, 30)).save(g / "rhea_ives_shot_20261010124300.png")
        with Image.open(g / "rhea_ives_shot_20261010124258.png") as im:
            self.assertTrue(screens.is_reel_ui(im))
            self.assertEqual(screens.clean(im).size, (352, 545))
        with Image.open(g / "rhea_ives_shot_20261010124300.png") as im:
            self.assertFalse(screens.is_reel_ui(im), "a tall picture without the app's bars is left alone")
        self.assertTrue(screens.head_clear([0.3, 0.3, 0.2, 0.1]))
        self.assertFalse(screens.head_clear([0.3, 0.11, 0.2, 0.1]), "the hairline is under the search bar")

        class Fake:
            def of(self, path):
                return ([0.3, 0.3, 0.2, 0.1], 120) if path.name.endswith("58.png") else ([0.3, 0.11, 0.2, 0.1], 120)

            def save(self):
                pass
        self.run_tool(faces=Fake())
        made = self.lib / "Prospects/Rhea Ives/94x110/gallery/full"
        with Image.open(made / "rhea_ives_shot_20261010124258_94x110.png") as im:
            self.assertEqual(im.size, (94, 110))
            self.assertNotIn((0, 0, 0), {im.getpixel((x, y)) for x in range(0, 94, 6) for y in range(0, 110, 6)}, "no black comment bar in the scaled copy")
        self.assertEqual(self.names("Prospects", "Rhea Ives", "94x110/gallery/head"), ["rhea_ives_shot_20261010124258_head_94x110.png", "rhea_ives_shot_20261010124300_head_94x110.png"], "a head clear of the bars gets one; so does a picture that is not a reel")

    def names(self, root, name, sub="94x110/gallery/full"):
        d = (self.lib / "_archive" if sub.endswith("_org") else self.lib) / root / name / sub
        return sorted(p.name for p in d.iterdir()) if d.is_dir() else []

    def test_names_follow_the_folder(self):
        self.assertEqual(originals.standard_name("facebook_17000_123.jpeg", "angelica"), "angelica_image_123.jpg")
        self.assertEqual(originals.standard_name("various_image_123.JPG", "angelica"), "angelica_image_123.jpg")
        self.assertEqual(originals.standard_name("Screenshot_20260922_114223_Facebook.png", "remiah"), "remiah_shot_20260922114223.png")
        self.assertEqual(originals.standard_name("Screenshot_20260922-114223_Chrome.png", "remiah"), "remiah_shot_20260922114223.png")
        self.assertEqual(originals.standard_name("various_screenshot_20260922_114223.jpg", "remiah"), "remiah_shot_20260922114223.jpg")
        self.assertEqual(originals.standard_name("remiah_shot_20260922114223.jpg", "remiah"), "remiah_shot_20260922114223.jpg", "the convention is stable")
        self.assertEqual(originals.standard_name("Draknara Face Left.png", "draknara"), "draknara_face_left.png")
        self.assertEqual(originals.standard_name("Some Walk.png", "drakness", digest="abcdef12"), "drakness_pic_abcdef12.png")
        self.assertEqual(originals.standard_name("Some Pose.png", "drakness"), "drakness_pose.png")

    def test_shuffling_between_angels_sisters_prospects_and_artists_swaps_only_the_prefix(self):
        known = ["eva_emily", "eva", "azaline", "drakneta", "various"]
        n = lambda name: originals.standard_name(name, "angelica", known)  # noqa: E731
        self.assertEqual(n("azaline_image_7508203306632658676.jpg"), "angelica_image_7508203306632658676.jpg")
        self.assertEqual(n("eva_emily_image_555.jpg"), "angelica_image_555.jpg")
        self.assertEqual(n("drakneta_screenshot_20260918_101800_facebook.jpg"), "angelica_shot_20260918101800.jpg")
        self.assertEqual(n("drakneta_shot_20260918101800.jpg"), "angelica_shot_20260918101800.jpg")
        self.assertEqual(n("azaline_pic_1234abcd.jpg"), "angelica_pic_1234abcd.jpg")
        self.assertEqual(n("azaline_photo_wings.jpg"), "angelica_photo_wings.jpg")
        self.assertEqual(n("eva_emily_pose_1.jpg"), "angelica_pose_1.jpg", "the longest known prefix wins")
        self.assertEqual(n("angelica_image_5.jpg"), "angelica_image_5.jpg", "already right")

    def test_photos_carry_the_z_person_not_the_cast_folder_character(self):
        cast = self.tmp / "Sisters" / "Draknoxa"
        (cast / "gallery").mkdir(parents=True)
        self.assertEqual(originals.person_prefix(cast), "draknoxa", "no z_ file: the folder name is the person")
        (cast / "gallery" / "z_zara_lane.txt").write_text("name: Zara Lane\n", encoding="utf-8")
        self.assertEqual(originals.person_prefix(cast), "zara_lane")
        self.assertEqual(originals.library_prefixes([cast]), ["zara_lane", "draknoxa"])
        known = originals.library_prefixes([cast])
        self.assertEqual(originals.standard_name("draknoxa_image_123.jpg", originals.person_prefix(cast), known), "zara_lane_image_123.jpg")
        self.assertEqual(originals.standard_name("draknoxa_photo_wings.jpg", originals.person_prefix(cast), known), "zara_lane_photo_wings.jpg")

    def test_a_download_with_no_id_gets_one_from_its_bytes_and_keeps_it_when_moved(self):
        self.assertEqual(originals.standard_name("images (3).jpeg", "angelica", [], "1234abcd"), "angelica_pic_1234abcd.jpg")
        self.assertEqual(originals.standard_name("angelica_pic_1234abcd.jpg", "azaline", ["angelica"], "other000"), "azaline_pic_1234abcd.jpg")
        p = self.tmp / "a.jpg"
        jpeg(p, (10, 10))
        q = self.tmp / "b.jpg"
        shutil.copy(p, q)
        self.assertEqual(originals.content_id(p), originals.content_id(q))
        jpeg(q, (12, 10))
        self.assertNotEqual(originals.content_id(p), originals.content_id(q))

    def test_a_download_moved_between_folders_end_to_end(self):
        src = self.gallery("Prospects", "Various") / "download (2).jpg"
        jpeg(src)
        self.run_tool()
        first = self.names("Prospects", "Various", "gallery")
        self.assertEqual(len(first), 1)
        self.assertRegex(first[0], r"^various_pic_[0-9a-f]{8}\.jpg$")
        moved = self.gallery("Angels", "Angelica") / first[0]
        shutil.move(self.lib / "Prospects" / "Various" / "gallery" / first[0], moved)
        self.run_tool()
        now = self.names("Angels", "Angelica", "gallery")
        self.assertEqual(now, [first[0].replace("various_", "angelica_")], "same id, new prefix")
        shutil.move(self.lib / "Angels" / "Angelica" / "gallery" / now[0], self.lib / "Prospects" / "Various" / "gallery" / now[0])
        self.run_tool()
        self.assertEqual(self.names("Prospects", "Various", "gallery"), first, "and back again")

    def test_renaming_a_folder_renames_everything_in_it(self):
        g = self.gallery("Artists", "Pierre")
        jpeg(g / "pierre_image_1.jpg")
        jpeg(g / "pierre_shot_20260101120000.jpg", (30, 30))
        jpeg(g / "pierre_pic_1234abcd.jpg", (20, 30))
        jpeg(g / "pierre_photo_wings.jpg", (22, 30))
        self.run_tool()
        (self.lib / "Artists" / "Pierre").rename(self.lib / "Artists" / "Awesome Fantasy")
        self.run_tool()
        self.assertEqual(self.names("Artists", "Awesome Fantasy", "gallery"),
                         ["awesome_fantasy_image_1.jpg", "awesome_fantasy_photo_wings.jpg", "awesome_fantasy_pic_1234abcd.jpg", "awesome_fantasy_shot_20260101120000.jpg"])
        self.assertEqual(self.names("Artists", "Awesome Fantasy"), [n.replace(".jpg", "_94x110.png") for n in self.names("Artists", "Awesome Fantasy", "gallery")])
        self.assertEqual(len(self.names("Artists", "Awesome Fantasy", "gallery_94x110_org")), 4, "the old-named copies are archived")

    def test_a_shuffle_between_two_angels_renames_for_the_new_folder(self):
        g = self.gallery("Angels", "Azaline")
        jpeg(g / "azaline_image_77.jpg")
        self.gallery("Angels", "Angelica")
        self.run_tool()
        shutil.move(g / "azaline_image_77.jpg", self.lib / "Angels" / "Angelica" / "gallery" / "azaline_image_77.jpg")
        self.run_tool()
        self.assertEqual(self.names("Angels", "Angelica", "gallery"), ["angelica_image_77.jpg"])
        self.assertEqual(self.names("Angels", "Angelica"), ["angelica_image_77_94x110.png"])
        self.assertEqual(self.names("Angels", "Azaline"), [])

    def test_the_same_screenshot_saved_twice_collides_and_a_numbered_copy_is_flagged(self):
        g = self.gallery("Angels", "Angelica")
        jpeg(g / "Screenshot_20260902_203835_Facebook.jpg")
        jpeg(g / "angelica_screenshot_20260902_203835.jpg")
        out = self.run_tool()
        self.assertIn("already used", out, "both spellings make the same name; the second is left alone")
        self.assertEqual(self.names("Angels", "Angelica", "gallery"), ["Screenshot_20260902_203835_Facebook.jpg", "angelica_shot_20260902203835.jpg"])
        jpeg(g / "angelica_image_5.jpg")
        jpeg(g / "angelica_image_5__2.jpg")
        self.assertIn("probably duplicates", self.run_tool())

    def test_a_preview_changes_nothing(self):
        jpeg(self.gallery("Prospects", "Various") / "various_image_1.jpg")
        out = self.run_tool(apply=False)
        self.assertIn("preview", out)
        self.assertEqual(self.names("Prospects", "Various", "gallery"), ["various_image_1.jpg"])
        self.assertEqual(self.names("Prospects", "Various"), [])

    def test_a_moved_original_is_renamed_for_its_new_folder_and_its_old_copy_archived(self):
        src = self.gallery("Prospects", "Various") / "various_image_7.jpg"
        jpeg(src)
        self.run_tool()
        self.assertEqual(self.names("Prospects", "Various"), ["various_image_7_94x110.png"])
        shutil.move(src, self.gallery("Angels", "Angelica") / src.name)
        self.run_tool()
        self.assertEqual(self.names("Angels", "Angelica", "gallery"), ["angelica_image_7.jpg"])
        self.assertEqual(self.names("Angels", "Angelica"), ["angelica_image_7_94x110.png"])
        self.assertEqual(self.names("Prospects", "Various"), [], "the old copy is pruned")
        self.assertEqual(self.names("Prospects", "Various", "gallery_94x110_org"), ["various_image_7_94x110.png"], "and archived, not deleted")

    def test_a_removed_original_prunes_its_copy_and_other_files_stay(self):
        g = self.gallery("Angels", "Angelica")
        jpeg(g / "angelica_image_1.jpg")
        jpeg(g / "angelica_image_2.jpg")
        self.run_tool()
        out_dir = self.lib / "Angels" / "Angelica" / "94x110/gallery/full"
        (out_dir / "notes.txt").write_text("keep", encoding="utf-8")
        (g / "angelica_image_2.jpg").unlink()
        self.run_tool()
        self.assertEqual(self.names("Angels", "Angelica"), ["angelica_image_1_94x110.png", "notes.txt"])
        self.assertEqual(self.names("Angels", "Angelica", "gallery_94x110_org"), ["angelica_image_2_94x110.png"])

    def test_an_emptied_gallery_archives_its_copies(self):
        g = self.gallery("Angels", "Angelica")
        jpeg(g / "angelica_image_1.jpg")
        self.run_tool()
        (g / "angelica_image_1.jpg").unlink()
        self.run_tool()
        self.assertEqual(self.names("Angels", "Angelica"), [])
        self.assertEqual(self.names("Angels", "Angelica", "gallery_94x110_org"), ["angelica_image_1_94x110.png"])

    def test_a_folder_without_a_gallery_is_left_alone(self):
        (self.lib / "Angels" / "Angelica" / "94x110/gallery/full").mkdir(parents=True)
        (self.lib / "Angels" / "Angelica" / "94x110/gallery/full" / "angelica_image_1_94x110.png").write_bytes(b"x")
        self.run_tool()
        self.assertEqual(self.names("Angels", "Angelica"), ["angelica_image_1_94x110.png"])

    def test_two_files_for_one_name_are_reported_not_overwritten(self):
        g = self.gallery("Angels", "Angelica")
        jpeg(g / "Foo Bar.jpg")
        shutil.copy(g / "Foo Bar.jpg", g / "foo-bar.jpg")  # the same picture under two spellings makes the same new name
        out = self.run_tool()
        self.assertIn("already used", out)
        self.assertEqual(len(self.names("Angels", "Angelica", "gallery")), 2)
        self.assertEqual(len(self.names("Angels", "Angelica")), 1)

    def test_the_copy_is_the_standard_size_shape_kept_and_a_second_run_changes_nothing(self):
        jpeg(self.gallery("Angels", "Angelica") / "angelica_image_1.jpg", (60, 30))
        self.run_tool()
        png = self.lib / "Angels" / "Angelica" / "94x110/gallery/full" / "angelica_image_1_94x110.png"
        with Image.open(png) as im:
            self.assertEqual(im.size, (94, 110))
            self.assertEqual(im.getpixel((2, 2)), originals.STUDIO_GREY, "letterboxed on grey")
            blue = im.getpixel((47, 55))  # JPEG is lossy: close to pure blue
            self.assertTrue(blue[0] < 5 and blue[1] < 5 and blue[2] > 250, blue)
        again = self.run_tool()
        self.assertIn("0 made", again)
        self.assertIn("0 renamed", again)

    def test_exif_rotation_is_applied(self):
        jpeg(self.gallery("Angels", "Angelica") / "angelica_image_1.jpg", (60, 30), orientation=6)  # 60x30 turned to 30x60
        self.run_tool()
        png = self.lib / "Angels" / "Angelica" / "94x110/gallery/full" / "angelica_image_1_94x110.png"
        with Image.open(png) as im:
            self.assertEqual(im.getpixel((2, 55)), originals.STUDIO_GREY, "upright: grey at the sides, not top and bottom")

    def test_an_artists_grouped_people_are_named_after_their_own_folder(self):
        g = self.lib / "Artists" / "Pierre" / "Elanore Swift" / "gallery"
        g.mkdir(parents=True)
        jpeg(g / "pierre_image_5.jpg")
        jpeg(self.gallery("Artists", "Pierre") / "pierre_image_6.jpg")
        self.run_tool()
        self.assertEqual(sorted(p.name for p in g.iterdir()), ["elanore_swift_image_5.jpg"])
        self.assertEqual(sorted(p.name for p in (g.parent / "94x110/gallery/full").iterdir()), ["elanore_swift_image_5_94x110.png"])
        self.assertEqual(self.names("Artists", "Pierre", "gallery"), ["pierre_image_6.jpg"], "the artist's own folder keeps its prefix")

    def test_only_limits_the_folders(self):
        jpeg(self.gallery("Angels", "Angelica") / "angelica_image_1.jpg")
        jpeg(self.gallery("Angels", "Remiah") / "remiah_image_1.jpg")
        self.run_tool("--only", "Remiah")
        self.assertEqual(self.names("Angels", "Angelica"), [])
        self.assertEqual(self.names("Angels", "Remiah"), ["remiah_image_1_94x110.png"])


if __name__ == "__main__":
    unittest.main()
