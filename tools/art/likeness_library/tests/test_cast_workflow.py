"""Cast resets never acquire shared-workspace publication authority."""
import copy
import json
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from tools.art.likeness_library import cast_workflow, metadata, normal_transaction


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
