"""Clean-preparation input mirroring and fast-preparation publication safety."""
import json
import pathlib
import shutil
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import numpy as np
from PIL import Image, ImageDraw

from tools.art import image_preparation, likeness
from tools.art.likeness_library import clean_preparation, metadata, review_gallery


class CleanPreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = pathlib.Path(self.temp.name) / "Sovereign Territories Sandbox"
        self.source, self.working = self.base / "Source", self.base / "Working"
        self.run = self.working / "_sandbox-state" / "prepared"
        self.run.mkdir(parents=True)
        self.inputs = {}
        for relative in (
            "Angels/Fixed/gallery/fixed_image_123456.jpg",
            "Potentials/Fia/gallery/fia_image_654321.jpg",
            "Various/gallery/incoming_image_345678.jpg",
            "Various/Known Person/gallery/known_image_456789.jpg",
            "Artists/Artist/gallery/art_image_567890.jpg",
        ):
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            image = Image.new("RGB", (640, 960), "black")
            ImageDraw.Draw(image).rectangle((12, 12, 627, 947), fill=(95, 65, 35))
            image.save(path)
            self.inputs[relative] = (path.stat().st_size, metadata.content_sha256(path))
            target = self.working / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        self.layout = {
            "source_root": self.source, "working_root": self.working, "sandbox_root": self.base,
            "manifest_files": self.inputs,
        }
        (self.base / "source-manifest.json").write_text(json.dumps({
            "schemaVersion": 1, "snapshotRoot": "Source", "workingRootAtCreation": "Working",
            "sourceRoot": str(self.base.parent / "Sovereign Territories"),
            "fileCount": len(self.inputs), "totalBytes": sum(value[0] for value in self.inputs.values()),
            "files": [{"path": path, "bytes": value[0], "sha256": value[1]}
                      for path, value in self.inputs.items()],
        }), encoding="utf-8")
        metadata.save_catalog(
            {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []},
            self.working / ".likeness-library.json",
        )
        self.api = SimpleNamespace(
            cw=SimpleNamespace(
                load_cfg=lambda: {}, storage_root=likeness.cw.storage_root,
                photo_key=likeness.cw.photo_key,
                photo_folders=likeness.cw.photo_folders,
            ),
            originals=likeness.originals, nz=likeness.nz, chosen_keys=lambda cfg: set(),
            invent_name=lambda seed, taken: "New Person",
        )
        self.measured = []

        def embed(path):
            self.measured.append(path)
            return {"v": [1., 0.], "faces": 1, "s": .95, "px": 100, "box": [.25, .1, .3, .3]}

        self.embed = embed
        for patch in (
            mock.patch.object(likeness, "Embedder", return_value=self.embed),
            mock.patch.object(review_gallery.likeness, "Embedder", return_value=self.embed),
            mock.patch.object(likeness._Embedder, "load",
                              side_effect=AssertionError("Offline fixtures must never load face models")),
            mock.patch.object(image_preparation.preparation_geometry, "detect_faces",
                              return_value=([[50., 40., 60., 70.]], "Test face")),
            mock.patch.object(image_preparation.pipeline.subjects, "detect",
                              side_effect=self.subject),
            mock.patch.object(image_preparation.pipeline.fill, "fill",
                              side_effect=AssertionError("No clutter in fixture; do not load eraser")),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    @staticmethod
    def subject(image):
        mask = np.zeros((image.height, image.width), dtype=bool)
        mask[35:850, 35:600] = True
        return {"box": [35, 35, 600, 850], "mask": mask, "people": 1, "dropped": 0}

    def test_fast_refuses_linked_output_ancestor_before_writing(self):
        from tools.art.likeness_library import fast_preparation

        output = self.source / "_reports" / "preparation" / "fast"
        with mock.patch("image_preparation.sandbox._is_reparse_point",
                        side_effect=lambda path: pathlib.Path(path).name == "preparation"):
            with self.assertRaisesRegex(ValueError, "refusing linked path"):
                fast_preparation.publish(self.source, output, {}, "lean")
        self.assertFalse(output.parent.exists())

    def test_input_copy_failure_removes_stage_without_publishing_partial_mirror(self):
        with mock.patch.object(clean_preparation.shutil, "copy2", side_effect=OSError("copy failed")):
            with self.assertRaisesRegex(OSError, "copy failed"):
                clean_preparation.prepare(self.layout, self.run)
        self.assertFalse((self.run / "inputs").exists())
        self.assertEqual(list((self.working / "_tmp").iterdir()), [])

    def test_input_mirror_publication_retries_transient_lock(self):
        original = os.rename
        attempts = []

        def rename(source, target):
            if pathlib.Path(target) == self.run / "inputs":
                attempts.append(target)
                if len(attempts) == 1:
                    raise PermissionError("scanner lock")
            return original(source, target)

        with mock.patch.object(metadata.report_assets.os, "rename", side_effect=rename), \
                mock.patch.object(metadata.report_assets.time, "sleep"):
            output, data = clean_preparation.prepare(self.layout, self.run)
        self.assertEqual(len(attempts), 2)
        self.assertEqual(len(data["photos"]), 5)
        self.assertTrue(output.is_dir())

    def test_persistent_mirror_publication_lock_never_publishes_receipt(self):
        with mock.patch.object(metadata.report_assets.os, "rename", side_effect=PermissionError("locked")), \
                mock.patch.object(metadata.report_assets.time, "sleep"):
            with self.assertRaises(PermissionError):
                clean_preparation.prepare(self.layout, self.run)
        self.assertFalse((self.run / "inputs").exists())
        self.assertFalse((self.run / "intake.json").exists())

if __name__ == "__main__":
    unittest.main()
