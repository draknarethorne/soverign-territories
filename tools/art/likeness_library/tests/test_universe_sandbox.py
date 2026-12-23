import contextlib
import hashlib
import io
import json
import os
import pathlib
import re
import tempfile
import types
import unittest
from unittest import mock

import numpy as np
from PIL import Image

from tools.art.likeness_library import cast_workflow, derivatives, universe_sandbox as us
from tools.art.likeness_library.scoring import nz

ROOT = pathlib.Path(__file__).resolve().parents[4]
POLICY = {"scoreBands": {"green": {"minimum": 0.55}, "yellow": {"minimum": 0.30}, "orange": {"minimum": 0.15}}}


def row(source, owner, digest, photo_id, status="eligible"):
    parts = source.split("/")
    return {"source": source, "owner": owner, "group": parts[0], "bucket": parts[-2],
            "sourceHash": digest, "photoId": photo_id, "sourceStatus": status}


class FakeVectors:
    mean_source = "fixture"

    def __init__(self, values):
        self.values = {key: nz(np.asarray(value, float)) for key, value in values.items()}

    def get(self, source):
        return self.values.get(source)


class SelectionTests(unittest.TestCase):
    @staticmethod
    def measurement(vector, faces=1, px=100, f2=0.0, min_face=60, multi_face=.3):
        reasons = []
        if faces is None:
            reasons.append("missing face-count evidence")
        elif faces != 1:
            reasons.append(f"faces={faces}; normal references require exactly one face")
        if px is None:
            reasons.append("missing main-face pixel-size evidence")
        elif px < min_face:
            reasons.append(f"main face is below minFace={min_face}")
        if f2 is None:
            reasons.append("missing second-face ratio evidence")
        elif f2 > multi_face:
            reasons.append(f"f2={f2:g} exceeds multiFace={multi_face}")
        return {
            "vector": vector, "faces": faces, "px": px, "f2": f2,
            "vectorAvailable": vector is not None, "referenceEligible": not reasons and vector is not None,
            "reasons": reasons if reasons else ([] if vector is not None else ["cached face vector is missing"]),
        }

    def test_current_rivals_compare_each_seed_and_all_members(self):
        records = [
            {"photoId": f"photo:{index}", "folder": owner, "bucket": bucket, "name": name}
            for index, (owner, bucket, name) in enumerate((
                ("Angels/A", "Gallery", "a.jpg"), ("Sisters/B", "Gallery", "b.jpg"),
                ("Potentials/Rival", "Gallery", "r.jpg"), ("Prospects/Other", "Gallery", "o.jpg"),
                ("Prospects/Other", "Review", "unscored.jpg"),
            ))
        ]
        vectors = {
            "Angels/A/gallery/a.jpg": self.measurement([1., 0.]),
            "Sisters/B/gallery/b.jpg": self.measurement([-1., 0.]),
            "Potentials/Rival/gallery/r.jpg": self.measurement([-.8, .6]),
            "Prospects/Other/gallery/o.jpg": self.measurement([0., 1.]),
            "Prospects/Other/review/unscored.jpg": self.measurement([.1, .99]),
        }
        result, checks, holds, evidence, refs = us.select_current_rivals(
            records, vectors, ["Angels/A", "Sisters/B"], .55,
        )
        self.assertEqual([row["folder"] for row in result], ["Potentials/Rival"])
        self.assertEqual(holds, [])
        rival = result[0]
        self.assertEqual(rival["seed"], "Sisters/B")
        self.assertAlmostEqual(rival["score"], .8)
        self.assertEqual([row["seed"] for row in rival["seedScores"]], ["Angels/A", "Sisters/B"])
        self.assertAlmostEqual(rival["seedScores"][0]["score"], -.8)
        self.assertAlmostEqual(rival["seedScores"][1]["score"], .8)
        self.assertEqual({row["folder"] for row in checks},
                         {"Potentials/Rival", "Prospects/Other"})
        self.assertEqual(len(evidence), 5)
        self.assertEqual(
            refs, {"Angels/A": ["Angels/A/gallery/a.jpg"], "Sisters/B": ["Sisters/B/gallery/b.jpg"]},
        )
        with self.assertRaisesRegex(us.UniverseError, "missing current seed"):
            us.select_current_rivals(records, vectors, ["Angels/Missing"], .55)
        with self.assertRaisesRegex(us.UniverseError, "no quality-eligible single-face"):
            us.select_current_rivals(
                [{"folder": "Angels/A", "bucket": "Review", "name": "review.jpg",
                  "photoId": "photo:review"}],
                {"Angels/A/review/review.jpg": self.measurement([1., 0.])}, ["Angels/A"], .55,
            )
        with self.assertRaisesRegex(us.UniverseError, "no quality-eligible single-face"):
            us.select_current_rivals(
                [{"folder": "Angels/A", "bucket": "Gallery", "name": "multi.jpg",
                  "photoId": "photo:multi"}],
                {"Angels/A/gallery/multi.jpg": self.measurement([1., 0.], faces=2, f2=.4)},
                ["Angels/A"], .55,
            )
        with self.assertRaisesRegex(us.UniverseError, "no quality-eligible single-face"):
            us.select_current_rivals(
                [{"folder": "Angels/A", "bucket": "Gallery", "name": "high-f2.jpg",
                  "photoId": "photo:high-f2"}],
                {"Angels/A/gallery/high-f2.jpg": self.measurement([1., 0.], f2=.4)},
                ["Angels/A"], .55,
            )
        missing, checks, holds, evidence, _refs = us.select_current_rivals(
            records[:1] + records[2:3],
            {"Angels/A/gallery/a.jpg": self.measurement([1., 0.])},
            ["Angels/A"], .55,
        )
        self.assertEqual(missing, [])
        self.assertEqual(checks, [])
        self.assertEqual([row["folder"] for row in holds], ["Potentials/Rival"])
        self.assertIn("current measurement evidence is missing", evidence[1]["reasons"])
        with self.assertRaisesRegex(us.UniverseError, "no stable photo ID"):
            us.select_current_rivals(
                [{"folder": "Angels/A", "bucket": "Gallery", "name": "a.jpg"}],
                {"Angels/A/gallery/a.jpg": self.measurement([1., 0.])}, ["Angels/A"], .55,
            )
        duplicate = records + [{
            "folder": "Potentials/Rival", "bucket": "Review", "name": "copy.jpg",
            "photoId": records[0]["photoId"],
        }]
        with self.assertRaisesRegex(us.UniverseError, "ambiguous current review records"):
            us.select_current_rivals(
                duplicate, vectors | {"Potentials/Rival/review/copy.jpg": self.measurement([1., 0.])},
                ["Angels/A"], .55,
            )

    def test_quality_ineligible_and_missing_measurements_are_separate_conservative_holds(self):
        records = [
            {"photoId": "photo:seed", "folder": "Angels/Seed", "bucket": "Gallery", "name": "seed.jpg"},
            {"photoId": "photo:rival", "folder": "Angels/Rival", "bucket": "Gallery", "name": "rival.jpg"},
            {"photoId": "photo:multi", "folder": "Prospects/Multi", "bucket": "Gallery", "name": "multi.jpg"},
            {"photoId": "photo:f2", "folder": "Prospects/HighF2", "bucket": "Gallery", "name": "f2.jpg"},
            {"photoId": "photo:small", "folder": "Prospects/Small", "bucket": "Gallery", "name": "small.jpg"},
            {"photoId": "photo:f2missing", "folder": "Prospects/NoF2", "bucket": "Review", "name": "no-f2.jpg"},
            {"photoId": "photo:missing", "folder": "Prospects/Missing", "bucket": "Review", "name": "missing.jpg"},
        ]
        measurements = {
            "Angels/Seed/gallery/seed.jpg": self.measurement([1., 0.]),
            "Angels/Rival/gallery/rival.jpg": self.measurement([.8, .6]),
            "Prospects/Multi/gallery/multi.jpg": self.measurement([1., 0.], faces=2, f2=.4),
            "Prospects/HighF2/gallery/f2.jpg": self.measurement([1., 0.], f2=.4),
            "Prospects/Small/gallery/small.jpg": self.measurement([1., 0.], px=40),
            "Prospects/NoF2/review/no-f2.jpg": self.measurement([1., 0.], f2=None),
        }
        rivals, checks, holds, evidence, _references = us.select_current_rivals(
            records, measurements, ["Angels/Seed"], .55,
        )
        self.assertEqual([row["folder"] for row in rivals], ["Angels/Rival"])
        self.assertEqual({row["folder"] for row in checks}, {"Angels/Rival"})
        self.assertEqual(
            {row["folder"] for row in holds},
            {"Prospects/Missing", "Prospects/Multi", "Prospects/HighF2", "Prospects/Small", "Prospects/NoF2"},
        )
        reasons = {
            row["source"]: ";".join(row["reasons"])
            for row in evidence if not row["referenceEligible"]
        }
        self.assertIn("faces=2", reasons["Prospects/Multi/gallery/multi.jpg"])
        self.assertIn("f2=0.4", reasons["Prospects/HighF2/gallery/f2.jpg"])
        self.assertIn("minFace=60", reasons["Prospects/Small/gallery/small.jpg"])
        self.assertIn(
            "missing second-face ratio evidence", reasons["Prospects/NoF2/review/no-f2.jpg"],
        )
        self.assertIn(
            "current measurement evidence is missing",
            reasons["Prospects/Missing/review/missing.jpg"],
        )
        no_rows, no_checks, no_holds, _evidence, _refs = us.select_current_rivals(
            records[:2], measurements, ["Angels/Seed"], .55,
            ["Angels/Seed", "Angels/Rival", "Potentials/NoReview"],
        )
        self.assertEqual([row["folder"] for row in no_rows], ["Angels/Rival"])
        self.assertEqual([row["folder"] for row in no_checks], ["Angels/Rival"])
        self.assertEqual([row["folder"] for row in no_holds], ["Potentials/NoReview"])

    def test_current_catalogue_subset_rejects_unsupported_or_ambiguous_evidence(self):
        catalog = {"schemaVersion": 1, "people": {}, "photos": {}, "actions": [{"id": "a"}]}
        with mock.patch.object(us.metadata, "validate_catalog"):
            with self.assertRaisesRegex(us.UniverseError, "explicit action dependency support"):
                us.current_catalogue_subset(catalog, [], set())

        ids = ["person_" + char * 32 for char in ("a", "b")]
        folders = ["Prospects/A", "Potentials/B"]
        people = {
            pid: {"id": pid, "folder": folder, "displayName": folder.split("/")[1],
                  "folderHistory": [], "protected": False}
            for pid, folder in zip(ids, folders)
        }
        photos = {"photo:image_1": {"contentSha256": "1" * 64, "protected": False}}
        catalog = {"schemaVersion": 1, "people": people, "photos": photos, "actions": []}
        records = [
            {"folder": folders[0], "bucket": "Gallery", "name": "a.jpg", "photoId": "photo:image_1"},
            {"folder": folders[1], "bucket": "Review", "name": "b.jpg", "photoId": "photo:image_1"},
        ]
        with self.assertRaisesRegex(us.UniverseError, "ambiguous current catalogue dependency"):
            us.current_catalogue_subset(catalog, records, {folders[0]})

    def test_current_catalogue_subset_closes_source_identity_dependencies(self):
        ids = ["person_" + char * 32 for char in ("a", "b", "c")]
        folders = ["Prospects/A", "Potentials/B", "Potentials/C"]
        people = {
            pid: {"id": pid, "folder": folder, "displayName": folder.split("/")[1],
                  "folderHistory": [], "protected": False}
            for pid, folder in zip(ids, folders)
        }
        photos = {
            f"photo:image_{number}": {"contentSha256": str(number) * 64, "protected": False}
            for number in (1, 2, 3)
        }
        photos["photo:image_1"]["membership"] = {
            "personId": ids[0], "status": "supported", "coreUse": True,
            "reason": "fixture", "referenceVersion": "1" * 64, "sourcePersonIds": [ids[1]],
        }
        catalog = {"schemaVersion": 1, "people": people, "photos": photos, "actions": []}
        records = [{"folder": folder, "photoId": f"photo:image_{number}"}
                   for number, folder in enumerate(folders, 1)]
        subset, selected = us.current_catalogue_subset(catalog, records, {folders[0]})
        self.assertEqual(selected, set(folders[:2]))
        self.assertEqual(set(subset["people"]), set(ids[:2]))
        self.assertEqual(set(subset["photos"]), {"photo:image_1", "photo:image_2"})
        self.assertEqual(catalog["people"], people)
        with self.assertRaisesRegex(us.UniverseError, "missing or ambiguous"):
            us.current_catalogue_subset(catalog, records + [records[0] | {"folder": "Other/D"}], {folders[0]})

    def world(self):
        rows = [
            row("Angels/A/gallery/a_image_1.jpg", "Angels/A", "h-a1", "photo:image_1"),
            row("Angels/A/gallery/a_image_2.jpg", "Angels/A", "h-a2", "photo:image_2"),
            row("Potentials/Moved/gallery/m_image_3.jpg", "Potentials/Moved", "h-m1", "photo:image_3"),
            row("Potentials/Moved/gallery/m_image_4.jpg", "Potentials/Moved", "h-m2", "photo:image_4"),
            row("Potentials/Near/gallery/n_image_5.jpg", "Potentials/Near", "h-n1", "photo:image_5"),
            row("Potentials/Near/gallery/n_image_6.jpg", "Potentials/Near", "h-nocov", "photo:image_6"),
            row("Potentials/Far/gallery/f_image_7.jpg", "Potentials/Far", "h-f1", "photo:image_7"),
            row("Prospects/Inc/gallery/i_image_8.jpg", "Prospects/Inc", "h-i1", "photo:image_8"),
            row("Various/gallery/v_image_9.jpg", "Various", "h-v1", "photo:image_9"),
            row("Various/gallery/v_image_10.jpg", "Various", "h-v2", "photo:image_10"),
            row("Various/gallery/copy_image_1.jpg", "Various", "h-a1", "photo:image_1", "same-content-nonvoting"),
            row("Various/gallery/junk_image_11.jpg", "Various", "h-j", "photo:image_11", "unsupported"),
        ]
        vectors = FakeVectors({
            "Angels/A/gallery/a_image_1.jpg": [1, 0, 0, 0],
            "Angels/A/gallery/a_image_2.jpg": [1, .1, 0, 0],
            "Potentials/Moved/gallery/m_image_3.jpg": [0, 0, 1, 0],
            "Potentials/Moved/gallery/m_image_4.jpg": [0, 0, 0, 1],
            "Potentials/Near/gallery/n_image_5.jpg": [1, 1.7, 0, 0],
            "Potentials/Near/gallery/n_image_6.jpg": [1, 1.7, 0, 0],
            "Potentials/Far/gallery/f_image_7.jpg": [.2, 0, 0, .98],
            "Prospects/Inc/gallery/i_image_8.jpg": [0, 0, 0, 1],
            "Various/gallery/v_image_9.jpg": [1, 0, .5, 0],
            "Various/gallery/v_image_10.jpg": [0, 1, 0, 0],
            "Various/gallery/copy_image_1.jpg": [1, 0, 0, 0],
        })
        placements = {"photo:image_3": {"folder": "Angels/A", "bucket": "Review", "score": .41,
                                        "closest": [], "evidence": "review-data"}}
        prep = {digest: [{"source": "x"}] for digest in
                ("h-a1", "h-a2", "h-m1", "h-m2", "h-n1", "h-f1", "h-i1", "h-v1", "h-v2")}
        return rows, placements, prep, vectors

    def select(self, **overrides):
        rows, placements, prep, vectors = self.world()
        options = {"seeds": ["A"], "includes": ["Inc", "Nobody"], "hops": 1}
        options.update(overrides)
        return us.select_universe(rows, placements, prep, lambda _sources: vectors, POLICY, **options)

    def test_selection_records_reasons_scores_and_exclusions(self):
        plan = self.select()
        self.assertEqual(plan["seeds"], {"A": ["Angels/A"]})
        self.assertEqual(plan["includes"], {"Inc": ["Prospects/Inc"]})
        self.assertEqual(plan["notFound"], ["Nobody"])
        identities = {item["identity"]: item for item in plan["identities"]}
        self.assertEqual(identities["Angels/A"]["hop"], 0)
        self.assertEqual(identities["Prospects/Inc"]["reason"], "user-include")
        self.assertEqual(identities["Potentials/Near"]["hop"], 1)
        self.assertGreaterEqual(identities["Potentials/Near"]["bestScore"], .30)
        self.assertLess(identities["Potentials/Near"]["bestScore"], .99)
        # The moved photo is not scored against itself: its distinct member is orthogonal.
        moved = identities["Potentials/Moved"]
        self.assertEqual(moved["scoreBasis"], "shares-1-seed-photo(s)")
        self.assertEqual(moved["sharedSeedPhotos"], 1)
        self.assertAlmostEqual(moved["bestScore"], 0.0, places=4)
        self.assertNotIn("Potentials/Far", identities)
        self.assertEqual([item["identity"] for item in plan["interestingNotIncluded"]], ["Potentials/Far"])
        self.assertEqual(plan["interestingNotIncluded"][0]["band"], "orange")

        photos = {photo["preSource"]: photo for photo in plan["photos"]}
        self.assertIn("Various/gallery/v_image_9.jpg", photos)
        self.assertNotIn("Various/gallery/v_image_10.jpg", photos)
        self.assertNotIn("Various/gallery/junk_image_11.jpg", photos)
        self.assertNotIn("Potentials/Far/gallery/f_image_7.jpg", photos)
        moved_photo = photos["Potentials/Moved/gallery/m_image_3.jpg"]
        self.assertEqual(moved_photo["hop"], 0)
        self.assertEqual(moved_photo["currentFolder"], "Angels/A")
        self.assertIn("seed-current-placement:Angels/A/Review", moved_photo["reasons"])
        excluded = {item["source"]: item["reason"] for item in plan["excluded"]}
        self.assertIn("identical content", excluded["Various/gallery/copy_image_1.jpg"])
        self.assertIn("no sealed-preparation row", excluded["Potentials/Near/gallery/n_image_6.jpg"])
        self.assertEqual(len({photo["sourceSha256"] for photo in plan["photos"]}), len(plan["photos"]))

    def test_hops_zero_and_photo_bound(self):
        plan = self.select(hops=0)
        self.assertEqual({item["hop"] for item in plan["identities"]}, {0})
        self.assertEqual(plan["interestingNotIncluded"], [])
        bounded = self.select(max_photos=5)
        self.assertLessEqual(len(bounded["photos"]), 5)
        self.assertTrue(bounded["boundedOut"])
        with self.assertRaises(us.UniverseError):
            self.select(hops=3)
        with self.assertRaisesRegex(us.UniverseError, "no seed identity"):
            self.select(seeds=["Nobody"])

    def test_hop_two_uses_its_own_band(self):
        one = self.select(hops=1)
        green = self.select(hops=2)
        orange = self.select(hops=2, hop2_band="orange")
        self.assertNotIn("Potentials/Far", {item["identity"] for item in one["identities"]})
        self.assertEqual((green["hop2Band"], green["hop2Minimum"]), ("green", .55))
        self.assertEqual((orange["hop2Band"], orange["hop2Minimum"]), ("orange", .15))
        far = {item["identity"]: item for item in green["identities"]}["Potentials/Far"]
        self.assertEqual((far["hop"], far["via"]), (2, "Potentials/Moved"))
        self.assertGreaterEqual(far["bestScore"], .55)

    def test_resolve_names_case_and_category(self):
        resolved, missing = us.resolve_names(
            ["angels/a", "Potentials/Inc", "Ghost"], ["Angels/A", "Prospects/Inc"])
        self.assertEqual(resolved, {"angels/a": ["Angels/A"], "Potentials/Inc": ["Prospects/Inc"]})
        self.assertEqual(missing, ["Ghost"])

    def test_destinations_keep_names_and_ids(self):
        photos = [{"originalName": "Brielle.jpg", "photoId": "photo:content-1"},
                  {"originalName": "brielle.jpg", "photoId": "photo:content-2"},
                  {"originalName": "a_image_7.jpg", "photoId": "photo:image_7"}]
        staging = us.assign_destinations(photos, "named", ["A"])
        self.assertEqual([photo["destination"] for photo in photos],
                         ["Various/gallery/Brielle.jpg", "Various/gallery/brielle_u2.jpg",
                          "Various/gallery/a_image_7.jpg"])
        self.assertEqual(staging, ["Various/A/gallery"])
        self.assertEqual(us.assign_destinations(photos[:0], "blank", ["A"]), [])
        with self.assertRaisesRegex(us.UniverseError, "photo ID"):
            us.assign_destinations([{"originalName": "a_image_7.jpg", "photoId": "photo:image_8"}], "blank")

    def test_current_placements_prefer_review_data(self):
        html = ('<script type="application/json" id="review-data">'
                + json.dumps([{"photoId": "photo:image_1", "folder": "Angels/A", "bucket": "Gallery", "score": .7,
                               "closestMatches": [{"folder": "Potentials/B", "score": .5}]}]) + "</script>")
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as temp:
            page = pathlib.Path(temp) / "review.html"
            page.write_text(html, encoding="utf-8")
            records = us.load_review_records(page)
        moves = [{"photoId": "photo:image_1", "destination": "Various/gallery/x_image_1.jpg"},
                 {"photoId": "photo:image_2", "destination": "Potentials/B/review/b_image_2.jpg"}]
        placements = us.current_placements(records, moves)
        self.assertEqual(placements["photo:image_1"]["folder"], "Angels/A")
        self.assertEqual(placements["photo:image_1"]["closest"], [{"folder": "Potentials/B", "score": .5}])
        self.assertEqual(placements["photo:image_2"], {
            "folder": "Potentials/B", "bucket": "Review", "score": None, "closest": [],
            "evidence": "latest-receipt-move"})


class FileTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp" / "universe-sandbox-tests"
        scratch.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temp.cleanup)
        self.base = pathlib.Path(temp.name).resolve()

    def test_copy_verified_refuses_mismatch_and_overwrite(self):
        source = self.base / "a.jpg"
        source.write_bytes(b"original")
        os.utime(source, ns=(1_600_000_000_000_000_000, 1_600_000_000_000_000_000))
        digest = hashlib.sha256(b"original").hexdigest()
        target = self.base / "out" / "a.jpg"
        self.assertEqual(us._copy_verified(source, target, digest), (digest, 8))
        self.assertEqual(target.stat().st_mtime_ns, source.stat().st_mtime_ns)
        with self.assertRaisesRegex(us.UniverseError, "overwrite"):
            us._copy_verified(source, target, digest)
        with self.assertRaisesRegex(us.UniverseError, "differ from the recorded"):
            us._copy_verified(source, self.base / "out" / "b.jpg", "0" * 64)
        with self.assertRaisesRegex(us.UniverseError, "missing"):
            us._copy_verified(self.base / "none.jpg", self.base / "out" / "c.jpg")

    def test_out_root_must_be_a_separate_sandbox_working(self):
        main = self.base / "Sovereign Territories Sandbox"
        production = self.base / "Prod" / "Sovereign Territories"
        good = self.base / "Universes" / "u1" / "Sovereign Territories Sandbox" / "Working"
        with mock.patch.object(us.cw, "production_root", return_value=production):
            self.assertEqual(us.validate_out_root(good, {}, main_sandbox=main), good)
            for bad, message in (
                ("relative/Sovereign Territories Sandbox/Working", "absolute"),
                (self.base / "Universes" / "u1" / "Working", "--out-root must be"),
                (main / "Working" / "Sovereign Territories Sandbox" / "Working", "outside the main Sandbox"),
                (production / "x" / "Sovereign Territories Sandbox" / "Working", "outside Production"),
            ):
                with self.subTest(bad=bad), self.assertRaisesRegex(us.UniverseError, message):
                    us.validate_out_root(bad, {}, main_sandbox=main)
            universes = self.base / "Sovereign Territories Universes"
            self.assertEqual(us.validate_out_root(universes / "duvals-01", {}, main_sandbox=main),
                             universes / "duvals-01")
            for bad in ("_retired-receipts", ".hidden", "duvals-01.universe-staging", "duvals-01.universe-source"):
                with self.subTest(bad=bad), self.assertRaisesRegex(us.UniverseError, "must be"):
                    us.validate_out_root(universes / bad, {}, main_sandbox=main)

    def test_current_library_universe_is_protected_but_siblings_are_allowed(self):
        main = self.base / "Sovereign Territories Sandbox"
        universes = self.base / "Sovereign Territories Universes"
        current = universes / "current-01"
        with mock.patch.object(us.cw, "production_root", return_value=current):
            self.assertEqual(us.validate_out_root(universes / "clone-01", {}, main_sandbox=main),
                             universes / "clone-01")
            with self.assertRaisesRegex(us.UniverseError, "outside Production"):
                us.validate_out_root(current, {}, main_sandbox=main)
            self.assertEqual(us.validate_out_root(current, {}, main_sandbox=main, allow_current=True), current)
        with mock.patch.object(us.cw, "production_root", return_value=universes):
            with self.assertRaisesRegex(us.UniverseError, "outside Production"):
                us.validate_out_root(universes / "clone-01", {}, main_sandbox=main)

    def test_flat_universe_keeps_its_own_source_and_may_copy_from_another_universe(self):
        universes = self.base / "Sovereign Territories Universes"
        source = universes / "older" / "Models" / "A"
        source.mkdir(parents=True)
        (source / "one_image_1.jpg").write_bytes(b"one")
        out_root = universes / "flat-01"
        common = ("--name", "flat-01", "--mode", "empty", "--out-root", str(out_root))
        code, text = self.run_main(*common, "--source-folder", str(source), "--apply")
        self.assertEqual(code, 0, text)
        self.assertEqual((out_root / "Various" / "gallery" / "one_image_1.jpg").read_bytes(), b"one")
        retained = universes / "flat-01.universe-source" / "Various" / "gallery" / "one_image_1.jpg"
        self.assertEqual(retained.read_bytes(), b"one")
        self.assertEqual(sorted(path.name for path in universes.iterdir()),
                         ["flat-01", "flat-01.universe-source", "older"])
        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 0, text)
        self.assertIn("universe-source:verified: 1", text)
        retained.write_bytes(b"edited")
        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 1, text)
        self.assertIn("universe-source:FAILED: 1", text)
        code, text = self.run_main("--name", "flat-02", "--mode", "empty", "--out-root", str(universes / "flat-02"),
                                   "--source-folder", str(universes))
        self.assertEqual(code, 1, text)
        self.assertIn("outside the universe", text)

    def test_originals_lookup_verifies_bytes(self):
        output = self.base / "prep" / "inputs" / "_reports" / "preparation" / "selected"
        (output / "retained").mkdir(parents=True)
        good = b"good bytes"
        (output / "retained" / "a.jpg").write_bytes(b"tampered")
        source_root = self.base / "Source"
        (source_root / "Angels" / "A" / "gallery").mkdir(parents=True)
        (source_root / "Angels" / "A" / "gallery" / "a_image_1.jpg").write_bytes(good)
        photo = {"sourceSha256": hashlib.sha256(good).hexdigest(), "preSource": "Angels/A/gallery/a_image_1.jpg"}
        by_hash = {photo["sourceSha256"]: [{"retained": "retained/a.jpg", "source": "Angels/A/gallery/a_image_1.jpg"}]}
        lookup = us.Originals(output, {}, by_hash, [source_root])
        origin, path = lookup.find(photo)
        self.assertEqual(origin, f"source:{source_root}")
        self.assertEqual(path, source_root / "Angels" / "A" / "gallery" / "a_image_1.jpg")
        self.assertEqual(us.Originals(output, {}, by_hash, []).find(photo), (None, None))

    def run_main(self, *argv):
        if "--check" not in argv and "--centering-reference" not in argv:
            argv = (*argv, "--centering-reference", "self")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = us.main(list(argv))
        return code, out.getvalue()

    def make_current_snapshot_fixture(self):
        main = self.base / "Main" / "Sovereign Territories Sandbox"
        source = main / "Working"
        production = self.base / "Production" / "Sovereign Territories"
        out_root = self.base / "Universes" / "current" / "Sovereign Territories Sandbox" / "Working"
        people, photos, records, embeddings = {}, {}, [], {}
        identities = (
            ("Seed", "person_" + "a" * 32, "seed_image_1.jpg", [1., 0.]),
            ("Rival", "person_" + "b" * 32, "rival_image_2.jpg", [.8, .6]),
            ("Outside", "person_" + "c" * 32, "outside_image_3.jpg", [0., 1.]),
        )
        cfg = {"paths": {"sandboxWorkingRoot": str(source)},
               "photos": {hero: filename for hero, _pid, filename, _vector in identities}}
        for hero, person_id, filename, vector in identities:
            folder = f"Angels/{hero}"
            photo_id = us.metadata.photo_id_from_name(filename)
            path = source / folder / "gallery" / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((hero + " photo").encode())
            digest = us._sha256(path)
            people[person_id] = {
                "id": person_id, "folder": folder, "displayName": hero,
                "folderHistory": [], "protected": False,
            }
            photos[photo_id] = {"contentSha256": digest, "protected": False}
            records.append({"photoId": photo_id, "folder": folder, "bucket": "Gallery", "name": filename})
            embeddings[hashlib.sha1(path.read_bytes()).hexdigest()] = {
                "faces": 1, "px": 100, "f2": 0.0, "v": vector, "s": [],
            }
        extra_name = "seed_image_4.jpg"
        extra_path = source / "Angels" / "Seed" / "gallery" / extra_name
        extra_path.write_bytes(b"Seed multi-face photo")
        extra_id = us.metadata.photo_id_from_name(extra_name)
        photos[extra_id] = {"contentSha256": us._sha256(extra_path), "protected": False}
        records.append({
            "photoId": extra_id, "folder": "Angels/Seed", "bucket": "Gallery", "name": extra_name,
        })
        embeddings[hashlib.sha1(extra_path.read_bytes()).hexdigest()] = {
            "faces": 2, "px": 100, "f2": 0.4, "v": [0., 1.], "s": [],
        }
        f2_name = "seed_image_5.jpg"
        f2_path = source / "Angels" / "Seed" / "gallery" / f2_name
        f2_path.write_bytes(b"Seed high-f2 photo")
        f2_id = us.metadata.photo_id_from_name(f2_name)
        photos[f2_id] = {"contentSha256": us._sha256(f2_path), "protected": False}
        records.append({"photoId": f2_id, "folder": "Angels/Seed", "bucket": "Gallery", "name": f2_name})
        embeddings[hashlib.sha1(f2_path.read_bytes()).hexdigest()] = {
            "faces": 1, "px": 100, "f2": 0.4, "v": [-1., 0.], "s": [],
        }
        outside_path = source / "Angels" / "Outside" / "gallery" / "outside_image_3.jpg"
        embeddings[hashlib.sha1(outside_path.read_bytes()).hexdigest()]["f2"] = 0.4
        sidecar = source / "Angels" / "Seed" / "gallery" / "seed-notes.json"
        sidecar.write_text('{"keep": true}', encoding="utf-8")
        catalog_path = source / ".likeness-library.json"
        catalog_path.parent.mkdir(parents=True, exist_ok=True)
        catalog_path.write_text(json.dumps({
            "schemaVersion": 1, "people": people, "photos": photos, "actions": [],
        }), encoding="utf-8")
        review = source / "_reports" / "library" / "people_gallery_review.html"
        review.parent.mkdir(parents=True, exist_ok=True)
        review.write_text(
            '<script id="review-data" type="application/json">' + json.dumps(records) + "</script>",
            encoding="utf-8",
        )
        cache = source / "_likeness" / "general" / "cache.json"
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({
            "stat": {}, "emb": embeddings, "centeringMean": [0., 0.], "centeringDomain": "general",
        }), encoding="utf-8")
        run = source / "_reports" / "runs" / "normal-rebase-fixture"
        preparation = run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
        preparation.mkdir(parents=True)
        manifest_path = preparation / "manifest.json"
        manifest_path.write_text(json.dumps({"photos": []}), encoding="utf-8")
        (preparation / "retained.jpg").write_bytes(b"prepared bytes")
        (run / "preparation-origin.start.json").write_text("{}", encoding="utf-8")
        (run / "preparation-origin.complete.json").write_text("{}", encoding="utf-8")
        receipt = source / "_reports" / "runs" / "normal-rebase-fixture.json"
        receipt.write_text(json.dumps({
            "kind": "normal-rebase-receipt", "status": "applied", "runId": "fixture",
            "root": str(source),
            "plan": {
                "preparationRoot": str(preparation),
                "preparationManifestSHA256": us._sha256(manifest_path),
            },
        }), encoding="utf-8")

        from tools.art.likeness_library import cast_workflow
        from tools.workflows import comfy_workflows
        selection_rows = []
        for hero in ("Seed", "Outside"):
            photo_path = pathlib.PurePosixPath(f"Angels/{hero}/gallery/{cfg['photos'][hero]}")
            native = source.joinpath(*photo_path.parts)
            selection_rows.append({
                "hero": hero, "flow": None, "base": cfg["photos"][hero],
                "after": derivatives.relative_target(photo_path, "padded").name,
                "photoId": us.metadata.photo_id_from_name(photo_path.name),
                "photoPath": photo_path.as_posix(), "sha256": us._sha256(native),
            })
        selection_path = comfy_workflows.storage_root(cfg, "likeness", root=source) / "sandbox-workflow-selections.json"
        selection_path.parent.mkdir(parents=True, exist_ok=True)
        selection_path.write_text(json.dumps({
            "schemaVersion": 1, "baseConfigSha256": cast_workflow._selection_config_hash(cfg),
            "selections": selection_rows,
        }), encoding="utf-8")
        argv = (
            "--name", "current", "--mode", "current", "--seed", "Angels/Seed",
            "--out-root", str(out_root), "--current-root", str(source),
            "--current-receipt", str(receipt), "--current-review", str(review),
            "--source-cache", str(cache),
        )
        return main, source, production, out_root, cfg, argv, catalog_path, review, cache, receipt, selection_path

    def run_current_main(self, main, production, cfg, *argv):
        with mock.patch.object(us.cw, "load_cfg", return_value=cfg), \
                mock.patch.object(us.cw, "production_root", return_value=production), \
                mock.patch.object(us.cw, "sandbox_work_root", return_value=main / "Working"), \
                mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}):
            return self.run_main(*argv)

    def test_current_snapshot_binds_selects_dependencies_and_filters_workflow_selections(self):
        main, source, production, out_root, cfg, argv, catalog, review, cache, receipt, selection = (
            self.make_current_snapshot_fixture()
        )
        from tools.art.likeness_library import retained_preparation

        native = source / "Angels" / "Seed" / "gallery" / "seed_image_1.jpg"
        preparation = self.base / "retained-preparation"
        preparation.mkdir()
        original = preparation / "original.jpg"
        original.write_bytes(b"seed original")
        composition = preparation / "composition.jpg"
        composition.write_bytes(native.read_bytes())
        detail = preparation / "detail.html"
        detail.write_text("<html><body>retained detail</body></html>", encoding="utf-8")
        thumbnail = preparation / "thumbnail.jpg"
        thumbnail.write_bytes(b"thumbnail")
        relative = native.relative_to(source).as_posix()
        prepared_row = {
            "source": relative, "photoId": us.metadata.photo_id_from_name(native.name),
            "sourceSha256": us.metadata.content_sha256(original), "retained": original.name,
            "detail": detail.name, "detailSha256": us.metadata.content_sha256(detail),
            "sourceScope": {"matchingDomain": "general"}, "processing": {"final": "composition"},
            "variants": {"composition": {
                "path": composition.name, "sha256": us.metadata.content_sha256(composition),
                "thumbnail": thumbnail.name, "thumbnailSha256": us.metadata.content_sha256(thumbnail),
            }},
        }
        with mock.patch.object(us.cw, "load_cfg", return_value=cfg):
            retained_preparation.stage_photo(
                source, relative, preparation, prepared_row, recipe={"id": "universe-fixture"},
            )
            source_link = retained_preparation.verify_link(source, native, prepared_row["photoId"])
        self.assertIsNotNone(source_link)
        source_before = {
            path.relative_to(source).as_posix(): us._sha256(path)
            for path in (source / "Angels" / "Seed").rglob("*") if path.is_file()
        }
        code, text = self.run_current_main(main, production, cfg, *argv)
        self.assertEqual(code, 0, text)
        self.assertIn("high-scoring rivals (green", text)
        digest = re.search(r"current snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
        code, repeat_text = self.run_current_main(main, production, cfg, *argv)
        self.assertEqual(code, 0, repeat_text)
        self.assertEqual(
            re.search(r"current snapshot SHA-256: ([0-9a-f]{64})", repeat_text).group(1), digest,
        )
        self.assertFalse(out_root.exists())

        code, text = self.run_current_main(
            main, production, cfg, *argv, "--snapshot-sha256", digest, "--apply",
        )
        self.assertEqual(code, 0, text)
        self.assertEqual((out_root / "Angels" / "Seed" / "gallery" / "seed-notes.json").read_text("utf-8"),
                         '{"keep": true}')
        self.assertTrue((out_root / "Angels" / "Rival" / "gallery" / "rival_image_2.jpg").is_file())
        self.assertTrue((out_root / "Angels" / "Outside" / "gallery" / "outside_image_3.jpg").is_file())
        self.assertTrue((out_root / "Angels" / "Seed" / "gallery" / "seed_image_4.jpg").is_file())
        self.assertTrue((out_root / "_likeness" / "general" / "cache.json").is_file())
        self.assertTrue((out_root / "_reports" / "runs" / "normal-rebase-fixture" / "preparation"
                         / "inputs" / "_reports" / "preparation" / "selected" / "retained.jpg").is_file())
        self.assertEqual(
            json.loads((out_root / ".likeness-library.json").read_text("utf-8"))["people"].keys(),
            {"person_" + "a" * 32, "person_" + "b" * 32, "person_" + "c" * 32},
        )
        from tools.workflows import comfy_workflows
        cloned_selection = json.loads(
            (comfy_workflows.storage_root(cfg, "likeness", root=out_root)
             / "sandbox-workflow-selections.json").read_text("utf-8")
        )
        self.assertEqual([row["hero"] for row in cloned_selection["selections"]], ["Seed", "Outside"])
        manifest = json.loads(
            (out_root / "_reports" / "library" / "universe" / "universe-manifest.json").read_text("utf-8")
        )
        self.assertEqual(manifest["snapshotType"], "current-state-selective")
        self.assertEqual(manifest["selectedFolders"], ["Angels/Outside", "Angels/Rival", "Angels/Seed"])
        checks = manifest["snapshotBinding"]["rivalChecks"]
        self.assertEqual({row["folder"] for row in checks}, {"Angels/Rival"})
        self.assertEqual(len(checks[0]["seedScores"]), 1)
        binding = manifest["snapshotBinding"]
        self.assertEqual([row["folder"] for row in binding["qualityHolds"]], ["Angels/Outside"])
        self.assertEqual(len(binding["seedReferences"]["Angels/Seed"]), 1)
        self.assertEqual(len(binding["retainedLinks"]), 1)
        retained = binding["retainedLinks"][0]
        self.assertEqual(retained["current"], relative)
        self.assertTrue((out_root / pathlib.PurePosixPath(retained["original"])).is_file())
        self.assertTrue((out_root / pathlib.PurePosixPath(retained["detail"])).is_file())
        with mock.patch.object(us.cw, "load_cfg", return_value=cfg):
            clone_link = retained_preparation.verify_link(
                out_root, out_root / pathlib.PurePosixPath(relative), prepared_row["photoId"],
            )
        self.assertIsNotNone(clone_link)
        self.assertEqual(clone_link["sourceSha256"], source_link["sourceSha256"])
        self.assertEqual(clone_link["manifest"], source_link["manifest"])
        seed_multiface = next(
            row for row in binding["qualityEvidence"] if row["source"].endswith("seed_image_4.jpg")
        )
        self.assertFalse(seed_multiface["referenceEligible"])
        self.assertEqual(seed_multiface["referenceRole"], "seed-retained-nonreference")
        self.assertIn("faces=2", ";".join(seed_multiface["reasons"]))
        seed_high_f2 = next(
            row for row in binding["qualityEvidence"] if row["source"].endswith("seed_image_5.jpg")
        )
        self.assertFalse(seed_high_f2["referenceEligible"])
        self.assertIn("f2=0.4", ";".join(seed_high_f2["reasons"]))
        report = (out_root / "_reports" / "library" / "universe" / "index.html").read_text("utf-8")
        self.assertIn("Exhaustive current rival checks", report)
        self.assertIn("Conservative unscored folders", report)
        self.assertIn("seed_image_4.jpg", report)
        self.assertEqual(source_before, {
            path.relative_to(source).as_posix(): us._sha256(path)
            for path in (source / "Angels" / "Seed").rglob("*") if path.is_file()
        })

        code, text = self.run_current_main(main, production, cfg, "--name", "current",
                                           "--mode", "current", "--out-root", str(out_root), "--check")
        self.assertEqual(code, 0, text)
        retained_detail = out_root / pathlib.PurePosixPath(retained["detail"])
        retained_detail.write_text("<html>tampered</html>", encoding="utf-8")
        code, text = self.run_current_main(main, production, cfg, "--name", "current",
                                           "--mode", "current", "--out-root", str(out_root), "--check")
        self.assertEqual(code, 1, text)
        self.assertIn("retained-link:FAILED", text)
        (out_root / "Angels" / "Rival" / "gallery" / "rival_image_2.jpg").write_bytes(b"tampered")
        code, text = self.run_current_main(main, production, cfg, "--name", "current",
                                           "--mode", "current", "--out-root", str(out_root), "--check")
        self.assertEqual(code, 1, text)
        self.assertIn("snapshot-file:FAILED", text)

    def test_current_snapshot_refuses_stale_preview_and_conservatively_holds_incomplete_candidates(self):
        main, source, production, out_root, cfg, argv, catalog, review, cache, receipt, selection = (
            self.make_current_snapshot_fixture()
        )
        code, text = self.run_current_main(main, production, cfg, *argv)
        self.assertEqual(code, 0, text)
        digest = re.search(r"current snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
        sidecar = source / "Angels" / "Seed" / "gallery" / "seed-notes.json"
        sidecar.write_text('{"keep": false}', encoding="utf-8")
        code, text = self.run_current_main(
            main, production, cfg, *argv, "--snapshot-sha256", digest, "--apply",
        )
        self.assertEqual(code, 1)
        self.assertIn("differs from the reviewed", text)
        self.assertFalse(out_root.exists())

        # Missing face-quality data remains a visible hold, not a non-rival.
        data = json.loads(cache.read_text("utf-8"))
        digest_key = hashlib.sha1(
            (source / "Angels" / "Rival" / "gallery" / "rival_image_2.jpg").read_bytes()
        ).hexdigest()
        data["emb"][digest_key].pop("f2")
        cache.write_text(json.dumps(data), encoding="utf-8")
        code, text = self.run_current_main(main, production, cfg, *argv)
        self.assertEqual(code, 0, text)
        self.assertIn("missing or invalid second-face ratio evidence", text)
        self.assertIn("Angels/Rival", text)

        # A missing cached vector also becomes a conservative quality hold.
        data = json.loads(cache.read_text("utf-8"))
        data["emb"].pop(hashlib.sha1(
            (source / "Angels" / "Rival" / "gallery" / "rival_image_2.jpg").read_bytes()
        ).hexdigest())
        cache.write_text(json.dumps(data), encoding="utf-8")
        code, text = self.run_current_main(main, production, cfg, *argv)
        self.assertEqual(code, 0, text)
        self.assertIn("conservative unscored folders: 2", text)
        self.assertIn("Angels/Rival", text)
        self.assertFalse(out_root.exists())

    def test_full_snapshot_binds_source_copies_both_origins_and_checks(self):
        main = self.base / "Main" / "Sovereign Territories Sandbox"
        production = self.base / "Production" / "Sovereign Territories"
        for kind, source in (("production", production), ("working", main / "Working")):
            with self.subTest(kind=kind):
                (source / "Sisters" / "A" / "gallery").mkdir(parents=True)
                (source / "Various" / "gallery").mkdir(parents=True)
                photo = source / "Sisters" / "A" / "gallery" / "a_image_1.jpg"
                photo.write_bytes(b"photo")
                (source / ".likeness-library.json").write_text(
                    json.dumps({"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}),
                    encoding="utf-8",
                )
                for folder in ("_BACKUP", "_Archive", "_REPORTS"):
                    (source / folder).mkdir()
                    (source / folder / "history.txt").write_bytes(b"history")
                out_root = self.base / kind / "Sovereign Territories Sandbox" / "Working"
                common = ("--name", kind, "--mode", "snapshot", "--snapshot-source", kind,
                          "--out-root", str(out_root), "--disposable-no-backup")
                with mock.patch.object(us.cw, "load_cfg", return_value={}), \
                        mock.patch.object(us.cw, "production_root", return_value=production), \
                        mock.patch.object(us.cw, "sandbox_work_root", return_value=main / "Working"), \
                        mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}):
                    code, text = self.run_main(*common)
                    self.assertEqual(code, 0, text)
                    digest = re.search(r"snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
                    self.assertFalse(out_root.parent.exists())
                    photo.write_bytes(b"changed")
                    code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
                    self.assertEqual(code, 1)
                    self.assertIn("differs from the reviewed", text)
                    self.assertFalse(out_root.exists())
                    photo.write_bytes(b"photo")
                    code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
                    self.assertEqual(code, 0, text)
                    self.assertEqual((out_root / "Sisters" / "A" / "gallery" / photo.name).read_bytes(), b"photo")
                    self.assertTrue((out_root / "Various" / "gallery").is_dir())
                    self.assertFalse((out_root / "_backup").exists())
                    self.assertFalse((out_root / "_archive").exists())
                    self.assertFalse((out_root.parent / "Universe-Source").exists())
                    self.assertEqual((source / "_REPORTS" / "history.txt").read_bytes(), b"history")
                    code, text = self.run_main("--name", kind, "--mode", "snapshot",
                                               "--out-root", str(out_root), "--check")
                    self.assertEqual(code, 0, text)
                    (out_root / "Sisters" / "A" / "gallery" / photo.name).write_bytes(b"tampered")
                    code, text = self.run_main("--name", kind, "--mode", "snapshot",
                                               "--out-root", str(out_root), "--check")
                    self.assertEqual(code, 1, text)
                    self.assertIn("snapshot-file:FAILED", text)
                    (out_root / "Sisters" / "A" / "gallery" / photo.name).write_bytes(b"photo")
                    (out_root / "Various" / "gallery").rmdir()
                    code, text = self.run_main("--name", kind, "--mode", "snapshot",
                                               "--out-root", str(out_root), "--check")
                    self.assertEqual(code, 1, text)
                    self.assertIn("snapshot-directory:FAILED", text)

    def test_snapshot_preserves_valid_working_local_selection(self):
        main = self.base / "Main" / "Sovereign Territories Sandbox"
        source = main / "Working"
        production = self.base / "Production" / "Sovereign Territories"
        photo = source / "Sisters" / "Nyx" / "gallery" / "nyx_image_123457.jpg"
        photo.parent.mkdir(parents=True)
        photo.write_bytes(b"selected photo")
        (source / ".likeness-library.json").write_text(
            json.dumps({"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}), encoding="utf-8",
        )
        cfg = {"paths": {"sandboxWorkingRoot": str(source)}, "photos": {"Nyx": "nyx_image_123456.jpg"}}
        stage = source / "_reports" / "selection-stage"
        stage.mkdir(parents=True)
        bindings = cast_workflow.local_replacement_plan(cfg, [{
            "identity": "Sisters/Nyx", "photoId": "photo:image_123456",
            "replacement": {"photoId": "photo:image_123457", "finalPath": photo.relative_to(source).as_posix()},
        }])
        relative = cast_workflow.stage_local_selection(cfg, source, stage, bindings)
        selection = source / pathlib.PurePosixPath(relative)
        selection.parent.mkdir(parents=True, exist_ok=True)
        selection.write_bytes((stage / pathlib.PurePosixPath(relative)).read_bytes())
        out_root = self.base / "clone" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "clone", "--mode", "snapshot", "--snapshot-source", "working",
                  "--out-root", str(out_root), "--disposable-no-backup")
        with mock.patch.object(us.cw, "load_cfg", return_value=cfg), \
                mock.patch.object(us.cw, "production_root", return_value=production), \
                mock.patch.object(us.cw, "sandbox_work_root", return_value=source), \
                mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}):
            code, text = self.run_main(*common)
            self.assertEqual(code, 0, text)
            digest = re.search(r"snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
            code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
            self.assertEqual(code, 0, text)
            self.assertTrue(cast_workflow.automatic_replacement_allowed(cfg, out_root))
            effective = cast_workflow.effective_for_root(cfg, out_root)
            self.assertEqual(effective["photos"]["Nyx"], "nyx_image_123457_944x1104.png")
            self.assertEqual(cfg["photos"]["Nyx"], "nyx_image_123456.jpg")
            manifest = out_root / "_reports" / "library" / "universe" / "universe-manifest.json"
            original = manifest.read_bytes()
            altered = json.loads(original)
            altered["snapshotBinding"]["destination"] = str(source)
            manifest.write_text(json.dumps(altered), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "binding is invalid"):
                cast_workflow.effective_for_root(cfg, out_root)
            manifest.write_bytes(original)
            (out_root / photo.relative_to(source)).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "changed"):
                cast_workflow.effective_for_root(cfg, out_root)

    def test_snapshot_regenerates_proven_derivative_instead_of_copying_it(self):
        main = self.base / "Main" / "Sovereign Territories Sandbox"
        production = self.base / "Production" / "Sovereign Territories"
        photo = production / "Sisters" / "A" / "gallery" / "a_image_1.jpg"
        photo.parent.mkdir(parents=True)
        Image.new("RGB", (800, 1100), (20, 40, 60)).save(photo, format="JPEG")
        (production / ".likeness-library.json").write_text(
            json.dumps({"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}), encoding="utf-8",
        )
        box = [.35, .2, .25, .25]
        derivatives.maintain(photo, box, 200, apply=True, faces=1)
        derived, _ = derivatives.verified(photo, "padded", box)
        expected = derived.read_bytes()
        out_root = self.base / "clone" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "clone", "--mode", "snapshot", "--snapshot-source", "production",
                  "--out-root", str(out_root), "--disposable-no-backup")
        copied = []
        copy_verified = us._copy_verified

        def capture(source, *args, **kwargs):
            copied.append(pathlib.Path(source))
            return copy_verified(source, *args, **kwargs)

        with mock.patch.object(us.cw, "load_cfg", return_value={}), \
                mock.patch.object(us.cw, "production_root", return_value=production), \
                mock.patch.object(us.cw, "sandbox_work_root", return_value=main / "Working"), \
                mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}), \
                mock.patch.object(us, "_copy_verified", side_effect=capture):
            code, text = self.run_main(*common)
            self.assertEqual(code, 0, text)
            digest = re.search(r"snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
            code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
            self.assertEqual(code, 0, text)
            self.assertNotIn(derived, copied)
            self.assertEqual((out_root / derived.relative_to(production)).read_bytes(), expected)

    def test_snapshot_refuses_source_changes_during_copy_and_preserves_stage(self):
        main = self.base / "Main" / "Sovereign Territories Sandbox"
        production = self.base / "Production" / "Sovereign Territories"
        photo = production / "Various" / "gallery" / "image_1.jpg"
        photo.parent.mkdir(parents=True)
        photo.write_bytes(b"before")
        (production / ".likeness-library.json").write_text(
            json.dumps({"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}), encoding="utf-8",
        )
        out_root = self.base / "clone" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "clone", "--mode", "snapshot", "--snapshot-source", "production",
                  "--out-root", str(out_root), "--disposable-no-backup")
        copy_verified = us._copy_verified

        def mutate_after_copy(source, *args, **kwargs):
            result = copy_verified(source, *args, **kwargs)
            if pathlib.Path(source) == photo:
                photo.write_bytes(b"after")
            return result

        with mock.patch.object(us.cw, "load_cfg", return_value={}), \
                mock.patch.object(us.cw, "production_root", return_value=production), \
                mock.patch.object(us.cw, "sandbox_work_root", return_value=main / "Working"), \
                mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}):
            code, text = self.run_main(*common)
            self.assertEqual(code, 0, text)
            digest = re.search(r"snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
            with mock.patch.object(us, "_copy_verified", side_effect=mutate_after_copy):
                code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
            self.assertEqual(code, 1, text)
            self.assertIn("changed while copying", text)
            self.assertFalse(out_root.exists())
            self.assertTrue((out_root.parent / "Working.universe-staging").is_dir())
            self.assertEqual(photo.read_bytes(), b"after")

    def test_snapshot_localizes_external_catalogue(self):
        main = self.base / "Main" / "Sovereign Territories Sandbox"
        production = self.base / "Production" / "Sovereign Territories"
        (production / "Various" / "gallery").mkdir(parents=True)
        (production / "Various" / "gallery" / "image_1.jpg").write_bytes(b"photo")
        catalog = self.base / "catalogue.json"
        catalog.write_text(json.dumps({"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}),
                           encoding="utf-8")
        out_root = self.base / "clone" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "clone", "--mode", "snapshot", "--snapshot-source", "production",
                  "--out-root", str(out_root), "--disposable-no-backup")
        with mock.patch.object(us.cw, "load_cfg", return_value={}), \
                mock.patch.object(us.cw, "production_root", return_value=production), \
                mock.patch.object(us.cw, "sandbox_work_root", return_value=main / "Working"), \
                mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}), \
                mock.patch.object(us.metadata, "CATALOG_PATH", catalog):
            code, text = self.run_main(*common)
            self.assertEqual(code, 0, text)
            digest = re.search(r"snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
            code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
            self.assertEqual(code, 0, text)
            self.assertEqual((out_root / ".likeness-library.json").read_bytes(), catalog.read_bytes())
            self.assertFalse((production / ".likeness-library.json").exists())
            code, text = self.run_main("--name", "clone", "--mode", "snapshot",
                                       "--out-root", str(out_root), "--check")
            self.assertEqual(code, 0, text)

    def test_snapshot_preserves_retained_preparation_without_report_history(self):
        from tools.art.likeness_library import retained_preparation

        main = self.base / "Main" / "Sovereign Territories Sandbox"
        source = main / "Working"
        production = self.base / "Production" / "Sovereign Territories"
        native = source / "Prospects" / "Owner" / "gallery" / "owner_image_123.jpg"
        native.parent.mkdir(parents=True)
        native.write_bytes(b"selected native")
        (source / ".likeness-library.json").write_text(
            json.dumps({"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}), encoding="utf-8",
        )
        preparation = self.base / "preparation"
        preparation.mkdir()
        original = preparation / "original.jpg"
        original.write_bytes(b"retained original")
        variant = preparation / "native.jpg"
        variant.write_bytes(native.read_bytes())
        detail = preparation / "detail.html"
        detail.write_text("<html><body></body></html>", encoding="utf-8")
        thumbnail = preparation / "thumbnail.jpg"
        thumbnail.write_bytes(b"thumbnail")
        relative = native.relative_to(source).as_posix()
        row = {
            "source": relative, "photoId": us.metadata.photo_id_from_name(native.name),
            "sourceSha256": us.metadata.content_sha256(original), "retained": original.name,
            "detail": detail.name, "detailSha256": us.metadata.content_sha256(detail),
            "sourceScope": {"matchingDomain": "general"}, "processing": {"final": "composition"},
            "variants": {"composition": {
                "path": variant.name, "sha256": us.metadata.content_sha256(variant),
                "thumbnail": thumbnail.name, "thumbnailSha256": us.metadata.content_sha256(thumbnail),
            }},
        }
        out_root = self.base / "clone" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "clone", "--mode", "snapshot", "--snapshot-source", "working",
                  "--out-root", str(out_root), "--disposable-no-backup")
        with mock.patch.object(us.cw, "load_cfg", return_value={}), \
                mock.patch.object(us.cw, "production_root", return_value=production), \
                mock.patch.object(us.cw, "sandbox_work_root", return_value=source), \
                mock.patch.object(us, "default_paths", return_value={"mainSandbox": main}):
            retained_preparation.stage_photo(source, relative, preparation, row, recipe={"id": "test"})
            self.assertIsNotNone(retained_preparation.verify_link(source, native))
            code, text = self.run_main(*common)
            self.assertEqual(code, 0, text)
            digest = re.search(r"snapshot SHA-256: ([0-9a-f]{64})", text).group(1)
            code, text = self.run_main(*common, "--snapshot-sha256", digest, "--apply")
            self.assertEqual(code, 0, text)
            clone_native = out_root / pathlib.PurePosixPath(relative)
            self.assertIsNotNone(retained_preparation.verify_link(out_root, clone_native))
            self.assertFalse((out_root / "_reports" / "preparation").exists())

    def test_empty_mode_copies_source_folder_and_check_rehashes(self):
        source = self.base / "Most Wanted"
        source.mkdir()
        (source / "one_image_1.jpg").write_bytes(b"one")
        (source / "Two.PNG").write_bytes(b"two")
        (source / "notes.txt").write_text("not a photo", encoding="utf-8")
        (source / "nested").mkdir()
        os.utime(source / "one_image_1.jpg", ns=(1_500_000_000_000_000_000, 1_500_000_000_000_000_000))
        before = {path.name: path.read_bytes() for path in source.iterdir() if path.is_file()}
        out_root = self.base / "u" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "mw", "--mode", "empty", "--out-root", str(out_root))
        code, text = self.run_main(*common, "--source-folder", str(source))
        self.assertEqual(code, 0, text)
        self.assertIn("images to copy: 2", text)
        self.assertFalse(out_root.parent.exists())
        code, text = self.run_main(*common, "--source-folder", str(source), "--apply")
        self.assertEqual(code, 0, text)
        gallery = out_root / "Various" / "gallery"
        self.assertEqual(sorted(path.name for path in gallery.iterdir()), ["Two.PNG", "one_image_1.jpg"])
        self.assertEqual((gallery / "one_image_1.jpg").stat().st_mtime_ns, 1_500_000_000_000_000_000)
        self.assertEqual({path.name: path.read_bytes() for path in source.iterdir() if path.is_file()}, before)
        manifest = json.loads((out_root / "_reports" / "library" / "universe" / "universe-manifest.json")
                              .read_text("utf-8"))
        self.assertEqual(manifest["mode"], "empty")
        self.assertEqual(manifest["counts"]["photos"], 2)
        self.assertEqual({row["name"] for row in manifest["skipped"]}, {"notes.txt", "nested"})
        self.assertEqual(len(manifest["files"]), 4)
        self.assertTrue((out_root / "README-universe.md").is_file())
        self.assertNotIn("seed --apply", (out_root / "README-universe.md").read_text("utf-8"))
        self.assertFalse((out_root.parent / "Working.universe-staging").exists())

        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 0, text)
        self.assertIn("working-photo:verified: 2", text)
        self.assertIn("universe-source:verified: 2", text)
        code, text = self.run_main(*common, "--source-folder", str(source), "--apply")
        self.assertEqual(code, 1)
        self.assertIn("refusing to reuse", text)

        (gallery / "Two.PNG").write_bytes(b"edited")
        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 1, text)
        self.assertIn("working-photo:FAILED: 1", text)
        runs = out_root / "_reports" / "runs"
        runs.mkdir(parents=True)
        (runs / "normal-rebase-x.json").write_text(json.dumps({"status": "applied"}), encoding="utf-8")
        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 0, text)
        self.assertIn("working-photo:moved-by-applied-rebase: 1", text)
        (out_root.parent / "Universe-Source" / "Various" / "gallery" / "Two.PNG").write_bytes(b"edited")
        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 1, text)
        self.assertIn("universe-source:FAILED: 1", text)

    def test_source_various_keeps_named_folders_as_named_intake(self):
        source = self.base / "Various"
        (source / "gallery").mkdir(parents=True)
        (source / "gallery" / "u1.jpg").write_bytes(b"u1")
        (source / "Ada Vale").mkdir()
        (source / "Ada Vale" / "a1.jpg").write_bytes(b"a1")
        (source / "Ada Vale" / "x_drake.txt").write_bytes(b"character marker")
        (source / "Ada Vale" / "z_ada_vale.txt").write_bytes(b"person marker")
        (source / "Ada Vale" / "notes.txt").write_bytes(b"not an identity marker")
        (source / "Ada Vale" / "gallery").mkdir()
        (source / "Ada Vale" / "gallery" / "a2.png").write_bytes(b"a2")
        (source / "Ada Vale" / "deep").mkdir()
        (source / "Various" / "gallery").mkdir(parents=True)
        (source / "Various" / "direct.jpg").write_bytes(b"unnamed direct")
        (source / "Various" / "gallery" / "nested.png").write_bytes(b"unnamed nested")
        (source / "_hold").mkdir()
        (source / "loose.jpg").write_bytes(b"loose")
        out_root = self.base / "w" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "mw", "--mode", "empty", "--out-root", str(out_root), "--source-various", str(source))
        code, text = self.run_main(*common, "--apply")
        self.assertEqual(code, 0, text)
        self.assertIn("Various/Ada Vale/gallery: 2", text)
        self.assertIn("Various/gallery: 3", text)
        self.assertTrue((out_root / "Various" / "gallery" / "u1.jpg").is_file())
        self.assertTrue((out_root / "Various" / "gallery" / "direct.jpg").is_file())
        self.assertTrue((out_root / "Various" / "gallery" / "nested.png").is_file())
        self.assertEqual(sorted(path.name for path in (out_root / "Various" / "Ada Vale" / "gallery").iterdir()),
                         ["a1.jpg", "a2.png"])
        self.assertEqual((out_root / "Various" / "Ada Vale" / "x_drake.txt").read_bytes(),
                         b"character marker")
        self.assertEqual((out_root / "Various" / "Ada Vale" / "z_ada_vale.txt").read_bytes(),
                         b"person marker")
        self.assertFalse((out_root / "Various" / "Ada Vale" / "notes.txt").exists())
        manifest = json.loads((out_root / "_reports" / "library" / "universe" / "universe-manifest.json")
                              .read_text("utf-8"))
        self.assertEqual(manifest["foldersCopied"], {"Various/Ada Vale/gallery": 2, "Various/gallery": 3})
        self.assertEqual(manifest["counts"]["identityMarkers"], 2)
        self.assertEqual({row["name"] for row in manifest["skipped"]},
                         {"Ada Vale/deep", "Ada Vale/notes.txt", "_hold", "loose.jpg"})
        readme = (out_root / "README-universe.md").read_text("utf-8")
        self.assertIn("directly\n   into `Various\\<Name>` or `Various\\<Name>\\gallery`", readme)
        self.assertIn("not a current inventory", readme)
        self.assertIn("--fresh-source-release --trusted-named-intake", readme)
        self.assertNotIn("seed --apply", readme)
        code, text = self.run_main("--name", "mw", "--mode", "empty", "--out-root", str(out_root), "--check")
        self.assertEqual(code, 0, text)
        self.assertIn("working-photo:verified: 5", text)
        self.assertIn("working-marker:verified: 2", text)
        self.assertIn("universe-source-marker:verified: 2", text)

        (source / "Ada Vale" / "gallery" / "a1.jpg").write_bytes(b"clash")
        code, text = self.run_main("--name", "mw2", "--mode", "empty", "--source-various", str(source),
                                   "--out-root", str(self.base / "x" / "Sovereign Territories Sandbox" / "Working"))
        self.assertEqual(code, 1)
        self.assertIn("same file name at both levels", text)

        (source / "Ada Vale" / "gallery" / "a1.jpg").unlink()
        (source / "Various" / "gallery" / "u1.jpg").write_bytes(b"duplicate unnamed")
        code, text = self.run_main("--name", "mw3", "--mode", "empty", "--source-various", str(source),
                                   "--out-root", str(self.base / "y" / "Sovereign Territories Sandbox" / "Working"))
        self.assertEqual(code, 1)
        self.assertIn("same file name in combined unnamed pool", text)

    def test_disposable_empty_universe_has_no_source_copy_and_reports_unverified_changes(self):
        source = self.base / "drop"
        source.mkdir()
        (source / "photo.jpg").write_bytes(b"original")
        out_root = self.base / "disposable" / "Sovereign Territories Sandbox" / "Working"
        common = ("--name", "throwaway", "--mode", "empty", "--out-root", str(out_root))
        code, text = self.run_main(*common, "--source-folder", str(source), "--disposable-no-backup")
        self.assertEqual(code, 0, text)
        self.assertIn("reset-only", text)
        self.assertFalse(out_root.exists())
        code, text = self.run_main(*common, "--source-folder", str(source), "--disposable-no-backup", "--apply")
        self.assertEqual(code, 0, text)
        self.assertFalse((out_root.parent / "Universe-Source").exists())
        self.assertEqual((source / "photo.jpg").read_bytes(), b"original")
        manifest = json.loads((out_root / "_reports" / "library" / "universe" / "universe-manifest.json").read_bytes())
        self.assertEqual(manifest["recovery"], "reset-only")
        self.assertEqual(len(manifest["files"]), 1)
        self.assertIn("--disposable-no-backup", (out_root / "README-universe.md").read_text("utf-8"))
        self.assertEqual(self.run_main(*common, "--check")[0], 0)
        (out_root / "Various" / "gallery" / "photo.jpg").write_bytes(b"changed")
        runs = out_root / "_reports" / "runs"
        runs.mkdir(parents=True)
        (runs / "normal-rebase-x.json").write_text(json.dumps({"status": "applied"}), encoding="utf-8")
        code, text = self.run_main(*common, "--check")
        self.assertEqual(code, 1)
        self.assertIn("no retained source copy", text)
        self.assertNotIn("moved-by-applied-rebase", text)

    def test_disposable_selected_universes_retain_working_evidence_without_source_copy(self):
        source_root = self.base / "source"
        run = source_root / "_reports" / "runs" / "fixture"
        prep = run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
        prep.mkdir(parents=True)
        (prep / "manifest.json").write_text("{}", encoding="utf-8")
        (run / "preparation-origin.complete.json").write_text(json.dumps({"root": str(source_root)}), encoding="utf-8")
        photo_path = source_root / "photo.jpg"
        photo_path.write_bytes(b"photo")
        evidence = source_root / "evidence.json"
        evidence.write_text("{}", encoding="utf-8")
        cache = source_root / "cache.json"
        cache.write_text("{}", encoding="utf-8")
        faces = source_root / "faces"
        faces.mkdir()
        (faces / "face.json").write_text("{}", encoding="utf-8")
        digest = hashlib.sha256(b"photo").hexdigest()
        paths = {"mainSandbox": self.base / "main", "preReceipt": evidence, "currentReceipt": evidence,
                 "currentReview": evidence, "cache": cache, "faceEvidence": faces,
                 "preparation": prep, "originals": []}
        for mode, disposable in (("blank", True), ("named", True), ("blank", False)):
            with self.subTest(mode=mode, disposable=disposable), contextlib.ExitStack() as stack:
                out_root = self.base / (mode + str(disposable)) / "Sovereign Territories Sandbox" / "Working"
                photo = {"destination": "Various/gallery/photo.jpg", "sourceSha256": digest,
                         "preSource": "original/photo.jpg", "photoId": "photo:1", "seedScore": 0.9,
                         "originalOwner": "A", "currentFolder": "A", "currentBucket": "gallery"}
                selection = {"seeds": {"A": ["A"]}, "photos": [photo]}
                args = types.SimpleNamespace(
                    out_root=out_root, name="test", mode=mode, seed=["A"], include=[],
                    expand_band="green", hop2_band="green", hops=1, max_photos=100,
                    disposable_no_backup=disposable, pre_receipt=None, current_receipt=None,
                    current_review=None, source_cache=None, face_evidence=None, preparation=None,
                    preparation_sha256=us._sha256(prep / "manifest.json"), originals=[])
                patches = {
                    "validate_out_root": out_root, "load_pre_rows": [], "load_review_records": [],
                    "load_current_moves": [], "current_placements": {},
                    "load_preparation": ({}, {}), "effective_settings": {"minFace": 0},
                    "select_universe": selection, "assign_destinations": [], "_counts": {},
                    "_thumbnail": "thumbnail", "membership_html": "membership",
                }
                for name, result in patches.items():
                    stack.enter_context(mock.patch.object(us, name, return_value=result))
                stack.enter_context(mock.patch.object(us, "_print_preview"))
                stack.enter_context(mock.patch.object(us.engine, "Cache"))
                stack.enter_context(mock.patch.object(us, "Vectors"))
                lookup = stack.enter_context(mock.patch.object(us, "Originals")).return_value
                lookup.find.return_value = ("source", photo_path)
                stack.enter_context(mock.patch.object(
                    us.cw, "storage_root", side_effect=lambda cfg, kind, root: root / ("_reports" if kind == "reports" else "_likeness")))
                self.assertEqual(us.build(args, {}, POLICY, paths, apply=True), 0)
                self.assertEqual((out_root.parent / "Universe-Source").exists(), not disposable)
                self.assertEqual((out_root / "Various" / "gallery" / "photo.jpg").read_bytes(), b"photo")
                manifest = json.loads((out_root / "_reports" / "library" / "universe" /
                                       "universe-manifest.json").read_text("utf-8"))
                self.assertEqual(manifest["recovery"], "reset-only" if disposable else "universe-source")
                self.assertTrue(any(row["kind"] == "preparation" for row in manifest["files"]))
                self.assertTrue(any(row["kind"] == "working-likeness" for row in manifest["files"]))
                self.assertEqual(any(row["kind"] == "universe-source" for row in manifest["files"]),
                                 not disposable)
                self.assertEqual(us.check(args, {}), 0)
                runs = out_root / "_reports" / "runs"
                runs.mkdir(parents=True, exist_ok=True)
                (runs / "normal-rebase-test.json").write_text('{"status": "applied"}', encoding="utf-8")
                (out_root / "Various" / "gallery" / "photo.jpg").write_bytes(b"changed")
                self.assertEqual(us.check(args, {}), 1 if disposable else 0)
                self.assertEqual(photo_path.read_bytes(), b"photo")

    def test_workflow_selected_arrival_is_reported_not_changed(self):
        folder = self.base / "drop"
        folder.mkdir()
        (folder / "facebook_111_7513773530805044436.jpg").write_bytes(b"selected photo")
        (folder / "angelica_image_7513773530805044436.jpg").write_bytes(b"already id-bearing")
        (folder / "facebook_222_42.jpg").write_bytes(b"other")
        cfg = {"photos": {"hero": "angelica_image_7513773530805044436_944x1104.png"},
               "flows": {"f": {"photos": {"x": 7}}}}
        found = us.workflow_selected_arrivals(sorted(folder.iterdir()), cfg)
        self.assertEqual(found, [{"name": "facebook_111_7513773530805044436.jpg",
                                  "photoId": "photo:image_7513773530805044436",
                                  "workflowPhoto": "angelica_image_7513773530805044436_944x1104.png"}])
        self.assertEqual(us.workflow_selected_arrivals(sorted(folder.iterdir()), {}), [])

    def test_cli_argument_guards(self):
        out_root = str(self.base / "v" / "Sovereign Territories Sandbox" / "Working")
        for argv, message in (
            (("--name", "x", "--out-root", out_root), "--seed is required"),
            (("--name", "x", "--mode", "empty", "--seed", "A", "--out-root", out_root), "no --seed"),
            (("--name", "x", "--seed", "A", "--source-folder", str(self.base), "--out-root", out_root),
             "requires --mode empty"),
            (("--name", "x", "--seed", "A", "--source-various", str(self.base), "--out-root", out_root),
             "requires --mode empty"),
            (("--name", "x", "--mode", "empty", "--source-folder", str(self.base), "--source-various",
              str(self.base), "--out-root", out_root), "either"),
            (("--name", "x", "--mode", "empty", "--check", "--disposable-no-backup"), "only for preview"),
            (("--name", "bad name", "--mode", "empty"), "--name must be"),
        ):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                self.run_main(*argv)
        code, text = self.run_main("--name", "x", "--mode", "empty", "--out-root", out_root,
                                   "--source-folder", str(self.base / "missing"))
        self.assertEqual(code, 1)
        self.assertIn("not a plain folder", text)

    def test_membership_report_escapes_and_embeds_thumbnails(self):
        selection = {"photos": [{"photoId": "photo:image_1", "preSource": "A/<b>.jpg", "originalOwner": "Angels/<A>",
                                 "currentFolder": "Angels/A", "currentBucket": "Gallery", "seedScore": .5, "hop": 0}],
                     "centering": "fixture", "band": "yellow", "bandMinimum": .3, "hop2Band": "green",
                     "hop2Minimum": .55, "notFound": ["Ghost"], "identities": [], "interestingNotIncluded": [],
                     "boundedOut": [], "excluded": []}
        manifest = {"name": "u", "mode": "blank", "selection": selection, "counts": {"photos": 1},
                    "parameters": {"seeds": ["A"]}}
        page = us.membership_html(manifest, {"photo:image_1": "data:image/jpeg;base64,AAAA"})
        self.assertIn("Angels/&lt;A&gt; (1)", page)
        self.assertIn("Angels/A / Gallery (1)", page)
        self.assertIn("data:image/jpeg;base64,AAAA", page)
        self.assertIn("Ghost", page)
        self.assertNotIn("<b>.jpg", page)


if __name__ == "__main__":
    unittest.main()
