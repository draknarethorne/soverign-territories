"""Recorded protection descriptions and manual overrides."""
import unittest

from tools.art.likeness_library import metadata, person_actions, protection
from tools.art.likeness_library.policy import load_policy


class ProtectionTests(unittest.TestCase):
    def setUp(self):
        self.policy = load_policy()
        self.person_id = "person_" + "1" * 32
        self.catalog = {
            "schemaVersion": 1, "photos": {}, "actions": [],
            "people": {self.person_id: {
                "id": self.person_id, "folder": "Prospects/A", "displayName": "A",
                "folderHistory": [], "identityAnchors": [], "protected": False,
            }},
        }

    def test_trusted_named_photo_protection_is_described_from_saved_provenance(self):
        record = {
            "protected": True,
            "protectionProvenance": {
                "rule": "trustedNamedIntake",
                "runId": "l1-test",
                "homeFolder": "Potentials/A",
                "band": "yellow",
                "ownScore": 0.41,
            },
        }

        self.assertEqual(
            protection.describe(record),
            "Protected · trusted named intake · Potentials/A · yellow (0.410) · run l1-test",
        )

    def test_a15_moved_photo_protection_names_its_entry_reason(self):
        record = {
            "protected": True,
            "protectionProvenance": {
                "rule": "trustedNamedIntake", "runId": "l1-test", "homeFolder": "Models/B",
                "band": "green", "ownScore": 0.62, "movedFromFolder": "Models/A",
            },
        }

        self.assertEqual(
            protection.describe(record),
            "Protected · A15 green-rival move from Models/A · Models/B · green (0.620) · run l1-test",
        )

    def test_person_unprotect_persists_override_and_protect_reenables(self):
        for action_type in ("person-unprotected", "person-protected"):
            person_actions.apply_action(
                self.catalog, {"personId": self.person_id, "type": action_type}, "batch_" + "2" * 32,
            )
            person = self.catalog["people"][self.person_id]
            self.assertEqual(person["automaticProtectionOverride"], "enabled" if person["protected"] else "disabled")
        metadata.validate_catalog(self.catalog)


if __name__ == "__main__":
    unittest.main()
