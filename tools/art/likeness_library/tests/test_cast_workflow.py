"""Cast resets never acquire shared-workspace publication authority."""
import copy
import json
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import numpy as np

from tools.art import likeness
from tools.art.likeness_library import cast_workflow, clean_rebase, metadata, normal_transaction
from tools.art.likeness_library.policy import load_policy


class CastWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.name = "nyx_image_123456.jpg"
        self.photo_id = metadata.photo_id_from_name(self.name)
        self.photo = SimpleNamespace(name=self.name, key="Sisters/Nyx")
        self.relative = f"Sisters/Nyx/gallery/{self.name}"
        self.entries = [(self.relative, self.photo, "gallery", "a" * 64)]
        self.catalog = {
            "photos": {self.photo_id: {"protected": False}},
            "people": {"nyx": {"identityAnchors": [self.photo_id]}},
        }
        self.cfg = {"photos": {"Nyx": self.name}, "flows": {
            "portrait": {"photos": {"Nyx": self.name}},
        }}
        self.cores = {"Sisters/Nyx": {"photoScores": {self.name: .4}}}
        self.api = SimpleNamespace(cw=SimpleNamespace())

    def test_default_reset_suppresses_anchor_and_automatic_protection_not_manual(self):
        for protection, expected in (
            ({"protected": False}, True),
            ({"protected": True, "protectionProvenance": {"recipeVersion": "independent-gallery-loo-v1"}}, True),
            ({"protected": True}, False),
            ({"protected": True, "automaticProtectionOverride": "enabled"}, False),
        ):
            with self.subTest(protection=protection):
                self.catalog["photos"][self.photo_id] = protection
                before = copy.deepcopy((self.catalog, self.cfg))
                local, ids, receipt = cast_workflow.reset_plan(
                    self.cfg, self.catalog, self.entries, self.cores, self.api,
                )
                self.assertEqual(self.photo_id in ids, expected)
                self.assertEqual(self.photo_id not in local["people"]["nyx"]["identityAnchors"], expected)
                self.assertEqual(len(receipt["decisions"]), 2)
                self.assertFalse(receipt["sharedPublicationAuthorized"])
                self.assertEqual((self.catalog, self.cfg), before)

    def test_scoped_low_score_none_and_invalid_cutoff(self):
        for spec, expected in (
            ({"mode": "scoped", "slots": ["Nyx"]}, True),
            ({"mode": "scoped", "slots": ["Other"]}, False),
            ({"mode": "low-score", "maximumOwnCoreSimilarity": .4}, False),
            ({"mode": "low-score", "maximumOwnCoreSimilarity": .401}, True),
            ({"mode": "none"}, False),
        ):
            _, ids, _ = cast_workflow.reset_plan(
                self.cfg, self.catalog, self.entries, self.cores, self.api, spec,
            )
            self.assertEqual(self.photo_id in ids, expected)
        for invalid in (None, float("nan"), True, -2):
            with self.assertRaises(ValueError):
                cast_workflow.reset_plan(self.cfg, self.catalog, self.entries, self.cores, self.api, {
                    "mode": "low-score", "maximumOwnCoreSimilarity": invalid,
                })

    def test_local_replacement_plan_covers_base_and_flow_without_changing_shared_config(self):
        proposal = {
            "identity": "Sisters/Nyx", "photoId": self.photo_id,
            "replacement": {"photoId": "photo:image_123457",
                            "finalPath": "Sisters/Nyx/gallery/nyx_image_123457.jpg"},
        }
        before = copy.deepcopy(self.cfg)
        bindings = cast_workflow.local_replacement_plan(self.cfg, [proposal])
        self.assertEqual(self.cfg, before)
        self.assertEqual({row["flow"] for row in bindings}, {None, "portrait"})
        self.assertTrue(all(row["before"] == self.name for row in bindings))
        self.assertTrue(all(row["after"] == "nyx_image_123457_944x1104.png" for row in bindings))
        self.assertTrue(all(row["photoPath"] == proposal["replacement"]["finalPath"] for row in bindings))

    def test_local_replacement_plan_refuses_empty_or_wrong_owner(self):
        proposal = {"identity": "Sisters/Nyx", "photoId": self.photo_id, "replacement": None}
        with self.assertRaisesRegex(ValueError, "no eligible"):
            cast_workflow.local_replacement_plan(self.cfg, [proposal])
        proposal["replacement"] = {
            "photoId": "photo:image_123457", "finalPath": "Angels/Other/gallery/other_image_123457.jpg",
        }
        with self.assertRaisesRegex(ValueError, "Gallery"):
            cast_workflow.local_replacement_plan(self.cfg, [proposal])

    def test_local_replacement_plan_follows_renamed_same_photo(self):
        proposal = {
            "identity": "Sisters/Nyx", "photoId": self.photo_id,
            "currentPath": self.relative, "finalPath": "Sisters/Nyx/gallery/new_nyx_image_123456.jpg",
            "replacement": {"photoId": self.photo_id,
                            "finalPath": "Sisters/Nyx/gallery/new_nyx_image_123456.jpg"},
        }
        bindings = cast_workflow.local_replacement_plan(self.cfg, [proposal])
        self.assertEqual({row["after"] for row in bindings}, {"new_nyx_image_123456_944x1104.png"})

    def test_sandbox_local_selection_round_trip_and_stale_photo_refusal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary) / "Sovereign Territories Sandbox" / "Working"
            root.mkdir(parents=True)
            source = root / "Sisters" / "Nyx" / "gallery" / "nyx_image_123457.jpg"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"selected original")
            stage = root / "_reports" / "fixture-stage"
            stage.mkdir(parents=True)
            proposal = {
                "identity": "Sisters/Nyx", "photoId": self.photo_id,
                "replacement": {"photoId": "photo:image_123457",
                                "finalPath": source.relative_to(root).as_posix()},
            }
            bindings = cast_workflow.local_replacement_plan(self.cfg, [proposal])
            relative = cast_workflow.stage_local_selection(self.cfg, root, stage, bindings)
            target = root / pathlib.PurePosixPath(relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(stage / pathlib.PurePosixPath(relative), target)
            effective = cast_workflow.effective_local_selection(self.cfg, root)
            self.assertEqual(self.cfg["photos"]["Nyx"], self.name)
            self.assertEqual(effective["photos"]["Nyx"], "nyx_image_123457_944x1104.png")
            self.assertEqual(effective["flows"]["portrait"]["photos"]["Nyx"], effective["photos"]["Nyx"])
            changed_cfg = copy.deepcopy(self.cfg)
            changed_cfg["photos"]["Nyx"] = "nyx_image_999999.jpg"
            with self.assertRaisesRegex(ValueError, "configuration"):
                cast_workflow.effective_local_selection(changed_cfg, root)
            prepared = stage / source.relative_to(root)
            prepared.parent.mkdir(parents=True)
            prepared.write_bytes(b"prepared original")
            cast_workflow.stage_local_selection(self.cfg, root, stage, [])
            shutil.copyfile(prepared, source)
            shutil.copyfile(stage / pathlib.PurePosixPath(relative), target)
            self.assertEqual(cast_workflow.effective_local_selection(self.cfg, root)["photos"]["Nyx"],
                             "nyx_image_123457_944x1104.png")
            stored = json.loads(target.read_text(encoding="utf-8"))
            invalid = copy.deepcopy(stored)
            invalid["selections"][0]["flow"] = 4
            target.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "malformed"):
                cast_workflow.effective_local_selection(self.cfg, root)
            target.write_text(json.dumps(stored), encoding="utf-8")
            source.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "changed"):
                cast_workflow.effective_local_selection(self.cfg, root)

    def test_scoped_gallery_configuration_applies_only_matching_shared_selection(self):
        from tools.art.likeness_library import domains
        from tools.workflows import comfy_workflows

        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary) / "Sovereign Territories Sandbox" / "Working"
            source = root / "Sisters" / "Nyx" / "gallery" / "nyx_image_123457.jpg"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"selected original")
            stage = root / "_reports" / "fixture-stage"
            stage.mkdir(parents=True)
            bindings = cast_workflow.local_replacement_plan(self.cfg, [{
                "identity": "Sisters/Nyx", "photoId": self.photo_id,
                "replacement": {"photoId": "photo:image_123457",
                                "finalPath": source.relative_to(root).as_posix()},
            }])
            relative = cast_workflow.stage_local_selection(self.cfg, root, stage, bindings)
            target = root / pathlib.PurePosixPath(relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(stage / pathlib.PurePosixPath(relative), target)
            with mock.patch.object(comfy_workflows, "load_cfg", return_value=self.cfg), \
                    mock.patch.object(cast_workflow, "automatic_replacement_allowed", return_value=True), \
                    domains.activate("general", read_only=True):
                scoped = domains.configuration(self.cfg, comfy_workflows.PHOTO_ROOTS)
                effective = cast_workflow.effective_for_root(scoped, root)
                self.assertEqual(effective["photos"]["Nyx"], "nyx_image_123457_944x1104.png")
                self.assertEqual(effective["paths"]["photoRoots"], scoped["paths"]["photoRoots"])
                token = domains.CURRENT.set(None)
                try:
                    self.assertEqual(cast_workflow.effective_for_root(scoped, root), effective)
                finally:
                    domains.CURRENT.reset(token)
                staged_again = root / "_reports" / "scoped-stage"
                staged_again.mkdir()
                relative_again = cast_workflow.stage_local_selection(scoped, root, staged_again, [])
                receipt = json.loads((staged_again / pathlib.PurePosixPath(relative_again)).read_text(encoding="utf-8"))
                self.assertEqual(receipt["baseConfigSha256"], cast_workflow._selection_config_hash(self.cfg))
                changed = copy.deepcopy(scoped)
                changed["photos"]["Nyx"] = "nyx_image_999999.jpg"
                with self.assertRaisesRegex(ValueError, "configuration"):
                    cast_workflow.effective_for_root(changed, root)

    def test_local_store_rejects_non_sandbox_root_and_shared_selection(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "Sandbox Working"):
                cast_workflow.effective_local_selection(self.cfg, pathlib.Path(temporary))
        shared = copy.deepcopy(self.cfg)
        shared["photos"]["Other"] = self.name
        proposal = {
            "identity": "Sisters/Nyx", "photoId": self.photo_id,
            "replacement": {"photoId": "photo:image_123457",
                            "finalPath": "Sisters/Nyx/gallery/nyx_image_123457.jpg"},
        }
        with self.assertRaisesRegex(ValueError, "shared"):
            cast_workflow.local_replacement_plan(shared, [proposal])

    def test_automatic_replacement_excludes_universe_roots(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = pathlib.Path(temporary)
            main = base / "main" / "Sovereign Territories Sandbox" / "Working"
            universe = base / "universe" / "Sovereign Territories Sandbox" / "Working"
            cfg = {"paths": {"sandboxWorkingRoot": str(main)}}
            self.assertTrue(cast_workflow.automatic_replacement_allowed(cfg, main))
            self.assertFalse(cast_workflow.automatic_replacement_allowed(cfg, universe))
            self.assertIs(cast_workflow.effective_for_root(cfg, universe), cfg)
            self.assertIsNone(cast_workflow.local_selection_hash(cfg, universe))

    def test_sandbox_selection_is_published_and_recovered_with_normal_journal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary) / "Sovereign Territories Sandbox" / "Working"
            root.mkdir(parents=True)
            source = root / "Sisters" / "Nyx" / "gallery" / "nyx_image_123457.jpg"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"selected original")
            stage = root / "reports" / "run" / "publication"
            stage.mkdir(parents=True)
            proposal = {
                "identity": "Sisters/Nyx", "photoId": self.photo_id,
                "replacement": {"photoId": "photo:image_123457",
                                "finalPath": source.relative_to(root).as_posix()},
            }
            bindings = cast_workflow.local_replacement_plan(self.cfg, [proposal])
            relative = cast_workflow.stage_local_selection(self.cfg, root, stage, bindings)
            journal = root / "reports" / "run" / "publication-journal.json"
            observed = []
            normal_transaction.publish(
                root, stage, [], journal=journal, bindings={}, profile="fast", run_id="test",
                preserved_sources={source.relative_to(root).as_posix(): metadata.content_sha256(source)},
                finalizer=lambda: observed.append(cast_workflow.effective_local_selection(self.cfg, root)),
            )
            normal_transaction.verify(root, journal)
            self.assertEqual(observed[0]["photos"]["Nyx"], "nyx_image_123457_944x1104.png")
            self.assertTrue((root / pathlib.PurePosixPath(relative)).is_file())
            normal_transaction.recover(root, journal, apply=True)
            self.assertFalse((root / pathlib.PurePosixPath(relative)).exists())
            self.assertEqual(cast_workflow.effective_local_selection(self.cfg, root), self.cfg)

    def test_create_plan_excludes_old_selection_and_anchor_before_reference_matching(self):
        from tools.art.likeness_library.tests.test_clean_rebase import CleanRebaseTests

        fixture = CleanRebaseTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        folder = fixture.source / "Sisters" / "Nyx"
        names = [f"nyx_image_{123450 + index}.jpg" for index in range(4)]
        for index, name in enumerate(names):
            path = folder / "gallery" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(str(index).encode())
            fixture.layout["manifest_files"][path.relative_to(fixture.source).as_posix()] = (
                path.stat().st_size, metadata.content_sha256(path),
            )
        selected_id = metadata.photo_id_from_name(names[0])
        catalog = {
            "schemaVersion": 1, "photos": {selected_id: {
                "protected": False, "contentSha256": metadata.content_sha256(folder / "gallery" / names[0]),
            }}, "actions": [],
            "people": {"person_" + "a" * 32: {
                "id": "person_" + "a" * 32, "folder": "Sisters/Nyx", "displayName": "Nyx",
                "folderHistory": [], "protected": True, "identityAnchors": [selected_id],
            }},
        }
        fixture.working.mkdir(parents=True, exist_ok=True)
        metadata.save_catalog(catalog, fixture.working / ".likeness-library.json")
        cfg = {"photos": {"Nyx": names[0]}}
        api = SimpleNamespace(
            cw=SimpleNamespace(
                load_cfg=lambda: cfg, photo_key=likeness.cw.photo_key,
                photo_folders=lambda *_args: [
                    ("Sisters", "Nyx", folder), ("Potentials", "Fia", fixture.source_photo.parent.parent),
                ],
            ),
            originals=likeness.originals, nz=likeness.nz, chosen_keys=likeness.chosen_keys,
            invent_name=lambda *_args: "New Person",
        )
        calls = []

        def cores(space, current, **_kwargs):
            present = [metadata.photo_id_from_name(photo.name) for photo in space.by_key["Sisters/Nyx"]]
            calls.append(present)
            if len(calls) == 2:
                self.assertNotIn(selected_id, present)
                self.assertEqual(next(iter(current["people"].values()))["identityAnchors"], [])
            return {"Sisters/Nyx": {
                "vector": np.array([1., 0.]), "side": "Prospects", "category": "Sisters",
                "corePhotoIds": present, "photoScores": {name: .8 for name in names if metadata.photo_id_from_name(name) in present},
            }}, set(), []

        def matching(candidates, *_args, **_kwargs):
            self.assertIn(selected_id, {row["photoId"] for row in candidates})
            return {"assignments": [], "clusters": [],
                    "held": [{"photoId": row["photoId"], "reason": "review"} for row in candidates]}

        def audit(_photos, rows, *_args, **_kwargs):
            return {"reference": "frozen", "rows": [{
                "source": row["source"], "destination": row["destination"], "photoId": row["photoId"],
                "ownScore": None, "qualityEligible": True,
            } for row in rows]}

        with mock.patch.object(clean_rebase, "frozen_identity_cores", side_effect=cores), \
                mock.patch.object(clean_rebase, "plan_reconciliation", side_effect=matching), \
                mock.patch.object(clean_rebase, "_final_membership_outcomes", side_effect=audit):
            result = clean_rebase.create_plan(
                fixture.layout, fixture.run, load_policy(), api, cast_seeds="core",
                embedder=lambda _path: {"v": [1., 0.], "faces": 1, "px": 100},
            )
        selected = next(row for row in result["photos"] if row["photoId"] == selected_id)
        self.assertTrue(selected["releasedCast"])
        self.assertFalse(selected["castSeedAnchor"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["workflowSelection"]["decisions"][0]["state"], "hold")
        self.assertEqual(cfg, {"photos": {"Nyx": names[0]}})

    def test_selection_highest_eligible_score_stable_ties_no_singleton_self_score(self):
        _, _, receipt = cast_workflow.reset_plan(self.cfg, self.catalog, self.entries, self.cores, self.api)
        rows = []
        for photo_id, score, bucket in (("photo:image_100002", .6, "gallery"),
                                        ("photo:image_100001", .6, "gallery"),
                                        ("photo:image_100003", .99, "review"),
                                        ("photo:image_100004", None, "gallery")):
            rows.append({
                "source": photo_id, "photoId": photo_id, "ownScore": score,
                "destination": f"Sisters/Nyx/{bucket}/{photo_id[6:]}.jpg", "qualityEligible": True,
            })
        result = cast_workflow.finish_receipt(receipt, {"rows": rows}, [
            {"source": row["source"], "destination": row["destination"]} for row in rows
        ])
        self.assertEqual(result["decisions"][0]["newPhotoId"], "photo:image_100001")
        self.assertEqual(result["decisions"][0]["newOwnScore"], .6)
        held = cast_workflow.finish_receipt(receipt, {"rows": rows[2:]}, [])
        self.assertEqual(held["decisions"][0]["state"], "hold")

    def test_inventory_all_loadimages_handmade_and_input_bytes_without_mutation(self):
        with tempfile.TemporaryDirectory() as root:
            root = pathlib.Path(root)
            workspace_root = root / "workspace"
            workflow = workspace_root / "studio" / "zz_custom" / "free-name.json"
            workflow.parent.mkdir(parents=True)
            workflow.write_text(json.dumps({"nodes": [
                {"type": "LoadImage", "widgets_values": [self.name]},
                {"type": "LoadImage", "widgets_values": ["alternate.png"]},
            ]}), encoding="utf-8")
            inputs = root / "inputs"
            inputs.mkdir()
            (inputs / self.name).write_bytes(b"selected pixels")
            before = workflow.read_bytes()
            repo = root / "repo"
            mirrored = repo / "_custom" / "manual" / "zz_saved" / workflow.name
            mirrored.parent.mkdir(parents=True)
            mirrored.write_bytes(before)
            api = SimpleNamespace(cw=SimpleNamespace(
                WF=repo, install_files=lambda _cfg, _ws: {},
                custom_workflows=likeness.cw.custom_workflows,
                install_dir=lambda _cfg, _ws: workspace_root,
                is_hand_made=lambda *_args: True, input_dir=lambda *_args: inputs,
            ))
            cfg = {**self.cfg, "workspaces": {"manual": {}}}
            _, _, receipt = cast_workflow.reset_plan(cfg, self.catalog, self.entries, self.cores, api)
            inventory = cast_workflow.publication_inventory(cfg, receipt, api)
            self.assertEqual(len(inventory), 4)
            self.assertTrue(all(row["manual"] for row in inventory))
            installed = [row for row in inventory if row["scope"] == "manual"]
            self.assertEqual(len(installed), 2)
            self.assertIsNotNone(installed[0]["inputSHA256"])
            self.assertIsNone(installed[1]["inputSHA256"])
            self.assertEqual(workflow.read_bytes(), before)
