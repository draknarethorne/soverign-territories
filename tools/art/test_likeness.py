#!/usr/bin/env python3
"""The likeness tool, tested with made-up face vectors (no models, no real photos). Run: python tools/art/test_likeness.py"""
import contextlib
import csv
import io
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
import types
import zlib
from unittest import mock

import numpy as np  # noqa: E402
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import likeness as L  # noqa: E402
import comfy_workflows as cw  # noqa: E402

DIM = 128
COMMON = np.random.default_rng(0).normal(size=DIM)  # the "everyone looks glamorous" part that centring removes
IDENT = {}


def identity(person):
    if person not in IDENT:
        IDENT[person] = np.random.default_rng(zlib.crc32(person.encode())).normal(size=DIM)
    return IDENT[person]


def face(person, i):
    noise = np.random.default_rng(i + 1000).normal(size=DIM) * 0.5
    v = 3 * COMMON + identity(person) + noise
    return v / np.linalg.norm(v)


class Fake:
    """An embedder that reads the person from the file's text ('person|i', or 'person|i|faces')."""

    def __init__(self):
        self.calls = 0

    def __call__(self, path):
        self.calls += 1
        parts = pathlib.Path(path).read_text().split("|")
        person, i = parts[0], parts[1]
        if person == "noface":
            return {"faces": 0}
        return {"faces": int(parts[2]) if len(parts) > 2 else 1, "s": 0.95, "f2": float(parts[3]) if len(parts) > 3 else (0.8 if len(parts) > 2 and int(parts[2]) > 1 else 0), "v": [float(x) for x in face(person, int(i))], "box": [0.2, 0.2, 0.4, 0.4], "px": 20 if person.startswith("tiny") else 200}


CFG = {"standardSize": [94, 110], "photos": {}, "workspaces": {}}


