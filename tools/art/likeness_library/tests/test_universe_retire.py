import json
import pathlib
import shutil
import tempfile
import unittest

from tools.art.likeness_library import universe_retire as ur

ROOT = pathlib.Path(__file__).resolve().parents[4]


class UniverseRetireTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(dir=ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.lines = []

    def put(self, relative, data=b"x"):
        path = self.tmp / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def universe(self, name, nested=False):
        work = f"{name}/Sovereign Territories Sandbox/Working" if nested else name
        self.put(f"{work}/_reports/library/universe/universe-manifest.json", b"{}")
        self.put(f"{work}/.likeness-library.json", b"catalog")
        self.put(f"{work}/_likeness/centering-pin.json", b"pin")
        self.put(f"{work}/_likeness/general/cache.json", b"cache")
        self.put(f"{work}/_reports/runs/normal-rebase-{name}.json", b"receipt")
        self.put(f"{work}/_reports/runs/console-perf/apply.log", b"log")
        self.put(f"{work}/_reports/runs/normal-rebase-{name}/publication/big.png", b"p" * 50)
        self.put(f"{work}/Models/Ann/gallery/a.png", b"i" * 100)
        return self.tmp / name

    def test_preview_writes_nothing_and_selects_receipts_only(self):
        universe = self.universe("u1", nested=True)
        self.assertEqual(ur.retire(self.tmp, "u1", out=self.lines.append), 0)
        kept = {line.strip()[5:] for line in self.lines if line.strip().startswith("keep ")}
        self.assertEqual(kept, {".likeness-library.json", "_likeness/centering-pin.json",
                                "_reports/library/universe/universe-manifest.json",
                                "_reports/runs/console-perf/apply.log", "_reports/runs/normal-rebase-u1.json"})
        self.assertTrue(universe.is_dir())
        self.assertFalse((self.tmp / ur.KEPT).exists())

    def test_apply_keeps_verified_receipts_then_deletes_and_check_detects_tampering(self):
        universe = self.universe("u1")
        self.assertEqual(ur.retire(self.tmp, "u1", apply=True, out=self.lines.append), 0)
        self.assertFalse(universe.exists())
        kept = self.tmp / ur.KEPT / "u1"
        self.assertEqual((kept / "_reports/runs/normal-rebase-u1.json").read_bytes(), b"receipt")
        record = json.loads((kept / ur.RECEIPT).read_text(encoding="utf-8"))
        self.assertEqual(record["status"], "retired")
        self.assertEqual(record["deleted"]["files"], 8)
        self.assertEqual(ur.check(self.tmp, "u1", out=self.lines.append), 0)
        (kept / "_reports/runs/console-perf/apply.log").write_bytes(b"edited")
        self.assertEqual(ur.check(self.tmp, "u1", out=self.lines.append), 1)

    def test_refuses_non_universe_reserved_names_and_existing_kept_receipts(self):
        self.put("loose/a.png")
        self.universe("u2")
        self.put(f"{ur.KEPT}/u2/old.json")
        for name in ("loose", "u2", "_retired-receipts", "..", "x.universe-source", "missing"):
            self.assertTrue(ur.validate(self.tmp, name), name)
        self.assertEqual(ur.main(["--universes", str(self.tmp), "--name", "loose", "--name", "u2", "--apply"]), 2)
        self.assertTrue((self.tmp / "u2").is_dir())
        self.assertEqual((self.tmp / ur.KEPT / "u2" / "old.json").read_bytes(), b"x")

    def test_refuses_the_current_library(self):
        universe = self.universe("current")
        problems = ur.validate(self.tmp, "current", protected=universe)
        self.assertTrue(problems and "current library" in problems[0], problems)
        self.assertEqual(ur.validate(self.tmp, "current", protected=self.tmp / "other"), [])


if __name__ == "__main__":
    unittest.main()
