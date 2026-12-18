#!/usr/bin/env python3
"""Tests for the tracked likeness metadata catalogue."""
import copy
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from tools.art.likeness_library import metadata  # noqa: E402


class LikenessMetadataTests(unittest.TestCase):
    def setUp(self):
        self.valid = {
            "schemaVersion": 1,
            "people": {},
            "photos": {},
            "actions": [],
        }

    def test_checked_in_catalogue_loads(self):
        catalogue = metadata.load_catalog()
        self.assertEqual(catalogue["schemaVersion"], 1)
        self.assertEqual(catalogue["people"], {})

    def test_active_catalogue_rejects_retired_state_without_rewriting_snapshot(self):
        person_id = "person_" + "a" * 32
        photo_id = "photo:image_123456"
        self.valid["people"][person_id] = {
            "id": person_id, "folder": "Prospects/Sophie", "displayName": "Sophie",
            "folderHistory": [],
        }
        self.valid["photos"][photo_id] = {
            "contentSha256": "a" * 64, "protected": False,
            "membership": {
                "personId": person_id, "status": "supported", "coreUse": True,
                "reason": "qualified", "referenceVersion": "b" * 64,
            },
        }
        metadata.validate_catalog(self.valid)
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "catalogue.json"
            for field in ("photoGroups", "groupId", "family"):
                with self.subTest(field=field):
                    old = copy.deepcopy(self.valid)
                    if field == "photoGroups":
                        old[field] = {}
                    elif field == "groupId":
                        old["photos"][photo_id]["membership"][field] = None
                    else:
                        old["people"][person_id][field] = {}
                    payload = json.dumps(old).encode()
                    path.write_bytes(payload)
                    with self.assertRaisesRegex(ValueError, field):
                        metadata.load_catalog(path)
                    self.assertEqual(path.read_bytes(), payload)

    def test_trusted_named_protection_provenance_is_valid(self):
        catalog = copy.deepcopy(self.valid)
        catalog["photos"]["photo:image_123456"] = {
            "contentSha256": "a" * 64,
            "protected": True,
            "protectionProvenance": {
                "rule": "trustedNamedIntake",
                "runId": "c6b-test",
                "homeFolder": "Potentials/A",
                "band": "orange",
                "ownScore": 0.2,
            },
        }

        metadata.validate_catalog(catalog)

    def test_trusted_protection_provenance_rejects_invalid_fields(self):
        for band, score, run_id in (("red", 0.2, "c6b-test"), ("orange", 1.1, "c6b-test"),
                                    ("green", 0.3, "")):
            with self.subTest(band=band, score=score, run_id=run_id):
                catalog = copy.deepcopy(self.valid)
                catalog["photos"]["photo:image_123456"] = {
                    "contentSha256": "a" * 64,
                    "protected": True,
                    "protectionProvenance": {
                        "rule": "trustedNamedIntake",
                        "runId": run_id,
                        "homeFolder": "Potentials/A",
                        "band": band,
                        "ownScore": score,
                    },
                }
                with self.assertRaises(ValueError):
                    metadata.validate_catalog(catalog)

    def test_save_catalog_round_trips_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "catalogue.json"
            with mock.patch.object(metadata, "CATALOG_PATH", path):
                saved_path = metadata.save_catalog(self.valid)
            self.assertEqual(path, saved_path)
            self.assertEqual(self.valid, metadata.load_catalog(path))
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_save_catalog_rejects_invalid_data_before_touching_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "catalogue.json"
            path.write_text("existing bytes", encoding="utf-8")
            broken = copy.deepcopy(self.valid)
            del broken["photos"]
            with mock.patch.object(metadata, "CATALOG_PATH", path):
                with self.assertRaisesRegex(ValueError, "required property"):
                    metadata.save_catalog(broken)
            self.assertEqual(path.read_text(encoding="utf-8"), "existing bytes")
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_save_catalog_leaves_workspaces_and_history_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            path = root / "catalogue.json"
            workspaces = root / "workspaces.json"
            history = root / "z_sophie.txt"
            workspaces.write_text('{"photos": {}}', encoding="utf-8")
            history.write_text("name: Sophie Lloyd\n", encoding="utf-8")
            with mock.patch.object(metadata, "CATALOG_PATH", path):
                metadata.save_catalog(self.valid)
            self.assertEqual(workspaces.read_text(encoding="utf-8"), '{"photos": {}}')
            self.assertEqual(history.read_text(encoding="utf-8"), "name: Sophie Lloyd\n")

    def test_save_catalog_preserves_destination_when_replace_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "catalogue.json"
            with mock.patch.object(metadata, "CATALOG_PATH", path):
                metadata.save_catalog(self.valid)
            original_bytes = path.read_bytes()
            changed = copy.deepcopy(self.valid)
            changed["photos"]["photo:image_123456"] = {
                "contentSha256": "a" * 64,
                "protected": False,
            }
            with mock.patch.object(metadata, "CATALOG_PATH", path):
                with mock.patch.object(metadata.os, "replace", side_effect=OSError("replace failed")):
                    with self.assertRaisesRegex(OSError, "replace failed"):
                        metadata.save_catalog(changed)
            self.assertEqual(path.read_bytes(), original_bytes)
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_person_ids_are_opaque_and_unique(self):
        first = metadata.new_person_id()
        second = metadata.new_person_id()
        self.assertRegex(first, r"^person_[0-9a-f]{32}$")
        self.assertNotEqual(first, second)

    def test_save_catalog_retries_transient_windows_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "catalogue.json"
            replace = metadata.os.replace
            calls = []
            def locked_once(source, destination):
                calls.append(destination)
                if len(calls) == 1:
                    raise PermissionError("transient Windows scanner lock")
                return replace(source, destination)
            with mock.patch.object(metadata.os, "replace", side_effect=locked_once):
                with mock.patch.object(metadata.report_assets.time, "sleep"):
                    metadata.save_catalog(self.valid, path)
            self.assertEqual(len(calls), 2)
            self.assertEqual(metadata.load_catalog(path), self.valid)

    def test_photo_id_ignores_folder_prefix_and_scaled_suffix(self):
        first = metadata.photo_id_from_name("sophie_image_123456.jpg")
        second = metadata.photo_id_from_name("other_image_123456_944x1104.png")
        self.assertEqual(first, "photo:image_123456")
        self.assertEqual(first, second)
        self.assertIsNone(metadata.photo_id_from_name("not-an-original.png"))

    def test_photo_id_and_content_hash_survive_folder_and_prefix_rename(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = pathlib.Path(tmp) / "Prospects" / "Sophie" / "gallery" / "sophie_image_123456.jpg"
            original.parent.mkdir(parents=True)
            original.write_bytes(b"same original bytes")
            photo_id = metadata.photo_id_from_name(original.name)
            content_hash = metadata.content_sha256(original)

            renamed = pathlib.Path(tmp) / "Potentials" / "Sydney Sky" / "gallery" / "sydney_sky_image_123456.jpg"
            renamed.parent.mkdir(parents=True)
            original.rename(renamed)

            self.assertEqual(metadata.photo_id_from_name(renamed.name), photo_id)
            self.assertEqual(metadata.content_sha256(renamed), content_hash)

    def test_content_hash_is_a_separate_stale_file_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "image.jpg"
            path.write_bytes(b"first")
            first = metadata.content_sha256(path)
            path.write_bytes(b"second")
            self.assertNotEqual(first, metadata.content_sha256(path))

    def test_person_and_photo_decisions_validate(self):
        photo_id = "photo:image_123456"
        person_id = "person_0123456789abcdef0123456789abcdef"
        self.valid["photos"][photo_id] = {"contentSha256": "a" * 64, "protected": True}
        self.valid["people"][person_id] = {
            "id": person_id,
            "displayName": "Sophie Lloyd",
            "folder": "Prospects/Sophie Lloyd",
            "folderHistory": [],
        }
        metadata.validate_catalog(self.valid)

    def test_unformed_named_identity_is_below_minimum_non_cast_and_nonvoting(self):
        photo_id = "photo:image_123456"
        person_id = "person_0123456789abcdef0123456789abcdef"
        person = {
            "id": person_id, "displayName": "Katia", "folder": "Potentials/Katia", "folderHistory": [],
            "namedIntake": {"recordedAt": "2026-12-18T00:00:00+00:00", "sourceFolder": "Various/Katia"},
            "unformedNamed": {"usablePhotos": 2, "minimumUsablePhotos": 3},
        }
        membership = {
            "personId": person_id, "status": "supported", "coreUse": False,
            "reason": "unformed named", "referenceVersion": "b" * 64,
        }
        self.valid["people"][person_id] = person
        self.valid["photos"][photo_id] = {"contentSha256": "a" * 64, "protected": False, "membership": membership}
        metadata.validate_catalog(self.valid)
        self.assertEqual(metadata.unformed_named_title(person),
                         "Below the formation minimum (2 of 3 usable); nonvoting")
        self.assertIsNone(metadata.unformed_named_title({"folder": "Potentials/Other"}))
        for change in (
            {"unformedNamed": {"usablePhotos": 3, "minimumUsablePhotos": 3}},
            {"folder": "Angels/Katia"},
            {"folder": "Artists/Katia"},
            {"namedIntake": None},
        ):
            invalid = copy.deepcopy(self.valid)
            invalid["people"][person_id].update(change)
            if invalid["people"][person_id].get("namedIntake") is None:
                del invalid["people"][person_id]["namedIntake"]
            with self.subTest(change=change), self.assertRaises(ValueError):
                metadata.validate_catalog(invalid)
        voting = copy.deepcopy(self.valid)
        voting["photos"][photo_id]["membership"]["coreUse"] = True
        with self.assertRaises(ValueError):
            metadata.validate_catalog(voting)

    def test_manual_waiting_is_unassigned_and_nonvoting(self):
        photo_id = "photo:image_123456"
        membership = {
            "personId": None, "status": "tentative", "coreUse": False,
            "reason": "waiting", "referenceVersion": "b" * 64, "manualIntakeOnly": True,
        }
        self.valid["photos"][photo_id] = {
            "contentSha256": "a" * 64, "protected": False, "membership": membership,
        }
        metadata.validate_catalog(self.valid)
        membership["coreUse"] = True
        with self.assertRaisesRegex(ValueError, "manual intake waiting"):
            metadata.validate_catalog(self.valid)
        membership["coreUse"] = False
        membership["manualIntakeOnly"] = False
        with self.assertRaises(ValueError):
            metadata.validate_catalog(self.valid)

    def test_person_folder_change_preserves_person_id_and_records_history(self):
        person_id = "person_0123456789abcdef0123456789abcdef"
        self.valid["people"][person_id] = {
            "id": person_id,
            "displayName": "Sophie Lloyd",
            "folder": "Prospects/Sophie New",
            "folderHistory": ["Prospects/Sophie Lloyd"],
        }
        metadata.validate_catalog(self.valid)
        self.assertIn(person_id, self.valid["people"])

    def test_people_cannot_claim_the_same_folder(self):
        for person_id, display_name in (
            ("person_0123456789abcdef0123456789abcdef", "Sophie Lloyd"),
            ("person_abcdef0123456789abcdef0123456789", "Another Person"),
        ):
            self.valid["people"][person_id] = {
                "id": person_id,
                "displayName": display_name,
                "folder": "Prospects/Sophie Lloyd",
                "folderHistory": [],
            }
        errors = metadata.validation_errors(self.valid)
        self.assertTrue(any("folder Prospects/Sophie Lloyd is already assigned" in error for error in errors))

    def test_retired_identity_anchors_field_is_rejected(self):
        person_id = "person_0123456789abcdef0123456789abcdef"
        self.valid["people"][person_id] = {
            "id": person_id,
            "displayName": "Sophie Lloyd",
            "folder": "Prospects/Sophie Lloyd",
            "folderHistory": [],
            "identityAnchors": [],
        }
        with self.assertRaisesRegex(ValueError, "identityAnchors"):
            metadata.validate_catalog(self.valid)

    def test_action_must_resolve_photo_and_person_references(self):
        self.valid["actions"].append({
            "id": "action_0123456789abcdef0123456789abcdef",
            "timestamp": "2026-10-20T10:00:00Z",
            "actor": "user",
            "type": "sent-to-review",
            "photoIds": ["photo:shot_20261020100000"],
            "personId": "person_0123456789abcdef0123456789abcdef",
        })
        with self.assertRaisesRegex(ValueError, "has no photo record"):
            metadata.validate_catalog(self.valid)

    def test_duplicate_action_ids_are_rejected(self):
        self.valid["photos"]["photo:image_123456"] = {
            "contentSha256": "a" * 64,
            "protected": False,
        }
        action = {
            "id": "action_0123456789abcdef0123456789abcdef",
            "timestamp": "2026-10-20T10:00:00Z",
            "actor": "user",
            "type": "sent-to-review",
            "photoIds": ["photo:image_123456"],
        }
        self.valid["actions"] = [action, copy.deepcopy(action)]
        with self.assertRaisesRegex(ValueError, "duplicate action id"):
            metadata.validate_catalog(self.valid)

    def test_action_timestamp_must_be_valid_datetime(self):
        self.valid["photos"]["photo:image_123456"] = {
            "contentSha256": "a" * 64,
            "protected": False,
        }
        self.valid["actions"].append({
            "id": "action_0123456789abcdef0123456789abcdef",
            "timestamp": "not-a-timestamp",
            "actor": "user",
            "type": "sent-to-review",
            "photoIds": ["photo:image_123456"],
        })
        with self.assertRaisesRegex(ValueError, "timestamp"):
            metadata.validate_catalog(self.valid)

    def test_photo_retirement_is_a_distinct_audited_action(self):
        self.valid["photos"]["photo:image_123456"] = {
            "contentSha256": "a" * 64,
            "protected": False,
        }
        self.valid["actions"].append({
            "id": "action_0123456789abcdef0123456789abcdef",
            "timestamp": "2026-10-20T10:00:00Z",
            "actor": "user",
            "type": "photo-retired",
            "photoIds": ["photo:image_123456"],
            "personId": "person_0123456789abcdef0123456789abcdef",
            "source": "Prospects/Sophie Lloyd/gallery",
            "destination": "_retired/photos/person_0123456789abcdef0123456789abcdef",
            "reason": "unusable photo",
        })
        self.valid["people"]["person_0123456789abcdef0123456789abcdef"] = {
            "id": "person_0123456789abcdef0123456789abcdef",
            "displayName": "Sophie Lloyd",
            "folder": "Prospects/Sophie Lloyd",
            "folderHistory": [],
        }
        metadata.validate_catalog(self.valid)

    def test_invalid_schema_shape_is_rejected(self):
        broken = copy.deepcopy(self.valid)
        del broken["photos"]
        with self.assertRaisesRegex(ValueError, "required property"):
            metadata.validate_catalog(broken)

    def test_final_audit_warning_is_replaced_each_rebase_and_validated(self):
        from tools.art.likeness_library import normal_finish

        def person(suffix, folder, **extra):
            person_id = "person_" + suffix * 32
            return person_id, {"id": person_id, "displayName": folder.split("/")[1], "folder": folder,
                               "folderHistory": [], **extra}

        kept_id, kept = person("a", "Angels/Kept", finalAuditWarning={"runId": "old", "reason": "stale"})
        lost_id, lost = person("b", "Angels/Lost")
        merged_id, merged = person("c", "Angels/Merged", mergedInto=lost_id)
        self.valid["people"] = {kept_id: kept, lost_id: lost, merged_id: merged}

        marked = normal_finish.mark_final_audit_warnings(
            self.valid, ["Angels/Lost", "Angels/Merged", "Angels/Missing"], "run-2",
        )

        self.assertEqual(marked, ["Angels/Lost"])
        self.assertNotIn("finalAuditWarning", kept)
        self.assertNotIn("finalAuditWarning", merged)
        self.assertEqual(lost["finalAuditWarning"], {"runId": "run-2", "reason": "no qualifying core after the final audit"})
        self.assertEqual(metadata.validation_errors(self.valid), [])
        lost["finalAuditWarning"] = {"runId": "run-2", "reason": ""}
        self.assertTrue(metadata.validation_errors(self.valid))
        lost["finalAuditWarning"] = {"runId": "run-2", "reason": "x", "extra": True}
        self.assertTrue(metadata.validation_errors(self.valid))


if __name__ == "__main__":
    unittest.main()