class LikenessTests(unittest.TestCase):
    def test_domain_state_path_defaults_to_configured_likeness_root(self):
        config = {**self.cfg, "storageRoots": {**self.cfg["storageRoots"], "likeness": "_embeddings"}}
        with mock.patch.object(L.domains.cw, "load_cfg", return_value=config), L.domains.activate("artists"):
            path = L.domains.state_path(self.lib, "cache.json")
        self.assertEqual(path, self.lib / "_embeddings" / "artists" / "cache.json")

    def test_cli_is_the_general_domain_and_excludes_artists(self):
        self.add("Prospects", "General Person", "g", 3)
        self.add("Artists/Painter", "Artist Person", "a", 3)
        general = self.run_tool("names")
        self.assertIn("Prospects/General Person", general)
        self.assertNotIn("Artists/Painter", general)
        self.assertTrue((self.lib / "_likeness/general/cache.json").is_file())
        self.assertFalse((self.lib / "_likeness/artists").exists())
        self.assertIsNone(L.domains.CURRENT.get(), "domain never leaks into subsequent tools/tests")

    def test_artist_centering_is_independent_of_general_population_and_old_cache_mean(self):
        self.add("Artists/Painter", "One", "one", 3)
        self.add("Artists/Painter", "Two", "two", 3)
        args = types.SimpleNamespace(root=str(self.lib), cache=None, policy=None, embedder=self.fake)
        with L.domains.activate("artists"):
            cfg, _, _, _, first = L.build(args)
            self.add("Sisters", "Unrelated", "different", 12)
            _, _, _, _, second = L.build(args)
            np.testing.assert_array_equal(first.mean, second.mean)
            self.assertEqual(cfg["paths"]["photoRoots"], ["Artists"])
            cache_path = self.lib / "stale.json"
            cache_path.write_text(json.dumps({"centeringMean": [999] * DIM, "centeringDomain": "general"}))
            args.cache = str(cache_path)
            _, _, _, _, third = L.build(args)
            np.testing.assert_array_equal(first.mean, third.mean)

    def test_domain_configuration_does_not_mutate_workspace_configuration(self):
        original = {"paths": {"photoRoots": ["Sisters", "Artists", "Various"]}, "photos": {"Example": "chosen.png"}}
        before = json.dumps(original)
        with L.domains.activate("general"):
            cfg = L.domains.configuration(original, cw.PHOTO_ROOTS)
            self.assertEqual(cfg["paths"]["photoRoots"], ["Sisters", "Various"])
        self.assertEqual(json.dumps(original), before)
        with L.domains.activate("artists"):
            self.assertEqual(L.domains.configuration(original, cw.PHOTO_ROOTS)["paths"]["photoRoots"], ["Artists"])
        for domain in ("general", "artists"):
            with L.domains.activate(domain):
                for prefix in ("", "_junk/", "_archive/", "_retired/", "_retired/photos/"):
                    self.assertEqual(L.domains.includes(prefix + "Artists/Painter/Person"), domain == "artists")
                    self.assertEqual(L.domains.includes(prefix + "Prospects/Person"), domain == "general")

    def test_force_does_not_bypass_domain_write_guard(self):
        self.add("Artists/Painter", "Artist", "a")
        source = next((self.lib / "Artists/Painter/Artist/gallery").glob("*.jpg"))
        photo = L.Photo(source, "Artists", "Painter/Artist", "sha", {})
        cache = L.Cache(self.tmp / "cache.json")
        with L.domains.activate("general"):
            with self.assertRaisesRegex(ValueError, "general likeness cannot access"):
                L.execute([L.Move(photo, "Prospects/General", "forced", force=True)], self.lib, True, cache)
        with L.domains.activate("artists"):
            with self.assertRaisesRegex(ValueError, "artists likeness cannot access"):
                L.execute([L.Move(photo, "Prospects/General", "forced", force=True)], self.lib, True, cache)
        self.assertTrue(source.exists())
        self.assertFalse((self.lib / "Prospects").exists())

    def test_scoped_originals_refresh_does_not_retarget_or_include_other_domain(self):
        args = types.SimpleNamespace(root=str(self.lib), no_originals=False)
        with L.domains.activate("artists"), mock.patch.object(L.originals, "main") as refresh:
            L.after_moves(args, True)
        argv = refresh.call_args.args[0]
        self.assertIn("--no-repoint", argv)
        self.assertEqual(refresh.call_args.kwargs["configuration"]["paths"]["photoRoots"], ["Artists"])

    def test_index_accepts_saved_policy(self):
        with mock.patch.object(L, "cmd_index") as index:
            L.main(["--root", "sandbox", "--cache", "cache.json", "index", "--policy", "saved-policy.json"])
        self.assertEqual(index.call_args.args[0].policy, "saved-policy.json")

    def test_named_match_does_not_round_scores_into_automatic_thresholds(self):
        from likeness_library import named_intake

        policy = L.load_policy()
        vectors = [np.array([1., 0.]), np.array([1., 0.])]

        def core(score):
            return np.array([score, np.sqrt(1 - score * score)])

        below_minimum = named_intake.clear_match(
            vectors, {"Sisters/A": core(.54996)}, policy,
        )
        self.assertEqual(below_minimum["decision"], "no-match")

        below_margin = named_intake.clear_match(
            vectors, {"Sisters/A": core(.75), "Sisters/B": core(.65004)}, policy,
        )
        self.assertEqual(below_margin["decision"], "no-match")
        qualifying = named_intake.clear_match(
            vectors, {"Sisters/A": core(.75), "Sisters/B": core(.6499)}, policy,
        )
        self.assertEqual(qualifying["decision"], "match")
        close = named_intake.clear_match(
            vectors, {"Sisters/A": core(.75004), "Sisters/B": core(.75003)}, policy,
        )
        self.assertEqual(close["best"], [.75004, "Sisters/A"])
        self.assertEqual(close["rival"], [.75003, "Sisters/B"])
        self.assertEqual(close["decision"], "no-match")

    def setUp(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="likeness-tests-", dir=ROOT / "tmp")
        self.tmp = pathlib.Path(self.temporary.name)
        self.lib = self.tmp / "lib"
        self.fake = Fake()
        self.cfg = cw.load_cfg()
        self.cfg["paths"].update({
            "productionRoot": str(self.lib),
            "sandboxWorkingRoot": str(self.tmp / "sandbox" / "Working"),
            "inputsRoot": str(self.tmp / "inputs"),
            "outputRoot": str(self.tmp / "outputs"),
            "modelCacheRoot": str(self.tmp / "models"),
        })
        self.cfg.update({
            "installsRoot": str(self.tmp / "installs"),
            "sharedInput": str(self.tmp / "shared-input"),
            "sharedOutput": str(self.tmp / "shared-output"),
            "photos": {},
            "standardSize": CFG["standardSize"],
        })
        self.patches = [
            mock.patch.object(cw, "load_cfg", lambda: dict(self.cfg)),
            mock.patch.object(L.domains.cw, "load_cfg", lambda: dict(self.cfg)),
            mock.patch.object(L, "DATA", self.tmp / "data"),
        ]
        for p in self.patches:
            p.start()
        self.n = 0

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.temporary.cleanup()

    def add(self, root, folder, person, count=1):
        g = self.lib / root / folder / "gallery"
        g.mkdir(parents=True, exist_ok=True)
        for _ in range(count):
            self.n += 1
            (g / f"{folder.lower().replace(' ', '_')}_image_{self.n}.jpg").write_text(f"{person}|{self.n}")

    def standard_library(self):
        self.add("Angels", "Angelica", "ann", 4)
        self.add("Angels", "Azaline", "ann2", 3)
        self.add("Models", "Draknara", "dee", 4)
        self.add("Prospects", "Mia", "mia", 4)
        self.add("Prospects", "Various", "ann", 1)     # looks like Angelica
        self.add("Prospects", "Various", "dee", 2)     # looks like Draknara
        self.add("Prospects", "Various", "zed", 5)     # a new person, five photos
        self.add("Prospects", "Various", "solo", 1)    # nobody
        self.add("Artists", "Fantasy", "collage", 3)   # mixed: never read

    def run_tool(self, *args, apply=False):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                L.main(["--no-originals", "--root", str(self.lib), *args, *(["--apply"] if apply else [])],
                       embedder=self.fake)
            except SystemExit as e:
                out.write(f"EXIT {e.code}")
        return out.getvalue()

    def names(self, root, folder):
        d = self.lib / root / folder / "gallery"
        return sorted(p.name for p in d.iterdir() if not p.name.startswith("z_")) if d.is_dir() else []

    def test_cluster_groups_the_same_person(self):
        vecs = np.array([face("a", i) for i in range(4)] + [face("b", 10 + i) for i in range(4)])
        c = L.nz(vecs - vecs.mean(0))
        groups = sorted(sorted(g) for g in L.cluster(c, 0.2))
        self.assertEqual(groups, [[0, 1, 2, 3], [4, 5, 6, 7]])

    def test_invented_names_are_stable_and_unique(self):
        self.assertEqual(L.invent_name("x", set()), L.invent_name("x", set()))
        first = L.invent_name("y", set())
        self.assertNotEqual(L.invent_name("y", {first}).lower(), first.lower())
        self.assertNotEqual(L.invent_name("y", {first.upper()}).lower(), first.lower(), "a name that differs only in case is taken")

    def test_the_mixed_folders_are_never_read_and_the_cache_spares_a_second_run(self):
        self.standard_library()
        self.run_tool("scan")
        first = self.fake.calls
        self.assertEqual(first, 4 + 3 + 4 + 4 + 9, "Artists is not read; the pool and the person folders are")
        self.run_tool("scan")
        self.assertEqual(self.fake.calls, first, "unchanged files are not read again")
        moved = self.names("Angels", "Angelica")[0]
        shutil.move(str(self.lib / "Angels/Angelica/gallery" / moved), str(self.lib / "Angels/Azaline/gallery/renamed.jpg"))
        self.run_tool("scan")
        self.assertEqual(self.fake.calls, first, "a moved or renamed file costs nothing: the cache is keyed by its content")

    def test_prospects_and_artists_are_never_mixed(self):
        self.assertEqual(L.new_home("Artists/Pierre/Elise", "Zoe Cole"), "Artists/Pierre/Zoe Cole", "a new person split from an artist's person stays with the artist")
        self.assertEqual(L.new_home("Sisters/Draknara", "Zoe Cole"), "Potentials/Zoe Cole")
        self.assertTrue(L.apart("Various", "Artists/Pierre/Elise") and not L.apart("Angels/Angelica", "Artists/Pierre/Elise"))

    def test_index_profile_who_and_the_spreadsheet_round_trip(self):
        self.add("Angels", "Angelica", "ann", 4)
        self.add("Sisters", "Draknara", "dee", 4)
        self.add("Prospects", "Mia", "mia", 4)
        self.add("Prospects", "Zed", "zed", 3)
        for i, who in enumerate(("w1", "w2", "w3")):
            self.add("Prospects", f"Person {i}", who, 3)
        self.assertIn("EXIT", self.run_tool("profile", "Mia", "--bogus", "x"))
        self.run_tool("profile", "Mia", "--type", "dark elf", "--roles", "rogue, spy", "--elements", "Darkness")
        out = self.run_tool("who", "--roles", "spy")
        self.assertIn("Mia", out)
        self.assertNotIn("Zed", out)
        self.assertIn("still to classify", self.run_tool("who"))
        self.run_tool("index")
        import csv
        csv_path = self.lib / "people_index.csv"
        rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
        mia = next(r for r in rows if r["folder"] == "Mia")
        self.assertEqual((mia["status"], mia["type"], mia["roles"], mia["elements"]), ("Prospects", "dark elf", "rogue; spy", "Darkness"))
        self.assertEqual(len(rows), 7)
        zed = next(r for r in rows if r["folder"] == "Zed")
        zed["roles"], zed["tags"] = "barbarian; princess", "tall"
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        self.assertIn("1 profile(s) would change", self.run_tool("index", "--import", str(csv_path)))
        self.assertEqual(L.people.profile(self.lib / "Prospects/Zed"), {})
        self.run_tool("index", "--import", str(csv_path), apply=True)
        self.assertEqual(L.people.profile(self.lib / "Prospects/Zed"), {"roles": ["barbarian", "princess"], "tags": ["tall"]})
        self.run_tool("profile", "Zed", "--tags", "-")
        self.assertNotIn("tags", L.people.profile(self.lib / "Prospects/Zed"))

    def test_compare_scores_the_look_alike_pair(self):
        self.add("Angels", "Angelica", "ann", 4)
        self.add("Angels", "Twin", "ann", 4)
        self.add("Models", "Draknara", "dee", 4)
        self.add("Prospects", "Mia", "mia", 4)
        self.add("Prospects", "Eva", "eve", 4)
        self.assertIn("the same person", self.run_tool("compare", "Angelica", "Twin"))
        self.assertIn("different people", self.run_tool("compare", "Angelica", "Draknara"))

    def test_names_lists_the_person_folders(self):
        self.standard_library()
        out = self.run_tool("names")
        self.assertIn("Angels/Azaline", out)

    def test_sisters_is_a_sisters_root(self):
        self.assertTrue(L.is_sister("Sisters/Draknara") and not L.is_sister("Models/Draknara") and not L.is_sister("Angels/Angelica"))

    def test_a_face_on_an_animal_is_not_a_person(self):
        rows = [np.array([0, 0, 90, 90, 0.95]), np.array([200, 0, 120, 120, 0.7])]
        self.assertEqual(len(L.human_rows(rows)), 1, "a certain face makes the doubtful bigger one an animal")
        self.assertEqual(len(L.human_rows([np.array([0, 0, 90, 90, 0.8]), np.array([200, 0, 60, 60, 0.7])])), 2, "when no face is certain, all count")

    def test_pair_candidate_score_uses_bounded_photo_variety_tiers(self):
        score_9 = L.pairing_candidate_score(0.28, 9, 0.28, 0.15, 0.40)
        score_10 = L.pairing_candidate_score(0.28, 10, 0.28, 0.15, 0.40)
        score_15 = L.pairing_candidate_score(0.28, 15, 0.28, 0.15, 0.40)
        score_20 = L.pairing_candidate_score(0.28, 20, 0.28, 0.15, 0.40)
        self.assertEqual([score["photo_bonus"] for score in (score_9, score_10, score_15, score_20)],
                         [0.0, 0.02, 0.04, 0.06])
        self.assertEqual([score["cost"] for score in (score_9, score_10, score_15, score_20)],
                         [0.0, -0.02, -0.04, -0.06])
        balanced = L.pairing_candidate_score(0.22, 20, 0.28, 0.15, 0.40)
        self.assertAlmostEqual(balanced["cost"], score_9["cost"],
                               msg="20 photos can offset a modest 0.06 likeness-fit difference")

    def test_loosen_reports_without_moving_anything(self):
        self.add("Sisters", "Draknara", "dee", 4)
        self.add("Angels", "Angelica", "ann", 4)
        self.add("", "Various", "ann", 2)
        out = self.run_tool("loosen")
        self.assertIn("Various photos that get a home", out)
        self.assertEqual(len(self.names("", "Various")), 2)



if __name__ == "__main__":
    unittest.main()
