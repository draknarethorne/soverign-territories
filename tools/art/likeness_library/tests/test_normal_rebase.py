import contextvars
import contextlib
import copy
import hashlib
import io
import json
import os
import pathlib
import runpy
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import numpy as np
from PIL import Image

from tools.art import machine_tuning, originals
from tools.art.likeness_library import metadata, named_intake, normal_products, normal_rebase


ROOT = pathlib.Path(__file__).resolve().parents[4]


class TrustedReclaimTests(unittest.TestCase):
    def setUp(self):
        self.old = "person_" + "a" * 32
        self.target = "person_" + "b" * 32
        self.catalog = {
            "schemaVersion": 1, "actions": [], "photos": {},
            "people": {
                self.old: {"id": self.old, "folder": "Potentials/Old", "displayName": "Old",
                           "folderHistory": [], "identityAnchors": []},
                self.target: {"id": self.target, "folder": "Prospects/Trusted", "displayName": "Trusted",
                              "folderHistory": [], "identityAnchors": []},
            },
        }
        self.first = "Potentials/Old/gallery/old_image_1.jpg"
        self.second = "Potentials/Old/review/old_image_2.jpg"
        self.incoming = "Various/Trusted/gallery/facebook_1_2.jpg"
        self.moves = [
            {"source": self.first, "destination": "Prospects/Trusted/gallery/trusted_image_1.jpg",
             "photoId": "photo:image_1", "normalAdmission": True},
            {"source": self.incoming, "destination": "Prospects/Trusted/gallery/trusted_image_2.jpg",
             "photoId": "photo:image_2", "sha256": "a" * 64,
             "normalAdmission": True, "trustedNamedIntake": True},
        ]
        self.archives = {self.second: {
            "source": self.second, "destination": "_duplicates/old_image_2.jpg",
            "selectedSource": self.incoming, "photoId": "photo:image_2", "sha256": "a" * 64,
        }}
        self.retired = [{"source": "Potentials/Old", "photos": [
            {"source": self.first, "destination": self.moves[0]["destination"]},
            {"source": self.second, "destination": self.archives[self.second]["destination"]},
        ]}]
        self.bindings = {"Trusted": "Prospects/Trusted"}

    def plan(self):
        return named_intake.plan_complete_reclaims(
            self.retired, self.moves, self.archives, self.bindings, self.catalog,
        )

    def test_complete_reclaim_includes_old_review_and_trusted_archive(self):
        result = self.plan()
        self.assertEqual(result["held"], [])
        self.assertEqual(result["complete"], [{
            "sourceFolder": "Potentials/Old", "sourcePersonId": self.old,
            "destinationFolder": "Prospects/Trusted",
            "photoIds": ["photo:image_1", "photo:image_2"],
        }])

    def test_partial_split_or_tentative_recovery_does_not_merge_old_identity(self):
        self.retired.clear()
        self.assertEqual(self.plan()["complete"], [])
        self.setUp()
        self.moves[0]["destination"] = "Models/Other/gallery/other_image_1.jpg"
        result = self.plan()
        self.assertEqual(result["complete"], [])
        self.assertTrue(result["held"])
        self.setUp()
        self.moves[0]["destination"] = "Prospects/Trusted/review/trusted_image_1.jpg"
        result = self.plan()
        self.assertEqual(result["complete"], [])
        self.assertTrue(result["held"])

    def test_different_bytes_under_same_id_do_not_prove_complete_reclaim(self):
        self.archives[self.second]["sha256"] = "b" * 64
        result = self.plan()
        self.assertEqual(result["complete"], [])
        self.assertTrue(result["held"])

    def test_complete_reclaim_preserves_old_record_and_membership_lineage(self):
        result = self.plan()["complete"]
        for photo_id in ("photo:image_1", "photo:image_2"):
            self.catalog["photos"][photo_id] = {
                "contentSha256": "a" * 64, "protected": False,
                "membership": {"personId": self.target, "groupId": None, "status": "supported",
                               "coreUse": False, "reason": "fixture", "referenceVersion": "1" * 64},
            }
        named_intake.apply_complete_reclaims(self.catalog, result)
        self.assertEqual(self.catalog["people"][self.old]["mergedInto"], self.target)
        self.assertEqual(self.catalog["people"][self.old]["displayName"], "Old")
        for photo in self.catalog["photos"].values():
            self.assertIn(self.old, photo["membership"]["sourcePersonIds"])
        metadata.validate_catalog(self.catalog)

    def test_protected_or_referenced_old_identity_is_held(self):
        self.catalog["people"][self.old]["protected"] = True
        result = self.plan()
        self.assertEqual(result["complete"], [])
        self.assertIn("protected", result["held"][0]["reason"])


class ReleasedPhotoBindingsTests(unittest.TestCase):
    def setUp(self):
        self.a = "a" * 64
        self.b = "b" * 64
        self.c = "c" * 64
        self.reports = [
            {"moves": [
                {"photoId": "photo:a", "source": "Sisters/A/gallery/a.jpg",
                 "destination": "Various/review/a.jpg", "sha256": self.a},
                {"photoId": "photo:b", "source": "Models/B/gallery/b.jpg",
                 "destination": "Angels/C/review/b.jpg", "sha256": self.b},
            ]},
            {"moves": [
                {"photoId": "photo:a", "source": "Various/review/a.jpg",
                 "destination": "Potentials/D/gallery/a.jpg", "sha256": self.a},
                {"photoId": "photo:c", "source": "Models/E/gallery/c.jpg",
                 "destination": "Various/review/c.jpg", "sha256": self.c},
            ]},
        ]
        self.inventory = [
            {"photoId": "photo:c", "source": "Various/review/c.jpg", "sourceHash": self.c},
            {"photoId": "photo:a", "source": "Potentials/D/gallery/a.jpg", "sourceHash": self.a},
            {"photoId": "photo:b", "source": "Angels/C/review/b.jpg", "sourceHash": self.b},
            {"photoId": "photo:other", "source": "Various/gallery/other.jpg", "sourceHash": self.a},
        ]

    def bindings(self, reports=None, inventory=None):
        return normal_rebase._released_photo_bindings(
            self.reports if reports is None else reports,
            self.inventory if inventory is None else inventory,
        )

    def test_conserves_distinct_ids_and_latest_named_and_various_locations(self):
        expected = [
            {"photoId": "photo:a", "currentPath": "Potentials/D/gallery/a.jpg", "sha256": self.a},
            {"photoId": "photo:b", "currentPath": "Angels/C/review/b.jpg", "sha256": self.b},
            {"photoId": "photo:c", "currentPath": "Various/review/c.jpg", "sha256": self.c},
        ]
        before = copy.deepcopy((self.reports, self.inventory))
        self.assertEqual(self.bindings(), expected)
        self.assertEqual(self.bindings(inventory=list(reversed(self.inventory))), expected)
        self.assertEqual((self.reports, self.inventory), before)

    def test_release_roles_preserve_nonvoting_duplicates(self):
        bindings = self.bindings()
        active = [{**row, "sourceStatus": "eligible"} for row in self.inventory[1:3]]
        held = [{**self.inventory[0], "sourceStatus": "same-content-nonvoting"}]
        self.assertEqual(normal_rebase._released_candidate_roles(bindings, active, held), {
            "photo:a": "candidate",
            "photo:b": "candidate",
            "photo:c": "nonvoting-candidate",
        })

    def test_release_roles_refuse_missing_conflicting_or_blocked_rows(self):
        bindings = self.bindings()
        active = [{**row, "sourceStatus": "eligible"} for row in self.inventory[:3]]
        with self.assertRaisesRegex(ValueError, "missing"):
            normal_rebase._released_candidate_roles(bindings, active[:-1], [])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            normal_rebase._released_candidate_roles(bindings, active, [active[0]])
        blocked = copy.deepcopy(active)
        blocked[0]["sourceStatus"] = "held"
        with self.assertRaisesRegex(ValueError, "unresolved"):
            normal_rebase._released_candidate_roles(bindings, blocked, [])

    def test_rejects_discontinuous_or_changed_later_move(self):
        for field, value in (("source", "Various/review/wrong.jpg"), ("sha256", self.b)):
            reports = copy.deepcopy(self.reports)
            reports[1]["moves"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "discontinuous"):
                self.bindings(reports=reports)

    def test_five_reports_can_return_to_a_former_location(self):
        reports = copy.deepcopy(self.reports) + [
            {"moves": []},
            {"moves": [{"photoId": "photo:a", "source": "Potentials/D/gallery/a.jpg",
                        "destination": "Sisters/A/gallery/a.jpg", "sha256": self.a}]},
            {"moves": []},
        ]
        inventory = copy.deepcopy(self.inventory)
        inventory[1]["source"] = "Sisters/A/gallery/a.jpg"
        result = self.bindings(reports=reports, inventory=inventory)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["currentPath"], "Sisters/A/gallery/a.jpg")

    def test_larger_five_report_cohort_retains_every_distinct_id(self):
        reports = [{"moves": []} for _ in range(5)]
        inventory = []
        for index in range(37):
            photo_id = f"photo:{index:03d}"
            checksum = hashlib.sha256(photo_id.encode()).hexdigest()
            source = f"Models/Former/gallery/{index}.jpg"
            destination = (f"Various/review/{index}.jpg" if index % 2
                           else f"Potentials/Target/gallery/{index}.jpg")
            reports[index % 3]["moves"].append({
                "photoId": photo_id, "source": source, "destination": destination, "sha256": checksum,
            })
            if index % 3 == 0:
                final = f"Angels/Target/review/{index}.jpg"
                reports[4]["moves"].append({
                    "photoId": photo_id, "source": destination, "destination": final, "sha256": checksum,
                })
                destination = final
            inventory.append({"photoId": photo_id, "source": destination, "sourceHash": checksum})
        result = self.bindings(reports=reports, inventory=inventory)
        self.assertEqual(len(result), len(inventory))
        self.assertEqual({row["photoId"] for row in result}, {row["photoId"] for row in inventory})

    def test_rejects_missing_stale_or_ambiguous_inventory(self):
        for replacement in (None, {"photoId": "photo:a", "source": "wrong/a.jpg", "sourceHash": self.a},
                            {"photoId": "photo:a", "source": "Potentials/D/gallery/a.jpg", "sourceHash": self.b},
                            {"photoId": "photo:a", "source": "potentials/d/gallery/a.jpg", "sourceHash": self.a},
                            {"photoId": None, "source": "Potentials/D/gallery/a.jpg", "sourceHash": self.a}):
            inventory = [row for row in self.inventory if row["photoId"] != "photo:a"]
            if replacement is not None:
                inventory.append(replacement)
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                self.bindings(inventory=inventory)
        for duplicate in (
            self.inventory[1],
            {"photoId": "photo:a", "source": "Various/gallery/another.jpg", "sourceHash": self.a},
            {"photoId": "photo:other", "source": "potentials/d/gallery/a.jpg", "sourceHash": self.a},
        ):
            with self.subTest(duplicate=duplicate), self.assertRaisesRegex(ValueError, "ambiguous"):
                self.bindings(inventory=[*self.inventory, duplicate])

    def test_rejects_duplicate_and_conflicting_moves(self):
        reports = copy.deepcopy(self.reports)
        reports[0]["moves"].append(copy.deepcopy(reports[0]["moves"][0]))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.bindings(reports=reports)
        reports = copy.deepcopy(self.reports)
        reports[1]["moves"][1]["destination"] = "Angels/C/review/b.jpg"
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.bindings(reports=reports)
        reports = copy.deepcopy(self.reports)
        reports[1]["moves"][1]["source"] = "Angels/C/review/b.jpg"
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.bindings(reports=reports)

    def test_rejects_incomplete_or_unsafe_evidence(self):
        for reports in ([], [{}], [{"moves": []}], [{"moves": [{}]}]):
            with self.subTest(reports=reports), self.assertRaises(ValueError):
                self.bindings(reports=reports)
        for field, value in (("photoId", ""), ("sha256", "z" * 64),
                             ("source", "../escape.jpg"), ("destination", "Various\\review\\a.jpg")):
            reports = copy.deepcopy(self.reports)
            reports[0]["moves"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.bindings(reports=reports)


class NormalRebaseTests(unittest.TestCase):
    def setUp(self):
        self.scratch = ROOT / "tmp" / "normal-flow-restoration"
        self.scratch.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=self.scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name) / "Working"
        self.root.mkdir()
        # Fixtures must not depend on the host machine's capacity or local tuning file.
        machine_default = mock.patch.object(normal_products, "default_workers", return_value=(1, "test fixture"))
        machine_default.start()
        self.addCleanup(machine_default.stop)
        no_local_file = mock.patch.object(machine_tuning, "LOCAL", self.root / "no-machine-tuning.local.json")
        no_local_file.start()
        self.addCleanup(no_local_file.stop)

    def photo(self, relative, data):
        path = self.root / pathlib.PurePosixPath(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def test_new_named_formation_accepts_empty_derivative_shell_but_not_files(self):
        shell = self.root / "Potentials" / "Nadia"
        for folder in ("gallery", "review", "944x1104/full", "944x1104/head", "944x1104/gallery/chest", "944x1104/review/full"):
            (shell / pathlib.PurePosixPath(folder)).mkdir(parents=True)
        args = (
            self.root, self.empty_catalog(), {"Nadia": "Potentials/Nadia"}, [], [], {},
            {"categoryAssignmentRules": [{"category": "Potentials", "minimumUsablePhotos": 3}]},
            lambda _photo, _source: {}, {},
        )
        self.assertIsNone(named_intake.new_named_formation(*args)["Nadia"]["category"])
        (shell / "944x1104" / "gallery" / "chest" / "unresolved.png").write_bytes(b"unresolved")
        with self.assertRaisesRegex(ValueError, "lacks identity evidence"):
            named_intake.new_named_formation(*args)

    def link_directory(self, link, destination):
        try:
            link.symlink_to(destination, target_is_directory=True)
        except OSError as exc:
            if os.name != "nt":
                self.skipTest(f"directory symlinks unavailable: {exc}")
            result = subprocess.run(
                [os.environ["COMSPEC"], "/c", "mklink", "/J", str(link), str(destination)],
                capture_output=True, text=True,
            )
            if result.returncode:
                self.skipTest(f"directory links unavailable: {result.stderr or result.stdout}")

    def test_selected_recovery_rejects_linked_run_directory(self):
        from tools.art.likeness_library import normal_named_import

        reports = self.root / "_reports"
        reports.mkdir()
        destination = self.root / "other"
        destination.mkdir()
        self.link_directory(reports / "runs", destination)
        api = SimpleNamespace(cw=SimpleNamespace(storage_root=lambda *_args, **_kwargs: reports))
        with self.assertRaisesRegex(ValueError, "linked/escaping"):
            normal_named_import._paths(self.root, {}, api, "run1")
        self.assertEqual(list(destination.iterdir()), [])

    def test_selected_recovery_rejects_linked_journal(self):
        from tools.art.likeness_library import normal_named_import

        reports = self.root / "_reports"
        run = reports / "runs" / "normal-named-intake-run1"
        run.mkdir(parents=True)
        destination = self.root / "other"
        destination.mkdir()
        self.link_directory(run / "publication-journal.json", destination)
        api = SimpleNamespace(
            cw=SimpleNamespace(storage_root=lambda *_args, **_kwargs: reports),
            configuration=lambda: {},
            domains=SimpleNamespace(CURRENT=contextvars.ContextVar("test-domain", default="general")),
        )
        with mock.patch.object(normal_named_import.sandbox, "is_sandbox_working_path", return_value=True):
            with self.assertRaisesRegex(ValueError, "linked/escaping"):
                normal_named_import.check_or_recover(self.root, "run1", api=api, recover=True, recover_apply=True)
        self.assertEqual(list(destination.iterdir()), [])

    def test_measurement_checkpoint_survives_abrupt_interruption(self):
        from tools.art.likeness_library import normal_named_import

        checkpoint = {
            "path": self.root / "reports" / "checkpoint.json", "runId": "run1",
            "scope": {"root": str(self.root)},
        }
        cache = SimpleNamespace(stat={}, emb={"old": {"faces": 0}}, centering_mean=[0.0],
                                centering_domain="general")
        normal_named_import._write_measurement_checkpoint(self.root, checkpoint, cache, ["old"])
        original = checkpoint["path"].read_bytes()
        script = """
import os, pathlib, sys
from types import SimpleNamespace
from unittest import mock
from tools.art.likeness_library import normal_named_import
root = pathlib.Path(sys.argv[1])
checkpoint = {"path": root / "reports" / "checkpoint.json", "runId": "run1", "scope": {"root": str(root)}}
cache = SimpleNamespace(stat={}, emb={"new": {"faces": 0}}, centering_mean=[0.0], centering_domain="general")
with mock.patch.object(normal_named_import.os, "replace", side_effect=lambda *_args: os._exit(23)):
    normal_named_import._write_measurement_checkpoint(root, checkpoint, cache, ["new"])
"""
        result = subprocess.run([sys.executable, "-c", script, str(self.root)], cwd=ROOT, capture_output=True)
        self.assertEqual(result.returncode, 23)
        self.assertEqual(checkpoint["path"].read_bytes(), original)
        self.assertEqual(len(list(checkpoint["path"].parent.glob("checkpoint.json.*.partial"))), 1)

    def test_measurement_cache_is_atomic_and_never_overwrites(self):
        from tools.art.likeness_library import normal_named_import

        target = self.root / "reports" / "measurements.json"
        script = """
import os, pathlib, sys
from unittest import mock
from tools.art.likeness_library import normal_named_import
root = pathlib.Path(sys.argv[1])
method = "rename" if os.name == "nt" else "link"
with mock.patch.object(normal_named_import.os, method, side_effect=lambda *_args: os._exit(23)):
    normal_named_import._write_measurement_cache(root, root / "reports" / "measurements.json", {"ok": True})
"""
        result = subprocess.run([sys.executable, "-c", script, str(self.root)], cwd=ROOT, capture_output=True)
        self.assertEqual(result.returncode, 23)
        self.assertFalse(target.exists())
        self.assertEqual(len(list(target.parent.glob("measurements.json.*.partial"))), 1)
        normal_named_import._write_measurement_cache(self.root, target, {"ok": True})
        original = target.read_bytes()
        with self.assertRaisesRegex(ValueError, "already exists"):
            normal_named_import._write_measurement_cache(self.root, target, {"ok": False})
        self.assertEqual(target.read_bytes(), original)

    def test_pending_named_sources_block_rebase_before_any_processing(self):
        source = self.photo("Various/Sydney Sky/gallery/facebook_123_456.jpg", b"trusted original")
        for apply in (False, True):
            with self.subTest(apply=apply):
                api = mock.Mock()
                with self.assertRaisesRegex(ValueError, "pending named folders: Various/Sydney Sky"):
                    normal_rebase._plan(self.root, "fast", "named-test", api=api, for_apply=apply)
                self.assertEqual(source.read_bytes(), b"trusted original")
                api.configuration.assert_not_called()

    def test_pool_and_empty_named_folders_do_not_trigger_named_source_guard(self):
        self.photo("Various/gallery/image_123.jpg", b"pool")
        self.photo("Various/duplicates/gallery/image_456.jpg", b"duplicate")
        (self.root / "Various" / "Empty Person" / "gallery").mkdir(parents=True)
        api = mock.Mock()
        api.configuration.side_effect = RuntimeError("configuration reached")
        with self.assertRaisesRegex(RuntimeError, "configuration reached"):
            normal_rebase._plan(self.root, "fast", "named-test", api=api)

    def test_named_inventory_binds_same_ids_and_distinguishes_different_bytes(self):
        self.photo("Various/Rachel/gallery/facebook_1_100.jpg", b"same")
        self.photo("Various/Rachel/gallery/facebook_1_101.jpg", b"new")
        self.photo("Various/Rachel/gallery/facebook_1_102.jpg", b"same")
        self.photo("Prospects/Old/gallery/old_image_100.jpg", b"same")
        self.photo("Prospects/Old/gallery/old_image_101.jpg", b"old")
        self.photo("Sisters/A/review/a_image_103.jpg", b"separate")
        api = self.stub_api([
            ("Various", "Various", self.root / "Various"),
            ("Prospects", "Old", self.root / "Prospects" / "Old"),
            ("Sisters", "A", self.root / "Sisters" / "A"),
        ])
        before = {p.relative_to(self.root).as_posix(): p.read_bytes()
                  for p in self.root.rglob("*") if p.is_file()}

        report = normal_rebase._named_intake_inventory(self.root, {}, api)
        rows = {row["photoId"]: row for row in report["namedSources"]}

        self.assertEqual(report, normal_rebase._named_intake_inventory(self.root, {}, api))
        self.assertEqual((report["namedSourceCount"], report["existingSourceCount"]), (3, 3))
        self.assertEqual(report["identities"][0]["distinctContentCount"], 2)
        self.assertEqual(report["identities"][0]["independentGallerySourceCount"], 2)
        self.assertEqual(sum(row["trustedReferenceCandidate"] for row in rows.values()), 2)
        self.assertEqual(report["identities"][0]["sameIdExistingPairsByRelationship"], {
            "different-bytes-unverified-lineage": 1, "identical": 1,
        })
        self.assertTrue(rows["photo:image_100"]["sameIdExisting"][0]["sameBytes"])
        self.assertFalse(rows["photo:image_101"]["sameIdExisting"][0]["sameBytes"])
        self.assertEqual(rows["photo:image_101"]["sameIdExisting"][0]["byteRelationship"],
                         "different-bytes-unverified-lineage")
        self.assertEqual(rows["photo:image_100"]["sameIdExisting"][0]["owner"], "Prospects/Old")
        self.assertEqual(rows["photo:image_102"]["sameBytesDifferentIdExisting"][0]["photoId"],
                         "photo:image_100")
        self.assertEqual(len(rows["photo:image_100"]["sameContentTrustedSources"]), 1)
        self.assertEqual(before, {p.relative_to(self.root).as_posix(): p.read_bytes()
                                  for p in self.root.rglob("*") if p.is_file()})

    def test_named_inventory_reports_conflicting_trusted_ids_and_content(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"same")
        self.photo("Various/Bob/gallery/facebook_2_100.jpg", b"different")
        self.photo("Various/Bob/gallery/facebook_2_101.jpg", b"same")
        api = self.stub_api([("Various", "Various", self.root / "Various")])

        report = normal_rebase._named_intake_inventory(self.root, {}, api)
        rows = {row["source"]: row for row in report["namedSources"]}

        self.assertTrue(rows["Various/Alice/gallery/facebook_1_100.jpg"]["trustedIdConflict"])
        self.assertTrue(rows["Various/Bob/gallery/facebook_2_100.jpg"]["trustedIdConflict"])
        self.assertTrue(rows["Various/Alice/gallery/facebook_1_100.jpg"]["trustedContentConflict"])
        self.assertTrue(rows["Various/Bob/gallery/facebook_2_101.jpg"]["trustedContentConflict"])
        self.assertFalse(rows["Various/Bob/gallery/facebook_2_101.jpg"]["trustedIdConflict"])
        self.assertTrue(all(not row["trustedReferenceCandidate"] for row in rows.values()))
        self.assertTrue(all(row["referenceCandidatesHeld"] for row in report["identities"]))

    def test_named_inventory_shows_preferred_original_and_nonvoting_version(self):
        self.photo("Various/Alice/gallery/.facebook_1_100.jpg", b"original")
        self.photo("Various/Alice/gallery/alice_image_100.jpg", b"modified")
        api = self.stub_api([])
        report = normal_rebase._named_intake_inventory(self.root, {}, api, names=["Alice"])
        rows = {row["source"]: row for row in report["namedSources"]}
        original = rows["Various/Alice/gallery/.facebook_1_100.jpg"]
        alternate = rows["Various/Alice/gallery/alice_image_100.jpg"]
        self.assertTrue(original["trustedVersionPreference"]["isSelected"])
        self.assertFalse(alternate["trustedVersionPreference"]["isSelected"])
        self.assertTrue(original["trustedReferenceCandidate"])
        self.assertFalse(alternate["trustedReferenceCandidate"])
        self.assertFalse(report["identities"][0]["referenceCandidatesHeld"])
        self.assertEqual(report["identities"][0]["independentGallerySourceCount"], 1)
        normal_rebase._trusted_named_bindings(self.root, [], self.empty_catalog(), names=["Alice"])

    def test_selected_named_inventory_checks_unselected_trusted_conflicts(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"same")
        self.photo("Various/Bob/gallery/facebook_2_100.jpg", b"different")
        self.photo("Various/Bob/gallery/facebook_2_101.jpg", b"same")
        api = self.stub_api([("Various", "Various", self.root / "Various")])

        report = normal_rebase._named_intake_inventory(self.root, {}, api, names=["alice"])

        self.assertEqual(report["selectedNames"], ["Alice"])
        self.assertEqual(report["unselectedNames"], ["Bob"])
        self.assertEqual(report["namedSourceCount"], 1)
        row = report["namedSources"][0]
        self.assertTrue(row["trustedIdConflict"])
        self.assertTrue(row["trustedContentConflict"])
        self.assertEqual(row["sameIdTrustedSources"], ["Various/Bob/gallery/facebook_2_100.jpg"])
        self.assertEqual(row["sameContentTrustedSources"], ["Various/Bob/gallery/facebook_2_101.jpg"])
        self.assertFalse(row["trustedReferenceCandidate"])

    def test_selected_named_inventory_refuses_unknown_and_duplicate_names(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"same")
        api = self.stub_api([])
        for names in (["missing"], ["Alice", "alice"]):
            with self.subTest(names=names), self.assertRaises(ValueError):
                normal_rebase._named_intake_inventory(self.root, {}, api, names=names)

    def test_named_inventory_review_never_adds_a_reference_candidate(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"same")
        self.photo("Various/Alice/review/facebook_1_101.jpg", b"same")
        self.photo("Various/Alice/review/facebook_1_102.jpg", b"different")

        report = normal_rebase._named_intake_inventory(self.root, {}, self.stub_api([]))

        self.assertEqual(report["identities"][0]["independentGallerySourceCount"], 1)
        candidates = [row for row in report["namedSources"] if row["trustedReferenceCandidate"]]
        self.assertEqual([row["photoId"] for row in candidates], ["photo:image_100"])

    def test_fresh_assessment_uses_named_sources_not_contaminated_gallery(self):
        from tools.art.likeness_library.policy import load_policy

        trusted_path = self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"trusted")
        old_version = self.photo("Potentials/Alice/gallery/alice_image_100.jpg", b"old version")
        old_member = self.photo("Potentials/Alice/gallery/alice_image_101.jpg", b"old member")
        owner = "Potentials/Alice"

        def source(path, photo_id, status):
            return {
                "source": path.relative_to(self.root).as_posix(), "sourceHash": metadata.content_sha256(path),
                "photoId": photo_id, "standardName": f'alice_{photo_id.split(":")[1]}.jpg',
                "group": "Potentials", "owner": owner, "bucket": "gallery", "sourceStatus": status,
            }

        trusted = source(trusted_path, "photo:image_100", "eligible")
        archived = source(old_version, "photo:image_100", "duplicate-archive")
        candidate = source(old_member, "photo:image_101", "eligible")
        photos = {
            trusted["source"]: SimpleNamespace(vec=np.array([1., 0.]), faces=1, f2=0., usable=lambda _: True),
            candidate["source"]: SimpleNamespace(vec=np.array([0., 1.]), faces=1, f2=0., usable=lambda _: True),
        }
        sources = {owner: {trusted["photoId"]: trusted["sourceHash"]}}

        report = normal_rebase._fresh_gallery_assessment(
            self.root, [trusted, archived, candidate], [trusted, candidate], [], photos, {},
            {"people": {}, "photos": {}}, {"minFace": 60, "multiFace": 0.3}, load_policy(),
            named_folders={owner}, trusted_sources=sources,
        )

        self.assertEqual([row["photoId"] for row in report["bindings"]], ["photo:image_101"])
        scored = next(row for row in report["assessment"] if row["photoId"] == "photo:image_101")
        self.assertEqual(scored["score"], 0.)
        self.assertEqual(scored["comparisonReferences"][0]["photoId"], trusted["photoId"])

    def test_trusted_source_takes_precedence_and_archives_exact_copies(self):
        trusted_path = self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"trusted")
        old_path = self.photo("Prospects/Old/gallery/old_image_100.jpg", b"trusted")
        duplicate_path = self.photo("Various/Alice/gallery/facebook_1_101.jpg", b"trusted")
        owner = "Potentials/Alice"

        def source(path, photo_id, group, folder):
            return {
                "source": path.relative_to(self.root).as_posix(), "sourceHash": metadata.content_sha256(path),
                "photoId": photo_id, "standardName": f'alice_{photo_id.split(":")[1]}.jpg',
                "originalName": path.name, "group": group, "folderName": folder,
                "owner": f"{group}/{folder}", "bucket": "gallery", "idBasis": "filename",
                "sourceStatus": "unclassified",
            }

        trusted = source(trusted_path, "photo:image_100", "Potentials", "Alice")
        old = source(old_path, "photo:image_100", "Prospects", "Old")
        duplicate = source(duplicate_path, "photo:image_101", "Potentials", "Alice")
        rows = [old, duplicate, trusted]
        claims = {
            row["photoId"]: {"source": row["source"], "sha256": row["sourceHash"], "owner": owner}
            for row in (trusted, duplicate)
        }

        active, held, _, _, _ = normal_rebase._classify_sources(
            self.root, rows, {}, {"people": {}, "photos": {}, "actions": []}, self.stub_api([]),
            archive_collisions=True, trusted_claims=claims,
        )

        self.assertIn(trusted, active)
        self.assertEqual(old["sourceStatus"], "duplicate-archive")
        self.assertEqual(old["selectedSource"], trusted["source"])
        self.assertIn(duplicate, held)
        self.assertEqual(duplicate["sourceStatus"], "same-content-nonvoting")
        self.assertEqual(duplicate["contentVoteCanonicalId"], trusted["photoId"])

    def test_trusted_source_does_not_override_a_recorded_photo_lock(self):
        source = self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"trusted")
        old = self.photo("Prospects/Old/gallery/old_image_100.jpg", b"old")
        photo_id = "photo:image_100"
        rows = [{
            "source": path.relative_to(self.root).as_posix(), "sourceHash": metadata.content_sha256(path),
            "photoId": photo_id, "standardName": "alice_image_100.jpg", "originalName": path.name,
            "group": group, "folderName": name, "owner": f"{group}/{name}",
            "bucket": "gallery", "idBasis": "filename", "sourceStatus": "unclassified",
        } for path, group, name in ((source, "Potentials", "Alice"), (old, "Prospects", "Old"))]
        catalog = {"people": {}, "photos": {photo_id: {
            "contentSha256": metadata.content_sha256(old), "protected": True,
        }}, "actions": []}
        claims = {photo_id: {"source": rows[0]["source"], "sha256": rows[0]["sourceHash"],
                             "owner": "Potentials/Alice"}}

        active, held, _, _, _ = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, self.stub_api([]),
            archive_collisions=True, trusted_claims=claims,
        )

        self.assertEqual(active, [])
        self.assertEqual(len(held), 2)
        self.assertTrue(all("lock" in row["reason"] for row in held))

    def test_single_trusted_arrival_does_not_replace_a_selected_photo(self):
        source = self.photo("Various/Alice/gallery/slot_image_100.jpg", b"trusted")
        row = {
            "source": source.relative_to(self.root).as_posix(), "sourceHash": metadata.content_sha256(source),
            "photoId": "photo:image_100", "standardName": "alice_image_100.jpg", "originalName": source.name,
            "group": "Potentials", "folderName": "Alice", "owner": "Potentials/Alice",
            "bucket": "gallery", "idBasis": "filename", "sourceStatus": "unclassified",
        }
        claim = {"photo:image_100": {"source": row["source"], "sha256": row["sourceHash"],
                                     "owner": row["owner"]}}
        cfg = {"photos": {"Slot": "slot_image_100.jpg"}}
        catalog = {"people": {}, "photos": {}, "actions": []}
        active, held, _, _, _ = normal_rebase._classify_sources(
            self.root, [row], cfg, catalog, self.stub_api([]),
            archive_collisions=True, trusted_claims=claim,
        )
        self.assertEqual(active, [row])
        self.assertEqual(held, [])

        old = self.photo("Prospects/Old/gallery/old_image_100.jpg", b"trusted")
        prior = {**row, "source": old.relative_to(self.root).as_posix(), "originalName": old.name,
                 "group": "Prospects", "folderName": "Old", "owner": "Prospects/Old",
                 "sourceStatus": "unclassified"}
        arrival = {**row, "sourceStatus": "unclassified"}
        active, held, _, _, _ = normal_rebase._classify_sources(
            self.root, [arrival, prior], cfg, catalog, self.stub_api([]),
            archive_collisions=True, trusted_claims=claim,
        )
        self.assertEqual(active, [])
        self.assertEqual(len(held), 2)

        recorded = {"people": {}, "photos": {"photo:image_100": {"contentSha256": "b" * 64}},
                    "actions": []}
        active, held, _, _, _ = normal_rebase._classify_sources(
            self.root, [{**row, "sourceStatus": "unclassified"}], cfg, recorded, self.stub_api([]),
            archive_collisions=True, trusted_claims=claim,
        )
        self.assertEqual(active, [])
        self.assertEqual(len(held), 1)

    def test_trusted_named_bindings_keep_distinct_assertions_and_existing_slots(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        self.photo("Various/Bob/gallery/facebook_1_101.jpg", b"bob")
        existing = [
            ("Prospects", "Alice", self.root / "Prospects" / "Alice"),
            ("Sisters", "Slot", self.root / "Sisters" / "Slot"),
        ]
        catalog = {"people": {
            "alice": {"folder": "Prospects/Alice", "displayName": "Alice"},
            "bob": {"folder": "Sisters/Slot", "displayName": "Slot",
                    "names": {"currentName": "Bob"}},
        }, "photos": {}}
        bindings = normal_rebase._trusted_named_bindings(self.root, existing, catalog)
        self.assertEqual(bindings["Alice"], "Prospects/Alice")
        self.assertEqual(bindings["Bob"], "Sisters/Slot")
        selected = normal_rebase._trusted_named_bindings(self.root, existing, catalog, names=["bob"])
        self.assertEqual(selected, {"Bob": "Sisters/Slot"})

    def test_differently_bound_exact_cast_sources_are_held_not_merged(self):
        digest = "a" * 64
        incoming = {"source": "Various/Alice/gallery/a.jpg", "sourceHash": digest,
                    "owner": "Potentials/Alice", "photoId": "photo:image_1"}
        for category in ("Angels", "Sisters"):
            for bucket in ("gallery", "review"):
                for photo_id in ("photo:image_1", "photo:image_2"):
                    with self.subTest(category=category, bucket=bucket, photo_id=photo_id):
                        cast = {"source": f"{category}/Slot/{bucket}/b.jpg", "sourceHash": digest,
                                "owner": f"{category}/Slot", "photoId": photo_id}
                        with self.assertRaisesRegex(ValueError, "cast.*choice.*Various/Alice.*Slot"):
                            normal_rebase._require_resolved_cast_duplicate_bindings([incoming, cast], [incoming])

    def test_selected_automatic_cast_choice_reclassifies_exact_duplicate_before_inventory(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        old = self.photo("Sisters/Slot/gallery/slot_image_123.jpg", b"identical")
        self.photo("Various/Named/gallery/named_image_123.jpg", b"identical")
        self.photo("Various/Named/gallery/named_image_124.jpg", b"other")
        person_id = "person_" + "a" * 32
        catalog = self.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Sisters/Slot", "displayName": "Slot",
            "folderHistory": [], "identityAnchors": [], "protected": False,
            "names": {"originalName": "Old Person", "currentName": "Old Person",
                      "originalSource": "recorded-history"},
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        api = self.stub_api([("Sisters", "Slot", old.parent.parent)])
        evidence = {"choices": {"Named": "Sisters/Slot"}, "evidence": {}, "measurementProof": {}}
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(normal_rebase, "_assess_automatic_cast", return_value=evidence):
            inventory = normal_named_import.measurement_inventory(self.root, ["Named"], api=api)
        self.assertEqual(inventory["bindings"], {"Named": "Sisters/Slot"})
        self.assertEqual(inventory["automaticCastEvidence"], evidence)
        self.assertEqual(inventory["castSlotChoices"], {})
        self.assertTrue(all(row["owner"] == "Sisters/Slot" for row in inventory["sources"]
                            if row["source"].startswith("Various/Named/")))

    def test_explicit_cast_choice_requires_unique_existing_safe_slot_and_name(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        self.photo("Various/Bob/gallery/facebook_1_101.jpg", b"bob")
        self.photo("Sisters/Slot/gallery/slot_image_200.jpg", b"slot")
        catalog = {"people": {
            "slot": {"folder": "Sisters/Slot", "displayName": "Slot",
                     "names": {"currentName": "Old Person"}},
        }, "photos": {}}
        folders = [("Sisters", "Slot", self.root / "Sisters" / "Slot")]
        choice = ["Alice=Sisters/Slot"]
        result = normal_rebase._trusted_named_bindings(self.root, folders, catalog, cast_choices=choice)
        self.assertEqual(result["Alice"], "Sisters/Slot")
        self.assertEqual(normal_rebase._resolved_cast_slot_choices(result, choice), {"Alice": "Sisters/Slot"})
        self.assertEqual(normal_rebase._cast_slot_choices(["Alice=Example=Sisters/Slot=One"]), {
            "alice=example": ("Alice=Example", "Sisters/Slot=One"),
        })
        self.assertEqual(normal_rebase._parser().parse_args(["--cast-slot", choice[0]]).cast_slot, choice)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            normal_rebase.main(["--cast-slot", choice[0]])
        for invalid in (
            ["Missing=Sisters/Slot"], ["Alice=Models/Slot"], ["Alice=Sisters/../Slot"],
            ["Alice=Sisters/Missing"], ["Alice=Sisters/Slot", "alice=Sisters/Slot"],
            ["Alice=Sisters/Slot", "Bob=Sisters/Slot"],
        ):
            with self.subTest(choice=invalid), self.assertRaises(ValueError):
                normal_rebase._trusted_named_bindings(self.root, folders, catalog, cast_choices=invalid)
        conflicting = copy.deepcopy(catalog)
        conflicting["people"]["other"] = {"folder": "Models/Alice", "displayName": "Alice"}
        with self.assertRaisesRegex(ValueError, "held by another identity"):
            normal_rebase._trusted_named_bindings(self.root, folders, conflicting, cast_choices=choice)
        ambiguous = copy.deepcopy(catalog)
        ambiguous["people"]["other"] = {"folder": "Sisters/Slot", "displayName": "Other"}
        with self.assertRaisesRegex(ValueError, "one active"):
            normal_rebase._trusted_named_bindings(self.root, folders, ambiguous, cast_choices=choice)
        catalog["people"]["slot"]["mergedInto"] = "other"
        with self.assertRaisesRegex(ValueError, "one active"):
            normal_rebase._trusted_named_bindings(self.root, folders, catalog, cast_choices=choice)

    def test_cast_character_key_is_not_an_implicit_person_binding(self):
        self.photo("Various/Slot/gallery/facebook_1_100.jpg", b"unrelated person")
        self.photo("Sisters/Slot/gallery/slot_image_200.jpg", b"cast")
        folders = [("Sisters", "Slot", self.root / "Sisters" / "Slot")]
        catalog = {"people": {
            "slot": {"folder": "Sisters/Slot", "displayName": "Slot",
                     "names": {"currentName": "Different Person"}},
        }, "photos": {}}
        with self.assertRaisesRegex(ValueError, "character key.*explicit cast slot choice"):
            normal_rebase._trusted_named_bindings(self.root, folders, catalog)
        self.assertEqual(normal_rebase._trusted_named_bindings(
            self.root, folders, catalog, cast_choices=["Slot=Sisters/Slot"],
        ), {"Slot": "Sisters/Slot"})
        catalog["people"]["slot"].pop("names")
        with self.assertRaisesRegex(ValueError, "explicit cast slot choice"):
            normal_rebase._trusted_named_bindings(self.root, folders, catalog)
        catalog["people"]["slot"]["names"] = {"currentName": "Slot"}
        self.assertEqual(normal_rebase._trusted_named_bindings(self.root, folders, catalog), {"Slot": "Sisters/Slot"})

    def test_new_identity_cast_review_boundary_and_missing_aliases_fail_closed(self):
        policy = normal_rebase.load_policy()
        threshold = policy["scoreBands"]["yellow"]["minimum"]
        row = {"source": "Various/Trusted/gallery/facebook_1_100.jpg", "owner": "Prospects/Trusted",
               "photoId": "photo:image_100", "sourceHash": "1" * 64, "trustedSource": True}
        old = {"source": "Sisters/Slot/gallery/slot_image_200.jpg", "owner": "Sisters/Slot",
               "photoId": "photo:image_200", "sourceHash": "2" * 64}
        old_two = {"source": "Sisters/Slot/gallery/slot_image_201.jpg", "owner": "Sisters/Slot",
                   "photoId": "photo:image_201", "sourceHash": "3" * 64}
        catalog = {"people": {"slot": {"folder": "Sisters/Slot"}}}
        refs = {"Sisters/Slot": [{"photoId": old["photoId"], "sha256": old["sourceHash"],
                                  "vector": np.array([1., 0.]), "qualityEligible": True},
                                 {"photoId": old_two["photoId"], "sha256": old_two["sourceHash"],
                                  "vector": np.array([1., 0.]), "qualityEligible": True}]}
        cores = {"Sisters/Slot": {"vector": np.array([1., 0.])}}
        measurements = {row["source"]: "a" * 64, old["source"]: "b" * 64, old_two["source"]: "c" * 64}
        photo = SimpleNamespace(usable=lambda _minimum: True, faces=1, f2=0.)

        def verify(score, **kwargs):
            photo.vec = np.array([score, np.sqrt(1 - score * score)])
            named_intake.require_no_unresolved_cast_conflict(
                self.root, catalog, {"Trusted": row["owner"]}, [row, old, old_two], [row], {row["source"]: photo},
                measurements, cores, refs, {"minFace": 1, "multiFace": .3}, policy, **kwargs,
            )

        verify(threshold - .001)
        with self.assertRaisesRegex(ValueError, "plausible cast"):
            verify(threshold + .001)
        measurements[old["source"]] = measurements[row["source"]]
        with self.assertRaisesRegex(ValueError, "missing independent cast references"):
            verify(0.)
        verify(0., choices={"Trusted": "NEW"})
        photo.faces = 0
        with self.assertRaisesRegex(ValueError, "eligible measurement"):
            verify(0.)

    def test_selected_rival_cannot_bypass_old_cast_member_gates(self):
        from tools.art.likeness_library import normal_admission

        source, target, rival = "Sisters/Slot", "Prospects/Other", "Models/Rival"
        policy = normal_rebase.load_policy()
        candidate = {
            "photoId": "photo:image_1", "sha256": "a" * 64, "sourceFolder": source,
            "sourceBucket": "Review", "castCorrectionAssessment": True,
            "qualityEligible": True, "vector": np.array([1., 0.]),
        }
        cores = {
            source: {"vector": np.array([0., 1.])},
            target: {"vector": np.array([1., 0.])},
            rival: {"vector": np.array([1., 0.])},
        }
        decision = {
            "photoId": candidate["photoId"], "destination": target,
            "normalAdmission": True, "reason": "fixture",
        }
        with mock.patch.object(normal_admission, "_validate_red_references"), \
             mock.patch.object(normal_admission, "refresh_references", side_effect=lambda *a, **k: (cores, {})), \
             mock.patch.object(normal_admission, "two_round_plan",
                               return_value={"assignments": [decision], "held": []}):
            def assess():
                return named_intake.plan_selected_recovery(
                    None, [candidate], cores, {}, {}, policy, {source, target}, set(),
                )

            self.assertFalse(assess()["proposals"])  # tied, even though target is selected
            cores[rival]["vector"] = np.array([0., 1.])
            self.assertEqual(len(assess()["proposals"]), 1)  # clear Review rival
            candidate["sourceBucket"] = "Gallery"
            self.assertFalse(assess()["proposals"])  # Gallery protection is not bypassed

    def test_rebase_cache_staging_refuses_stale_outside_and_colliding_targets(self):
        source = self.root / "cache.json"
        source.write_bytes(b"before")
        relative, digest = normal_rebase._rebase_cache_binding(self.root, source)
        stage = self.root / "stage"
        stage.mkdir()
        cache = SimpleNamespace(stat={}, emb={}, centering_mean=None, centering_domain=None)
        source.write_bytes(b"concurrent edit")
        with self.assertRaisesRegex(ValueError, "cache changed"):
            normal_rebase._stage_rebase_cache(self.root, stage, cache, relative, digest, [])
        self.assertEqual(source.read_bytes(), b"concurrent edit")
        with self.assertRaisesRegex(ValueError, "inside Sandbox"):
            normal_rebase._rebase_cache_binding(self.root, self.root.parent / "outside-cache.json")
        source.write_bytes(b"before")
        (stage / "cache.json").write_bytes(b"other staged output")
        with self.assertRaisesRegex(ValueError, "overlaps"):
            normal_rebase._stage_rebase_cache(self.root, stage, cache, relative, digest, [])
        self.assertEqual((stage / "cache.json").read_bytes(), b"other staged output")

    def test_cast_duplicate_guard_accepts_only_same_binding_or_different_bytes(self):
        incoming = {"source": "Various/Alice/gallery/a.jpg", "sourceHash": "a" * 64,
                    "owner": "Sisters/Slot", "photoId": "photo:image_1"}
        cast = {"source": "Sisters/Slot/gallery/b.jpg", "sourceHash": "a" * 64,
                "owner": "Sisters/Slot", "photoId": "photo:image_2"}
        normal_rebase._require_resolved_cast_duplicate_bindings([incoming, cast], [incoming])
        incoming["owner"] = "Potentials/Alice"
        cast["sourceHash"] = "b" * 64
        normal_rebase._require_resolved_cast_duplicate_bindings([incoming, cast], [incoming])

    def test_trusted_named_selection_preserves_all_folder_rebase_scope(self):
        for index in range(62):
            self.photo(f"Various/Person {index:02d}/gallery/facebook_1_{1000 + index}.jpg",
                       f"source-{index}".encode())
        catalog = {"people": {}, "photos": {}}
        all_bindings = normal_rebase._trusted_named_bindings(self.root, [], catalog)
        selected = normal_rebase._trusted_named_bindings(self.root, [], catalog, names=["Person 00"])

        self.assertEqual(len(all_bindings), 62)
        self.assertEqual(selected, {"Person 00": all_bindings["Person 00"]})

    def test_selected_binding_refuses_conflicts_with_unselected_named_sources(self):
        catalog = {"people": {}, "photos": {}}
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        self.photo("Various/Bob/gallery/facebook_2_100.jpg", b"bob")
        with self.assertRaisesRegex(ValueError, "conflict.*Alice"):
            normal_rebase._trusted_named_bindings(self.root, [], catalog, names=["Alice"])

    def test_selected_binding_checks_content_even_with_different_photo_ids(self):
        catalog = {"people": {}, "photos": {}}
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"shared")
        self.photo("Various/Bob/gallery/facebook_2_101.jpg", b"shared")
        with self.assertRaisesRegex(ValueError, "conflict.*Alice"):
            normal_rebase._trusted_named_bindings(self.root, [], catalog, names=["Alice"])

    def test_unrelated_conflicting_names_do_not_block_selected_binding(self):
        catalog = {"people": {}, "photos": {}}
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        self.photo("Various/Bob/gallery/facebook_2_101.jpg", b"shared")
        self.photo("Various/Carol/gallery/facebook_3_102.jpg", b"shared")
        self.assertEqual(
            normal_rebase._trusted_named_bindings(self.root, [], catalog, names=["Alice"]),
            {"Alice": "Potentials/Alice"},
        )

    def test_selected_recovery_preview_reads_library_without_publishing(self):
        from tools.art.likeness_library import normal_named_import, reconciliation

        old_one = self.photo("Prospects/Old/gallery/old_image_101.jpg", b"old one")
        old_two = self.photo("Prospects/Old/gallery/old_image_102.jpg", b"old two")
        recovered = self.photo("Prospects/Old/review/old_image_103.jpg", b"recover")
        pool_review = self.photo("Various/review/various_image_104.jpg", b"pool review")
        unselected_arrival = self.photo("Various/gallery/various_image_105.jpg", b"unselected arrival")
        first = self.photo("Various/Nadia/gallery/facebook_1_201.jpg", b"named one")
        second = self.photo("Various/Nadia/gallery/facebook_1_202.jpg", b"named two")
        unselected = self.photo("Various/Other/gallery/facebook_1_301.jpg", b"unselected")
        person_id = "person_" + "a" * 32
        catalog = self.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Old", "displayName": "Old",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        nadia_id = "person_" + "b" * 32
        catalog["people"][nadia_id] = {
            "id": nadia_id, "folder": "Potentials/Nadia", "displayName": "Nadia",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        for path in (old_one, old_two, recovered):
            photo_id = metadata.photo_id_from_name(path.name)
            catalog["photos"][photo_id] = {
                "contentSha256": metadata.content_sha256(path), "protected": False,
                "membership": {
                    "personId": person_id, "groupId": None,
                    "status": "supported", "coreUse": True,
                    "reason": "fixture", "referenceVersion": "1" * 64,
                },
            }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        api = self.stub_api([("Prospects", "Old", self.root / "Prospects" / "Old")])
        api.__file__ = str(ROOT / "tools" / "art" / "likeness.py")
        api.plan_reconciliation = reconciliation.plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        model = {"fixture": "model"}
        model_id = hashlib.sha256(json.dumps(model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        api.Embedder._model_identity = lambda _self, _cv2: (model, model_id)
        api.Embedder.model_id = model_id
        vectors = {
            old_one: [1., 0., 0.], old_two: [.8, .6, 0.], recovered: [0., 0., 1.],
            pool_review: [0., 0., 1.],
            first: [0., .3, np.sqrt(.91)], second: [0., -.3, np.sqrt(.91)],
        }
        cache = api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path, vector in vectors.items():
            cache.emb[hashlib.sha1(path.read_bytes()).hexdigest()] = {
                "v": vector, "faces": 1, "px": 1000, "f2": 0., "s": 0.9, "t": "fixture",
                "alignmentEvidence": {
                    "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                    "model": model, "modelId": model_id,
                },
            }
        api.Cache = lambda _path: cache

        from tools.art.likeness_library import sandbox

        def scoped_cache_path(_args, root):
            self.assertEqual(api.domains.CURRENT.get(), "general")
            return root / "cache.json"

        api.cache_path = scoped_cache_path
        previous_domain = api.domains.CURRENT.set("artists")
        self.addCleanup(api.domains.CURRENT.reset, previous_domain)
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(api, "Embedder", side_effect=AssertionError("unexpected model access")), \
                mock.patch.object(api, "Cache", side_effect=AssertionError("unexpected cache access")):
            inventory = normal_named_import.measurement_inventory(self.root, ["Nadia"], api=api)
        self.assertEqual(inventory["measurementSourceCount"], len(vectors))
        self.assertEqual(inventory["unretainedMeasurementSourceCount"], len(vectors))
        self.assertEqual(inventory["unretainedMeasurementSourceBytes"],
                         sum(path.stat().st_size for path in vectors))
        self.assertEqual({row["source"] for row in inventory["sources"]},
                         {path.relative_to(self.root).as_posix() for path in vectors})
        self.assertEqual(api.domains.CURRENT.get(), "artists")
        classify = normal_rebase._classify_sources
        for relative in ("Prospects/Old/gallery/late_image_999.jpg", "Models/New/gallery/late_image_999.jpg"):
            with self.subTest(late_rival=relative):
                late = self.root / pathlib.PurePosixPath(relative)

                def add_late_rival(*args, **kwargs):
                    result = classify(*args, **kwargs)
                    self.photo(relative, b"late rival")
                    return result

                try:
                    with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                            mock.patch.object(normal_rebase, "_classify_sources", side_effect=add_late_rival):
                        with self.assertRaisesRegex(ValueError, "rival inventory"):
                            normal_named_import.measurement_inventory(self.root, ["Nadia"], api=api)
                finally:
                    if late.exists():
                        late.unlink()
                    if relative.startswith("Models/"):
                        late.parent.rmdir()
                        late.parent.parent.rmdir()
        old_digest = hashlib.sha1(old_one.read_bytes()).hexdigest()
        named_digest = hashlib.sha1(first.read_bytes()).hexdigest()
        review_digest = hashlib.sha1(pool_review.read_bytes()).hexdigest()
        old_measurement = cache.emb.pop(old_digest)
        named_measurement = cache.emb[named_digest]
        review_measurement = cache.emb[review_digest]
        named_measurement["alignmentEvidence"]["modelId"] = "stale"
        cache.emb[review_digest] = {"faces": 0, "t": 0.5}
        with self.assertRaisesRegex(ValueError, "zero-face measurement lacks current source/model provenance"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        self.assertEqual(api.domains.CURRENT.get(), "artists")

        def inference(path):
            self.assertTrue(api.domains.READ_ONLY.get())
            checksum = metadata.content_sha256(path)
            if path == pool_review:
                return {"faces": 0, "t": 0.5}
            return {
                "v": vectors[path], "faces": 1, "px": 1000, "f2": 0., "s": 0.9, "t": "fixture",
                "alignmentEvidence": {
                    "state": "read-only-not-persisted", "sourceSha256": checksum,
                    "model": model, "modelId": model_id,
                },
            }

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(api.Embedder, "__call__", side_effect=RuntimeError("inference failed"), create=True):
            with self.assertRaisesRegex(RuntimeError, "inference failed"):
                normal_named_import.prepare_measurements(self.root, ["Nadia"], "failed-measure", api=api)
            output, _, _ = normal_named_import._paths(self.root, api.configuration(), api, "failed-measure")
            self.assertFalse(output.with_name("normal-named-intake-failed-measure-measurements.json").exists())
            self.assertTrue(all(path.is_file() for path in vectors))
            self.assertEqual(api.domains.CURRENT.get(), "artists")

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(api.Embedder, "model_id", "changed"), \
                mock.patch.object(api.Embedder, "__call__", side_effect=inference, create=True):
            with self.assertRaisesRegex(ValueError, "models changed before.*inference"):
                normal_named_import.prepare_measurements(self.root, ["Nadia"], "changed-model", api=api)

        from tools.art.likeness_library.engine import Cache

        source_cache = self.root / "measurement-source.json"
        source_cache.write_text(json.dumps({
            "stat": cache.stat, "emb": cache.emb, "centeringMean": cache.centering_mean,
            "centeringDomain": cache.centering_domain,
        }), encoding="utf-8")
        source_bytes = source_cache.read_bytes()
        calls = []

        def interrupted(path):
            calls.append(path)
            if len(calls) == 2:
                raise RuntimeError("interrupted inference")
            return inference(path)

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(api, "Cache", side_effect=lambda path: Cache(path)), \
                mock.patch.object(normal_named_import, "MEASUREMENT_CHECKPOINT_INTERVAL", 1), \
                mock.patch.object(api.Embedder, "__call__", side_effect=interrupted, create=True):
            with self.assertRaisesRegex(RuntimeError, "interrupted inference"):
                normal_named_import.prepare_measurements(
                    self.root, ["Nadia"], "resumable", api=api, cache_path=source_cache,
                )
            preview_path, _, _ = normal_named_import._paths(self.root, api.configuration(), api, "resumable")
            checkpoint = preview_path.with_name("normal-named-intake-resumable-measurement-checkpoint.json")
            checkpoint_bytes = checkpoint.read_bytes()
            self.assertEqual(len(json.loads(checkpoint_bytes)["selectedNamedCheckpoint"]["refreshedSources"]), 1)
            with self.assertRaisesRegex(ValueError, "checkpoint already exists"):
                normal_named_import.prepare_measurements(
                    self.root, ["Nadia"], "resumable", api=api, cache_path=source_cache,
                )
            altered = json.loads(checkpoint_bytes)
            altered["emb"].clear()
            checkpoint.write_text(json.dumps(altered), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "checkpoint cache evidence is corrupt"):
                normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)
            checkpoint.write_bytes(checkpoint_bytes)
            source_cache.write_bytes(source_bytes + b" ")
            with self.assertRaisesRegex(ValueError, "source cache changed"):
                normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)
            source_cache.write_bytes(source_bytes)
            with mock.patch.object(normal_rebase, "_bindings", return_value={"changed": True}):
                with self.assertRaisesRegex(ValueError, "checkpoint scope or bindings changed"):
                    normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)
            with mock.patch.object(api.Embedder, "_model_identity", return_value=({"fixture": "new"}, "new")):
                with self.assertRaisesRegex(ValueError, "checkpoint scope or bindings changed"):
                    normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)
            old_bytes = old_two.read_bytes()
            old_two.write_bytes(b"changed rival")
            with self.assertRaises(ValueError):
                normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)
            old_two.write_bytes(old_bytes)
            self.assertEqual(checkpoint.read_bytes(), checkpoint_bytes)
            calls.clear()
            with self.assertRaisesRegex(RuntimeError, "interrupted inference"):
                normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)
            self.assertEqual(
                len(json.loads(checkpoint.read_bytes())["selectedNamedCheckpoint"]["refreshedSources"]), 2,
            )
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(api, "Cache", side_effect=lambda path: Cache(path)), \
                mock.patch.object(normal_named_import, "MEASUREMENT_CHECKPOINT_INTERVAL", 1), \
                mock.patch.object(api.Embedder, "__call__", side_effect=inference, create=True) as resumed:
            output, measured_report, refreshed = normal_named_import.prepare_measurements(
                self.root, [], "resumable", api=api, resume=True,
            )
            self.assertEqual(len(refreshed), 3)
            self.assertEqual(resumed.call_count, 1)
            self.assertEqual(source_cache.read_bytes(), source_bytes)
            checked, evidence = normal_named_import.check_measurements(self.root, "resumable", api=api)
            self.assertEqual((checked, evidence), (output, measured_report))
            with self.assertRaisesRegex(ValueError, "already exists"):
                normal_named_import.prepare_measurements(self.root, [], "resumable", api=api, resume=True)

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(api.Embedder, "__call__", side_effect=inference, create=True), \
                mock.patch.object(reconciliation, "frozen_identity_cores",
                                  side_effect=ValueError("unqualified rival fixture")):
            output, measured_report, refreshed = normal_named_import.prepare_measurements(
                self.root, ["Nadia"], "measure", api=api,
            )
            with self.assertRaisesRegex(ValueError, "unqualified rival fixture"):
                normal_named_import.preview(self.root, ["Nadia"], api=api, cache_path=output)
            self.assertEqual(set(refreshed), {
                old_one.relative_to(self.root).as_posix(), first.relative_to(self.root).as_posix(),
                pool_review.relative_to(self.root).as_posix(),
            })
            self.assertEqual(measured_report["measurementProof"]["modelId"], model_id)
            saved_cache = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved_cache["emb"][old_digest]["alignmentEvidence"]["sourceSha256"],
                             metadata.content_sha256(old_one))
            self.assertEqual(saved_cache["emb"][named_digest]["alignmentEvidence"]["modelId"], model_id)
            self.assertEqual(saved_cache["emb"][review_digest]["detectionEvidence"]["modelId"], model_id)
            self.assertEqual(saved_cache["selectedNamedEvidence"]["measurement"]["measurementProof"],
                             measured_report["measurementProof"])
            reloaded = Cache(output)
            self.assertIn(old_digest, reloaded.emb)
            self.assertIn(named_digest, reloaded.emb)
            self.assertIn(review_digest, reloaded.emb)
            with mock.patch.object(api, "Cache", side_effect=lambda path: Cache(path)), \
                    mock.patch.object(api.Embedder, "__call__", side_effect=AssertionError("unexpected inference")):
                original_bytes = output.read_bytes()
                checked_path, checked = normal_named_import.check_measurements(self.root, "measure", api=api)
                self.assertEqual(checked_path, output)
                self.assertEqual(checked, measured_report)
                self.assertEqual(output.read_bytes(), original_bytes)
                saved_cache["selectedNamedEvidence"]["measurement"]["measurementProof"]["modelId"] = "tampered"
                output.write_text(json.dumps(saved_cache), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "evidence changed"):
                    normal_named_import.check_measurements(self.root, "measure", api=api)
                output.write_bytes(original_bytes)
                prior_source = first.read_bytes()
                first.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    normal_named_import.check_measurements(self.root, "measure", api=api)
                first.write_bytes(prior_source)
            with self.assertRaisesRegex(ValueError, "already exists"):
                normal_named_import.prepare_measurements(self.root, ["Nadia"], "measure", api=api)
        cache.emb[old_digest] = old_measurement
        cache.emb[review_digest] = review_measurement
        named_measurement["alignmentEvidence"]["modelId"] = model_id
        cache.emb[named_digest] = named_measurement

        for invalid in ({"faces": -1, "t": 0.5}, {"faces": 1, "t": 0.5}):
            with self.subTest(invalid_measurement=invalid):
                cache.emb[old_digest] = invalid
                with self.assertRaisesRegex(ValueError, "requires current measurements"):
                    normal_named_import.preview(self.root, ["Nadia"], api=api)
                with mock.patch.object(api.Embedder, "__call__", side_effect=inference, create=True):
                    _, refreshed = normal_named_import.preview(
                        self.root, ["Nadia"], api=api, refresh_missing=True, _measurements_only=True,
                    )
                self.assertIn(old_one.relative_to(self.root).as_posix(), refreshed["refreshedMeasurements"])
                self.assertEqual(cache.emb[old_digest]["alignmentEvidence"]["modelId"], model_id)
        cache.emb[old_digest] = old_measurement

        prepared = {
            path.relative_to(self.root).as_posix(): self.photo(
                f"_reports/native-evidence/{index}.jpg", b"prepared-" + path.read_bytes(),
            )
            for index, path in enumerate(vectors)
        }
        prepared_vectors = {prepared[path.relative_to(self.root).as_posix()]: vector
                            for path, vector in vectors.items()}

        def infer_prepared(path):
            return {
                "v": prepared_vectors[path], "faces": 1, "px": 1000, "f2": 0., "s": 0.9, "t": "fixture",
                "alignmentEvidence": {
                    "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                    "model": model, "modelId": model_id,
                },
            }

        with mock.patch.object(api.Embedder, "__call__", side_effect=infer_prepared, create=True):
            raw_evidence, _ = normal_named_import.preview(
                self.root, ["Nadia"], api=api, _measurements_only=True,
            )
            native_evidence, runtime = normal_named_import.preview(
                self.root, ["Nadia"], api=api, _measurements_only=True,
                refresh_missing=True, _native_paths=prepared,
            )
            self.assertEqual(set(runtime["refreshedMeasurements"]), set(prepared))
            self.assertEqual(raw_evidence["sourceHashes"], native_evidence["sourceHashes"])
            self.assertNotEqual(raw_evidence["measurementProof"], native_evidence["measurementProof"])
            for native in prepared.values():
                digest = hashlib.sha1(native.read_bytes()).hexdigest()
                self.assertEqual(cache.emb[digest]["alignmentEvidence"]["sourceSha256"],
                                 metadata.content_sha256(native))
            with self.assertRaisesRegex(ValueError, "exactly the unretained measurement scope"):
                normal_named_import.preview(self.root, ["Nadia"], api=api, _native_paths={})
            saved_natives = {path: path.read_bytes() for path in prepared.values()}
            for content in saved_natives.values():
                cache.emb.pop(hashlib.sha1(content).hexdigest())

            def mutate_during_inference(path):
                result = infer_prepared(path)
                path.write_bytes(b"changed while measuring")
                return result

            with mock.patch.object(api.Embedder, "__call__", side_effect=mutate_during_inference, create=True):
                with self.assertRaisesRegex(ValueError, "prepared measurement changed during assessment"):
                    normal_named_import.preview(
                        self.root, ["Nadia"], api=api, refresh_missing=True, _native_paths=prepared,
                    )
            for path, content in saved_natives.items():
                path.write_bytes(content)
            prepared[first.relative_to(self.root).as_posix()].write_bytes(
                prepared[old_one.relative_to(self.root).as_posix()].read_bytes()
            )
            with self.assertRaisesRegex(ValueError, "prepared content aliases a trusted source"):
                normal_named_import.preview(self.root, ["Nadia"], api=api, _native_paths=prepared)

        report = normal_named_import.preview(self.root, ["Nadia"], api=api)
        self.assertEqual(api.domains.CURRENT.get(), "artists")

        json.dumps(report, allow_nan=False)
        self.assertTrue(report["readOnly"])
        self.assertEqual(report["bindings"], {"Nadia": "Potentials/Nadia"})
        self.assertEqual(report["unselectedNames"], ["Other"])
        self.assertEqual(len(report["proposedMoves"]), 4)
        self.assertEqual(sum(bool(move.get("trustedNamedIntake")) for move in report["proposedMoves"]), 2)
        self.assertNotIn(unselected_arrival.relative_to(self.root).as_posix(), report["sourceHashes"])
        self.assertEqual(
            [(row["source"], row["destination"]) for row in report["proposals"]],
            [("Prospects/Old/review/old_image_103.jpg", "Potentials/Nadia"),
             ("Various/review/various_image_104.jpg", "Potentials/Nadia")],
        )
        self.assertTrue(all(path.is_file() for path in vectors))
        self.assertEqual(unselected.read_bytes(), b"unselected")
        self.assertEqual(unselected_arrival.read_bytes(), b"unselected arrival")
        self.assertFalse((self.root / "Potentials" / "Nadia").exists())
        from tools.art.likeness_library import maintenance, normal_finish, sandbox

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            from tools.art import library_backup

            create_backup = library_backup.create_backup
            normal_named_import.bind_preview(self.root, ["Nadia"], "interrupted", api=api)
            with mock.patch.object(
                library_backup, "create_backup",
                side_effect=lambda *args, **kwargs: create_backup(*args, stamp="named-interrupted", **kwargs),
            ), mock.patch.object(normal_finish, "viewers", side_effect=RuntimeError("fixture interruption")):
                with self.assertRaisesRegex(OSError, "rolled-back.*fixture interruption"):
                    normal_named_import.apply(self.root, ["Nadia"], "interrupted", api=api)
            self.assertTrue(all(path.is_file() for path in vectors))
            normal_named_import.check_or_recover(self.root, "interrupted", api=api, recover=True)
            from tools import art
            from tools.art.likeness_library import normal_import

            arguments = [
                "--root", str(self.root), "--profile", "fast", "--run-id", "selected",
            ]
            with mock.patch.object(art, "likeness", api, create=True), \
                    mock.patch.object(api.cw, "load_cfg", return_value={}, create=True), \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(normal_import.main(
                    arguments + ["--named-recovery-bind", "--named-folder", "Nadia"],
                ), 0)
                preview_path = pathlib.Path(json.loads(output.getvalue())["preview"])
            self.assertTrue(preview_path.is_file())
            with self.assertRaisesRegex(ValueError, "cache path changed"):
                normal_named_import.apply(
                    self.root, ["Nadia"], "selected", api=api, cache_path=self.root / "other-cache.json",
                )
            unselected.write_bytes(b"changed pending source")
            with self.assertRaisesRegex(ValueError, "changed since preview"):
                normal_named_import.apply(self.root, ["Nadia"], "selected", api=api)
            unselected.write_bytes(b"unselected")
            with mock.patch.object(art, "likeness", api, create=True), \
                    mock.patch.object(api.cw, "load_cfg", return_value={}, create=True), \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(normal_import.main(
                    arguments + ["--named-recovery-apply", "--named-folder", "Nadia"],
                ), 0)
                receipt = pathlib.Path(json.loads(output.getvalue())["receipt"])
            self.assertTrue(receipt.is_file())
            with mock.patch.object(art, "likeness", api, create=True), \
                    mock.patch.object(api.cw, "load_cfg", return_value={}, create=True), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(normal_import.main(arguments + ["--named-recovery-check"]), 0)
            with mock.patch.object(normal_rebase, "_bindings", return_value={"changed": True}):
                for recover in (False, True):
                    with self.assertRaisesRegex(ValueError, "implementation changed"):
                        normal_named_import.check_or_recover(self.root, "selected", api=api, recover=recover)
            journal_path = receipt.parent / "publication-journal.json"
            journal = json.loads(journal_path.read_text(encoding="utf-8"))
            for alteration in ({"runId": "different-run"}, {"profile": "full"}, {"bindings": {}}):
                journal_path.write_text(json.dumps(dict(journal, **alteration)), encoding="utf-8")
                for recover in (False, True):
                    with self.assertRaisesRegex(ValueError, "journal does not match"):
                        normal_named_import.check_or_recover(self.root, "selected", api=api, recover=recover)
            journal_path.write_text(json.dumps(journal), encoding="utf-8")
            self.assertFalse(recovered.exists())
            self.assertFalse(first.exists())
            self.assertTrue(all((self.root / move["destination"]).is_file() for move in report["proposedMoves"]))
            self.assertEqual(unselected.read_bytes(), b"unselected")
            self.assertEqual(unselected_arrival.read_bytes(), b"unselected arrival")
            with mock.patch.object(art, "likeness", api, create=True), \
                    mock.patch.object(api.cw, "load_cfg", return_value={}, create=True), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(normal_import.main(arguments + ["--named-recovery-recover"]), 0)
                self.assertEqual(normal_import.main(arguments + ["--named-recovery-recover-apply"]), 0)
            self.assertTrue(all(path.is_file() for path in vectors))
        from tools.art.likeness_library import derivatives, retained_preparation

        for profile in ("lean", "full"):
            with self.subTest(profile=profile):
                prepared_result = {}
                native_vectors = {}

                def prepare_fixture(root, _cfg, run, _profile, sources):
                    output = run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
                    output.mkdir(parents=True)
                    (output / "manifest.json").write_text(profile, encoding="utf-8")
                    native = {}
                    for index, source in enumerate(sources):
                        relative = source.relative_to(root).as_posix()
                        target = output / f"{index}.jpg"
                        target.write_bytes(profile.encode() + b"-native-" + source.read_bytes())
                        native[relative] = target
                        native_vectors[target] = vectors[source]
                    result = (output, {"recipe": {"id": "fixture"},
                                       "photos": [{"source": source} for source in native]}, native)
                    prepared_result["value"] = result
                    return result, {"seal": "fixture"}

                def infer_native(path):
                    return {
                        "v": native_vectors[path], "faces": 1, "px": 1000, "f2": 0., "s": .9, "t": "fixture",
                        "alignmentEvidence": {
                            "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                            "model": model, "modelId": model_id,
                        },
                    }

                def reuse_fixture(_root, output, _sources, _profile, expected):
                    result = prepared_result["value"]
                    if metadata.content_sha256(pathlib.Path(output) / "manifest.json") != expected:
                        raise ValueError("fixture preparation manifest changed")
                    return result

                run_id = "native-" + profile
                with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                        mock.patch.object(maintenance, "require_authorization"), \
                        mock.patch.object(normal_finish, "viewers", return_value=[]), \
                        mock.patch.object(normal_rebase, "_prepare_with_origin", side_effect=prepare_fixture), \
                        mock.patch.object(normal_rebase, "_validate_preparation_reuse", return_value={"seal": "fixture"}), \
                        mock.patch.object(normal_products, "reuse_prepared", side_effect=reuse_fixture), \
                        mock.patch.object(retained_preparation, "stage_photo"), \
                        mock.patch.object(derivatives, "maintain", return_value=([], [])), \
                        mock.patch.object(derivatives, "verified", side_effect=ValueError("no derivative")), \
                        mock.patch.object(derivatives, "expected_unavailability", return_value="fixture"), \
                        mock.patch.object(api.Embedder, "__call__", side_effect=infer_native, create=True), \
                        mock.patch.object(
                            library_backup, "create_backup",
                            side_effect=lambda *args, **kwargs: create_backup(*args, stamp=run_id, **kwargs),
                        ):
                    bound_path, native_report = normal_named_import.bind_preview(
                        self.root, ["Nadia"], run_id, api=api, profile=profile,
                    )
                    self.assertEqual(set(native_report["nativeMeasurementHashes"]), set(prepared_result["value"][2]))
                    bound = json.loads(bound_path.read_text(encoding="utf-8"))
                    original_bound = bound_path.read_bytes()
                    bound["preparation"]["root"] = str(self.root / "other-preparation")
                    bound_path.write_text(json.dumps(bound), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "preparation path does not bind"):
                        normal_named_import.apply(self.root, ["Nadia"], run_id, api=api, profile=profile)
                    bound_path.write_bytes(original_bound)
                    bound = json.loads(original_bound)
                    evidence_cache = pathlib.Path(bound["nativeEvidence"]["path"])
                    original_cache = evidence_cache.read_bytes()
                    evidence_cache.write_bytes(b"changed cache")
                    with self.assertRaisesRegex(ValueError, "measurement cache changed"):
                        normal_named_import.apply(self.root, ["Nadia"], run_id, api=api, profile=profile)
                    evidence_cache.write_bytes(original_cache)
                    manifest = prepared_result["value"][0] / "manifest.json"
                    original_manifest = manifest.read_bytes()
                    manifest.write_bytes(b"changed manifest")
                    with self.assertRaisesRegex(ValueError, "manifest changed"):
                        normal_named_import.apply(self.root, ["Nadia"], run_id, api=api, profile=profile)
                    manifest.write_bytes(original_manifest)
                    source_cache = pathlib.Path(bound["cache"])
                    self.assertFalse(source_cache.exists())
                    source_cache.write_bytes(b"new source cache")
                    with self.assertRaisesRegex(ValueError, "source cache changed"):
                        normal_named_import.apply(self.root, ["Nadia"], run_id, api=api, profile=profile)
                    source_cache.unlink()
                    receipt = normal_named_import.apply(self.root, ["Nadia"], run_id, api=api, profile=profile)
                    normal_named_import.check_or_recover(self.root, run_id, api=api, profile=profile)
                    published = json.loads(receipt.read_text(encoding="utf-8"))["publishedNative"]
                    self.assertTrue(all(
                        row["sha256"] == metadata.content_sha256(self.root / pathlib.PurePosixPath(row["native"]))
                        for row in published
                    ))
                    with self.assertRaisesRegex(ValueError, "requested profile"):
                        normal_named_import.check_or_recover(self.root, run_id, api=api, profile="fast")
                    normal_named_import.check_or_recover(
                        self.root, run_id, api=api, recover=True, recover_apply=True, profile=profile,
                    )
                    self.assertTrue(all(path.is_file() for path in vectors))
        duplicate = self.photo("Prospects/Old/gallery/old_image_201.jpg", first.read_bytes())
        photo_id = metadata.photo_id_from_name(duplicate.name)
        catalog["photos"][photo_id] = {
            "contentSha256": metadata.content_sha256(first), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="named-exact-copy", **kwargs),
                ):
            _, evidence = normal_named_import.bind_preview(self.root, ["Nadia"], "exact-copy", api=api)
            source = duplicate.relative_to(self.root).as_posix()
            archive = evidence["duplicateArchives"][source]
            self.assertEqual(archive["sha256"], metadata.content_sha256(first))
            receipt = normal_named_import.apply(self.root, ["Nadia"], "exact-copy", api=api)
            normal_named_import.check_or_recover(self.root, "exact-copy", api=api)
            self.assertFalse(duplicate.exists())
            self.assertEqual((self.root / archive["destination"]).read_bytes(), b"named one")
            updated = metadata.load_catalog(self.root / ".likeness-library.json")
            self.assertIn(person_id, updated["photos"][photo_id]["membership"]["sourcePersonIds"])
            self.assertTrue(old_one.exists())
            self.assertTrue(old_two.exists())
            normal_named_import.check_or_recover(self.root, "exact-copy", api=api, recover=True, recover_apply=True)
            self.assertEqual(duplicate.read_bytes(), first.read_bytes())
            self.assertEqual(metadata.load_catalog(self.root / ".likeness-library.json"), catalog)
            self.assertTrue(receipt.is_file())
        duplicate.write_bytes(b"old distinct version")
        previous_membership = catalog["photos"][photo_id].pop("membership")
        catalog["photos"][photo_id]["contentSha256"] = metadata.content_sha256(duplicate)
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "same-ID sources have different bytes"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        self.assertEqual(duplicate.read_bytes(), b"old distinct version")
        self.assertEqual(metadata.load_catalog(self.root / ".likeness-library.json"), catalog)
        duplicate.write_bytes(first.read_bytes())
        catalog["photos"][photo_id]["contentSha256"] = metadata.content_sha256(duplicate)
        catalog["photos"][photo_id]["membership"] = previous_membership
        catalog["photos"][photo_id]["protected"] = True
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "unresolved source or rival dispositions"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        catalog["photos"][photo_id]["protected"] = False
        duplicate.write_bytes(b"different old version")
        catalog["photos"][photo_id]["contentSha256"] = metadata.content_sha256(duplicate)
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "unresolved source or rival dispositions"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        duplicate.write_bytes(first.read_bytes())
        catalog["photos"][photo_id]["contentSha256"] = metadata.content_sha256(duplicate)
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        key = hashlib.sha1(old_one.read_bytes()).hexdigest()
        evidence = cache.emb.pop(key)
        with self.assertRaisesRegex(ValueError, "current measurements.*old_image_101"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        cache.emb[key] = evidence
        evidence["alignmentEvidence"]["modelId"] = "stale"
        with self.assertRaisesRegex(ValueError, "source/model provenance"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        evidence["alignmentEvidence"]["modelId"] = model_id
        proof = normal_rebase._fresh_measurement_proof

        def mutate_after_measurement(*args):
            result = proof(*args)
            recovered.write_bytes(b"changed")
            return result

        with mock.patch.object(normal_rebase, "_fresh_measurement_proof", side_effect=mutate_after_measurement):
            with self.assertRaisesRegex(ValueError, "source or catalogue changed"):
                normal_named_import.preview(self.root, ["Nadia"], api=api)
        for path in (old_one, old_two, recovered):
            catalog["photos"].pop(metadata.photo_id_from_name(path.name))
            path.unlink()
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="named-complete-copy", **kwargs),
                ):
            _, evidence = normal_named_import.bind_preview(self.root, ["Nadia"], "complete-copy", api=api)
            self.assertEqual(evidence["completeReclaims"]["complete"][0]["sourcePersonId"], person_id)
            normal_named_import.apply(self.root, ["Nadia"], "complete-copy", api=api)
            updated = metadata.load_catalog(self.root / ".likeness-library.json")
            self.assertIn("mergedInto", updated["people"][person_id])
            self.assertFalse(duplicate.exists())
            normal_named_import.check_or_recover(self.root, "complete-copy", api=api, recover=True, recover_apply=True)
            self.assertEqual(duplicate.read_bytes(), first.read_bytes())
            self.assertEqual(metadata.load_catalog(self.root / ".likeness-library.json"), catalog)
        cross = self.photo("Prospects/Old/gallery/old_image_299.jpg", first.read_bytes())
        cross_id = metadata.photo_id_from_name(cross.name)
        catalog["photos"][cross_id] = {
            "contentSha256": metadata.content_sha256(cross), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="named-cross-copy", **kwargs),
                ):
            _, evidence = normal_named_import.bind_preview(self.root, ["Nadia"], "cross-copy", api=api)
            cross_source = cross.relative_to(self.root).as_posix()
            self.assertEqual(evidence["duplicateArchives"][cross_source]["selectedPhotoId"], photo_id)
            normal_named_import.apply(self.root, ["Nadia"], "cross-copy", api=api)
            updated = metadata.load_catalog(self.root / ".likeness-library.json")
            self.assertNotIn("membership", updated["photos"][cross_id])
            self.assertIn("mergedInto", updated["people"][person_id])
            normal_named_import.check_or_recover(self.root, "cross-copy", api=api, recover=True, recover_apply=True)
            self.assertEqual(cross.read_bytes(), first.read_bytes())
            self.assertEqual(metadata.load_catalog(self.root / ".likeness-library.json"), catalog)
        catalog["photos"][cross_id]["protected"] = True
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "unresolved source or rival dispositions"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        catalog["photos"][cross_id]["protected"] = False
        catalog["photos"][cross_id]["rejectedPersonIds"] = [person_id]
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "unresolved source or rival dispositions"):
            normal_named_import.preview(self.root, ["Nadia"], api=api)
        catalog["photos"][cross_id].pop("rejectedPersonIds")
        second_copy = self.photo("Prospects/Old/gallery/old_image_202.jpg", second.read_bytes())
        second_id = metadata.photo_id_from_name(second_copy.name)
        catalog["photos"][second_id] = {
            "contentSha256": metadata.content_sha256(second_copy), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="named-duplicate-only", **kwargs),
                ):
            _, evidence = normal_named_import.bind_preview(self.root, ["Nadia"], "duplicate-only", api=api)
            self.assertEqual(len(evidence["duplicateArchives"]), 3)
            normal_named_import.apply(self.root, ["Nadia"], "duplicate-only", api=api)
            updated = metadata.load_catalog(self.root / ".likeness-library.json")
            named = next(person for person in updated["people"].values()
                         if person["folder"] == "Potentials/Nadia")
            self.assertEqual(named["namedIntake"]["sourceFolder"], "Various/Nadia")
            self.assertEqual(updated["people"][person_id]["mergedInto"], named["id"])
            normal_named_import.check_or_recover(self.root, "duplicate-only", api=api, recover=True, recover_apply=True)
            self.assertEqual(second_copy.read_bytes(), second.read_bytes())
            self.assertEqual(metadata.load_catalog(self.root / ".likeness-library.json"), catalog)
        same_id = self.photo("Various/Nadia/review/facebook_1_201.jpg", first.read_bytes())
        same_content = self.photo("Various/Nadia/gallery/facebook_1_203.jpg", first.read_bytes())
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="named-incoming-copies", **kwargs),
                ):
            _, evidence = normal_named_import.bind_preview(self.root, ["Nadia"], "incoming-copies", api=api)
            sources = {row["source"]: row for row in evidence["selectedSources"]}
            self.assertEqual(sources[same_id.relative_to(self.root).as_posix()]["sourceStatus"], "duplicate-archive")
            self.assertFalse(sources[same_id.relative_to(self.root).as_posix()]["referenceEligible"])
            self.assertEqual(sources[same_content.relative_to(self.root).as_posix()]["sourceStatus"],
                             "same-content-nonvoting")
            self.assertFalse(sources[same_content.relative_to(self.root).as_posix()]["referenceEligible"])
            destination = next(row["destination"] for row in evidence["proposedMoves"]
                               if row["source"] == same_content.relative_to(self.root).as_posix())
            normal_named_import.apply(self.root, ["Nadia"], "incoming-copies", api=api)
            self.assertTrue((self.root / destination).is_file())
            normal_named_import.check_or_recover(self.root, "incoming-copies", api=api, recover=True, recover_apply=True)
            self.assertEqual(same_id.read_bytes(), first.read_bytes())
            self.assertEqual(same_content.read_bytes(), first.read_bytes())
        bob = [
            self.photo("Various/Bob/gallery/facebook_1_401.jpg", b"bob one"),
            self.photo("Various/Bob/gallery/facebook_1_402.jpg", b"bob two"),
        ]
        for path, vector in zip(bob, ([1., 0., 0.], [.8, .6, 0.])):
            cache.emb[cache.sha(path)] = {
                "v": vector, "faces": 1, "px": 1000, "f2": 0., "s": .9, "t": "fixture",
                "alignmentEvidence": {
                    "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                    "model": model, "modelId": model_id,
                },
            }
        stamps = iter(("named-batch-one", "named-batch-two"))
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp=next(stamps), **kwargs),
                ):
            normal_named_import.bind_preview(self.root, ["Nadia"], "batch-one", api=api)
            normal_named_import.apply(self.root, ["Nadia"], "batch-one", api=api)
            before_bob = metadata.load_catalog(self.root / ".likeness-library.json")
            nadia = next(person for person in before_bob["people"].values()
                         if person["displayName"] == "Nadia")
            nadia_photos = {
                photo_id: record for photo_id, record in before_bob["photos"].items()
                if record.get("membership", {}).get("personId") == nadia["id"]
            }
            _, bob_plan = normal_named_import.bind_preview(self.root, ["Bob"], "batch-two", api=api)
            self.assertIn("photo:image_203", {row["photoId"] for row in bob_plan["nonVotingSources"]})
            self.assertEqual(bob_plan["duplicateArchives"], {})
            normal_named_import.apply(self.root, ["Bob"], "batch-two", api=api)
            after_bob = metadata.load_catalog(self.root / ".likeness-library.json")
            self.assertEqual(after_bob["people"][nadia["id"]], nadia)
            self.assertEqual({photo_id: after_bob["photos"][photo_id] for photo_id in nadia_photos},
                             nadia_photos)
            self.assertFalse(any(person["displayName"] == "Bob" for person in after_bob["people"].values()))
            bob_sources = {path.relative_to(self.root).as_posix() for path in bob}
            bob_moves = [move for move in bob_plan["proposedMoves"] if move["source"] in bob_sources]
            self.assertEqual(len(bob_moves), 2)
            self.assertTrue(all(not move["referenceEligible"] for move in bob_moves))
            normal_named_import.check_or_recover(self.root, "batch-two", api=api, recover=True, recover_apply=True)
            normal_named_import.check_or_recover(self.root, "batch-one", api=api, recover=True, recover_apply=True)
            self.assertTrue(all(path.is_file() for path in [first, second, same_id, same_content, *bob]))

    def test_selected_recovery_never_falls_back_to_another_catalogue(self):
        from tools.art.likeness_library import normal_named_import

        self.photo("Various/Nadia/gallery/facebook_1_201.jpg", b"named")
        with self.assertRaisesRegex(ValueError, "local catalogue"):
            normal_named_import.preview(self.root, ["Nadia"], api=self.stub_api([]))

    def test_trusted_named_bindings_fail_on_ambiguous_names(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        existing = [
            ("Prospects", "Alice", self.root / "Prospects" / "Alice"),
            ("Models", "Alice", self.root / "Models" / "Alice"),
        ]
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            normal_rebase._trusted_named_bindings(
                self.root, existing, {"people": {}, "photos": {}},
            )

    def test_trusted_source_claims_reject_conflicting_ids_and_content(self):
        alice = self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        bob = self.photo("Various/Bob/gallery/facebook_1_101.jpg", b"bob")
        folders = [
            ("Prospects", "Alice", alice.parent.parent),
            ("Prospects", "Bob", bob.parent.parent),
        ]
        rows, _, _ = normal_rebase._hash_sources(self.root, {}, self.stub_api([]), folders=folders)
        claims, references = normal_rebase._trusted_source_claims(rows)
        self.assertEqual(len(claims), 2)
        self.assertEqual(set(references), {"Prospects/Alice", "Prospects/Bob"})
        conflict = copy.deepcopy(rows)
        conflict[1]["sourceHash"] = conflict[0]["sourceHash"]
        with self.assertRaisesRegex(ValueError, "shared"):
            normal_rebase._trusted_source_claims(conflict)
        conflict = copy.deepcopy(rows)
        conflict[1]["photoId"] = conflict[0]["photoId"]
        with self.assertRaisesRegex(ValueError, "conflict"):
            normal_rebase._trusted_source_claims(conflict)

    def test_trusted_named_versions_keep_original_and_preserve_alternate(self):
        original = self.photo("Various/Alice/gallery/.facebook_1_100.jpg", b"original")
        alternate = self.photo("Various/Alice/gallery/alice_image_100.jpg", b"modified")
        api = self.stub_api([])
        folders = [("Prospects", "Alice", original.parent.parent)]
        rows, _, _ = normal_rebase._hash_sources(self.root, {}, api, folders=folders)
        claims, references = normal_rebase._trusted_source_claims(rows)
        photo_id = "photo:image_100"
        self.assertEqual(claims[photo_id]["source"], original.relative_to(self.root).as_posix())
        self.assertEqual(references["Prospects/Alice"][photo_id], metadata.content_sha256(original))
        active, held, _, _, _ = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), api, archive_collisions=True,
            trusted_claims=claims, allow_exact_trusted_membership=True,
        )
        self.assertFalse(held)
        self.assertEqual([row["source"] for row in active], [original.relative_to(self.root).as_posix()])
        archived = next(row for row in rows if row["source"] == alternate.relative_to(self.root).as_posix())
        self.assertEqual(archived["sourceStatus"], "duplicate-archive")
        self.assertIn("same-ID named version", archived["reason"])
        self.assertEqual(alternate.read_bytes(), b"modified")

        protected = self.empty_catalog()
        protected["photos"][photo_id] = {"contentSha256": metadata.content_sha256(alternate), "protected": True}
        rows, _, _ = normal_rebase._hash_sources(self.root, {}, api, folders=folders)
        _, held, _, _, _ = normal_rebase._classify_sources(
            self.root, rows, {}, protected, api, archive_collisions=True, trusted_claims=claims,
        )
        self.assertEqual(len(held), 2)

    def test_trusted_named_versions_reject_ambiguous_or_cross_owner_cases(self):
        first = self.photo("Various/Alice/gallery/.facebook_1_100.jpg", b"original")
        second = self.photo("Various/Alice/gallery/alice_image_100.jpg", b"modified")
        api = self.stub_api([])
        folders = [("Prospects", "Alice", first.parent.parent)]
        rows, _, _ = normal_rebase._hash_sources(self.root, {}, api, folders=folders)
        cross_owner = copy.deepcopy(rows)
        cross_owner[1]["owner"] = "Prospects/Bob"
        with self.assertRaisesRegex(ValueError, "conflicting"):
            normal_rebase._trusted_source_claims(cross_owner)
        ambiguous = copy.deepcopy(rows)
        next(row for row in ambiguous if row["source"].endswith(second.name))["source"] = (
            "Various/Alice/gallery/facebook_2_100.jpg"
        )
        with self.assertRaisesRegex(ValueError, "conflicting"):
            normal_rebase._trusted_source_claims(ambiguous)
        review = copy.deepcopy(rows)
        review[1]["bucket"] = "review"
        with self.assertRaisesRegex(ValueError, "conflicting"):
            normal_rebase._trusted_source_claims(review)

    def test_trusted_preparation_alias_with_different_source_bytes_is_held(self):
        rows = [
            {"source": "Various/A/gallery/a.jpg", "owner": "Prospects/A",
             "photoId": "a", "sourceHash": "1" * 64, "trustedSource": True},
            {"source": "Prospects/B/gallery/b.jpg", "owner": "Prospects/B",
             "photoId": "b", "sourceHash": "2" * 64},
        ]
        with self.assertRaisesRegex(ValueError, "prepared.*trusted"):
            normal_rebase._validate_trusted_measurements(
                rows, {"Various/A/gallery/a.jpg": "3" * 64, "Prospects/B/gallery/b.jpg": "3" * 64},
            )
        rows[1]["sourceHash"] = rows[0]["sourceHash"]
        normal_rebase._validate_trusted_measurements(
            rows, {"Various/A/gallery/a.jpg": "3" * 64, "Prospects/B/gallery/b.jpg": "3" * 64},
        )

    def test_named_inventory_includes_review_only_folders_without_counting_its_sources(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"same")
        self.photo("Various/review/various_image_100.jpg", b"same")
        self.photo("Prospects/Old/review/old_image_100.jpg", b"different")
        api = self.stub_api([("Various", "Alice", self.root / "Various" / "Alice")])

        report = normal_rebase._named_intake_inventory(self.root, {}, api)

        self.assertEqual(report["existingSourceCount"], 2)
        matches = report["namedSources"][0]["sameIdExisting"]
        self.assertEqual({row["owner"] for row in matches}, {"Various", "Prospects/Old"})
        self.assertEqual({row["sameBytes"] for row in matches}, {True, False})

    def test_named_inventory_distinguishes_verified_retained_original(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"raw original")
        old = self.photo("Prospects/Old/gallery/old_image_100.jpg", b"prepared")
        self.assertIsNotNone(self.retain_original(old, b"raw original"))
        api = self.stub_api([])

        report = normal_rebase._named_intake_inventory(self.root, {}, api)

        match = report["namedSources"][0]["sameIdExisting"][0]
        self.assertFalse(match["sameBytes"])
        self.assertEqual(match["byteRelationship"], "verified-retained-original")

    def test_named_inventory_surfaces_invalid_retained_lineage(self):
        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"raw original")
        old = self.photo("Prospects/Old/gallery/old_image_100.jpg", b"prepared")
        self.assertIsNotNone(self.retain_original(old, b"raw original"))
        old.write_bytes(b"edited")

        report = normal_rebase._named_intake_inventory(self.root, {}, self.stub_api([]))

        match = report["namedSources"][0]["sameIdExisting"][0]
        self.assertEqual(match["sourceStatus"], "held")
        self.assertIn("invalid or conflicting", match["sourceHoldReason"])
        self.assertEqual(match["byteRelationship"], "different-bytes-unverified-lineage")

    def test_named_inventory_refuses_missing_root(self):
        with self.assertRaisesRegex(ValueError, "root does not exist"):
            normal_rebase._named_intake_inventory(self.root / "missing", {}, self.stub_api([]))

    def test_named_inventory_cannot_be_combined_with_publication(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                normal_rebase._parser().parse_args(["--named-intake-preview", "--apply"])

    def test_named_inventory_cli_requires_an_explicit_sandbox_and_rejects_rebase_options(self):
        from tools.art import likeness

        with mock.patch.object(likeness, "configuration", return_value={}), \
                mock.patch.object(normal_rebase, "is_sandbox_working_path", return_value=True), \
                contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                normal_rebase.main(["--named-intake-preview"])
            with self.assertRaises(SystemExit):
                normal_rebase.main([
                    "--root", str(self.root), "--named-intake-preview", "--reconsider-holds",
                ])
            with contextlib.redirect_stdout(io.StringIO()) as output:
                status = normal_rebase.main(["--root", str(self.root), "--named-intake-preview"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output.getvalue())["namedSourceCount"], 0)

    def test_named_folder_selector_cannot_be_used_for_a_rebase(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            normal_rebase.main(["--root", str(self.root), "--named-folder", "Alice", "--dry-run"])

    def test_named_inventory_cli_selects_only_requested_folder(self):
        from tools.art import likeness

        self.photo("Various/Alice/gallery/facebook_1_100.jpg", b"alice")
        self.photo("Various/Bob/gallery/facebook_2_101.jpg", b"bob")
        with mock.patch.object(likeness, "configuration", return_value={}), \
                mock.patch.object(normal_rebase, "is_sandbox_working_path", return_value=True), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            status = normal_rebase.main([
                "--root", str(self.root), "--named-intake-preview", "--named-folder", "Alice",
            ])
        self.assertEqual(status, 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report["selectedNames"], ["Alice"])
        self.assertEqual(report["unselectedNames"], ["Bob"])
        self.assertEqual([row["identity"] for row in report["namedSources"]], ["Alice"])

    def folders(self, *rows):
        return list(rows)

    def stub_api(self, folders):
        class FakePhoto:
            def __init__(self, path, group, folder, digest, data):
                self.path = pathlib.Path(path)
                self.group, self.folder = group, folder
                self.key = group if group == folder else f"{group}/{folder}"
                self.sha = digest
                self.name = self.path.name
                self.faces = (data or {}).get("faces", -1)
                self.f2 = (data or {}).get("f2", 0)
                self.px = (data or {}).get("px", 0)
                self.raw = np.asarray((data or {}).get("v"), dtype=float) if (data or {}).get("v") else None
                self.vec = None
                self.box = (data or {}).get("box")

            def usable(self, minimum):
                return self.raw is not None and self.px >= minimum

        class FakeSpace:
            def __init__(self, photos, settings, mean=None):
                self.photos = list(photos)
                self.st = settings
                self.mean = np.asarray(mean, dtype=float) if mean is not None else np.zeros(2)
                self.person = self.photos
                self.by_key = {}
                for photo in self.photos:
                    if photo.raw is not None:
                        centered = photo.raw - self.mean
                        norm = np.linalg.norm(centered)
                        photo.vec = centered / (norm if norm else 1)
                    self.by_key.setdefault(photo.key, []).append(photo)

        class Token:
            def __init__(self):
                self.value = contextvars.ContextVar("fake-domain", default=False)

            def set(self, value):
                return self.value.set(value)

            def reset(self, token):
                self.value.reset(token)

            def get(self):
                return self.value.get()

        class FakeCache:
            def __init__(self, _path):
                self.stat, self.emb = {}, {}
                self.centering_mean = None
                self.centering_domain = None

        class FakeEmbedder:
            det = object()

            def configure_evidence(self, *_args, **_kwargs):
                return None

        class FakeCW:
            @staticmethod
            def photo_folders(_cfg, _root):
                return folders

            @staticmethod
            def storage_root(_cfg, _kind, root):
                return pathlib.Path(root) / "reports"

        return SimpleNamespace(
            Photo=FakePhoto,
            Space=FakeSpace,
            Cache=FakeCache,
            Embedder=FakeEmbedder,
            configuration=lambda: {},
            cache_path=lambda _args, root: pathlib.Path(root) / "cache.json",
            metadata=metadata,
            cw=FakeCW(),
            domains=SimpleNamespace(CURRENT=Token(), READ_ONLY=Token()),
        )

    def test_native_bind_rejects_model_change_between_assessments(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        api = self.stub_api([])
        first = {"measurementProof": {"modelId": "first", "model": {"version": 1}}}
        second = {"measurementProof": {"modelId": "second", "model": {"version": 2}}}
        runtime = {"cache": object()}
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(normal_named_import, "measurement_inventory", return_value={"sources": []}), \
                mock.patch.object(normal_named_import, "preview", side_effect=[(first, runtime), (second, runtime)]):
            with self.assertRaisesRegex(ValueError, "models changed between"):
                normal_named_import.bind_preview(self.root, ["Nadia"], "model-change", api=api, profile="lean")
        path, _, _ = normal_named_import._paths(self.root, api.configuration(), api, "model-change")
        self.assertFalse(path.exists())

    def test_native_bind_resume_refuses_fast_and_incomplete_preparation(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        api = self.stub_api([])
        inventory = {"sources": [{"source": "Various/Nadia/gallery/photo.jpg",
                                  "retainedPreparation": False}]}
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(normal_named_import, "measurement_inventory", return_value=inventory):
            with self.assertRaisesRegex(ValueError, "requires a FULL or LEAN"):
                normal_named_import.bind_preview(self.root, ["Nadia"], "resume", api=api, resume=True)
            with self.assertRaisesRegex(ValueError, "requires bound incomplete preparation or a complete seal"):
                normal_named_import.bind_preview(self.root, ["Nadia"], "resume", api=api,
                                                 profile="lean", resume=True)

    def test_native_cast_choice_profiles_with_real_preparation_and_recovery(self):
        self._native_cast_profiles_with_real_preparation_and_recovery(automatic=False)

    def test_native_automatic_cast_profiles_with_real_preparation_and_recovery(self):
        self._native_cast_profiles_with_real_preparation_and_recovery(automatic=True)

    def _native_cast_profiles_with_real_preparation_and_recovery(self, *, automatic):
        import image_preparation
        from tools import art
        from tools.art import image_preparation as origin_preparation, library_backup
        from tools.art.likeness_library import engine, maintenance, normal_finish, normal_import, normal_named_import, reconciliation, sandbox
        from tools.workflows import comfy_workflows as cw

        self.assertEqual(origin_preparation.RECIPE, image_preparation.RECIPE)
        self.root = self.root.parent / "Sovereign Territories Sandbox" / "Working"
        self.root.mkdir(parents=True)
        self.assertTrue(sandbox.is_sandbox_working_path(self.root))
        specs = [
            ("Various/Trusted/gallery/facebook_1_201.jpg", (80, 50, 70), [.32, 0., np.sqrt(1 - .32 ** 2)]),
            ("Various/Trusted/gallery/facebook_1_202.jpg", (90, 60, 80), [-.32, 0., np.sqrt(1 - .32 ** 2)]),
            ("Various/Trusted/gallery/facebook_1_203.jpg", (100, 70, 90), [0., .32, np.sqrt(1 - .32 ** 2)]),
            ("Various/Trusted/gallery/facebook_1_204.jpg", (110, 75, 95), [0., -.32, np.sqrt(1 - .32 ** 2)]),
            ("Prospects/Rival/gallery/rival_image_301.jpg", (130, 80, 100), [1., 0., 0.]),
            ("Prospects/Rival/gallery/rival_image_302.jpg", (140, 90, 110), [.99, .1, 0.]),
        ]
        if automatic:
            specs[-2:] = [
                ("Prospects/Rival/gallery/rival_image_301.jpg", (130, 80, 100), [.1, 0., -np.sqrt(.99)]),
                ("Prospects/Rival/gallery/rival_image_302.jpg", (140, 90, 110), [-.1, 0., -np.sqrt(.99)]),
            ]
            for index in range(6):
                specs.append((f"Prospects/Rival/gallery/rival_image_{310 + index}.jpg",
                              (150 + index, 100 + index, 120 + index), [0., 0., -1.]))
            specs.extend([
                ("Sisters/Slot/gallery/slot_image_401.jpg", (40, 100, 50), [.27, 0., np.sqrt(1 - .27 ** 2)]),
                ("Sisters/Slot/gallery/slot_image_402.jpg", (50, 110, 60), [-.27, 0., np.sqrt(1 - .27 ** 2)]),
                ("Sisters/Slot/gallery/slot_image_403.jpg", (60, 120, 70), [0., .27, np.sqrt(1 - .27 ** 2)]),
                ("Sisters/Slot/gallery/slot_image_404.jpg", (70, 130, 80), [0., -.27, np.sqrt(1 - .27 ** 2)]),
            ])
        vectors = {}
        for relative, color, vector in specs:
            path = self.root / pathlib.PurePosixPath(relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (160, 240), color).save(path)
            vectors[path] = vector
        old_folder = self.root / "Sisters" / "Slot"
        history = old_folder / "gallery" / "z_old_person.txt"
        history.parent.mkdir(parents=True, exist_ok=True)
        history.write_text("Name: Old Person\n2020-01-01 new person\n", encoding="utf-8")
        person_id = "person_" + "a" * 32
        catalog = self.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Sisters/Slot", "displayName": "Slot",
            "folderHistory": [], "identityAnchors": [], "protected": False,
            "names": {"originalName": "Old Original", "currentName": "Old Person", "originalSource": "recorded-history"},
        }
        for path in vectors:
            if old_folder in path.parents:
                catalog["photos"][metadata.photo_id_from_name(path.name)] = {
                    "contentSha256": metadata.content_sha256(path), "protected": False,
                    "membership": {"personId": person_id, "groupId": None, "status": "supported",
                                   "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64},
                }
        catalogue = self.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalogue)
        cfg = cw.load_cfg()
        api = self.stub_api([("Sisters", "Slot", old_folder),
                             ("Prospects", "Rival", self.root / "Prospects" / "Rival")])
        api.configuration = lambda: cfg
        api.cw.storage_root = lambda config, kind, root: cw.storage_root(config, kind, root=root)
        api.Cache = engine.Cache
        api.__file__ = str(ROOT / "tools" / "art" / "likeness.py")
        api.plan_reconciliation = reconciliation.plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        model = {"fixture": "model"}
        model_id = hashlib.sha256(json.dumps(model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        api.Embedder._model_identity = lambda _self, _cv2: (model, model_id)
        api.Embedder.model_id = model_id
        cache = self.root / "cache.json"
        cache.write_text(json.dumps({"stat": {}, "emb": {}, "centeringMean": [0., 0., 0.],
                                     "centeringDomain": "general"}), encoding="utf-8")
        originals = {path: path.read_bytes() for path in vectors}
        catalogue_before, history_before = catalogue.read_bytes(), history.read_bytes()
        models = self.root / "fixture-models"
        models.mkdir()
        for spec in image_preparation.models.MODELS.values():
            (models / spec["file"]).write_bytes(b"fixture model")
        detector = models / "face.onnx"
        detector.write_bytes(b"fixture detector")
        native_vectors = {}
        actual_prepare = normal_rebase._prepare_with_origin

        def prepare(*args, **kwargs):
            prepared, seal = actual_prepare(*args, **kwargs)
            for source, native in prepared[2].items():
                native_vectors[native] = vectors[self.root / pathlib.PurePosixPath(source)]
            return prepared, seal

        def infer(path):
            vector = vectors[path] if path in vectors else native_vectors[path]
            return {"v": vector, "faces": 1, "px": 1000, "f2": 0., "s": .9, "t": "fixture",
                    "box": [.3, .2, .4, .4], "alignmentEvidence": {
                        "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                        "model": model, "modelId": model_id,
                    }}

        backup = library_backup.create_backup
        choice = [] if automatic else ["--cast-slot", "Trusted=Sisters/Slot"]
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(maintenance, "require_authorization"))
            stack.enter_context(mock.patch.object(normal_finish, "viewers", return_value=[]))
            stack.enter_context(mock.patch.object(image_preparation.preparation_geometry, "detect_faces",
                                                 return_value=([[50., 40., 60., 70.]], "fixture")))
            stack.enter_context(mock.patch.object(image_preparation.pipeline.subjects, "detect", return_value=None))
            stack.enter_context(mock.patch.object(image_preparation.pipeline.fill, "fill",
                                                 side_effect=lambda image, _mask: image))
            stack.enter_context(mock.patch.object(image_preparation.models, "folder", return_value=models))
            stack.enter_context(mock.patch.object(image_preparation.preparation_geometry, "local_model", return_value=detector))
            stack.enter_context(mock.patch.object(image_preparation.cw, "load_cfg", return_value=cfg))
            prep = stack.enter_context(mock.patch.object(normal_rebase, "_prepare_with_origin", side_effect=prepare))
            stack.enter_context(mock.patch.object(normal_rebase, "_ensure_intake_viewer", return_value="fixture"))
            stack.enter_context(mock.patch.object(normal_rebase, "_validate_stable_viewers", return_value=[]))
            stack.enter_context(mock.patch.object(normal_rebase.normal_recap, "publish"))
            stack.enter_context(mock.patch.object(api.Embedder, "__call__", side_effect=infer, create=True))
            stack.enter_context(mock.patch.object(art, "likeness", api, create=True))
            stack.enter_context(mock.patch.object(api.cw, "load_cfg", return_value=cfg, create=True))
            for profile in ("lean", "full"):
                for entry in ("selected", "rebase"):
                    with self.subTest(profile=profile, entry=entry), mock.patch.object(
                        library_backup, "create_backup",
                        side_effect=lambda *args, **kwargs: backup(
                            *args, stamp="real-cast-" + profile + "-" + entry, **kwargs,
                        ),
                    ), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                        run_id = "real-cast-" + profile + "-" + entry
                        common = ["--root", str(self.root), "--profile", profile, "--run-id", run_id]
                        planned = common + ["--cache", str(cache)]
                        start_count = prep.call_count
                        if entry == "selected":
                            action = lambda args: normal_import.main(args)
                            bind = ["--named-recovery-bind", "--named-folder", "Trusted"] + choice
                            apply = ["--named-recovery-apply", "--named-folder", "Trusted"] + choice
                            check, recover = ["--named-recovery-check"], ["--named-recovery-recover-apply"]
                        else:
                            action = lambda args: normal_rebase.main(args)
                            bind = ["--fresh-source-release", "--trusted-named-intake"] + choice
                            apply = bind + ["--apply"]
                            check, recover = ["--check"], ["--recover-apply"]
                        self.assertEqual(action(planned + bind), 0, errors.getvalue())
                        self.assertGreater(prep.call_count, start_count)
                        preview_path = (
                            normal_named_import._paths(self.root, cfg, api, run_id)[0] if entry == "selected"
                            else normal_rebase._receipt_path(self.root, run_id, cfg, preview=True)
                        )
                        plan = json.loads(preview_path.read_text(encoding="utf-8"))["plan"]
                        self.assertFalse(plan["trustedSourceAssessmentPublicationBlocked"],
                                         (plan["trustedSourceAssessment"],
                                          plan.get("settleLostCoreWarnings")))
                        self.assertEqual(plan["castSlotChoices"], {} if automatic else {"Trusted": "Sisters/Slot"})
                        if automatic:
                            self.assertEqual(plan["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
                        moves = plan["proposedMoves"] if entry == "selected" else plan["moves"]
                        supplied = [row for row in moves if row.get("trustedNamedIntake")]
                        self.assertEqual(len(supplied), 4)
                        for row in supplied:
                            self.assertEqual(row["castAdmission"]["mode"], "supported-gallery")
                            self.assertNotIn(row["photoId"], row["supportPhotoIds"])
                            self.assertGreaterEqual(len(set(row["supportPhotoIds"])), 2)
                        cache_before_apply = cache.read_bytes()
                        self.assertEqual(action(planned + apply), 0, errors.getvalue())
                        if entry == "rebase" and profile == "lean":
                            published_cache = cache.read_bytes()
                            cache.write_bytes(b"unexpected cache edit")
                            self.assertEqual(action(common + check), 1)
                            self.assertIn("normal published content changed", errors.getvalue())
                            cache.write_bytes(published_cache)
                        self.assertEqual(action(common + check), 0, errors.getvalue())
                        person = metadata.load_catalog(catalogue)["people"][person_id]
                        self.assertEqual((person["folder"], person["displayName"]), ("Sisters/Slot", "Slot"))
                        self.assertEqual((person["names"]["originalName"], person["names"]["currentName"]),
                                         ("Trusted", "Trusted"))
                        self.assertEqual(action(common + recover), 0, errors.getvalue())
                        self.assertEqual({path: path.read_bytes() for path in vectors}, originals)
                        self.assertEqual((catalogue.read_bytes(), history.read_bytes()),
                                         (catalogue_before, history_before))
                        self.assertEqual(cache.read_bytes(), cache_before_apply)

            if automatic:
                return

            # A different fixture has old mixed members; no permission guard is mocked.
            for relative, color, vector in (
                ("Sisters/Slot/gallery/slot_image_101.jpg", (50, 20, 40), [0., 0., 1.]),
                ("Sisters/Slot/review/slot_image_102.jpg", (60, 30, 50), [1., 0., 0.]),
            ):
                path = self.root / pathlib.PurePosixPath(relative)
                path.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGB", (160, 240), color).save(path)
                vectors[path] = vector
            mixed_before = {path: path.read_bytes() for path in vectors}
            for profile in ("lean", "full"):
                for entry in ("selected", "rebase"):
                    with self.subTest(profile=profile, entry="mixed-" + entry), mock.patch.object(
                        library_backup, "create_backup",
                        side_effect=lambda *args, **kwargs: backup(
                            *args, stamp="mixed-" + profile + "-" + entry, **kwargs,
                        ),
                    ), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                        run_id = "mixed-" + profile + "-" + entry
                        common = ["--root", str(self.root), "--profile", profile, "--run-id", run_id]
                        planned = common + ["--cache", str(cache)]
                        if entry == "selected":
                            action = lambda args: normal_import.main(args)
                            bind = ["--named-recovery-bind", "--named-folder", "Trusted"] + choice
                            apply = ["--named-recovery-apply", "--named-folder", "Trusted"] + choice
                            check, recover = ["--named-recovery-check"], ["--named-recovery-recover-apply"]
                            path = normal_named_import._paths(self.root, cfg, api, run_id)[0]
                        else:
                            action = lambda args: normal_rebase.main(args)
                            bind = ["--fresh-source-release", "--trusted-named-intake"] + choice
                            apply = bind + ["--apply"]
                            check, recover = ["--check"], ["--recover-apply"]
                            path = normal_rebase._receipt_path(self.root, run_id, cfg, preview=True)
                        self.assertEqual(action(planned + bind), 0, errors.getvalue())
                        plan = json.loads(path.read_text(encoding="utf-8"))["plan"]
                        self.assertFalse(plan["castNameCorrections"]["held"])
                        members = {row["photoId"]: row for row in plan["castNameCorrections"]["prepared"][0]["members"]}
                        self.assertEqual(members["photo:image_101"]["disposition"], "independently-supported")
                        self.assertEqual(members["photo:image_102"]["disposition"], "normal-outgoing")
                        self.assertTrue(members["photo:image_102"]["decision"]["destination"].startswith("Prospects/Rival/"))
                        cache_before_apply = cache.read_bytes()
                        self.assertEqual(action(planned + apply), 0, errors.getvalue())
                        self.assertEqual(action(common + check), 0, errors.getvalue())
                        person = metadata.load_catalog(catalogue)["people"][person_id]
                        self.assertEqual((person["folder"], person["displayName"]), ("Sisters/Slot", "Slot"))
                        self.assertEqual(person["names"]["currentName"], "Trusted")
                        self.assertEqual(action(common + recover), 0, errors.getvalue())
                        self.assertEqual({path: path.read_bytes() for path in vectors}, mixed_before)
                        self.assertEqual((catalogue.read_bytes(), history.read_bytes(), cache.read_bytes()),
                                         (catalogue_before, history_before, cache_before_apply))

            with mock.patch.object(
                library_backup, "create_backup",
                side_effect=lambda *args, **kwargs: backup(*args, stamp="mixed-failure", **kwargs),
            ), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                args = ["--root", str(self.root), "--profile", "lean", "--run-id", "mixed-failure",
                        "--cache", str(cache), "--fresh-source-release", "--trusted-named-intake"] + choice
                self.assertEqual(normal_rebase.main(args), 0, errors.getvalue())
                cache_before_apply = cache.read_bytes()
                with mock.patch.object(normal_finish, "viewers", side_effect=OSError("injected finalizer failure")):
                    self.assertEqual(normal_rebase.main(args + ["--apply"]), 1, errors.getvalue())
                self.assertIn("rolled-back", errors.getvalue())
                self.assertEqual({path: path.read_bytes() for path in vectors}, mixed_before)
                self.assertEqual((catalogue.read_bytes(), history.read_bytes(), cache.read_bytes()),
                                 (catalogue_before, history_before, cache_before_apply))

    def test_category_replan_reuses_real_preparation_and_replays_both_native_profiles(self):
        import image_preparation
        from tools import art
        from tools.art import image_preparation as origin_preparation, library_backup
        from tools.art.likeness_library import (
            engine, maintenance, normal_finish, normal_import, normal_named_import, reconciliation,
        )
        from tools.workflows import comfy_workflows as cw

        self.assertEqual(origin_preparation.RECIPE, image_preparation.RECIPE)
        self.root = self.root.parent / "Sovereign Territories Sandbox" / "Working"
        self.root.mkdir(parents=True)
        vectors = {}
        for index in range(11):
            path = self.root / "Various" / "Trusted" / "gallery" / f"facebook_1_{201 + index}.jpg"
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (160, 240), (30 + index * 10, 50, 80)).save(path)
            vectors[path] = [0., 0., 1.] if index < 9 else [1., 0., 0.]
        for index in range(2):
            path = self.root / "Models" / "Rival" / "gallery" / f"rival_image_{301 + index}.jpg"
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (160, 240), (80, 100 + index * 10, 70)).save(path)
            vectors[path] = [1., 0., 0.]
        original = {path: path.read_bytes() for path in vectors}
        catalog = self.empty_catalog()
        person_id = "person_" + "a" * 32
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Models/Rival", "displayName": "Rival",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        for path in vectors:
            if "Rival" in path.parts:
                catalog["photos"][metadata.photo_id_from_name(path.name)] = {
                    "contentSha256": metadata.content_sha256(path), "protected": False,
                    "membership": {"personId": person_id, "groupId": None, "status": "supported",
                                   "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64},
                }
        catalogue = self.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalogue)
        original_catalogue = catalogue.read_bytes()
        cfg = cw.load_cfg()
        api = self.stub_api([("Models", "Rival", self.root / "Models" / "Rival")])
        api.configuration = lambda: cfg
        api.cw.storage_root = lambda config, kind, root: cw.storage_root(config, kind, root=root)
        api.Cache = engine.Cache
        api.__file__ = str(ROOT / "tools" / "art" / "likeness.py")
        api.plan_reconciliation = reconciliation.plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        model = {"fixture": "model"}
        model_id = hashlib.sha256(json.dumps(model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        api.Embedder._model_identity = lambda _self, _cv2: (model, model_id)
        api.Embedder.model_id = model_id
        cache = self.root / "cache.json"
        cache.write_text(json.dumps({"stat": {}, "emb": {}, "centeringMean": [0., 0., 0.],
                                     "centeringDomain": "general"}), encoding="utf-8")
        models = self.root / "fixture-models"
        models.mkdir()
        for spec in image_preparation.models.MODELS.values():
            (models / spec["file"]).write_bytes(b"fixture model")
        detector = models / "face.onnx"
        detector.write_bytes(b"fixture detector")
        actual_prepare = normal_rebase._prepare_with_origin
        native_vectors = {}

        def prepare(*args, **kwargs):
            prepared, seal = actual_prepare(*args, **kwargs)
            for source, native in prepared[2].items():
                native_vectors[native] = vectors[self.root / pathlib.PurePosixPath(source)]
            return prepared, seal

        def infer(path):
            vector = vectors[path] if path in vectors else native_vectors[path]
            return {"v": vector, "faces": 1, "px": 1000, "f2": 0., "s": .9, "t": "fixture",
                    "box": [.3, .2, .4, .4], "alignmentEvidence": {
                        "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                        "model": model, "modelId": model_id,
                    }}

        backup = library_backup.create_backup
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(maintenance, "require_authorization"))
            stack.enter_context(mock.patch.object(normal_finish, "viewers", return_value=[]))
            stack.enter_context(mock.patch.object(image_preparation.preparation_geometry, "detect_faces",
                                                 return_value=([[50., 40., 60., 70.]], "fixture")))
            stack.enter_context(mock.patch.object(image_preparation.pipeline.subjects, "detect", return_value=None))
            stack.enter_context(mock.patch.object(image_preparation.pipeline.fill, "fill",
                                                 side_effect=lambda image, _mask: image))
            stack.enter_context(mock.patch.object(image_preparation.models, "folder", return_value=models))
            stack.enter_context(mock.patch.object(image_preparation.preparation_geometry, "local_model",
                                                 return_value=detector))
            stack.enter_context(mock.patch.object(image_preparation.cw, "load_cfg", return_value=cfg))
            prep = stack.enter_context(mock.patch.object(normal_rebase, "_prepare_with_origin", side_effect=prepare))
            stack.enter_context(mock.patch.object(normal_rebase, "_ensure_intake_viewer", return_value="fixture"))
            stack.enter_context(mock.patch.object(normal_rebase, "_validate_stable_viewers", return_value=[]))
            stack.enter_context(mock.patch.object(normal_rebase.normal_recap, "publish"))
            stack.enter_context(mock.patch.object(api.Embedder, "__call__", side_effect=infer, create=True))
            stack.enter_context(mock.patch.object(art, "likeness", api, create=True))
            stack.enter_context(mock.patch.object(api.cw, "load_cfg", return_value=cfg, create=True))
            for profile in ("lean", "full"):
                for entry in ("selected", "rebase"):
                    with self.subTest(profile=profile, entry=entry), mock.patch.object(
                        library_backup, "create_backup",
                        side_effect=lambda *args, **kwargs: backup(
                            *args, stamp="replan-" + profile + "-" + entry, **kwargs,
                        ),
                    ), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                        run_id = "real-replan-" + profile + "-" + entry
                        common = ["--root", str(self.root), "--profile", profile, "--run-id", run_id]
                        planned = common + ["--cache", str(cache)]
                        if entry == "selected":
                            action = normal_import.main
                            bind = ["--named-recovery-bind", "--named-folder", "Trusted"]
                            apply = ["--named-recovery-apply", "--named-folder", "Trusted"]
                            check, recover = ["--named-recovery-check"], ["--named-recovery-recover-apply"]
                            receipt = normal_named_import._paths(self.root, cfg, api, run_id)[0]
                        else:
                            action = normal_rebase.main
                            bind = ["--fresh-source-release", "--trusted-named-intake"]
                            apply = bind + ["--apply"]
                            check, recover = ["--check"], ["--recover-apply"]
                            receipt = normal_rebase._receipt_path(self.root, run_id, cfg, preview=True)
                        before = prep.call_count
                        self.assertEqual(action(planned + bind), 0, errors.getvalue())
                        self.assertEqual(prep.call_count, before + 1)
                        plan = json.loads(receipt.read_text(encoding="utf-8"))["plan"]
                        self.assertEqual(plan["finalNamedFormation"]["Trusted"]["folder"], "Prospects/Trusted")
                        self.assertEqual(plan["finalNamedFormation"]["Trusted"]["usablePhotos"], 9)
                        self.assertTrue(plan["formationReplan"])
                        if entry == "rebase":
                            earlier = plan["formationReplanPhaseLogs"]
                            self.assertEqual(len(earlier), len(plan["formationReplan"]))
                            self.assertIn("bounded-two-round-admission", [row["phase"] for row in earlier[0]])
                        self.assertFalse(plan["trustedSourceAssessmentPublicationBlocked"])
                        cache_before_apply = cache.read_bytes()
                        self.assertEqual(action(planned + apply), 0, errors.getvalue())
                        self.assertEqual(prep.call_count, before + 1)
                        self.assertEqual(action(common + check), 0, errors.getvalue())
                        self.assertEqual(action(common + recover), 0, errors.getvalue())
                        self.assertEqual({path: path.read_bytes() for path in vectors}, original)
                        self.assertEqual(catalogue.read_bytes(), original_catalogue)
                        self.assertEqual(cache.read_bytes(), cache_before_apply)

    def test_native_profiles_with_real_preparation_and_transaction(self):
        import image_preparation
        from tools import art
        from tools.art import image_preparation as origin_preparation, library_backup, likeness
        from tools.art.likeness_library import engine, maintenance, normal_finish, normal_import, normal_named_import, reconciliation, sandbox
        from tools.workflows import comfy_workflows as cw

        self.assertEqual(origin_preparation.RECIPE, image_preparation.RECIPE)
        self.root = self.root.parent / "Sovereign Territories Sandbox" / "Working"
        self.root.mkdir(parents=True)
        self.assertTrue(sandbox.is_sandbox_working_path(self.root))
        specs = [
            ("Prospects/Old/gallery/old_image_101.jpg", (50, 20, 40), [1., 0., 0.]),
            ("Prospects/Old/gallery/old_image_102.jpg", (60, 30, 50), [.8, .6, 0.]),
            ("Prospects/Old/review/old_image_103.jpg", (70, 40, 60), [0., 0., 1.]),
            ("Various/Nadia/gallery/facebook_1_201.jpg", (80, 50, 70), [0., .3, np.sqrt(.91)]),
            ("Various/Nadia/gallery/facebook_1_202.jpg", (90, 60, 80), [0., -.3, np.sqrt(.91)]),
            ("Various/Nadia/gallery/facebook_1_203.jpg", (100, 70, 90), [1., 0., 0.]),
            ("Various/Nadia/gallery/facebook_1_205.jpg", (110, 75, 95),
             [0., -1., 0.]),
        ]
        vectors = {}
        for relative, color, vector in specs:
            path = self.root / pathlib.PurePosixPath(relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (160, 240), color).save(path)
            vectors[path] = vector
        cross_id = self.root / "Prospects" / "Old" / "gallery" / "old_image_204.jpg"
        cross_id.write_bytes((self.root / "Various" / "Nadia" / "gallery" / "facebook_1_201.jpg").read_bytes())
        vectors[cross_id] = [0., .3, np.sqrt(.91)]
        old_version = self.root / "Prospects" / "Old" / "gallery" / "old_image_201.jpg"
        old_version.write_bytes((self.root / "Various" / "Nadia" / "gallery" / "facebook_1_201.jpg").read_bytes())
        vectors[old_version] = [0., .3, np.sqrt(.91)]
        unselected_arrival = self.root / "Various" / "gallery" / "various_image_900.jpg"
        unselected_arrival.parent.mkdir(parents=True)
        Image.new("RGB", (160, 240), (150, 100, 110)).save(unselected_arrival)
        arrival_before = unselected_arrival.read_bytes()
        originals_before = {path: path.read_bytes() for path in vectors}
        old_folder = self.root / "Prospects" / "Old"
        person_id = "person_" + "a" * 32
        catalog = self.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Old", "displayName": "Old",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        nadia_id = "person_" + "b" * 32
        catalog["people"][nadia_id] = {
            "id": nadia_id, "folder": "Potentials/Nadia", "displayName": "Nadia",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        for path in vectors:
            if old_folder in path.parents:
                catalog["photos"][metadata.photo_id_from_name(path.name)] = {
                    "contentSha256": metadata.content_sha256(path), "protected": False,
                    "membership": {"personId": person_id, "groupId": None, "status": "supported",
                                   "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64},
                }
                if path == old_version:
                    catalog["photos"][metadata.photo_id_from_name(path.name)].pop("membership")
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        initial_catalogue = (self.root / ".likeness-library.json").read_bytes()
        cfg = cw.load_cfg()
        api = self.stub_api([("Prospects", "Old", old_folder)])
        api.configuration = lambda: cfg
        api.cw.storage_root = lambda config, kind, root: cw.storage_root(config, kind, root=root)
        api.Cache = engine.Cache
        api.__file__ = str(ROOT / "tools" / "art" / "likeness.py")
        api.plan_reconciliation = reconciliation.plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        model = {"fixture": "model"}
        model_id = hashlib.sha256(json.dumps(model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        api.Embedder._model_identity = lambda _self, _cv2: (model, model_id)
        api.Embedder.model_id = model_id
        cache = self.root / "cache.json"
        cache.write_text(json.dumps({"stat": {}, "emb": {}, "centeringMean": [0., 0., 0.],
                                     "centeringDomain": "general"}), encoding="utf-8")
        cache_before = cache.read_bytes()

        def require_restored_fixture(profile):
            missing = [str(path) for path in vectors if not path.is_file()]
            self.assertFalse(missing, f"{profile}: fixture not restored; refusing subsequent profiles: {missing}")
            self.assertEqual({path: path.read_bytes() for path in vectors}, originals_before,
                             f"{profile}: fixture sources not restored; refusing subsequent profiles")
            self.assertEqual((self.root / ".likeness-library.json").read_bytes(), initial_catalogue,
                             f"{profile}: fixture catalogue not restored; refusing subsequent profiles")
            self.assertEqual(cache.read_bytes(), cache_before,
                             f"{profile}: fixture cache not restored; refusing subsequent profiles")

        model_folder = self.root / "fixture-models"
        model_folder.mkdir()
        for spec in image_preparation.models.MODELS.values():
            (model_folder / spec["file"]).write_bytes(b"fixture model")
        face_model = model_folder / "face.onnx"
        face_model.write_bytes(b"fixture detector")
        actual_prepare = normal_rebase._prepare_with_origin
        native_vectors = {}

        def prepare(*args, **kwargs):
            prepared, seal = actual_prepare(*args, **kwargs)
            for source, native in prepared[2].items():
                native_vectors[native] = vectors[self.root / pathlib.PurePosixPath(source)]
            return prepared, seal

        def infer(path):
            vector = vectors[path] if path in vectors else native_vectors[path]
            return {"v": vector, "faces": 1, "px": 1000, "f2": 0., "s": .9, "t": "fixture",
                    "box": [.3, .2, .4, .4], "alignmentEvidence": {
                        "state": "read-only-not-persisted", "sourceSha256": metadata.content_sha256(path),
                        "model": model, "modelId": model_id,
                    }}

        actual_viewers = normal_finish.viewers

        def verify_viewer_inputs(_api, _root, _cfg, _space, viewer_cache, _moves, _policy, *,
                                 profile, publication_evidence=None):
            for path in (self.root / "Prospects" / "Old" / "gallery" / "old_image_101.jpg",
                         self.root / "Prospects" / "Old" / "gallery" / "old_image_102.jpg"):
                measurement = viewer_cache.emb[viewer_cache.sha(path)]
                self.assertEqual(measurement["alignmentEvidence"]["sourceSha256"], metadata.content_sha256(path))
            photos = []
            for photo in _space.photos:
                rebuilt = likeness.Photo(photo.path, photo.group, photo.folder, photo.sha, viewer_cache.emb[photo.sha])
                rebuilt.name = photo.name
                photos.append(rebuilt)
            space = likeness.Space(photos, _space.st, mean=_space.mean)
            outputs = actual_viewers(
                likeness, _root, _cfg, space, viewer_cache, _moves, _policy, profile=profile,
                publication_evidence=publication_evidence,
            )
            self.assertTrue(all(pathlib.Path(path).is_file() for path in outputs))
            return outputs

        create_backup = library_backup.create_backup
        with mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", side_effect=verify_viewer_inputs), \
                mock.patch.object(image_preparation.preparation_geometry, "detect_faces",
                                  return_value=([[50., 40., 60., 70.]], "fixture")), \
                mock.patch.object(image_preparation.pipeline.subjects, "detect", return_value=None), \
                mock.patch.object(image_preparation.pipeline.fill, "fill", side_effect=lambda image, _mask: image), \
                mock.patch.object(image_preparation.models, "folder", return_value=model_folder), \
                mock.patch.object(image_preparation.preparation_geometry, "local_model", return_value=face_model), \
                mock.patch.object(image_preparation.cw, "load_cfg", return_value=cfg), \
                mock.patch.object(normal_rebase, "_prepare_with_origin", side_effect=prepare), \
                mock.patch.object(api.Embedder, "__call__", side_effect=infer, create=True), \
                mock.patch.object(art, "likeness", api, create=True), \
                mock.patch.object(api.cw, "load_cfg", return_value=cfg, create=True):
            worker = image_preparation.checkpoint_render_worker
            for profile in ("lean", "full"):
                with self.subTest(partial_profile=profile):
                    run_id = "partial-" + profile
                    args = ["--root", str(self.root), "--profile", profile, "--run-id", run_id]
                    completed = []

                    def interrupt_worker(*values, **keywords):
                        if values[3] == 1:
                            raise ValueError("fixture interruption during preparation")
                        completed.append(values[3])
                        return worker(*values, **keywords)

                    with mock.patch.object(image_preparation, "checkpoint_render_worker", side_effect=interrupt_worker), \
                            contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind", "--named-folder", "Nadia"],
                        ), 1)
                    self.assertEqual(completed, [0])
                    preview_path, _, _ = normal_named_import._paths(self.root, cfg, api, run_id)
                    prep_run = preview_path.parent / f"normal-rebase-named-intake-{run_id}-preview"
                    start = prep_run / "selected-binding.start.json"
                    before = start.read_bytes()
                    data = json.loads(before)
                    key = next(iter(data["implementations"]))
                    data["implementations"][key] = "0" * 64
                    start.write_text(json.dumps(data), encoding="utf-8")
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    start.write_bytes(before)
                    original_hash = metadata.content_sha256
                    helper = ROOT / "tools" / "art" / "intake_library" / "pipeline.py"

                    def changed_helper(path):
                        if pathlib.Path(path) == helper:
                            return "f" * 64
                        return original_hash(path)

                    with mock.patch.object(metadata, "content_sha256", side_effect=changed_helper), \
                            contextlib.redirect_stderr(io.StringIO()) as errors:
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    self.assertIn("start binding changed", errors.getvalue())
                    face_model.write_bytes(b"changed detector")
                    with contextlib.redirect_stderr(io.StringIO()) as errors:
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    self.assertIn("start binding changed", errors.getvalue())
                    face_model.write_bytes(b"fixture detector")
                    changed = self.root / "Various" / "Nadia" / "gallery" / "facebook_1_201.jpg"
                    changed_before = changed.read_bytes()
                    changed.write_bytes(changed_before + b"changed")
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    changed.write_bytes(changed_before)
                    resumed = []

                    def resumed_worker(*values, **keywords):
                        resumed.append(values[3])
                        return worker(*values, **keywords)

                    with mock.patch.object(image_preparation, "checkpoint_render_worker", side_effect=resumed_worker), \
                            contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 0, errors.getvalue())
                    self.assertTrue(resumed)
                    self.assertNotIn(0, resumed)
                    with mock.patch.object(
                        library_backup, "create_backup",
                        side_effect=lambda *values, **keywords: create_backup(
                            *values, stamp=run_id, **keywords,
                        ),
                    ), contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-apply", "--named-folder", "Nadia"],
                        ), 0)
                        self.assertEqual(normal_import.main(args + ["--named-recovery-check"]), 0)
                        self.assertEqual(normal_import.main(args + ["--named-recovery-recover-apply"]), 0)
                    self.assertEqual({path: path.read_bytes() for path in vectors}, originals_before)
                    self.assertEqual(cache.read_bytes(), cache_before)
                require_restored_fixture("partial-" + profile)

            for profile in ("lean", "full"):
                with self.subTest(profile=profile), mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="real-" + profile, **kwargs),
                ):
                    run_id = "real-" + profile
                    args = ["--root", str(self.root), "--profile", profile, "--run-id", run_id]
                    actual_preview = normal_named_import.preview

                    def interrupted(*values, **keywords):
                        if keywords.get("_measurements_only"):
                            raise ValueError("fixture interruption after preparation")
                        return actual_preview(*values, **keywords)

                    with mock.patch.object(normal_named_import, "preview", side_effect=interrupted), \
                            contextlib.redirect_stderr(io.StringIO()) as errors:
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind", "--named-folder", "Nadia"],
                        ), 1)
                    self.assertIn("fixture interruption after preparation", errors.getvalue())
                    preview_path, _, _ = normal_named_import._paths(self.root, cfg, api, run_id)
                    prep = (preview_path.parent
                            / f"normal-rebase-named-intake-{run_id}-preview"
                            / "preparation" / "inputs" / "_reports" / "preparation" / "selected")
                    manifest = prep / "manifest.json"
                    before = manifest.read_bytes()
                    manifest.write_bytes(before + b" ")
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    manifest.write_bytes(before)
                    _start, complete = normal_rebase._preparation_origin_paths(prep)
                    saved_seal = complete.with_name("fixture-origin.complete.json")
                    complete.rename(saved_seal)
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    saved_seal.rename(complete)
                    native_cache = preview_path.with_name(f"normal-named-intake-{run_id}-native-measurements.json")
                    native_cache.write_bytes(b"existing evidence")
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    self.assertEqual(native_cache.read_bytes(), b"existing evidence")
                    native_cache.unlink()
                    changed = self.root / "Various" / "Nadia" / "gallery" / "facebook_1_201.jpg"
                    changed_before = changed.read_bytes()
                    changed.write_bytes(changed_before + b"changed")
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    changed.write_bytes(changed_before)
                    other_profile = "full" if profile == "lean" else "lean"
                    wrong_profile = ["--root", str(self.root), "--profile", other_profile, "--run-id", run_id]
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            wrong_profile + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)

                    def changed_after_assessment(*values, **keywords):
                        result = actual_preview(*values, **keywords)
                        if "_native_paths" in keywords:
                            changed.write_bytes(changed_before + b"changed during assessment")
                        return result

                    with mock.patch.object(normal_named_import, "preview", side_effect=changed_after_assessment), \
                            contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 1)
                    changed.write_bytes(changed_before)
                    with contextlib.redirect_stdout(io.StringIO()) as output, mock.patch.object(
                        normal_rebase, "_prepare_with_origin", side_effect=AssertionError("unexpected preparation"),
                    ):
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-bind-resume", "--named-folder", "Nadia"],
                        ), 0)
                    bound_output = json.loads(output.getvalue())
                    report = bound_output["plan"]
                    assessment = next(
                        row for row in report["trustedSourceAssessment"] if row["photoId"] == "photo:image_203"
                    )
                    self.assertEqual((assessment["status"], assessment["destination"]), ("rival", "Prospects/Old"))
                    misplaced = next(row for row in report["proposedMoves"] if row["photoId"] == "photo:image_203")
                    self.assertTrue(misplaced["destination"].startswith("Prospects/Old/review/"))
                    self.assertFalse(misplaced["referenceEligible"])
                    ambiguous = next(
                        row for row in report["trustedSourceAssessment"] if row["photoId"] == "photo:image_205"
                    )
                    self.assertEqual(ambiguous["status"], "hold")
                    held = next(row for row in report["proposedMoves"] if row["photoId"] == "photo:image_205")
                    self.assertTrue(held["destination"].startswith("Various/review/"))
                    self.assertFalse(held["referenceEligible"])
                    bound = json.loads(pathlib.Path(bound_output["preview"]).read_text(encoding="utf-8"))
                    evidence_cache = pathlib.Path(bound["nativeEvidence"]["path"])
                    self.assertEqual(set(report["duplicateArchives"]), {
                        cross_id.relative_to(self.root).as_posix(), old_version.relative_to(self.root).as_posix(),
                    })
                    with contextlib.redirect_stdout(io.StringIO()) as output:
                        self.assertEqual(normal_import.main(
                            args + ["--named-recovery-apply", "--named-folder", "Nadia"],
                        ), 0)
                    receipt_path = pathlib.Path(json.loads(output.getvalue())["receipt"])
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(normal_import.main(args + ["--named-recovery-check"]), 0)
                    self.assertEqual(metadata.content_sha256(evidence_cache), bound["nativeEvidence"]["sha256"])
                    self.assertEqual(unselected_arrival.read_bytes(), arrival_before)
                    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
                    self.assertTrue(receipt["publishedNative"])
                    for path in (self.root / "Prospects" / "Old" / "gallery" / "old_image_101.jpg",
                                 self.root / "Prospects" / "Old" / "gallery" / "old_image_102.jpg"):
                        self.assertEqual(path.read_bytes(), originals_before[path])
                    self.assertTrue(receipt["finalComparisonAndFamily"]["unrelatedPeopleUnchanged"])
                    for move in report["proposedMoves"]:
                        self.assertEqual(metadata.content_sha256(self.root / pathlib.PurePosixPath(move["destination"])),
                                         report["nativeMeasurementHashes"][move["source"]])
                    for archive in report["duplicateArchives"].values():
                        self.assertEqual(metadata.content_sha256(self.root / pathlib.PurePosixPath(archive["destination"])),
                                         archive["sha256"])
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(normal_import.main(args + ["--named-recovery-recover-apply"]), 0)
                    self.assertEqual({path: path.read_bytes() for path in vectors}, originals_before)
                    self.assertEqual(cache.read_bytes(), cache_before)
                require_restored_fixture("real-" + profile)

            cross_id.unlink()
            old_version.unlink()
            unselected_arrival.unlink()
            catalog = metadata.load_catalog(self.root / ".likeness-library.json")
            for path in (cross_id, old_version):
                catalog["photos"].pop(metadata.photo_id_from_name(path.name))
            metadata.save_catalog(catalog, self.root / ".likeness-library.json")
            vectors[self.root / "Various" / "Nadia" / "gallery" / "facebook_1_201.jpg"] = [0., 0., 1.]
            vectors[self.root / "Various" / "Nadia" / "gallery" / "facebook_1_202.jpg"] = [0., .01, np.sqrt(.9999)]
            vectors[self.root / "Various" / "Nadia" / "gallery" / "facebook_1_205.jpg"] = [0., -1., 0.]
            for number, color in ((206, (125, 70, 90)), (207, (135, 80, 100))):
                path = self.root / "Various" / "Nadia" / "gallery" / f"facebook_1_{number}.jpg"
                Image.new("RGB", (160, 240), color).save(path)
                vectors[path] = [0., 0., 1.]
            rebase_originals = {path: path.read_bytes() for path in vectors if path.exists()}
            catalogue_before = (self.root / ".likeness-library.json").read_bytes()
            for profile in ("lean", "full"):
                with self.subTest(rebase_profile=profile), mock.patch.object(
                    library_backup, "create_backup",
                    side_effect=lambda *args, **kwargs: create_backup(*args, stamp="rebase-" + profile, **kwargs),
                ):
                    run_id = "rebase-" + profile
                    args = ["--root", str(self.root), "--profile", profile, "--run-id", run_id,
                            "--fresh-source-release", "--trusted-named-intake", "--sandbox-apply-draft"]
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                        self.assertEqual(normal_rebase.main(args), 0, errors.getvalue())
                        preview = normal_rebase._receipt_path(self.root, run_id, cfg, preview=True)
                        plan = json.loads(preview.read_text(encoding="utf-8"))["plan"]
                        self.assertFalse(plan["trustedSourceAssessmentPublicationBlocked"],
                                         str(plan["trustedSourceAssessment"]))
                        final = {row["photoId"]: row for row in plan["trustedSourceAssessment"]}
                        self.assertEqual((final["photo:image_203"]["status"], final["photo:image_203"]["destination"]),
                                         ("rival", "Prospects/Old"))
                        self.assertEqual(final["photo:image_205"]["status"], "hold", str(final["photo:image_205"]))
                        moves = {row["photoId"]: row for row in plan["moves"]}
                        self.assertTrue(moves["photo:image_203"]["destination"].startswith("Prospects/Old/review/"))
                        self.assertTrue(moves["photo:image_205"]["destination"].startswith("Various/review/"))
                        self.assertEqual(normal_rebase.main(args + ["--apply"]), 0, errors.getvalue())
                        for photo_id in ("photo:image_203", "photo:image_205"):
                            self.assertTrue((self.root / pathlib.PurePosixPath(moves[photo_id]["destination"])).is_file())
                        self.assertEqual(normal_rebase.main(
                            ["--root", str(self.root), "--profile", profile, "--run-id", run_id, "--check"]
                        ), 0, errors.getvalue())
                        viewer = self.root / "_reports" / "library" / "people_gallery.html"
                        viewer_before = viewer.read_bytes()
                        viewer.write_bytes(b"unexpected change")
                        self.assertEqual(normal_rebase.main(
                            ["--root", str(self.root), "--profile", profile, "--run-id", run_id, "--check"]
                        ), 1)
                        viewer.write_bytes(viewer_before)
                        recap = self.root / "_reports" / "library" / "rebase-recap" / "applied" / "index.html"
                        recap_before = recap.read_bytes()
                        self.assertEqual(normal_rebase.main(
                            ["--root", str(self.root), "--profile", profile, "--run-id", run_id, "--recover-apply"]
                        ), 0, errors.getvalue())
                        self.assertEqual(recap.read_bytes(), recap_before)
                    self.assertEqual({path: path.read_bytes() for path in rebase_originals}, rebase_originals)
                    self.assertEqual((self.root / ".likeness-library.json").read_bytes(), catalogue_before)

    def test_interrupted_viewer_check_excludes_recap_but_not_other_reports(self):
        from tools.art.likeness_library import normal_transaction

        report = self.photo("_reports/library/viewer.html", b"before")
        recap = self.photo("_reports/library/rebase-recap/applied/index.html", b"new recap")
        data = {
            "pendingFinalizer": ["_reports/library"],
            "reportExclusions": ["_reports/library/rebase-recap"],
        }
        before = {str(report): {"sha256": metadata.content_sha256(report)}}
        normal_transaction._unchanged_finalizer_reports(self.root, data, before)
        report.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "interrupted viewer finalization"):
            normal_transaction._unchanged_finalizer_reports(self.root, data, before)
        self.assertEqual(recap.read_bytes(), b"new recap")
        data["reportExclusions"] = ["_reports/other"]
        with self.assertRaisesRegex(ValueError, "invalid report exclusions"):
            normal_transaction._unchanged_finalizer_reports(self.root, data, before)

    def source_rows(self, cfg=None):
        cfg = cfg or {}
        folders = []
        for group in sorted(path for path in self.root.iterdir() if path.is_dir()):
            if group.name == "Various":
                folders.append(("Various", "Various", group))
                continue
            for owner in sorted(path for path in group.iterdir() if path.is_dir()):
                folders.append((group.name, owner.name, owner))
        api = self.stub_api(folders)
        return normal_rebase._hash_sources(self.root, cfg, api)[0]

    def empty_catalog(self):
        return {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []}

    def test_manual_waiting_review_is_not_archived_as_cross_id_duplicate(self):
        waiting = self.photo("Various/review/various_image_401.jpg", b"identical")
        self.photo("Various/gallery/various_image_402.jpg", b"identical")
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_401"] = {
            "contentSha256": metadata.content_sha256(waiting), "protected": False,
            "membership": {
                "personId": None, "groupId": None, "status": "tentative", "coreUse": False,
                "reason": "waiting", "referenceVersion": "a" * 64, "manualIntakeOnly": True,
            },
        }
        rows = self.source_rows()
        _active, held, _aliases, _updates, _workflow_ids = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        item = next(row for row in held if row["source"] == "Various/review/various_image_401.jpg")
        self.assertEqual(item["sourceStatus"], "same-content-nonvoting")
        self.assertNotIn(item["source"], normal_rebase._duplicate_archives(self.root, rows, "fixture"))

    def test_manual_waiting_review_same_id_collision_requires_resolution(self):
        waiting = self.photo("Various/review/various_image_401.jpg", b"original")
        self.photo("Various/gallery/other_image_401.jpg", b"changed")
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_401"] = {
            "contentSha256": metadata.content_sha256(waiting), "protected": False,
            "membership": {
                "personId": None, "groupId": None, "status": "tentative", "coreUse": False,
                "reason": "waiting", "referenceVersion": "a" * 64, "manualIntakeOnly": True,
            },
        }
        rows = self.source_rows()
        _active, held, _aliases, _updates, _workflow_ids = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        self.assertEqual(len(held), 2)
        self.assertTrue(all(row["versionConflict"] for row in held))
        self.assertEqual(normal_rebase._duplicate_archives(self.root, rows, "fixture"), {})

    def retain_original(self, keeper, data):
        from tools.art.likeness_library import retained_preparation

        relative = keeper.relative_to(self.root).as_posix()
        photo_id = metadata.photo_id_from_name(keeper.name)
        original = self.photo(f"recipe/{photo_id.removeprefix('photo:')}/original.jpg", data)
        native = original.with_name("native.jpg")
        native.write_bytes(keeper.read_bytes())
        detail = original.with_name("detail.html")
        detail.write_bytes(b"<html><body></body></html>")
        thumbnail = original.with_name("thumbnail.jpg")
        thumbnail.write_bytes(b"thumbnail")
        retained_preparation.stage_photo(
            self.root, relative, original.parent, {
                "source": relative, "photoId": photo_id,
                "sourceSha256": metadata.content_sha256(original), "retained": original.name,
                "detail": detail.name, "detailSha256": metadata.content_sha256(detail),
                "sourceScope": {"matchingDomain": "general"},
                "processing": {"final": "composition"},
                "variants": {"composition": {
                    "path": native.name, "sha256": metadata.content_sha256(native),
                    "thumbnail": thumbnail.name, "thumbnailSha256": metadata.content_sha256(thumbnail),
                }},
            }, recipe={"id": "test"}, storage_mode="lean",
        )
        return retained_preparation.verify_link(self.root, keeper, photo_id)

    def test_retained_duplicate_sources_in_direct_script_context(self):
        script = runpy.run_path(str(ROOT / "tools" / "art" / "likeness_library" / "normal_rebase.py"))
        self.assertEqual(script["_retained_duplicate_sources"](self.root, {}), {})

    def test_red_hold_lean_stages_verified_retained_lineage(self):
        from tools.art.likeness_library import derivatives, normal_transaction, retained_preparation
        from tools.art.likeness_library.policy import load_policy

        payload = io.BytesIO()
        Image.new("RGB", (800, 1100), (20, 40, 60)).save(payload, format="JPEG")
        source = self.photo("Sisters/Owner/gallery/owner_image_901.jpg", payload.getvalue())
        self.retain_original(source, b"preserved raw source")
        box = [.35, .2, .25, .25]
        _, diagnostics = derivatives.maintain(source, box, 200, apply=True, faces=1)
        self.assertFalse([row for row in diagnostics if not row.startswith("INFO:")])
        old_products = {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for kind in ("padded", "head", "chest")
            for path, _ in [derivatives.verified(source, kind, box)]
        }
        old_manifest = derivatives.manifest_path(source.parent.parent).read_bytes()
        photo_id = "photo:image_901"
        checksum = metadata.content_sha256(source)
        person_id = "person_" + "a" * 32
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {person_id: {
                "id": person_id, "displayName": "Owner", "folder": "Sisters/Owner",
                "folderHistory": [], "identityAnchors": [photo_id],
            }},
            "photos": {photo_id: {"contentSha256": checksum, "protected": True}},
        }
        catalog_path = self.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalog_path)
        before_catalog = catalog_path.read_bytes()
        move = {
            "photoId": photo_id, "source": source.relative_to(self.root).as_posix(),
            "destination": "Various/review/owner_image_901.jpg", "sha256": checksum, "reason": "red hold",
        }
        snapshot = [{
            "photoId": photo_id, "owner": "Sisters/Owner", "bucket": "gallery",
            "currentPath": move["source"], "nativeSha256": checksum, "score": .1,
        }]
        photo = SimpleNamespace(name=source.name, box=box, px=200, faces=1)
        stage = self.root / "_reports" / "runs" / "red-fixture" / "publication"
        published, updated, removed = normal_products.stage(
            self.root, stage, [move], None, profile="lean", photos=[photo], cfg={},
            catalog=catalog, policy=load_policy(), red_snapshot_candidates=snapshot,
        )
        self.assertEqual(published[0]["sha256"], checksum)
        self.assertEqual(updated["people"][person_id]["identityAnchors"], [])
        self.assertEqual(set(removed), set(old_products))
        self.assertIsNotNone(retained_preparation.verify_link(stage, move["destination"], photo_id))
        journal = self.root / "_reports" / "runs" / "red-fixture" / "journal.json"
        normal_transaction.publish(
            self.root, stage, [move["source"], *removed], journal=journal, bindings={}, profile="lean",
            run_id="red-fixture", expected_sources={
                move["source"]: checksum, ".likeness-library.json": hashlib.sha256(before_catalog).hexdigest(),
                **removed,
            }, exclusive_targets=[move["destination"]],
        )
        normal_transaction.verify(self.root, journal)
        self.assertIsNotNone(retained_preparation.verify_link(self.root, move["destination"], photo_id))
        derivatives.verified(self.root / move["destination"], "padded", box)
        for kind in ("head", "chest"):  # a red hold lands in Review: its head/chest are made on acceptance
            self.assertEqual(published[0]["framing"][kind], "unavailable: " + derivatives.REVIEW_REASON)
            with self.assertRaisesRegex(ValueError, "Missing maintained"):
                derivatives.verified(self.root / move["destination"], kind, box)
        self.assertTrue(all(not (self.root / relative).exists() for relative in old_products))
        normal_transaction.recover(self.root, journal, apply=True)
        self.assertEqual(source.read_bytes(), payload.getvalue())
        self.assertEqual(catalog_path.read_bytes(), before_catalog)
        self.assertIsNotNone(retained_preparation.verify_link(self.root, move["source"], photo_id))
        self.assertEqual(derivatives.manifest_path(source.parent.parent).read_bytes(), old_manifest)
        for relative, content in old_products.items():
            self.assertEqual((self.root / relative).read_bytes(), content)
        self.assertFalse((self.root / move["destination"]).exists())

    def test_red_routed_lean_preserves_lineage_and_destination_derivatives(self):
        from tools.art.likeness_library import derivatives, retained_preparation
        from tools.art.likeness_library.policy import load_policy

        payload = io.BytesIO()
        Image.new("RGB", (800, 1100), (20, 40, 60)).save(payload, format="JPEG")
        source = self.photo("Sisters/Owner/gallery/owner_image_901.jpg", payload.getvalue())
        existing = self.photo("Angels/Target/gallery/target_image_902.jpg", payload.getvalue())
        self.retain_original(source, b"preserved raw source")
        box = [.35, .2, .25, .25]
        for path in (source, existing):
            _, diagnostics = derivatives.maintain(path, box, 200, apply=True, faces=1)
            self.assertFalse([row for row in diagnostics if not row.startswith("INFO:")])
        target_entries = derivatives.load(existing.parent.parent)["entries"]
        owner_id, target_id = "person_" + "a" * 32, "person_" + "b" * 32
        photo_id = "photo:image_901"
        checksum = metadata.content_sha256(source)
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {
                owner_id: {"id": owner_id, "displayName": "Owner", "folder": "Sisters/Owner",
                           "folderHistory": [], "identityAnchors": [photo_id]},
                target_id: {"id": target_id, "displayName": "Target", "folder": "Angels/Target",
                            "folderHistory": [], "identityAnchors": []},
            },
            "photos": {photo_id: {"contentSha256": checksum, "protected": True}},
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        move = {"photoId": photo_id, "source": source.relative_to(self.root).as_posix(),
                "destination": "Angels/Target/gallery/owner_image_901.jpg", "sha256": checksum,
                "reason": "qualified"}
        snapshot = [{"photoId": photo_id, "owner": "Sisters/Owner", "bucket": "gallery",
                     "currentPath": move["source"], "nativeSha256": checksum, "score": .1}]
        plan = {"assignments": [{"photoId": photo_id, "sourceFolder": "Sisters/Owner",
                                 "sourceBucket": "Gallery", "destination": "Angels/Target",
                                 "reason": "qualified", "referenceEligible": True}],
                "held": [], "referenceVersion": "5" * 64, "planningOnly": True,
                "candidateCount": 1, "retiredReferenceIds": [photo_id],
                "retiredReferenceSHA256": [checksum]}
        stage = self.root / "_reports" / "runs" / "red-routed" / "publication"
        _, updated, removed = normal_products.stage(
            self.root, stage, [move], None, profile="lean",
            photos=[SimpleNamespace(name=source.name, box=box, px=200, faces=1)], cfg={},
            catalog=catalog, policy=load_policy(), red_snapshot_candidates=snapshot, red_routing_plan=plan,
        )
        self.assertIsNotNone(retained_preparation.verify_link(stage, move["destination"], photo_id))
        for kind in ("padded", "head", "chest"):
            derivatives.verified(stage / move["destination"], kind, box)
        staged_entries = derivatives.load(stage / "Angels" / "Target")["entries"]
        for key, entry in target_entries.items():
            self.assertEqual(staged_entries[key], entry)
        self.assertEqual(updated["photos"][photo_id]["membership"]["personId"], target_id)
        self.assertTrue(removed)
        self.assertEqual(source.read_bytes(), payload.getvalue())
        self.assertEqual(derivatives.load(existing.parent.parent)["entries"], target_entries)

    def test_retained_original_duplicate_respects_distinct_ids_and_provenance(self):
        keeper = self.photo("Angels/Ava/review/ava_image_901.jpg", b"prepared")
        proof = self.retain_original(keeper, b"raw")
        alias = self.photo("Various/gallery/image_902.jpg", b"raw")
        other_copy = self.photo("Various/gallery/image_903.jpg", b"raw")
        edit = self.photo("Various/gallery/image_904.jpg", b"hand edit")
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_901"] = {
            "contentSha256": metadata.content_sha256(keeper), "protected": True,
        }

        def archives():
            rows = self.source_rows()
            normal_rebase._classify_sources(self.root, rows, {}, catalog, None, archive_collisions=True)
            return {self.root / path: entry for path, entry in normal_rebase._duplicate_archives(
                self.root, rows, "f",
            ).items() if entry.get("retainedOriginalProof")}

        selected = archives()
        self.assertEqual(set(selected), {alias, other_copy})
        self.assertEqual(selected[alias]["retainedOriginalProof"]["path"], proof["original"])
        self.assertIn(proof["manifest"], normal_rebase._retained_duplicate_sources(self.root, selected))
        script = runpy.run_path(str(ROOT / "tools" / "art" / "likeness_library" / "normal_rebase.py"))
        self.assertIn(proof["manifest"], script["_retained_duplicate_sources"](self.root, selected))
        self.assertTrue(edit.is_file())
        catalog["actions"].append({"actor": "user", "photoIds": ["photo:image_902"]})
        self.assertEqual(set(archives()), {other_copy})
        catalog["actions"].clear()
        conflicting_keeper = self.photo("Sisters/Other/gallery/other_image_905.jpg", b"other prepared")
        self.retain_original(conflicting_keeper, b"raw")
        self.assertEqual(archives(), {})
        conflicting_keeper.unlink()
        (self.root / proof["original"]).write_bytes(b"corrupted retained original")
        self.assertEqual(archives(), {})
        with self.assertRaisesRegex(ValueError, "retained original changed"):
            normal_rebase._retained_duplicate_sources(self.root, selected)

    def test_inventory_bounds_retained_manifest_reads_and_seals_content(self):
        from tools.art.likeness_library import retained_preparation

        folder = self.root / "Models" / "Fragment"
        for index in range(3):
            self.photo(f"Models/Fragment/gallery/fragment_image_{123 + index}.jpg", b"source")
        manifests = {
            self.photo(
                f"_processing/Models/Fragment/{index:032x}/manifest.json",
                json.dumps({
                    "formatVersion": retained_preparation.FULL_VERSION,
                    "current": f"Models/Fragment/gallery/other_image_{900 + index}.jpg",
                }).encode(),
            )
            for index in range(3)
        }
        api = self.stub_api([("Models", "Fragment", folder)])
        opened = []
        original_open = pathlib.Path.open

        def open_file(path, *args, **kwargs):
            if path in manifests:
                opened.append(path)
            return original_open(path, *args, **kwargs)

        class InventoryComplete(Exception):
            pass

        with mock.patch.object(pathlib.Path, "open", autospec=True, side_effect=open_file), \
                mock.patch.object(normal_rebase, "_classify_sources", side_effect=InventoryComplete):
            with self.assertRaises(InventoryComplete):
                normal_rebase._plan(self.root, "lean", "inventory-read-proof", api=api)
        self.assertEqual(set(opened), manifests)
        self.assertLessEqual(len(opened), 2 * len(manifests))
        self.assertTrue(all(opened.count(path) == 2 for path in manifests))

    def test_fragment_preview_uses_only_frozen_members_and_content_bound_rejections(self):
        from tools.art.likeness_library.policy import load_policy

        photos = [
            SimpleNamespace(
                key="Models/Fragment", name=f"model_image_{index}.jpg",
                sha=f"measured-{index}", vec=np.array([1., 0.]),
                path=self.photo(f"Models/Fragment/gallery/model_image_{index}.jpg", f"bytes-{index}".encode()),
                faces=1, f2=0., usable=lambda _minimum: True,
            )
            for index in (123, 124)
        ]
        space = SimpleNamespace(photos=photos, st={"minFace": 60, "multiFace": .3})
        cores = {"Models/Fragment": {"corePhotoIds": ["photo:image_123"]}}
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_123"] = {
            "contentSha256": "old-bytes", "rejectedPersonIds": ["rejected-person"],
        }
        expected = {"activation": "diagnostic-only", "candidateLinks": []}
        with mock.patch.object(
            normal_rebase.reconciliation, "fragment_proposals", return_value=expected,
        ) as proposals:
            result = normal_rebase._fragment_evidence(
                space, cores, catalog, load_policy(), {"locked-reference"},
            )
        self.assertEqual(result, expected)
        members = proposals.call_args.args[1]["Models/Fragment"]
        self.assertEqual([row["photoId"] for row in members], ["photo:image_123"])
        self.assertTrue(members[0]["rejectionMetadataStale"])
        self.assertEqual(members[0]["sha256"], metadata.content_sha256(photos[0].path))
        self.assertEqual(proposals.call_args.kwargs["blocked_ids"], {"locked-reference"})

    def test_launcher_empty_preview_records_fragment_evidence_without_library_mutation(self):
        catalog = self.root / ".likeness-library.json"
        catalog.write_text(json.dumps(self.empty_catalog()), encoding="utf-8")
        before = catalog.read_bytes()
        receipt = self.root / "_reports" / "runs" / "normal-rebase-fragment-fixture-preview.json"
        cache = self.root / "fixture-cache.json"
        result = subprocess.run(
            [os.environ["COMSPEC"], "/d", "/c", str(ROOT / "bin" / "normal-rebase.cmd"),
             "--root", str(self.root), "--cache", str(cache), "--profile", "fast",
             "--run-id", "fragment-fixture", "--receipt", str(receipt), "--dry-run"],
            cwd=ROOT, capture_output=True, text=True, timeout=60, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        plan = json.loads(receipt.read_text(encoding="utf-8"))["plan"]
        self.assertEqual(plan["fragmentQualification"]["activation"], "diagnostic-only")
        self.assertEqual(plan["fragmentQualification"]["comparisons"], [])
        self.assertEqual(
            plan["bindings"]["sharedImplementation"]["protection.py"],
            metadata.content_sha256(pathlib.Path(normal_rebase.reconciliation.protection.__file__)),
        )
        self.assertEqual(plan["moves"], [])
        self.assertEqual(catalog.read_bytes(), before)
        self.assertFalse(cache.exists())

    def test_cast_receiving_lock_mismatch_refuses_before_measuring_or_reading_sources(self):
        api = SimpleNamespace(configuration=lambda: {})
        with self.assertRaisesRegex(ValueError, "cast receiving lock differs"):
            normal_rebase._plan(
                self.root, "fast", "locked-fixture", api=api,
                reuse_plan={"lockCastAdmission": True}, lock_cast_admission=False,
            )

    def test_released_cohort_uses_independent_former_core_and_nonvoting_score(self):
        from tools.art.likeness_library.reconciliation import plan_reconciliation

        paths = [
            self.photo("Prospects/Owner/gallery/owner_image_101.jpg", b"reference 1"),
            self.photo("Prospects/Owner/gallery/owner_image_102.jpg", b"reference 2"),
            self.photo("Prospects/Owner/gallery/owner_image_103.jpg", b"released"),
            self.photo("Prospects/Owner/gallery/owner_image_104.jpg", b"duplicate content"),
            self.photo("Various/review/various_image_105.jpg", b"duplicate content"),
        ]
        folders = [
            ("Prospects", "Owner", self.root / "Prospects" / "Owner"),
            ("Various", "Various", self.root / "Various"),
        ]
        api = self.stub_api(folders)
        original_space = api.Space

        class FixtureSpace(original_space):
            def __init__(self, photos, settings, mean=None):
                super().__init__(photos, settings, mean=np.zeros(2))

        api.Space = FixtureSpace
        api.plan_reconciliation = plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        catalog = self.empty_catalog()
        duplicate_id = metadata.photo_id_from_name(paths[4].name)
        catalog["photos"][duplicate_id] = {
            "contentSha256": metadata.content_sha256(paths[4]), "protected": False,
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        bindings = [
            {"photoId": metadata.photo_id_from_name(path.name),
             "currentPath": path.relative_to(self.root).as_posix(),
             "sha256": metadata.content_sha256(path)}
            for path in (paths[2], paths[4])
        ]
        observed = []

        def frozen(space, _catalog, **_kwargs):
            observed.append([photo.path for photo in space.photos])
            refs = [photo for photo in space.photos if photo.key == "Prospects/Owner"]
            return {"Prospects/Owner": {
                "vector": np.array([1., 0.]), "side": "Prospects",
                "category": "Prospects", "personIds": [], "identityProtected": False,
                "mode": "fixture",
                "corePhotoIds": [metadata.photo_id_from_name(photo.name) for photo in refs],
                "photoScores": {photo.name: 1. for photo in refs},
            }}, set(), []

        with mock.patch.object(normal_rebase, "_infer", side_effect=lambda _api, _cache, _embed, path, **_kw: (
                metadata.content_sha256(path),
                {"v": [1., 0.], "faces": 1, "px": 1000, "t": "fixture"},
        )), mock.patch.object(normal_rebase.reconciliation, "frozen_identity_cores", side_effect=frozen), \
                mock.patch.object(normal_rebase, "_fragment_evidence", return_value={}), \
                mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}), \
                mock.patch.object(normal_rebase.normal_finish, "check_batch",
                                  side_effect=lambda _api, _space, _catalog, _policy, moves, **_kw: (
                                      list(moves), {"passCount": 1, "frozenRivals": {}, "corrections": []},
                                  )), \
                mock.patch.object(normal_rebase.maintenance, "_validate_permissions") as permissions:
            report, _stage_photos, publication_space, *_ = normal_rebase._plan(
                self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
            )
            applied, *_ = normal_rebase._plan(
                self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                for_apply=True, reuse_plan=report,
            )
            changed = copy.deepcopy(report)
            changed["releasedPlanFingerprint"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "differ from preview"):
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                    for_apply=True, reuse_plan=changed,
                )
            with self.assertRaisesRegex(ValueError, "bindings differ"):
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api,
                    released_bindings=bindings[:1], for_apply=True, reuse_plan=report,
                )
            stale = copy.deepcopy(bindings)
            stale[0]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "stale or ambiguous"):
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=stale,
                )
            with self.assertRaisesRegex(ValueError, "requires its bound preview"):
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api,
                    released_bindings=bindings, for_apply=True,
                )
            with mock.patch.object(
                normal_rebase, "_prepare_with_origin", side_effect=ValueError("captured preparation inputs"),
            ) as prepare:
                with self.assertRaisesRegex(ValueError, "captured preparation inputs"):
                    normal_rebase._plan(
                        self.root, "lean", "release-fixture", api=api, released_bindings=bindings,
                    )
                self.assertEqual(set(prepare.call_args.args[4]), set(paths[:4]))
            with mock.patch.object(normal_rebase, "_decision_ids", return_value={bindings[0]["photoId"]}):
                overridden, *_ = normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                )
            overridden_evidence = next(
                row for row in overridden["releasedDecisionEvidence"] if row["photoId"] == bindings[0]["photoId"]
            )
            # IU7: a workflow selection no longer protects or overrides; the photo routes normally.
            self.assertFalse(overridden_evidence["workflowSelected"])
            self.assertEqual(overridden_evidence["decision"]["destination"], "Prospects/Owner")
            real_two_round = normal_rebase.normal_admission.two_round_plan

            def with_cluster(*args, **kwargs):
                result = real_two_round(*args, **kwargs)
                result["clusters"].append({"destination": "Prospects/New"})
                return result

            with mock.patch.object(normal_rebase.normal_admission, "two_round_plan", side_effect=with_cluster):
                unrelated, *_ = normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                )
                self.assertEqual(len(unrelated["clusters"]), 1)

            reconsidered, *_ = normal_rebase._plan(
                self.root, "fast", "release-fixture", api=api,
                released_bindings=bindings, reconsider_holds=True,
            )
            # The released identical copy is archived before scoring, so it never
            # becomes a prior explicit Review placement or a non-voting candidate.
            self.assertEqual(reconsidered["priorExplicitReviewPlacements"], [])
            self.assertNotIn("reconsideredNonVotingEvidence", reconsidered)
            with self.assertRaisesRegex(ValueError, "hold reassessment differs"):
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                    for_apply=True, reuse_plan=reconsidered,
                )
            ordinary_review = self.photo("Various/review/various_image_106.jpg", b"ordinary review")
            ordinary_id = metadata.photo_id_from_name(ordinary_review.name)
            ordinary_path = ordinary_review.relative_to(self.root).as_posix()
            with mock.patch.object(
                normal_rebase, "_explicit_review_placements",
                side_effect=lambda _catalog, **kwargs: (
                    set() if kwargs.get("action_types") else {(ordinary_id, ordinary_path)}
                ),
            ), mock.patch.object(
                normal_rebase.normal_admission, "two_round_plan", wraps=real_two_round,
            ) as planner:
                default, *_ = normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                )
                default_candidate = next(
                    row for row in planner.call_args.args[1] if row["photoId"] == ordinary_id
                )
                self.assertTrue(default_candidate["explicitReviewPlacement"])
                self.assertFalse(default_candidate["regroupReview"])
                reconsidered, *_ = normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api,
                    released_bindings=bindings, reconsider_holds=True,
                )
                candidate = next(row for row in planner.call_args.args[1] if row["photoId"] == ordinary_id)
                self.assertFalse(candidate["explicitReviewPlacement"])
                self.assertTrue(candidate["regroupReview"])
                self.assertTrue(candidate["priorExplicitReviewPlacement"])
                self.assertEqual(default["priorExplicitReviewPlacements"], reconsidered["priorExplicitReviewPlacements"])
            with mock.patch.object(
                normal_rebase, "_explicit_review_placements", return_value={(ordinary_id, ordinary_path)},
            ), mock.patch.object(
                normal_rebase.normal_admission, "two_round_plan", wraps=real_two_round,
            ) as planner:
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api,
                    released_bindings=bindings, reconsider_holds=True,
                )
                accepted = next(row for row in planner.call_args.args[1] if row["photoId"] == ordinary_id)
                self.assertTrue(accepted["explicitReviewPlacement"])
                self.assertFalse(accepted["regroupReview"])
            ordinary_duplicate = self.photo(
                "Various/review/various_image_107.jpg", b"duplicate content",
            )
            ordinary_duplicate_id = metadata.photo_id_from_name(ordinary_duplicate.name)
            catalog["photos"][ordinary_duplicate_id] = {
                "contentSha256": metadata.content_sha256(ordinary_duplicate), "protected": False,
            }
            metadata.save_catalog(catalog, self.root / ".likeness-library.json")
            reconsidered, *_ = normal_rebase._plan(
                self.root, "fast", "release-fixture", api=api,
                released_bindings=bindings, reconsider_holds=True,
            )
            # Every identical copy is archived, including an unreleased Review copy.
            ordinary_relative = ordinary_duplicate.relative_to(self.root).as_posix()
            self.assertEqual(
                reconsidered["duplicateArchives"][ordinary_relative]["photoId"], ordinary_duplicate_id,
            )
            self.assertNotIn(ordinary_duplicate_id, {row["photoId"] for row in reconsidered["moves"]})
            self.assertNotIn(
                ordinary_duplicate_id,
                {photo_id for ids in reconsidered["referenceSnapshots"]["2"]["photoIds"].values()
                 for photo_id in ids},
            )
            replay, *_ = normal_rebase._plan(
                self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                reconsider_holds=True, for_apply=True, reuse_plan=reconsidered,
            )
            self.assertEqual(replay["reconsiderHoldsFingerprint"], reconsidered["reconsiderHoldsFingerprint"])
            changed = copy.deepcopy(reconsidered)
            changed["reconsiderHoldsFingerprint"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "hold reassessment decisions differ"):
                normal_rebase._plan(
                    self.root, "fast", "release-fixture", api=api, released_bindings=bindings,
                    reconsider_holds=True, for_apply=True, reuse_plan=changed,
                )
        # The archived released copy's keeper (paths[3]) is an ordinary single vote.
        self.assertTrue(all(set(items) == {*paths[:2], paths[3]} for items in observed))
        decisions = {row["photoId"]: row for row in report["releasedDecisionEvidence"]}
        voting = decisions[bindings[0]["photoId"]]
        duplicate = decisions[duplicate_id]
        self.assertEqual(voting["decision"]["destination"], "Prospects/Owner")
        self.assertEqual(voting["decision"]["sourceBucket"], "Pool")
        self.assertEqual(voting["actualSourceFolder"], "Prospects/Owner")
        # Item (a): the released identical copy is archived; its keeper stays with matching.
        archive = report["duplicateArchives"][bindings[1]["currentPath"]]
        self.assertEqual(duplicate["role"], "archived-duplicate")
        self.assertEqual(duplicate["decision"]["duplicateArchive"], archive["destination"])
        self.assertEqual(archive["selectedSource"], paths[3].relative_to(self.root).as_posix())
        self.assertFalse(duplicate["decision"]["referenceEligible"])
        self.assertNotIn("releasedNonVotingEvidence", report)
        self.assertNotIn(duplicate_id, {row["photoId"] for row in report["sourceHolds"]})
        self.assertEqual(report["candidateCount"], 4)
        self.assertEqual(report["releasedPlanFingerprint"], applied["releasedPlanFingerprint"])
        self.assertEqual(
            sum(metadata.photo_id_from_name(photo.name) == duplicate_id for photo in publication_space.photos), 0,
        )
        moves = {row["photoId"]: row for row in report["moves"]}
        self.assertNotIn(duplicate_id, moves)
        self.assertEqual(moves[bindings[0]["photoId"]]["source"], bindings[0]["currentPath"])
        self.assertEqual(moves[bindings[0]["photoId"]]["destination"], bindings[0]["currentPath"])
        self.assertTrue(moves[bindings[0]["photoId"]]["membershipOnly"])
        self.assertEqual(moves[bindings[0]["photoId"]]["releasedPhotoId"], bindings[0]["photoId"])
        self.assertTrue(moves[bindings[0]["photoId"]]["normalAdmission"])
        self.assertEqual(permissions.call_args.kwargs["released_bindings"], bindings)
        self.assertTrue(all(path.exists() for path in paths))

    def test_released_identical_copy_is_archived_and_pair_waits_individually(self):
        from tools.art.likeness_library.reconciliation import plan_reconciliation

        canonical = self.photo("Various/gallery/various_image_201.jpg", b"duplicate content")
        independent = self.photo("Various/gallery/various_image_202.jpg", b"independent content")
        duplicate = self.photo("Various/review/various_image_203.jpg", b"duplicate content")
        api = self.stub_api([("Various", "Various", self.root / "Various")])
        base_space = api.Space

        class FixtureSpace(base_space):
            def __init__(self, photos, settings, mean=None):
                super().__init__(photos, settings, mean=np.zeros(2))

        api.Space = FixtureSpace
        api.plan_reconciliation = plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        duplicate_id = metadata.photo_id_from_name(duplicate.name)
        canonical_id = metadata.photo_id_from_name(canonical.name)
        independent_id = metadata.photo_id_from_name(independent.name)
        catalog = self.empty_catalog()
        catalog["photos"][duplicate_id] = {
            "contentSha256": metadata.content_sha256(duplicate), "protected": False,
        }
        metadata.save_catalog(catalog, self.root / ".likeness-library.json")
        bindings = [{
            "photoId": duplicate_id, "currentPath": duplicate.relative_to(self.root).as_posix(),
            "sha256": metadata.content_sha256(duplicate),
        }]
        with mock.patch.object(normal_rebase, "_infer", side_effect=lambda _api, _cache, _embed, path, **_kw: (
                metadata.content_sha256(path), {"v": [1., 0.], "faces": 1, "px": 1000, "t": "fixture"},
        )), mock.patch.object(normal_rebase, "_fragment_evidence", return_value={}), \
                mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}), \
                mock.patch.object(normal_rebase.maintenance, "_validate_permissions"):
            report, _stage, space, _catalog, _cfg, policy, *_ = normal_rebase._plan(
                self.root, "fast", "cluster-fixture", api=api, released_bindings=bindings,
            )
            applied, *_ = normal_rebase._plan(
                self.root, "fast", "cluster-fixture", api=api, released_bindings=bindings,
                for_apply=True, reuse_plan=report,
            )
        self.assertEqual(report["clusters"], [])
        self.assertEqual(applied["releasedPlanFingerprint"], report["releasedPlanFingerprint"])
        held = {row["photoId"]: row for row in report["held"]}
        for photo_id in (canonical_id, independent_id):
            self.assertEqual(held[photo_id]["reviewDestination"], "Various/review")
            self.assertFalse(held[photo_id]["referenceEligible"])
        # Item (a): a released byte-identical copy is archived like any duplicate;
        # only its keeper is placed by matching, and it is never scored separately.
        duplicate_relative = duplicate.relative_to(self.root).as_posix()
        archive = report["duplicateArchives"][duplicate_relative]
        self.assertEqual(archive["selectedPhotoId"], canonical_id)
        self.assertTrue(archive["destination"].startswith("_duplicates/cluster-fixture/"))
        self.assertNotIn("releasedNonVotingEvidence", report)
        evidence = next(row for row in report["releasedDecisionEvidence"] if row["photoId"] == duplicate_id)
        self.assertEqual(evidence["role"], "archived-duplicate")
        self.assertEqual(evidence["decision"]["duplicateArchive"], archive["destination"])
        self.assertEqual(evidence["decision"]["keeperPhotoId"], canonical_id)
        self.assertFalse(evidence["decision"]["referenceEligible"])
        self.assertNotIn(duplicate_id, {row["photoId"] for row in report["moves"]})
        self.assertEqual(
            sum(metadata.photo_id_from_name(photo.name) == duplicate_id for photo in space.photos), 0,
        )
        keeper_move = next(row for row in report["moves"] if row["photoId"] == canonical_id)
        self.assertTrue(keeper_move["destination"].startswith("Various/review/"))
        self.assertTrue(all(path.exists() for path in (canonical, independent, duplicate)))

    def test_selected_policy_reassesses_lower_core_and_retained_members_without_publishing(self):
        from tools.art.likeness_library.reconciliation import plan_reconciliation

        axes = np.eye(4)
        paths = [
            self.photo("Sisters/Drakness/gallery/drakness_image_201.jpg", b"first reference"),
            self.photo("Sisters/Drakness/gallery/drakness_image_202.jpg", b"second reference"),
            self.photo("Models/Fragment/gallery/fragment_image_203.jpg", b"existing member"),
            self.photo("Various/gallery/various_image_204.jpg", b"new arrival"),
        ]
        vectors = [.8 * axes[0] + .6 * axes[3], .8 * axes[0] - .6 * axes[3], axes[0], -axes[0]]
        folders = [
            ("Sisters", "Drakness", self.root / "Sisters" / "Drakness"),
            ("Models", "Fragment", self.root / "Models" / "Fragment"),
            ("Various", "Various", self.root / "Various"),
        ]
        api = self.stub_api(folders)
        api.plan_reconciliation = plan_reconciliation
        api.__file__ = str(ROOT / "tools" / "art" / "likeness.py")
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        metadata.save_catalog(self.empty_catalog(), self.root / ".likeness-library.json")
        source_rows, _folders, prefixes = normal_rebase._hash_sources(self.root, {}, api)
        next(row for row in source_rows if row["source"] == paths[2].relative_to(self.root).as_posix())["retainedManifest"] = "verified-fixture"
        cores = {
            folder: {
                "vector": axes[0], "side": "Prospects", "category": folder.split("/")[0],
                "personIds": [], "identityProtected": folder.startswith("Sisters/"),
                "mode": "fixture", "corePhotoIds": [metadata.photo_id_from_name(path.name) for path in members],
                "photoScores": {path.name: 1. for path in members},
            }
            for folder, members in (("Sisters/Drakness", paths[:2]), ("Models/Fragment", paths[2:3]))
        }
        measured = dict(zip(paths, vectors))
        with mock.patch.object(normal_rebase, "_hash_sources", return_value=(source_rows, folders, prefixes)), \
                mock.patch.object(normal_rebase, "_infer", side_effect=lambda _api, _cache, _embed, path, **_kwargs: (
                    hashlib.sha1(path.read_bytes()).hexdigest(),
                    {"v": measured[path].tolist(), "faces": 1, "px": 100, "t": "fixture"},
                )), \
                mock.patch.object(normal_rebase.reconciliation, "frozen_identity_cores", return_value=(cores, set(), [])), \
                mock.patch.object(normal_rebase.normal_products, "prepare", side_effect=AssertionError("FAST must not prepare")):
            report, *_rest = normal_rebase._plan(self.root, "fast", "upward-fixture", api=api)
        recovery = next(row for row in report["moves"] if row["photoId"] == "photo:image_203")
        self.assertEqual(recovery["destination"], "Sisters/Drakness/gallery/drakness_image_203.jpg")
        self.assertEqual(recovery["castAdmission"]["mode"], "supported-gallery")
        self.assertEqual(report["referenceRefreshCount"], 1)
        self.assertEqual(len(report["matchingRounds"]), 2)
        self.assertFalse(any(row["photoId"] == "photo:image_203" for row in report["sourceHolds"]))
        self.assertTrue(all(path.exists() for path in paths))

    def test_primary_inventory_counts_physical_images_and_excludes_derivatives(self):
        gallery = self.photo("Prospects/Owner/gallery/owner_image_101.jpg", b"one")
        various = self.photo("Various/review/various_image_202.jpg", b"two")
        artist = self.photo("Artists/Model/gallery/model_image_303.jpg", b"three")
        self.photo("Prospects/Owner/944x1104/gallery/head/owner_image_101.png", b"derivative")
        folders = [
            ("Prospects", "Owner", self.root / "Prospects" / "Owner"),
            ("Various", "Various", self.root / "Various"),
            ("Artists", "Model", self.root / "Artists" / "Model"),
        ]
        rows = normal_rebase._hash_sources(
            self.root, {}, self.stub_api(folders),
        )[0]
        self.assertEqual({row["source"] for row in rows}, {
            gallery.relative_to(self.root).as_posix(),
            various.relative_to(self.root).as_posix(),
            artist.relative_to(self.root).as_posix(),
        })
        self.assertEqual(
            sum(row["group"] == "Artists" and row["sourceStatus"] == "excluded-separate-domain" for row in rows),
            1,
        )

    def test_stricter_starting_cores_exclude_borderline_members_without_changing_cast_permissions(self):
        from tools.art.likeness_library.reconciliation import frozen_identity_cores

        policy = normal_rebase.load_policy()
        api = self.stub_api([])
        for tier, borderline, old_floor in (("Angels", .34, .30), ("Prospects", .175, .15)):
            with self.subTest(tier=tier):
                settings = {"minFace": 1, "multiFace": .2}
                paths = [self.photo(f"{tier}/Owner/gallery/owner_image_{i}.jpg", bytes([i])) for i in range(1, 7)]
                vectors = [[1., 0.]] * 5 + [[borderline, (1. - borderline ** 2) ** .5]]
                photos = [
                    api.Photo(path, tier, "Owner", metadata.content_sha256(path), {"faces": 1, "px": 100, "v": v})
                    for path, v in zip(paths, vectors)
                ]
                space = api.Space(photos, settings)
                catalogue = self.empty_catalog()
                old_rules = {"categoryPolicies": {tier: {**policy["categoryPolicies"][tier],
                                                        "identityCoreMinimumSimilarity": old_floor}}}
                for rules, stays in ((old_rules, True), (policy, False)):
                    cores, _, _ = frozen_identity_cores(
                        space, catalogue, photo_id_fn=metadata.photo_id_from_name,
                        content_sha256_fn=metadata.content_sha256, policy=rules, require_single_face=True,
                    )
                    self.assertEqual("photo:image_6" in cores[f"{tier}/Owner"]["corePhotoIds"], stays)
                self.assertTrue(paths[-1].exists())
        self.assertFalse(policy["categoryPolicies"]["Angels"]["automaticSplitEnabled"])
        self.assertFalse(policy["categoryPolicies"]["Sisters"]["automaticSplitEnabled"])

    def test_release_lineage_cli_real_staging_check_and_recovery(self):
        from tools.art import library_backup, likeness
        from tools.art.likeness_library import normal_transaction
        from tools.workflows import comfy_workflows as cw

        temp = tempfile.TemporaryDirectory(dir=ROOT / "tmp", prefix="release-cli-")
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name).resolve() / "Sovereign Territories Sandbox" / "Working"
        self.root.mkdir(parents=True)
        old = "Models/Former/gallery/former_image_103.jpg"
        intermediate = "Various/review/various_image_103.jpg"
        current = "Prospects/Owner/gallery/owner_image_103.jpg"
        old_path = self.photo(old, b"released fixture")
        digest = metadata.content_sha256(old_path)
        photo_id = metadata.photo_id_from_name(old_path.name)
        refs = [
            self.photo(f"Prospects/Owner/gallery/owner_image_{number}.jpg", f"ref {number}".encode())
            for number in (101, 102, 104)
        ]
        reports = self.root / "_reports"
        original_review = reports / "library" / "initial" / "people_gallery_review.html"
        original_review.parent.mkdir(parents=True)
        original_review.write_text(
            '<script id="review-data">' + json.dumps([{
                "folder": "Models/Former", "bucket": "Gallery", "name": old_path.name,
                "photoId": photo_id, "contentSha256": digest,
            }]) + "</script>", encoding="utf-8",
        )
        receipt = reports / "runs" / "original.json"
        receipt.parent.mkdir(parents=True)
        receipt.write_text(json.dumps({
            "kind": "normal-rebase-receipt", "schemaVersion": 1, "status": "applied",
            "root": str(self.root), "runId": "original", "viewerPaths": [str(original_review)],
            "plan": {"sourceRows": [{"source": old, "sourceHash": digest, "photoId": photo_id}],
                     "sourceHashes": {old: digest}, "moves": []},
        }), encoding="utf-8")
        audit = reports / "library" / "audit" / "snapshot.html"
        audit.parent.mkdir(parents=True)
        audit.write_text("<html>fixture</html>", encoding="utf-8")
        manifest = audit.with_suffix(".report.json")
        manifest.write_text(json.dumps({
            "receipt": str(receipt),
            "inputs": {str(receipt): metadata.content_sha256(receipt),
                       str(original_review): metadata.content_sha256(original_review)},
            "redCandidates": [{"photoId": photo_id, "currentPath": old, "nativeSha256": digest}],
        }), encoding="utf-8")
        manifest_hash = metadata.content_sha256(manifest)
        release_run = "release-fixture"
        release = {
            "kind": "sandbox-red-release-experiment", "root": str(self.root), "runId": release_run,
            "snapshotReportManifestSHA256": manifest_hash, "unaffectedNativeSHA256": {},
            "moves": [{"photoId": photo_id, "source": old, "destination": intermediate, "sha256": digest}],
        }
        release_stage = reports / "runs" / release_run / "publication"
        staged_native = release_stage / pathlib.PurePosixPath(intermediate)
        staged_native.parent.mkdir(parents=True)
        staged_native.write_bytes(old_path.read_bytes())
        staged_report = release_stage / "_reports" / "library" / release_run / "report.json"
        staged_report.parent.mkdir(parents=True)
        staged_report.write_text(json.dumps(release), encoding="utf-8")
        release_journal = reports / "runs" / release_run / "publication-journal.json"
        real_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: real_backup(*args, stamp="20990101-000001", **kwargs),
        ):
            normal_transaction.publish(
                self.root, release_stage, [old], journal=release_journal,
                bindings={"snapshotReportManifestSHA256": manifest_hash}, profile="fast",
                run_id=release_run, expected_sources={old: digest},
            )
        continuation_run = "release-continuation"
        continuation_stage = reports / "runs" / continuation_run / "publication"
        continuation_native = continuation_stage / pathlib.PurePosixPath(current)
        continuation_native.parent.mkdir(parents=True)
        continuation_native.write_bytes((self.root / pathlib.PurePosixPath(intermediate)).read_bytes())
        continuation_report = continuation_stage / "_reports" / "library" / continuation_run / "report.json"
        continuation_report.parent.mkdir(parents=True)
        continuation_report.write_text(json.dumps({
            "kind": "sandbox-red-release-experiment", "root": str(self.root),
            "runId": continuation_run, "snapshotReportManifestSHA256": manifest_hash,
            "unaffectedNativeSHA256": {}, "planSHA256": "c" * 64,
            "lineageJournalSHA256": [metadata.content_sha256(release_journal)],
            "moves": [{"photoId": photo_id, "source": intermediate,
                       "destination": current, "sha256": digest}],
        }), encoding="utf-8")
        continuation_journal = reports / "runs" / continuation_run / "publication-journal.json"
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: real_backup(*args, stamp="20990101-000003", **kwargs),
        ):
            normal_transaction.publish(
                self.root, continuation_stage, [intermediate], journal=continuation_journal,
                bindings={"planSHA256": "c" * 64}, profile="fast", run_id=continuation_run,
                expected_sources={intermediate: digest},
            )
        current_path = self.root / pathlib.PurePosixPath(current)
        review_dir = reports / "library" / "current"
        review_dir.mkdir(parents=True)
        review_path = review_dir / "people_gallery_review.html"
        review_path.write_text(
            '<script id="review-data">' + json.dumps([{
                "photoId": photo_id, "generationSource": current, "contentSha256": digest,
            }]) + "</script>", encoding="utf-8",
        )
        person_id, group_id = "person_" + "a" * 32, "group_" + "b" * 32
        ref_ids = [metadata.photo_id_from_name(path.name) for path in refs]
        membership = {
            "personId": person_id, "groupId": group_id, "status": "supported", "coreUse": True,
            "reason": "fixture", "referenceVersion": "1" * 64,
        }
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {person_id: {
                "id": person_id, "displayName": "Owner", "folder": "Prospects/Owner",
                "folderHistory": [], "identityAnchors": [photo_id],
            }},
            "photos": {
                metadata.photo_id_from_name(path.name): {
                    "contentSha256": metadata.content_sha256(path), "protected": False,
                    "membership": copy.deepcopy(membership),
                } for path in [current_path, *refs]
            },
            "photoGroups": {group_id: {
                "id": group_id, "personId": person_id, "name": "core", "status": "supported",
                "memberPhotoIds": [photo_id, *ref_ids], "referencePhotoIds": [photo_id, *ref_ids],
                "sourcePersonIds": [], "history": [], "reason": "fixture",
            }},
        }
        catalog_path = self.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalog_path)
        before_catalog, before_native = catalog_path.read_bytes(), current_path.read_bytes()
        base = ["--root", str(self.root), "--cache", str(self.root / "fixture-cache.json"),
                "--profile", "fast", "--run-id", "corrected"]
        lineage = ["--release-receipt", str(receipt), "--release-audit", str(audit),
                   "--release-review", str(review_dir), "--release-run", release_run,
                   "--release-run", continuation_run]
        preview = reports / "runs" / "normal-rebase-corrected-preview.json"
        applied = reports / "runs" / "normal-rebase-corrected.json"
        fake_space = self.stub_api([]).Space

        class FixtureSpace(fake_space):
            def __init__(self, photos, settings, mean=None):
                super().__init__(photos, settings, mean=np.zeros(2))

        def measure(_api, cache, _embedder, path, **_kwargs):
            checksum = cache.sha(path)
            data = {"v": [1., 0.], "faces": 1, "px": 1000, "f2": 0., "s": 1., "t": .5}
            cache.emb[checksum] = data
            return checksum, data

        def viewers(*_args, **_kwargs):
            library = reports / "library"
            for name in normal_rebase.REQUIRED_VIEWERS:
                (library / name).write_text("<html>fixture</html>", encoding="utf-8")
            return [str(library / name) for name in normal_rebase.REQUIRED_VIEWERS]

        errors = io.StringIO()
        with mock.patch.object(likeness, "configuration", return_value={}), \
                mock.patch.object(cw, "load_cfg", return_value={}), \
                mock.patch.object(likeness, "Embedder"), \
                mock.patch.object(likeness, "Space", FixtureSpace), \
                mock.patch.object(normal_rebase, "_infer", side_effect=measure), \
                mock.patch.object(normal_rebase.normal_finish, "family_and_final", return_value={}), \
                mock.patch.object(normal_rebase.normal_finish, "viewers", side_effect=viewers), \
                mock.patch.object(normal_rebase.normal_recap, "publish", return_value=None), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            for partial in (
                lineage[:6], lineage[:2], lineage[2:4], lineage[4:6], lineage[6:],
            ):
                with self.subTest(partial=partial), self.assertRaises(SystemExit) as exc:
                    normal_rebase.main([*base, *partial, "--dry-run"])
                self.assertEqual(exc.exception.code, 2)
            self.assertFalse(preview.exists())
            self.assertEqual(normal_rebase.main([*base, *lineage[:-2], "--dry-run"]), 1)
            self.assertFalse(preview.exists())
            ordinary = [*base[:-1], "ordinary"]
            self.assertEqual(normal_rebase.main([*ordinary, "--dry-run"]), 0, errors.getvalue())
            ordinary_plan = json.loads(
                (reports / "runs" / "normal-rebase-ordinary-preview.json").read_bytes()
            )["plan"]
            self.assertNotIn("releasedPhotoBindings", ordinary_plan)
            self.assertNotIn("releaseLineage", ordinary_plan)
            self.assertEqual(normal_rebase.main([*base, *lineage, "--dry-run"]), 0, errors.getvalue())
            preview_data = json.loads(preview.read_bytes())
            self.assertEqual(preview_data["plan"]["releaseLineage"]["runs"], [release_run, continuation_run])
            self.assertEqual(len(preview_data["plan"]["releaseLineage"]["journalSHA256"]), 2)
            self.assertEqual(preview_data["plan"]["releasedPhotoBindings"], [{
                "photoId": photo_id, "currentPath": current, "sha256": digest,
            }])
            selected = next(move for move in preview_data["plan"]["moves"] if move["photoId"] == photo_id)
            self.assertEqual((selected["source"], selected["destination"]), (current, current))
            self.assertTrue(selected["membershipOnly"])
            self.assertEqual(selected["releasedPhotoId"], photo_id)
            self.assertEqual(normal_rebase.main([*base, "--apply", "--sandbox-apply-draft"]), 1)
            self.assertIn("released lineage differs from preview", errors.getvalue())
            self.assertFalse(applied.exists())
            alternate = reports / "library" / "audit-alternate" / "snapshot.html"
            alternate.parent.mkdir(parents=True)
            alternate.write_bytes(audit.read_bytes())
            alternate.with_suffix(".report.json").write_bytes(manifest.read_bytes())
            changed_options = list(lineage)
            changed_options[3] = str(alternate)
            errors.seek(0)
            errors.truncate()
            self.assertEqual(normal_rebase.main([*base, *changed_options, "--apply", "--sandbox-apply-draft"]), 1)
            self.assertIn("released lineage differs from preview", errors.getvalue())
            stale = current_path.read_bytes()
            current_path.write_bytes(b"tampered")
            errors.seek(0)
            errors.truncate()
            self.assertEqual(normal_rebase.main([*base, *lineage, "--apply", "--sandbox-apply-draft"]), 1)
            self.assertIn("published content changed", errors.getvalue())
            current_path.write_bytes(stale)
            review_bytes = review_path.read_bytes()
            review_path.write_text(
                '<script id="review-data">' + json.dumps([{
                    "photoId": photo_id, "generationSource": "Various/review/wrong.jpg",
                    "contentSha256": digest,
                }]) + "</script>", encoding="utf-8",
            )
            errors.seek(0)
            errors.truncate()
            self.assertEqual(normal_rebase.main([*base, *lineage, "--apply", "--sandbox-apply-draft"]), 1)
            self.assertIn("current Review does not conserve", errors.getvalue())
            review_path.write_bytes(review_bytes)
            original_manifest = manifest.read_bytes()
            manifest.write_bytes(original_manifest + b" ")
            self.assertEqual(normal_rebase.main([*base, *lineage, "--apply", "--sandbox-apply-draft"]), 1)
            manifest.write_bytes(original_manifest)
            wrong = [*lineage[:-1], "another-release"]
            self.assertEqual(normal_rebase.main([*base, *wrong, "--apply", "--sandbox-apply-draft"]), 1)
            reversed_lineage = [*lineage[:6], "--release-run", continuation_run, "--release-run", release_run]
            self.assertEqual(normal_rebase.main([*base, *reversed_lineage, "--apply", "--sandbox-apply-draft"]), 1)
            self.assertFalse(applied.exists())
            self.assertEqual(catalog_path.read_bytes(), before_catalog)
            self.assertEqual(current_path.read_bytes(), before_native)
            self.assertEqual(normal_rebase.main([*base, *lineage, "--apply", "--sandbox-apply-draft"]), 0, errors.getvalue())
            saved = json.loads(applied.read_bytes())
            self.assertEqual(saved["plan"]["releaseLineage"], preview_data["plan"]["releaseLineage"])
            updated = metadata.load_catalog(catalog_path)
            self.assertNotIn(photo_id, updated["people"][person_id]["identityAnchors"])
            self.assertNotIn(photo_id, updated["photoGroups"][group_id]["memberPhotoIds"])
            self.assertEqual(updated["photos"][photo_id]["membership"]["personId"], person_id)
            self.assertFalse(updated["photos"][photo_id]["membership"]["coreUse"])
            self.assertEqual(updated["photos"][photo_id]["membership"]["sourcePersonIds"], [person_id])
            self.assertEqual(normal_rebase.main([*base, "--check"]), 0, errors.getvalue())
            with self.assertRaises(SystemExit) as exc:
                normal_rebase.main([*base, *lineage, "--check"])
            self.assertEqual(exc.exception.code, 2)
            with self.assertRaises(SystemExit) as exc:
                normal_rebase.main([*base, *lineage, "--recover"])
            self.assertEqual(exc.exception.code, 2)
            published_native = current_path.read_bytes()
            current_path.write_bytes(b"changed after publication")
            self.assertEqual(normal_rebase.main([*base, "--check"]), 1)
            current_path.write_bytes(published_native)
            self.assertEqual(normal_rebase.main([*base, "--check"]), 0, errors.getvalue())
            before_recovery_preview = catalog_path.read_bytes()
            self.assertEqual(normal_rebase.main([*base, "--recover"]), 0, errors.getvalue())
            self.assertEqual(catalog_path.read_bytes(), before_recovery_preview)
            self.assertEqual(current_path.read_bytes(), published_native)
            journal = json.loads(pathlib.Path(saved["journal"]).read_bytes())
            backup = pathlib.Path(journal["backup"])
            backup_manifest = json.loads((backup / "manifest.json").read_bytes())
            catalog_entry = next(
                row for row in backup_manifest["entries"] if pathlib.Path(row["source"]) == catalog_path
            )
            backup_catalog = backup / catalog_entry["backup"]
            backup_bytes = backup_catalog.read_bytes()
            backup_catalog.write_bytes(b"damaged recovery")
            applied_catalog = catalog_path.read_bytes()
            self.assertEqual(normal_rebase.main([*base, "--recover-apply"]), 1)
            self.assertEqual(catalog_path.read_bytes(), applied_catalog)
            self.assertEqual(current_path.read_bytes(), published_native)
            backup_catalog.write_bytes(backup_bytes)
            self.assertEqual(normal_rebase.main([*base, "--recover-apply"]), 0, errors.getvalue())
            self.assertEqual(catalog_path.read_bytes(), before_catalog)
            self.assertEqual(current_path.read_bytes(), before_native)
            self.assertEqual(json.loads(applied.read_bytes())["status"], "recovered")
            rebound, evidence = normal_rebase._verified_released_lineage(
                self.root, {}, str(receipt), str(audit), str(review_dir), [release_run, continuation_run],
            )
            self.assertEqual(rebound, preview_data["plan"]["releasedPhotoBindings"])
            self.assertEqual(evidence, preview_data["plan"]["releaseLineage"])
            failed = [*base[:-1], "failed"]
            self.assertEqual(normal_rebase.main([*failed, *lineage, "--dry-run"]), 0, errors.getvalue())
            with mock.patch.object(
                library_backup, "create_backup",
                side_effect=lambda *args, **kwargs: real_backup(*args, stamp="20990101-000002", **kwargs),
            ), mock.patch.object(
                normal_rebase.normal_finish, "viewers", side_effect=ValueError("injected finalizer failure"),
            ):
                self.assertEqual(
                    normal_rebase.main([*failed, *lineage, "--apply", "--sandbox-apply-draft"]), 1,
                )
            failed_receipt = reports / "runs" / "normal-rebase-failed.json"
            failed_data = json.loads(failed_receipt.read_bytes())
            self.assertEqual(failed_data["status"], "recovery-required")
            self.assertIn("injected finalizer failure", failed_data["error"])
            self.assertEqual(catalog_path.read_bytes(), before_catalog)
            self.assertEqual(current_path.read_bytes(), before_native)
            self.assertEqual(normal_rebase.main([*failed, "--check"]), 1)
            self.assertEqual(normal_rebase.main([*failed, "--recover"]), 0, errors.getvalue())
            self.assertEqual(normal_rebase.main([*failed, "--recover-apply"]), 0, errors.getvalue())
            self.assertEqual(catalog_path.read_bytes(), before_catalog)
            self.assertEqual(current_path.read_bytes(), before_native)

    def test_released_stage_preserves_catalogue_source_person_history(self):
        from tools.art.likeness_library import normal_admission
        from tools.art.likeness_library.policy import load_policy

        source = self.photo("Prospects/Owner/gallery/owner_image_123.jpg", b"fixture")
        photo_id = metadata.photo_id_from_name(source.name)
        checksum = metadata.content_sha256(source)
        owner, former, target = ("person_" + value * 32 for value in "abc")
        group_id = "group_" + "d" * 32
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {
                owner: {"id": owner, "displayName": "Owner", "folder": "Prospects/Owner",
                        "folderHistory": [], "identityAnchors": [photo_id]},
                former: {"id": former, "displayName": "Former", "folder": "Models/Former",
                         "folderHistory": [], "identityAnchors": []},
                target: {"id": target, "displayName": "Target", "folder": "Prospects/Target",
                         "folderHistory": [], "identityAnchors": []},
            },
            "photos": {photo_id: {
                "contentSha256": checksum, "protected": False,
                "membership": {
                    "personId": owner, "groupId": group_id, "status": "supported", "coreUse": True,
                    "reason": "fixture", "referenceVersion": "1" * 64, "sourcePersonIds": [former],
                },
            }},
            "photoGroups": {group_id: {
                "id": group_id, "personId": owner, "name": "core", "status": "supported",
                "memberPhotoIds": [photo_id], "referencePhotoIds": [photo_id],
                "sourcePersonIds": [], "history": [], "reason": "fixture",
            }},
        }
        relative = source.relative_to(self.root).as_posix()
        binding = {"photoId": photo_id, "currentPath": relative, "sha256": checksum}
        original = copy.deepcopy(catalog)
        retired = normal_admission.retire_released_catalog(catalog, [binding])["catalog"]
        retired_before = copy.deepcopy(retired)
        destinations = (
            (relative, owner, "supported"),
            ("Prospects/Target/gallery/owner_image_123.jpg", target, "supported"),
            ("Prospects/Target/review/owner_image_123.jpg", target, "tentative"),
            ("Various/review/owner_image_123.jpg", None, "tentative"),
        )
        for index, (destination, person_id, status) in enumerate(destinations):
            with self.subTest(destination=destination):
                move = {
                    "photoId": photo_id, "releasedPhotoId": photo_id, "source": relative,
                    "destination": destination, "sha256": checksum, "reason": "fixture",
                    "normalAdmission": True, "referenceVersion": "2" * 64,
                    "referenceEligible": False,
                    **({"membershipOnly": True} if destination == relative else {}),
                }
                stage = self.root / "_reports" / f"fixture-stage-{index}"
                _published, updated, _removed = normal_products.stage(
                    self.root, stage, [move], None, profile="fast", photos=[], cfg={},
                    catalog=retired, policy=load_policy(), released_source_catalog=catalog,
                )
                member = updated["photos"][photo_id]["membership"]
                self.assertEqual(member["sourcePersonIds"], sorted([owner, former]))
                self.assertEqual((member["personId"], member["status"], member["coreUse"]),
                                 (person_id, status, False))
                self.assertIsNone(member["groupId"])
                self.assertNotIn(photo_id, updated["people"][owner]["identityAnchors"])
                self.assertEqual(updated["photoGroups"][group_id]["memberPhotoIds"], [])
                self.assertEqual(updated["photoGroups"][group_id]["referencePhotoIds"], [])
                self.assertEqual(metadata.load_catalog(stage / ".likeness-library.json"), updated)
        self.assertEqual(catalog, original)
        self.assertEqual(retired, retired_before)

    def test_released_stage_rejects_unbound_or_unretired_source_catalogue(self):
        from tools.art.likeness_library import normal_admission
        from tools.art.likeness_library.policy import load_policy

        source = self.photo("Prospects/Owner/gallery/owner_image_123.jpg", b"fixture")
        photo_id = metadata.photo_id_from_name(source.name)
        checksum = metadata.content_sha256(source)
        owner = "person_" + "a" * 32
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {owner: {
                "id": owner, "displayName": "Owner", "folder": "Prospects/Owner",
                "folderHistory": [], "identityAnchors": [photo_id],
            }},
            "photos": {photo_id: {
                "contentSha256": checksum, "protected": False,
                "membership": {"personId": owner, "groupId": None, "status": "supported",
                               "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64},
            }},
        }
        relative = source.relative_to(self.root).as_posix()
        binding = {"photoId": photo_id, "currentPath": relative, "sha256": checksum}
        retired = normal_admission.retire_released_catalog(catalog, [binding])["catalog"]
        move = {
            "photoId": photo_id, "releasedPhotoId": photo_id, "source": relative,
            "destination": relative, "sha256": checksum, "reason": "fixture",
            "normalAdmission": True, "referenceVersion": "2" * 64,
            "referenceEligible": False, "membershipOnly": True,
        }
        altered = copy.deepcopy(retired)
        altered["people"][owner]["displayName"] = "Changed"
        invalid = (
            ([{key: value for key, value in move.items() if key != "releasedPhotoId"}], retired, {}, "marked"),
            ([{**move, "releasedPhotoId": "photo:image_999"}], retired, {}, "unique marked"),
            ([{**move, "normalAdmission": False}], retired, {}, "unique marked"),
            ([move, move], retired, {}, "unique marked"),
            ([move, {key: value for key, value in move.items() if key != "releasedPhotoId"}],
             retired, {}, "ambiguous"),
            ([{**move, "sha256": "f" * 64}], retired, {}, "stale"),
            ([move], catalog, {}, "does not match"),
            ([move], altered, {}, "does not match"),
            ([move], retired, {"red_snapshot_candidates": []}, "cannot be combined"),
        )
        for index, (moves, staging_catalog, options, message) in enumerate(invalid):
            with self.subTest(index=index):
                stage = self.root / "_reports" / f"refused-{index}"
                with self.assertRaisesRegex(ValueError, message):
                    normal_products.stage(
                        self.root, stage, moves, None, profile="fast", photos=[], cfg={},
                        catalog=staging_catalog, policy=load_policy(), released_source_catalog=catalog, **options,
                    )
                self.assertFalse(stage.exists())

    def test_released_stage_handles_absent_membership_and_unselected_moves(self):
        from tools.art.likeness_library import normal_admission
        from tools.art.likeness_library.policy import load_policy

        source = self.photo("Various/review/various_image_123.jpg", b"nonvoter")
        other = self.photo("Prospects/Owner/gallery/owner_image_124.jpg", b"ordinary")
        selected_id, other_id = (metadata.photo_id_from_name(path.name) for path in (source, other))
        owner = "person_" + "a" * 32
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {owner: {"id": owner, "displayName": "Owner", "folder": "Prospects/Owner",
                               "folderHistory": [], "identityAnchors": []}},
            "photos": {other_id: {
                "contentSha256": metadata.content_sha256(other), "protected": False,
                "membership": {"personId": owner, "groupId": None, "status": "supported", "coreUse": True,
                               "reason": "original", "referenceVersion": "1" * 64},
            }},
        }
        source_relative = source.relative_to(self.root).as_posix()
        other_relative = other.relative_to(self.root).as_posix()
        binding = {"photoId": selected_id, "currentPath": source_relative,
                   "sha256": metadata.content_sha256(source)}
        retired = normal_admission.retire_released_catalog(catalog, [binding])["catalog"]
        moves = [{
            "photoId": selected_id, "releasedPhotoId": selected_id, "source": source_relative,
            "destination": source_relative, "sha256": binding["sha256"], "reason": "nonvoting review",
            "normalAdmission": True, "referenceVersion": "2" * 64, "referenceEligible": False,
            "membershipOnly": True,
        }, {
            "photoId": other_id, "source": other_relative, "destination": other_relative,
            "sha256": metadata.content_sha256(other), "reason": "ordinary requalification",
            "normalAdmission": True, "referenceVersion": "3" * 64, "referenceEligible": True,
            "membershipOnly": True,
        }]
        _published, updated, _removed = normal_products.stage(
            self.root, self.root / "_reports" / "mixed-stage", moves, None, profile="fast",
            photos=[], cfg={}, catalog=retired, policy=load_policy(), released_source_catalog=catalog,
        )
        member = updated["photos"][selected_id]["membership"]
        self.assertEqual(member["sourcePersonIds"], [])
        self.assertIsNone(member["personId"])
        self.assertFalse(member["coreUse"])
        self.assertEqual(updated["photos"][other_id]["membership"]["sourcePersonIds"], [owner])
        self.assertTrue(updated["photos"][other_id]["membership"]["coreUse"])
        self.assertNotIn(selected_id, catalog["photos"])

    def test_released_source_lineage_publication_and_recovery(self):
        from tools.art.likeness_library import normal_admission, normal_transaction
        from tools.art.likeness_library.policy import load_policy

        source = self.photo("Prospects/Owner/gallery/owner_image_123.jpg", b"fixture")
        photo_id = metadata.photo_id_from_name(source.name)
        checksum = metadata.content_sha256(source)
        owner, former = ("person_" + value * 32 for value in "ab")
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {
                owner: {"id": owner, "displayName": "Owner", "folder": "Prospects/Owner",
                        "folderHistory": [], "identityAnchors": [photo_id]},
                former: {"id": former, "displayName": "Former", "folder": "Models/Former",
                         "folderHistory": [], "identityAnchors": []},
            },
            "photos": {photo_id: {"contentSha256": checksum, "protected": False, "membership": {
                "personId": owner, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "original", "referenceVersion": "1" * 64, "sourcePersonIds": [former],
            }}},
        }
        catalog_path = self.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalog_path)
        before_catalog, before_source = catalog_path.read_bytes(), source.read_bytes()
        relative = source.relative_to(self.root).as_posix()
        binding = {"photoId": photo_id, "currentPath": relative, "sha256": checksum}
        retired = normal_admission.retire_released_catalog(catalog, [binding])["catalog"]
        move = {
            "photoId": photo_id, "releasedPhotoId": photo_id, "source": relative,
            "destination": relative, "sha256": checksum, "reason": "fixture",
            "normalAdmission": True, "referenceVersion": "2" * 64,
            "referenceEligible": False, "membershipOnly": True,
        }
        run = self.root / "_reports" / "runs" / "released-provenance"
        stage, journal = run / "publication", run / "publication-journal.json"
        normal_products.stage(
            self.root, stage, [move], None, profile="fast", photos=[], cfg={},
            catalog=retired, policy=load_policy(), released_source_catalog=catalog,
        )
        normal_transaction.publish(
            self.root, stage, [relative], journal=journal, bindings={}, profile="fast",
            run_id="released-provenance", expected_sources={relative: checksum},
        )
        published = metadata.load_catalog(catalog_path)
        self.assertEqual(published["photos"][photo_id]["membership"]["sourcePersonIds"], sorted([owner, former]))
        self.assertNotIn(photo_id, published["people"][owner]["identityAnchors"])
        self.assertFalse(published["photos"][photo_id]["membership"]["coreUse"])
        normal_transaction.verify(self.root, journal)
        normal_transaction.recover(self.root, journal, apply=False)
        self.assertEqual(metadata.load_catalog(catalog_path), published)
        normal_transaction.recover(self.root, journal, apply=True)
        self.assertEqual(catalog_path.read_bytes(), before_catalog)
        self.assertEqual(source.read_bytes(), before_source)

    def test_released_stage_preserves_lineage_when_preparation_changes_native_hash(self):
        from tools.art.likeness_library import derivatives, normal_admission, normal_history, retained_preparation
        from tools.art.likeness_library.policy import load_policy

        source = self.photo("Prospects/Owner/gallery/owner_image_123.jpg", b"source")
        prepared_native = self.photo("_scratch/owner_image_123.jpg", b"prepared")
        photo_id = metadata.photo_id_from_name(source.name)
        checksum = metadata.content_sha256(source)
        owner = "person_" + "a" * 32
        catalog = {
            "schemaVersion": 1, "actions": [],
            "people": {owner: {"id": owner, "displayName": "Owner", "folder": "Prospects/Owner",
                               "folderHistory": [], "identityAnchors": []}},
            "photos": {photo_id: {"contentSha256": checksum, "protected": False, "membership": {
                "personId": owner, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "original", "referenceVersion": "1" * 64,
            }}},
        }
        relative = source.relative_to(self.root).as_posix()
        binding = {"photoId": photo_id, "currentPath": relative, "sha256": checksum}
        retired = normal_admission.retire_released_catalog(catalog, [binding])["catalog"]
        move = {
            "photoId": photo_id, "releasedPhotoId": photo_id, "source": relative,
            "destination": relative, "sha256": checksum, "reason": "fixture",
            "normalAdmission": True, "referenceVersion": "2" * 64, "referenceEligible": False,
        }
        prepared = (self.root / "_scratch", {"photos": [{"source": relative}], "recipe": {}},
                    {relative: prepared_native})
        photo = SimpleNamespace(name=source.name, box=None, px=0, faces=0)
        with mock.patch.object(retained_preparation, "stage_photo"), \
                mock.patch.object(normal_history, "stage"), \
                mock.patch.object(derivatives, "maintain", return_value=([], [])), \
                mock.patch.object(derivatives, "verified", side_effect=ValueError("fixture unavailable")), \
                mock.patch.object(derivatives, "expected_unavailability", return_value="fixture unavailable"):
            for profile in ("lean", "full"):
                with self.subTest(profile=profile):
                    _published, updated, _removed = normal_products.stage(
                        self.root, self.root / "_reports" / f"prepared-{profile}", [move], prepared,
                        profile=profile, photos=[photo], cfg={}, catalog=retired, policy=load_policy(),
                        released_source_catalog=catalog,
                    )
                    self.assertEqual(updated["photos"][photo_id]["contentSha256"],
                                     metadata.content_sha256(prepared_native))
                    self.assertEqual(updated["photos"][photo_id]["membership"]["sourcePersonIds"], [owner])
                    self.assertFalse(updated["photos"][photo_id]["membership"]["coreUse"])
        self.assertEqual(source.read_bytes(), b"source")

    def test_exact_content_alias_gets_its_own_retained_set_in_the_same_owner(self):
        from tools.art.likeness_library import derivatives, normal_history, retained_preparation
        from tools.art.likeness_library.policy import load_policy

        keeper = self.photo("Various/gallery/various_image_771.jpg", b"same bytes")
        alias = self.photo("Various/gallery/various_image_772.jpg", b"same bytes")
        native = self.photo("_scratch/selected_771.jpg", b"prepared")
        keeper_relative = keeper.relative_to(self.root).as_posix()
        alias_relative = alias.relative_to(self.root).as_posix()
        checksum = metadata.content_sha256(keeper)
        moves = [
            {"photoId": metadata.photo_id_from_name(path.name), "source": relative,
             "destination": f"Various/review/{path.name}", "sha256": checksum, "reason": "fixture"}
            for path, relative in ((keeper, keeper_relative), (alias, alias_relative))
        ]
        keeper_row = {"source": keeper_relative, "photoId": moves[0]["photoId"], "sourceSha256": checksum}
        prepared = (self.root / "_scratch", {
            "photos": [keeper_row], "recipe": {},
            "reuseSourceAliases": {alias_relative: {"preparedSource": keeper_relative, "sourceSha256": checksum}},
        }, {keeper_relative: native, alias_relative: native})
        photos = [SimpleNamespace(name=path.name, box=None, px=0, faces=0) for path in (keeper, alias)]
        with mock.patch.object(retained_preparation, "stage_photo") as retain, \
                mock.patch.object(normal_history, "stage"), \
                mock.patch.object(derivatives, "maintain", return_value=([], [])), \
                mock.patch.object(derivatives, "verified", side_effect=ValueError("fixture unavailable")), \
                mock.patch.object(derivatives, "expected_unavailability", return_value="fixture unavailable"):
            normal_products.stage(
                self.root, self.root / "_reports" / "alias-stage", moves, prepared, profile="lean",
                photos=photos, cfg={}, catalog=self.empty_catalog(), policy=load_policy(),
            )
        rows = [call.args[3] for call in retain.call_args_list]
        self.assertEqual([row["photoId"] for row in rows], [move["photoId"] for move in moves])
        self.assertEqual({row["source"] for row in rows}, {keeper_relative})
        self.assertEqual(keeper_row["photoId"], moves[0]["photoId"])

    def test_preview_and_apply_fail_closed_when_local_face_models_are_missing(self):
        from tools.art import likeness as api
        from likeness_library.engine import Embedder

        source = self.photo("Various/gallery/various_image_901.jpg", b"source pixels")
        cache = SimpleNamespace(stat={}, emb={})
        for persist_evidence in (False, True):
            with self.subTest(persist_evidence=persist_evidence), \
                    mock.patch("urllib.request.urlretrieve") as download:
                embedder = Embedder(self.root / f"missing-models-{persist_evidence}")
                with self.assertRaisesRegex(
                    ValueError, "read-only likeness requires an existing local model",
                ):
                    normal_rebase._infer(
                        api, cache, embedder, source,
                        persist_evidence=persist_evidence,
                    )
                download.assert_not_called()

    def test_apply_loads_local_face_models_read_only_then_persists_measurement(self):
        from tools.art import likeness as api

        source = self.photo("Various/gallery/various_image_902.jpg", b"source pixels")
        observations = {}

        class FakeEmbedder:
            det = None

            def load(self):
                observations["load_read_only"] = api.domains.READ_ONLY.get()
                self.det = object()

            def __call__(self, _path):
                observations["infer_read_only"] = api.domains.READ_ONLY.get()
                return {"v": [1.0, 0.0], "faces": 1, "px": 100, "t": "fixture"}

        cache = SimpleNamespace(stat={}, emb={})
        digest, data = normal_rebase._infer(
            api, cache, FakeEmbedder(), source,
            persist_evidence=True,
        )
        self.assertTrue(observations["load_read_only"])
        self.assertFalse(observations["infer_read_only"])
        self.assertEqual(cache.emb[digest], data)

    def test_various_pool_review_move_skips_identity_category_policy_audit(self):
        pool_move = {
            "photoId": "photo:image_903", "source": "Various/gallery/various_image_903.jpg",
            "destination": "Various/review/various_image_903.jpg", "sha256": "a" * 64,
            "reason": "unmatched pool candidate",
        }
        identity_move = {
            "photoId": "photo:image_904", "source": "Various/gallery/various_image_904.jpg",
            "destination": "Prospects/Owner/gallery/various_image_904.jpg",
            "sha256": "b" * 64, "reason": "matched candidate",
        }
        observed = {}

        def check_batch(_api, _space, _catalog, _policy, moves, *,
                        update_ids=(), workflow_ids=None, measurement_sha256_fn=None):
            observed["moves"] = list(moves)
            observed["updateIds"] = set(update_ids)
            observed["workflowIds"] = workflow_ids
            observed["measurement"] = measurement_sha256_fn
            return list(moves), {"passCount": 1}

        measurement = lambda _path: "c" * 64
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=check_batch):
            checked, audit = normal_rebase._check_frozen_consistency(
                None, None, {}, {}, [pool_move, identity_move],
                workflow_ids={"photo:image_905"}, measurement_sha256_fn=measurement,
            )
        self.assertEqual(observed["moves"], [identity_move])
        self.assertEqual(observed["workflowIds"], {"photo:image_905"})
        self.assertIs(observed["measurement"], measurement)
        self.assertEqual(checked, [identity_move, pool_move])
        self.assertEqual(audit["poolRetention"], [{
            "photoId": "photo:image_903",
            "destination": "Various/review/various_image_903.jpg",
            "decision": "retain-in-Various-pool",
            "reason": (
                "Various pool destinations are not identity categories; preserve the candidate role "
                "without applying identity-category consistency policy"
            ),
        }])

    def test_named_native_preparation_is_reusable_for_both_profiles(self):
        import image_preparation
        from tools.art.likeness_library import retained_preparation
        from tools.workflows import comfy_workflows as cw

        source = self.root / "Various" / "Nadia" / "facebook_1_905.jpg"
        source.parent.mkdir(parents=True)
        Image.new("RGB", (160, 240), (90, 40, 20)).save(source)
        original = source.read_bytes()
        cfg = cw.load_cfg()
        with mock.patch.object(image_preparation.preparation_geometry, "detect_faces",
                               return_value=([[50., 40., 60., 70.]], "fixture")), \
                mock.patch.object(image_preparation.pipeline.subjects, "detect", return_value=None), \
                mock.patch.object(image_preparation.pipeline.fill, "fill",
                                  side_effect=lambda image, _mask: image), \
                mock.patch.object(image_preparation.cw, "load_cfg", return_value=cfg):
            for profile in ("lean", "full"):
                with self.subTest(profile=profile):
                    run = (cw.storage_root(cfg, "reports", root=self.root) / "runs"
                           / f"normal-rebase-named-intake-test-{profile}-preview")
                    prepared, seal = normal_rebase._prepare_with_origin(self.root, cfg, run, profile, [source])
                    manifest_hash = metadata.content_sha256(prepared[0] / "manifest.json")
                    reused = normal_products.reuse_prepared(self.root, prepared[0], [source], profile, manifest_hash)
                    verified = normal_rebase._validate_preparation_reuse(self.root, cfg, profile, reused, [source])
                    self.assertEqual(verified["generationSeal"], seal)
                    self.assertEqual(set(reused[2]), {source.relative_to(self.root).as_posix()})
                    self.assertTrue(next(iter(reused[2].values())).is_file())
                    stage = self.root / ("stage-" + profile)
                    destination = "Potentials/Nadia/gallery/nadia_image_905.jpg"
                    native = stage / destination
                    native.parent.mkdir(parents=True)
                    native.write_bytes(next(iter(reused[2].values())).read_bytes())
                    row = {**prepared[1]["photos"][0], "photoId": "photo:image_905"}
                    retained_preparation.stage_photo(
                        stage, destination, prepared[0], row,
                        recipe=prepared[1]["recipe"], storage_mode=profile,
                    )
                    self.assertIsNotNone(retained_preparation.verify_link(stage, native, "photo:image_905"))
                    self.assertEqual(source.read_bytes(), original)

    def test_reused_preparation_requires_exact_recipe_configuration_profile_and_sources(self):
        from tools.art import image_preparation
        from tools.workflows import comfy_workflows as cw

        source = self.photo("Angels/Owner/gallery/owner_image_905.jpg", b"prepared source")
        source_relative = source.relative_to(self.root).as_posix()
        cfg = cw.load_cfg()
        output = (
            cw.storage_root(cfg, "reports", root=self.root) / "runs"
            / "normal-rebase-prior-preview" / "preparation" / "inputs"
            / "_reports" / "preparation" / "selected"
        )
        output.mkdir(parents=True)
        manifest = output / "manifest.json"
        manifest.write_text("fixture manifest", encoding="utf-8")
        mirror = output.parents[2]
        configuration = cw.storage_configuration_receipt(
            cfg, mirror,
            {
                "runOutput": output,
                "temporaryRoot": cw.storage_root(cfg, "temporary", root=mirror),
            },
        )
        data = {
            "recipe": image_preparation.RECIPE,
            "storageMode": "lean",
            "configurationReceipt": configuration,
            "photos": [{
                "source": source_relative,
                "sourceSha256": metadata.content_sha256(source),
            }],
        }
        prepared = (output, data, {source_relative: output / "native.png"})
        binding = normal_rebase._validate_preparation_reuse(
            self.root, cfg, "lean", prepared, [source],
        )
        self.assertEqual(binding["manifestSHA256"], metadata.content_sha256(manifest))
        self.assertEqual(binding["inputCount"], 1)
        self.assertEqual(binding["selectedInputCount"], 1)
        self.assertEqual(binding["unusedVerifiedInputCount"], 0)
        self.assertEqual(binding["recipeId"], image_preparation.CURRENT)
        self.assertIsNone(binding["generationProducerSHA256"])
        self.assertEqual(binding["generationProvenance"], "legacy-generation-hash-unrecorded")
        self.assertEqual(
            binding["validationProducerSHA256"],
            metadata.content_sha256(pathlib.Path(image_preparation.__file__)),
        )
        self.assertIn("does not record its historical", binding["provenanceWarning"])

        changed_configuration = dict(data)
        changed_configuration["configurationReceipt"] = dict(configuration)
        changed_configuration["configurationReceipt"]["sourceConfigurationSha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "configuration differs"):
            normal_rebase._validate_preparation_reuse(
                self.root, cfg, "lean",
                (output, changed_configuration, prepared[2]), [source],
            )
        with self.assertRaisesRegex(ValueError, "profile differs"):
            normal_rebase._validate_preparation_reuse(
                self.root, cfg, "full", prepared, [source],
            )
        with self.assertRaisesRegex(ValueError, "source bindings differ"):
            normal_rebase._validate_preparation_reuse(
                self.root, cfg, "lean", prepared, [],
            )
        unused = self.photo("Various/gallery/various_image_906.jpg", b"no longer selected")
        subset_data = {
            **data, "photos": data["photos"] + [{
                "source": unused.relative_to(self.root).as_posix(),
                "sourceSha256": metadata.content_sha256(unused),
            }],
        }
        subset = normal_rebase._validate_preparation_reuse(
            self.root, cfg, "lean", (output, subset_data, prepared[2]), [source],
        )
        self.assertEqual(subset["inputCount"], 2)
        self.assertEqual(subset["selectedInputCount"], 1)
        self.assertEqual(subset["unusedVerifiedInputCount"], 1)
        self.assertEqual(subset["selectedInputSetSHA256"], binding["selectedInputSetSHA256"])
        self.assertNotEqual(subset["inputSetSHA256"], binding["inputSetSHA256"])
        alias = self.photo("Various/gallery/various_image_905.jpg", source.read_bytes())
        alias_source = alias.relative_to(self.root).as_posix()
        alias_data = {
            **data, "reuseSourceAliases": {
                alias_source: {"preparedSource": source_relative, "sourceSha256": metadata.content_sha256(alias)},
            },
        }
        alias_binding = normal_rebase._validate_preparation_reuse(
            self.root, cfg, "lean", (output, alias_data, {alias_source: prepared[2][source_relative]}), [alias],
        )
        self.assertEqual(alias_binding["selectedSourceAliases"], alias_data["reuseSourceAliases"])
        self.assertEqual(alias_binding["inputSetSHA256"], binding["inputSetSHA256"])

    def test_new_preparation_generation_seals_producer_before_and_after(self):
        from tools.art import image_preparation
        from tools.workflows import comfy_workflows as cw

        source = self.photo("Angels/Owner/gallery/owner_image_906.jpg", b"sealed source")
        cfg = cw.load_cfg()
        run = self.root / "_reports" / "runs" / "normal-rebase-origin-preview"
        start, start_path, start_hash = normal_rebase._write_preparation_origin_start(
            self.root, cfg, run, "lean", [source], workers=6,
        )
        output = run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
        output.mkdir(parents=True)
        (output / "manifest.json").write_text("sealed fixture manifest", encoding="utf-8")
        mirror = output.parents[2]
        configuration = cw.storage_configuration_receipt(
            cfg, mirror,
            {
                "runOutput": output,
                "temporaryRoot": cw.storage_root(cfg, "temporary", root=mirror),
            },
        )
        source_relative = source.relative_to(self.root).as_posix()
        data = {
            "recipe": image_preparation.RECIPE,
            "storageMode": "lean",
            "configurationReceipt": configuration,
            "photos": [{
                "source": source_relative,
                "sourceSha256": metadata.content_sha256(source),
            }],
        }
        prepared = (output, data, {source_relative: output / "native.png"})
        producer_path = pathlib.Path(image_preparation.__file__)
        original_hash = metadata.content_sha256

        def changed_producer(path):
            return "e" * 64 if pathlib.Path(path) == producer_path else original_hash(path)

        with mock.patch.object(metadata, "content_sha256", side_effect=changed_producer):
            with self.assertRaisesRegex(ValueError, "changed while selected preparation"):
                normal_rebase._write_preparation_origin_complete(
                    self.root, cfg, "lean", [source], prepared, start, start_hash,
                )
        with self.assertRaisesRegex(ValueError, "incomplete generation-origin seal"):
            normal_rebase._validate_preparation_reuse(
                self.root, cfg, "lean", prepared, [source],
            )
        complete = normal_rebase._write_preparation_origin_complete(
            self.root, cfg, "lean", [source], prepared, start, start_hash,
        )
        validated = normal_rebase._validate_preparation_reuse(
            self.root, cfg, "lean", prepared, [source],
        )
        self.assertTrue(start_path.is_file())
        self.assertEqual(start["workers"], 6)
        self.assertEqual(complete["workers"], 6)
        self.assertEqual(complete["generationProducerSHA256"], start["generationProducerSHA256"])
        self.assertEqual(
            complete["producerAfterGenerationSHA256"],
            start["generationProducerSHA256"],
        )
        self.assertTrue(complete["producerUnchangedDuringGeneration"])
        self.assertEqual(validated["generationProvenance"], "origin-sealed")
        self.assertEqual(validated["generationProducerSHA256"], start["generationProducerSHA256"])
        self.assertEqual(validated["validationProducerSHA256"], start["generationProducerSHA256"])
        self.assertIsNone(validated["provenanceWarning"])
        complete_path = normal_rebase._preparation_origin_paths(output)[1]
        complete_path.write_text(json.dumps({**complete, "workers": 2}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "origin seal does not match"):
            normal_rebase._validate_preparation_reuse(self.root, cfg, "lean", prepared, [source])

    def test_idless_original_uses_existing_content_id_and_keeps_source_identity_evidence(self):
        source = self.photo("Various/gallery/Brielle Carter.jpg", b"original photo bytes")
        row = self.source_rows()[0]
        expected = "photo:pic_" + originals.content_id(source)
        self.assertEqual(row["photoId"], expected)
        self.assertEqual(row["standardName"], "various_pic_" + originals.content_id(source) + ".jpg")
        self.assertEqual(row["originalName"], "Brielle Carter.jpg")
        self.assertEqual(row["source"], "Various/gallery/Brielle Carter.jpg")
        self.assertEqual(row["idBasis"], "raw-content-sha1-8")

    def test_exact_id_and_sha_aliases_have_one_keeper_and_one_vote(self):
        angel = self.photo("Angels/angelica/gallery/angelica_image_123.jpg", b"same original")
        alias = self.photo("Various/gallery/various_image_123.jpg", b"same original")
        rows = self.source_rows()
        active, held, aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None,
        )
        self.assertEqual([row["source"] for row in active], [angel.relative_to(self.root).as_posix()])
        self.assertEqual(len(aliases), 1)
        self.assertEqual(aliases[0]["source"], alias.relative_to(self.root).as_posix())
        self.assertEqual(aliases[0]["canonicalSource"], angel.relative_to(self.root).as_posix())
        self.assertEqual(held, [])

    def test_download_filename_uses_same_platform_id_as_normal_import_before_classification(self):
        owner = self.photo("Potentials/Owner/gallery/owner_image_7513773271576418822.jpg", b"same original")
        incoming = self.photo(
            "Various/gallery/.facebook_1791423147099_7513773271576418822.jpg", b"same original",
        )
        rows = self.source_rows()
        incoming_row = next(row for row in rows if row["source"] == incoming.relative_to(self.root).as_posix())
        self.assertEqual(incoming_row["photoId"], "photo:image_7513773271576418822")
        self.assertEqual(incoming_row["standardName"], "various_image_7513773271576418822.jpg")
        self.assertEqual(incoming_row["idBasis"], "normalized-source-filename")
        active, held, aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None,
        )
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0]["photoId"], incoming_row["photoId"])
        self.assertIn(active[0]["source"], {
            owner.relative_to(self.root).as_posix(), incoming.relative_to(self.root).as_posix(),
        })
        self.assertEqual(len(aliases), 1)
        self.assertEqual(held, [])
        self.assertEqual(updates, {})

    def test_move_validation_rejects_changed_ids_and_case_insensitive_destination_collisions(self):
        move = {
            "photoId": "photo:image_123", "source": "Various/gallery/various_image_123.jpg",
            "destination": "Potentials/Owner/gallery/owner_image_123.jpg",
        }
        normal_rebase._validate_move_destinations([move])
        with self.assertRaisesRegex(ValueError, "destination changes the stable photo ID"):
            normal_rebase._validate_move_destinations([{**move, "photoId": "photo:pic_12345678"}])
        with self.assertRaisesRegex(ValueError, "destination collision"):
            normal_rebase._validate_move_destinations([
                move, {**move, "source": "Various/review/other_image_123.jpg",
                       "destination": move["destination"].upper()},
            ])

    def test_existing_exact_alias_target_requires_bound_evidence_and_unchanged_bytes(self):
        source = self.photo("Various/gallery/various_image_123.jpg", b"same original")
        destination = self.photo("Potentials/Owner/gallery/owner_image_123.jpg", b"same original")
        move = {
            "photoId": "photo:image_123", "source": source.relative_to(self.root).as_posix(),
            "destination": destination.relative_to(self.root).as_posix(),
            "sha256": metadata.content_sha256(source),
        }
        target = {
            "source": move["destination"], "sourceStatus": "exact-byte-alias",
            "canonicalSource": move["source"], "photoId": move["photoId"],
            "sourceHash": move["sha256"],
        }
        aliases = normal_rebase._exact_alias_targets([target], [move])
        with self.assertRaisesRegex(ValueError, "destination already exists"):
            normal_rebase.maintenance.validate_moves(self.root, [move])
        normal_rebase.maintenance.validate_moves(
            self.root, [move], exact_alias_targets=aliases,
        )
        stage = self.root / "_reports" / "alias-publication"
        selected = stage / pathlib.PurePosixPath(move["destination"])
        selected.parent.mkdir(parents=True)
        selected.write_bytes(b"selected prepared native")
        journal = stage.parent / "alias-journal.json"
        normal_rebase.normal_transaction.publish(
            self.root, stage, [move["source"]], journal=journal,
            bindings={}, profile="lean", run_id="alias-proof",
            expected_sources={move["source"]: move["sha256"], move["destination"]: move["sha256"]},
        )
        self.assertFalse(source.exists())
        self.assertEqual(destination.read_bytes(), selected.read_bytes())
        normal_rebase.normal_transaction.recover(self.root, journal, apply=True)
        self.assertEqual(source.read_bytes(), b"same original")
        self.assertEqual(destination.read_bytes(), b"same original")
        destination.write_bytes(b"changed target")
        with self.assertRaisesRegex(ValueError, "destination already exists"):
            normal_rebase.maintenance.validate_moves(
                self.root, [move], exact_alias_targets=aliases,
            )
        for field, value in (
            ("sourceStatus", "held"), ("canonicalSource", "Various/gallery/other.jpg"),
            ("photoId", "photo:image_999"), ("sourceHash", "0" * 64),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "verified exact alias"):
                normal_rebase._exact_alias_targets([{**target, field: value}], [move])

    def test_low_member_audit_recommends_without_removing_protected_or_unsplittable_gallery(self):
        from tools.art.likeness_library.policy import load_policy

        for category, person_protected, split_enabled, expected_move in (
            ("Sisters", False, False, False),
            ("Prospects", True, True, False),
            ("Prospects", False, False, False),
            ("Prospects", False, True, True),
        ):
            with self.subTest(category=category, protected=person_protected, split=split_enabled):
                policy = load_policy()
                policy["categoryPolicies"][category]["automaticSplitEnabled"] = split_enabled
                folder = f"{category}/Owner"
                source = folder + "/gallery/owner_image_123.jpg"
                move = {
                    "photoId": "photo:image_123", "source": source, "destination": source,
                    "reason": "single existing low-member audit", "auditOnly": True,
                }
                catalog = self.empty_catalog()
                catalog["people"]["owner"] = {"folder": folder, "protected": person_protected}
                photo = SimpleNamespace(name="owner_image_123.jpg", vec=np.array([0.0, 1.0]))
                space = SimpleNamespace(photos=[photo])
                core = {
                    "vector": np.array([1.0, 0.0]), "photoScores": {},
                    "corePhotoIds": [], "identityProtected": person_protected,
                }
                with mock.patch.object(
                    normal_rebase.normal_finish, "cores", return_value=({folder: core}, []),
                ), mock.patch.object(
                    normal_rebase.normal_finish, "evaluate_photo_consistency",
                    return_value={"decision": "review"},
                ):
                    checked, audit = normal_rebase.normal_finish.check_batch(
                        None, space, catalog, policy, [move],
                    )
                self.assertEqual(
                    checked[0]["destination"],
                    source.replace("/gallery/", "/review/") if expected_move else source,
                )
                self.assertEqual(len(audit["corrections"]), int(expected_move))
                self.assertEqual(len(audit["recommendations"]), int(not expected_move))

    def test_same_bytes_under_different_ids_preserve_ids_but_cast_one_core_vote(self):
        first = self.photo("Prospects/Owner/gallery/owner_image_124.jpg", b"one physical image")
        second = self.photo("Prospects/Owner/gallery/owner_image_125.jpg", b"one physical image")
        rows = self.source_rows()
        active, held, _aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None,
        )
        self.assertEqual(len(active), 1)
        self.assertEqual(
            {row["photoId"] for row in active + held},
            {"photo:image_124", "photo:image_125"},
        )
        self.assertEqual(active[0]["photoId"], "photo:image_124")
        self.assertEqual(held[0]["photoId"], "photo:image_125")
        self.assertIn("different stable ID", held[0]["reason"])
        self.assertEqual(held[0]["contentVoteCanonicalId"], active[0]["photoId"])
        api = self.stub_api([("Prospects", "Owner", first.parent.parent)])
        photo = api.Photo(
            self.root / pathlib.PurePosixPath(active[0]["source"]),
            "Prospects", "Owner", active[0]["sourceHash"],
            {"v": [1.0, 0.0], "faces": 1, "px": 100},
        )
        photo.name = active[0]["standardName"]
        space = api.Space([photo], {"minFace": 1})
        cores, _locked, _diagnostics = normal_rebase.reconciliation.frozen_identity_cores(
            space, self.empty_catalog(),
            photo_id_fn=metadata.photo_id_from_name,
            content_sha256_fn=metadata.content_sha256,
            policy={"categoryPolicies": {"Prospects": {
                "minimumUsablePhotosForOutlierActions": 3,
                "identityCoreMinimumSimilarity": 0.3,
            }}},
        )
        self.assertEqual(cores["Prospects/Owner"]["corePhotoIds"], ["photo:image_124"])
        self.assertEqual(first.read_bytes(), second.read_bytes())

        owner_a = self.photo("Angels/angelica/gallery/angelica_image_126.jpg", b"owner conflict")
        owner_b = self.photo("Sisters/SisterA/gallery/sistera_image_127.jpg", b"owner conflict")
        rows = self.source_rows()
        active, held, _aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None,
        )
        self.assertEqual(
            {row["photoId"] for row in held if row["photoId"] in {"photo:image_126", "photo:image_127"}},
            {"photo:image_126", "photo:image_127"},
        )
        self.assertTrue(all(
            "conflicting named-owner" in row["reason"]
            for row in held if row["photoId"] in {"photo:image_126", "photo:image_127"}
        ))

        anchored = self.photo("Angels/angelica/gallery/angelica_image_128.jpg", b"anchored conflict")
        selected = self.photo("Various/gallery/various_image_129.jpg", b"anchored conflict")
        catalog = self.empty_catalog()
        catalog["people"]["angelica"] = {
            "folder": "Angels/angelica", "identityAnchors": ["photo:image_128"],
        }
        cfg = {"photos": {"selected": "various_image_129_944x1104.png"}}
        active, held, _aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, self.source_rows(cfg), cfg, catalog, None,
        )
        self.assertFalse(any(
            row["photoId"] in {"photo:image_128", "photo:image_129"} for row in active
        ))
        self.assertEqual(
            {row["photoId"] for row in held if row["photoId"] in {"photo:image_128", "photo:image_129"}},
            {"photo:image_128", "photo:image_129"},
        )
        self.assertEqual(anchored.read_bytes(), selected.read_bytes())

    def test_conflicting_chosen_aliases_and_multiple_anchors_are_held(self):
        first = self.photo("Angels/angelica/gallery/angelica_image_555.jpg", b"same")
        second = self.photo("Prospects/Owner/gallery/owner_image_555.jpg", b"same")
        rows = self.source_rows()
        cfg = {"photos": {"first": "angelica_image_555_944x1104.png", "second": "owner_image_555_944x1104.png"}}
        active, held, _aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, cfg, self.empty_catalog(), None,
        )
        self.assertEqual(active, [])
        self.assertEqual({row["source"] for row in held}, {
            first.relative_to(self.root).as_posix(), second.relative_to(self.root).as_posix(),
        })
        rows = self.source_rows()
        catalog = self.empty_catalog()
        catalog["people"] = {
            "a": {"folder": "Angels/angelica", "identityAnchors": ["photo:image_555"]},
            "b": {"folder": "Prospects/Owner", "identityAnchors": ["photo:image_555"]},
        }
        active, held, _aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None,
        )
        self.assertEqual(active, [])
        self.assertEqual(len(held), 2)

    def test_unique_newest_incoming_replaces_one_catalog_bound_owner(self):
        current = self.photo("Angels/angelica/gallery/angelica_image_777.jpg", b"old native")
        incoming = self.photo("Various/gallery/various_image_777.jpg", b"replacement original")
        old_time = 1_700_000_000_000_000_000
        current.touch()
        incoming.touch()
        current_stat, incoming_stat = current.stat(), incoming.stat()
        import os
        os.utime(current, ns=(old_time, old_time))
        os.utime(incoming, ns=(old_time + 2_000_000, old_time + 2_000_000))
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_777"] = {
            "contentSha256": metadata.content_sha256(current), "protected": False,
        }
        rows = self.source_rows()
        active, held, _aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None,
        )
        self.assertEqual(set(updates), {"photo:image_777"})
        self.assertEqual(active[0]["source"], incoming.relative_to(self.root).as_posix())
        self.assertEqual(active[0]["updateOwner"], "Angels/angelica")
        self.assertEqual(active[0]["previousHash"], metadata.content_sha256(current))
        self.assertIn(current.relative_to(self.root).as_posix(), {row["source"] for row in held})

    def test_retained_original_in_various_is_not_a_new_replacement_or_voter(self):
        current = self.photo("Angels/angelica/gallery/angelica_image_777.jpg", b"prepared native")
        incoming = self.photo("Various/gallery/various_image_777.jpg", b"retained original")
        for protected in (False, True):
            with self.subTest(protected=protected):
                catalog = self.empty_catalog()
                catalog["photos"]["photo:image_777"] = {
                    "contentSha256": metadata.content_sha256(current), "protected": protected,
                }
                rows = self.source_rows()
                current_row = next(row for row in rows if row["group"] == "Angels")
                current_row.update({
                    "retainedManifest": "verified-retained-manifest.json",
                    "retainedSourceHash": metadata.content_sha256(incoming),
                })
                active, held, aliases, updates, _workflow = normal_rebase._classify_sources(
                    self.root, rows, {}, catalog, None,
                )
                self.assertEqual([row["source"] for row in active], [current.relative_to(self.root).as_posix()])
                self.assertEqual(len(held), 1)
                self.assertTrue(held[0]["retainedOriginalAlias"])
                self.assertEqual(held[0]["selectedSource"], current_row["source"])
                self.assertEqual(aliases, [])
                self.assertEqual(updates, {})
                self.assertEqual(incoming.read_bytes(), b"retained original")

    def test_prepared_greta_style_alias_in_another_owner_is_archived_before_scoring(self):
        current = self.photo("Models/Greta/gallery/greta_image_777.jpg", b"prepared")
        raw = self.photo("Potentials/Florence/gallery/florence_image_777.jpg", b"raw")
        os.utime(raw, ns=(1_800_000_000_000_000_000,) * 2)
        rows = self.source_rows()
        current_row = next(row for row in rows if row["group"] == "Models")
        current_row.update(retainedManifest="verified-fixture", retainedSourceHash=metadata.content_sha256(raw))
        active, held, _aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None, archive_collisions=True,
        )
        self.assertEqual([row["source"] for row in active], [current.relative_to(self.root).as_posix()])
        self.assertEqual((held, updates), ([], {}))
        archives = normal_rebase._duplicate_archives(self.root, rows, "fixture")
        self.assertEqual(archives[raw.relative_to(self.root).as_posix()]["reason"], "verified retained raw original")
        self.assertTrue(raw.exists())

    def test_newest_generic_edit_routes_to_vacated_path_and_archive_undo_preserves_dates(self):
        from tools.art.likeness_library import maintenance, normal_transaction
        from tools.workflows import comfy_workflows as cw

        old = self.photo("Models/Owner/gallery/owner_image_777.jpg", b"old owner")
        copy = self.photo("Prospects/Other/gallery/other_image_777.jpg", b"old owner")
        edit = self.photo("Various/gallery/image_777.jpg", b"new edit")
        for i, path in enumerate((old, copy, edit)):
            os.utime(path, ns=(1_700_000_000_000_000_000 + i * 1_000_000_000,) * 2)
        def relative(path):
            return path.relative_to(self.root).as_posix()
        rows = self.source_rows()
        catalog = self.empty_catalog()
        active, held, _aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        self.assertEqual((held, updates), ([], {}))
        self.assertEqual([row["source"] for row in active], [relative(edit)])
        archives = normal_rebase._duplicate_archives(self.root, rows, "fixture")
        self.assertEqual(set(archives), {relative(old), relative(copy)})
        self.assertEqual(len({row["destination"] for row in archives.values()}), 2)
        move = {
            "photoId": "photo:image_777", "source": relative(edit),
            "destination": relative(old), "sha256": metadata.content_sha256(edit),
        }
        with self.assertRaisesRegex(ValueError, "destination already exists"):
            maintenance.validate_moves(self.root, [move])
        maintenance.validate_moves(self.root, [move], duplicate_archives=archives)
        stage = self.root / "_reports" / "fixture" / "publication"
        published, _, removed = normal_products.stage(
            self.root, stage, [move], None, profile="fast", photos=[], cfg={}, catalog=catalog,
            policy=normal_rebase.load_policy(), archives=archives,
        )
        self.assertEqual(sum(bool(row.get("duplicateArchive")) for row in published), 2)
        journal = stage.parent / "journal.json"
        sources = {row["source"]: row["sourceHash"] for row in rows}
        dates = {row["source"]: row["collisionModifiedNs"] for row in rows}
        os.utime(edit, ns=(dates[relative(edit)] + 2_000_000_000,) * 2)
        with self.assertRaisesRegex(ValueError, "collision date changed"):
            normal_transaction.publish(
                self.root, stage, sorted(set(sources) | set(removed)), journal=journal,
                bindings={}, profile="fast", run_id="fixture", expected_sources={**sources, **removed},
                expected_modified_ns=dates,
            )
        os.utime(edit, ns=(dates[relative(edit)],) * 2)
        normal_transaction.publish(
            self.root, stage, sorted(set(sources) | set(removed)), journal=journal,
            bindings={}, profile="fast", run_id="fixture", expected_sources={**sources, **removed},
            expected_modified_ns=dates,
        )
        self.assertEqual(old.read_bytes(), b"new edit")
        self.assertFalse(edit.exists())
        self.assertFalse(copy.exists())
        for row in archives.values():
            saved = self.root / row["destination"]
            self.assertEqual(saved.read_bytes(), b"old owner")
            self.assertEqual(saved.stat().st_mtime_ns, dates[row["source"]])
        self.assertEqual([group for group, *_ in cw.photo_folders({}, self.root) if group == "_duplicates"], [])
        normal_transaction.recover(self.root, journal, apply=True)
        for source, digest in sources.items():
            self.assertEqual(metadata.content_sha256(self.root / source), digest)
            self.assertEqual((self.root / source).stat().st_mtime_ns, dates[source])
        self.assertTrue(all(not (self.root / row["destination"]).exists() for row in archives.values()))

    def test_pool_duplicates_and_measured_no_face_publish_as_distinct_recoverable_dispositions(self):
        from tools.art.likeness_library import normal_transaction, retained_preparation

        keeper = self.photo("Angels/Ava/gallery/ava_image_901.jpg", b"existing cast original")
        copy = self.photo("Various/gallery/image_902.jpg", keeper.read_bytes())
        no_face = self.photo("Various/gallery/image_903.jpg", b"decoded without a face")
        unknown = self.photo("Various/gallery/image_904.jpg", b"read or cache failure")
        workflow = self.photo("Various/review/image_905.jpg", b"workflow-selected no face")
        relative = lambda path: path.relative_to(self.root).as_posix()
        retained = self.photo("fixture-recipe/original.jpg", no_face.read_bytes())
        detail = self.photo("fixture-recipe/detail.html", b"<html><body></body></html>")
        thumb = self.photo("fixture-recipe/thumb.jpg", b"thumbnail")
        retained_preparation.stage_photo(
            self.root, relative(no_face), retained.parent, {
                "source": relative(no_face), "photoId": "photo:image_903",
                "sourceSha256": metadata.content_sha256(retained), "retained": retained.name,
                "detail": detail.name, "detailSha256": metadata.content_sha256(detail),
                "sourceScope": {"matchingDomain": "general"},
                "processing": {"final": "control"},
                "variants": {"control": {
                    "path": retained.name, "sha256": metadata.content_sha256(retained),
                    "thumbnail": thumb.name, "thumbnailSha256": metadata.content_sha256(thumb),
                }},
            }, recipe={"id": "test"}, storage_mode="lean",
        )
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_903"] = {"contentSha256": metadata.content_sha256(no_face), "protected": False}
        rows = self.source_rows()
        active, _held, _aliases, _updates, _workflow_ids = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        for row in active:
            row.setdefault("sourceStatus", "eligible")
        archives = normal_rebase._duplicate_archives(self.root, rows, "fixture")
        self.assertEqual(list(archives), [relative(copy)])
        self.assertEqual(archives[relative(copy)]["selectedPhotoId"], "photo:image_901")
        measurement = {
            relative(path): ("unused", data) for path, data in (
                (no_face, {"faces": 0, "t": 0.5}), (unknown, {"faces": 0}),
                (workflow, {"faces": 0, "t": 0.5}),
            )
        }
        junk = normal_rebase._no_face_dispositions(
            self.root, active, measurement, catalog, {"photo:image_905"}, "_junk",
        )
        self.assertEqual(list(junk), [relative(no_face)])
        self.assertTrue(all(path.is_file() for path in (keeper, copy, no_face, unknown, workflow)))
        stage = self.root / "_reports" / "fixture" / "publication"
        published, _, removed = normal_products.stage(
            self.root, stage, [], None, profile="fast", photos=[], cfg={}, catalog=catalog,
            policy=normal_rebase.load_policy(), archives=archives, junk=junk,
        )
        journal = stage.parent / "journal.json"
        normal_transaction.publish(
            self.root, stage, sorted(set(archives) | set(junk) | set(removed)), journal=journal,
            bindings={}, profile="fast", run_id="fixture",
            expected_sources={row["source"]: row["sourceHash"] for row in rows},
        )
        normal_transaction.verify(self.root, journal)
        self.assertEqual(sum(bool(row.get("duplicateArchive")) for row in published), 1)
        self.assertEqual(sum(bool(row.get("junkDisposition")) for row in published), 1)
        for path, record, prefix in ((copy, archives[relative(copy)], "_duplicates"), (no_face, junk[relative(no_face)], "_junk")):
            self.assertFalse(path.exists())
            archived = self.root / record["destination"]
            self.assertTrue(archived.is_relative_to(self.root / prefix))
            self.assertEqual(metadata.content_sha256(archived), record["sha256"])
        self.assertTrue(all(path.is_file() for path in (keeper, unknown, workflow)))
        self.assertIsNotNone(retained_preparation.verify_link(self.root, self.root / junk[relative(no_face)]["destination"]))
        normal_transaction.recover(self.root, journal, apply=True)
        self.assertTrue(all(path.is_file() for path in (keeper, copy, no_face, unknown, workflow)))
        self.assertIsNotNone(retained_preparation.verify_link(self.root, no_face))
        for disposition in (archives[relative(copy)], junk[relative(no_face)]):
            self.assertFalse((self.root / disposition["destination"]).exists())

    def test_every_identical_copy_is_archived_and_its_catalogue_membership_retires(self):
        from tools.art.likeness_library import normal_transaction

        keeper = self.photo("Potentials/Florence/gallery/florence_image_801.jpg", b"same bytes")
        named_copy = self.photo("Potentials/Florence/gallery/florence_image_802.jpg", b"same bytes")
        review_copy = self.photo("Various/review/various_image_803.jpg", b"same bytes")
        relative = lambda path: path.relative_to(self.root).as_posix()  # noqa: E731
        owner = "person_" + "f" * 32
        catalog = self.empty_catalog()
        catalog["people"][owner] = {
            "id": owner, "displayName": "Florence", "folder": "Potentials/Florence",
            "folderHistory": [], "identityAnchors": [],
        }
        for path in (keeper, named_copy, review_copy):
            catalog["photos"][metadata.photo_id_from_name(path.name)] = {
                "contentSha256": metadata.content_sha256(path), "protected": False,
                **({"membership": {"personId": owner, "groupId": None, "status": "supported",
                                   "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64}}
                   if path is not review_copy else {}),
            }
        catalog["actions"].append({"id": "action_" + "b" * 32, "timestamp": "2026-11-22T00:00:00Z",
                                   "actor": "user", "type": "sent-to-review",
                                   "destination": relative(review_copy),
                                   "photoIds": [metadata.photo_id_from_name(review_copy.name)]})
        metadata.validate_catalog(catalog)
        rows = self.source_rows()
        active, held, *_ = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        # Item (a): catalogued, user-touched and named-Gallery copies are all archived.
        self.assertEqual([row["source"] for row in active], [relative(keeper)])
        self.assertEqual(held, [])
        archives = normal_rebase._duplicate_archives(self.root, rows, "fixture")
        self.assertEqual(set(archives), {relative(named_copy), relative(review_copy)})
        self.assertTrue(all(row["selectedSource"] == relative(keeper) for row in archives.values()))
        legacy, legacy_held, *_ = normal_rebase._classify_sources(
            self.root, self.source_rows(), {}, catalog, None, archive_collisions=False,
        )
        self.assertEqual(len(legacy_held), 2)
        stage = self.root / "_reports" / "fixture" / "publication"
        published, updated, removed = normal_products.stage(
            self.root, stage, [], None, profile="fast", photos=[], cfg={}, catalog=catalog,
            policy=normal_rebase.load_policy(), archives=archives,
        )
        self.assertEqual(sum(bool(row.get("duplicateArchive")) for row in published), 2)
        copy_id = metadata.photo_id_from_name(named_copy.name)
        self.assertNotIn("membership", updated["photos"][copy_id])
        self.assertIn("membership", updated["photos"][metadata.photo_id_from_name(keeper.name)])
        journal = stage.parent / "journal.json"
        normal_transaction.publish(
            self.root, stage, sorted(set(archives) | set(removed)), journal=journal,
            bindings={}, profile="fast", run_id="fixture",
            expected_sources={row["source"]: row["sourceHash"] for row in rows},
        )
        self.assertTrue(keeper.is_file())
        self.assertFalse(named_copy.exists() or review_copy.exists())
        normal_transaction.recover(self.root, journal, apply=True)
        self.assertTrue(named_copy.is_file() and review_copy.is_file())

    def test_anchored_or_protected_only_copies_stay_held_non_voters(self):
        keeper = self.photo("Various/gallery/various_image_811.jpg", b"cast bytes")
        cast_copy = self.photo("Angels/Ava/gallery/ava_image_812.jpg", b"cast bytes")
        relative = lambda path: path.relative_to(self.root).as_posix()  # noqa: E731
        cfg = {"photos": {"Ava": keeper.name}}
        rows = self.source_rows(cfg)
        active, held, *_ = normal_rebase._classify_sources(
            self.root, rows, cfg, self.empty_catalog(), None, archive_collisions=True,
        )
        # A chosen Various keeper cannot strip the only copy from a protected cast Gallery.
        self.assertEqual([row["source"] for row in active], [relative(keeper)])
        self.assertEqual([row["source"] for row in held], [relative(cast_copy)])
        self.assertEqual(held[0]["sourceStatus"], "same-content-nonvoting")
        self.assertEqual(normal_rebase._duplicate_archives(self.root, rows, "fixture"), {})
        keeper.unlink()
        cast_copy.unlink()
        first = self.photo("Potentials/Gwen/gallery/gwen_image_821.jpg", b"anchored bytes")
        anchored = self.photo("Potentials/Gwen/gallery/gwen_image_822.jpg", b"anchored bytes")
        person = "person_" + "a" * 32
        catalog = self.empty_catalog()
        catalog["people"][person] = {
            "id": person, "displayName": "Gwen", "folder": "Potentials/Gwen",
            "folderHistory": [], "identityAnchors": [metadata.photo_id_from_name(anchored.name)],
        }
        rows = self.source_rows()
        active, held, *_ = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        self.assertEqual([row["source"] for row in active], [relative(first)])
        self.assertEqual([(row["source"], row["sourceStatus"]) for row in held],
                         [(relative(anchored), "same-content-nonvoting")])
        self.assertEqual(normal_rebase._duplicate_archives(self.root, rows, "fixture"), {})

    def test_dominant_face_photo_matches_without_reference_vote_and_ambiguous_face_is_held(self):
        from tools.art.likeness_library.reconciliation import plan_reconciliation

        paths = [
            self.photo("Prospects/Owner/gallery/owner_image_301.jpg", b"reference 1"),
            self.photo("Prospects/Owner/gallery/owner_image_302.jpg", b"reference 2"),
            self.photo("Various/gallery/various_image_303.jpg", b"dominant"),
            self.photo("Various/gallery/various_image_304.jpg", b"two people"),
        ]
        measurements = {
            b"reference 1": {"v": [1., .1], "faces": 1, "px": 1000},
            b"reference 2": {"v": [1., -.1], "faces": 1, "px": 1000},
            b"dominant": {"v": [1., 0.], "faces": 2, "f2": .4, "px": 900, "box": [.3, .2, .2, .25]},
            b"two people": {"v": [1., 0.], "faces": 2, "f2": .7, "px": 900, "box": [.3, .2, .2, .25]},
        }
        api = self.stub_api([
            ("Prospects", "Owner", self.root / "Prospects" / "Owner"), ("Various", "Various", self.root / "Various"),
        ])
        base_space = api.Space

        class FixtureSpace(base_space):
            def __init__(self, photos, settings, mean=None):
                super().__init__(photos, settings, mean=np.zeros(2))

        api.Space = FixtureSpace
        api.plan_reconciliation = plan_reconciliation
        api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        metadata.save_catalog(self.empty_catalog(), self.root / ".likeness-library.json")
        dominant_id, ambiguous_id = (metadata.photo_id_from_name(path.name) for path in paths[2:])
        with mock.patch.object(normal_rebase, "_infer", side_effect=lambda _api, _cache, _embed, path, **_kw: (
                metadata.content_sha256(path), {**measurements[pathlib.Path(path).read_bytes()], "t": "fixture"},
        )), mock.patch.object(normal_rebase, "_fragment_evidence", return_value={}), \
                mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}), \
                mock.patch.object(normal_rebase.normal_finish, "check_batch",
                                  side_effect=lambda _api, _space, _catalog, _policy, moves, **_kw: (
                                      list(moves), {"passCount": 1, "frozenRivals": {}, "corrections": []},
                                  )), \
                mock.patch.object(normal_rebase.maintenance, "_validate_permissions"):
            report, *_ = normal_rebase._plan(self.root, "fast", "dominant-fixture", api=api)
        decisions = {row["photoId"]: row for row in report["assignments"] + report["held"]}
        dominant = decisions[dominant_id]
        self.assertEqual(dominant["destination"], "Prospects/Owner")
        self.assertFalse(dominant["referenceEligible"])
        self.assertEqual(dominant["faceQuality"]["class"], "dominant-face")
        self.assertNotIn(dominant_id, {
            pid for snapshot in report["referenceSnapshots"].values()
            for ids in snapshot["photoIds"].values() for pid in ids
        })
        move = next(row for row in report["moves"] if row["photoId"] == dominant_id)
        self.assertEqual(move["faceQuality"]["class"], "dominant-face")
        self.assertFalse(move["referenceEligible"])
        ambiguous = decisions[ambiguous_id]
        self.assertEqual(ambiguous["reviewDestination"], "Various/review")
        self.assertFalse(ambiguous["referenceEligible"])
        self.assertIn("second face is at least 50%", ambiguous["reason"])
        self.assertEqual(ambiguous["faceQuality"]["class"], "multi-face-held")

    def test_explicit_review_action_is_bound_to_its_path_and_respects_undo(self):
        action = {"id": "set-review", "actor": "user", "type": "sent-to-review",
                  "destination": "Sisters/Owner/review/owner_image_901.jpg", "photoIds": ["photo:image_901"]}
        self.assertEqual(
            normal_rebase._explicit_review_placements({"actions": [action]}),
            {("photo:image_901", action["destination"])},
        )
        self.assertEqual(
            normal_rebase._explicit_review_placements(
                {"actions": [action, {"type": "action-undone", "undoes": action["id"]}]},
            ), set(),
        )

    def test_time_tie_is_resolved_and_a_new_edit_does_not_displace_protected_gallery(self):
        old = self.photo("Angels/Ava/gallery/ava_image_777.jpg", b"cast original")
        edit = self.photo("Various/gallery/image_777.jpg", b"edited bytes")
        lower = self.photo("Models/Other/gallery/other_image_888.jpg", b"lower original")
        new_lower = self.photo("Various/gallery/image_888.jpg", b"other edit")
        base = 1_700_000_000_000_000_000
        for path in (old, lower, new_lower):
            os.utime(path, ns=(base, base))
        os.utime(edit, ns=(base + 1_000_000_000,) * 2)
        rows = self.source_rows()
        active, held, *_ = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None, archive_collisions=True,
        )
        self.assertEqual(held, [])
        self.assertEqual({row["source"] for row in active}, {
            old.relative_to(self.root).as_posix(), lower.relative_to(self.root).as_posix(),
        })
        self.assertIn("tied", active[1]["collisionRule"])
        self.assertEqual(len(normal_rebase._duplicate_archives(self.root, rows, "fixture")), 2)

    def test_two_protected_owners_keep_the_bound_photo_and_archive_the_other(self):
        old = self.photo("Angels/Ava/gallery/ava_image_777.jpg", b"cast original")
        winner = self.photo("Sisters/Bea/gallery/bea_image_777.jpg", b"different cast original")
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_777"] = {
            "contentSha256": metadata.content_sha256(winner), "protected": False,
        }
        rows = self.source_rows()
        active, held, *_ = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None, archive_collisions=True,
        )
        self.assertEqual([row["source"] for row in active], [winner.relative_to(self.root).as_posix()])
        self.assertEqual(held, [])
        self.assertIn("protected Gallery keeper", active[0]["collisionRule"])
        archives = normal_rebase._duplicate_archives(self.root, rows, "fixture")
        self.assertEqual(set(archives), {old.relative_to(self.root).as_posix()})
        self.assertEqual(normal_rebase._unresolved_duplicate_ids(rows, archives), [])

    def test_archived_prepared_loser_keeps_verified_lineage_when_winner_reuses_path(self):
        from tools.art.likeness_library import normal_history, normal_transaction, retained_preparation

        old = self.photo("Models/Owner/gallery/owner_image_777.jpg", b"prepared")
        edit = self.photo("Various/gallery/image_777.jpg", b"edited bytes")
        os.utime(old, ns=(1_700_000_000_000_000_000,) * 2)
        os.utime(edit, ns=(1_700_000_001_000_000_000,) * 2)
        old_relative = old.relative_to(self.root).as_posix()
        edit_relative = edit.relative_to(self.root).as_posix()
        original = self.photo("recipe/original.jpg", b"original")
        native = self.photo("recipe/native.png", b"prepared")
        detail = self.photo("recipe/detail.html", b"<html><body></body></html>")
        thumb = self.photo("recipe/thumb.jpg", b"thumbnail")
        retained_preparation.stage_photo(
            self.root, old_relative, native.parent, {
                "source": old_relative, "photoId": "photo:image_777",
                "sourceSha256": metadata.content_sha256(original), "retained": original.name,
                "detail": detail.name, "detailSha256": metadata.content_sha256(detail),
                "sourceScope": {"matchingDomain": "general"},
                "processing": {"final": "composition"},
                "variants": {"composition": {
                    "path": native.name, "sha256": metadata.content_sha256(native),
                    "thumbnail": thumb.name, "thumbnailSha256": metadata.content_sha256(thumb),
                }},
            }, recipe={"id": "test"}, storage_mode="lean",
        )
        self.assertIsNotNone(retained_preparation.verify_link(self.root, old))
        rows = self.source_rows()
        catalog = self.empty_catalog()
        normal_rebase._classify_sources(self.root, rows, {}, catalog, None, archive_collisions=True)
        archives = normal_rebase._duplicate_archives(self.root, rows, "fixture")
        stage = self.root / "_reports" / "fixture" / "publication"
        _published, _, removed = normal_products.stage(
            self.root, stage, [{
                "photoId": "photo:image_777", "source": edit_relative,
                "destination": old_relative, "sha256": metadata.content_sha256(edit),
            }], None, profile="fast", photos=[], cfg={}, catalog=catalog,
            policy=normal_rebase.load_policy(), archives=archives,
        )
        journal = stage.parent / "journal.json"
        normal_transaction.publish(
            self.root, stage, [old_relative, edit_relative, *removed], journal=journal,
            bindings={}, profile="fast", run_id="fixture",
        )
        archived = self.root / archives[old_relative]["destination"]
        link = retained_preparation.verify_link(self.root, archived, "photo:image_777")
        self.assertIsNotNone(link)
        self.assertEqual(link["sourceSha256"], metadata.content_sha256(original))
        self.assertIsNone(retained_preparation.verify_link(self.root, old))
        self.assertIn(archived.as_uri(), normal_history.render(self.root))
        normal_transaction.recover(self.root, journal, apply=True)
        self.assertIsNotNone(retained_preparation.verify_link(self.root, old))
        self.assertFalse(archived.exists())

    def test_bound_incoming_replacement_is_not_an_exact_alias(self):
        current = self.photo("Angels/angelica/gallery/angelica_image_777.jpg", b"old native")
        incoming = self.photo("Various/gallery/various_image_777.jpg", b"replacement original")
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_777"] = {
            "contentSha256": metadata.content_sha256(current), "protected": False,
        }
        rows = self.source_rows()
        current_row = next(row for row in rows if row["group"] == "Angels")
        current_row.update({
            "retainedManifest": "verified-retained-manifest.json",
            "retainedSourceHash": "0" * 64,
        })
        _active, _held, _aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None,
        )
        selected = updates["photo:image_777"]
        move = {
            "photoId": selected["photoId"], "source": selected["source"],
            "destination": selected["previousSource"], "sha256": selected["sourceHash"],
        }
        self.assertEqual(normal_rebase._exact_alias_targets(rows, [move], updates=updates), {})
        for field, value in (
            ("source", "Various/gallery/unbound_image_777.jpg"),
            ("destination", "Angels/other/gallery/other_image_777.jpg"),
            ("sha256", "0" * 64),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "bound incoming replacement"):
                normal_rebase._exact_alias_targets(rows, [{**move, field: value}], updates=updates)
        with self.assertRaisesRegex(ValueError, "bound incoming replacement"):
            normal_rebase._exact_alias_targets(
                rows, [move], updates={move["photoId"]: {**selected, "previousHash": "0" * 64}},
            )

    def test_incoming_time_tie_and_true_photo_lock_block_version_choice(self):
        current = self.photo("Angels/angelica/gallery/angelica_image_888.jpg", b"current")
        first = self.photo("Various/gallery/various-a_image_888.jpg", b"replacement-a")
        second = self.photo("Various/gallery/various-b_image_888.jpg", b"replacement-b")
        import os
        stamp = 1_700_000_000_000_000_000
        os.utime(first, ns=(stamp, stamp))
        os.utime(second, ns=(stamp, stamp))
        catalog = self.empty_catalog()
        catalog["photos"]["photo:image_888"] = {
            "contentSha256": metadata.content_sha256(current), "protected": False,
        }
        rows = self.source_rows()
        active, held, _aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None,
        )
        self.assertEqual(active, [])
        self.assertEqual(updates, {})
        self.assertTrue(all("tie" in row["reason"] for row in held))
        os.utime(second, ns=(stamp + 2_000_000, stamp + 2_000_000))
        catalog["photos"]["photo:image_888"]["protected"] = True
        rows = self.source_rows()
        active, held, _aliases, updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, catalog, None,
        )
        self.assertEqual(active, [])
        self.assertEqual(updates, {})
        self.assertTrue(all("lock" in row["reason"] for row in held))

    def test_short_generated_id_collision_stays_held(self):
        first = self.photo("Various/gallery/first custom.jpg", b"first")
        second = self.photo("Various/gallery/second custom.jpg", b"second")
        with mock.patch.object(originals, "content_id", return_value="deadbeef"):
            rows = self.source_rows()
        self.assertNotEqual(metadata.content_sha256(first), metadata.content_sha256(second))
        active, held, _aliases, _updates, _workflow = normal_rebase._classify_sources(
            self.root, rows, {}, self.empty_catalog(), None,
        )
        self.assertEqual(active, [])
        self.assertEqual(len(held), 2)
        self.assertTrue(all("short content-derived ID collision" in row["reason"] for row in held))

    def test_stable_viewer_gate_requires_only_normal_gallery_overview_review_history(self):
        paths = []
        for name in sorted(normal_rebase.REQUIRED_VIEWERS):
            path = self.root / name
            path.write_text("<html><body>stable page</body></html>", encoding="utf-8")
            paths.append(path)
        self.assertEqual(set(normal_rebase._validate_stable_viewers(paths)), {str(path) for path in paths})
        paths[0].unlink()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            normal_rebase._validate_stable_viewers(paths)

    def test_receipt_binds_lazy_preparation_and_transaction_helpers(self):
        from tools.art import library_backup, likeness
        from tools.art.likeness_library import clean_preparation

        bindings = normal_rebase._bindings(likeness, {}, {"version": "fixture"})
        self.assertEqual(
            bindings["clean_preparation.py"],
            metadata.content_sha256(pathlib.Path(clean_preparation.__file__)),
        )
        self.assertEqual(
            bindings["library_backup.py"],
            metadata.content_sha256(pathlib.Path(library_backup.__file__)),
        )

    def test_receipt_uses_configured_root_local_reports_directory(self):
        default_receipt = normal_rebase._receipt_path(
            self.root, "default", {}, preview=True,
        )
        self.assertEqual(default_receipt, self.root / "_reports" / "runs" / "normal-rebase-default-preview.json")
        receipt = normal_rebase._receipt_path(
            self.root, "fixture", {"storageRoots": {"reports": "run-reports"}},
            preview=True,
        )
        self.assertEqual(
            receipt,
            self.root / "run-reports" / "runs" / "normal-rebase-fixture-preview.json",
        )
        self.assertEqual(
            receipt.relative_to(self.root).parts[:1],
            ("run-reports",),
        )

    def test_apply_requires_matching_preview_receipt_and_bindings(self):
        receipt_path = self.root / "preview.json"
        preview = {
            "kind": "normal-rebase-preview", "schemaVersion": 1, "status": "preview",
            "root": str(self.root), "runId": "fixture", "profile": "lean",
            "implementationSHA256": metadata.content_sha256(
                pathlib.Path(normal_rebase.__file__),
            ),
            "bindings": {"policy": "fixture"}, "plan": {"sourceHashes": {}},
        }
        receipt_path.write_text(json.dumps(preview), encoding="utf-8")
        plan = normal_rebase._preview_for_apply(
            self.root, receipt_path, "fixture", "lean", {"policy": "fixture"},
        )
        self.assertEqual(plan, preview["plan"])
        with self.assertRaisesRegex(ValueError, "run-id/profile"):
            normal_rebase._preview_for_apply(
                self.root, receipt_path, "fixture", "fast", {"policy": "fixture"},
            )

    def test_preparation_workers_are_passed_and_failures_propagate(self):
        source = self.photo("Various/gallery/image_4.jpg", b"fixture")
        row = {"source": source.relative_to(self.root).as_posix()}
        native = self.root / "native.jpg"
        preparation = SimpleNamespace(
            models=SimpleNamespace(offline=contextlib.nullcontext),
            machine_tuning=machine_tuning,
            available_memory_gb=mock.Mock(return_value=12),
            publish=mock.Mock(return_value=0),
            verify=mock.Mock(return_value={"photos": [row]}),
        )
        with mock.patch.dict("sys.modules", {"image_preparation": preparation}), \
                mock.patch("tools.art.likeness_library.clean_preparation.selected_path", return_value=native):
            normal_products.prepare(self.root, self.root / "run", [source], "lean", workers=3)
            self.assertEqual(preparation.publish.call_args.kwargs["workers"], 3)
            preparation.publish.side_effect = OSError("worker failed")
            with self.assertRaisesRegex(OSError, "worker failed"):
                normal_products.prepare(self.root, self.root / "other", [source], "lean", workers=2)
            with self.assertRaisesRegex(ValueError, "workers must be"):
                normal_products.prepare(self.root, self.root / "invalid", [source], "lean", workers=0)
            preparation.available_memory_gb.return_value = 4
            with self.assertRaisesRegex(ValueError, "require at least 7 GiB"):
                normal_products.prepare(self.root, self.root / "low-memory", [source], "lean", workers=2)
            preparation.available_memory_gb.return_value = None
            with self.assertRaisesRegex(ValueError, "observed unavailable"):
                normal_products.prepare(self.root, self.root / "unknown-memory", [source], "lean", workers=2)

    def test_apply_rejects_changed_preparation_worker_request(self):
        api = self.stub_api([])
        with self.assertRaisesRegex(ValueError, "worker request differs from preview"):
            normal_rebase._plan(
                self.root, "lean", "fixture", api=api,
                reuse_plan={"preparationWorkersRequested": 3}, preparation_workers=2,
            )
        self.assertIsNone(normal_rebase._parser().parse_args([]).preparation_workers)
        self.assertEqual(
            normal_rebase._parser().parse_args(["--preparation-workers", "3"]).preparation_workers, 3,
        )

    def test_named_cohesion_flags_red_members_and_registry_round_trips(self):
        from tools.art.likeness_library import named_intake

        def photo(*vector):
            return SimpleNamespace(vec=np.asarray(vector, dtype=float) / np.linalg.norm(vector))

        raw = {f"Prospects/Fia/gallery/fia_image_{i}.jpg": photo(*v)
               for i, v in enumerate(((1, 0, 0), (1, .1, 0), (1, 0, .1), (0, 0, 1)), start=1)}
        active = [{"photoId": f"photo:image_{i}", "source": s} for i, s in enumerate(raw, start=1)]
        report = normal_rebase._named_cohesion({"Fia"}, active, [], raw, normal_rebase.load_policy())
        self.assertEqual(report[0]["identity"], "Prospects/Fia")
        self.assertEqual([row["photoId"] for row in report[0]["possibleMixups"]], ["photo:image_4"])
        self.assertEqual(normal_rebase._named_cohesion(set(), active, [], raw, normal_rebase.load_policy()), [])

    def test_named_identities_are_marked_in_a_local_catalogue_and_force_release_by_category(self):
        from tools.art.likeness_library import named_intake

        sandbox_root = self.root.parent / "u" / "Sovereign Territories Sandbox" / "Working"
        sandbox_root.mkdir(parents=True)
        git_before = metadata.CATALOG_PATH.read_bytes()
        path, marked = named_intake.mark(sandbox_root, [
            {"source": "Various/Fia Hadley", "destination": "Potentials/Fia Hadley"},
            {"source": "Various/Ava", "destination": "Angels/Ava"},
        ])
        self.assertEqual(path, sandbox_root / ".likeness-library.json")
        self.assertEqual(marked, ["Potentials/Fia Hadley"])
        self.assertEqual(metadata.CATALOG_PATH.read_bytes(), git_before)
        catalog = metadata.load_catalog(path)
        person = next(p for p in catalog["people"].values() if p["folder"] == "Potentials/Fia Hadley")
        self.assertEqual(person["namedIntake"]["sourceFolder"], "Various/Fia Hadley")
        person["folderHistory"].append(person["folder"])
        person["folder"] = "Prospects/Fia Hadley"
        self.assertEqual(named_intake.named_folders(catalog), {"Prospects/Fia Hadley"})
        self.assertEqual(named_intake.named_folders(catalog, ["Prospects"]), set())
        named_intake.mark(sandbox_root, [{"source": "Various/Fia Hadley", "destination": "Potentials/Fia Hadley"}])
        again = metadata.load_catalog(path)
        self.assertEqual(sum(1 for p in again["people"].values() if p.get("namedIntake")), 1)

    def test_moved_workflow_photo_proposes_best_remaining_gallery_photo(self):
        def photo(*vector):
            return SimpleNamespace(
                vec=np.asarray(vector, dtype=float) / np.linalg.norm(vector),
                faces=1, f2=0., usable=lambda _minimum: True,
            )

        raw = {
            "Angels/A/gallery/a_image_1.jpg": photo(1, 0, 0),
            "Angels/A/gallery/a_image_2.jpg": photo(1, .1, 0),
            "Angels/A/gallery/a_image_3.jpg": photo(1, .6, 0),
            "Various/gallery/x_image_4.jpg": photo(0, 1, 0),
        }
        active = [{"photoId": f"photo:image_{index}", "source": source}
                  for index, source in enumerate(raw, start=1)]
        moves = [{"photoId": "photo:image_1", "source": "Angels/A/gallery/a_image_1.jpg",
                  "destination": "Potentials/P/review/p_image_1.jpg"}]
        proposals = normal_rebase._workflow_replacement_proposals(
            {"photo:image_1", "photo:image_4"}, active, moves, raw, settings={"minFace": 0, "multiFace": .2},
        )
        self.assertEqual(len(proposals), 1)
        self.assertEqual(proposals[0]["identity"], "Angels/A")
        self.assertEqual(proposals[0]["replacement"]["photoId"], "photo:image_2")
        self.assertFalse(proposals[0]["configurationChanged"])
        renamed = [{**moves[0], "destination": "Angels/A/gallery/a_image_1_new.jpg"}]
        proposals = normal_rebase._workflow_replacement_proposals(
            {"photo:image_1"}, active, renamed, raw, settings={"minFace": 0, "multiFace": .2},
        )
        self.assertEqual(proposals[0]["replacement"]["photoId"], "photo:image_1")
        self.assertEqual(proposals[0]["replacement"]["finalPath"], renamed[0]["destination"])

    def test_workflow_replacement_skips_unusable_photos_and_reports_empty_gallery(self):
        source = "Angels/A/gallery/a_image_1.jpg"
        survivor = "Angels/A/gallery/a_image_2.jpg"
        moved = [{"photoId": "photo:image_1", "source": source,
                  "destination": "Potentials/P/review/p_image_1.jpg"}]
        active = [{"photoId": "photo:image_1", "source": source},
                  {"photoId": "photo:image_2", "source": survivor}]
        good = SimpleNamespace(vec=np.array([1., 0.]), faces=1, f2=0., usable=lambda _: True)
        multi = SimpleNamespace(vec=np.array([1., 0.]), faces=2, f2=.5, usable=lambda _: True)
        settings = {"minFace": 0, "multiFace": .2}
        result = normal_rebase._workflow_replacement_proposals(
            {"photo:image_1"}, active, moved, {source: good, survivor: multi}, settings=settings,
        )
        self.assertIsNone(result[0]["replacement"])
        self.assertEqual(result[0]["state"], "blocked")
        result = normal_rebase._workflow_replacement_proposals(
            {"photo:image_1"}, active, moved, {source: good, survivor: good}, settings=settings,
        )
        self.assertEqual(result[0]["replacement"]["photoId"], "photo:image_2")
        self.assertIsNone(result[0]["replacement"]["ownScore"])

    def test_unrequested_workers_follow_preview_or_this_machine(self):
        api = self.stub_api([])
        with self.assertRaisesRegex(ValueError, "release categories differ from preview"):
            normal_rebase._plan(self.root, "lean", "fixture", api=api, reuse_plan={
                "releaseNamedCategories": ["Potentials"], "preparationWorkersRequested": 1,
            }, release_named_categories=["Prospects"])
        with self.assertRaisesRegex(ValueError, "accepts Models, Prospects or Potentials"):
            normal_rebase._plan(self.root, "lean", "fixture", api=api, release_named_categories=["Angels"])
        self.assertEqual(
            normal_rebase._parser().parse_args(["--release-named-category", "Potentials"]).release_named_category,
            ["Potentials"],
        )
        seen = []

        def stop(*args, **kwargs):
            seen.append(args[0])
            raise RuntimeError("stop after worker resolution")

        with mock.patch.object(normal_products, "validate_workers", side_effect=stop), \
                mock.patch.object(normal_products, "default_workers", return_value=(6, "machine capacity")):
            for reuse_plan in ({"preparationWorkersRequested": 3}, None):
                with self.subTest(reuse_plan=reuse_plan), self.assertRaisesRegex(RuntimeError, "stop after"):
                    normal_rebase._plan(self.root, "lean", "fixture", api=api, reuse_plan=reuse_plan)
        self.assertEqual(seen, [3, 6])

    def test_preview_apply_and_recovery_bind_pool_dispositions(self):
        from tools.art import likeness

        proof = tempfile.TemporaryDirectory(dir=ROOT / "tmp", prefix="p")
        self.addCleanup(proof.cleanup)
        self.root = (pathlib.Path(proof.name) / "Sovereign Territories Sandbox" / "Working"
                     / "_sandbox-state" / "normal-flow-proof-p")
        keeper = self.photo("Prospects/Owner/gallery/owner_image_921.jpg", b"prepared keeper")
        evidence = self.retain_original(keeper, b"shared")
        copy = self.photo("Various/gallery/image_922.jpg", b"shared")
        unusable = self.photo("Various/gallery/image_923.jpg", b"no face")
        metadata.save_catalog(self.empty_catalog(), self.root / ".likeness-library.json")
        run = self.root / "_reports" / "runs" / "normal-rebase-p"
        preview = run.with_name(run.name + "-preview.json")
        applied = run.with_suffix(".json")
        args = ["--root", str(self.root), "--cache", str(self.root / "fixture-cache.json"),
                "--profile", "fast", "--run-id", "p"]

        def measure(_api, _cache, _embedder, path, **_kwargs):
            return hashlib.sha1(path.read_bytes()).hexdigest(), {"faces": 0, "t": 0.5}

        def viewers(*_args, **_kwargs):
            report_dir = self.root / "_reports" / "library"
            report_dir.mkdir(parents=True, exist_ok=True)
            for name in normal_rebase.REQUIRED_VIEWERS:
                (report_dir / name).write_text("<html>fixture</html>", encoding="utf-8")
            return [str(report_dir / name) for name in normal_rebase.REQUIRED_VIEWERS]

        with (
            mock.patch.object(likeness, "configuration", return_value={}),
            mock.patch.object(likeness, "Embedder"),
            mock.patch.object(normal_rebase, "_infer", side_effect=measure),
            mock.patch.object(normal_rebase.normal_finish, "viewers", side_effect=viewers),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            self.assertEqual(normal_rebase.main([*args, "--dry-run"]), 0, errors.getvalue())
            preview_bytes = preview.read_bytes()
            plan = json.loads(preview_bytes)["plan"]
            archive, = plan["duplicateArchives"].values()
            junk, = plan["junkDispositions"].values()
            self.assertEqual(archive["selectedSource"], keeper.relative_to(self.root).as_posix())
            self.assertEqual(archive["retainedOriginalProof"]["path"], evidence["original"])
            self.assertEqual(junk["destination"], "_junk/Various/gallery/image_923.jpg")
            self.assertTrue(all(path.is_file() for path in (keeper, copy, unusable)))
            self.assertEqual(normal_rebase.main([*args, "--apply", "--sandbox-apply-draft"]), 0, errors.getvalue())
            self.assertEqual(normal_rebase.main([*args, "--check"]), 0, errors.getvalue())
            self.assertEqual(normal_rebase.main([*args, "--repeat"]), 0, errors.getvalue())
            self.assertEqual(preview.read_bytes(), preview_bytes)
            recap = normal_rebase.normal_recap.collect(applied)
            self.assertEqual(recap["physicalSources"], 3)
            self.assertEqual(recap["physicalDestinations"], 3)
            page = normal_rebase.normal_recap.render(recap, self.root / "recap.html")
            self.assertIn("Verified retained original", page)
            saved = json.loads(applied.read_bytes())
            entry, = saved["plan"]["duplicateArchives"].values()
            entry["retainedOriginalProof"]["path"] = "_processing/unrelated.jpg"
            tampered = applied.with_name("tampered.json")
            tampered.write_text(json.dumps(saved), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unbound duplicate archive evidence"):
                normal_rebase.normal_recap.collect(tampered)
            self.assertEqual(keeper.read_bytes(), b"prepared keeper")
            self.assertFalse(copy.exists())
            self.assertFalse(unusable.exists())
            self.assertEqual((self.root / archive["destination"]).read_bytes(), b"shared")
            self.assertEqual((self.root / junk["destination"]).read_bytes(), b"no face")
            self.assertEqual(normal_rebase.main([*args, "--recover-apply"]), 0, errors.getvalue())
            self.assertEqual(copy.read_bytes(), b"shared")
            self.assertEqual(unusable.read_bytes(), b"no face")

    def test_apply_accepts_new_preview_bound_to_external_verified_preparation(self):
        receipt_path = self.root / "preview-with-reused-preparation.json"
        preparation_root = (
            self.root / "_reports" / "runs" / "normal-rebase-prior-preview"
            / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
        )
        reuse = {
            "kind": "verified-existing-selected-preparation",
            "path": str(preparation_root),
            "manifestSHA256": "a" * 64,
            "profile": "lean",
        }
        plan = {
            "preparationRoot": str(preparation_root),
            "preparationManifestSHA256": "a" * 64,
            "preparationReuse": reuse,
        }
        preview = {
            "kind": "normal-rebase-preview", "schemaVersion": 1, "status": "preview",
            "root": str(self.root), "runId": "new-run", "profile": "lean",
            "implementationSHA256": metadata.content_sha256(pathlib.Path(normal_rebase.__file__)),
            "bindings": {"policy": "current"}, "plan": plan,
        }
        receipt_path.write_text(json.dumps(preview), encoding="utf-8")
        self.assertEqual(
            normal_rebase._preview_for_apply(
                self.root, receipt_path, "new-run", "lean", {"policy": "current"},
            ),
            plan,
        )
        plan["preparationReuse"]["manifestSHA256"] = "b" * 64
        receipt_path.write_text(json.dumps(preview), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "reused preparation binding"):
            normal_rebase._preview_for_apply(
                self.root, receipt_path, "new-run", "lean", {"policy": "current"},
            )

    def test_apply_accepts_relocated_preparation_generation_seal_at_its_original_path(self):
        receipt_path = self.root / "preview-with-relocated-preparation.json"
        tail = ("_reports", "runs", "normal-rebase-prior-preview", "preparation", "inputs",
                "_reports", "preparation", "selected")
        preparation_root = self.root.joinpath(*tail)
        original = pathlib.Path(self.temp.name) / "main" / "Working"
        relocation = {"originalRoot": str(original),
                      "originalPreparationRoot": str(original.joinpath(*tail)),
                      "originalMirror": str(original.joinpath(*tail[:5]))}
        generation = {"preparationRoot": str(original.joinpath(*tail)), "manifestSHA256": "a" * 64,
                      "profile": "lean", "producerUnchangedDuringGeneration": True}
        plan = {
            "preparationRoot": str(preparation_root), "preparationManifestSHA256": "a" * 64,
            "preparationReuse": {"kind": "verified-existing-selected-preparation", "path": str(preparation_root),
                                 "manifestSHA256": "a" * 64, "profile": "lean", "relocatedFrom": relocation},
            "preparationGeneration": generation,
        }
        preview = {
            "kind": "normal-rebase-preview", "schemaVersion": 1, "status": "preview",
            "root": str(self.root), "runId": "new-run", "profile": "lean",
            "implementationSHA256": metadata.content_sha256(pathlib.Path(normal_rebase.__file__)),
            "bindings": {"policy": "current"}, "plan": plan,
        }
        receipt_path.write_text(json.dumps(preview), encoding="utf-8")
        self.assertEqual(normal_rebase._preview_for_apply(
            self.root, receipt_path, "new-run", "lean", {"policy": "current"}), plan)
        del plan["preparationReuse"]["relocatedFrom"]
        receipt_path.write_text(json.dumps(preview), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "generation seal is incomplete"):
            normal_rebase._preview_for_apply(self.root, receipt_path, "new-run", "lean", {"policy": "current"})

    def test_apply_preparation_reuse_verifies_exact_source_set_and_profile(self):
        source = self.photo("Prospects/Owner/gallery/owner_image_130.jpg", b"raw source")
        output = (
            self.root / "_reports" / "runs" / "preview" / "preparation" / "inputs"
            / "_reports" / "preparation" / "selected"
        )
        output.mkdir(parents=True)
        manifest = output / "manifest.json"
        manifest.write_text("fixture manifest", encoding="utf-8")
        native = output / "native.jpg"
        native.write_bytes(b"prepared native")
        relative = source.relative_to(self.root).as_posix()
        row = {"source": relative, "sourceSha256": metadata.content_sha256(source)}
        fake_module = SimpleNamespace(verify=mock.Mock(return_value={
            "storageMode": "lean", "photos": [row],
        }))
        with mock.patch.dict("sys.modules", {"image_preparation": fake_module}), \
                mock.patch(
                    "tools.art.likeness_library.clean_preparation.selected_path",
                    return_value=native,
                ):
            prepared = normal_products.reuse_prepared(
                self.root, output, [source], "lean", metadata.content_sha256(manifest),
            )
        self.assertEqual(prepared[0], output)
        self.assertEqual(prepared[2], {relative: native})
        fake_module.verify.assert_called_once_with(output.parents[2], output)

        fake_module.verify.return_value = {
            "storageMode": "lean",
            "photos": [{"source": relative, "sourceSha256": "stale-source-hash"}],
        }
        with mock.patch.dict("sys.modules", {"image_preparation": fake_module}), \
                mock.patch(
                    "tools.art.likeness_library.clean_preparation.selected_path",
                    return_value=native,
                ), self.assertRaisesRegex(ValueError, "exact current selected source set"):
            normal_products.reuse_prepared(
                self.root, output, [source], "lean", metadata.content_sha256(manifest),
            )

    def test_subset_reuse_verifies_unused_sources_and_filters_selected_natives(self):
        selected = self.photo("Various/gallery/various_image_901.jpg", b"selected")
        unused = self.photo("Various/gallery/various_image_902.jpg", b"now held by classification")
        output = self.root / "_reports" / "preparation" / "selected"
        output.mkdir(parents=True)
        manifest = output / "manifest.json"
        manifest.write_text("unchanged parent preparation", encoding="utf-8")
        manifest_hash = metadata.content_sha256(manifest)
        native = output / "native.jpg"
        native.write_bytes(b"prepared native")
        data = {"storageMode": "lean", "photos": [
            {"source": path.relative_to(self.root).as_posix(), "sourceSha256": metadata.content_sha256(path)}
            for path in (selected, unused)
        ]}
        fake_module = SimpleNamespace(verify=mock.Mock(return_value=data))
        with mock.patch.dict("sys.modules", {"image_preparation": fake_module}), \
                mock.patch(
                    "tools.art.likeness_library.clean_preparation.selected_path",
                    return_value=native,
                ):
            with self.assertRaisesRegex(ValueError, "exact current selected source set"):
                normal_products.reuse_prepared(self.root, output, [selected], "lean", manifest_hash)
            prepared = normal_products.reuse_prepared(
                self.root, output, [selected], "lean", manifest_hash, allow_subset=True,
            )
            self.assertEqual(set(prepared[2]), {selected.relative_to(self.root).as_posix()})
            self.assertEqual(prepared[1]["photos"], data["photos"])
            self.assertEqual(prepared[1]["reuseSourceAliases"], {})
            self.assertEqual(metadata.content_sha256(manifest), manifest_hash)
            alias = self.photo("Various/gallery/copy_image_901.jpg", selected.read_bytes())
            aliased = normal_products.reuse_prepared(
                self.root, output, [alias], "lean", manifest_hash, allow_subset=True,
            )
            alias_source = alias.relative_to(self.root).as_posix()
            self.assertEqual(aliased[2], {alias_source: native})
            self.assertEqual(aliased[1]["reuseSourceAliases"], {
                alias_source: {
                    "preparedSource": selected.relative_to(self.root).as_posix(),
                    "sourceSha256": metadata.content_sha256(alias),
                },
            })
            self.assertEqual(aliased[1]["photos"], data["photos"])
            missing = self.photo("Various/gallery/various_image_903.jpg", b"not prepared")
            with self.assertRaisesRegex(ValueError, "does not cover"):
                normal_products.reuse_prepared(
                    self.root, output, [missing], "lean", manifest_hash, allow_subset=True,
                )
            unused.write_bytes(b"edited unused original")
            with self.assertRaisesRegex(ValueError, "source changed"):
                normal_products.reuse_prepared(
                    self.root, output, [selected], "lean", manifest_hash, allow_subset=True,
                )

    def test_missing_intake_viewer_is_truthful_for_fast_and_preserves_existing_history(self):
        from tools.workflows import comfy_workflows

        with mock.patch.object(
            comfy_workflows, "storage_root",
            side_effect=lambda _cfg, _kind, root: pathlib.Path(root) / "reports",
        ):
            path = normal_rebase._ensure_intake_viewer(self.root, {}, "fast", None)
            text = path.read_text(encoding="utf-8")
            self.assertIn("FAST used original-byte matching", text)
            self.assertIn("deferred", text)
            self.assertNotIn("experimental", text.casefold())
            original = b"existing run history"
            path.write_bytes(original)
            self.assertEqual(normal_rebase._ensure_intake_viewer(self.root, {}, "lean", None), path)
            self.assertEqual(path.read_bytes(), original)

    def test_fixture_cli_default_is_preview_and_writes_a_hash_bound_receipt(self):
        from tools.art import likeness
        from tools.workflows import comfy_workflows

        receipt = self.root / "reports" / "runs" / "fixture-preview.json"
        report = {
            "sourceRowCount": 1, "coreCount": 1, "moves": [],
            "heldCount": 0, "bindings": {"fixture": "sha256"},
            "sourceRows": [{
                "source": "Various/gallery/various_image_123.jpg",
                "sourceHash": "0" * 64, "photoId": "photo:image_123",
            }],
            "sourceHashes": {"Various/gallery/various_image_123.jpg": "0" * 64},
        }
        fake_plan = (
            report, [], None, self.empty_catalog(), {}, {"version": "fixture"},
            None, None, self.root / "reports" / "runs" / "fixture", [],
        )
        with mock.patch.object(likeness, "configuration", return_value={}), \
                mock.patch.object(comfy_workflows, "work_root", return_value=self.root), \
                mock.patch.object(
                    comfy_workflows, "storage_root",
                    side_effect=lambda _cfg, _kind, root: pathlib.Path(root) / "reports",
                ), \
                mock.patch.object(normal_rebase, "_plan", return_value=fake_plan), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            result = normal_rebase.main([
                "--root", str(self.root), "--profile", "fast",
                "--run-id", "fixture", "--receipt", str(receipt),
            ])
        self.assertEqual(result, 0)
        saved = json.loads(receipt.read_text(encoding="utf-8"))
        self.assertEqual(saved["status"], "preview")
        self.assertEqual(saved["plan"]["sourceRowCount"], 1)
        self.assertTrue(saved["implementationSHA256"])
        self.assertIn("preview only", output.getvalue())

    def test_apply_publishes_local_catalogue_and_undo_preserves_fallback(self):
        from tools.art import likeness
        from tools.workflows import comfy_workflows

        policy = normal_rebase.load_policy()
        for has_local, report_fails, disposable in (
            (False, False, False), (True, False, False), (False, True, False), (False, False, True),
        ):
            with self.subTest(has_local=has_local, report_fails=report_fails, disposable=disposable):
                root = self.root / f"{has_local}-{report_fails}-{disposable}"
                if disposable:
                    root = root / "Sovereign Territories Sandbox" / "Working"
                source = root / "Various" / "gallery" / "various_image_912.jpg"
                source.parent.mkdir(parents=True)
                source.write_bytes(b"selected original")
                catalog = self.empty_catalog()
                fallback = self.root / f"fallback-{has_local}-{report_fails}.json"
                fallback.write_text(json.dumps(catalog, indent=3), encoding="utf-8")
                fallback_bytes = fallback.read_bytes()
                local = root / ".likeness-library.json"
                if has_local:
                    local.write_bytes(fallback_bytes)
                relative = source.relative_to(root).as_posix()
                move = {
                    "photoId": "photo:image_912", "source": relative,
                    "destination": "Various/review/various_image_912.jpg",
                    "sha256": metadata.content_sha256(source), "reason": "review",
                }
                report = {
                    "sourceRowCount": 1, "bindings": {}, "moves": [move],
                    "phaseLog": [{"phase": "final-rival-family-viewer-publication", "status": "apply-only"}],
                    "sourceHashes": {relative: move["sha256"]},
                    "incomingUpdates": {}, "exactAliasTargets": {},
                    "disposableNoBackup": disposable,
                    "emptiedIdentityRetirement": {"retiredRoot": "_retired", "folders": []},
                    "sourceRows": [{
                        "source": relative, "sourceHash": move["sha256"],
                        "photoId": move["photoId"],
                    }],
                }
                cache = SimpleNamespace(stat={}, emb={}, centering_mean=None, centering_domain=None)
                run = root / "reports" / "runs" / "normal-rebase-catalogue-proof"
                plan = (
                    report, [SimpleNamespace(path=source, name=source.name)],
                    None, catalog, {}, policy, cache, None, run, [],
                )

                def viewers(*_args, **_kwargs):
                    self.assertEqual(report["phaseLog"][-1]["status"], "apply-only")
                    self.assertNotIn("durationSeconds", report["phaseLog"][-1])
                    folder = root / "reports" / "library"
                    folder.mkdir(parents=True, exist_ok=True)
                    for name in normal_rebase.REQUIRED_VIEWERS:
                        (folder / name).write_text("<html>fixture</html>", encoding="utf-8")
                    return [str(folder / name) for name in normal_rebase.REQUIRED_VIEWERS]

                with (
                    mock.patch.object(metadata, "CATALOG_PATH", fallback),
                    mock.patch.object(likeness, "configuration", return_value={}),
                    mock.patch.object(comfy_workflows, "load_cfg", return_value={}),
                    mock.patch.object(
                        comfy_workflows, "storage_root",
                        side_effect=lambda _cfg, _kind, root: pathlib.Path(root) / "reports",
                    ),
                    mock.patch.object(normal_rebase, "is_sandbox_working_path", return_value=True),
                    mock.patch.object(normal_rebase.maintenance, "require_authorization"),
                    mock.patch.object(normal_rebase, "_bindings", return_value={}),
                    mock.patch.object(normal_rebase, "_preview_for_apply", return_value={}),
                    mock.patch.object(normal_rebase, "_plan", return_value=plan),
                    mock.patch.object(normal_rebase.normal_finish, "projected", return_value=None),
                    mock.patch.object(normal_rebase.normal_finish, "family_and_final", return_value={}),
                    mock.patch.object(normal_rebase.normal_finish, "viewers", side_effect=viewers),
                    mock.patch.object(
                        normal_rebase.normal_recap, "publish",
                        wraps=normal_rebase.normal_recap.publish,
                        side_effect=OSError("report disk failure") if report_fails else None,
                    ),
                    contextlib.redirect_stdout(io.StringIO()),
                    contextlib.redirect_stderr(io.StringIO()) as errors,
                ):
                    arguments = [
                        "--root", str(root), "--profile", "fast",
                        "--run-id", "catalogue-proof", "--apply", "--sandbox-apply-draft",
                        "--cache", str(root / "cache.json"),
                    ]
                    if disposable:
                        arguments.append("--disposable-no-backup")
                    result = normal_rebase.main(arguments)
                self.assertEqual(result, int(report_fails), errors.getvalue())
                receipt = root / "reports" / "runs" / "normal-rebase-catalogue-proof.json"
                saved_phase = json.loads(receipt.read_text(encoding="utf-8"))["plan"]["phaseLog"][-1]
                self.assertEqual(saved_phase["status"], "complete")
                self.assertGreaterEqual(saved_phase["durationSeconds"], 0)
                self.assertIn("excludes receipt and recap", saved_phase["timingScope"])
                steps = saved_phase["steps"]
                self.assertTrue(steps)
                self.assertTrue(all(
                    isinstance(step["step"], str) and step["step"]
                    and step["durationSeconds"] >= 0
                    for step in steps
                ))
                self.assertEqual(len({step["step"] for step in steps}), len(steps))
                step_total = sum(step["durationSeconds"] for step in steps)
                self.assertLessEqual(
                    abs(step_total - saved_phase["durationSeconds"]),
                    max(0.25, saved_phase["durationSeconds"] * 0.05),
                )
                if report_fails:
                    self.assertIn("applied receipt saved", errors.getvalue())
                    self.assertIn("do not repeat publication", errors.getvalue())
                    receipt = root / "reports" / "runs" / "normal-rebase-catalogue-proof.json"
                    self.assertEqual(json.loads(receipt.read_text(encoding="utf-8"))["status"], "applied")
                self.assertTrue(local.is_file())
                self.assertEqual(fallback.read_bytes(), fallback_bytes)
                journal = run / "publication-journal.json"
                journal_data = normal_rebase.normal_transaction.verify(root, journal)
                if disposable:
                    from tools.art.likeness_library import sandbox_red_release

                    self.assertEqual(journal_data["recovery"], "reset-only")
                    self.assertNotIn("backup", journal_data)
                    self.assertEqual(normal_rebase._check(root, receipt)["status"], "applied")
                    original_receipt = receipt.read_bytes()
                    tampered = json.loads(original_receipt)
                    tampered["plan"]["disposableNoBackup"] = False
                    receipt.write_text(json.dumps(tampered), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "recovery mode differs"):
                        normal_rebase._check(root, receipt)
                    receipt.write_bytes(original_receipt)
                    with self.assertRaisesRegex(ValueError, "reset-only"):
                        normal_rebase._recovery_receipt(root, receipt)
                    with self.assertRaisesRegex(ValueError, "requires recovery bytes.*reset-only"):
                        sandbox_red_release.VerifiedRebaseSuccessor(root, receipt)
                    with self.assertRaisesRegex(ValueError, "reset-only"):
                        normal_rebase.normal_transaction.recover(root, journal, apply=True)
                    self.assertFalse(source.exists())
                    self.assertEqual(fallback.read_bytes(), fallback_bytes)
                    continue
                normal_rebase.normal_transaction.recover(root, journal, apply=True)
                self.assertEqual(source.read_bytes(), b"selected original")
                self.assertFalse((root / "cache.json").exists())
                self.assertEqual(local.exists(), has_local)
                if has_local:
                    self.assertEqual(local.read_bytes(), fallback_bytes)
                self.assertEqual(fallback.read_bytes(), fallback_bytes)

    def test_fast_composition_uses_one_frozen_audit_and_separates_physical_from_logical_counts(self):
        core = self.photo("Prospects/Owner/gallery/owner_image_911.jpg", b"core")
        candidate = self.photo("Various/gallery/various_image_912.jpg", b"candidate")
        folders = [
            ("Prospects", "Owner", self.root / "Prospects" / "Owner"),
            ("Various", "Various", self.root / "Various"),
        ]
        api = self.stub_api(folders)
        catalog = self.empty_catalog()
        catalog_path = self.root / ".likeness-library.json"
        catalog_path.write_text("{}", encoding="utf-8")
        core_id = metadata.photo_id_from_name(core.name)
        fake_policy = {"version": "fixture", "status": "approved"}
        core_record = {
            "vector": np.array([1.0, 0.0]), "side": "Prospects",
            "category": "Prospects", "personIds": [], "identityProtected": False,
            "mode": "fixture", "corePhotoIds": [core_id], "photoScores": {core.name: 1.0},
        }
        with mock.patch.object(metadata, "load_catalog", return_value=catalog), \
                mock.patch.object(metadata, "path_for_root", return_value=catalog_path), \
                mock.patch.object(normal_rebase, "load_policy", return_value=fake_policy), \
                mock.patch.object(normal_rebase, "effective_settings", return_value={"minFace": 1}), \
                mock.patch.object(normal_rebase, "_fragment_evidence", return_value={
                    "activation": "diagnostic-only", "candidateLinks": [], "comparisons": [],
                }), \
                mock.patch.object(normal_rebase, "_infer", side_effect=lambda _api, _cache, _embedder, path, **_kwargs: (
                    hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest(),
                    {"v": [1.0, 0.0], "faces": 1, "px": 100, "t": "fixture"},
                )), \
                mock.patch.object(
                    normal_rebase.reconciliation, "frozen_identity_cores",
                    return_value=({"Prospects/Owner": core_record}, set(), []),
                ), \
                mock.patch.object(
                    normal_rebase.normal_import, "_route_plan",
                    side_effect=lambda *_args: {"assignments": [], "held": [], "clusters": []},
                ) as route, \
                mock.patch.object(normal_rebase.normal_products, "prepare", side_effect=AssertionError("FAST must defer preparation")), \
                mock.patch.object(normal_rebase.maintenance, "proposed_moves", return_value=[]), \
                mock.patch.object(
                    normal_rebase.normal_finish, "check_batch",
                    return_value=([], {"passCount": 1, "frozenRivals": {}, "corrections": []}),
                ) as audit, \
                mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}):
            result = normal_rebase._plan(
                self.root, "fast", "fixture-run", api=api,
            )
        report = result[0]
        self.assertEqual(report["sourceRowCount"], 2)
        self.assertEqual(report["primaryPhysicalPhotoRows"], 2)
        self.assertEqual(report["distinctPrimaryContentSHA256Count"], 2)
        self.assertEqual(report["uniqueLogicalPhotoIdCount"], 2)
        self.assertEqual(report["sourceConservation"]["physicalRows"], 2)
        self.assertEqual(report["phaseLog"][2]["status"], "deferred")
        self.assertNotIn("durationSeconds", report["phaseLog"][2])
        self.assertEqual(report["phaseLog"][-1]["status"], "apply-only")
        self.assertNotIn("durationSeconds", report["phaseLog"][-1])
        self.assertEqual(report["frozenConsistencyCheck"]["passCount"], 1)
        self.assertEqual(report["fragmentQualification"]["activation"], "diagnostic-only")
        route.assert_called_once()
        audit.assert_called_once()

    def test_lean_prepares_named_references_and_candidates_before_core_measurement(self):
        self._check_lean_preparation("Various/gallery/various_image_922.jpg")

    def test_prepared_same_path_review_admission_stages_native_and_lineage(self):
        self._check_lean_preparation(
            "Prospects/Owner/review/owner_image_922.jpg", membership_only=True,
        )

    def _check_lean_preparation(self, candidate_source, *, membership_only=False):
        core = self.photo("Prospects/Owner/gallery/owner_image_921.jpg", b"core")
        candidate = self.photo(candidate_source, b"candidate")
        folders = [
            ("Prospects", "Owner", self.root / "Prospects" / "Owner"),
            ("Various", "Various", self.root / "Various"),
        ]
        api = self.stub_api(folders)
        catalog = self.empty_catalog()
        catalog_path = self.root / ".likeness-library.json"
        catalog_path.write_text("{}", encoding="utf-8")
        core_id = metadata.photo_id_from_name(core.name)
        candidate_id = metadata.photo_id_from_name(candidate.name)
        catalog["photos"][candidate_id] = {
            "contentSha256": metadata.content_sha256(candidate),
            "rejectedPersonIds": ["person:explicit-rejection"],
        }
        core_record = {
            "vector": np.array([1.0, 0.0]), "side": "Prospects",
            "category": "Prospects", "personIds": [], "identityProtected": False,
            "mode": "fixture", "corePhotoIds": [core_id], "photoScores": {core.name: 1.0},
        }
        prepared_root = self.root / "reports" / "runs" / "prep"
        (prepared_root / "manifest.json").parent.mkdir(parents=True, exist_ok=True)
        (prepared_root / "manifest.json").write_text("{}", encoding="utf-8")
        core_native = prepared_root / "core-native.jpg"
        core_native.write_bytes(b"prepared core")
        prepared_native = self.root / "reports" / "runs" / "prep" / "candidate-native.jpg"
        prepared_native.write_bytes(b"prepared candidate")
        candidate_relative = candidate.relative_to(self.root).as_posix()
        core_relative = core.relative_to(self.root).as_posix()
        prep_result = (
            prepared_root, {"recipe": {"id": "fixture"}, "photos": [
                {"source": candidate_relative},
            ]},
            {core_relative: core_native, candidate_relative: prepared_native},
        )
        inferred_paths, measured_references = [], {}

        def infer(_api, _cache, _embedder, path, **_kwargs):
            path = pathlib.Path(path)
            inferred_paths.append(path)
            return metadata.content_sha256(path), {
                "v": [1.0, 0.0] if path == core_native else [0.0, 1.0],
                "faces": 1, "px": 100, "t": "fixture",
            }

        def frozen_cores(space, *_args, **_kwargs):
            measured_references["photos"] = [
                (photo.path, photo.vec.tolist()) for photo in space.photos
            ]
            return {"Prospects/Owner": core_record}, set(), []

        generation_seal = {
            "kind": "normal-rebase-preparation-origin-complete",
            "preparationRoot": str(prepared_root),
            "manifestSHA256": metadata.content_sha256(prepared_root / "manifest.json"),
            "profile": "lean",
            "generationProducerSHA256": "c" * 64,
            "producerAfterGenerationSHA256": "c" * 64,
            "producerUnchangedDuringGeneration": True,
        }

        def prepare_with_origin(_root, _cfg, _run, profile, paths, *, workers):
            self.assertEqual(api.domains.CURRENT.get(), "general")
            self.assertTrue(api.domains.READ_ONLY.get())
            self.assertEqual(profile, "lean")
            self.assertEqual(workers, 1)
            self.assertEqual(paths, [core, candidate])
            return prep_result, generation_seal

        def reuse_selected(*_args, **_kwargs):
            self.assertEqual(api.domains.CURRENT.get(), "general")
            self.assertTrue(api.domains.READ_ONLY.get())
            return prep_result

        fake_policy = {"version": "fixture", "status": "approved"}
        with mock.patch.object(metadata, "load_catalog", return_value=catalog), \
                mock.patch.object(metadata, "path_for_root", return_value=catalog_path), \
                mock.patch.object(normal_rebase, "load_policy", return_value=fake_policy), \
                mock.patch.object(normal_rebase, "effective_settings", return_value={"minFace": 1}), \
                mock.patch.object(normal_rebase, "_fragment_evidence", return_value={
                    "activation": "diagnostic-only", "candidateLinks": [], "comparisons": [],
                }), \
                mock.patch.object(normal_rebase, "_infer", side_effect=infer), \
                mock.patch.object(
                    normal_rebase.reconciliation, "frozen_identity_cores",
                    side_effect=frozen_cores,
                ), \
                mock.patch.object(
                    normal_rebase.normal_import, "_route_plan",
                    side_effect=lambda *_args: {"assignments": [], "held": [], "clusters": []},
                ) as route, \
                mock.patch.object(
                    normal_rebase, "_prepare_with_origin", side_effect=prepare_with_origin,
                ) as prepare, \
                mock.patch.object(normal_rebase.maintenance, "proposed_moves", side_effect=lambda *_args: [{
                    "photoId": candidate_id, "source": candidate_relative,
                    "destination": candidate_relative, "sha256": metadata.content_sha256(candidate),
                    "membershipOnly": True, "preparationOnly": True,
                    "reason": "same-owner provisional Review admission",
                }] if membership_only else []), \
                mock.patch.object(
                    normal_rebase.normal_finish, "check_batch",
                    side_effect=lambda _api, _space, _catalog, _policy, moves, **_kwargs: (
                        list(moves), {"passCount": 1, "frozenRivals": {}, "corrections": []},
                    ),
                ) as audit, \
                mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}):
            report, _photos, *_rest = normal_rebase._plan(
                self.root, "lean", "fixture-lean", api=api,
            )
            reuse_plan = {
                "sourceHashes": report["sourceHashes"],
                "catalogueSHA256": report["catalogueSHA256"],
                "preparationRoot": report["preparationRoot"],
                "preparationManifestSHA256": report["preparationManifestSHA256"],
                "preparationGeneration": report["preparationGeneration"],
                "emptiedIdentityFingerprint": report["emptiedIdentityFingerprint"],
            }
            reuse_binding = {
                "kind": "verified-existing-selected-preparation",
                "path": str(prepared_root),
                "manifestSHA256": metadata.content_sha256(prepared_root / "manifest.json"),
                "profile": "lean", "inputCount": 2,
                "generationSeal": generation_seal,
            }
            with mock.patch.object(
                normal_rebase.normal_products, "prepare",
                side_effect=AssertionError("reused preparation must not be rerun"),
            ) as reuse_prepare, mock.patch.object(
                normal_rebase.normal_products, "reuse_prepared",
                side_effect=reuse_selected,
            ) as reuse, mock.patch.object(
                normal_rebase, "_validate_preparation_reuse",
                return_value=reuse_binding,
            ) as validate_reuse:
                applied_plan, *_rest = normal_rebase._plan(
                    self.root, "lean", "fixture-lean", api=api, for_apply=True,
                    reuse_plan=reuse_plan,
                )
                reused_preview, *_rest = normal_rebase._plan(
                    self.root, "lean", "fixture-reuse", api=api,
                    reuse_preparation=prepared_root,
                    reuse_preparation_sha256=reuse_binding["manifestSHA256"],
                )
        self.assertEqual(report["profileMatchingPolicy"], "shared frozen-core and candidate rules")
        for item in report["phaseLog"][:-1]:
            self.assertGreaterEqual(item["durationSeconds"], 0)
        self.assertEqual(report["phaseLog"][-1]["status"], "apply-only")
        self.assertNotIn("durationSeconds", report["phaseLog"][-1])
        self.assertEqual(report["phaseLog"][2]["timingScope"], "current preparation and verification")
        self.assertEqual(applied_plan["phaseLog"][2]["timingScope"], "current reuse verification")
        self.assertEqual(reused_preview["phaseLog"][2]["timingScope"], "current reuse verification")
        self.assertIn("accepted native recipe", report["preparation"])
        self.assertEqual(report["sourceRowCount"], 2)
        self.assertEqual(report["preparedReferenceCount"], 1)
        self.assertEqual(report["preparedCandidateCount"], 1)
        self.assertFalse(report["preparationReusedFromPreview"])
        prepare.assert_called_once()
        self.assertEqual(report["preparationGeneration"], generation_seal)
        self.assertEqual(inferred_paths[:2], [core_native, prepared_native])
        self.assertEqual(len(inferred_paths), 6)
        self.assertEqual(measured_references["photos"][0][0], core)
        np.testing.assert_allclose(
            measured_references["photos"][0][1],
            [2 ** -0.5, -(2 ** -0.5)],
        )
        candidate_plan = route.call_args_list[0].args[1][0]
        self.assertEqual(candidate_plan["rejectedPersonIds"], ["person:explicit-rejection"])
        self.assertFalse(candidate_plan.get("rejectionMetadataStale"))
        np.testing.assert_allclose(
            candidate_plan["vector"].tolist(), [-(2 ** -0.5), 2 ** -0.5],
        )
        self.assertEqual(
            {row["photoId"] for row in report["moves"] if row.get("preparationOnly")},
            {"photo:image_921", "photo:image_922"},
        )
        self.assertEqual(applied_plan["preparationManifestSHA256"], report["preparationManifestSHA256"])
        self.assertTrue(applied_plan["preparationReusedFromPreview"])
        self.assertEqual(reuse.call_args.args[2], [core, candidate])
        self.assertEqual(reuse.call_count, 2)
        self.assertEqual(reuse_prepare.call_count, 0)
        self.assertEqual(validate_reuse.call_count, 2)
        self.assertEqual(reused_preview["preparationReuse"], reuse_binding)
        self.assertEqual(reused_preview["preparationManifestSHA256"], reuse_binding["manifestSHA256"])
        self.assertEqual(reused_preview["preparationGeneration"], generation_seal)
        self.assertEqual(route.call_count, 3)
        self.assertEqual(audit.call_count, 3)
        if membership_only:
            from tools.art.likeness_library import derivatives, maintenance, normal_history, retained_preparation

            move = next(row for row in report["moves"] if row["photoId"] == candidate_id)
            self.assertNotIn("membershipOnly", move)
            stage = self.root / "reports" / "runs" / "publication-proof"
            with mock.patch.object(retained_preparation, "stage_photo") as retain, \
                    mock.patch.object(normal_history, "stage") as history, \
                    mock.patch.object(maintenance, "_updated_catalog", return_value=self.empty_catalog()), \
                    mock.patch.object(derivatives, "maintain", return_value=([], [])), \
                    mock.patch.object(derivatives, "verified", side_effect=ValueError("fixture framing unavailable")), \
                    mock.patch.object(derivatives, "expected_unavailability", return_value="fixture framing unavailable"):
                published, _updated, _removed = normal_products.stage(
                    self.root, stage, [move], prep_result, profile="lean",
                    photos=[self.stub_api([]).Photo(
                        candidate, "Prospects", "Owner", "fixture",
                        {"v": [0.0, 1.0], "faces": 1, "px": 100},
                    )],
                    cfg={}, catalog=catalog, policy=fake_policy,
                )
            self.assertEqual((stage / candidate_relative).read_bytes(), prepared_native.read_bytes())
            self.assertEqual(published[0]["sha256"], metadata.content_sha256(prepared_native))
            retain.assert_called_once()
            self.assertEqual(history.call_args.args[2][0]["source"], candidate_relative)
            self.assertNotIn("membershipOnly", history.call_args.args[2][0])
            self.assertEqual(candidate.read_bytes(), b"candidate")

    def test_verified_retained_noncore_native_is_held_without_repreparation(self):
        core = self.photo("Prospects/Owner/gallery/owner_image_931.jpg", b"core")
        candidate = self.photo("Various/gallery/various_image_932.jpg", b"prepared native")
        folders = [
            ("Prospects", "Owner", self.root / "Prospects" / "Owner"),
            ("Various", "Various", self.root / "Various"),
        ]
        api = self.stub_api(folders)
        catalog = self.empty_catalog()
        catalog_path = self.root / ".likeness-library.json"
        catalog_path.write_text("{}", encoding="utf-8")
        core_id = metadata.photo_id_from_name(core.name)
        candidate_id = metadata.photo_id_from_name(candidate.name)
        core_record = {
            "vector": np.array([1.0, 0.0]), "side": "Prospects",
            "category": "Prospects", "personIds": [], "identityProtected": False,
            "mode": "fixture", "corePhotoIds": [core_id], "photoScores": {core.name: 1.0},
        }
        source_rows = [
            {
                "source": core.relative_to(self.root).as_posix(),
                "sourceHash": metadata.content_sha256(core), "originalName": core.name,
                "standardName": core.name, "owner": "Prospects/Owner", "group": "Prospects",
                "folderName": "Owner", "bucket": "gallery", "photoId": core_id,
                "idBasis": "filename", "sourceStatus": "eligible",
            },
            {
                "source": candidate.relative_to(self.root).as_posix(),
                "sourceHash": metadata.content_sha256(candidate), "originalName": candidate.name,
                "standardName": candidate.name, "owner": "Various", "group": "Various",
                "folderName": "Various", "bucket": "gallery", "photoId": candidate_id,
                "idBasis": "filename", "sourceStatus": "eligible",
                "retainedManifest": "verified-retained-manifest.json",
                "retainedSourceHash": "verified-original-hash",
            },
        ]
        prepared_root = self.root / "reports" / "runs" / "prep"
        prepared_root.mkdir(parents=True, exist_ok=True)
        (prepared_root / "manifest.json").write_text("{}", encoding="utf-8")
        core_native = prepared_root / "core-native.jpg"
        core_native.write_bytes(b"prepared core")
        prep_result = (
            prepared_root, {"recipe": {"id": "fixture"}, "photos": []},
            {core.relative_to(self.root).as_posix(): core_native},
        )
        generation_seal = {
            "kind": "normal-rebase-preparation-origin-complete",
            "profile": "lean",
            "generationProducerSHA256": "c" * 64,
        }
        fake_policy = {"version": "fixture", "status": "approved"}
        with mock.patch.object(metadata, "load_catalog", return_value=catalog), \
                mock.patch.object(metadata, "path_for_root", return_value=catalog_path), \
                mock.patch.object(normal_rebase, "_hash_sources", return_value=(source_rows, folders, [])), \
                mock.patch.object(normal_rebase, "load_policy", return_value=fake_policy), \
                mock.patch.object(normal_rebase, "effective_settings", return_value={"minFace": 1}), \
                mock.patch.object(normal_rebase, "_fragment_evidence", return_value={
                    "activation": "diagnostic-only", "candidateLinks": [], "comparisons": [],
                }), \
                mock.patch.object(normal_rebase, "_infer", return_value=(
                    "fixture-digest", {"v": [1.0, 0.0], "faces": 1, "px": 100, "t": "fixture"},
                )), \
                mock.patch.object(
                    normal_rebase.reconciliation, "frozen_identity_cores",
                    return_value=({"Prospects/Owner": core_record}, set(), []),
                ), \
                mock.patch.object(normal_rebase.normal_import, "_route_plan", return_value={
                    "assignments": [], "held": [], "clusters": [],
                }) as route, \
                mock.patch.object(
                    normal_rebase, "_prepare_with_origin",
                    return_value=(prep_result, generation_seal),
                ) as prepare, \
                mock.patch.object(normal_rebase.maintenance, "proposed_moves", return_value=[]), \
                mock.patch.object(
                    normal_rebase.normal_finish, "check_batch",
                    return_value=([], {"passCount": 1, "frozenRivals": {}, "corrections": []}),
                ) as audit, \
                mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}):
            report, _photos, publication_space, *_rest = normal_rebase._plan(
                self.root, "lean", "fixture-retained", api=api,
            )
        self.assertEqual(report["canonicalInputCount"], 1)
        self.assertEqual([photo.name for photo in publication_space.photos], [core.name])
        retained_hold = next(row for row in report["sourceHolds"] if row["photoId"] == candidate_id)
        self.assertEqual(retained_hold["rebaseRole"], "verified-retained-native-held")
        self.assertEqual(retained_hold["retainedSourceHash"], "verified-original-hash")
        self.assertEqual(prepare.call_args.args[4], [core])
        self.assertEqual(route.call_args.args[1], [])
        audit.assert_called_once()


class SettlePassTests(unittest.TestCase):
    """Item (d): bounded settle passes over planned identities (pure planning)."""

    def setUp(self):
        from tools.art.likeness_library import normal_admission, policy, reconciliation

        self.admission = normal_admission
        self.policy = policy.load_policy()
        self.settings = policy.effective_settings({}, self.policy)
        self.api = SimpleNamespace(
            plan_reconciliation=reconciliation.plan_reconciliation,
            invent_name=lambda seed, _taken: "Fixture-" + seed[:8],
        )

    @staticmethod
    def unit(*values):
        vector = np.asarray(values, dtype=float)
        return vector / np.linalg.norm(vector)

    def entry(self, photo_id, folder, vector, **extra):
        return {
            "photoId": photo_id, "sha256": hashlib.sha256(photo_id.encode()).hexdigest(),
            "vector": self.unit(*vector), "sourceFolder": folder,
            "sourceLocation": (folder, "gallery"), "voter": True, "scorable": True,
            "exemptReason": None, "stayExemptReason": None, "seedOf": None,
            "candidateState": {"rejectedPersonIds": []},
            "candidate": {"qualityEligible": True, "referenceQualityEligible": True, "rejectedPersonIds": []},
            **extra,
        }

    @staticmethod
    def admitted(photo_id, folder, provisional=None):
        return {
            "photoId": photo_id, "sourceFolder": "Various", "sourceBucket": "Pool",
            "destination": folder, "destinationType": "provisional" if provisional else "existing",
            "normalAdmission": True, "reason": "fixture admission",
            **({"clusterId": provisional} if provisional else {}),
        }

    def settle(self, entries, decisions, clusters=None, *, passes=3):
        clusters = [] if clusters is None else clusters
        result, timings = self.admission.settle_passes(
            self.api, entries, decisions, clusters, {}, self.settings, self.policy, set(),
            max_passes=passes,
        )
        self.assertEqual(len(timings), result["passCount"])
        self.assertTrue(all(seconds >= 0 for seconds in timings))
        return result, clusters

    def chain(self):
        """z (red) holds w up; once z leaves, w drops to orange."""
        entries = [
            self.entry("g1", "Models/Gamma", (1, 0, 0)),
            self.entry("g2", "Models/Gamma", (1, .01, 0)),
            self.entry("w", "Models/Gamma", (.2, .98, 0)),
            self.entry("z", "Models/Gamma", (-.3, .954, 0)),
        ]
        decisions = {"z": self.admitted("z", "Models/Gamma"), "w": self.admitted("w", "Models/Gamma")}
        return entries, decisions

    def test_member_orange_after_admission_is_not_released_below_gallery_bar(self):
        entries = [
            self.entry("a1", "Models/Alpha", (1, 0, 0)),
            self.entry("a2", "Models/Alpha", (1, .05, 0)),
            self.entry("a3", "Models/Alpha", (1, -.05, 0)),
            self.entry("b1", "Models/Beta", (0, 1, .05)),
            self.entry("b2", "Models/Beta", (0, 1, -.05)),
            self.entry("x", "Various", (.25, .97, 0), sourceLocation=("Various", "gallery")),
        ]
        decisions = {"x": self.admitted("x", "Models/Alpha")}
        result, _clusters = self.settle(entries, decisions)
        first = result["passes"][0]
        self.assertEqual((first["flaggedCount"], first["releasedCount"], first["movedCount"]), (1, 0, 0))
        self.assertEqual(first["remainingFlaggedCount"], 1)
        self.assertEqual(decisions["x"]["destination"], "Models/Alpha")
        self.assertNotIn("settle", decisions["x"])
        self.assertEqual(result["passCount"], 1)
        self.assertTrue(result["converged"])
        self.assertEqual(
            [(row["photoId"], row["band"], row["reason"]) for row in result["didNotSettle"]],
            [("x", "orange", "core member retained regardless of score")],
        )

    def test_settle_does_not_return_detached_cast_member_to_original_slot(self):
        entries = [
            self.entry("s1", "Sisters/Seed", (1, 0, .1)),
            self.entry("s2", "Sisters/Seed", (1, 0, -.1)),
            self.entry("m1", "Models/Other", (0, 1, .1)),
            self.entry("m2", "Models/Other", (0, 1, -.1)),
            self.entry("x", "Sisters/Seed", (1, 0, 0), castReleaseDetached=True),
        ]
        decisions = {"x": self.admitted("x", "Models/Other")}
        result, _clusters = self.settle(entries, decisions, passes=1)
        self.assertEqual(result["passes"][0]["released"], [])
        self.assertNotEqual(decisions["x"].get("destination"), "Sisters/Seed")
        self.assertNotEqual(decisions["x"].get("reviewDestination"), "Sisters/Seed/review")

    def test_core_red_member_is_retained_without_a_release_cascade(self):
        entries, decisions = self.chain()
        limited, _clusters = self.settle(copy.deepcopy(entries), copy.deepcopy(decisions), passes=1)
        self.assertEqual(limited["passCount"], 1)
        self.assertEqual(limited["passes"][0]["released"], [])
        self.assertEqual(limited["passes"][0]["remainingFlaggedCount"], 1)
        self.assertTrue(limited["converged"])
        self.assertEqual({row["photoId"] for row in limited["didNotSettle"]}, {"z"})
        self.assertTrue(all(row["reason"] == "core member retained regardless of score"
                            for row in limited["didNotSettle"]))
        settled, _clusters = self.settle(entries, decisions, passes=3)
        self.assertEqual([item["releasedCount"] for item in settled["passes"]], [0])
        self.assertEqual({row["photoId"] for row in settled["didNotSettle"]}, {"z"})
        self.assertEqual(decisions["z"]["destination"], "Models/Gamma")
        self.assertEqual(decisions["w"]["destination"], "Models/Gamma")
        self.assertEqual(_clusters, [])
        self.assertEqual(settled["passes"][0]["newIdentities"], [])

    def test_original_low_member_leaves_only_for_a_clearly_better_established_rival(self):
        stay = "existing member outside a release cohort; settle releases only photos this run placed"

        def fixture(odd_vector, *, voter=False, **extra):
            return [
                self.entry("a1", "Prospects/Alpha", (1, 0, 0)),
                self.entry("a2", "Prospects/Alpha", (1, .05, 0)),
                self.entry("a3", "Prospects/Alpha", (1, -.05, 0)),
                self.entry("b1", "Potentials/Beta", (0, 1, .05)),
                self.entry("b2", "Potentials/Beta", (0, 1, -.05)),
                self.entry("odd", "Prospects/Alpha", odd_vector, voter=voter,
                           stayExemptReason=stay, rivalRelease=True, **extra),
            ]

        decisions = {}
        result, _ = self.settle(fixture((.04, .999, 0)), decisions)
        self.assertEqual(decisions["odd"]["destination"], "Potentials/Beta")
        self.assertEqual(decisions["odd"]["settle"]["releasedFrom"], "Prospects/Alpha")
        # A low-scoring member without a qualifying rival stays home.
        decisions = {}
        result, _ = self.settle(fixture((.04, .1, .995)), decisions)
        self.assertNotIn("odd", decisions)
        self.assertEqual(result["passes"][0]["releasedCount"], 0)
        # A higher-than-cutoff score, core membership, or protection blocks release.
        cases = (
            ((.06, .998, 0), False, {}),
            ((.04, .999, 0), True, {}),
            ((.04, .999, 0), False, {"exemptReason": "protected photo"}),
            ((.04, .999, 0), False, {"rivalRelease": False}),
        )
        for odd_vector, voter, extra in cases:
            decisions = {}
            entries = fixture(odd_vector, voter=voter)
            entries[-1].update(extra)
            result, _ = self.settle(entries, decisions)
            self.assertNotIn("odd", decisions)
            self.assertEqual(result["passes"][0]["releasedCount"], 0)

        decisions = {}
        with mock.patch.object(self.api, "plan_reconciliation", return_value={
            "assignments": [{"photoId": "odd", "destination": "Models/Wrong"}],
            "held": [], "clusters": [],
        }):
            result, _ = self.settle(fixture((.04, .999, 0)), decisions)
        self.assertNotIn("odd", decisions)
        self.assertEqual(result["passes"][0]["released"][0]["moved"], False)
        self.assertEqual(result["passes"][0]["rivalReleaseKept"][0]["rival"], "Potentials/Beta")
        self.assertEqual(result["didNotSettle"][0]["reason"],
                         "rematch did not land at the proven rival; retained at the source")

        decisions = {}
        result, _ = self.settle(fixture((.04, .999, 0)), decisions, passes=0)
        self.assertEqual(result["passCount"], 0)
        self.assertEqual(
            result["didNotSettle"][0]["reason"],
            "existing member outside a release cohort; settle releases only photos this run placed",
        )
        self.assertNotIn("odd", decisions)

    def test_release_preserves_under_minimum_provisional_core_for_audit(self):
        entries = [
            self.entry("p1", "Various", (1, 0, 0), sourceLocation=("Various", "gallery")),
            self.entry("p2", "Various", (1, .01, 0), sourceLocation=("Various", "gallery")),
            self.entry("odd", "Various", (0, 1, 0), voter=False, sourceLocation=("Various", "gallery")),
            self.entry("r1", "Models/Rival", (0, 1, 0)),
            self.entry("r2", "Models/Rival", (0, 1, .01)),
        ]
        decisions = {
            "p1": self.admitted("p1", "Potentials/Pair", "pair"),
            "p2": self.admitted("p2", "Potentials/Pair", "pair"),
            "odd": self.admitted("odd", "Potentials/Pair", "pair"),
        }
        clusters = [{
            "clusterId": "pair", "destination": "Potentials/Pair", "destinationType": "provisional",
            "photoIds": ["p1", "p2", "odd"], "corePhotoIds": ["p1", "p2"],
        }]

        result, retained = self.settle(entries, decisions, clusters)

        self.assertEqual([item["photoId"] for item in result["passes"][0]["released"]], ["odd"])
        self.assertEqual(decisions["odd"]["destination"], "Models/Rival")
        self.assertEqual(retained[0]["photoIds"], ["p1", "p2"])
        self.assertEqual(retained[0]["corePhotoIds"], ["p1", "p2"])
        self.assertEqual(result["passes"][0]["retainedUnderMinimum"], [{
            "identity": "Potentials/Pair", "photoIds": ["p1", "p2"], "minimumUsablePhotos": 3,
        }])

    def test_under_minimum_audit_uses_the_provisional_category_rule(self):
        entries = [
            self.entry("m1", "Various", (1, 0, 0), sourceLocation=("Various", "gallery")),
            self.entry("m2", "Various", (1, .01, 0), sourceLocation=("Various", "gallery")),
        ]
        decisions = {
            pid: self.admitted(pid, "Models/Pair", "pair") for pid in ("m1", "m2")
        }
        clusters = [{
            "clusterId": "pair", "destination": "Models/Pair", "destinationType": "provisional",
            "photoIds": ["m1", "m2"], "corePhotoIds": ["m1", "m2"],
        }]

        result, _retained = self.settle(entries, decisions, clusters)

        self.assertEqual(result["passes"][0]["retainedUnderMinimum"], [{
            "identity": "Models/Pair", "photoIds": ["m1", "m2"], "minimumUsablePhotos": 10,
        }])

    def test_member_above_its_category_bar_is_not_released_as_orange(self):
        policy = copy.deepcopy(self.policy)
        policy["categoryPolicies"]["Potentials"]["photoRouteMinimum"] = .25
        entries = [
            self.entry("p1", "Potentials/Pia", (1, 0, 0)),
            self.entry("p2", "Potentials/Pia", (1, .05, 0)),
            self.entry("p3", "Potentials/Pia", (1, -.05, 0)),
            self.entry("x", "Various", (.27, .963, 0), sourceLocation=("Various", "gallery")),
        ]
        decisions = {"x": self.admitted("x", "Potentials/Pia")}
        result, _timings = self.admission.settle_passes(
            self.api, entries, decisions, [], {}, self.settings, policy, set(), max_passes=3,
        )
        self.assertEqual(result["passes"][0]["releasedCount"], 0)
        self.assertEqual(decisions["x"]["destination"], "Potentials/Pia")

    def test_disabled_and_deterministic(self):
        entries, decisions = self.chain()
        first, _ = self.settle(copy.deepcopy(entries), copy.deepcopy(decisions))
        second, _ = self.settle(copy.deepcopy(entries), copy.deepcopy(decisions))
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))
        reordered = list(reversed(copy.deepcopy(entries)))
        third, _ = self.settle(reordered, copy.deepcopy(decisions))
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(third, sort_keys=True))

    def test_cast_seed_and_protected_members_are_exempt(self):
        entries = [
            self.entry("s1", "Sisters/Cast", (1, 0, 0)),
            self.entry("s2", "Sisters/Cast", (1, .05, 0)),
            self.entry("s3", "Sisters/Cast", (1, .05, .05)),
            self.entry("seed", "Sisters/Cast", (.2, 0, .98), seedOf="Sisters/Cast"),
            self.entry("kept", "Sisters/Cast", (.2, .98, 0), voter=False, exemptReason="protected photo"),
            self.entry("stay", "Sisters/Cast", (.2, -.98, 0), stayExemptReason="existing member outside a release cohort"),
            self.entry("loose", "Sisters/Cast", (.25, 0, -.97)),
        ]
        decisions = {}
        result, clusters = self.settle(entries, decisions)
        released = [item["photoId"] for item in result["passes"][0]["released"]]
        self.assertEqual(released, [])
        reasons = {row["photoId"]: row["reason"] for row in result["didNotSettle"]}
        self.assertEqual(reasons["seed"], "core member retained regardless of score")
        self.assertEqual(reasons["kept"], "protected photo")
        self.assertEqual(reasons["stay"], "core member retained regardless of score")
        self.assertEqual(reasons["loose"], "core member retained regardless of score")
        self.assertEqual(clusters, [])
        self.assertNotIn("loose", decisions)

    def reduced(self, rival):
        entries = [
            self.entry("p1", "Various", (1, 0, 0), sourceLocation=("Various", "gallery")),
            self.entry("p2", "Various", (.2, .98, 0), sourceLocation=("Various", "gallery")),
            self.entry("p3", "Various", (.2, -.98, 0), sourceLocation=("Various", "gallery")),
            self.entry("r1", "Models/Rival", rival),
            self.entry("r2", "Models/Rival", tuple(value + .01 for value in rival)),
        ]
        decisions = {pid: self.admitted(pid, "Potentials/Pair", "pair") for pid in ("p1", "p2", "p3")}
        clusters = [{"clusterId": "pair", "destination": "Potentials/Pair", "destinationType": "provisional",
                     "photoIds": ["p1", "p2", "p3"], "corePhotoIds": ["p1", "p2", "p3"]}]
        result, clusters = self.settle(entries, decisions, clusters)
        return result, decisions, clusters

    def test_orange_core_members_remain_in_under_minimum_provisional_identity(self):
        result, decisions, clusters = self.reduced((0, 0, 1))
        self.assertEqual(result["passes"][0]["released"], [])
        self.assertIn("Potentials/Pair", [cluster["destination"] for cluster in clusters])
        self.assertEqual(sorted(clusters[0]["photoIds"]), ["p1", "p2", "p3"])
        for photo_id in ("p2", "p3"):
            self.assertEqual(decisions[photo_id]["destination"], "Potentials/Pair")
            self.assertEqual(result["didNotSettle"][0]["reason"], "core member retained regardless of score")

        result, decisions, clusters = self.reduced((.5, 0, .866))
        for photo_id in ("p2", "p3"):
            self.assertEqual(decisions[photo_id]["destination"], "Potentials/Pair")
        self.assertEqual(result["passes"][0]["released"], [])

    def test_orange_core_members_remain_when_competing_rival_scores_higher(self):
        entries = [
            self.entry("p1", "Various", (1, 0, 0), sourceLocation=("Various", "gallery")),
            self.entry("p2", "Various", (1, 0, 0), sourceLocation=("Various", "gallery")),
            self.entry("p3", "Various", (.2, .98, 0), sourceLocation=("Various", "gallery")),
            self.entry("p4", "Various", (.2, -.98, 0), sourceLocation=("Various", "gallery")),
            self.entry("r1", "Models/Rival", (0, 0, 1)),
            self.entry("r2", "Models/Rival", (0, .01, 1)),
        ]
        decisions = {pid: self.admitted(pid, "Potentials/Pair", "pair") for pid in ("p1", "p2", "p3", "p4")}
        clusters = [{
            "clusterId": "pair", "destination": "Potentials/Pair", "destinationType": "provisional",
            "photoIds": ["p1", "p2", "p3", "p4"], "corePhotoIds": ["p1", "p2", "p3", "p4"],
        }]
        settled_decisions = copy.deepcopy(decisions)
        result, remaining = self.settle(copy.deepcopy(entries), settled_decisions, copy.deepcopy(clusters))
        self.assertIn("Potentials/Pair", [cluster["destination"] for cluster in remaining])
        self.assertEqual(sorted(remaining[0]["photoIds"]), ["p1", "p2", "p3", "p4"])
        for photo_id in ("p3", "p4"):
            self.assertEqual(settled_decisions[photo_id]["destination"], "Potentials/Pair")
        self.assertEqual(result["passes"][0]["released"], [])

        protected_entries = copy.deepcopy(entries)
        protected_entries[0]["exemptReason"] = "protected photo"
        protected_decisions = {
            pid: self.admitted(pid, "Potentials/Pair", "pair") for pid in ("p1", "p2", "p3", "p4")
        }
        protected_clusters = copy.deepcopy([{
            "clusterId": "pair", "destination": "Potentials/Pair", "destinationType": "provisional",
            "photoIds": ["p1", "p2", "p3", "p4"], "corePhotoIds": ["p1", "p2", "p3", "p4"],
        }])
        result, retained = self.settle(protected_entries, protected_decisions, protected_clusters)
        self.assertIn("Potentials/Pair", [cluster["destination"] for cluster in retained])
        self.assertEqual(protected_decisions["p1"]["destination"], "Potentials/Pair")
        self.assertEqual(result["passes"][0]["releasedCount"], 0)


class RelocatedPreparationTests(unittest.TestCase):
    """A sealed preparation copied byte-for-byte into another Sandbox Working."""

    RUN = ("_reports", "runs", "normal-rebase-sealed-preview")

    def setUp(self):
        scratch = ROOT / "tmp" / "normal-flow-restoration"
        scratch.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temp.cleanup)
        base = pathlib.Path(temp.name).resolve()
        self.original = base / "main" / "Sovereign Territories Sandbox" / "Working"
        self.copy = base / "universe" / "Sovereign Territories Sandbox" / "Working"
        self.original.mkdir(parents=True)
        self.copy.mkdir(parents=True)

    @staticmethod
    def output_for(root):
        return root.joinpath(*RelocatedPreparationTests.RUN, "preparation", "inputs",
                             "_reports", "preparation", "selected")

    def seal(self):
        """Seal a fixture preparation in the original Working and copy it unchanged."""
        import shutil

        from tools.art import image_preparation
        from tools.workflows import comfy_workflows as cw

        cfg = cw.load_cfg()
        source = self.original / "Angels" / "Owner" / "gallery" / "owner_image_907.jpg"
        source.parent.mkdir(parents=True)
        source.write_bytes(b"sealed original bytes")
        run = self.original.joinpath(*self.RUN)
        start, _start_path, start_hash = normal_rebase._write_preparation_origin_start(
            self.original, cfg, run, "lean", [source],
        )
        output = self.output_for(self.original)
        output.mkdir(parents=True)
        (output / "manifest.json").write_text("sealed relocation manifest", encoding="utf-8")
        mirror = output.parents[2]
        relative = source.relative_to(self.original).as_posix()
        mirrored = mirror / pathlib.PurePosixPath(relative)
        mirrored.parent.mkdir(parents=True)
        mirrored.write_bytes(source.read_bytes())
        data = {
            "recipe": image_preparation.RECIPE, "storageMode": "lean",
            "configurationReceipt": cw.storage_configuration_receipt(cfg, mirror, {
                "runOutput": output, "temporaryRoot": cw.storage_root(cfg, "temporary", root=mirror),
            }),
            "photos": [{"source": relative, "sourceSha256": metadata.content_sha256(source)}],
        }
        normal_rebase._write_preparation_origin_complete(
            self.original, cfg, "lean", [source], (output, data, {}), start, start_hash,
        )
        shutil.copytree(run, self.copy.joinpath(*self.RUN))
        arrival = self.copy / "Various" / "gallery" / "owner_image_907.jpg"
        arrival.parent.mkdir(parents=True)
        arrival.write_bytes(source.read_bytes())
        return cfg, data, relative, arrival

    def test_relocated_origin_binds_only_the_exact_sealed_relative_path(self):
        _cfg, _data, _relative, _arrival = self.seal()
        manifest_hash = metadata.content_sha256(self.output_for(self.copy) / "manifest.json")
        self.assertIsNone(normal_products.relocated_origin(
            self.original, self.output_for(self.original), manifest_hash))
        relocation = normal_products.relocated_origin(self.copy, self.output_for(self.copy), manifest_hash)
        self.assertEqual(relocation, {
            "originalRoot": str(self.original),
            "originalPreparationRoot": str(self.output_for(self.original)),
            "originalMirror": str(self.output_for(self.original).parents[2]),
        })
        with self.assertRaisesRegex(ValueError, "does not bind this manifest"):
            normal_products.relocated_origin(self.copy, self.output_for(self.copy), "0" * 64)
        moved = self.copy / "_reports" / "runs" / "elsewhere"
        moved.mkdir(parents=True)
        nested = moved / "normal-rebase-sealed-preview"
        import shutil
        shutil.copytree(self.copy.joinpath(*self.RUN), nested)
        nested_output = nested.joinpath("preparation", "inputs", "_reports", "preparation", "selected")
        with self.assertRaisesRegex(ValueError, "keep its sealed path"):
            normal_products.relocated_origin(self.copy, nested_output, manifest_hash)
        outside = self.copy.parents[1] / "Not A Sandbox" / "Working"
        shutil.copytree(self.copy.joinpath(*self.RUN), outside.joinpath(*self.RUN))
        with self.assertRaisesRegex(ValueError, "restricted to Sandbox Working"):
            normal_products.relocated_origin(outside, self.output_for(outside), manifest_hash)

    def test_relocated_reuse_verifies_with_recorded_mirror_and_binds_by_content(self):
        cfg, data, relative, arrival = self.seal()
        output = self.output_for(self.copy)
        manifest_hash = metadata.content_sha256(output / "manifest.json")
        native = output / "native.jpg"
        native.write_bytes(b"prepared native")
        fake_module = SimpleNamespace(verify=mock.Mock(return_value=data))
        with mock.patch.dict("sys.modules", {"image_preparation": fake_module}), \
                mock.patch("tools.art.likeness_library.clean_preparation.selected_path", return_value=native):
            with self.assertRaisesRegex(ValueError, "exact current selected source set"):
                normal_products.reuse_prepared(self.copy, output, [arrival], "lean", manifest_hash)
            prepared = normal_products.reuse_prepared(
                self.copy, output, [arrival], "lean", manifest_hash, allow_subset=True,
            )
        fake_module.verify.assert_called_with(
            output.parents[2], output, recorded_root=str(self.output_for(self.original).parents[2]),
        )
        self.assertEqual(fake_module.verify.call_args_list[0], mock.call(output.parents[2], output))
        arrival_relative = arrival.relative_to(self.copy).as_posix()
        self.assertEqual(prepared[2], {arrival_relative: native})
        self.assertEqual(prepared[1]["reuseSourceAliases"], {
            arrival_relative: {"preparedSource": relative, "sourceSha256": metadata.content_sha256(arrival)},
        })
        binding = normal_rebase._validate_preparation_reuse(self.copy, cfg, "lean", prepared, [arrival])
        self.assertEqual(binding["generationProvenance"], "origin-sealed")
        self.assertEqual(binding["relocatedFrom"], prepared[1]["reuseRelocation"])
        self.assertEqual(binding["path"], str(output))

        forged = {**prepared[1], "reuseRelocation": {**prepared[1]["reuseRelocation"], "originalRoot": "C:\\Other"}}
        with self.assertRaisesRegex(ValueError, "relocation differs from its origin seal"):
            normal_rebase._validate_preparation_reuse(self.copy, cfg, "lean", (output, forged, prepared[2]), [arrival])
        unrelated = self.copy / "Various" / "gallery" / "other_image_1.jpg"
        unrelated.write_bytes(b"not sealed")
        with mock.patch.dict("sys.modules", {"image_preparation": fake_module}), \
                mock.patch("tools.art.likeness_library.clean_preparation.selected_path", return_value=native), \
                self.assertRaisesRegex(ValueError, "does not cover"):
            normal_products.reuse_prepared(self.copy, output, [unrelated], "lean", manifest_hash, allow_subset=True)


class StepClockTests(unittest.TestCase):
    def test_each_step_is_announced_at_start_and_timed_until_the_next(self):
        from tools.art.likeness_library.step_clock import StepClock

        ticks, lines = iter([0., 4., 4., 10.]), []
        clock = StepClock("Admission", clock=lambda: next(ticks), emit=lines.append, now=lambda: "12:00:00")
        clock.start("two-round admission")
        self.assertEqual(lines, ["[12:00:00] Admission: two-round admission started."])
        clock.start("settle")
        clock.stop()
        clock.stop()
        self.assertEqual(clock.steps, [
            {"step": "two-round admission", "durationSeconds": 4.},
            {"step": "settle", "durationSeconds": 6.},
        ])
        self.assertEqual(lines[-1], "[12:00:00] Admission: settle finished in 6.0s.")


if __name__ == "__main__":
    unittest.main()
