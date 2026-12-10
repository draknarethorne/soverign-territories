"""Fixture-only integration of initial Gallery release and preview binding."""
import copy
import contextlib
import hashlib
import io
import json
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.art.likeness_library import metadata, normal_rebase
from tools.art.likeness_library.maintenance import _validate_permissions as real_validate_permissions
from tools.art.likeness_library.normal_finish import check_batch as real_check_batch
from tools.art.likeness_library.reconciliation import plan_reconciliation
from tools.art.likeness_library.tests import test_normal_rebase as fixtures


class SingleVotePerContentTests(unittest.TestCase):
    def test_unresolved_release_goes_to_highest_rival_review_or_various(self):
        from tools.art.likeness_library import normal_admission

        held = {"photoId": "photo:x", "reason": "held", "preserveStaged": True}
        rivals = [{"folder": "Sisters/Drakness", "score": .34}, {"folder": "Potentials/A", "score": .3}]
        placed = normal_admission.unresolved_release_review(held, rivals)
        self.assertEqual(placed["reviewDestination"], "Sisters/Drakness/review")
        self.assertFalse(placed["preserveStaged"])
        self.assertFalse(placed["referenceEligible"])
        self.assertIsNone(placed["destination"])
        locked = normal_admission.unresolved_release_review(held, rivals, locked=True)
        self.assertEqual(locked["reviewDestination"], "Potentials/A/review")
        none = normal_admission.unresolved_release_review(held, [])
        self.assertEqual(none["reviewDestination"], "Various/review")
        self.assertIsNone(none["unresolvedReleaseReview"]["score"])
        self.assertTrue(held["preserveStaged"])

    def test_staged_unformed_source_warns_but_missing_or_duplicate_decision_blocks(self):
        from tools.art.likeness_library import named_intake

        candidates = [{"photoId": pid} for pid in ("photo:placed", "photo:staged", "photo:missing", "photo:twice")]
        decisions = [
            {"photoId": "photo:placed", "destination": "Models/A/gallery/a.jpg"},
            {"photoId": "photo:staged", "preserveStaged": True},
            {"photoId": "photo:twice", "destination": "Models/A/gallery/b.jpg"},
            {"photoId": "photo:twice", "reviewDestination": "Models/B/review"},
        ]
        blockers, warnings = named_intake.classify_unformed_sources(candidates, decisions)
        self.assertEqual(blockers, ["photo:missing", "photo:twice"])
        self.assertEqual(warnings, ["photo:staged"])

    def test_distinct_sources_with_identical_prepared_measurement_keep_one_vote(self):
        rows = [
            {"photoId": pid, "currentPath": path, "sha256": source, "measurementSha256": measured,
             "referenceEligible": eligible}
            for pid, path, source, measured, eligible in (
                ("photo:b", "Sisters/A/gallery/b.jpg", "1" * 64, "a" * 64, True),
                ("photo:a", "Sisters/A/gallery/a.jpg", "2" * 64, "a" * 64, True),
                ("photo:c", "Sisters/A/gallery/c.jpg", "3" * 64, "c" * 64, True),
                ("photo:d", "Sisters/A/gallery/d.jpg", "3" * 64, "d" * 64, False),
            )
        ]
        records = normal_rebase._single_vote_per_content(rows)
        self.assertEqual([row["referenceEligible"] for row in rows], [False, True, True, False])
        self.assertEqual(records, [{
            "keeper": "photo:a", "nonVoting": ["photo:b"],
            "paths": ["Sisters/A/gallery/a.jpg", "Sisters/A/gallery/b.jpg"],
        }])


class FreshRebaseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.NormalRebaseTests(methodName="runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        f = self.fixture
        self.paths = [
            f.photo("Prospects/Owner/gallery/owner_image_101.jpg", b"owner one"),
            f.photo("Prospects/Owner/gallery/owner_image_102.jpg", b"owner two"),
            f.photo("Prospects/Owner/gallery/owner_image_103.jpg", b"outlier"),
            f.photo("Prospects/Owner/gallery/owner_image_104.jpg", b"owner one"),
            f.photo("Models/Rival/gallery/rival_image_201.jpg", b"rival one"),
            f.photo("Models/Rival/gallery/rival_image_202.jpg", b"rival two"),
            f.photo("Prospects/Owner/gallery/owner_image_105.jpg", b"owner three"),
        ]
        folders = [
            ("Prospects", "Owner", f.root / "Prospects" / "Owner"),
            ("Models", "Rival", f.root / "Models" / "Rival"),
        ]
        self.api = f.stub_api(folders)
        base_space = self.api.Space

        class FixtureSpace(base_space):
            def __init__(self, photos, settings, mean=None):
                super().__init__(photos, settings, mean=np.zeros(3))

        self.api.Space = FixtureSpace
        self.model = {"fixture": "local-model"}
        self.model_id = hashlib.sha256(
            json.dumps(self.model, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        self.api.Embedder._model_identity = lambda _self, _cv2: (self.model, self.model_id)
        self.api.plan_reconciliation = plan_reconciliation
        self.api.invent_name = lambda seed, _taken: "Fixture-" + seed[:8]
        metadata.save_catalog(f.empty_catalog(), f.root / ".likeness-library.json")
        target = np.array([-.5, np.sqrt(.75), 0.])
        self.vectors = {
            "owner one": [1., 0., 0.],
            "owner two": [.8, .6, 0.],
            "owner three": [.7, np.sqrt(.51), 0.],
            "outlier": [-.55, np.sqrt(1 - .55 ** 2), 0.],
            "rival one": (np.sqrt(.84) * target + np.array([0., 0., .4])).tolist(),
            "rival two": (np.sqrt(.84) * target - np.array([0., 0., .4])).tolist(),
        }
        self.stack = self.enterContext(mock.patch.object(normal_rebase, "is_sandbox_working_path", return_value=True))
        self.enterContext(mock.patch.object(normal_rebase, "_infer", side_effect=self.infer))
        self.real_bindings = normal_rebase._bindings
        self.enterContext(mock.patch.object(normal_rebase, "_bindings", return_value={"fixture": "bound"}))
        self.enterContext(mock.patch.object(normal_rebase, "_fragment_evidence", return_value={}))
        self.enterContext(mock.patch.object(
            normal_rebase.normal_finish, "check_batch",
            side_effect=lambda _api, _space, _catalog, _policy, moves, **_kw: (
                list(moves), {"passCount": 1, "frozenRivals": {}, "corrections": []},
            ),
        ))
        self.permissions = self.enterContext(mock.patch.object(normal_rebase.maintenance, "_validate_permissions"))

    def infer(self, _api, _cache, _embed, path, **_kwargs):
        vector = self.vectors[pathlib.Path(path).read_bytes().decode()]
        checksum = metadata.content_sha256(path)
        return checksum, {
            "v": vector, "faces": 1, "px": 1000, "t": "fixture",
            "alignmentEvidence": {
                "state": "read-only-not-persisted", "sourceSha256": checksum,
                "model": self.model, "modelId": self.model_id,
            },
        }

    def plan(self, **kwargs):
        return normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api,
            fresh_source_release=True, **kwargs,
        )[0]

    def test_disposable_rebase_mode_is_bound_to_preview(self):
        report = self.plan(disposable_no_backup=True)
        self.assertTrue(report["disposableNoBackup"])
        self.assertIn("reset-only", report["sourceConservation"]["selectedSourceRecovery"])
        replay = self.plan(for_apply=True, reuse_plan=report, disposable_no_backup=True)
        self.assertTrue(replay["disposableNoBackup"])
        with self.assertRaisesRegex(ValueError, "differs from preview"):
            self.plan(for_apply=True, reuse_plan=report)

    def test_loose_ambiguous_face_moves_from_gallery_to_individual_review(self):
        from tools.art.likeness_library import maintenance

        source = self.fixture.photo("Various/gallery/various_image_401.jpg", b"ambiguous face")
        self.api.cw.photo_folders(None, None).append(("Various", "Various", self.fixture.root / "Various"))
        self.vectors["ambiguous face"] = [0., 0., 1.]
        ambiguous = [True]

        def infer(api, cache, embedder, path, **kwargs):
            digest, measurement = self.infer(api, cache, embedder, path, **kwargs)
            if pathlib.Path(path).read_bytes() == b"ambiguous face" and ambiguous[0]:
                measurement.update(faces=2, f2=.7)
            return digest, measurement

        with mock.patch.object(normal_rebase, "_infer", side_effect=infer):
            report = self.plan()
            move = next(row for row in report["moves"] if row["photoId"] == "photo:image_401")
            self.assertTrue(move["destination"].startswith("Various/review/"))
            self.assertFalse(move["referenceEligible"])
            catalog = maintenance._updated_catalog(
                metadata.load_catalog(self.fixture.root / ".likeness-library.json"),
                [move], normal_rebase.load_policy(),
            )
            self.assertTrue(catalog["photos"]["photo:image_401"]["membership"]["manualIntakeOnly"])
            metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
            destination = self.fixture.root / pathlib.PurePosixPath(move["destination"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            source.rename(destination)
            ambiguous[0] = False
            self.vectors["ambiguous face"] = [1., 0., 0.]
            later = self.plan()
        self.assertNotIn("photo:image_401", {row["photoId"] for row in later["moves"]})
        held = next(row for row in later["held"] if row["photoId"] == "photo:image_401")
        self.assertTrue(held["preserveStaged"])

    def _selected_disposable_fixture(self, *, third=False):
        first = self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({"trusted one": [0., 0., 1.], "trusted two": [.2, 0., np.sqrt(.96)]})
        extra = []
        if third:
            extra.append(self.fixture.photo("Various/Trusted/gallery/facebook_1_399.jpg", b"trusted extra"))
            self.vectors["trusted extra"] = [.1, 0., np.sqrt(.99)]
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second, *extra]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

    def _add_trusted_fixture_member(self, vector):
        extra = self.fixture.photo("Various/Trusted/gallery/facebook_1_399.jpg", b"trusted extra")
        self.vectors["trusted extra"] = vector
        self.paths.append(extra)
        return extra

    def test_new_named_pair_routes_individually_to_clear_existing_identity(self):
        from tools.art.likeness_library import (
            maintenance, normal_finish, normal_named_import, normal_products, normal_transaction, sandbox,
        )

        self._selected_disposable_fixture()
        direct = self.fixture.root / "Various" / "Trusted" / "facebook_1_301.jpg"
        (direct.parent / "gallery" / direct.name).rename(direct)
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "unformed-pair", api=self.api)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "unformed-pair", api=self.api)
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            owner_id = next(pid for pid, person in catalog["people"].items()
                            if person["folder"] == "Prospects/Owner")
            selected_moves = {
                move["photoId"]: move for move in selected["proposedMoves"]
                if move["photoId"] in ("photo:image_301", "photo:image_302")
            }
            for photo_id in ("photo:image_301", "photo:image_302"):
                membership = catalog["photos"][photo_id]["membership"]
                self.assertEqual(membership["personId"], owner_id)
                self.assertNotIn("manualIntakeOnly", membership)
                self.assertEqual(membership["coreUse"], selected_moves[photo_id]["referenceEligible"])
            normal_named_import.check_or_recover(
                self.fixture.root, "unformed-pair", api=self.api, recover=True, recover_apply=True,
            )
        self.assertEqual(direct.read_bytes(), b"trusted one")
        rebase = self.plan(trusted_named_intake=True)
        selected_pair = [move for move in selected["proposedMoves"] if move["photoId"] in {
            "photo:image_301", "photo:image_302",
        }]
        self.assertEqual(len(selected_pair), 2)
        self.assertTrue(all(move["destination"].startswith("Prospects/Owner/gallery/") for move in selected_pair))
        self.assertTrue(all(move.get("normalAdmission") for move in selected_pair))
        self.assertFalse(selected["trustedSourceAssessmentPublicationBlocked"])
        # L1 single pass: only the photo that qualifies against the frozen core
        # joins; the other no longer rides on its newly admitted sibling.
        rebase_pair = {move["photoId"]: move for move in rebase["moves"] if move["photoId"] in {
            "photo:image_301", "photo:image_302",
        }}
        self.assertTrue(rebase_pair["photo:image_302"]["destination"].startswith("Prospects/Owner/gallery/"))
        self.assertTrue(rebase_pair["photo:image_302"].get("normalAdmission"))
        self.assertTrue(rebase_pair["photo:image_301"]["destination"].startswith("Various/review/"))
        self.assertTrue(rebase_pair["photo:image_301"].get("manualIntakeOnly"))
        self.assertFalse(rebase["trustedSourceAssessmentPublicationBlocked"])
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
            trusted_named_intake=True, for_apply=True, reuse_plan=rebase,
        )
        stage = run / "unformed-pair-publication"
        published, updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        rebase_owner_id = next(pid for pid, person in updated["people"].items()
                               if person["folder"] == "Prospects/Owner")
        membership = updated["photos"]["photo:image_302"]["membership"]
        self.assertEqual(membership["personId"], rebase_owner_id)
        self.assertNotIn("manualIntakeOnly", membership)
        self.assertNotEqual(updated["photos"]["photo:image_301"]["membership"].get("personId"), rebase_owner_id)
        journal = run / "unformed-pair-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        from tools.art import library_backup

        create_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: create_backup(*args, stamp="unformed-pair-rebase", **kwargs),
        ):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="unformed-pair",
                expected_sources={**report["sourceHashes"], **removed},
                expected_staged={row["native"]: row["sha256"] for row in published},
                retire_folders=report["emptiedIdentityRetirement"]["folders"],
            )
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(direct.read_bytes(), b"trusted one")

    def test_new_named_ten_usable_photos_form_model_in_both_paths(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        self._selected_disposable_fixture()
        cache = self.api.Cache(None)
        for number in range(310, 318):
            label = f"model source {number}"
            path = self.fixture.photo(f"Various/Trusted/gallery/facebook_1_{number}.jpg", label.encode())
            x = .02 * (number - 314)
            self.vectors[label] = [x, 0., np.sqrt(1 - x * x)]
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        rebase = self.plan(trusted_named_intake=True)
        replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "ten-model", api=self.api)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "ten-model", api=self.api)
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            model = next(person for person in catalog["people"].values() if person["folder"] == "Models/Trusted")
            self.assertEqual(model["folder"], "Models/Trusted")
            normal_named_import.check_or_recover(
                self.fixture.root, "ten-model", api=self.api, recover=True, recover_apply=True,
            )
            after_rollback = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
            self.assertEqual(after_rollback["finalNamedFormation"]["Trusted"]["usablePhotos"], 10)
            after_rollback_rebase = self.plan(trusted_named_intake=True)
            self.assertEqual(after_rollback_rebase["finalNamedFormation"]["Trusted"]["usablePhotos"], 10)
        self.assertEqual(selected["bindings"]["Trusted"], "Models/Trusted")
        self.assertEqual(rebase["trustedNamedBindings"]["Trusted"], "Models/Trusted")
        self.assertEqual(replay["finalNamedFormation"]["Trusted"]["usablePhotos"], 10)

    def test_new_named_three_raw_with_one_low_quality_does_not_form_identity(self):
        from tools.art.likeness_library import normal_named_import

        self._selected_disposable_fixture()
        poor = self.fixture.photo("Various/Trusted/gallery/facebook_1_303.jpg", b"poor source")
        self.vectors["poor source"] = [0., 0., 1.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, poor)
        measurement["px"] = 1
        cache.emb[cache.sha(poor)] = measurement

        def infer(api, cache, embedder, path, **kwargs):
            digest, measured = self.infer(api, cache, embedder, path, **kwargs)
            if pathlib.Path(path) == poor:
                measured["px"] = 1
            return digest, measured

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        with mock.patch.object(normal_rebase, "_infer", side_effect=infer):
            rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertEqual(report["unformedNamedSources"]["Trusted"]["usablePhotos"], 2)
            bindings = report.get("bindings", report.get("trustedNamedBindings"))
            self.assertNotIn("Trusted", bindings)

    def _cast_correction_fixture(self, *, current="Old Person"):
        self._selected_disposable_fixture()
        third = self.fixture.photo("Various/Trusted/gallery/facebook_1_303.jpg", b"trusted three")
        fourth = self.fixture.photo("Various/Trusted/gallery/facebook_1_304.jpg", b"trusted four")
        height = np.sqrt(1 - .32 ** 2)
        self.vectors.update({
            "trusted one": [.32, 0., height], "trusted two": [-.32, 0., height],
            "trusted three": [0., .32, height], "trusted four": [0., -.32, height],
        })
        cache = self.api.Cache(None)
        for path in (
            self.fixture.root / "Various" / "Trusted" / "gallery" / "facebook_1_301.jpg",
            self.fixture.root / "Various" / "Trusted" / "gallery" / "facebook_1_302.jpg",
            third, fourth,
        ):
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        history = self.fixture.photo(
            "Sisters/Trusted/gallery/z_old_person.txt",
            f"name: {current}\n2025-01-01 original history\n".encode(),
        )
        person_id = "person_" + "c" * 32
        catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Sisters/Trusted", "displayName": "Trusted",
            "folderHistory": [], "identityAnchors": [], "protected": False,
            "names": {"originalName": "Old Original", "currentName": current,
                      "originalSource": "recorded-history"},
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        return person_id, history

    def _differently_named_cast_fixture(self):
        person_id, history = self._cast_correction_fixture()
        folder = history.parent.parent.with_name("Slot")
        history.parent.parent.rename(folder)
        catalogue = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalogue)
        catalog["people"][person_id].update(folder="Sisters/Slot", displayName="Slot")
        metadata.save_catalog(catalog, catalogue)
        return person_id, folder / "gallery" / history.name

    def _automatic_cast_fixture(self):
        person_id, history = self._differently_named_cast_fixture()
        root = self.fixture.root
        catalogue = root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalogue)
        cast_paths = []
        for index, vector in enumerate((
            [.6, 0., .8], [-.6, 0., .8], [0., .6, .8], [0., -.6, .8],
        )):
            label = f"cast old {index}"
            path = self.fixture.photo(f"Sisters/Slot/gallery/slot_image_{400001 + index}.jpg", label.encode())
            self.vectors[label] = vector
            cast_paths.append(path)
        duplicate = self.fixture.photo("Sisters/Slot/gallery/slot_image_400009.jpg", b"trusted one")
        for group, folder, paths in (
            ("Sisters", "Slot", cast_paths + [duplicate]),
            ("Prospects", "Owner", [path for path in self.paths if "Owner" in path.parts]),
            ("Models", "Rival", [path for path in self.paths if "Rival" in path.parts]),
        ):
            owner_id = person_id if group == "Sisters" else "person_" + ("d" if group == "Prospects" else "e") * 32
            if owner_id not in catalog["people"]:
                catalog["people"][owner_id] = {
                    "id": owner_id, "folder": f"{group}/{folder}", "displayName": folder,
                    "folderHistory": [], "identityAnchors": [], "protected": False,
                }
            for path in paths:
                catalog["photos"][metadata.photo_id_from_name(path.name)] = {
                    "contentSha256": metadata.content_sha256(path), "protected": False,
                    "membership": {"personId": owner_id, "groupId": None, "status": "supported",
                                   "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64},
                }
        metadata.save_catalog(catalog, catalogue)
        cache = self.api.Cache(None)
        for path in cast_paths + [duplicate]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        return person_id, history, catalogue, cast_paths, duplicate

    def test_automatic_cast_selection_uses_independent_evidence_in_both_paths(self):
        from tools.art import library_backup
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        person_id, history, catalogue, cast_paths, duplicate = self._automatic_cast_fixture()
        root = self.fixture.root
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            selected = normal_named_import.preview(root, ["Trusted"], api=self.api)
            rebase = self.plan(trusted_named_intake=True)
            replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
            altered = copy.deepcopy(rebase)
            altered["automaticCastEvidence"]["choices"]["Trusted"] = "Sisters/Other"
            with self.assertRaisesRegex(ValueError, "automatic cast evidence.*changed"):
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=altered)
        self.assertEqual(selected["bindings"]["Trusted"], "Sisters/Slot")
        self.assertEqual(rebase["trustedNamedBindings"]["Trusted"], "Sisters/Slot")
        self.assertEqual(selected["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
        self.assertEqual(rebase["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
        self.assertEqual(replay["automaticCastEvidence"], rebase["automaticCastEvidence"])
        self.assertIn(duplicate.relative_to(root).as_posix(), selected["duplicateArchives"])
        self.assertIn(duplicate.relative_to(root).as_posix(), rebase["duplicateArchives"])
        self.assertFalse(selected["castNameCorrections"]["held"], selected["castNameCorrections"])
        self.assertFalse(rebase["castNameCorrections"]["held"], rebase["castNameCorrections"])
        original_files = {path: path.read_bytes() for path in [*self.paths, *cast_paths, duplicate, history, catalogue]}
        original_files.update({
            path: path.read_bytes() for path in (root / "Various" / "Trusted" / "gallery").glob("*.jpg")
        })
        backup = library_backup.create_backup
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(library_backup, "create_backup",
                                  side_effect=lambda *args, **kwargs: backup(*args, stamp="auto-cast", **kwargs)):
            path, bound = normal_named_import.bind_preview(root, ["Trusted"], "auto-cast", api=self.api)
            self.assertEqual(bound["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
            document = json.loads(path.read_text(encoding="utf-8"))
            document["plan"]["automaticCastEvidence"]["choices"]["Trusted"] = "Sisters/Other"
            path.write_text(json.dumps(document), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "evidence changed since preview"):
                normal_named_import.apply(root, ["Trusted"], "auto-cast", api=self.api)
            document["plan"] = bound
            path.write_text(json.dumps(document), encoding="utf-8")
            normal_named_import.apply(root, ["Trusted"], "auto-cast", api=self.api)
            normal_named_import.check_or_recover(root, "auto-cast", api=self.api)
            normal_named_import.check_or_recover(root, "auto-cast", api=self.api, recover=True, recover_apply=True)
        self.assertEqual({path: path.read_bytes() for path in original_files}, original_files)

    def test_automatic_cast_blocked_preview_does_not_authorize_provisional_moves(self):
        from tools.art.likeness_library import named_intake

        self._automatic_cast_fixture()
        assess = named_intake.assess_trusted_sources

        def held(*args, **kwargs):
            return [{**row, "status": "hold", "reason": "fixture ambiguity"}
                    for row in assess(*args, **kwargs)]

        with mock.patch.object(named_intake, "assess_trusted_sources", side_effect=held):
            report = self.plan(trusted_named_intake=True)
            self.assertEqual(report["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
            self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
            self.assertFalse(report["publicationPermissionsVerified"])
            self.assertTrue(any(row.get("trustedNamedIntake") for row in report["moves"]))
            self.assertNotIn("trustedJointGroupingEvidence", report)
            with self.assertRaisesRegex(ValueError, "publication is blocked|cast name correction is held"):
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=report)

    def test_blocked_preview_stops_without_joint_diagnostic_or_apply(self):
        from tools.art.likeness_library import named_intake

        self._automatic_cast_fixture()
        assess = named_intake.assess_trusted_sources

        def held(*args, **kwargs):
            return [{**row, "status": "hold", "reason": "fixture ambiguity"}
                    for row in assess(*args, **kwargs)]

        self.assertFalse(hasattr(named_intake, "preview_joint_regrouping"))
        output = io.StringIO()
        with mock.patch.object(named_intake, "assess_trusted_sources", side_effect=held), \
                contextlib.redirect_stdout(output):
            report = self.plan(trusted_named_intake=True)
        self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
        self.assertFalse(report["publicationPermissionsVerified"])
        self.assertNotIn("trustedJointGroupingEvidence", report)
        self.assertNotIn("trustedJointGroupingDiagnostic", report)
        self.assertNotIn("deep joint diagnostic", json.dumps(report))
        self.assertIn("Trusted placement pass 1: comparison 1", output.getvalue())

        receipt = self.fixture.root / "blocked-preview.json"
        receipt.write_text(json.dumps({
            "kind": "normal-rebase-preview", "schemaVersion": 1, "status": "preview",
            "root": str(self.fixture.root), "runId": "fresh-fixture", "profile": "fast",
            "implementationSHA256": metadata.content_sha256(pathlib.Path(normal_rebase.__file__)),
            "bindings": {"fixture": "bound"}, "plan": report,
        }), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "blocks publication"):
            normal_rebase._preview_for_apply(
                self.fixture.root, receipt, "fresh-fixture", "fast", {"fixture": "bound"},
            )

    def test_skip_joint_diagnostic_option_is_retired(self):
        for args in (
            ["--skip-joint-diagnostic"],
            ["--trusted-named-intake", "--fresh-source-release", "--skip-joint-diagnostic", "--dry-run"],
        ):
            stderr = io.StringIO()
            with self.subTest(args=args), contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    normal_rebase.main(args)
                self.assertEqual(error.exception.code, 2)
                self.assertIn("unrecognized arguments: --skip-joint-diagnostic", stderr.getvalue())

    def test_automatic_cast_native_profiles_bind_and_recover(self):
        from tools.art import library_backup
        from tools.art.likeness_library import (
            derivatives, maintenance, normal_finish, normal_named_import, normal_products,
            retained_preparation, sandbox,
        )

        person_id, history, catalogue, _cast_paths, _duplicate = self._automatic_cast_fixture()
        root = self.fixture.root
        before_catalogue, before_history = catalogue.read_bytes(), history.read_bytes()
        self.api.Embedder.model_id = self.model_id
        original_backup = library_backup.create_backup
        prepared_results = {}

        def prepare(root, _cfg, run, profile, sources, **_kwargs):
            output = run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
            output.mkdir(parents=True)
            (output / "manifest.json").write_text(profile, encoding="utf-8")
            native = {}
            for index, source in enumerate(sources):
                target = output / f"{index}.jpg"
                payload = profile + "-native-" + source.read_bytes().decode()
                target.write_bytes(payload.encode())
                self.vectors[payload] = self.vectors[source.read_bytes().decode()]
                native[source.relative_to(root).as_posix()] = target
            result = (output, {"recipe": {"id": "fixture"},
                               "photos": [{"source": path} for path in native]}, native)
            prepared_results[str(output)] = result
            return result, {"seal": "fixture"}

        def reuse(root, output, sources, _profile, expected, **_kwargs):
            if metadata.content_sha256(pathlib.Path(output) / "manifest.json") != expected:
                raise ValueError("fixture preparation manifest changed")
            result = prepared_results[str(output)]
            if set(result[2]) != {path.relative_to(root).as_posix() for path in sources}:
                raise ValueError("fixture preparation scope changed")
            return result

        def infer(path):
            return {**self.infer(None, None, None, path)[1], "s": .9, "f2": 0.}

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(normal_named_import, "_preparation_start_binding",
                                  side_effect=lambda _root, _names, _run, _profile, inventory, *_args:
                                  {"inventory": inventory}), \
                mock.patch.object(normal_rebase, "_prepare_with_origin", side_effect=prepare), \
                mock.patch.object(normal_rebase, "_validate_preparation_reuse",
                                  return_value={"generationSeal": {"seal": "fixture"}}), \
                mock.patch.object(normal_products, "reuse_prepared", side_effect=reuse), \
                mock.patch.object(retained_preparation, "stage_photo"), \
                mock.patch.object(derivatives, "maintain", return_value=([], [])), \
                mock.patch.object(derivatives, "verified", side_effect=ValueError("no derivative")), \
                mock.patch.object(derivatives, "expected_unavailability", return_value="fixture"), \
                mock.patch.object(self.api.Embedder, "__call__", side_effect=infer, create=True):
            for profile in ("lean", "full"):
                with self.subTest(profile=profile):
                    run_id = "auto-native-" + profile
                    with mock.patch.object(
                        library_backup, "create_backup",
                        side_effect=lambda *args, **kwargs: original_backup(*args, stamp=run_id, **kwargs),
                    ):
                        _, report = normal_named_import.bind_preview(root, ["Trusted"], run_id,
                                                                     api=self.api, profile=profile)
                        self.assertEqual(report["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
                        normal_named_import.apply(root, ["Trusted"], run_id, api=self.api, profile=profile)
                        normal_named_import.check_or_recover(root, run_id, api=self.api, profile=profile)
                        self.assertEqual(metadata.load_catalog(catalogue)["people"][person_id]["names"]["currentName"],
                                         "Trusted")
                        normal_named_import.check_or_recover(root, run_id, api=self.api, profile=profile,
                                                            recover=True, recover_apply=True)
                    self.assertEqual((catalogue.read_bytes(), history.read_bytes()), (before_catalogue, before_history))
                    rebase = normal_rebase._plan(
                        root, profile, run_id, api=self.api, fresh_source_release=True, trusted_named_intake=True,
                    )[0]
                    replay = normal_rebase._plan(
                        root, profile, run_id, api=self.api, fresh_source_release=True,
                        trusted_named_intake=True, for_apply=True, reuse_plan=rebase,
                    )[0]
                    self.assertEqual(rebase["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})
                    self.assertEqual(replay["automaticCastEvidence"], rebase["automaticCastEvidence"])

    def test_automatic_cast_measurements_are_refreshed_and_check_is_read_only(self):
        from tools.art.likeness_library import normal_import, normal_named_import, sandbox

        _person, _history, _catalogue, cast_paths, _duplicate = self._automatic_cast_fixture()
        root = self.fixture.root
        cache = self.api.Cache(None)
        path = cast_paths[0]
        del cache.emb[cache.sha(path)]

        def inference(api, current, embedder, source, **kwargs):
            _digest, measurement = self.infer(api, current, embedder, source, **kwargs)
            digest = normal_import._refresh_content_digest(current, source)
            current.emb[digest] = measurement
            return digest, measurement

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(normal_rebase, "_infer", side_effect=inference):
            with self.assertRaisesRegex(ValueError, "prepare selected named measurements"):
                normal_named_import.preview(root, ["Trusted"], api=self.api)
            output, report, refreshed = normal_named_import.prepare_measurements(
                root, ["Trusted"], "auto-measure", api=self.api,
            )
            self.assertIn(path.relative_to(root).as_posix(), refreshed)
            self.assertEqual(report["automaticCastEvidence"]["choices"], {"Trusted": "Sisters/Slot"})

            def cached_only(_api, current, _embedder, source, **_kwargs):
                digest = normal_import._refresh_content_digest(current, source)
                return digest, current.emb[digest]

            with mock.patch.object(normal_rebase, "_infer", side_effect=cached_only), \
                    mock.patch.object(self.api.Embedder, "__call__", side_effect=AssertionError("unexpected inference"),
                                      create=True):
                self.assertEqual(normal_named_import.check_measurements(root, "auto-measure", api=self.api),
                                 (output, report))

    def test_fixed_cast_name_selected_and_rebase_transaction_recovery(self):
        from tools.art import library_backup
        from tools.art.likeness_library import (
            maintenance, named_intake, normal_admission, normal_finish, normal_named_import,
            normal_products, normal_transaction, sandbox,
        )

        person_id, history = self._cast_correction_fixture(current="Trusted")
        before_history = history.read_bytes()
        catalogue_path = self.fixture.root / ".likeness-library.json"
        before_catalogue = catalogue_path.read_bytes()
        create_backup = library_backup.create_backup
        stamps = iter(("cast-selected", "cast-rebase"))

        def backup(*args, **kwargs):
            return create_backup(*args, stamp=next(stamps), **kwargs)

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(library_backup, "create_backup", side_effect=backup):
            _path, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "cast-correction", api=self.api,
            )
            correction = selected["castNameCorrections"]["prepared"][0]
            self.assertEqual((correction["folder"], correction["personId"]), ("Sisters/Trusted", person_id))
            self.assertFalse(selected["castNameCorrections"]["held"])
            history.write_bytes(before_history + b"changed")
            with self.assertRaisesRegex(ValueError, "changed|differs"):
                normal_named_import.apply(self.fixture.root, ["Trusted"], "cast-correction", api=self.api)
            self.assertEqual(catalogue_path.read_bytes(), before_catalogue)
            history.write_bytes(before_history)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "cast-correction", api=self.api)
            normal_named_import.check_or_recover(self.fixture.root, "cast-correction", api=self.api)
            person = metadata.load_catalog(catalogue_path)["people"][person_id]
            self.assertEqual((person["folder"], person["displayName"]), ("Sisters/Trusted", "Trusted"))
            self.assertEqual((person["names"]["originalName"], person["names"]["currentName"]),
                             ("Trusted", "Trusted"))
            self.assertEqual(person["names"]["previousNames"][-1]["originalName"], "Old Original")
            new_history = self.fixture.root / "Sisters" / "Trusted" / "gallery" / "z_trusted.txt"
            self.assertIn(b"2025-01-01 original history", new_history.read_bytes())
            self.assertFalse(history.exists())
            normal_named_import.check_or_recover(
                self.fixture.root, "cast-correction", api=self.api, recover=True, recover_apply=True,
            )
            self.assertEqual(catalogue_path.read_bytes(), before_catalogue)
            self.assertEqual(history.read_bytes(), before_history)
            self.assertFalse(new_history.exists())

            preview = self.plan(trusted_named_intake=True)
            self.assertEqual(preview["castNameCorrections"]["prepared"][0]["personId"], person_id)
            altered = copy.deepcopy(preview)
            altered["castNameCorrections"]["prepared"][0]["name"] = "Tampered"
            with self.assertRaisesRegex(ValueError, "cast name correction evidence differs"):
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=altered)
            report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
                self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
                trusted_named_intake=True, for_apply=True, reuse_plan=preview,
            )
            release = report.get("releasedPhotoBindings")
            stage_catalog = (
                normal_admission.retire_released_catalog(catalog, release, {
                    move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                    for move in report["moves"] if move["photoId"] in {row["photoId"] for row in release}
                })["catalog"] if release is not None else catalog
            )
            stage = run / "publication"
            corrections = report["castNameCorrections"]["prepared"]
            _published, updated, removed = normal_products.stage(
                self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos,
                cfg=cfg, catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
                trusted_named_bindings=report["trustedNamedBindings"],
                trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
                trusted_cast_corrections=corrections,
                **({"released_source_catalog": catalog} if release is not None else {}),
            )
            self.assertEqual(updated["people"][person_id]["names"]["originalName"], "Trusted")
            journal = run / "publication-journal.json"
            sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
            exclusive = [
                new for item in corrections
                for old, new in [named_intake.cast_correction_history_paths(item)] if new != old
            ]
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
                expected_sources={**report["sourceHashes"], **removed}, exclusive_targets=exclusive,
                retire_folders=report["emptiedIdentityRetirement"]["folders"],
            )
            normal_transaction.verify(self.fixture.root, journal)
            self.assertIn(b"2025-01-01 original history", new_history.read_bytes())
            self.assertEqual(metadata.load_catalog(catalogue_path)["people"][person_id]["folder"], "Sisters/Trusted")
            normal_transaction.recover(self.fixture.root, journal, apply=True)
            self.assertEqual(catalogue_path.read_bytes(), before_catalogue)
            self.assertEqual(history.read_bytes(), before_history)
            self.assertFalse(new_history.exists())

    def test_cast_correction_member_evidence_and_original_only(self):
        from tools.art.likeness_library import named_intake

        person_id, history = self._cast_correction_fixture(current="Trusted")
        member = self.fixture.photo("Sisters/Trusted/gallery/trusted_image_901.jpg", b"old member")
        row = {"source": member.relative_to(self.fixture.root).as_posix(), "photoId": "photo:image_901",
               "sourceHash": metadata.content_sha256(member)}
        catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        bindings = {"Trusted": "Sisters/Trusted"}
        held = named_intake.prepare_cast_corrections(
            self.fixture.root, catalog, {}, bindings, [row], [], [], {}, [],
        )
        self.assertEqual(held["prepared"], [])
        self.assertEqual(held["held"][0]["sources"], [row["source"]])
        retained = [{
            "source": row["source"], "photoId": row["photoId"], "normalAdmission": True,
            "referenceVersion": "1" * 64, "destination": "Sisters/Trusted",
            "castAdmission": {"mode": "supported-gallery"},
        }]
        prepared = named_intake.prepare_cast_corrections(
            self.fixture.root, catalog, {}, bindings, [row], retained, [], {}, [],
        )
        self.assertFalse(prepared["held"])
        self.assertEqual(prepared["prepared"][0]["personId"], person_id)
        self.assertEqual(prepared["prepared"][0]["members"][0]["disposition"], "independently-supported")
        with self.assertRaisesRegex(ValueError, "do not cover"):
            named_intake.require_cast_correction_coverage(self.fixture.root, catalog, bindings, [])
        named_intake.require_cast_correction_coverage(
            self.fixture.root, catalog, bindings, prepared["prepared"],
        )
        retained[0]["castAdmission"]["mode"] = "optimistic-gallery"
        self.assertTrue(named_intake.prepare_cast_corrections(
            self.fixture.root, catalog, {}, bindings, [row], retained, [], {}, [],
        )["held"])
        outgoing = {
            "source": row["source"], "photoId": row["photoId"], "sha256": row["sourceHash"],
            "destination": "Various/review/various_image_901.jpg", "normalAdmission": True,
            "referenceVersion": "1" * 64,
        }
        released = named_intake.prepare_cast_corrections(
            self.fixture.root, catalog, {}, bindings, [row], [], [outgoing], {}, [],
        )
        self.assertEqual(released["prepared"][0]["members"][0]["disposition"], "normal-outgoing")
        outgoing["sha256"] = "0" * 64
        self.assertTrue(named_intake.prepare_cast_corrections(
            self.fixture.root, catalog, {}, bindings, [row], [], [outgoing], {}, [],
        )["held"])
        history.write_bytes(b"name: Contradictory\nprevious\n")
        conflict = named_intake.prepare_cast_corrections(
            self.fixture.root, catalog, {}, bindings, [], [], [], {}, [],
        )
        self.assertIn("disagree", conflict["held"][0]["reason"])
        history.write_bytes(b"name: Trusted\n2025-01-01 original history\n")
        self.assertEqual(history.read_bytes(), b"name: Trusted\n2025-01-01 original history\n")

    def test_cast_correction_rolls_back_after_selected_finalizer_failure(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        person_id, history = self._differently_named_cast_fixture()
        catalogue = self.fixture.root / ".likeness-library.json"
        before_catalogue, before_history = catalogue.read_bytes(), history.read_bytes()
        choice = ["Trusted=Sisters/Slot"]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", side_effect=ValueError("injected finalizer failure")):
            normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "cast-failure", api=self.api, cast_choices=choice,
            )
            with self.assertRaisesRegex(OSError, "rolled-back.*injected finalizer failure"):
                normal_named_import.apply(
                    self.fixture.root, ["Trusted"], "cast-failure", api=self.api, cast_choices=choice,
                )
        self.assertEqual(catalogue.read_bytes(), before_catalogue)
        self.assertEqual(history.read_bytes(), before_history)
        self.assertFalse((history.parent / "z_trusted.txt").exists())
        self.assertEqual(metadata.load_catalog(catalogue)["people"][person_id]["folder"], "Sisters/Slot")

    def test_protected_cast_review_member_blocks_correction_in_both_paths(self):
        from tools.art.likeness_library import normal_named_import

        person_id, history = self._cast_correction_fixture(current="Trusted")
        member = self.fixture.photo("Sisters/Trusted/review/trusted_image_901.jpg", b"uncertain old")
        self.vectors["uncertain old"] = [1., 0., 0.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, member)
        cache.emb[cache.sha(member)] = measurement
        catalogue_path = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalogue_path)
        catalog["photos"]["photo:image_901"] = {
            "contentSha256": metadata.content_sha256(member), "protected": True,
            "membership": {"personId": person_id, "groupId": None, "status": "tentative",
                           "coreUse": False, "reason": "fixture", "referenceVersion": "1" * 64},
        }
        metadata.save_catalog(catalog, catalogue_path)
        before = (member.read_bytes(), history.read_bytes(), catalogue_path.read_bytes())
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        self.assertTrue(selected["castNameCorrections"]["held"], selected["retained"])
        rebase = self.plan(trusted_named_intake=True)
        self.assertTrue(rebase["castNameCorrections"]["held"])
        with self.assertRaisesRegex(ValueError, "cast name correction"):
            self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        self.assertEqual((member.read_bytes(), history.read_bytes(), catalogue_path.read_bytes()), before)

    def test_explicit_cast_choice_does_not_override_protected_old_member(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        person_id, history = self._differently_named_cast_fixture()
        member = self.fixture.photo("Sisters/Slot/review/slot_image_901.jpg", b"uncertain old")
        self.vectors["uncertain old"] = [1., 0., 0.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, member)
        cache.emb[cache.sha(member)] = measurement
        catalogue = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalogue)
        catalog["photos"]["photo:image_901"] = {
            "contentSha256": metadata.content_sha256(member), "protected": True,
            "membership": {"personId": person_id, "groupId": None, "status": "tentative",
                           "coreUse": False, "reason": "fixture", "referenceVersion": "1" * 64},
        }
        metadata.save_catalog(catalog, catalogue)
        before = (member.read_bytes(), history.read_bytes(), catalogue.read_bytes())
        choice = ["Trusted=Sisters/Slot"]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            _path, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "protected-choice", api=self.api, cast_choices=choice,
            )
            self.assertTrue(selected["castNameCorrections"]["held"])
            with self.assertRaisesRegex(ValueError, "same-name|cast name correction"):
                normal_named_import.apply(
                    self.fixture.root, ["Trusted"], "protected-choice", api=self.api, cast_choices=choice,
                )
            rebase = self.plan(trusted_named_intake=True, cast_choices=choice)
            self.assertTrue(rebase["castNameCorrections"]["held"])
            with self.assertRaisesRegex(ValueError, "same-name|cast name correction"):
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase, cast_choices=choice)
        self.assertEqual((member.read_bytes(), history.read_bytes(), catalogue.read_bytes()), before)

    def test_explicit_cast_choice_holds_ambiguous_old_review_member(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        _person_id, history = self._differently_named_cast_fixture()
        member = self.fixture.photo("Sisters/Slot/review/slot_image_901.jpg", b"close old")
        self.vectors["close old"] = [np.sqrt(.5), 0., np.sqrt(.5)]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, member)
        cache.emb[cache.sha(member)] = measurement
        catalogue = self.fixture.root / ".likeness-library.json"
        before = (member.read_bytes(), history.read_bytes(), catalogue.read_bytes())
        choice = ["Trusted=Sisters/Slot"]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            _path, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "ambiguous-old", api=self.api, cast_choices=choice,
            )
            self.assertTrue(selected["castNameCorrections"]["held"], selected["retained"])
            with self.assertRaisesRegex(ValueError, "cast name correction"):
                normal_named_import.apply(
                    self.fixture.root, ["Trusted"], "ambiguous-old", api=self.api, cast_choices=choice,
                )
            rebase = self.plan(trusted_named_intake=True, cast_choices=choice)
            self.assertTrue(rebase["castNameCorrections"]["held"])
            with self.assertRaisesRegex(ValueError, "cast name correction"):
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase, cast_choices=choice)
        self.assertEqual((member.read_bytes(), history.read_bytes(), catalogue.read_bytes()), before)

    def test_explicit_cast_choice_does_not_override_another_cast_duplicate(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        _person_id, history = self._differently_named_cast_fixture()
        other = self.fixture.photo("Angels/Other/gallery/other_image_901.jpg", b"trusted one")
        before = (history.read_bytes(), other.read_bytes())
        choice = ["Trusted=Sisters/Slot"]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            with self.assertRaisesRegex(ValueError, "conflicting cast copy.*Angels/Other"):
                normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api, cast_choices=choice)
        with self.assertRaisesRegex(ValueError, "conflicting cast copy.*Angels/Other"):
            self.plan(trusted_named_intake=True, cast_choices=choice)
        self.assertEqual((history.read_bytes(), other.read_bytes()), before)

    def test_character_label_without_person_match_holds_both_paths(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        _person_id, history = self._cast_correction_fixture()
        catalogue = self.fixture.root / ".likeness-library.json"
        before = (history.read_bytes(), catalogue.read_bytes())
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            with self.assertRaisesRegex(ValueError, "character key.*explicit cast slot choice"):
                normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "unchosen", api=self.api)
            with self.assertRaisesRegex(ValueError, "character key.*explicit cast slot choice"):
                self.plan(trusted_named_intake=True)
        self.assertEqual((history.read_bytes(), catalogue.read_bytes()), before)

    def test_nonexact_plausible_cast_conflict_holds_new_name_in_both_paths(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        self._selected_disposable_fixture()
        first = self.fixture.photo("Sisters/Slot/gallery/slot_image_901.jpg", b"cast one")
        second = self.fixture.photo("Sisters/Slot/gallery/slot_image_902.jpg", b"cast two")
        self.api.cw.photo_folders(None, None).append(("Sisters", "Slot", first.parent.parent))
        self.vectors.update({"cast one": [0., 0., 1.], "cast two": [.1, 0., np.sqrt(.99)]})
        cache = self.api.Cache(None)
        for path in (first, second):
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        catalogue = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalogue)
        person_id = "person_" + "f" * 32
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Sisters/Slot", "displayName": "Slot",
            "folderHistory": [], "identityAnchors": [],
            "names": {"originalName": "Different Person", "currentName": "Different Person",
                      "originalSource": "recorded-history"},
        }
        metadata.save_catalog(catalog, catalogue)
        before = catalogue.read_bytes()
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            with self.assertRaisesRegex(ValueError, "plausible cast: Sisters/Slot.*explicit cast resolution"):
                normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
            with self.assertRaisesRegex(ValueError, "plausible cast: Sisters/Slot.*explicit cast resolution"):
                self.plan(trusted_named_intake=True)
            selected = normal_named_import.preview(
                self.fixture.root, ["Trusted"], api=self.api, cast_choices=["Trusted=NEW"],
            )
            rebase = self.plan(trusted_named_intake=True, cast_choices=["Trusted=NEW"])
            self.assertEqual(selected["castSlotChoices"], {"Trusted": "NEW"})
            self.assertEqual(rebase["castSlotChoices"], {"Trusted": "NEW"})
            self.assertNotIn("Trusted", selected["bindings"])
            self.assertEqual(selected["unformedNamedSources"]["Trusted"]["usablePhotos"], 2)
            _path, saved = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "explicit-new", api=self.api, cast_choices=["Trusted=NEW"],
            )
            self.assertEqual(saved["castSlotChoices"], {"Trusted": "NEW"})
            with self.assertRaisesRegex(ValueError, "cast slot choice differs from preview"):
                normal_named_import.apply(self.fixture.root, ["Trusted"], "explicit-new", api=self.api)
            with self.assertRaisesRegex(ValueError, "cast slot choice differs from preview"):
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        self.assertEqual(catalogue.read_bytes(), before)
        self.assertFalse((self.fixture.root / "Prospects" / "Trusted").exists())

    def test_explicit_cast_choice_does_not_override_close_cast_rival(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        _person_id, history = self._differently_named_cast_fixture()
        catalogue = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalogue)
        rival_id = "person_" + "d" * 32
        catalog["people"][rival_id] = {
            "id": rival_id, "folder": "Angels/Other", "displayName": "Other",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        height = np.sqrt(1 - .32 ** 2)
        vectors = ([.32, 0., height], [-.32, 0., height], [0., .32, height], [0., -.32, height])
        cache = self.api.Cache(None)
        for number, vector in enumerate(vectors, start=901):
            payload = f"close rival {number}"
            member = self.fixture.photo(f"Angels/Other/gallery/other_image_{number}.jpg", payload.encode())
            self.vectors[payload] = vector
            _digest, measurement = self.infer(None, None, None, member)
            cache.emb[cache.sha(member)] = measurement
            catalog["photos"][f"photo:image_{number}"] = {
                "contentSha256": metadata.content_sha256(member), "protected": False,
                "membership": {"personId": rival_id, "groupId": None, "status": "supported",
                               "coreUse": True, "reason": "fixture", "referenceVersion": "1" * 64},
            }
        metadata.save_catalog(catalog, catalogue)
        before = (history.read_bytes(), catalogue.read_bytes())
        choice = ["Trusted=Sisters/Slot"]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            _, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "rival-choice", api=self.api, cast_choices=choice,
            )
            self.assertTrue(selected["trustedSourceAssessmentPublicationBlocked"])
            with self.assertRaisesRegex(ValueError, "trusted source assessment"):
                normal_named_import.apply(
                    self.fixture.root, ["Trusted"], "rival-choice", api=self.api, cast_choices=choice,
                )
            rebase = self.plan(trusted_named_intake=True, cast_choices=choice)
            self.assertTrue(rebase["trustedSourceAssessmentPublicationBlocked"])
            with self.assertRaisesRegex(ValueError, "trusted|cast"):
                self.plan(trusted_named_intake=True, cast_choices=choice, for_apply=True, reuse_plan=rebase)
        self.assertEqual((history.read_bytes(), catalogue.read_bytes()), before)

    def test_explicit_cast_choice_survives_measurement_checkpoint_and_check(self):
        from tools.art.likeness_library import engine, normal_named_import, sandbox

        self._differently_named_cast_fixture()
        initial = self.api.Cache(None)
        paths = [self.fixture.root / "Various" / "Trusted" / "gallery" / f"facebook_1_{number}.jpg"
                 for number in (301, 302)]
        for path in paths:
            initial.emb.pop(initial.sha(path))
        for value in initial.emb.values():
            value.update(s=.9, f2=0.)
        source = self.fixture.root / "measurement-source.json"
        source.write_text(json.dumps({
            "stat": initial.stat, "emb": initial.emb, "centeringMean": initial.centering_mean,
            "centeringDomain": initial.centering_domain,
        }), encoding="utf-8")
        source_before = source.read_bytes()
        self.api.Cache = engine.Cache
        self.api.Embedder.model_id = self.model_id
        calls = []

        def inference(path):
            return {**self.infer(None, None, None, path)[1], "s": .9, "f2": 0.}

        def interrupted(path):
            calls.append(path)
            if len(calls) == 2:
                raise RuntimeError("interrupted fixture")
            return inference(path)

        choice = ["Trusted=Sisters/Slot"]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(normal_named_import, "MEASUREMENT_CHECKPOINT_INTERVAL", 1), \
                mock.patch.object(self.api.Embedder, "__call__", side_effect=interrupted, create=True):
            with self.assertRaisesRegex(RuntimeError, "interrupted fixture"):
                normal_named_import.prepare_measurements(
                    self.fixture.root, ["Trusted"], "choice-measure", api=self.api,
                    cache_path=source, cast_choices=choice,
                )
            preview_path, _, _ = normal_named_import._paths(
                self.fixture.root, self.api.configuration(), self.api, "choice-measure",
            )
            checkpoint = preview_path.with_name("normal-named-intake-choice-measure-measurement-checkpoint.json")
            original = checkpoint.read_bytes()
            doc = json.loads(original)
            scope = doc["selectedNamedCheckpoint"]["scope"]
            self.assertEqual(scope["castSlotChoices"], {"Trusted": "Sisters/Slot"})
            with self.assertRaisesRegex(ValueError, "checkpoint's bound selection"):
                normal_named_import.prepare_measurements(
                    self.fixture.root, [], "choice-measure", api=self.api, resume=True, cast_choices=choice,
                )
            scope["castSlotChoices"] = {}
            checkpoint.write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "checkpoint scope or bindings changed"):
                normal_named_import.prepare_measurements(
                    self.fixture.root, [], "choice-measure", api=self.api, resume=True,
                )
            checkpoint.write_bytes(original)
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(self.api.Embedder, "__call__", side_effect=inference, create=True):
            output, report, _ = normal_named_import.prepare_measurements(
                self.fixture.root, [], "choice-measure", api=self.api, resume=True,
            )
            self.assertEqual(report["castSlotChoices"], {"Trusted": "Sisters/Slot"})
            self.assertEqual(normal_named_import.check_measurements(
                self.fixture.root, "choice-measure", api=self.api,
            ), (output, report))
        self.assertEqual(source.read_bytes(), source_before)

    def test_explicit_cast_choice_selected_native_profiles_with_fixture_preparation(self):
        from tools.art import library_backup
        from tools.art.likeness_library import (
            derivatives, maintenance, normal_finish, normal_named_import, normal_products,
            retained_preparation, sandbox,
        )

        person_id, history = self._differently_named_cast_fixture()
        incoming_folder = self.fixture.root / "Various" / "Trusted"
        (incoming_folder / "gallery" / "facebook_1_301.jpg").rename(
            incoming_folder / "facebook_1_301.jpg"
        )
        catalogue = self.fixture.root / ".likeness-library.json"
        before_catalogue, before_history = catalogue.read_bytes(), history.read_bytes()
        self.api.Embedder.model_id = self.model_id
        original_backup = library_backup.create_backup
        choice = ["Trusted=Sisters/Slot"]
        for profile in ("lean", "full"):
            with self.subTest(profile=profile):
                prepared_result = {}

                def prepare(root, _cfg, run, _profile, sources):
                    output = run / "preparation" / "inputs" / "_reports" / "preparation" / "selected"
                    output.mkdir(parents=True)
                    (output / "manifest.json").write_text(profile, encoding="utf-8")
                    native = {}
                    for index, source in enumerate(sources):
                        target = output / f"{index}.jpg"
                        payload = profile + "-native-" + source.read_bytes().decode()
                        target.write_bytes(payload.encode())
                        self.vectors[payload] = self.vectors[source.read_bytes().decode()]
                        native[source.relative_to(root).as_posix()] = target
                    result = (output, {"recipe": {"id": "fixture"},
                                       "photos": [{"source": path} for path in native]}, native)
                    prepared_result["value"] = result
                    return result, {"seal": "fixture"}

                def reuse(_root, output, _sources, _profile, expected):
                    if metadata.content_sha256(pathlib.Path(output) / "manifest.json") != expected:
                        raise ValueError("fixture preparation manifest changed")
                    return prepared_result["value"]

                def infer(path):
                    return {**self.infer(None, None, None, path)[1], "s": .9, "f2": 0.}

                run_id = "choice-native-" + profile
                with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                        mock.patch.object(maintenance, "require_authorization"), \
                        mock.patch.object(normal_finish, "viewers", return_value=[]), \
                        mock.patch.object(normal_named_import, "_preparation_start_binding",
                                          side_effect=lambda _root, _names, _run, _profile, inventory, *_args:
                                          {"inventory": inventory}), \
                        mock.patch.object(normal_rebase, "_prepare_with_origin", side_effect=prepare), \
                        mock.patch.object(normal_rebase, "_validate_preparation_reuse",
                                          return_value={"seal": "fixture"}), \
                        mock.patch.object(normal_products, "reuse_prepared", side_effect=reuse), \
                        mock.patch.object(retained_preparation, "stage_photo"), \
                        mock.patch.object(derivatives, "maintain", return_value=([], [])), \
                        mock.patch.object(derivatives, "verified", side_effect=ValueError("no derivative")), \
                        mock.patch.object(derivatives, "expected_unavailability", return_value="fixture"), \
                        mock.patch.object(self.api.Embedder, "__call__", side_effect=infer, create=True), \
                        mock.patch.object(
                            library_backup, "create_backup",
                            side_effect=lambda *args, **kwargs: original_backup(*args, stamp=run_id, **kwargs),
                        ):
                    _, report = normal_named_import.bind_preview(
                        self.fixture.root, ["Trusted"], run_id, api=self.api, profile=profile,
                        cast_choices=choice,
                    )
                    self.assertEqual(report["castSlotChoices"], {"Trusted": "Sisters/Slot"})
                    with self.assertRaisesRegex(ValueError, "cast slot choice differs"):
                        normal_named_import.apply(self.fixture.root, ["Trusted"], run_id, api=self.api,
                                                  profile=profile)
                    normal_named_import.apply(
                        self.fixture.root, ["Trusted"], run_id, api=self.api, profile=profile,
                        cast_choices=choice,
                    )
                    normal_named_import.check_or_recover(self.fixture.root, run_id, api=self.api, profile=profile)
                    person = metadata.load_catalog(catalogue)["people"][person_id]
                    self.assertEqual((person["folder"], person["names"]["originalName"]),
                                     ("Sisters/Slot", "Trusted"))
                    normal_named_import.check_or_recover(
                        self.fixture.root, run_id, api=self.api, profile=profile, recover=True, recover_apply=True,
                    )
            self.assertTrue(history.is_file(), f"{profile}: fixture not restored; stop before the next profile")
            self.assertEqual((catalogue.read_bytes(), history.read_bytes()), (before_catalogue, before_history))

    def test_fixed_cast_name_rebase_cli_apply_check_recover(self):
        from tools import art
        from tools.art.likeness_library import maintenance, normal_finish
        from tools.workflows import comfy_workflows as cw

        person_id, history = self._cast_correction_fixture(current="Trusted")
        catalogue = self.fixture.root / ".likeness-library.json"
        before_catalogue, before_history = catalogue.read_bytes(), history.read_bytes()
        self.api.Cache(None).save = lambda: None
        common = ["--root", str(self.fixture.root), "--profile", "fast", "--run-id", "cast-cli"]
        options = ["--fresh-source-release", "--trusted-named-intake"]
        with mock.patch.object(art, "likeness", self.api, create=True), \
                mock.patch.object(cw, "storage_root", side_effect=self.api.cw.storage_root), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(normal_rebase, "_ensure_intake_viewer", return_value="fixture"), \
                mock.patch.object(normal_rebase, "_validate_stable_viewers", return_value=[]), \
                mock.patch.object(normal_rebase.normal_recap, "publish"), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(normal_rebase.main(common + options), 0, errors.getvalue())
            self.assertEqual(normal_rebase.main(common + options + ["--apply"]), 0, errors.getvalue())
            trusted_source = self.fixture.root / "Various" / "Trusted"
            self.assertFalse(trusted_source.exists())
            self.assertEqual(normal_rebase.main(common + ["--check"]), 0, errors.getvalue())
            person = metadata.load_catalog(catalogue)["people"][person_id]
            self.assertEqual(person["folder"], "Sisters/Trusted")
            self.assertEqual(person["names"]["originalName"], "Trusted")
            self.assertEqual(normal_rebase.main(common + ["--recover"]), 0, errors.getvalue())
            self.assertEqual(normal_rebase.main(common + ["--recover-apply"]), 0, errors.getvalue())
        self.assertEqual(len(list((trusted_source / "gallery").glob("*.jpg"))), 4)
        self.assertEqual(catalogue.read_bytes(), before_catalogue)
        self.assertEqual(history.read_bytes(), before_history)
        self.assertFalse((history.parent / "z_trusted.txt").exists())

    def test_explicit_differently_named_cast_choice_cli_and_recovery(self):
        from tools import art
        from tools.art import library_backup
        from tools.art.likeness_library import maintenance, normal_finish, normal_import, sandbox
        from tools.workflows import comfy_workflows as cw

        person_id, history = self._differently_named_cast_fixture()
        incoming_folder = self.fixture.root / "Various" / "Trusted"
        (incoming_folder / "gallery" / "facebook_1_301.jpg").rename(
            incoming_folder / "facebook_1_301.jpg"
        )
        self.fixture.photo("Various/Trusted/facebook_2_301.jpg", b"trusted one")
        duplicate = self.fixture.photo("Sisters/Slot/gallery/slot_image_901.jpg", b"trusted one")
        catalogue = self.fixture.root / ".likeness-library.json"
        (self.fixture.root / "Angels" / "Other" / "gallery").mkdir(parents=True)
        catalog = metadata.load_catalog(catalogue)
        other_id = "person_" + "d" * 32
        catalog["people"][other_id] = {
            "id": other_id, "folder": "Angels/Other", "displayName": "Other",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        metadata.save_catalog(catalog, catalogue)
        before_catalogue, before_history, before_duplicate = (
            catalogue.read_bytes(), history.read_bytes(), duplicate.read_bytes(),
        )
        incoming_before = {
            path: path.read_bytes()
            for path in incoming_folder.rglob("*.jpg")
        }
        self.api.Cache(None).save = lambda: None
        selected = ["--root", str(self.fixture.root), "--profile", "fast", "--run-id", "selected-choice"]
        rebase = ["--root", str(self.fixture.root), "--profile", "fast", "--run-id", "rebase-choice",
                  "--fresh-source-release", "--trusted-named-intake"]
        choice = ["--cast-slot", "Trusted=Sisters/Slot"]
        original_backup = library_backup.create_backup
        stamps = iter(("choice-selected", "choice-rebase"))

        def backup(*args, **kwargs):
            return original_backup(*args, stamp=next(stamps), **kwargs)

        with mock.patch.object(art, "likeness", self.api, create=True), \
                mock.patch.object(self.api.cw, "load_cfg", return_value={}, create=True), \
                mock.patch.object(cw, "storage_root", side_effect=self.api.cw.storage_root), \
                mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(normal_rebase, "_ensure_intake_viewer", return_value="fixture"), \
                mock.patch.object(normal_rebase, "_validate_stable_viewers", return_value=[]), \
                mock.patch.object(normal_rebase.normal_recap, "publish"), \
                mock.patch.object(library_backup, "create_backup", side_effect=backup), \
                contextlib.redirect_stdout(io.StringIO()):
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_import.main(
                    selected + ["--named-recovery-bind", "--named-folder", "Trusted"] + choice,
                ), 0, errors.getvalue())
            preview = json.loads((
                self.fixture.root / "reports" / "runs" / "normal-named-intake-selected-choice-preview.json"
            ).read_text(encoding="utf-8"))
            direct_duplicate = "Various/Trusted/facebook_2_301.jpg"
            self.assertIn(direct_duplicate, preview["plan"]["duplicateArchives"])
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_import.main(
                    selected + ["--named-recovery-apply", "--named-folder", "Trusted"],
                ), 1)
                self.assertIn("cast slot choice differs from preview", errors.getvalue())
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_import.main(
                    selected + ["--named-recovery-apply", "--named-folder", "Trusted",
                                "--cast-slot", "Trusted=Angels/Other"],
                ), 1)
                self.assertIn("cast slot choice differs from preview", errors.getvalue())
            self.assertEqual(catalogue.read_bytes(), before_catalogue)
            self.assertEqual(duplicate.read_bytes(), before_duplicate)
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_import.main(
                    selected + ["--named-recovery-apply", "--named-folder", "Trusted"] + choice,
                ), 0, errors.getvalue())
                self.assertEqual(normal_import.main(selected + ["--named-recovery-check"]), 0, errors.getvalue())
                archive = preview["plan"]["duplicateArchives"][direct_duplicate]["destination"]
                self.assertEqual((self.fixture.root / archive).read_bytes(), b"trusted one")
                person = metadata.load_catalog(catalogue)["people"][person_id]
                self.assertEqual((person["folder"], person["displayName"]), ("Sisters/Slot", "Slot"))
                self.assertEqual(person["names"]["originalName"], "Trusted")
                self.assertEqual(normal_import.main(selected + ["--named-recovery-recover-apply"]), 0,
                                 errors.getvalue())
            self.assertEqual((catalogue.read_bytes(), history.read_bytes(), duplicate.read_bytes()),
                             (before_catalogue, before_history, before_duplicate))
            self.assertEqual({path: path.read_bytes() for path in incoming_before}, incoming_before)

            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(rebase + choice), 0, errors.getvalue())
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(rebase + ["--apply"]), 1)
                self.assertIn("cast slot choice differs from preview", errors.getvalue())
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(
                    rebase + ["--cast-slot", "Trusted=Angels/Other", "--apply"],
                ), 1)
                self.assertIn("cast slot choice differs from preview", errors.getvalue())
            self.assertEqual(catalogue.read_bytes(), before_catalogue)
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(rebase + choice + ["--apply"]), 0, errors.getvalue())
                check = ["--root", str(self.fixture.root), "--profile", "fast", "--run-id", "rebase-choice"]
                self.assertEqual(normal_rebase.main(check + ["--check"]), 0, errors.getvalue())
                person = metadata.load_catalog(catalogue)["people"][person_id]
                self.assertEqual((person["folder"], person["displayName"]), ("Sisters/Slot", "Slot"))
                self.assertEqual(person["names"]["originalName"], "Trusted")
                self.assertEqual(normal_rebase.main(check + ["--recover-apply"]), 0, errors.getvalue())
        self.assertEqual((catalogue.read_bytes(), history.read_bytes(), duplicate.read_bytes()),
                         (before_catalogue, before_history, before_duplicate))
        self.assertEqual({path: path.read_bytes() for path in incoming_before}, incoming_before)
        self.assertFalse((history.parent / "z_trusted.txt").exists())

    def test_cast_correction_real_helper_bindings_block_stale_apply_and_recovery(self):
        from tools import art
        from tools.art import library_backup
        from tools.art.likeness_library import (
            maintenance, named_intake, normal_finish, normal_named_import, normal_products,
            normal_transaction, person_rename, sandbox,
        )
        from tools.workflows import comfy_workflows as cw

        _person_id, history = self._cast_correction_fixture(current="Trusted")
        catalogue = self.fixture.root / ".likeness-library.json"
        before_catalogue, before_history = catalogue.read_bytes(), history.read_bytes()
        self.api.Cache(None).save = lambda: None
        helpers = [
            pathlib.Path(module.__file__).resolve()
            for module in (person_rename, named_intake, normal_products, normal_transaction,
                           library_backup, sandbox)
        ] + [pathlib.Path(self.api.__file__).resolve()]
        original_hash = metadata.content_sha256

        def altered_hash(helper):
            def content_hash(path):
                if pathlib.Path(path).resolve() == helper:
                    return "f" * 64
                return original_hash(path)
            return content_hash

        common = ["--root", str(self.fixture.root), "--profile", "fast", "--run-id", "cast-hash"]
        options = ["--fresh-source-release", "--trusted-named-intake"]
        with mock.patch.object(normal_rebase, "_bindings", self.real_bindings), \
                mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(art, "likeness", self.api, create=True), \
                mock.patch.object(cw, "storage_root", side_effect=self.api.cw.storage_root), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(normal_rebase, "_ensure_intake_viewer", return_value="fixture"), \
                mock.patch.object(normal_rebase, "_validate_stable_viewers", return_value=[]), \
                mock.patch.object(normal_rebase.normal_recap, "publish"), \
                contextlib.redirect_stdout(io.StringIO()):
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "selected-hash", api=self.api)
            for helper in helpers:
                with self.subTest(path="selected-apply", helper=helper.name), \
                        mock.patch.object(metadata, "content_sha256", side_effect=altered_hash(helper)):
                    with self.assertRaisesRegex(ValueError, "evidence changed since preview"):
                        normal_named_import.apply(self.fixture.root, ["Trusted"], "selected-hash", api=self.api)
                    self.assertEqual(catalogue.read_bytes(), before_catalogue)
                    self.assertEqual(history.read_bytes(), before_history)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "selected-hash", api=self.api)
            normal_named_import.check_or_recover(self.fixture.root, "selected-hash", api=self.api)
            for helper in helpers:
                with self.subTest(path="selected-recover", helper=helper.name), \
                        mock.patch.object(metadata, "content_sha256", side_effect=altered_hash(helper)):
                    for recover in (False, True):
                        with self.assertRaisesRegex(ValueError, "implementation changed"):
                            normal_named_import.check_or_recover(
                                self.fixture.root, "selected-hash", api=self.api,
                                recover=recover, recover_apply=recover,
                            )
            normal_named_import.check_or_recover(
                self.fixture.root, "selected-hash", api=self.api, recover=True, recover_apply=True,
            )
            self.assertEqual(catalogue.read_bytes(), before_catalogue)
            self.assertEqual(history.read_bytes(), before_history)
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(common + options), 0, errors.getvalue())
            for helper in helpers:
                with self.subTest(path="rebase-apply", helper=helper.name), \
                        mock.patch.object(metadata, "content_sha256", side_effect=altered_hash(helper)), \
                        contextlib.redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(normal_rebase.main(common + options + ["--apply"]), 1)
                    self.assertIn("policy, configuration or shared implementation changed", errors.getvalue())
                    self.assertEqual(catalogue.read_bytes(), before_catalogue)
                    self.assertEqual(history.read_bytes(), before_history)
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(common + options + ["--apply"]), 0, errors.getvalue())
                self.assertEqual(normal_rebase.main(common + ["--check"]), 0, errors.getvalue())
            for helper in helpers:
                with self.subTest(path="rebase-recover", helper=helper.name), \
                        mock.patch.object(metadata, "content_sha256", side_effect=altered_hash(helper)), \
                        contextlib.redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(normal_rebase.main(common + ["--check"]), 1)
                    self.assertEqual(normal_rebase.main(common + ["--recover-apply"]), 1)
                    self.assertIn("policy, configuration or shared implementation changed", errors.getvalue())
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(normal_rebase.main(common + ["--recover-apply"]), 0, errors.getvalue())
        self.assertEqual(catalogue.read_bytes(), before_catalogue)
        self.assertEqual(history.read_bytes(), before_history)
        self.assertFalse((history.parent / "z_trusted.txt").exists())

    def test_exact_cast_duplicate_blocks_selected_and_rebase_replay_without_changes(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        self._selected_disposable_fixture()
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "cast-conflict", api=self.api)
            rebase = self.plan(trusted_named_intake=True)
            self.fixture.photo("Sisters/Slot/gallery/slot_image_901.jpg", b"trusted one")
            self.fixture.photo("Angels/Rival/review/rival_image_902.jpg", b"trusted two")
            before = {
                path.relative_to(self.fixture.root).as_posix(): path.read_bytes()
                for path in self.fixture.root.rglob("*") if path.is_file()
            }
            with self.assertRaisesRegex(ValueError, "unresolved cast duplicate binding.*choice") as selected:
                normal_named_import.apply(self.fixture.root, ["Trusted"], "cast-conflict", api=self.api)
            with self.assertRaisesRegex(ValueError, "unresolved cast duplicate binding.*choice") as rebased:
                self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
            for error in (selected.exception, rebased.exception):
                self.assertIn("Sisters/Slot", str(error))
                self.assertIn("Angels/Rival", str(error))
            after = {
                path.relative_to(self.fixture.root).as_posix(): path.read_bytes()
                for path in self.fixture.root.rglob("*") if path.is_file()
            }
            self.assertEqual(before, after)

    def test_selected_disposable_mode_binds_apply_and_cannot_recover(self):
        from tools.art import library_backup
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        self._selected_disposable_fixture()
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]), \
                mock.patch.object(library_backup, "create_backup", side_effect=AssertionError("backup called")):
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "recoverable", api=self.api)
            with self.assertRaisesRegex(ValueError, "mode differs from preview"):
                normal_named_import.apply(
                    self.fixture.root, ["Trusted"], "recoverable", api=self.api, disposable_no_backup=True,
                )
            normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "disposable", api=self.api, disposable_no_backup=True,
            )
            with self.assertRaisesRegex(ValueError, "mode differs from preview"):
                normal_named_import.apply(self.fixture.root, ["Trusted"], "disposable", api=self.api)
            receipt = normal_named_import.apply(
                self.fixture.root, ["Trusted"], "disposable", api=self.api, disposable_no_backup=True,
            )
            self.assertTrue(json.loads(receipt.read_bytes())["disposableNoBackup"])
            self.assertEqual(normal_named_import.check_or_recover(
                self.fixture.root, "disposable", api=self.api,
            )["recovery"], "reset-only")
            with self.assertRaisesRegex(ValueError, "reset-only"):
                normal_named_import.check_or_recover(
                    self.fixture.root, "disposable", api=self.api, recover=True, recover_apply=True,
                )

    def test_selected_disposable_failure_records_reset_required(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        self._selected_disposable_fixture()
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", side_effect=ValueError("viewer failed")):
            normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "failure", api=self.api, disposable_no_backup=True,
            )
            with self.assertRaisesRegex(OSError, "reset-required.*viewer failed"):
                normal_named_import.apply(
                    self.fixture.root, ["Trusted"], "failure", api=self.api, disposable_no_backup=True,
                )
            _preview, run, receipt = normal_named_import._paths(
                self.fixture.root, self.api.configuration(), self.api, "failure",
            )
            self.assertEqual(json.loads(receipt.read_bytes())["status"], "reset-required")
            self.assertEqual(json.loads((run / "publication-journal.json").read_bytes())["recovery"], "reset-only")
            with self.assertRaisesRegex(ValueError, "reset-only"):
                normal_named_import.check_or_recover(
                    self.fixture.root, "failure", api=self.api, recover=True, recover_apply=True,
                )

    def test_trusted_decisions_are_final_from_the_first_pass(self):
        from tools.art.likeness_library import named_intake

        self._selected_disposable_fixture(third=True)
        misplaced = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"misplaced")
        self.vectors["misplaced"] = [-.5, np.sqrt(.75), 0.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, misplaced)
        cache.emb[cache.sha(misplaced)] = measurement
        original = named_intake.assess_trusted_sources
        calls = []

        def spy(*args, **kwargs):
            calls.append(None)
            return original(*args, **kwargs)

        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch), \
                mock.patch.object(named_intake, "assess_trusted_sources", side_effect=spy), \
                mock.patch.object(named_intake, "plan_selected_recovery",
                                  wraps=named_intake.plan_selected_recovery) as recovery:
            rebase = self.plan(trusted_named_intake=True)
        self.assertTrue(rebase["settle"]["passes"])
        # Pass 1 selects the voter reference; pass 2 places against it; neither is repeated.
        self.assertEqual(len(calls), 2)
        self.assertLessEqual(recovery.call_count, 1)
        self.assertNotIn("trustedFinalSourceAssessment", rebase)
        self.assertEqual(rebase["settleLostCoreWarnings"], [])
        initial = {row["photoId"]: row for row in rebase["trustedSourceAssessment"]}
        self.assertEqual(initial["photo:image_303"]["status"], "hold")
        self.assertEqual(initial["photo:image_303"]["trustedRivalFlag"]["rivalFolder"], "Models/Rival")
        self.assertTrue(any(row.get("trustedInitialProtection") for row in initial.values()))
        self.assertFalse(rebase["trustedSourceAssessmentPublicationBlocked"])

    def test_green_rival_lead_moves_between_trusted_folders_and_votes(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        self._selected_disposable_fixture(third=True)
        other = [
            self.fixture.photo(f"Various/Other/gallery/facebook_1_{401 + index}.jpg", f"other {index}".encode())
            for index in range(3)
        ]
        self.vectors.update({
            "other 0": [0., -1., 0.],
            "other 1": [.2, -np.sqrt(.96), 0.],
            "other 2": [0., -np.sqrt(.96), .2],
        })
        misplaced = self.fixture.photo("Various/Trusted/gallery/facebook_1_303.jpg", b"misfiled other")
        self.vectors["misfiled other"] = [.05, -np.sqrt(.995), .05]
        cache = self.api.Cache(None)
        for path in [*other, misplaced]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        before = misplaced.read_bytes()
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _path, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted", "Other"], "green-rival", api=self.api,
            )
            self.assertFalse(selected["trustedSourceAssessmentPublicationBlocked"])
            assessment = next(row for row in selected["trustedSourceAssessment"]
                              if row["photoId"] == "photo:image_303")
            self.assertEqual(assessment["status"], "moved")
            destination = assessment["destination"]
            self.assertTrue(destination.endswith("/Other"))
            self.assertEqual(assessment["trustedRivalMove"]["rule"], "green-rival-lead")
            move = next(row for row in selected["proposedMoves"] if row["photoId"] == "photo:image_303")
            self.assertTrue(move["destination"].startswith(destination + "/gallery/"))
            self.assertTrue(move["referenceEligible"])
            self.assertEqual(move["trustedRivalMove"]["homeFolder"].rsplit("/", 1)[1], "Trusted")
            normal_named_import.apply(self.fixture.root, ["Trusted", "Other"], "green-rival", api=self.api)
            self.assertEqual((self.fixture.root / move["destination"]).read_bytes(), before)
            self.assertFalse(misplaced.exists())
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            owner = next(pid for pid, person in catalog["people"].items() if person["folder"] == destination)
            photo = catalog["photos"]["photo:image_303"]
            self.assertEqual((photo["membership"]["personId"], photo["membership"]["coreUse"]), (owner, True))
            self.assertTrue(photo["protected"])
            self.assertEqual(photo["protectionProvenance"]["homeFolder"], destination)
            self.assertTrue(photo["protectionProvenance"]["movedFromFolder"].endswith("/Trusted"))
            self.assertIn("trustedRivalMove", photo["membership"]["assignmentEvidence"])
            metadata.validate_catalog(catalog)
            normal_named_import.check_or_recover(self.fixture.root, "green-rival", api=self.api, recover=True,
                                                 recover_apply=True)
            self.assertEqual(misplaced.read_bytes(), before)
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            rebase = self.plan(trusted_named_intake=True)
            self.assertFalse(rebase["trustedSourceAssessmentPublicationBlocked"])
            assessment = next(row for row in rebase["trustedSourceAssessment"]
                              if row["photoId"] == "photo:image_303")
            self.assertEqual(assessment["status"], "moved")
            self.assertEqual(rebase["trustedRivalMoveSources"], {
                assessment["destination"]: {"photo:image_303": metadata.content_sha256(misplaced)},
            })
            rebase_move = next(row for row in rebase["moves"] if row["photoId"] == "photo:image_303")
            self.assertTrue(rebase_move["destination"].startswith(assessment["destination"] + "/gallery/"))
            self.assertTrue(rebase_move["referenceEligible"])
            self.assertIn("photo:image_303",
                          rebase["referenceSnapshots"]["1"]["photoIds"][assessment["destination"]])
            replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
            self.assertEqual(replay["moves"], rebase["moves"])

    def test_misplaced_named_source_routes_in_selected_and_rebase(self):
        from tools.art.likeness_library import (
            maintenance, normal_finish, normal_named_import, normal_products, normal_transaction, sandbox,
        )

        self._selected_disposable_fixture(third=True)
        misplaced = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"misplaced")
        self.vectors["misplaced"] = [-.5, np.sqrt(.75), 0.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, misplaced)
        cache.emb[cache.sha(misplaced)] = measurement
        before = misplaced.read_bytes()
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _path, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "contested", api=self.api,
            )
            assessments = {row["photoId"]: row for row in selected["trustedSourceAssessment"]}
            self.assertEqual(assessments["photo:image_303"]["status"], "hold")
            self.assertNotIn("destination", assessments["photo:image_303"])
            # A green lead over a library folder without a trusted core is flagged, not moved.
            self.assertNotIn("trustedRivalMove", assessments["photo:image_303"])
            self.assertEqual(assessments["photo:image_303"]["trustedRivalFlag"]["rivalFolder"], "Models/Rival")
            self.assertFalse(selected["trustedSourceAssessmentPublicationBlocked"])
            move = next(row for row in selected["proposedMoves"] if row["photoId"] == "photo:image_303")
            self.assertTrue(move["destination"].startswith("Potentials/Trusted/"))
            self.assertFalse(move["referenceEligible"])
            self.assertEqual(move["trustedRivalFlag"]["rule"], "two-band-rival")
            normal_named_import.apply(self.fixture.root, ["Trusted"], "contested", api=self.api)
            self.assertEqual((self.fixture.root / move["destination"]).read_bytes(), before)
            self.assertFalse(misplaced.exists())
            normal_named_import.check_or_recover(self.fixture.root, "contested", api=self.api, recover=True,
                                                 recover_apply=True)
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            rebase = self.plan(trusted_named_intake=True)
        assessment = {row["photoId"]: row for row in rebase["trustedSourceAssessment"]}
        self.assertEqual(assessment["photo:image_303"]["status"], "hold")
        self.assertEqual(assessment["photo:image_303"]["trustedRivalFlag"]["rivalFolder"], "Models/Rival")
        self.assertNotIn("trustedFinalSourceAssessment", rebase)
        self.assertFalse(rebase["trustedSourceAssessmentPublicationBlocked"])
        self.assertIn("photo:image_303", rebase["trustedSourceAssessmentWarnings"])
        # A rival proposal stays a warning even when the nonmoving audit is switched off.
        from tools.art.likeness_library.policy import load_policy

        no_audit = load_policy()
        no_audit["identityActions"]["finalAuditEnabled"] = False
        policy_path = self.fixture.root.parent / "no-audit-policy.json"
        policy_path.write_text(json.dumps(no_audit), encoding="utf-8")
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            unaudited = self.plan(trusted_named_intake=True, policy_path=policy_path)
        self.assertNotIn("settle", unaudited)
        self.assertFalse(unaudited["trustedSourceAssessmentPublicationBlocked"])
        self.assertIn("photo:image_303", unaudited["trustedSourceAssessmentWarnings"])
        self.assertNotIn(
            "photo:image_303", {row["photoId"] for row in rebase["freshSourceAssessment"]["assessment"]},
        )
        self.assertTrue(all(
            "photo:image_303" not in photo_ids
            for snapshot in rebase["referenceSnapshots"].values()
            for photo_ids in snapshot["photoIds"].values()
        ))
        rebase_move = next(row for row in rebase["moves"] if row["photoId"] == "photo:image_303")
        self.assertEqual(rebase_move["destination"], move["destination"])
        self.assertEqual(assessment["photo:image_303"]["decision"]["placement"], "trusted-bands")
        self.assertIn(
            "photo:image_303",
            {row["photoId"] for row in rebase["frozenConsistencyCheck"]["lowMemberChecks"] if "photoId" in row},
        )
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            replay = self.plan(for_apply=True, reuse_plan=rebase, trusted_named_intake=True)
        self.assertEqual(replay["moves"], rebase["moves"])
        changed = copy.deepcopy(rebase)
        changed["trustedSourceAssessment"][0]["status"] = "hold"
        with self.assertRaisesRegex(ValueError, "trusted source assessment differs"):
            self.plan(for_apply=True, reuse_plan=changed, trusted_named_intake=True)

        settle = normal_rebase._settle_plan

        def unqualified_rival(*args, **kwargs):
            result = settle(*args, **kwargs)
            return (*result[:-1], result[-1] + ["Potentials/Unqualified"])

        # A folder left without a qualifying core after settlement is a warning, not a publication block.
        with mock.patch.object(normal_rebase, "_settle_plan", side_effect=unqualified_rival):
            warned = self.plan(trusted_named_intake=True)
            self.assertFalse(warned["trustedSourceAssessmentPublicationBlocked"])
            self.assertIn("Potentials/Unqualified", warned["settleLostCoreWarnings"])
            replayed = self.plan(for_apply=True, reuse_plan=warned, trusted_named_intake=True)
            self.assertEqual(replayed["settleLostCoreWarnings"], warned["settleLostCoreWarnings"])
        with self.assertRaisesRegex(ValueError, "post-settle core warnings differ"):
            self.plan(for_apply=True, reuse_plan=warned, trusted_named_intake=True)
        self.assertEqual(misplaced.read_bytes(), before)
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
                self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
                trusted_named_intake=True, for_apply=True, reuse_plan=rebase,
            )
        stage = run / "publication"
        _published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
            expected_sources={**report["sourceHashes"], **removed},
            retire_folders=report["emptiedIdentityRetirement"]["folders"],
        )
        self.assertEqual((self.fixture.root / rebase_move["destination"]).read_bytes(), before)
        self.assertFalse(misplaced.exists())
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(misplaced.read_bytes(), before)

    def test_later_selected_preview_requalifies_a_trusted_orange_voter(self):
        from tools.art.likeness_library import (
            maintenance, normal_finish, normal_import, normal_named_import, rejections, sandbox,
        )

        self._selected_disposable_fixture()
        orange = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"orange voter")
        horizontal = np.sqrt(1 - .235 ** 2)
        self.vectors["orange voter"] = [-.5 * horizontal, -np.sqrt(.75) * horizontal, .235]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, orange)
        cache.emb[cache.sha(orange)] = measurement
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _path, report = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "orange-continuity", api=self.api,
            )
            assessment = next(row for row in report["trustedSourceAssessment"] if row["photoId"] == "photo:image_303")
            self.assertEqual(assessment["status"], "supported")
            self.assertIn("trustedOrangeAdmission", assessment)
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            move = next(row for row in report["proposedMoves"] if row["photoId"] == "photo:image_303")
            self.assertTrue(move["referenceEligible"])
            normal_named_import.apply(self.fixture.root, ["Trusted"], "orange-continuity", api=self.api)
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            record = catalog["photos"]["photo:image_303"]
            self.assertTrue(record["membership"]["coreUse"])
            vote = record["membership"]["assignmentEvidence"]["trustedSourceVote"]
            self.assertEqual(vote["measurementSha256"], record["contentSha256"])
            self.assertEqual(vote["sourceSha256"], hashlib.sha256(b"orange voter").hexdigest())
            self.assertEqual(vote["referenceVersion"], record["membership"]["referenceVersion"])
            stale = copy.deepcopy(catalog)
            stale["photos"]["photo:image_303"]["contentSha256"] = "f" * 64
            with self.assertRaisesRegex(ValueError, "trusted source vote lacks current supported binding"):
                metadata.validate_catalog(stale)
            self.api.cw.photo_folders({}, self.fixture.root).append(
                ("Potentials", "Trusted", self.fixture.root / "Potentials" / "Trusted")
            )

            for number in (401, 402):
                label = f"next {number}"
                photo = self.fixture.photo(f"Various/Next/facebook_1_{number}.jpg", label.encode())
                self.vectors[label] = [0., 0., -1.]
                _digest, measurement = self.infer(None, None, None, photo)
                cache.emb[cache.sha(photo)] = measurement
            frozen = normal_named_import.reconciliation.frozen_identity_cores
            seen = []

            def capture(*args, **kwargs):
                result = frozen(*args, **kwargs)
                seen.append(list(result[0]["Potentials/Trusted"]["corePhotoIds"]))
                return result

            with mock.patch.object(normal_named_import.reconciliation, "frozen_identity_cores",
                                   side_effect=capture):
                later = normal_named_import.preview(self.fixture.root, ["Next"], api=self.api)
            self.assertTrue(any("photo:image_303" in ids for ids in seen), seen)
            self.assertTrue(any("retained previously asserted voter photo:image_303" in row
                                for row in later["coreDiagnostics"]))
            arrival = self.fixture.photo("Various/gallery/image_403.jpg", b"unasserted arrival")
            self.vectors["unasserted arrival"] = [0., 0., 1.]
            _digest, measurement = self.infer(None, None, None, arrival)
            cache.emb[cache.sha(arrival)] = measurement
            self.api.rejections = rejections
            seen.clear()
            with mock.patch.object(normal_named_import.reconciliation, "frozen_identity_cores", side_effect=capture):
                normal_import._plan(self.api, self.fixture.root, "fast", ["photo:image_403"])
            self.assertTrue(any("photo:image_303" in ids for ids in seen), seen)
            protected = set(report["initialTrustedCoreContinuity"]["protectedPhotoIds"])
            seen.clear()
            with mock.patch.object(normal_named_import.reconciliation, "frozen_identity_cores", side_effect=capture):
                later_rebase = self.plan(trusted_named_intake=True)
            released = {row["photoId"] for row in later_rebase["freshSourceAssessment"]["bindings"]}
            self.assertTrue(protected)
            self.assertFalse(protected & released, later_rebase["freshSourceAssessment"])
            self.assertTrue(seen)
            self.assertTrue(all(protected <= set(ids) for ids in seen), seen)
            normal_named_import.check_or_recover(
                self.fixture.root, "orange-continuity", api=self.api, recover=True, recover_apply=True,
            )
        self.assertEqual(orange.read_bytes(), b"orange voter")

    def test_fresh_rebase_blocks_release_of_previously_trusted_voters_after_core_drift(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        self._selected_disposable_fixture()
        orange = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"orange voter")
        horizontal = np.sqrt(1 - .235 ** 2)
        self.vectors["orange voter"] = [-.5 * horizontal, -np.sqrt(.75) * horizontal, .235]
        cache = self.api.Cache(None)
        cache.emb[cache.sha(orange)] = self.infer(None, None, None, orange)[1]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _, initial = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "drift-continuity", api=self.api,
            )
            normal_named_import.apply(self.fixture.root, ["Trusted"], "drift-continuity", api=self.api)
            catalog_path = self.fixture.root / ".likeness-library.json"
            catalog = metadata.load_catalog(catalog_path)
            original = catalog["photos"]["photo:image_303"]
            owner = catalog["people"][original["membership"]["personId"]]["folder"]
            self.api.cw.photo_folders({}, self.fixture.root).append(
                (owner.split("/")[0], "Trusted", self.fixture.root / owner)
            )
            for number in range(501, 506):
                label = f"adverse-{number}"
                path = self.fixture.photo(f"{owner}/gallery/trusted_image_{number}.jpg", label.encode())
                self.vectors[label] = [0., 0., -1.]
                cache.emb[cache.sha(path)] = self.infer(None, None, None, path)[1]
                record = copy.deepcopy(original)
                record["contentSha256"] = metadata.content_sha256(path)
                record["membership"].pop("assignmentEvidence", None)
                catalog["photos"][f"photo:image_{number}"] = record
            metadata.save_catalog(catalog, catalog_path)
            before = catalog_path.read_bytes()
            protected = set(initial["initialTrustedCoreContinuity"]["protectedPhotoIds"])
            self.assertEqual(protected, {"photo:image_301", "photo:image_302", "photo:image_303"})
            with self.assertRaisesRegex(ValueError, "fresh source release would withdraw previously trusted core"):
                self.plan()
            self.assertEqual(catalog_path.read_bytes(), before)

            for photo_id in protected:
                catalog["photos"][photo_id]["membership"].pop("assignmentEvidence", None)
            metadata.save_catalog(catalog, catalog_path)
            report = self.plan()
            released = {row["photoId"] for row in report["freshSourceAssessment"]["bindings"]}
            self.assertTrue(protected <= released)

    def test_selected_and_rebase_previews_identify_independent_red_source(self):
        from tools.art.likeness_library import normal_named_import

        self._selected_disposable_fixture(third=True)
        red = self.fixture.photo("Various/Trusted/gallery/facebook_1_303.jpg", b"red candidate")
        self.vectors["red candidate"] = [0., -1., 0.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, red)
        cache.emb[cache.sha(red)] = measurement

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            evidence = next(row for row in report["trustedRedCandidates"] if row["photoId"] == "photo:image_303")
            self.assertLess(evidence["ownScore"], .15)
            self.assertEqual(evidence["sourceSha256"], metadata.content_sha256(red))
            routing = report["trustedRedRoutingPreview"]
            decisions = routing["result"]["assignments"] + routing["result"]["held"]
            self.assertEqual([row["photoId"] for row in decisions], ["photo:image_303"])
            self.assertEqual(routing["bindings"][0]["currentPath"], red.relative_to(self.fixture.root).as_posix())
            json.dumps(routing)
            moves = report["proposedMoves"] if report is selected else report["moves"]
            self.assertEqual(len([move for move in moves if move["photoId"] == "photo:image_303"]), 1)
        self.assertEqual(red.read_bytes(), b"red candidate")

    def test_prepared_trusted_voter_keeps_native_binding_after_publication_and_rebuild(self):
        from tools.art.likeness_library import normal_named_import, normal_products, normal_transaction

        self._selected_disposable_fixture()
        orange = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"orange source")
        prepared = self.fixture.photo("_reports/prepared/orange.jpg", b"orange prepared")
        horizontal = np.sqrt(1 - .235 ** 2)
        vector = [-.5 * horizontal, -np.sqrt(.75) * horizontal, .235]
        self.vectors.update({"orange source": vector, "orange prepared": vector})
        cache = self.api.Cache(None)
        for path in (orange, prepared):
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        source = orange.relative_to(self.fixture.root).as_posix()
        inventory = normal_named_import.preview(
            self.fixture.root, ["Trusted"], api=self.api, _inventory_only=True,
        )
        native_paths = {
            row["source"]: self.fixture.root / pathlib.PurePosixPath(row["source"])
            for row in inventory["sources"] if not row["retainedPreparation"]
        }
        native_paths[source] = prepared
        report, runtime = normal_named_import.preview(
            self.fixture.root, ["Trusted"], api=self.api, include_runtime=True,
            _native_paths=native_paths,
        )
        self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
        move = next(row for row in report["proposedMoves"] if row["photoId"] == "photo:image_303")
        self.assertTrue(move["referenceEligible"])
        vote = move["trustedSourceVote"]
        self.assertEqual(vote["sourceSha256"], metadata.content_sha256(orange))
        self.assertEqual(vote["measurementSha256"], metadata.content_sha256(prepared))
        self.assertNotEqual(vote["sourceSha256"], vote["measurementSha256"])
        run = self.fixture.root / "_reports" / "prepared-continuity"
        stage = run / "publication"
        _published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, report["proposedMoves"], (None, None, {source: prepared}),
            profile="fast", photos=runtime["photos"], cfg=runtime["cfg"], catalog=runtime["catalog"],
            policy=runtime["policy"], archives=report["duplicateArchives"],
            trusted_named_bindings=report["bindings"],
        )
        journal = run / "publication-journal.json"
        sources = {row["source"] for row in report["proposedMoves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindingsEvidence"], profile="fast", run_id="prepared-continuity",
            expected_sources={**report["sourceHashes"], **removed},
        )
        installed = self.fixture.root / move["destination"]
        self.assertEqual(installed.read_bytes(), b"orange prepared")
        record = metadata.load_catalog(self.fixture.root / ".likeness-library.json")["photos"]["photo:image_303"]
        self.assertEqual(record["contentSha256"], vote["measurementSha256"])
        self.assertEqual(record["membership"]["assignmentEvidence"]["trustedSourceVote"], vote)
        self.api.cw.photo_folders({}, self.fixture.root).append(
            ("Potentials", "Trusted", self.fixture.root / "Potentials" / "Trusted")
        )
        for number in (401, 402):
            label = f"prepared next {number}"
            photo = self.fixture.photo(f"Various/Next/facebook_1_{number}.jpg", label.encode())
            self.vectors[label] = [0., 0., -1.]
            _digest, measurement = self.infer(None, None, None, photo)
            cache.emb[cache.sha(photo)] = measurement
        later = normal_named_import.preview(self.fixture.root, ["Next"], api=self.api)
        self.assertTrue(any("retained previously asserted voter photo:image_303" in row
                            for row in later["coreDiagnostics"]))
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(orange.read_bytes(), b"orange source")

    def _two_red_fixture(self, *, include_third=False, home_end=None):
        self._selected_disposable_fixture()
        cache = self.api.Cache(None)
        for number in range(310, home_end if home_end is not None else (326 if include_third else 318)):
            label = f"home {number}"
            photo = self.fixture.photo(f"Various/Trusted/facebook_1_{number}.jpg", label.encode())
            self.vectors[label] = [.01 * (number - 314), 0., np.sqrt(1 - (.01 * (number - 314)) ** 2)]
            _digest, measurement = self.infer(None, None, None, photo)
            cache.emb[cache.sha(photo)] = measurement
        originals = []
        # Purple own scores (<0.05): red-but-not-purple trusted photos now stay nonvoting in
        # their named Gallery, so only purple photos exercise release routing.
        tilt = -.12
        flat = np.sqrt(1 - tilt ** 2)
        red_vectors = [(303, [0., -flat, tilt]), (304, [.2 * flat, -np.sqrt(.96) * flat, tilt])]
        if include_third:
            red_vectors.append((305, [.1 * flat, -np.sqrt(.99) * flat, tilt]))
        for number, vector in red_vectors:
            label = f"red {number}"
            photo = self.fixture.photo(f"Various/Trusted/facebook_1_{number}.jpg", label.encode())
            originals.append(photo)
            self.vectors[label] = vector
            _digest, measurement = self.infer(None, None, None, photo)
            cache.emb[cache.sha(photo)] = measurement
        return originals, cache

    def test_new_named_final_count_replans_category_in_both_paths(self):
        from tools.art.likeness_library import (
            maintenance, normal_finish, normal_named_import, normal_products, normal_transaction, sandbox,
        )

        self._two_red_fixture(home_end=317)
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        for report in (selected, rebase):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            evidence = report["finalNamedFormation"]["Trusted"]
            self.assertEqual(evidence["folder"], "Prospects/Trusted")
            self.assertEqual(evidence["usablePhotos"], 9)
            self.assertEqual(evidence["requiredCategory"], "Prospects")
            self.assertEqual(report["finalNamedFormationBlockers"], [])
        self.assertEqual(replay["finalNamedFormation"], rebase["finalNamedFormation"])
        self.assertEqual(replay["formationReplan"], rebase["formationReplan"])
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "nine-prospect", api=self.api)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "nine-prospect", api=self.api)
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            self.assertTrue(any(person["folder"] == "Prospects/Trusted" for person in catalog["people"].values()))
            normal_named_import.check_or_recover(
                self.fixture.root, "nine-prospect", api=self.api, recover=True, recover_apply=True,
            )
        rebase = self.plan(trusted_named_intake=True)
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
            trusted_named_intake=True, for_apply=True, reuse_plan=rebase,
        )
        stage = run / "publication"
        published, updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        self.assertTrue(any(person["folder"] == "Prospects/Trusted" for person in updated["people"].values()))
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        from tools.art import library_backup

        create_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: create_backup(*args, stamp="nine-prospect-rebase", **kwargs),
        ):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
                expected_sources={**report["sourceHashes"], **removed},
                expected_staged={row["native"]: row["sha256"] for row in published},
                retire_folders=report["emptiedIdentityRetirement"]["folders"],
            )
        catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        self.assertTrue(any(person["folder"] == "Prospects/Trusted" for person in catalog["people"].values()))
        normal_transaction.recover(self.fixture.root, journal, apply=True)

    def test_disconnected_trusted_pairs_cannot_form_a_blended_voting_core(self):
        from tools.art.likeness_library import normal_named_import

        self._two_red_fixture(home_end=310)
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
            groups = report["initialTrustedCoreContinuity"]["disconnectedCoreGroups"]
            self.assertEqual(len(groups["Potentials/Trusted"]), 2)
            self.assertEqual(sorted(len(group) for group in groups["Potentials/Trusted"]), [2, 2])

    def test_disposable_rebase_reports_disconnected_trusted_pairs_without_blocking(self):
        self._two_red_fixture(home_end=310)
        preview = self.plan(trusted_named_intake=True, disposable_no_backup=True)
        self.assertFalse(preview["trustedSourceAssessmentPublicationBlocked"])
        groups = preview["initialTrustedCoreContinuity"]["disconnectedCoreGroups"]
        self.assertEqual(sorted(len(group) for group in groups["Potentials/Trusted"]), [2, 2])
        replay = self.plan(
            trusted_named_intake=True, disposable_no_backup=True, for_apply=True, reuse_plan=preview,
        )
        self.assertEqual(replay["initialTrustedCoreContinuity"], preview["initialTrustedCoreContinuity"])
        protected = set(preview["initialTrustedCoreContinuity"]["protectedPhotoIds"])
        for move in replay["moves"]:
            if move["photoId"] in protected:
                self.assertIn("/Trusted/gallery/", move["destination"])

    def test_explicit_trusted_review_is_nonvoting_in_selected_and_rebase_replay(self):
        from tools.art import library_backup
        from tools.art.likeness_library import (
            maintenance, normal_finish, normal_named_import, normal_products, normal_transaction, sandbox,
        )

        self._two_red_fixture(home_end=317)
        source = self.fixture.root / "Various" / "Trusted" / "facebook_1_310.jpg"
        choice = {
            "photoId": "photo:image_310", "sourceSha256": metadata.content_sha256(source),
            "targetName": "Trusted",
        }
        rival_source = self.fixture.root / "Various" / "Trusted" / "facebook_1_311.jpg"
        rival_choice = {
            "photoId": "photo:image_311", "sourceSha256": metadata.content_sha256(rival_source),
            "targetName": "Rival",
        }
        choices = [choice, rival_choice]
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            selected = normal_named_import.preview(
                self.fixture.root, ["Trusted"], api=self.api, review_choices=choices,
            )
        rebase = self.plan(trusted_named_intake=True, review_choices=choices)
        replay = self.plan(trusted_named_intake=True, review_choices=choices, for_apply=True, reuse_plan=rebase)
        for report in (selected, rebase, replay):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            moves = report.get("proposedMoves", report.get("moves", []))
            move = next(row for row in moves if row["photoId"] == choice["photoId"])
            self.assertIn("/Trusted/review/", move["destination"])
            self.assertFalse(move["referenceEligible"])
            self.assertNotIn("trustedSourceVote", move)
            self.assertEqual(report["approvedTrustedReviewChoices"][0]["sourceSha256"], choice["sourceSha256"])
            rival_move = next(row for row in moves if row["photoId"] == rival_choice["photoId"])
            self.assertTrue(rival_move["destination"].startswith("Models/Rival/review/"))
            self.assertFalse(rival_move["referenceEligible"])
        with self.assertRaisesRegex(ValueError, "differs from preview"):
            self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "approved-review", api=self.api, review_choices=choices,
            )
            with self.assertRaisesRegex(ValueError, "differs from preview|changed since preview"):
                normal_named_import.apply(self.fixture.root, ["Trusted"], "approved-review", api=self.api)
            normal_named_import.apply(
                self.fixture.root, ["Trusted"], "approved-review", api=self.api, review_choices=choices,
            )
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            membership = catalog["photos"][choice["photoId"]]["membership"]
            self.assertFalse(membership["coreUse"])
            self.assertEqual(membership["status"], "tentative")
            rival_membership = catalog["photos"][rival_choice["photoId"]]["membership"]
            self.assertFalse(rival_membership["coreUse"])
            self.assertEqual(rival_membership["status"], "tentative")
            normal_named_import.check_or_recover(
                self.fixture.root, "approved-review", api=self.api, recover=True, recover_apply=True,
            )
        self.assertTrue(source.is_file())
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
            trusted_named_intake=True, review_choices=choices, for_apply=True, reuse_plan=rebase,
        )
        stage = run / "review-publication"
        published, updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared,
            profile="fast", photos=photos, cfg=cfg, catalog=catalog, policy=policy,
            archives=report["duplicateArchives"], trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        for item in choices:
            membership = updated["photos"][item["photoId"]]["membership"]
            self.assertFalse(membership["coreUse"])
            self.assertEqual(membership["status"], "tentative")
        journal = run / "review-publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        create_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: create_backup(*args, stamp="20990101-000000", **kwargs),
        ):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="approved-review-rebase",
                expected_sources={**report["sourceHashes"], **removed},
                expected_staged={row["native"]: row["sha256"] for row in published},
                retire_folders=report["emptiedIdentityRetirement"]["folders"],
            )
        normal_transaction.verify(self.fixture.root, journal)
        installed = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        for item in choices:
            self.assertFalse(installed["photos"][item["photoId"]]["membership"]["coreUse"])
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertTrue(source.is_file())

    def test_explicit_review_does_not_clear_other_continuity_blockers(self):
        from tools.art.likeness_library import named_intake, normal_named_import, sandbox

        self._two_red_fixture(home_end=317)
        source = self.fixture.root / "Various" / "Trusted" / "facebook_1_310.jpg"
        choice = {
            "photoId": "photo:image_310", "sourceSha256": metadata.content_sha256(source),
            "targetName": "Trusted",
        }
        continuity = named_intake.initial_trusted_core_continuity

        def blocked(*args, **kwargs):
            return {**continuity(*args, **kwargs), "conflictedPhotoIds": ["photo:image_311"]}

        with mock.patch.object(named_intake, "initial_trusted_core_continuity", side_effect=blocked), \
                mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            selected = normal_named_import.preview(
                self.fixture.root, ["Trusted"], api=self.api, review_choices=[choice],
            )
            rebase = self.plan(trusted_named_intake=True, review_choices=[choice])
        for report in (selected, rebase):
            self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
            self.assertEqual(report["initialTrustedCoreContinuity"]["conflictedPhotoIds"], ["photo:image_311"])

    @unittest.expectedFailure  # Known: auto-protection raises the count and triggers the category re-plan loop (IU16 finding).
    def test_final_named_pair_is_retained_and_clear_rivals_are_routed(self):
        from tools.art.likeness_library import normal_named_import

        originals, cache = self._two_red_fixture(home_end=310)
        for index, path in enumerate(originals):
            x = -.5 if index == 0 else -.49
            self.vectors[path.read_bytes().decode()] = [x, np.sqrt(1 - x * x), 0.]
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        for report in (selected, rebase, replay):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            evidence = report["finalNamedFormation"]["Trusted"]
            self.assertEqual(evidence["usablePhotos"], 2)
            self.assertTrue(evidence["retainedBelowFormationMinimum"])
            self.assertTrue(evidence["categoryMatches"])
            self.assertIn("two independently usable voters", evidence["reviewReason"])
            self.assertEqual(report["finalNamedFormationReviewNames"], ["Trusted"])
            assessments = {row["photoId"]: row for row in report["trustedSourceAssessment"]}
            for photo_id in ("photo:image_301", "photo:image_302"):
                self.assertEqual(assessments[photo_id]["status"], "supported")
            for photo_id in ("photo:image_303", "photo:image_304"):
                self.assertEqual(assessments[photo_id]["status"], "rival")
                self.assertEqual(assessments[photo_id]["destination"], "Models/Rival")
            moves = {row["photoId"]: row for row in report.get("proposedMoves", report.get("moves", []))}
            for photo_id in ("photo:image_301", "photo:image_302"):
                self.assertTrue(moves[photo_id]["destination"].startswith("Potentials/Trusted/gallery/"))
            for photo_id in ("photo:image_303", "photo:image_304"):
                self.assertTrue(moves[photo_id]["destination"].startswith("Models/Rival/review/"))
                self.assertEqual(moves[photo_id]["referenceEligible"], False)

    def test_category_replan_cycle_remains_blocked_in_both_paths(self):
        from tools.art.likeness_library import named_intake, normal_named_import

        self._two_red_fixture(home_end=317)
        actual = named_intake.final_formation_evidence

        def oscillating(*args, **kwargs):
            evidence = actual(*args, **kwargs)
            for value in evidence.values():
                value["requiredCategory"] = (
                    "Prospects" if value["folder"].startswith("Models/") else "Models"
                )
                value["categoryMatches"] = False
            return evidence

        with mock.patch.object(named_intake, "final_formation_evidence", side_effect=oscillating):
            selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
            rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
            self.assertEqual(report["formationReplanError"], "count-based category reassessment did not converge")
            self.assertLessEqual(len(report["formationReplan"]), 8)

    def test_selected_and_rebase_simulate_grouping_two_independent_red_sources(self):
        from tools.art.likeness_library import normal_named_import

        originals, _cache = self._two_red_fixture()
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            self.assertIn("trustedRedRoutingPreview", report)
            simulation = report["trustedRedRoutingPreview"]
            decisions = simulation["result"]["assignments"] + simulation["result"]["held"]
            self.assertEqual({row["photoId"] for row in decisions}, {"photo:image_303", "photo:image_304"})
            self.assertEqual(simulation["result"]["clusters"], [])
            self.assertTrue(all(row.get("reviewDestination") == "Various/review" for row in decisions))
            self.assertTrue(all(not row.get("referenceEligible") for row in decisions))
            moves = report["proposedMoves"] if report is selected else report["moves"]
            self.assertEqual(len([row for row in moves if row["photoId"] in {
                "photo:image_303", "photo:image_304"
            }]), 2)
        self.assertEqual([photo.read_bytes() for photo in originals], [b"red 303", b"red 304"])

    def test_red_trusted_source_without_rival_stays_nonvoting_in_named_gallery(self):
        from tools.art.likeness_library import normal_named_import

        originals, cache = self._two_red_fixture()
        # Red but not purple against the folder's voters, with negative rivals (the Duvals Molly/Mauve shape).
        flat = np.sqrt(1 - .5 ** 2 - .08 ** 2)
        for path, vector in zip(originals, ([.5, -flat, .08], [-.5, -flat, .08])):
            self.vectors[path.read_bytes().decode()] = vector
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            assessments = {row["photoId"]: row for row in report["trustedSourceAssessment"]}
            moves = {row["photoId"]: row for row in report.get("proposedMoves", report.get("moves", []))}
            for photo_id in ("photo:image_303", "photo:image_304"):
                own = assessments[photo_id]["scores"][assessments[photo_id]["sourceFolder"]]
                self.assertTrue(.05 <= own < .15, own)
                self.assertTrue(assessments[photo_id]["namedGalleryNonvotingEligible"])
                self.assertIn("/Trusted/gallery/", moves[photo_id]["destination"])
                self.assertFalse(moves[photo_id]["destination"].startswith("Various/"))
                self.assertIs(moves[photo_id]["referenceEligible"], False)
            self.assertEqual(report["trustedRedCandidates"], [])
            self.assertNotIn("trustedRedRoutingPreview", report)

    def _fixture_red_moves(self, report, move_key):
        simulation = report["trustedRedRoutingPreview"]
        decisions = {row["photoId"]: row for row in simulation["result"]["assignments"]}
        self.assertEqual(set(decisions), {"photo:image_303", "photo:image_304", "photo:image_305"})
        evidence = {row["photoId"]: row for row in simulation["evidence"]}
        bindings = {row["photoId"]: row for row in simulation["bindings"]}
        self.assertEqual(len({row["destination"] for row in decisions.values()}), 1)
        moves = [row for row in report[move_key] if row["photoId"] not in decisions]
        for photo_id, decision in decisions.items():
            binding, proof = bindings[photo_id], evidence[photo_id]
            name = photo_id.removeprefix("photo:") + ".jpg"
            moves.append({
                "photoId": photo_id, "source": binding["currentPath"], "sha256": binding["sha256"],
                "destination": f'{decision["destination"]}/gallery/{name}',
                "directNamedIntakeSource": True, "normalAdmission": True,
                "referenceVersion": decision["referenceVersion"],
                "referenceEligible": decision.get("referenceEligible", False), "reason": decision["reason"],
                "trustedRedRelease": {
                    "sourceFolder": binding["trustedSourceFolder"], "sourceSha256": binding["sha256"],
                    "measurementSha256": binding["measurementSha256"], "referenceVersion": proof["referenceVersion"],
                },
            })
        return moves, decisions

    def test_isolated_red_group_staging_binds_prepared_native_and_rolls_back(self):
        from tools.art.likeness_library import maintenance, normal_named_import, normal_products, normal_transaction

        originals, cache = self._two_red_fixture(include_third=True)
        red_source = originals[0].relative_to(self.fixture.root).as_posix()
        prepared = self.fixture.photo("_reports/prepared/red.jpg", b"prepared red")
        drift = self.fixture.photo("_reports/prepared/drift.jpg", b"changed red")
        self.vectors["prepared red"] = self.vectors["red 303"]
        _digest, measurement = self.infer(None, None, None, prepared)
        cache.emb[cache.sha(prepared)] = measurement
        inventory = normal_named_import.preview(
            self.fixture.root, ["Trusted"], api=self.api, _inventory_only=True,
        )
        native_paths = {
            row["source"]: self.fixture.root / pathlib.PurePosixPath(row["source"])
            for row in inventory["sources"] if not row["retainedPreparation"]
        }
        native_paths[red_source] = prepared
        report, runtime = normal_named_import.preview(
            self.fixture.root, ["Trusted"], api=self.api, include_runtime=True, _native_paths=native_paths,
        )
        moves, decisions = self._fixture_red_moves(report, "proposedMoves")
        maintenance.validate_moves(self.fixture.root, moves)
        run = self.fixture.root / "_reports" / "red-transaction"
        with self.assertRaisesRegex(ValueError, "trusted red release staging binding changed"):
            normal_products.stage(
                self.fixture.root, run / "rejected", moves, (None, None, {red_source: drift}),
                profile="fast", photos=runtime["photos"], cfg=runtime["cfg"], catalog=runtime["catalog"],
                policy=runtime["policy"], archives=report["duplicateArchives"],
                trusted_named_bindings=report["bindings"],
            )
        for index, (key, value) in enumerate((
            ("sourceFolder", "Potentials/Other"), ("sourceSha256", "a" * 64),
            ("measurementSha256", "b" * 64), ("referenceVersion", ""),
        )):
            altered = copy.deepcopy(moves)
            target = next(row for row in altered if row["photoId"] == "photo:image_303")
            target["trustedRedRelease"][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(
                ValueError, "trusted red release staging binding changed",
            ):
                normal_products.stage(
                    self.fixture.root, run / f"rejected-{index}", altered, (None, None, {red_source: prepared}),
                    profile="fast", photos=runtime["photos"], cfg=runtime["cfg"], catalog=runtime["catalog"],
                    policy=runtime["policy"], archives=report["duplicateArchives"],
                    trusted_named_bindings=report["bindings"],
                )
        stage = run / "publication"
        published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, moves, (None, None, {red_source: prepared}),
            profile="fast", photos=runtime["photos"], cfg=runtime["cfg"], catalog=runtime["catalog"],
            policy=runtime["policy"], archives=report["duplicateArchives"], trusted_named_bindings=report["bindings"],
        )
        journal = run / "publication-journal.json"
        sources = {row["source"] for row in moves} | set(removed) | set(report["duplicateArchives"])
        staged_hashes = {row["native"]: row["sha256"] for row in published}
        red_move = next(row for row in moves if row["photoId"] == "photo:image_303")
        staged_red = stage / pathlib.PurePosixPath(red_move["destination"])
        staged_red.write_bytes(b"changed native after staging")
        with self.assertRaisesRegex(ValueError, "staged publication differs from its bound hash"):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindingsEvidence"], profile="fast", run_id="red-transaction",
                expected_sources={**report["sourceHashes"], **removed}, expected_staged=staged_hashes,
            )
        self.assertEqual(originals[0].read_bytes(), b"red 303")
        staged_red.unlink()
        with self.assertRaisesRegex(ValueError, "staged publication differs from its bound hash"):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindingsEvidence"], profile="fast", run_id="red-transaction",
                expected_sources={**report["sourceHashes"], **removed}, expected_staged=staged_hashes,
            )
        staged_red.write_bytes(b"prepared red")
        originals[0].write_bytes(b"changed source after staging")
        try:
            with self.assertRaisesRegex(ValueError, "normal frozen source changed before snapshot"):
                normal_transaction.publish(
                    self.fixture.root, stage, sorted(sources), journal=journal,
                    bindings=report["bindingsEvidence"], profile="fast", run_id="red-transaction",
                    expected_sources={**report["sourceHashes"], **removed}, expected_staged=staged_hashes,
                )
            self.assertFalse(any((self.fixture.root / move["destination"]).exists()
                                 for move in moves if move["photoId"] in decisions))
        finally:
            originals[0].write_bytes(b"red 303")
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindingsEvidence"], profile="fast", run_id="red-transaction",
            expected_sources={**report["sourceHashes"], **removed}, expected_staged=staged_hashes,
        )
        for move in moves:
            if move["photoId"] in decisions:
                self.assertEqual((self.fixture.root / move["destination"]).read_bytes(),
                                 b"prepared red" if move["photoId"] == "photo:image_303"
                                 else f'red {move["photoId"].rsplit("_", 1)[1]}'.encode())
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual([photo.read_bytes() for photo in originals], [b"red 303", b"red 304", b"red 305"])

    def test_isolated_rebase_red_group_staging_and_rollback(self):
        from tools.art.likeness_library import maintenance, normal_products, normal_transaction

        originals, _cache = self._two_red_fixture(include_third=True)
        preview = self.plan(trusted_named_intake=True)
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
            trusted_named_intake=True, for_apply=True, reuse_plan=preview,
        )
        moves, decisions = self._fixture_red_moves(report, "moves")
        maintenance.validate_moves(self.fixture.root, moves)
        stage = run / "red-fixture-publication"
        published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, moves, prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        journal = run / "red-fixture-journal.json"
        sources = {row["source"] for row in moves} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="red-fixture",
            expected_sources={**report["sourceHashes"], **removed},
            expected_staged={row["native"]: row["sha256"] for row in published},
            retire_folders=report["emptiedIdentityRetirement"]["folders"],
        )
        for move in moves:
            if move["photoId"] in decisions:
                self.assertEqual((self.fixture.root / move["destination"]).read_bytes(),
                                 f'red {move["photoId"].rsplit("_", 1)[1]}'.encode())
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual([photo.read_bytes() for photo in originals], [b"red 303", b"red 304", b"red 305"])

    def test_later_selected_preview_requalifies_a_rebase_orange_voter(self):
        from tools.art.likeness_library import normal_named_import, normal_products, normal_transaction, sandbox

        self._selected_disposable_fixture()
        orange = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"orange voter")
        horizontal = np.sqrt(1 - .235 ** 2)
        self.vectors["orange voter"] = [-.5 * horizontal, -np.sqrt(.75) * horizontal, .235]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, orange)
        cache.emb[cache.sha(orange)] = measurement

        preview = self.plan(trusted_named_intake=True)
        self.assertFalse(preview["trustedSourceAssessmentPublicationBlocked"])
        assessment = next(row for row in preview["trustedSourceAssessment"] if row["photoId"] == "photo:image_303")
        self.assertEqual(assessment["status"], "supported")
        self.assertEqual(assessment["trustedInitialProtection"]["band"], "orange")
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
            trusted_named_intake=True, for_apply=True, reuse_plan=preview,
        )
        move = next(row for row in report["moves"] if row["photoId"] == "photo:image_303")
        self.assertTrue(move["referenceEligible"])
        run.mkdir(parents=True, exist_ok=True)
        changed_native = run / "changed-prepared-native.jpg"
        changed_native.write_bytes(b"prepared native changed after measurement")
        with self.assertRaisesRegex(ValueError, "trusted voter staging binding changed"):
            normal_products.stage(
                self.fixture.root, run / "rejected-publication", [move],
                (None, None, {move["source"]: changed_native}), profile="fast", photos=photos, cfg=cfg,
                catalog=catalog, policy=policy, trusted_named_bindings=report["trustedNamedBindings"],
            )
        stage = run / "publication"
        _published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        journal = run / "publication-journal.json"
        sources = {item["source"] for item in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
            expected_sources={**report["sourceHashes"], **removed},
            retire_folders=report["emptiedIdentityRetirement"]["folders"],
        )
        catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        record = catalog["photos"]["photo:image_303"]
        self.assertTrue(record["membership"]["coreUse"])
        self.assertEqual(record["membership"]["assignmentEvidence"]["trustedSourceVote"]["measurementSha256"],
                         record["contentSha256"])
        self.api.cw.photo_folders({}, self.fixture.root).append(
            ("Potentials", "Trusted", self.fixture.root / "Potentials" / "Trusted")
        )
        for number in (401, 402):
            label = f"next {number}"
            photo = self.fixture.photo(f"Various/Next/facebook_1_{number}.jpg", label.encode())
            self.vectors[label] = [0., 0., -1.]
            _digest, measurement = self.infer(None, None, None, photo)
            cache.emb[cache.sha(photo)] = measurement
        frozen = normal_named_import.reconciliation.frozen_identity_cores
        seen = []

        def capture(*args, **kwargs):
            result = frozen(*args, **kwargs)
            seen.append(list(result[0]["Potentials/Trusted"]["corePhotoIds"]))
            return result

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(normal_named_import.reconciliation, "frozen_identity_cores", side_effect=capture):
            later = normal_named_import.preview(self.fixture.root, ["Next"], api=self.api)
        self.assertTrue(any("photo:image_303" in ids for ids in seen), seen)
        self.assertTrue(any("retained previously asserted voter photo:image_303" in row
                            for row in later["coreDiagnostics"]))
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(orange.read_bytes(), b"orange voter")

    def test_selected_named_clear_rival_stays_protected_in_trusted_gallery(self):
        from tools.art.likeness_library import maintenance, normal_finish, normal_named_import, sandbox

        self._selected_disposable_fixture(third=True)
        held = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"uncertain")
        self.vectors["uncertain"] = [-np.sqrt(.125), np.sqrt(.375), np.sqrt(.5)]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, held)
        cache.emb[cache.sha(held)] = measurement
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _path, report = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "ambiguous", api=self.api,
            )
            assessment = next(row for row in report["trustedSourceAssessment"] if row["photoId"] == "photo:image_303")
            self.assertEqual(assessment["status"], "supported")
            self.assertIn("trustedInitialProtection", assessment)
            self.assertIn("Models/Rival", assessment["intakeCoreProtectionConflict"]["scores"])
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            move = next(row for row in report["proposedMoves"] if row["photoId"] == "photo:image_303")
            self.assertIn("/Trusted/gallery/", move["destination"])
            normal_named_import.apply(self.fixture.root, ["Trusted"], "ambiguous", api=self.api)
            self.assertEqual((self.fixture.root / move["destination"]).read_bytes(), b"uncertain")
            saved = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            photo = saved["photos"]["photo:image_303"]
            self.assertTrue(photo["protected"])
            self.assertEqual(photo["protectionProvenance"]["rule"], "trustedNamedIntake")
            self.assertEqual(photo["protectionProvenance"]["runId"], "ambiguous")
            self.assertEqual(photo["protectionProvenance"]["homeFolder"], "Potentials/Trusted")
            normal_named_import.check_or_recover(self.fixture.root, "ambiguous", api=self.api, recover=True,
                                                 recover_apply=True)
            self.assertEqual(held.read_bytes(), b"uncertain")
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            rebase = self.plan(trusted_named_intake=True)
            assessment = next(row for row in rebase["trustedSourceAssessment"] if row["photoId"] == "photo:image_303")
            move = next(row for row in rebase["moves"] if row["photoId"] == "photo:image_303")
            self.assertEqual(assessment["status"], "supported")
            self.assertFalse(rebase["trustedSourceAssessmentPublicationBlocked"])
            self.assertIn("/Trusted/gallery/", move["destination"])
            self.assertEqual(move["photoProtectionProvenance"]["rule"], "trustedNamedIntake")
            self.assertEqual(move["photoProtectionProvenance"]["runId"], "fresh-fixture")
            replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
            self.assertEqual(replay["moves"], rebase["moves"])

    def test_selected_and_rebase_move_clear_rival_nonvoter_without_vote(self):
        from tools.art import library_backup
        from tools.art.likeness_library import (
            maintenance, named_intake, normal_finish, normal_named_import, normal_products, normal_transaction, sandbox,
        )

        self._selected_disposable_fixture()
        held = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"home review")
        self.vectors["home review"] = [.7, -np.sqrt(1 - .7 ** 2 - .17 ** 2), .17]
        recovery_candidate = named_intake.recovery_candidate

        def nonvoting_candidate(*args, **kwargs):
            row = recovery_candidate(*args, **kwargs)
            if row["photoId"] == "photo:image_303":
                row["referenceQualityEligible"] = False
            return row

        self.enterContext(mock.patch.object(named_intake, "recovery_candidate", side_effect=nonvoting_candidate))
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, held)
        cache.emb[cache.sha(held)] = measurement
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _path, report = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "named-review", api=self.api,
            )
            assessment = next(row for row in report["trustedSourceAssessment"] if row["photoId"] == "photo:image_303")
            self.assertEqual((assessment["status"], assessment["destination"]), ("rival", "Prospects/Owner"))
            self.assertIsNone(assessment.get("trustedRivalMove"))
            self.assertIsNone(assessment.get("trustedRivalFlag"))
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            move = next(row for row in report["proposedMoves"] if row["photoId"] == "photo:image_303")
            self.assertTrue(move["destination"].startswith("Prospects/Owner/review/"))
            self.assertFalse(move["referenceEligible"])
            normal_named_import.apply(self.fixture.root, ["Trusted"], "named-review", api=self.api)
            self.assertEqual((self.fixture.root / move["destination"]).read_bytes(), b"home review")
            catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            person_id = next(pid for pid, person in catalog["people"].items()
                             if person["folder"] == "Prospects/Owner")
            membership = catalog["photos"]["photo:image_303"]["membership"]
            self.assertEqual((membership["personId"], membership["coreUse"]), (person_id, False))
            normal_named_import.check_or_recover(self.fixture.root, "named-review", api=self.api, recover=True,
                                                 recover_apply=True)
            self.assertEqual(held.read_bytes(), b"home review")
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            rebase = self.plan(trusted_named_intake=True)
            self.assertFalse(rebase["trustedSourceAssessmentPublicationBlocked"])
            rebase_move = next(row for row in rebase["moves"] if row["photoId"] == "photo:image_303")
            # Band placement retired the lower-category clear-rival route: only an A15 green rival
            # moves a trusted photo, so this orange-own photo stays in its supplied Gallery.
            self.assertTrue(rebase_move["destination"].startswith("Potentials/Trusted/gallery/"))
            replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
            self.assertEqual(replay["moves"], rebase["moves"])
            report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
                self.fixture.root, "fast", "fresh-fixture", api=self.api, fresh_source_release=True,
                trusted_named_intake=True, for_apply=True, reuse_plan=rebase,
            )
        stage = run / "publication"
        _published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
        )
        journal = run / "publication-journal.json"
        sources = {item["source"] for item in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        backup = library_backup.create_backup
        with mock.patch.object(library_backup, "create_backup",
                               side_effect=lambda *args, **kwargs: backup(*args, stamp="named-review-rebase", **kwargs)):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
                expected_sources={**report["sourceHashes"], **removed},
                retire_folders=report["emptiedIdentityRetirement"]["folders"],
            )
        self.assertEqual((self.fixture.root / rebase_move["destination"]).read_bytes(), b"home review")
        catalog = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        person_id = next(pid for pid, person in catalog["people"].items()
                         if person["folder"] == "Potentials/Trusted")
        membership = catalog["photos"]["photo:image_303"]["membership"]
        self.assertEqual((membership["personId"], membership["coreUse"]),
                         (person_id, rebase_move["referenceEligible"]))
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(held.read_bytes(), b"home review")

    def test_selected_and_rebase_retain_trusted_orange_without_yellow_rival(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        self._selected_disposable_fixture()
        orange = self.fixture.photo("Various/Trusted/facebook_1_303.jpg", b"orange weak rival")
        self.vectors["orange weak rival"] = [.7, -np.sqrt(1 - .7 ** 2 - .17 ** 2), .17]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, orange)
        cache.emb[cache.sha(orange)] = measurement
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            rebase = self.plan(trusted_named_intake=True)
        for report, moves_key in ((selected, "proposedMoves"), (rebase, "moves")):
            assessment = next(row for row in report["trustedSourceAssessment"]
                              if row["photoId"] == "photo:image_303")
            move = next(row for row in report[moves_key] if row["photoId"] == "photo:image_303")
            self.assertEqual(assessment["status"], "supported")
            if report is selected:
                self.assertIn("trustedOrangeAdmission", assessment)
            else:
                self.assertEqual(assessment["trustedInitialProtection"]["band"], "orange")
            self.assertTrue(move["destination"].startswith("Potentials/Trusted/gallery/"))
            self.assertTrue(move["referenceEligible"])

    def test_protected_misplaced_trusted_source_blocks_rebase(self):
        self._selected_disposable_fixture()
        misplaced = self.fixture.photo("Various/Trusted/gallery/facebook_1_303.jpg", b"misplaced")
        self.vectors["misplaced"] = [-.5, np.sqrt(.75), 0.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, misplaced)
        cache.emb[cache.sha(misplaced)] = measurement
        path = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(path)
        catalog["photos"]["photo:image_303"] = {
            "contentSha256": metadata.content_sha256(misplaced), "protected": True,
        }
        metadata.save_catalog(catalog, path)
        with self.assertRaisesRegex(ValueError, "unresolved locks, identity or source conflicts"):
            self.plan(trusted_named_intake=True)
        self.assertEqual(misplaced.read_bytes(), b"misplaced")

    def test_scored_protected_conflict_is_published_as_bound_gallery_evidence(self):
        from tools.art.likeness_library import maintenance, named_intake, normal_named_import, normal_products, normal_transaction

        self._selected_disposable_fixture(third=True)
        assess = named_intake.assess_trusted_sources
        calls = []

        def conflicted(*args, **kwargs):
            result = assess(*args, **kwargs)
            if kwargs.get("assessment_trace") is not None:
                calls.append(None)
            if len(calls) == 1 and kwargs.get("assessment_trace") is not None:
                row = result[0]
                self.assertEqual(row["status"], "supported")
                row["intakeCoreProtectionConflict"] = {
                    "photoId": row["photoId"], "sourceFolder": row["sourceFolder"],
                    "status": "hold", "reason": "rival needs review",
                    "scores": {row["sourceFolder"]: .23, "Models/Rival": .34},
                    "decision": {"referenceVersion": "a" * 64},
                }
            return result

        with mock.patch.object(named_intake, "assess_trusted_sources", side_effect=conflicted):
            selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        calls.clear()
        with mock.patch.object(named_intake, "assess_trusted_sources", side_effect=conflicted):
            rebase, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
                self.fixture.root, "fast", "conflict-fixture", api=self.api,
                fresh_source_release=True, trusted_named_intake=True,
            )
        calls.clear()
        with mock.patch.object(named_intake, "assess_trusted_sources", side_effect=conflicted):
            replay, *_ = normal_rebase._plan(
                self.fixture.root, "fast", "conflict-fixture", api=self.api,
                fresh_source_release=True, trusted_named_intake=True, for_apply=True, reuse_plan=rebase,
            )
        for report, key in ((selected, "proposedMoves"), (rebase, "moves")):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            move = next(row for row in report[key] if row["photoId"] == "photo:image_301")
            self.assertTrue(move["referenceEligible"])
            self.assertIn("/gallery/", move["destination"])
            self.assertEqual(move["trustedCoreConflict"]["scores"]["Models/Rival"], .34)
        self.assertEqual(replay["trustedSourceAssessment"], rebase["trustedSourceAssessment"])
        published, updated, removed = normal_products.stage(
            self.fixture.root, run / "conflict-stage", rebase["moves"], prepared,
            profile="fast", photos=photos, cfg=cfg, catalog=catalog, policy=policy,
            archives=rebase["duplicateArchives"], trusted_named_bindings=rebase["trustedNamedBindings"],
            trusted_complete_reclaims=rebase["trustedCompleteReclaims"]["complete"],
        )
        membership = updated["photos"]["photo:image_301"]["membership"]
        self.assertTrue(membership["coreUse"])
        self.assertIn("trustedSourceVote", membership["assignmentEvidence"])
        self.assertEqual(membership["assignmentEvidence"]["trustedCoreConflict"]["scores"]["Models/Rival"], .34)
        metadata.validate_catalog(updated)
        next_move = copy.deepcopy(next(row for row in rebase["moves"] if row["photoId"] == "photo:image_301"))
        next_move.pop("trustedCoreConflict")
        # A later run never re-protects an already protected photo (C6).
        next_move.pop("photoProtectionProvenance", None)
        repeated = maintenance._updated_catalog(updated, [next_move], policy)
        self.assertEqual(repeated["photos"]["photo:image_301"]["membership"]["assignmentEvidence"]
                         ["trustedCoreConflict"]["scores"]["Models/Rival"], .34)
        invalid = copy.deepcopy(updated)
        invalid["photos"]["photo:image_301"]["membership"]["assignmentEvidence"].pop("trustedSourceVote")
        with self.assertRaisesRegex(ValueError, "protected conflict lacks trusted voter"):
            metadata.validate_catalog(invalid)
        journal = run / "conflict-journal.json"
        sources = {move["source"] for move in rebase["moves"]} | set(removed) | set(rebase["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, run / "conflict-stage", sorted(sources), journal=journal,
            bindings=rebase["bindings"], profile="fast", run_id="conflict-fixture",
            expected_sources={**rebase["sourceHashes"], **removed},
            expected_staged={row["native"]: row["sha256"] for row in published},
            retire_folders=rebase["emptiedIdentityRetirement"]["folders"],
        )
        normal_transaction.verify(self.fixture.root, journal)
        installed = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
        self.assertEqual(installed["photos"]["photo:image_301"]["membership"]["assignmentEvidence"]
                         ["trustedCoreConflict"]["scores"]["Models/Rival"], .34)
        normal_transaction.recover(self.fixture.root, journal, apply=True)

    def test_conflict_without_usable_rival_evidence_remains_a_blocker(self):
        from tools.art.likeness_library import named_intake

        assessment = {
            "photoId": "photo:image_301", "sourceFolder": "Models/Home",
            "intakeCoreProtectionConflict": {
                "photoId": "photo:image_301", "sourceFolder": "Models/Home",
                "scores": {"Models/Home": .2, "Models/Rival": .4},
                "reason": "rival needs review", "decision": {"referenceVersion": "a" * 64},
            },
        }
        continuity = {"conflictedPhotoIds": ["photo:image_301"]}
        self.assertEqual(named_intake.trusted_core_conflict_blockers(continuity, [assessment]), [])
        for update in ({"unavailableRivals": ["Models/Other"]},
                       {"unavailableRivalScoreBounds": {"Models/Other": .9}},
                       {"scores": {"Models/Home": .2}},
                       {"scores": {"Models/Home": .2, "Models/Rival": float("nan")}},
                       {"decision": {}}):
            candidate = copy.deepcopy(assessment)
            candidate["intakeCoreProtectionConflict"].update(update)
            self.assertEqual(named_intake.trusted_core_conflict_blockers(continuity, [candidate]),
                             ["photo:image_301"])

    def test_initially_supported_core_voter_cannot_be_released_after_rescoring(self):
        from tools.art.likeness_library import named_intake, normal_named_import

        self._selected_disposable_fixture(third=True)
        fourth = self.fixture.photo("Various/Trusted/gallery/facebook_1_398.jpg", b"fourth voter")
        self.vectors["fourth voter"] = [.15, 0., np.sqrt(1 - .15 ** 2)]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, fourth)
        cache.emb[cache.sha(fourth)] = measurement
        assess = named_intake.assess_trusted_sources
        for selected in (True, False):
            for conflict in (False, True):
                calls = []

                def lose_support(*args, **kwargs):
                    result = assess(*args, **kwargs)
                    if kwargs.get("assessment_trace") is not None:
                        calls.append(None)
                    if len(calls) == 1 and kwargs.get("assessment_trace") is not None:
                        self.assertEqual(result[0]["status"], "supported")
                        if conflict:
                            result[0]["intakeCoreProtectionConflict"] = {"status": "rival"}
                        else:
                            result[0]["status"] = "hold"
                    return result

                with self.subTest(selected=selected, conflict=conflict), mock.patch.object(
                    named_intake, "assess_trusted_sources", side_effect=lose_support,
                ):
                    report = (
                        normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
                        if selected else self.plan(trusted_named_intake=True)
                    )
                    self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
                    key = "conflictedPhotoIds" if conflict else "lostPhotoIds"
                    self.assertIn("photo:image_301", report["initialTrustedCoreContinuity"][key])

    def test_blocked_trusted_rebase_and_selected_preview_stop_without_joint_evidence(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        self._selected_disposable_fixture(third=True)
        single = self.fixture.photo("Various/Other/facebook_1_401.jpg", b"unresolved single")
        existing = self.fixture.root / "Potentials" / "Other" / "gallery"
        existing.mkdir(parents=True)
        self.api.cw.photo_folders(None, None).append(("Potentials", "Other", existing.parent))
        catalog_path = self.fixture.root / ".likeness-library.json"
        catalog = metadata.load_catalog(catalog_path)
        other_id = "person_" + "b" * 32
        catalog["people"][other_id] = {
            "id": other_id, "folder": "Potentials/Other", "displayName": "Other",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        metadata.save_catalog(catalog, catalog_path)
        self.vectors["unresolved single"] = [0., 0., -1.]
        cache = self.api.Cache(None)
        _digest, measurement = self.infer(None, None, None, single)
        cache.emb[cache.sha(single)] = measurement
        report = self.plan(trusted_named_intake=True)
        self.assertTrue(report["trustedSourceAssessmentPublicationBlocked"])
        self.assertNotIn("trustedJointGroupingEvidence", report)
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            _path, selected = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted", "Other"], "blocked-regrouping", api=self.api,
            )
        self.assertTrue(selected["trustedSourceAssessmentPublicationBlocked"])
        self.assertEqual(selected["trustedRedAssessmentStatus"], "blocked")
        self.assertNotIn("trustedJointGroupingEvidence", selected)
        self.assertEqual(single.read_bytes(), b"unresolved single")

    def test_trusted_named_inputs_are_bound_and_retained_in_integrated_plan(self):
        first = self.fixture.photo("Various/Owner/facebook_1_101.jpg", b"owner one")
        second = self.fixture.photo("Various/Owner/gallery/facebook_1_112.jpg", b"trusted two")
        duplicate = self.fixture.photo("Various/Owner/gallery/facebook_1_113.jpg", b"owner one")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})

        report = self.plan(trusted_named_intake=True)

        trusted = {"photo:image_101", "photo:image_112", "photo:image_113"}
        self.assertFalse(trusted & {row["photoId"] for row in report.get("releasedPhotoBindings") or []})
        moves = {row["source"]: row for row in report["moves"]}
        for path in (first, second, duplicate):
            source = path.relative_to(self.fixture.root).as_posix()
            self.assertTrue(moves[source]["destination"].startswith("Prospects/Owner/gallery/"))
        self.assertEqual(
            report["duplicateArchives"]["Prospects/Owner/gallery/owner_image_101.jpg"]["selectedSource"],
            first.relative_to(self.fixture.root).as_posix(),
        )
        receipt = self.fixture.root / "_reports" / "runs" / "trusted-preview.json"
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps({
            "kind": "normal-rebase-preview", "schemaVersion": 1, "status": "preview",
            "runId": "fresh-fixture", "root": str(self.fixture.root), "profile": "fast",
            "plan": report,
        }), encoding="utf-8")
        recap = normal_rebase.normal_recap.collect(receipt)
        self.assertIn("photo:image_101", recap["collisionGroups"])
        refs = report["referenceSnapshots"]["1"]["photoIds"]["Prospects/Owner"]
        self.assertEqual(set(refs), {"photo:image_101", "photo:image_112"})
        replay = self.plan(for_apply=True, reuse_plan=report, trusted_named_intake=True)
        self.assertEqual(replay["trustedSourceClaims"], report["trustedSourceClaims"])
        self.assertEqual(replay["moves"], report["moves"])
        first.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "source rows changed"):
            self.plan(for_apply=True, reuse_plan=report, trusted_named_intake=True)

    def test_trusted_rebase_binds_original_and_archives_same_id_version(self):
        from tools.art.likeness_library import normal_admission, normal_products, normal_transaction

        first = self.fixture.photo("Various/Trusted/gallery/.facebook_1_301.jpg", b"trusted one")
        alternate = self.fixture.photo("Various/Trusted/gallery/haniya_image_301.jpg", b"older processing")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({"trusted one": [0., 0., 1.], "trusted two": [.2, 0., np.sqrt(.96)]})
        self._add_trusted_fixture_member([.1, 0., np.sqrt(.99)])

        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )

        source = first.relative_to(self.fixture.root).as_posix()
        other = alternate.relative_to(self.fixture.root).as_posix()
        self.assertEqual(report["trustedSourceClaims"]["photo:image_301"]["source"], source)
        self.assertEqual(report["duplicateArchives"][other]["selectedSource"], source)
        self.assertEqual(report["duplicateArchives"][other]["sha256"], metadata.content_sha256(alternate))
        self.assertEqual(report["unresolvedDuplicateIds"], [])
        replay = self.plan(for_apply=True, reuse_plan=report, trusted_named_intake=True)
        self.assertEqual(replay["duplicateArchives"], report["duplicateArchives"])
        self.assertEqual(alternate.read_bytes(), b"older processing")
        moves = report["moves"]
        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in moves if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, moves, prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        archive = report["duplicateArchives"][other]
        self.assertEqual((stage / archive["destination"]).read_bytes(), b"older processing")
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in moves} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
            expected_sources={**report["sourceHashes"], **removed},
        )
        normal_transaction.verify(self.fixture.root, journal)
        self.assertEqual((self.fixture.root / archive["destination"]).read_bytes(), b"older processing")
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(first.read_bytes(), b"trusted one")
        self.assertEqual(alternate.read_bytes(), b"older processing")

    def test_selected_named_preview_uses_the_same_original_preference(self):
        from tools.art.likeness_library import normal_named_import

        self._selected_disposable_fixture(third=True)
        original = self.fixture.root / "Various" / "Trusted" / "gallery" / "facebook_1_301.jpg"
        renamed = original.with_name(".facebook_1_301.jpg")
        original.rename(renamed)
        alternate = self.fixture.photo("Various/Trusted/gallery/haniya_image_301.jpg", b"modified")

        report = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)

        archive = report["duplicateArchives"][alternate.relative_to(self.fixture.root).as_posix()]
        self.assertEqual(archive["selectedSource"], renamed.relative_to(self.fixture.root).as_posix())
        self.assertEqual(archive["sha256"], metadata.content_sha256(alternate))
        self.assertEqual(alternate.read_bytes(), b"modified")

    def test_trusted_rebase_keeps_ineligible_face_for_nonvoting_review(self):
        from tools.art.likeness_library.engine import Space

        self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self._add_trusted_fixture_member([.1, 0., np.sqrt(.99)])
        small = self.fixture.photo("Various/Trusted/gallery/facebook_1_303.jpg", b"small face")
        self.vectors.update({"trusted one": [0., 0., 1.], "trusted two": [.2, 0., np.sqrt(.96)]})
        self.api.Space = lambda photos, settings, mean=None: Space(photos, settings, mean=np.zeros(3))

        def infer(api, cache, embedder, path, **kwargs):
            if pathlib.Path(path).read_bytes() == b"small face":
                return metadata.content_sha256(path), {"faces": 1, "px": 56.8}
            return self.infer(api, cache, embedder, path, **kwargs)

        with mock.patch.object(normal_rebase, "_infer", side_effect=infer):
            report = self.plan(trusted_named_intake=True)

        source = small.relative_to(self.fixture.root).as_posix()
        move = next(row for row in report["moves"] if row["source"] == source)
        self.assertIn("/review/", move["destination"])
        self.assertFalse(move.get("referenceEligible", False))
        self.assertNotIn("photo:image_303", {
            photo_id for ids in report["referenceSnapshots"]["1"]["photoIds"].values() for photo_id in ids
        })

    def test_trusted_rebase_archives_exact_copy_with_existing_membership(self):
        first = self.fixture.photo("Various/Owner/gallery/facebook_1_101.jpg", b"owner one")
        self.fixture.photo("Various/Owner/gallery/facebook_1_112.jpg", b"owner two")
        person_id = "person_" + "b" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Owner", "displayName": "Owner",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        catalog["photos"]["photo:image_101"] = {
            "contentSha256": metadata.content_sha256(first), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")

        report = self.plan(trusted_named_intake=True)

        old_source = self.paths[0].relative_to(self.fixture.root).as_posix()
        self.assertEqual(report["duplicateArchives"][old_source]["selectedSource"],
                         first.relative_to(self.fixture.root).as_posix())
        cross_source = self.paths[3].relative_to(self.fixture.root).as_posix()
        self.assertEqual(report["duplicateArchives"][cross_source]["selectedPhotoId"], "photo:image_101")
        self.assertTrue(any(
            move["source"] == old_source
            for call in self.permissions.call_args_list for move in call.args[1]
        ))
        self.assertTrue(any(
            move["source"] == cross_source and move["photoId"] == "photo:image_104"
            for call in self.permissions.call_args_list for move in call.args[1]
        ))

    def test_selected_and_rebase_bind_same_trusted_sources_and_copies(self):
        from tools.art.likeness_library import normal_named_import

        first = self.fixture.photo("Various/Trusted/facebook_1_101.jpg", b"owner one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_112.jpg", b"trusted two")
        same_id = self.fixture.photo("Various/Trusted/review/facebook_1_101.jpg", b"owner one")
        same_content = self.fixture.photo("Various/Trusted/another_person_image_113.jpg", b"owner one")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})
        self._add_trusted_fixture_member([.9, np.sqrt(.19), 0.])
        catalog = self.fixture.empty_catalog()
        catalog["photos"]["photo:image_101"] = {
            "contentSha256": metadata.content_sha256(self.paths[0]), "protected": False,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second, same_id, same_content]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)

        selected_moves = {row["source"]: row for row in selected["proposedMoves"] if row.get("trustedNamedIntake")}
        rebase_moves = {row["source"]: row for row in rebase["moves"] if row.get("trustedNamedIntake")}
        self.assertEqual(
            {source: (row["photoId"], row["sha256"], row["destination"]) for source, row in selected_moves.items()},
            {source: (row["photoId"], row["sha256"], row["destination"]) for source, row in rebase_moves.items()},
        )
        old_source = self.paths[0].relative_to(self.fixture.root).as_posix()
        for report in (selected, rebase):
            archive = report["duplicateArchives"][old_source]
            self.assertEqual(archive["selectedSource"], first.relative_to(self.fixture.root).as_posix())
            self.assertEqual(archive["sha256"], metadata.content_sha256(first))
            self.assertEqual(
                report["duplicateArchives"][same_id.relative_to(self.fixture.root).as_posix()]["selectedSource"],
                first.relative_to(self.fixture.root).as_posix(),
            )
        duplicate_source = same_content.relative_to(self.fixture.root).as_posix()
        self.assertFalse(selected_moves[duplicate_source]["referenceEligible"])
        self.assertFalse(rebase_moves[duplicate_source]["referenceEligible"])

    def test_selected_and_rebase_hold_modified_id_collision_with_existing_membership(self):
        from tools.art.likeness_library import normal_named_import

        first = self.fixture.photo("Various/Trusted/facebook_1_101.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_112.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})
        person_id = "person_" + "b" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Owner", "displayName": "Owner",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        catalog["photos"]["photo:image_101"] = {
            "contentSha256": metadata.content_sha256(self.paths[0]), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        with self.assertRaisesRegex(ValueError, "unresolved source or rival dispositions"):
            normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        with self.assertRaisesRegex(ValueError, "unresolved locks, identity or source conflicts"):
            self.plan(trusted_named_intake=True)
        self.assertEqual(self.paths[0].read_bytes(), b"owner one")
        self.assertEqual(first.read_bytes(), b"trusted one")
        self.assertEqual(metadata.load_catalog(self.fixture.root / ".likeness-library.json"), catalog)

    def test_selected_and_rebase_reclaim_verified_retained_original(self):
        from tools.art.likeness_library import (
            maintenance, normal_admission, normal_finish, normal_named_import, normal_products,
            normal_transaction, retained_preparation, sandbox,
        )

        first = self.fixture.photo("Various/Trusted/facebook_1_101.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_112.jpg", b"trusted two")
        self.vectors.update({"trusted one": [0., 0., 1.], "trusted two": [.2, 0., np.sqrt(.96)]})
        self.fixture.retain_original(self.paths[0], first.read_bytes())
        person_id = "person_" + "b" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Owner", "displayName": "Owner",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        catalog["photos"]["photo:image_101"] = {
            "contentSha256": metadata.content_sha256(self.paths[0]), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        link = retained_preparation.verify_link(self.fixture.root, self.paths[0], "photo:image_101")
        self.assertIsNotNone(link)
        self.assertEqual(link["sourceSha256"], metadata.content_sha256(first))
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        source = self.paths[0].relative_to(self.fixture.root).as_posix()
        incoming = first.relative_to(self.fixture.root).as_posix()
        for report in (selected, rebase):
            archived = report["duplicateArchives"][source]
            self.assertEqual(archived["selectedSource"], incoming)
            self.assertEqual(archived["retainedDisplacedProof"]["path"], link["original"])
            self.assertEqual(archived["retainedDisplacedProof"]["manifest"], link["manifest"])

        for field in ("protected", "grouped"):
            guarded = copy.deepcopy(catalog)
            if field == "protected":
                guarded["photos"]["photo:image_101"]["protected"] = True
            else:
                guarded["photos"]["photo:image_101"]["membership"]["groupId"] = "group_guarded"
            rows, _folders, _prefixes = normal_rebase._hash_sources(
                self.fixture.root, self.api.configuration(), self.api,
                folders=[("Prospects", "Owner", self.paths[0].parent.parent),
                         ("Potentials", "Trusted", first.parent)],
            )
            incoming_rows = [row for row in rows if row["source"].startswith("Various/Trusted/")]
            claims, _trusted = normal_rebase._trusted_source_claims(incoming_rows)
            _active, held, _aliases, _updates, _ids = normal_rebase._classify_sources(
                self.fixture.root, rows, self.api.configuration(), guarded, self.api,
                archive_collisions=True, trusted_claims=claims, allow_exact_trusted_membership=True,
            )
            self.assertIn(source, {row["source"] for row in held}, field)
            self.assertIn(incoming, {row["source"] for row in held}, field)

        original = self.fixture.root / pathlib.PurePosixPath(link["original"])
        original_bytes = original.read_bytes()
        original.write_bytes(b"changed")
        for report in (selected, rebase):
            with self.assertRaisesRegex(ValueError, "retained original changed"):
                normal_rebase._retained_duplicate_sources(self.fixture.root, report["duplicateArchives"])
        original.write_bytes(original_bytes)

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            _path, bound = normal_named_import.bind_preview(
                self.fixture.root, ["Trusted"], "verified-original", api=self.api,
            )
            manifest = self.fixture.root / pathlib.PurePosixPath(link["manifest"])
            manifest_bytes = manifest.read_bytes()
            manifest.write_bytes(manifest_bytes + b" ")
            with self.assertRaisesRegex(ValueError, "evidence changed since preview"):
                normal_named_import.apply(self.fixture.root, ["Trusted"], "verified-original", api=self.api)
            manifest.write_bytes(manifest_bytes)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "verified-original", api=self.api)
            archive = bound["duplicateArchives"][source]
            move = next(row for row in bound["proposedMoves"] if row["source"] == incoming)
            self.assertEqual((self.fixture.root / archive["destination"]).read_bytes(), b"owner one")
            self.assertEqual((self.fixture.root / move["destination"]).read_bytes(), b"trusted one")
            updated = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            self.assertIn(person_id, updated["photos"]["photo:image_101"]["membership"]["sourcePersonIds"])
            normal_named_import.check_or_recover(self.fixture.root, "verified-original", api=self.api)
            normal_named_import.check_or_recover(
                self.fixture.root, "verified-original", api=self.api, recover=True, recover_apply=True,
            )
        self.assertEqual(self.paths[0].read_bytes(), b"owner one")
        self.assertEqual(first.read_bytes(), b"trusted one")
        self.assertIsNotNone(retained_preparation.verify_link(self.fixture.root, self.paths[0], "photo:image_101"))

        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "verified-rebase", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )
        moves = report["moves"]
        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in moves if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, updated, removed = normal_products.stage(
            self.fixture.root, stage, moves, prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        self.assertIn(person_id, updated["photos"]["photo:image_101"]["membership"]["sourcePersonIds"])
        archive = report["duplicateArchives"][source]
        move = next(row for row in moves if row["source"] == incoming)
        journal = run / "publication-journal.json"
        sources = {row["source"] for row in moves} | set(removed) | set(report["duplicateArchives"])
        from tools.art import library_backup

        create_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: create_backup(*args, stamp="verified-rebase", **kwargs),
        ):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="verified-rebase",
                expected_sources={
                    **report["sourceHashes"], **removed,
                    **normal_rebase._retained_duplicate_sources(self.fixture.root, report["duplicateArchives"]),
                },
            )
        normal_transaction.verify(self.fixture.root, journal)
        self.assertEqual((self.fixture.root / archive["destination"]).read_bytes(), b"owner one")
        self.assertEqual((self.fixture.root / move["destination"]).read_bytes(), b"trusted one")
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(self.paths[0].read_bytes(), b"owner one")
        self.assertEqual(first.read_bytes(), b"trusted one")
        self.assertIsNotNone(retained_preparation.verify_link(self.fixture.root, self.paths[0], "photo:image_101"))

    def test_verified_displaced_original_completely_reclaims_old_identity(self):
        from tools.art.likeness_library import (
            maintenance, normal_admission, normal_finish, normal_named_import, normal_products,
            normal_transaction, sandbox,
        )

        old = self.fixture.photo("Prospects/Former/gallery/former_image_301.jpg", b"former native")
        first = self.fixture.photo("Various/Trusted/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "former native": [0., 0., 1.], "trusted one": [0., 0., 1.],
            "trusted two": [.2, 0., np.sqrt(.96)],
        })
        self._add_trusted_fixture_member([.1, 0., np.sqrt(.99)])
        self.fixture.retain_original(old, first.read_bytes())
        person_id = "person_" + "b" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Former", "displayName": "Former",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        catalog["photos"]["photo:image_301"] = {
            "contentSha256": metadata.content_sha256(old), "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "old identity", "referenceVersion": "1" * 64,
            },
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        old_folders = self.api.cw.photo_folders
        self.api.cw.photo_folders = lambda cfg, root: old_folders(cfg, root) + [
            ("Prospects", "Former", old.parent.parent),
        ]
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, old, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        for report, key in ((selected, "completeReclaims"), (rebase, "trustedCompleteReclaims")):
            self.assertEqual(
                [(row["sourceFolder"], row["destinationFolder"]) for row in report[key]["complete"]],
                [("Prospects/Former", "Potentials/Trusted")],
            )
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            normal_named_import.bind_preview(self.fixture.root, ["Trusted"], "verified-complete", api=self.api)
            normal_named_import.apply(self.fixture.root, ["Trusted"], "verified-complete", api=self.api)
            updated = metadata.load_catalog(self.fixture.root / ".likeness-library.json")
            self.assertIn("mergedInto", updated["people"][person_id])
            self.assertIn(person_id, updated["photos"]["photo:image_301"]["membership"]["sourcePersonIds"])
            normal_named_import.check_or_recover(self.fixture.root, "verified-complete", api=self.api)
            normal_named_import.check_or_recover(
                self.fixture.root, "verified-complete", api=self.api, recover=True, recover_apply=True,
            )
        self.assertEqual(old.read_bytes(), b"former native")
        self.assertEqual(first.read_bytes(), b"trusted one")
        preview = normal_rebase._plan(
            self.fixture.root, "fast", "verified-complete-rebase", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )[0]
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "verified-complete-rebase", api=self.api,
            fresh_source_release=True, trusted_named_intake=True, for_apply=True, reuse_plan=preview,
        )
        moves = report["moves"]
        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in moves if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, updated, removed = normal_products.stage(
            self.fixture.root, stage, moves, prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        self.assertIn("mergedInto", updated["people"][person_id])
        journal = run / "publication-journal.json"
        sources = {row["source"] for row in moves} | set(removed) | set(report["duplicateArchives"])
        from tools.art import library_backup

        create_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: create_backup(*args, stamp="verified-complete-rebase", **kwargs),
        ):
            normal_transaction.publish(
                self.fixture.root, stage, sorted(sources), journal=journal,
                bindings=report["bindings"], profile="fast", run_id="verified-complete-rebase",
                expected_sources={
                    **report["sourceHashes"], **removed,
                    **normal_rebase._retained_duplicate_sources(self.fixture.root, report["duplicateArchives"]),
                },
                retire_folders=report["emptiedIdentityRetirement"]["folders"],
            )
        normal_transaction.verify(self.fixture.root, journal)
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(old.read_bytes(), b"former native")
        self.assertEqual(first.read_bytes(), b"trusted one")

    def test_selected_and_rebase_refuse_conflicting_trusted_folders(self):
        from tools.art.likeness_library import normal_named_import

        first = self.fixture.photo("Various/Alice/facebook_1_301.jpg", b"alice source")
        for suffix, content in (("301", b"bob source"), ("302", b"alice source")):
            with self.subTest(conflict="same ID" if suffix == "301" else "same content"):
                second = self.fixture.photo(
                    f"Various/Bob/gallery/facebook_2_{suffix}.jpg", content,
                )
                before = {path: path.read_bytes() for path in (first, second)}
                for names in (["Alice"], ["Bob"], ["Alice", "Bob"]):
                    with self.subTest(selection=names), self.assertRaisesRegex(ValueError, "conflict"):
                        normal_named_import.preview(self.fixture.root, names, api=self.api)
                with self.assertRaisesRegex(ValueError, "conflict|shared across identities"):
                    self.plan(trusted_named_intake=True)
                self.assertEqual({path: path.read_bytes() for path in before}, before)
                second.unlink()

    def test_direct_named_inventory_reports_existing_id_collision(self):
        source = self.fixture.photo("Various/Trusted/another_person_image_101.jpg", b"new version")
        before = source.read_bytes()
        inventory = normal_rebase._named_intake_inventory(
            self.fixture.root, self.api.configuration(), self.api, names=["Trusted"],
        )
        self.assertEqual(inventory["namedSourceCount"], 1)
        row = inventory["namedSources"][0]
        self.assertEqual(row["source"], "Various/Trusted/another_person_image_101.jpg")
        self.assertEqual(row["photoId"], "photo:image_101")
        self.assertEqual(row["sameIdExisting"][0]["byteRelationship"], "different-bytes-unverified-lineage")
        self.assertEqual(source.read_bytes(), before)

    def test_direct_named_inputs_block_rebase_without_trusted_mode(self):
        source = self.fixture.photo("Various/Trusted/facebook_1_301.jpg", b"new version")
        with self.assertRaisesRegex(ValueError, "pending named folders: Various/Trusted"):
            self.plan()
        self.assertEqual(source.read_bytes(), b"new version")

    def test_direct_and_gallery_same_id_with_different_bytes_are_held(self):
        from tools.art.likeness_library import normal_named_import

        direct = self.fixture.photo("Various/Trusted/facebook_1_301.jpg", b"direct version")
        gallery = self.fixture.photo("Various/Trusted/gallery/other_image_301.jpg", b"gallery version")
        with self.assertRaisesRegex(ValueError, "conflict"):
            normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.plan(trusted_named_intake=True)
        self.assertEqual((direct.read_bytes(), gallery.read_bytes()), (b"direct version", b"gallery version"))

    def test_direct_named_move_requires_trusted_source_and_bucketed_destination(self):
        from tools.art.likeness_library import maintenance

        source = self.fixture.photo("Various/Trusted/facebook_1_301.jpg", b"new version")
        move = {
            "source": source.relative_to(self.fixture.root).as_posix(),
            "destination": "Potentials/Trusted/gallery/trusted_image_301.jpg",
            "photoId": "photo:image_301", "sha256": metadata.content_sha256(source),
        }
        with self.assertRaisesRegex(ValueError, "unsafe reconciliation source"):
            maintenance.validate_moves(self.fixture.root, [move])
        move["directNamedIntakeSource"] = "true"
        with self.assertRaisesRegex(ValueError, "unsafe reconciliation source"):
            maintenance.validate_moves(self.fixture.root, [move])
        del move["directNamedIntakeSource"]
        move["trustedNamedIntake"] = True
        maintenance.validate_moves(self.fixture.root, [move])
        move["destination"] = "Various/Other/facebook_1_301.jpg"
        with self.assertRaisesRegex(ValueError, "unsafe reconciliation destination"):
            maintenance.validate_moves(self.fixture.root, [move])

    def test_direct_named_held_and_rival_moves_do_not_claim_trusted_identity(self):
        from tools.art.likeness_library import maintenance, named_intake

        for index, status in enumerate(("hold", "rival"), start=301):
            with self.subTest(status=status):
                source = self.fixture.photo(f"Various/Trusted/facebook_1_{index}.jpg", status.encode())
                row = {
                    "photoId": f"photo:image_{index}",
                    "source": source.relative_to(self.fixture.root).as_posix(),
                    "sourceHash": metadata.content_sha256(source),
                    "owner": "Potentials/Trusted", "bucket": "gallery",
                    "standardName": f"trusted_image_{index}.jpg", "trustedSource": True,
                }
                assessment = {"photoId": row["photoId"], "status": status}
                if status == "rival":
                    assessment.update(destination="Models/Rival", decision={"referenceVersion": "version"},
                                      scores={"Models/Rival": .7})
                move = named_intake.trusted_source_moves(
                    [row], [assessment], {}, "version", set(), lambda _photo_id: str(index),
                    policy=normal_rebase.load_policy(),
                )[0]
                self.assertFalse(move.get("trustedNamedIntake", False))
                self.assertIs(move["directNamedIntakeSource"], True)
                self.assertFalse(move["referenceEligible"])
                self.assertEqual(
                    pathlib.PurePosixPath(move["destination"]).parent.as_posix(),
                    "Various/review" if status == "hold" else "Models/Rival/review",
                )
                maintenance.validate_moves(self.fixture.root, [move])
                with self.assertRaisesRegex(ValueError, "unsafe reconciliation source"):
                    maintenance.validate_moves(
                        self.fixture.root, [{key: value for key, value in move.items()
                                             if key != "directNamedIntakeSource"}],
                    )

    def test_selected_same_name_outlier_is_previewed_but_not_published(self):
        from tools.art.likeness_library import normal_named_import, sandbox

        first = self.fixture.photo("Various/Owner/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Owner/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            report = normal_named_import.preview(self.fixture.root, ["Owner"], api=self.api)
            self.assertEqual(
                [row["photoId"] for row in report["sameNameRemainders"]],
                ["photo:image_103"],
            )
            self.assertEqual(
                report["sameNameRemainders"][0]["source"],
                "Prospects/Owner/gallery/owner_image_103.jpg",
            )
            self.assertTrue(report["sameNameRemainderPublicationBlocked"])
            self.assertEqual(report["sameNameExactSupportedCopies"][0]["photoId"], "photo:image_104")
            self.assertIn("require a rename transaction", report["limitations"])
            _, bound = normal_named_import.bind_preview(self.fixture.root, ["Owner"], "same-name", api=self.api)
            self.assertTrue(bound["sameNameRemainderPublicationBlocked"])
            with mock.patch.object(normal_named_import, "preview") as reassess:
                with self.assertRaisesRegex(ValueError, "same-name.*photo:image_103"):
                    normal_named_import.apply(self.fixture.root, ["Owner"], "same-name", api=self.api)
                reassess.assert_not_called()
        self.assertEqual(self.paths[2].read_bytes(), b"outlier")
        self.assertEqual(first.read_bytes(), b"trusted one")
        self.assertEqual(second.read_bytes(), b"trusted two")

    def test_selected_same_name_preview_prepares_generated_name_for_existing_identity(self):
        from tools.art.likeness_library import normal_named_import, person_rename, sandbox

        first = self.fixture.photo("Various/Owner/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Owner/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})
        person_id = "person_" + "a" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Owner", "displayName": "Owner",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")
        before = person_rename.tree_hash(self.fixture.root / "Prospects" / "Owner")

        report = normal_named_import.preview(self.fixture.root, ["Owner"], api=self.api)

        prepared = report["sameNameRenamePreparation"]
        self.assertEqual(prepared["held"], [])
        self.assertEqual(len(prepared["prepared"]), 1)
        self.assertEqual(prepared["prepared"][0]["personId"], person_id)
        self.assertEqual(prepared["prepared"][0]["names"]["originalSource"], "generated")
        self.assertNotEqual(prepared["prepared"][0]["destinationFolder"], "Prospects/Owner")
        partition = prepared["prepared"][0]["photoPartition"]
        self.assertEqual(
            [row["photoId"] for row in partition["keptTrustedPhotos"]],
            ["photo:image_101", "photo:image_102", "photo:image_104", "photo:image_105"],
        )
        self.assertEqual(
            [row["photoId"] for row in partition["displacedPhotos"]],
            ["photo:image_103"],
        )
        self.assertTrue(report["sameNameRemainderPublicationBlocked"])
        self.paths[3].write_bytes(b"outlier")
        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            _, bound = normal_named_import.bind_preview(self.fixture.root, ["Owner"], "nonvoting", api=self.api)
        self.assertTrue(bound["sameNameRemainderPublicationBlocked"])
        self.assertIn("nonvoting", bound["sameNameRenamePreparation"]["held"][0]["reason"])
        self.paths[3].write_bytes(b"owner one")
        self.assertEqual(person_rename.tree_hash(self.fixture.root / "Prospects" / "Owner"), before)
        self.assertEqual(metadata.load_catalog(self.fixture.root / ".likeness-library.json"), catalog)

    def test_same_name_destination_without_admission_is_a_remainder(self):
        from tools.art.likeness_library import named_intake

        row = {
            "photoId": "photo:image_101", "source": "Prospects/Owner/gallery/owner_image_101.jpg",
            "sourceFolder": "Prospects/Owner", "destination": "Prospects/Owner",
        }
        self.assertEqual(named_intake.same_name_remainders({"retained": [row]}, ["Prospects/Owner"]), [row])
        row["normalAdmission"] = True
        self.assertEqual(named_intake.same_name_remainders({"retained": [row]}, ["Prospects/Owner"]), [])

    def test_exact_nonvoting_copy_requires_supported_same_folder_gallery_reference(self):
        from tools.art.likeness_library import named_intake

        reference = {
            "photoId": "photo:image_101", "source": "Prospects/Owner/gallery/owner_image_101.jpg",
            "owner": "Prospects/Owner", "bucket": "gallery", "sourceHash": "a" * 64,
        }
        copy_row = {**reference, "photoId": "photo:image_104", "source": "Prospects/Owner/gallery/owner_image_104.jpg"}
        decision = {
            "source": reference["source"], "normalAdmission": True, "destination": "Prospects/Owner",
        }
        catalog = {"people": {}, "photos": {}}
        assess = lambda: named_intake.exact_supported_nonvoting(
            [copy_row], [reference], {"retained": [decision]}, ["Prospects/Owner"], catalog,
        )
        self.assertEqual(assess()[0]["referencePhotoId"], "photo:image_101")
        decision["normalAdmission"] = False
        self.assertEqual(assess(), [])
        decision["normalAdmission"] = True
        decision["reviewDestination"] = "Prospects/Owner/review"
        self.assertEqual(assess(), [])
        decision.pop("reviewDestination")
        copy_row["owner"] = "Models/Other"
        self.assertEqual(assess(), [])
        copy_row["owner"] = "Prospects/Owner"
        catalog["photos"][copy_row["photoId"]] = {"rejectedPersonIds": ["person_rejected"]}
        self.assertEqual(assess(), [])
        catalog["photos"][copy_row["photoId"]] = {"protected": True}
        self.assertEqual(assess(), [])

    def test_selected_fast_split_publishes_and_recovers_identity_partition(self):
        from tools.art import library_backup
        from tools.art.likeness_library import (
            derivatives, maintenance, normal_finish, normal_named_import, retained_preparation, sandbox,
        )

        first = self.fixture.photo("Various/Owner/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Owner/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.],
        })
        person_id = "person_" + "a" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Owner", "displayName": "Owner",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        for path in (self.paths[0], self.paths[1], self.paths[2], self.paths[3], self.paths[6]):
            catalog["photos"][metadata.photo_id_from_name(path.name)] = {
                "contentSha256": metadata.content_sha256(path), "protected": False,
                "membership": {
                    "personId": person_id, "groupId": None, "status": "supported", "coreUse": False,
                    "reason": "prior identity", "referenceVersion": "a" * 64,
                },
            }
        owner = self.fixture.root / "Prospects" / "Owner"
        derivative_data = {"entries": {}}
        derivative_paths = {}
        for path in (self.paths[0], self.paths[2]):
            preparation = self.fixture.root / "_reports" / "fixture-preparation" / path.stem
            preparation.mkdir(parents=True)
            (preparation / "original.jpg").write_bytes(path.read_bytes())
            (preparation / "detail.html").write_text('<body><a href="../original.jpg">Original</a></body>', encoding="utf-8")
            row = {
                "source": path.relative_to(self.fixture.root).as_posix(),
                "photoId": metadata.photo_id_from_name(path.name),
                "sourceSha256": metadata.content_sha256(path), "retained": "original.jpg",
                "detail": "detail.html", "detailSha256": metadata.content_sha256(preparation / "detail.html"),
                "processing": {"final": "original"}, "sourceScope": {"matchingDomain": "general"},
                "outcome": "compared", "variants": {},
            }
            retained_preparation.stage_photo(
                self.fixture.root, row["source"], preparation, row, recipe={"id": "fixture"}, storage_mode="lean",
            )
            relative = derivatives.relative_target(path, "padded")
            derivative = owner / relative
            derivative.parent.mkdir(parents=True, exist_ok=True)
            derivative.write_bytes(b"derivative for " + path.read_bytes())
            derivative_paths[path] = derivative
            derivative_data["entries"][relative.as_posix()] = {
                "source": path.relative_to(owner).as_posix(), "sourceSha256": metadata.content_sha256(path),
                "sha256": metadata.content_sha256(derivative), "box": None,
                "recipe": derivatives.RECIPE, "sourcePrepared": True,
            }
        derivatives.save(owner, derivative_data)
        manifest_bytes = derivatives.manifest_path(owner).read_bytes()
        catalog_path = self.fixture.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalog_path)
        prior_catalog = catalog_path.read_bytes()
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True), \
                mock.patch.object(maintenance, "require_authorization"), \
                mock.patch.object(maintenance, "_validate_permissions", side_effect=real_validate_permissions), \
                mock.patch.object(normal_finish, "viewers", return_value=[]):
            backup = library_backup.create_backup
            normal_named_import.bind_preview(self.fixture.root, ["Owner"], "split-fail", api=self.api)
            with mock.patch.object(
                library_backup, "create_backup",
                side_effect=lambda *args, **kwargs: backup(*args, stamp="split-fail", **kwargs),
            ), mock.patch.object(normal_finish, "viewers", side_effect=RuntimeError("viewer failure")):
                with self.assertRaisesRegex(OSError, "rolled-back.*viewer failure"):
                    normal_named_import.apply(self.fixture.root, ["Owner"], "split-fail", api=self.api)
            self.assertEqual(catalog_path.read_bytes(), prior_catalog)
            self.assertEqual(self.paths[2].read_bytes(), b"outlier")
            self.assertEqual(first.read_bytes(), b"trusted one")
            self.assertEqual(derivatives.manifest_path(owner).read_bytes(), manifest_bytes)
            normal_named_import.check_or_recover(self.fixture.root, "split-fail", api=self.api, recover=True)
            _, report = normal_named_import.bind_preview(self.fixture.root, ["Owner"], "split", api=self.api)
            self.assertFalse(report["sameNameRemainderPublicationBlocked"])
            split = report["sameNameRemainderSplits"][0]
            self.assertEqual([row["photoId"] for row in split["photoPartition"]["displacedPhotos"]],
                             ["photo:image_103"])
            normal_named_import.apply(self.fixture.root, ["Owner"], "split", api=self.api)
            updated = metadata.load_catalog(catalog_path)
            self.assertEqual(updated["people"][person_id]["folder"], split["destinationFolder"])
            self.assertEqual(updated["photos"]["photo:image_103"]["membership"]["personId"], person_id)
            trusted_id = updated["photos"]["photo:image_101"]["membership"]["personId"]
            self.assertNotEqual(trusted_id, person_id)
            self.assertEqual(updated["photos"]["photo:image_104"]["membership"]["personId"], trusted_id)
            self.assertEqual(updated["people"][trusted_id]["folder"], "Prospects/Owner")
            self.assertEqual(updated["people"][trusted_id]["names"]["originalSource"], "named-intake")
            displaced = self.fixture.root / pathlib.PurePosixPath(
                split["photoPartition"]["displacedPhotos"][0]["destination"]
            )
            self.assertEqual(displaced.read_bytes(), b"outlier")
            generated_owner = self.fixture.root / pathlib.PurePosixPath(split["destinationFolder"])
            moved_derivative = generated_owner / derivatives.relative_target(self.paths[2], "padded")
            self.assertEqual(moved_derivative.read_bytes(), b"derivative for outlier")
            self.assertFalse(derivative_paths[self.paths[2]].exists())
            self.assertTrue(derivative_paths[self.paths[0]].is_file())
            self.assertEqual(len(derivatives.load(owner)["entries"]), 1)
            self.assertEqual(len(derivatives.load(generated_owner)["entries"]), 1)
            self.assertIsNotNone(retained_preparation.verify_link(
                self.fixture.root, displaced.relative_to(self.fixture.root).as_posix(), "photo:image_103",
            ))
            self.assertIsNotNone(retained_preparation.verify_link(self.fixture.root, self.paths[0], "photo:image_101"))
            normal_named_import.check_or_recover(
                self.fixture.root, "split", api=self.api, recover=True, recover_apply=True,
            )
        self.assertEqual(catalog_path.read_bytes(), prior_catalog)
        self.assertEqual(self.paths[2].read_bytes(), b"outlier")
        self.assertEqual(first.read_bytes(), b"trusted one")
        self.assertEqual(self.paths[4].read_bytes(), b"rival one")
        self.assertEqual(derivatives.manifest_path(owner).read_bytes(), manifest_bytes)
        self.assertEqual(derivative_paths[self.paths[2]].read_bytes(), b"derivative for outlier")
        self.assertIsNotNone(retained_preparation.verify_link(self.fixture.root, self.paths[2], "photo:image_103"))
        self.assertFalse(displaced.exists())

    def test_rebase_same_name_protected_remainder_is_previewed_but_not_published(self):
        remainder = self.fixture.photo("Prospects/Owner/review/owner_image_107.jpg", b"protected outlier")
        self.fixture.photo("Various/Owner/gallery/facebook_1_301.jpg", b"trusted one")
        self.fixture.photo("Various/Owner/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.],
            "protected outlier": self.vectors["rival one"],
        })
        catalog = self.fixture.empty_catalog()
        catalog["photos"]["photo:image_107"] = {
            "contentSha256": metadata.content_sha256(remainder), "protected": True,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")

        report = self.plan(trusted_named_intake=True)
        self.assertEqual(
            [row["photoId"] for row in report["sameNameRemainders"]], ["photo:image_107"],
        )
        self.assertEqual(
            report["sameNameRemainders"][0]["source"], "Prospects/Owner/review/owner_image_107.jpg",
        )
        self.assertTrue(report["sameNameRemainderPublicationBlocked"])
        tampered = copy.deepcopy(report)
        tampered["sameNameRemainders"] = []
        with self.assertRaisesRegex(ValueError, "same-name remainder evidence differs"):
            self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=tampered)
        with self.assertRaisesRegex(ValueError, "same-name.*photo:image_107"):
            self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=report)
        receipt = self.fixture.root / "blocked-preview.json"
        receipt.write_text(json.dumps({
            "kind": "normal-rebase-preview", "schemaVersion": 1, "status": "preview",
            "root": str(self.fixture.root), "runId": "fresh-fixture", "profile": "fast",
            "implementationSHA256": metadata.content_sha256(pathlib.Path(normal_rebase.__file__)),
            "bindings": {"fixture": "bound"}, "plan": report,
        }), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "same-name.*photo:image_107"):
            normal_rebase._preview_for_apply(
                self.fixture.root, receipt, "fresh-fixture", "fast", {"fixture": "bound"},
            )
        altered = json.loads(receipt.read_text(encoding="utf-8"))
        altered["plan"]["sameNameRemainderPublicationBlocked"] = False
        receipt.write_text(json.dumps(altered), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "same-name remainder evidence is malformed"):
            normal_rebase._preview_for_apply(
                self.fixture.root, receipt, "fresh-fixture", "fast", {"fixture": "bound"},
            )
        self.assertEqual(remainder.read_bytes(), b"protected outlier")

    def test_rebase_allows_same_name_outlier_routed_to_another_identity(self):
        self.fixture.photo("Various/Owner/gallery/facebook_1_301.jpg", b"trusted one")
        self.fixture.photo("Various/Owner/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})

        report = self.plan(trusted_named_intake=True)

        move = next(row for row in report["moves"] if row["photoId"] == "photo:image_103")
        self.assertTrue(move["destination"].startswith("Models/Rival/gallery/"))
        self.assertEqual(report["sameNameRemainders"], [])
        self.assertFalse(report["sameNameRemainderPublicationBlocked"])

    def test_overlapping_old_core_retains_two_voters_and_protects_trusted_rival_match(self):
        from tools.art.likeness_library import named_intake, normal_admission, normal_named_import

        first = self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.],
            "outlier": [.9, np.sqrt(.19), 0.],
        })
        self._add_trusted_fixture_member([1., 0., 0.])
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        for report in (selected, rebase):
            self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
            assessments = {row["photoId"]: row for row in report["trustedSourceAssessment"]}
            self.assertEqual(assessments["photo:image_301"]["status"], "supported")
            self.assertEqual(assessments["photo:image_302"]["status"], "supported")
            self.assertIn("trustedInitialProtection", assessments["photo:image_302"])
            if report is selected:
                evidence = named_intake.trusted_core_conflict_evidence(assessments["photo:image_302"])
                self.assertGreater(evidence["scores"]["Prospects/Owner"],
                                   evidence["scores"][evidence["homeFolder"]])
            else:
                # Band placement: a higher rival is evidence only; B2 is the review flag.
                self.assertNotIn("intakeCoreProtectionConflict", assessments["photo:image_302"])
            self.assertEqual(assessments["photo:image_399"]["status"], "supported")
        self.assertTrue(rebase["publicationPermissionsVerified"])
        selected_sources = {row["photoId"]: row for row in selected["selectedSources"]}
        for photo_id in ("photo:image_301", "photo:image_302", "photo:image_399"):
            self.assertTrue(selected_sources[photo_id]["referenceEligible"])
        selected_moves = {row["photoId"]: row for row in selected["proposedMoves"]}
        self.assertIn("/Trusted/gallery/", selected_moves["photo:image_302"]["destination"])
        replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        self.assertEqual(replay["moves"], rebase["moves"])

        original_route = normal_admission.two_round_plan

        def changed_rival(api, candidates, cores, references, *args, **kwargs):
            result = original_route(api, candidates, cores, references, *args, **kwargs)
            if "Potentials/Trusted" not in cores:
                decisions = result["assignments"] + result["held"]
                result["assignments"] = []
                result["held"] = [
                    {**decision, "destination": None, "reviewDestination": "Various/review"}
                    for decision in decisions
                ]
            return result

        with mock.patch.object(normal_admission, "two_round_plan", side_effect=changed_rival):
            changed = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        protected = next(row for row in changed["trustedSourceAssessment"] if row["photoId"] == "photo:image_302")
        self.assertEqual(protected["status"], "supported")
        self.assertIn("trustedInitialProtection", protected)

    def test_selected_and_rebase_recover_same_existing_member(self):
        from tools.art.likeness_library import named_intake, normal_named_import

        first = self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.98, np.sqrt(.0396), 0.],
            "owner two": [.2, np.sqrt(.96), 0.], "owner three": [.3, np.sqrt(.91), 0.],
            "outlier": [.9, np.sqrt(.19), 0.],
        })
        self._add_trusted_fixture_member([.995, np.sqrt(1 - .995 ** 2), 0.])
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            rebase = self.plan(trusted_named_intake=True)

        self.assertFalse(rebase.get("releasedPhotoBindings"))
        self.assertEqual(selected["referenceVersion"], rebase["trustedRecovery"]["referenceVersion"])
        source = self.paths[0].relative_to(self.fixture.root).as_posix()
        selected_move = next(row for row in selected["proposedMoves"] if row["source"] == source)
        rebase_move = next(row for row in rebase["moves"] if row["source"] == source)
        self.assertEqual(rebase_move["destination"], selected_move["destination"])
        self.assertFalse(rebase_move["referenceEligible"])
        self.assertNotIn("photo:image_101", rebase["referenceSnapshots"]["1"]["photoIds"]["Prospects/Owner"])
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            replay = self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=rebase)
        self.assertEqual(replay["trustedRecovery"], rebase["trustedRecovery"])
        self.assertEqual(replay["moves"], rebase["moves"])
        changed = copy.deepcopy(rebase)
        changed["trustedRecovery"]["proposals"][0]["destination"] = "Potentials/Other"
        with self.assertRaisesRegex(ValueError, "trusted recovery decisions differ"):
            self.plan(trusted_named_intake=True, for_apply=True, reuse_plan=changed)

        catalog = self.fixture.empty_catalog()
        person_id = "person_" + "c" * 32
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Owner", "displayName": "Owner",
            "folderHistory": [], "identityAnchors": [], "protected": True,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        protected_selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        protected_rebase = self.plan(trusted_named_intake=True)
        self.assertNotIn(source, {row["source"] for row in protected_selected["proposedMoves"]})
        self.assertNotIn(source, {row["source"] for row in protected_rebase["moves"]})
        from tools.art.likeness_library import reconciliation

        frozen = reconciliation.frozen_identity_cores

        def missing_rival(*args, **kwargs):
            cores, locked, diagnostics = frozen(*args, **kwargs)
            cores.pop("Models/Rival")
            return cores, locked, diagnostics

        with mock.patch.object(reconciliation, "frozen_identity_cores", side_effect=missing_rival):
            with self.assertRaisesRegex(ValueError, "unqualified rival Gallery cores: Models/Rival"):
                normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
            with self.assertRaisesRegex(ValueError, "unqualified rival Gallery cores: Models/Rival"):
                self.plan(trusted_named_intake=True)

    def test_trusted_rebase_retires_a_fully_recovered_core_and_restores_it(self):
        from tools.art.likeness_library import normal_named_import, normal_products, normal_transaction

        for path in self.paths:
            path.unlink()
        first = self.fixture.photo("Prospects/Former/gallery/former_image_301.jpg", b"former one")
        second = self.fixture.photo("Prospects/Former/gallery/former_image_302.jpg", b"former two")
        trusted_first = self.fixture.photo("Various/Trusted/gallery/facebook_1_401.jpg", b"trusted one")
        trusted_second = self.fixture.photo("Various/Trusted/gallery/facebook_1_402.jpg", b"trusted two")
        self.vectors.update({
            "former one": [.3, 0., np.sqrt(.91)], "former two": [-.3, 0., np.sqrt(.91)],
            "trusted one": [0., .5, np.sqrt(.75)], "trusted two": [0., -.5, np.sqrt(.75)],
        })
        extra = self._add_trusted_fixture_member([0., 0., 1.])
        person_id = "person_" + "a" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Former", "displayName": "Former",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in (first, second, trusted_first, trusted_second, extra):
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        with mock.patch.object(normal_rebase.normal_finish, "check_batch", side_effect=real_check_batch):
            report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
                self.fixture.root, "fast", "recovered-core", api=self.api,
                fresh_source_release=True, trusted_named_intake=True,
            )
        self.assertFalse(report.get("releasedPhotoBindings"))
        self.assertEqual(report["trustedRecovery"]["retiredCores"], ["Prospects/Former"])
        self.assertEqual(
            {row["source"]: row["destination"] for row in selected["proposedMoves"]},
            {row["source"]: row["destination"] for row in report["moves"]},
        )
        reclaims = report["trustedCompleteReclaims"]["complete"]
        self.assertEqual([row["sourcePersonId"] for row in reclaims], [person_id])
        stage = run / "publication"
        _published, updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"], trusted_complete_reclaims=reclaims,
        )
        self.assertIn("mergedInto", updated["people"][person_id])
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="recovered-core",
            expected_sources={**report["sourceHashes"], **removed},
            retire_folders=report["emptiedIdentityRetirement"]["folders"],
        )
        normal_transaction.verify(self.fixture.root, journal)
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(first.read_bytes(), b"former one")
        self.assertEqual(second.read_bytes(), b"former two")
        self.assertNotIn("mergedInto", metadata.load_catalog(self.fixture.root / ".likeness-library.json")["people"][person_id])

        metadata.save_catalog(self.fixture.empty_catalog(), self.fixture.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "without a supported complete reclaim"):
            self.plan(trusted_named_intake=True)

    def test_selected_and_rebase_cast_guard_and_fresh_release_difference(self):
        from tools.art.likeness_library import normal_named_import

        first = self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        for category, offset in (("Sisters", 400), ("Angels", 500)):
            for index, payload in enumerate(("cast one", "cast two", "cast outlier"), offset):
                path = self.fixture.photo(
                    f"{category}/Slot/gallery/slot_image_{index}.jpg",
                    f"{category} {payload}".encode(),
                )
                self.paths.append(path)
            self.api.cw.photo_folders(None, None).append(
                (category, "Slot", self.fixture.root / category / "Slot")
            )
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.],
            "Sisters cast one": [0., 0., 1.],
            "Sisters cast two": [0., .1, np.sqrt(.99)],
            "Sisters cast outlier": [.9, np.sqrt(.19), 0.],
            "Angels cast one": [0., 0., -1.],
            "Angels cast two": [0., .1, -np.sqrt(.99)],
            "Angels cast outlier": [.9, np.sqrt(.19), 0.],
        })
        self._add_trusted_fixture_member([.9, np.sqrt(.19), 0.])
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)

        self.assertEqual(selected["referenceVersion"], rebase["trustedRecovery"]["referenceVersion"])
        for category, photo_id in (("Sisters", "photo:image_402"), ("Angels", "photo:image_502")):
            with self.subTest(category=category):
                retained = next(row for row in selected["retained"] if row["photoId"] == photo_id)
                self.assertIn("protected", json.dumps(retained).lower())
                self.assertNotIn(photo_id, {row["photoId"] for row in selected["proposedMoves"]})
                self.assertNotIn(photo_id, {row["photoId"] for row in rebase["trustedRecovery"]["proposals"]})
                released = next(row for row in rebase["moves"] if row["photoId"] == photo_id)
                self.assertEqual(released["releasedPhotoId"], photo_id)
                self.assertTrue(released["destination"].startswith("Various/review/"))
                self.assertEqual(released["reason"], "existing identity match needs review")

    def test_selected_and_rebase_hold_recovery_when_another_rival_competes(self):
        from tools.art.likeness_library import normal_named_import

        first = self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.],
            "outlier": [.9, np.sqrt(.19), 0.],
            "rival one": [.95, 0., np.sqrt(1 - .95 ** 2)],
            "rival two": [.95, 0., -np.sqrt(1 - .95 ** 2)],
        })
        self._add_trusted_fixture_member([.9, np.sqrt(.19), 0.])
        rival_id = "person_" + "d" * 32
        catalog = self.fixture.empty_catalog()
        catalog["people"][rival_id] = {
            "id": rival_id, "folder": "Models/Rival", "displayName": "Rival",
            "folderHistory": [], "identityAnchors": [], "protected": True,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        self.assertEqual(selected["referenceVersion"], rebase["trustedRecovery"]["referenceVersion"])
        source = self.paths[0].relative_to(self.fixture.root).as_posix()
        self.assertNotIn(source, {row["source"] for row in selected["proposedMoves"]})
        self.assertNotIn(source, {row["source"] for row in rebase["trustedRecovery"]["proposals"]})
        retained = next(row for row in selected["retained"] if row["photoId"] == "photo:image_101")
        self.assertIn("Models/Rival", json.dumps(retained))

    def test_selected_and_fresh_rebase_review_hold_scope(self):
        from tools.art.likeness_library import normal_named_import

        old = self.paths[2]
        review = old.parent.parent / "review" / old.name
        review.parent.mkdir()
        old.rename(review)
        self.paths[2] = review
        first = self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        second = self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "owner one": [0., 1., 0.], "owner two": [.2, np.sqrt(.96), 0.],
            "owner three": [-.2, np.sqrt(.96), 0.], "outlier": [1., 0., 0.],
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.],
        })
        self._add_trusted_fixture_member([.9, np.sqrt(.19), 0.])
        cache = self.api.Cache(None)
        cache.centering_mean, cache.centering_domain = [0., 0., 0.], "general"
        cache.sha = lambda path: hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()
        for path in [*self.paths, first, second]:
            _digest, measurement = self.infer(None, None, None, path)
            cache.emb[cache.sha(path)] = measurement
        self.api.Cache = lambda _path: cache
        self.api.__file__ = str(fixtures.ROOT / "tools" / "art" / "likeness.py")

        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        source = review.relative_to(self.fixture.root).as_posix()
        self.assertEqual(selected["referenceVersion"], rebase["trustedRecovery"]["referenceVersion"])
        self.assertEqual(
            next(row["destination"] for row in selected["proposedMoves"] if row["source"] == source),
            next(row["destination"] for row in rebase["moves"] if row["source"] == source),
        )

        catalog = self.fixture.empty_catalog()
        catalog["photos"]["photo:image_103"] = {
            "contentSha256": metadata.content_sha256(review), "protected": False,
        }
        catalog["actions"].append({
            "id": "action_" + "b" * 32, "timestamp": "2026-11-22T00:00:00Z",
            "actor": "user", "type": "sent-to-review",
            "destination": source, "photoIds": ["photo:image_103"],
        })
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        self.assertNotIn(source, {row["source"] for row in selected["proposedMoves"]})
        self.assertIn(source, {row["source"] for row in rebase["moves"]})
        self.assertIn(
            {"photoId": "photo:image_103", "source": source}, rebase["priorExplicitReviewPlacements"],
        )

        catalog["actions"][0]["type"] = "match-accepted"
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        selected = normal_named_import.preview(self.fixture.root, ["Trusted"], api=self.api)
        rebase = self.plan(trusted_named_intake=True)
        self.assertNotIn(source, {row["source"] for row in selected["proposedMoves"]})
        self.assertNotIn(source, {row["source"] for row in rebase["moves"]})

    def test_trusted_rebase_publishes_all_62_named_folders(self):
        from tools.art.likeness_library import normal_admission, normal_products, normal_transaction

        size = 127
        self.vectors = {key: value + [0.] * (size - 3) for key, value in self.vectors.items()}
        base_space = self.api.Space.__bases__[0]

        class BatchSpace(base_space):
            def __init__(self, photos, settings, mean=None):
                super().__init__(photos, settings, mean=np.zeros(size))

        self.api.Space = BatchSpace
        selected_sources = set()
        for index in range(62):
            for variant, sign in enumerate((1, -1, 0)):
                text = f"named-{index}-{variant}"
                vector = np.zeros(size)
                vector[3 + index] = .9 if sign else 1.
                vector[65 + index] = sign * np.sqrt(1 - .9 ** 2)
                self.vectors[text] = vector.tolist()
                path = self.fixture.photo(
                    f"Various/Person {index:02d}/gallery/facebook_1_{1000 + index * 3 + variant}.jpg",
                    text.encode(),
                )
                selected_sources.add(path.relative_to(self.fixture.root).as_posix())

        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "fresh-fixture", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )

        self.assertEqual(len(report["trustedNamedBindings"]), 62)
        self.assertEqual(sum(len(rows) for rows in report["trustedSources"].values()), 186)
        trusted_moves = [row for row in report["moves"] if row.get("trustedNamedIntake")]
        self.assertEqual({row["source"] for row in trusted_moves}, selected_sources)
        self.assertEqual(len(trusted_moves), 186)
        for move in trusted_moves:
            source_name = pathlib.PurePosixPath(move["source"]).parts[1]
            self.assertEqual(pathlib.PurePosixPath(move["destination"]).parts[1], source_name)

        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in report["moves"] if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        named_people = {person["namedIntake"]["sourceFolder"] for person in updated["people"].values()
                        if person.get("namedIntake")}
        self.assertEqual(named_people, {f"Various/Person {index:02d}" for index in range(62)})
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="fresh-fixture",
            expected_sources={**report["sourceHashes"], **removed},
        )
        normal_transaction.verify(self.fixture.root, journal)
        for move in trusted_moves:
            self.assertTrue((self.fixture.root / move["destination"]).is_file())
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertTrue(all((self.fixture.root / source).is_file() for source in selected_sources))

    def test_trusted_plan_stages_publishes_and_recovers_exact_copy(self):
        from tools.art.likeness_library import normal_admission, normal_products, normal_transaction

        first = self.fixture.photo("Various/Owner/gallery/facebook_1_101.jpg", b"owner one")
        self.fixture.photo("Various/Owner/gallery/facebook_1_112.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "trusted-fixture", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )
        moves = report["moves"]
        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in moves if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, updated, removed = normal_products.stage(
            self.fixture.root, stage, moves, prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        owner = next(person for person in updated["people"].values() if person["folder"] == "Prospects/Owner")
        self.assertEqual(owner["namedIntake"]["sourceFolder"], "Various/Owner")
        archive = report["duplicateArchives"]["Prospects/Owner/gallery/owner_image_101.jpg"]
        self.assertEqual((stage / archive["destination"]).read_bytes(), b"owner one")
        destination = next(row["destination"] for row in moves if row["source"] == first.relative_to(self.fixture.root).as_posix())
        self.assertEqual((stage / destination).read_bytes(), b"owner one")
        self.assertEqual(first.read_bytes(), b"owner one")

        journal = run / "publication-journal.json"
        sources = {move["source"] for move in moves} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="trusted-fixture",
            expected_sources={**report["sourceHashes"], **removed},
        )
        normal_transaction.verify(self.fixture.root, journal)
        self.assertEqual((self.fixture.root / destination).read_bytes(), b"owner one")
        self.assertEqual((self.fixture.root / archive["destination"]).read_bytes(), b"owner one")
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(first.read_bytes(), b"owner one")
        self.assertEqual((self.fixture.root / archive["source"]).read_bytes(), b"owner one")
        from tools.art import library_backup

        create_backup = library_backup.create_backup
        with mock.patch.object(
            library_backup, "create_backup",
            side_effect=lambda *args, **kwargs: create_backup(*args, stamp="trusted-interrupted", **kwargs),
        ):
            with self.assertRaisesRegex(OSError, r"rolled-back.*fixture interruption"):
                normal_transaction.publish(
                    self.fixture.root, stage, sorted(sources), journal=run / "interrupted-journal.json",
                    bindings=report["bindings"], profile="fast", run_id="trusted-interrupted",
                    expected_sources={**report["sourceHashes"], **removed},
                    finalizer=lambda: (_ for _ in ()).throw(RuntimeError("fixture interruption")),
                )
        self.assertEqual(first.read_bytes(), b"owner one")
        self.assertEqual((self.fixture.root / archive["source"]).read_bytes(), b"owner one")
        self.assertFalse((self.fixture.root / archive["destination"]).exists())

    def test_complete_reclaim_is_bound_staged_and_recovered(self):
        from tools.art.likeness_library import normal_admission, normal_products, normal_transaction

        old_id = "person_" + "a" * 32
        old_gallery = self.fixture.photo("Prospects/Former/gallery/former_image_301.jpg", b"old one")
        old_review = self.fixture.photo("Prospects/Former/review/former_image_302.jpg", b"old two")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"old one")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"old two")
        self.vectors.update({"old one": [1., 0., 0.], "old two": [.8, .6, 0.]})
        self._add_trusted_fixture_member([.9, np.sqrt(.19), 0.])
        catalog = self.fixture.empty_catalog()
        catalog["people"][old_id] = {
            "id": old_id, "folder": "Prospects/Former", "displayName": "Former",
            "folderHistory": [], "identityAnchors": [],
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "reclaim-fixture", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )
        self.assertEqual(report["trustedCompleteReclaims"]["held"], [])
        reclaimed = report["trustedCompleteReclaims"]["complete"]
        self.assertEqual([(row["sourceFolder"], row["destinationFolder"]) for row in reclaimed],
                         [("Prospects/Former", "Prospects/Trusted")])
        # The first-pass decision is final, so the plan stays publishable and the count re-plan applies.
        self.assertFalse(report["trustedSourceAssessmentPublicationBlocked"])
        self.assertEqual(report["formationReplan"][0]["Trusted"]["requiredCategory"], "Prospects")
        altered = copy.deepcopy(report)
        altered["trustedCompleteReclaims"]["complete"] = []
        with self.assertRaisesRegex(ValueError, "reclaim decisions differ from preview"):
            normal_rebase._plan(
                self.fixture.root, "fast", "reclaim-fixture", api=self.api, for_apply=True,
                reuse_plan=altered, fresh_source_release=True, trusted_named_intake=True,
            )
        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in report["moves"] if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"], trusted_complete_reclaims=reclaimed,
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        target = next(person for person in updated["people"].values() if person["folder"] == "Prospects/Trusted")
        self.assertEqual(updated["people"][old_id]["mergedInto"], target["id"])
        for photo_id in reclaimed[0]["photoIds"]:
            self.assertIn(old_id, updated["photos"][photo_id]["membership"]["sourcePersonIds"])
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="reclaim-fixture",
            expected_sources={**report["sourceHashes"], **removed},
            retire_folders=report["emptiedIdentityRetirement"]["folders"],
        )
        normal_transaction.verify(self.fixture.root, journal)
        normal_transaction.recover(self.fixture.root, journal, apply=True)
        self.assertEqual(old_gallery.read_bytes(), b"old one")
        self.assertEqual(old_review.read_bytes(), b"old two")
        self.assertNotIn("mergedInto", metadata.load_catalog(self.fixture.root / ".likeness-library.json")["people"][old_id])

    def test_rebase_refuses_retirement_based_only_on_same_id_different_bytes(self):
        old_id = "person_" + "a" * 32
        old = self.fixture.photo("Prospects/Former/gallery/former_image_301.jpg", b"old one")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})
        catalog = self.fixture.empty_catalog()
        catalog["people"][old_id] = {
            "id": old_id, "folder": "Prospects/Former", "displayName": "Former",
            "folderHistory": [], "identityAnchors": [],
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")

        with self.assertRaisesRegex(ValueError, "same-ID sources have different bytes"):
            self.plan(trusted_named_intake=True)
        self.assertEqual(old.read_bytes(), b"old one")

    def test_partial_reclaim_keeps_old_identity(self):
        from tools.art.likeness_library import normal_admission, normal_products, normal_transaction

        old_id = "person_" + "b" * 32
        self.fixture.photo("Prospects/Former/gallery/former_image_301.jpg", b"trusted one")
        remaining = self.fixture.photo("Prospects/Former/gallery/former_image_303.jpg", b"remaining")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_301.jpg", b"trusted one")
        self.fixture.photo("Various/Trusted/gallery/facebook_1_302.jpg", b"trusted two")
        self.vectors.update({
            "trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.], "remaining": [0., 0., 1.],
        })
        catalog = self.fixture.empty_catalog()
        catalog["people"][old_id] = {
            "id": old_id, "folder": "Prospects/Former", "displayName": "Former",
            "folderHistory": [], "identityAnchors": [],
            "namedIntake": {"recordedAt": "2026-11-24T12:00:00+00:00", "sourceFolder": "Various/Former"},
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        report, photos, _space, catalog, cfg, policy, _cache, prepared, run, _rows = normal_rebase._plan(
            self.fixture.root, "fast", "partial-fixture", api=self.api,
            fresh_source_release=True, trusted_named_intake=True,
        )
        self.assertNotIn("Prospects/Former", {
            row["sourceFolder"] for row in report["trustedCompleteReclaims"]["complete"]
        })
        self.assertNotIn("Prospects/Former", {
            row["source"] for row in report["emptiedIdentityRetirement"]["folders"]
        })
        bindings = report.get("releasedPhotoBindings")
        stage_catalog = (
            normal_admission.retire_released_catalog(catalog, bindings, {
                move["photoId"]: pathlib.PurePosixPath(move["destination"]).name
                for move in report["moves"] if move["photoId"] in {row["photoId"] for row in bindings}
            })["catalog"] if bindings is not None else catalog
        )
        stage = run / "publication"
        _published, _updated, removed = normal_products.stage(
            self.fixture.root, stage, report["moves"], prepared, profile="fast", photos=photos, cfg=cfg,
            catalog=stage_catalog, policy=policy, archives=report["duplicateArchives"],
            trusted_named_bindings=report["trustedNamedBindings"],
            trusted_complete_reclaims=report["trustedCompleteReclaims"]["complete"],
            **({"released_source_catalog": catalog} if bindings is not None else {}),
        )
        journal = run / "publication-journal.json"
        sources = {move["source"] for move in report["moves"]} | set(removed) | set(report["duplicateArchives"])
        normal_transaction.publish(
            self.fixture.root, stage, sorted(sources), journal=journal,
            bindings=report["bindings"], profile="fast", run_id="partial-fixture",
            expected_sources={**report["sourceHashes"], **removed},
            retire_folders=report["emptiedIdentityRetirement"]["folders"],
        )
        normal_transaction.verify(self.fixture.root, journal)
        self.assertEqual(remaining.read_bytes(), b"remaining")
        old = metadata.load_catalog(self.fixture.root / ".likeness-library.json")["people"][old_id]
        self.assertEqual(old["displayName"], "Former")
        self.assertNotIn("mergedInto", old)

    def test_pre_retirement_selection_archives_identical_copies_and_bound_apply(self):
        report = self.plan()
        assessment = report["freshSourceAssessment"]["assessment"]
        # Item (a): owner_image_101/104 are byte-identical; one is archived before selection.
        self.assertEqual(len(assessment), 6)
        archived = set(report["duplicateArchives"])
        self.assertEqual(len(archived), 1)
        self.assertTrue(archived <= {path.relative_to(self.fixture.root).as_posix() for path in (self.paths[0], self.paths[3])})
        archived_id = next(iter(report["duplicateArchives"].values()))["photoId"]
        self.assertNotIn(archived_id, {row["photoId"] for row in assessment})
        outlier = metadata.photo_id_from_name(self.paths[2].name)
        self.assertIn(outlier, {row["photoId"] for row in report["releasedPhotoBindings"]})
        selected = next(row for row in assessment if row["photoId"] == outlier)
        self.assertEqual(selected["band"], "red")
        self.assertNotIn(outlier, {
            pid for ids in report["referenceSnapshots"]["1"]["photoIds"].values() for pid in ids
        })
        self.assertFalse([row for row in assessment if row["sourceStatus"] == "same-content-nonvoting"])
        self.assertNotIn("reconsideredNonVotingEvidence", report)
        self.assertNotIn(archived_id, {row["photoId"] for row in report["moves"]})
        self.assertEqual(self.permissions.call_args.kwargs["released_bindings"], report["releasedPhotoBindings"])
        phase = next(row for row in report["phaseLog"] if row["phase"] == "fresh-source-release-selection")
        self.assertGreaterEqual(phase["durationSeconds"], 0)
        self.assertEqual((report["freshGalleryCount"], report["freshNonVotingCount"]), (6, 0))
        phases = [item["phase"] for item in report["phaseLog"]]
        self.assertLess(phases.index("fresh-source-measurement"), phases.index("fresh-source-release-selection"))
        self.assertLess(phases.index("fresh-source-release-selection"), phases.index("fresh-post-release-frozen-cores"))
        replay = self.plan(for_apply=True, reuse_plan=report)
        self.assertEqual(replay["freshSourceAssessment"], report["freshSourceAssessment"])
        self.assertEqual(replay["releasedPlanFingerprint"], report["releasedPlanFingerprint"])
        changed = copy.deepcopy(report)
        changed["freshSourceAssessment"]["assessment"][0]["score"] = -1.
        with self.assertRaisesRegex(ValueError, "assessment differs"):
            self.plan(for_apply=True, reuse_plan=changed)
        changed = copy.deepcopy(report)
        changed["freshMeasurementProof"]["modelId"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "measurement proof differs"):
            self.plan(for_apply=True, reuse_plan=changed)
        with self.assertRaisesRegex(ValueError, "requires its bound preview"):
            self.plan(for_apply=True)

    def test_quality_ineligible_release_is_held_unassigned_not_kept_or_scored(self):
        real_infer = self.infer

        def multi_face(*args, **kwargs):
            checksum, data = real_infer(*args, **kwargs)
            if pathlib.Path(args[3]).read_bytes() == b"outlier":
                data = {**data, "faces": 2, "f2": .9}
            return checksum, data

        with mock.patch.object(normal_rebase, "_infer", side_effect=multi_face):
            report = self.plan()
        outlier = metadata.photo_id_from_name(self.paths[2].name)
        selected = next(row for row in report["freshSourceAssessment"]["assessment"] if row["photoId"] == outlier)
        self.assertIsNone(selected["score"])
        self.assertTrue(selected["selected"])
        decision = next(row["decision"] for row in report["releasedDecisionEvidence"] if row["photoId"] == outlier)
        self.assertEqual(decision["reviewDestination"], "Various/review")
        self.assertFalse(decision["preserveStaged"])
        self.assertIsNone(decision["unresolvedReleaseReview"]["score"])
        self.assertIn("single-face quality gate", decision["reason"])

    def test_match_only_release_without_existing_match_goes_to_review(self):
        self.vectors["outlier"] = [0., 0., 1.]
        real_infer = self.infer

        def dominant(*args, **kwargs):
            checksum, data = real_infer(*args, **kwargs)
            if pathlib.Path(args[3]).read_bytes() == b"outlier":
                data = {**data, "faces": 2, "f2": .2, "box": [.3, .3, .3, .3], "px": 1000}
            return checksum, data

        with mock.patch.object(normal_rebase, "_infer", side_effect=dominant), \
                mock.patch.object(normal_rebase.face_quality, "derivative_framing", return_value=None):
            report = self.plan()
        outlier = metadata.photo_id_from_name(self.paths[2].name)
        decision = next(row["decision"] for row in report["releasedDecisionEvidence"] if row["photoId"] == outlier)
        self.assertFalse(decision.get("preserveStaged", False))
        self.assertIsNone(decision.get("destination"))
        self.assertTrue(decision["reviewDestination"].endswith("/review"))
        self.assertFalse(decision.get("referenceEligible", False))
        self.assertIn("match-only dominant-face", decision["reason"])
        # External release-lineage replay was retired (C16 I3): _plan no longer accepts bindings.
        with self.assertRaisesRegex(TypeError, "released_bindings"):
            self.plan(released_bindings=[{"photoId": "x"}])
        with mock.patch.object(normal_rebase, "is_sandbox_working_path", return_value=False):
            with self.assertRaisesRegex(ValueError, "requires Sandbox"):
                self.plan()

    def test_identical_copy_is_archived_before_selection_and_never_votes(self):
        self.paths[6].unlink()
        report = self.plan()
        self.assertFalse([row for row in report["freshSourceAssessment"]["assessment"]
                          if row["sourceStatus"] == "same-content-nonvoting"])
        archive = next(iter(report["duplicateArchives"].values()))
        self.assertEqual(len(report["duplicateArchives"]), 1)
        self.assertNotIn("releasedNonVotingEvidence", report)
        self.assertNotIn(archive["photoId"], {row["photoId"] for row in report["releasedPhotoBindings"]})
        self.assertNotIn(archive["photoId"], {
            pid for snapshot in report["referenceSnapshots"].values()
            for ids in snapshot["photoIds"].values() for pid in ids
        })
        self.assertEqual(archive["selectedPhotoId"], next(
            row["photoId"] for row in report["sourceRows"] if row["source"] == archive["selectedSource"]
        ))

    def test_stale_catalogue_and_model_provenance_refuse(self):
        catalog = self.fixture.empty_catalog()
        photo_id = metadata.photo_id_from_name(self.paths[2].name)
        catalog["photos"][photo_id] = {"contentSha256": "0" * 64, "protected": False}
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        with self.assertRaisesRegex(ValueError, "ambiguous, stale or unbindable"):
            self.plan()
        metadata.save_catalog(self.fixture.empty_catalog(), self.fixture.root / ".likeness-library.json")

        def stale_model(*args, **kwargs):
            digest, data = self.infer(*args, **kwargs)
            data["alignmentEvidence"]["sourceSha256"] = "0" * 64
            return digest, data

        with mock.patch.object(normal_rebase, "_infer", side_effect=stale_model):
            with self.assertRaisesRegex(ValueError, "current source/model provenance"):
                self.plan()

    def test_cli_refuses_retired_release_lineage_options_and_non_sandbox(self):
        # The external release-lineage replay options were retired (C16 I3); argparse rejects them.
        lineage = ["--release-receipt", "receipt", "--release-audit", "audit",
                   "--release-review", "review", "--release-run", "run"]
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            with self.assertRaises(SystemExit):
                normal_rebase.main(["--root", str(self.fixture.root), "--fresh-source-release", *lineage])
            self.assertIn("unrecognized arguments: --release-receipt", errors.getvalue())
            with mock.patch.object(normal_rebase, "is_sandbox_working_path", return_value=False):
                with self.assertRaises(SystemExit):
                    normal_rebase.main(["--root", str(self.fixture.root), "--fresh-source-release"])

    def test_preparation_reuse_requests_nonvoting_gallery_before_selection(self):
        archived = set(self.plan()["duplicateArchives"])
        with mock.patch.object(
            normal_rebase.normal_products, "reuse_prepared", side_effect=ValueError("captured reuse"),
        ) as reuse:
            with self.assertRaisesRegex(ValueError, "captured reuse"):
                normal_rebase._plan(
                    self.fixture.root, "lean", "fresh-fixture", api=self.api,
                    fresh_source_release=True, reuse_preparation="sealed-output",
                    reuse_preparation_sha256="a" * 64,
                )
        # Archived identical copies are not prepared; every other Gallery source is.
        self.assertEqual(
            set(reuse.call_args.args[2]),
            {path for path in self.paths if path.relative_to(self.fixture.root).as_posix() not in archived},
        )
        self.assertTrue(reuse.call_args.kwargs["allow_subset"])
        self.assertTrue(reuse.call_args.kwargs["allow_subset"])

    def cast_seed_plan(self, *, top=3, below=.60, enabled=True, low_score=.4, **kwargs):
        """Sisters/Seed: three identical-direction seeds and one yellow (0.40) member."""
        from tools.art.likeness_library.policy import load_policy

        f = self.fixture
        names = {}
        for index, payload in enumerate((b"seed one", b"seed two", b"seed three", b"seed low"), 301):
            names[payload] = f.photo(f"Sisters/Seed/gallery/seed_image_{index}.jpg", payload)
        self.api.cw.photo_folders(None, None).append(("Sisters", "Seed", f.root / "Sisters" / "Seed"))
        self.vectors.update({
            "seed one": [0., 0., 1.], "seed two": [0., .1, np.sqrt(.99)],
            "seed three": [0., -.1, np.sqrt(.99)],
            "seed low": [0., -np.sqrt(1 - low_score * low_score), low_score],
        })
        policy = load_policy()
        policy["castAdmission"].update(seedEnabled=enabled, seedTopCount=top, seedReleaseBelow=below)
        path = f.root.parent / "seed-policy.json"
        path.write_text(json.dumps(policy), encoding="utf-8")
        return names, self.plan(policy_path=path, **kwargs)

    def test_fresh_cast_core_release_also_applies_with_trusted_named_inputs(self):
        self.fixture.photo("Various/Owner/gallery/facebook_1_401.jpg", b"trusted one")
        self.fixture.photo("Various/Owner/gallery/facebook_1_402.jpg", b"trusted two")
        self.vectors.update({"trusted one": [1., 0., 0.], "trusted two": [.8, .6, 0.]})

        names, report = self.cast_seed_plan(enabled=False, low_score=.32, trusted_named_intake=True)

        low = metadata.photo_id_from_name(names[b"seed low"].name)
        row = next(item for item in report["freshSourceAssessment"]["assessment"] if item["photoId"] == low)
        self.assertIn("below-cast-core-minimum", row["selectionReasons"])
        self.assertIn(low, {item["photoId"] for item in report["releasedPhotoBindings"]})
        decision = next(item["decision"] for item in report["releasedDecisionEvidence"] if item["photoId"] == low)
        self.assertNotEqual(decision.get("destination"), "Sisters/Seed")
        self.assertNotEqual(decision.get("reviewDestination"), "Sisters/Seed/review")
        self.plan(for_apply=True, reuse_plan=report, trusted_named_intake=True,
                  policy_path=self.fixture.root.parent / "seed-policy.json")

    def test_trusted_cast_core_retains_supplied_and_releases_unsupported_old_member(self):
        self.fixture.photo("Various/Seed/gallery/facebook_1_401.jpg", b"trusted one")
        self.fixture.photo("Various/Seed/gallery/facebook_1_402.jpg", b"trusted two")
        catalog = self.fixture.empty_catalog()
        person_id = "person_" + "e" * 32
        catalog["people"][person_id] = {
            "id": person_id, "folder": "Sisters/Seed", "displayName": "Seed",
            "folderHistory": [], "identityAnchors": [],
            "names": {"originalName": "Seed", "currentName": "Seed", "originalSource": "recorded-history"},
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        self.vectors.update({
            "trusted one": [0., 0., 1.], "trusted two": [0., .1, np.sqrt(.99)],
        })

        names, report = self.cast_seed_plan(enabled=False, low_score=.32, trusted_named_intake=True)

        low = metadata.photo_id_from_name(names[b"seed low"].name)
        row = next(item for item in report["freshSourceAssessment"]["assessment"] if item["photoId"] == low)
        self.assertIn("below-cast-core-minimum", row["selectionReasons"])
        self.assertIn(low, {item["photoId"] for item in report["releasedPhotoBindings"]})
        supplied = [row for row in report["freshSourceAssessment"]["assessment"] if row.get("trustedSource")]
        self.assertEqual(len(supplied), 2)
        self.assertTrue(all(not row["selectionReasons"] for row in supplied))
        decision = next(item["decision"] for item in report["releasedDecisionEvidence"] if item["photoId"] == low)
        self.assertNotEqual(decision.get("destination"), "Sisters/Seed")
        self.assertNotEqual(decision.get("reviewDestination"), "Sisters/Seed/review")

    def test_fresh_cast_core_release_routes_outside_old_slot_and_binds_replay(self):
        names, report = self.cast_seed_plan(enabled=False, low_score=.32)
        low = metadata.photo_id_from_name(names[b"seed low"].name)
        row = next(item for item in report["freshSourceAssessment"]["assessment"] if item["photoId"] == low)
        self.assertIn("below-cast-core-minimum", row["selectionReasons"])
        self.assertIn(low, {item["photoId"] for item in report["releasedPhotoBindings"]})
        decision = next(item["decision"] for item in report["releasedDecisionEvidence"] if item["photoId"] == low)
        self.assertNotEqual(decision.get("destination"), "Sisters/Seed")
        self.assertNotEqual(decision.get("reviewDestination"), "Sisters/Seed/review")
        replay = self.plan(
            for_apply=True, reuse_plan=report,
            policy_path=self.fixture.root.parent / "seed-policy.json",
        )
        self.assertEqual(replay["releasedPlanFingerprint"], report["releasedPlanFingerprint"])

    def test_cast_seed_releases_outside_seed_and_binds_outcomes(self):
        names, report = self.cast_seed_plan()
        low = metadata.photo_id_from_name(names[b"seed low"].name)
        seeds = {metadata.photo_id_from_name(names[key].name) for key in (b"seed one", b"seed two", b"seed three")}
        assessment = {row["photoId"]: row for row in report["freshSourceAssessment"]["assessment"]}
        self.assertEqual(assessment[low]["band"], "yellow")
        self.assertEqual(assessment[low]["selectionReasons"], ["cast-seed-release"])
        self.assertIn(low, {row["photoId"] for row in report["releasedPhotoBindings"]})
        # Released before the post-release cores formed: it never votes for the seed.
        self.assertNotIn(low, {
            pid for snapshot in report["referenceSnapshots"].values()
            for ids in snapshot["photoIds"].values() for pid in ids
        })
        self.assertTrue(seeds <= set(report["referenceSnapshots"]["1"]["photoIds"]["Sisters/Seed"]))
        # Non-cast identities are unaffected by the cast seed.
        self.assertTrue(all(row["castSeed"] is None for row in assessment.values()
                            if not row["owner"].startswith("Sisters/")))
        seed = report["freshCastSeed"]
        self.assertEqual((seed["topCount"], seed["releaseBelow"]), (3, .60))
        identity = next(item for item in seed["identities"] if item["identity"] == "Sisters/Seed")
        self.assertEqual((identity["seedSize"], identity["releasedCount"], identity["seedReleaseCount"]), (3, 1, 1))
        released = identity["released"][0]
        self.assertEqual(released["photoId"], low)
        self.assertAlmostEqual(released["beforeScore"], .4, places=2)
        self.assertEqual(released["outcome"], "own-review")
        self.assertTrue(released["finalPath"].startswith("Sisters/Seed/review/"))
        self.assertAlmostEqual(released["afterScore"], .4, places=2)
        self.assertEqual(seed["workflowReplacementProposals"], [])
        self.assertEqual((report["freshCastSeedReleaseCount"], report["freshCastSeedKeptCount"],
                          report["freshCastSeedReturnedCount"]), (1, 3, 0))
        replay = self.plan(for_apply=True, reuse_plan=report,
                           policy_path=self.fixture.root.parent / "seed-policy.json")
        self.assertEqual(replay["freshCastSeed"], report["freshCastSeed"])
        changed = copy.deepcopy(report)
        changed["freshCastSeed"]["identities"][0]["released"][0]["outcome"] = "returned-gallery"
        with self.assertRaisesRegex(ValueError, "cast seed outcomes differ"):
            self.plan(for_apply=True, reuse_plan=changed,
                      policy_path=self.fixture.root.parent / "seed-policy.json")

    def test_cast_seed_top_count_keeps_low_member_when_large_enough(self):
        names, report = self.cast_seed_plan(top=4)
        low = metadata.photo_id_from_name(names[b"seed low"].name)
        self.assertNotIn(low, {row["photoId"] for row in report["releasedPhotoBindings"]})
        row = next(row for row in report["freshSourceAssessment"]["assessment"] if row["photoId"] == low)
        self.assertEqual(row["castSeed"], {"rank": 4, "seedMember": True, "basis": "top-count",
                                           "exemptedSelectionReasons": []})

    def test_released_workflow_photo_that_does_not_return_gets_replacement_proposal(self):
        low_name = "seed_image_304.jpg"
        self.api.configuration = lambda: {"photos": {"hero": low_name}}
        names, report = self.cast_seed_plan()
        low = metadata.photo_id_from_name(low_name)
        decision = next(row for row in report["releasedDecisionEvidence"] if row["photoId"] == low)
        # IU7: selection is no longer a protection guard; only the proposal records it.
        self.assertFalse(decision["workflowSelected"])
        proposals = report["freshCastSeed"]["workflowReplacementProposals"]
        self.assertEqual(len(proposals), 1)
        proposal = proposals[0]
        self.assertEqual((proposal["identity"], proposal["photoId"], proposal["outcome"]),
                         ("Sisters/Seed", low, "own-review"))
        seeds = {metadata.photo_id_from_name(names[key].name): key for key in (b"seed one", b"seed two", b"seed three")}
        scores = {row["photoId"]: row["score"] for row in report["freshSourceAssessment"]["assessment"]}
        best = max(seeds, key=lambda pid: (scores[pid], pid))
        self.assertEqual(proposal["replacement"]["photoId"], best)
        self.assertEqual(proposal["replacement"]["ownScore"], scores[best])
        self.assertEqual(report["freshCastWorkflowReplacementCount"], 1)
        self.assertFalse(report["freshCastSeed"]["configurationChanged"])

    def test_sandbox_rebase_binds_replacement_and_rejects_changed_selection_store(self):
        self.api.configuration = lambda: {
            "photos": {"Seed": "seed_image_304.jpg"},
            "paths": {"sandboxWorkingRoot": str(self.fixture.root)},
        }
        with mock.patch.object(normal_rebase.sandbox, "is_sandbox_working_path", return_value=True):
            _names, report = self.cast_seed_plan()
            self.assertEqual(len(report["localWorkflowReplacementBindings"]), 1)
            binding = report["localWorkflowReplacementBindings"][0]
            self.assertEqual(binding["hero"], "Seed")
            self.assertIsNone(report["localWorkflowSelectionSHA256"])
            replay = self.plan(
                for_apply=True, reuse_plan=report,
                policy_path=self.fixture.root.parent / "seed-policy.json",
            )
            self.assertEqual(replay["localWorkflowReplacementBindings"], report["localWorkflowReplacementBindings"])
            changed = copy.deepcopy(report)
            changed["localWorkflowSelectionSHA256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "selections changed since preview"):
                self.plan(for_apply=True, reuse_plan=changed,
                          policy_path=self.fixture.root.parent / "seed-policy.json")

    def settle_plan(self, **kwargs):
        """Owner gains three admitted arrivals; its yellow edge member then drops to orange."""
        f = self.fixture
        self.api.cw.photo_folders(None, None).append(("Various", "Various", f.root / "Various"))
        names = {b"owner edge": f.photo("Prospects/Owner/gallery/owner_image_106.jpg", b"owner edge")}
        for index, payload in enumerate((b"arrival one", b"arrival two", b"arrival three"), 401):
            names[payload] = f.photo(f"Various/gallery/various_image_{index}.jpg", payload)
        self.vectors.update({
            "owner edge": [.4, 0., np.sqrt(.84)], "arrival one": [.6, .8, 0.],
            "arrival two": [.5, np.sqrt(.75), 0.], "arrival three": [.4, np.sqrt(.84), 0.],
        })
        return names, self.plan(**kwargs)

    def test_settle_retains_member_that_drops_to_orange_after_admission(self):
        names, report = self.settle_plan()
        edge = metadata.photo_id_from_name(names[b"owner edge"].name)
        initial = next(row for row in report["freshSourceAssessment"]["assessment"] if row["photoId"] == edge)
        self.assertEqual(initial["band"], "yellow")
        self.assertFalse(initial["selected"])
        arrivals = {metadata.photo_id_from_name(names[key].name)
                    for key in (b"arrival one", b"arrival two", b"arrival three")}
        admitted = {row["photoId"] for row in report["assignments"] if row["destination"] == "Prospects/Owner"}
        self.assertTrue(arrivals <= admitted)
        settle = report["settle"]
        self.assertNotIn(edge, {item["photoId"] for item in settle["passes"][0]["released"]})
        self.assertNotIn("settleReleasedBindings", report)
        self.assertFalse([row for row in report["moves"] if row["photoId"] == edge])
        decision = next(row for row in report["assignments"] + report["held"] if row["photoId"] == edge)
        self.assertTrue(decision["preserveStaged"])
        self.assertEqual(decision["sourceFolder"], "Prospects/Owner")
        pending = {row["photoId"]: row for row in settle["didNotSettle"]}
        self.assertEqual(pending[edge]["band"], "orange")
        self.assertEqual(pending[edge]["reason"], "core reference member; audit flag only")
        phases = [row["phase"] for row in report["phaseLog"]]
        self.assertEqual(phases.index("final-audit"), phases.index("bounded-two-round-admission") + 1)
        record = next(row for row in report["phaseLog"] if row["phase"] == "final-audit")
        self.assertGreaterEqual(record["durationSeconds"], 0)
        self.assertEqual(record["releasedCount"], settle["passes"][0]["releasedCount"])
        self.assertEqual(record["movedCount"], settle["passes"][0]["movedCount"])
        self.assertLessEqual(report["settlePassCount"], 3)
        admission = next(row for row in report["phaseLog"] if row["phase"] == "bounded-two-round-admission")
        self.assertEqual(
            [step["step"] for step in admission["steps"]],
            ["selected recovery", "two-round admission", "non-voting duplicates and held reconsideration",
             "settle", "post-settle core check", "trusted red and recovery checks",
             "unformed sources and release bindings"],
        )
        self.assertTrue(all(step["durationSeconds"] >= 0 for step in admission["steps"]))
        # Every source row stays bound, and no photo has more than one planned move.
        self.assertEqual(len(report["sourceHashes"]), len(report["sourceRows"]))
        moved = [row["photoId"] for row in report["moves"]]
        self.assertEqual(len(moved), len(set(moved)))
        replay = self.plan(for_apply=True, reuse_plan=report)
        self.assertEqual(replay["settle"], report["settle"])
        self.assertEqual(replay["settleFingerprint"], report["settleFingerprint"])
        self.assertEqual(replay["moves"], report["moves"])
        changed = copy.deepcopy(report)
        changed["settleFingerprint"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "settle pass decisions differ from preview"):
            self.plan(for_apply=True, reuse_plan=changed)
        # A different final-audit switch at apply cannot reuse the preview's settled plan.
        from tools.art.likeness_library.policy import load_policy

        policy = load_policy()
        policy["identityActions"]["finalAuditEnabled"] = False
        path = self.fixture.root.parent / "apply-no-settle-policy.json"
        path.write_text(json.dumps(policy), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differ from preview"):
            self.plan(for_apply=True, reuse_plan=report, policy_path=path)

    def test_settle_retains_orange_identity_anchor(self):
        names, _ = self.settle_plan()
        edge = metadata.photo_id_from_name(names[b"owner edge"].name)
        catalog = self.fixture.empty_catalog()
        person_id = "person_" + "b" * 32
        catalog["people"][person_id] = {
            "id": person_id, "displayName": "Owner", "folder": "Prospects/Owner",
            "folderHistory": [], "identityAnchors": [edge],
        }
        catalog["photos"][edge] = {"contentSha256": metadata.content_sha256(names[b"owner edge"]), "protected": False}
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        report = self.plan()
        self.assertNotIn("settleReleasedBindings", report)
        self.assertNotIn({"photoId": edge, "personId": person_id},
                         report["releasedSourceRetirement"]["retiredAnchors"])
        self.assertFalse([row for row in report["moves"] if row["photoId"] == edge])

    def test_settle_retains_previously_trusted_orange_voter(self):
        names, _baseline = self.settle_plan()
        edge = metadata.photo_id_from_name(names[b"owner edge"].name)
        catalog = self.fixture.empty_catalog()
        person_id, version = "person_" + "b" * 32, "a" * 64
        catalog["people"][person_id] = {
            "id": person_id, "displayName": "Owner", "folder": "Prospects/Owner",
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        sha = metadata.content_sha256(names[b"owner edge"])
        catalog["photos"][edge] = {
            "contentSha256": sha, "protected": False,
            "membership": {
                "personId": person_id, "groupId": None, "status": "supported", "coreUse": True,
                "reason": "previously trusted", "referenceVersion": version,
                "assignmentDisposition": "supported",
                "assignmentEvidence": {"trustedSourceVote": {
                    "sourceSha256": sha, "measurementSha256": sha, "referenceVersion": version,
                }},
            },
        }
        catalog_path = self.fixture.root / ".likeness-library.json"
        metadata.save_catalog(catalog, catalog_path)
        before = catalog_path.read_bytes()
        report = self.plan()
        self.assertNotIn("settleReleasedBindings", report)
        self.assertFalse([row for row in report["moves"] if row["photoId"] == edge])
        self.assertEqual(catalog_path.read_bytes(), before)
        self.assertEqual(names[b"owner edge"].read_bytes(), b"owner edge")

    def test_original_member_slipping_to_orange_is_only_reported_in_normal_rebase(self):
        names, _report = self.settle_plan()
        report = normal_rebase._plan(self.fixture.root, "fast", "normal-fixture", api=self.api)[0]
        edge = metadata.photo_id_from_name(names[b"owner edge"].name)
        self.assertNotIn("freshSourceRelease", report)
        unsettled = {row["photoId"]: row for row in report["settle"]["didNotSettle"]}
        self.assertEqual(unsettled[edge]["band"], "orange")
        self.assertEqual(unsettled[edge]["identity"], "Prospects/Owner")
        self.assertEqual(unsettled[edge]["reason"], "core reference member; audit flag only")
        self.assertNotIn(edge, {item["photoId"] for item in report["settle"]["passes"][0]["released"]})
        self.assertNotIn("settleReleasedBindings", report)
        self.assertNotIn("releasedPhotoBindings", report)
        self.assertFalse([row for row in report["moves"]
                          if row["photoId"] == edge and row["source"] != row["destination"]])

    def test_final_audit_can_be_disabled_by_policy(self):
        from tools.art.likeness_library.policy import load_policy

        policy = load_policy()
        policy["identityActions"]["finalAuditEnabled"] = False
        path = self.fixture.root.parent / "no-settle-policy.json"
        path.write_text(json.dumps(policy), encoding="utf-8")
        names, report = self.settle_plan(policy_path=path)
        self.assertNotIn("settle", report)
        self.assertNotIn("final-audit", [row["phase"] for row in report["phaseLog"]])
        edge = metadata.photo_id_from_name(names[b"owner edge"].name)
        self.assertNotIn(edge, {row["photoId"] for row in report["moves"] if not row.get("preparationOnly")})

    def test_selected_anchor_retires_before_post_selection_core_freeze(self):
        catalog = self.fixture.empty_catalog()
        photo_id = metadata.photo_id_from_name(self.paths[2].name)
        person_id = "person_" + "a" * 32
        catalog["people"][person_id] = {
            "id": person_id, "displayName": "Owner", "folder": "Prospects/Owner",
            "folderHistory": [], "identityAnchors": [photo_id],
        }
        catalog["photos"][photo_id] = {
            "contentSha256": metadata.content_sha256(self.paths[2]), "protected": False,
        }
        metadata.save_catalog(catalog, self.fixture.root / ".likeness-library.json")
        with mock.patch.object(
            normal_rebase.reconciliation, "frozen_identity_cores",
            wraps=normal_rebase.reconciliation.frozen_identity_cores,
        ) as freeze:
            report = self.plan()
        self.assertIn({"photoId": photo_id, "personId": person_id},
                      report["releasedSourceRetirement"]["retiredAnchors"])
        self.assertNotIn(photo_id, freeze.call_args.args[1]["people"][person_id]["identityAnchors"])
        selected = {row["photoId"] for row in report["releasedPhotoBindings"]}
        self.assertFalse(selected.intersection(
            metadata.photo_id_from_name(photo.name) for photo in freeze.call_args.args[0].photos
        ))


if __name__ == "__main__":
    unittest.main()
