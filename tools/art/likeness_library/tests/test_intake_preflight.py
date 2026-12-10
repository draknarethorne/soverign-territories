import pathlib
import shutil
import tempfile
import unittest

from PIL import Image

from tools.art.likeness_library import intake_preflight


class IntakePreflightTests(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)

    def put(self, relative, image):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path)
        return path

    def test_reports_cross_person_copies_as_stops_and_refused_images_as_warnings(self):
        shared = self.put("Alice/facebook_1_100.jpg", Image.new("RGB", (20, 20), "red"))
        (self.root / "Bob").mkdir()
        shutil.copy2(shared, self.root / "Bob" / "facebook_1_101.jpg")
        self.put("Bob/facebook_1_102.jpg", Image.new("RGB", (20, 20), "blue"))
        self.put("Bob/facebook_1_103.png", Image.new("RGBA", (20, 20), (0, 0, 0, 10)))
        self.put("_duplicates/Alice/facebook_1_104.jpg", Image.new("RGB", (20, 20), "red"))
        (self.root / "Bob" / "notes.txt").write_text("x")

        report = intake_preflight.preflight(self.root)

        shared_groups = report["stops"]["sharedBytesAcrossPeople"]
        self.assertEqual([group["owners"] for group in shared_groups], [["Alice", "Bob"]])
        self.assertEqual(report["stops"]["sharedIdAcrossPeople"], [])
        self.assertEqual([pathlib.Path(row["path"]).name for row in report["warnings"]["unprocessableHeld"]],
                         ["facebook_1_103.png"])
        self.assertEqual((report["people"], report["images"]), (2, 4))
        self.assertEqual(report["ignoredFiles"].get(".txt"), 1)
        self.assertEqual(intake_preflight.main(["--source", str(self.root), "--limit", "0"]), 1)

        (self.root / "Bob" / "facebook_1_101.jpg").unlink()
        self.assertEqual(intake_preflight.main(["--source", str(self.root), "--limit", "0"]), 0)

        (self.root / "Bob" / "facebook_1_105.jpg").write_bytes(b"not an image")
        report = intake_preflight.preflight(self.root)
        self.assertEqual([pathlib.Path(row["path"]).name for row in report["stops"]["unreadable"]],
                         ["facebook_1_105.jpg"])


if __name__ == "__main__":
    unittest.main()
