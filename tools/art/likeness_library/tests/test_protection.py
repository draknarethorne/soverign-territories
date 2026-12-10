"""Recorded protection descriptions, manual overrides and protection policy validation."""
import copy
import json
import pathlib
import unittest

from tools.art.likeness_library import metadata, person_actions, protection
from tools.art.likeness_library.policy import load_policy, validate_policy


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

    def test_rebase_policy_rejects_unknown_category_or_invalid_score(self):
        for minimums in ({"Unknown": .4}, {"Prospects": True}, {"Prospects": float("nan")}):
            policy = copy.deepcopy(self.policy)
            policy["rebaseProtection"] = {"enabled": True, "minimumOwnCoreSimilarities": minimums}
            with self.assertRaises(ValueError):
                validate_policy(policy)

    def test_enabled_rebase_policy_requires_enabled_evidence_recipe_in_schema_and_runtime(self):
        import jsonschema

        schema_path = pathlib.Path(protection.__file__).resolve().parents[3] / "data/art/_schema/likeness-engine-policy.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        policy = copy.deepcopy(self.policy)
        policy["rebaseProtection"] = {
            "enabled": True,
            "minimumOwnCoreSimilarities": {"Angels": .40, "Sisters": .40, "Models": .50, "Prospects": .60, "Potentials": None},
        }
        policy["protection"]["automatic"]["enabled"] = True
        jsonschema.validate(validate_policy(policy), schema)
        policy["protection"]["automatic"]["enabled"] = False
        with self.assertRaises(ValueError):
            validate_policy(policy)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(policy, schema)

    def test_person_unprotect_persists_override_and_protect_reenables(self):
        for action_type in ("person-unprotected", "person-protected"):
            person_actions.apply_action(
                self.catalog, {"personId": self.person_id, "type": action_type}, "batch_" + "2" * 32,
            )
            person = self.catalog["people"][self.person_id]
            self.assertEqual(person["automaticProtectionOverride"], "enabled" if person["protected"] else "disabled")
        metadata.validate_catalog(self.catalog)

    def test_invalid_automatic_protection_policy(self):
        self.policy["protection"]["automatic"]["minimumEstablishedPhotos"] = 4
        with self.assertRaisesRegex(ValueError, "establishment"):
            validate_policy(self.policy)


if __name__ == "__main__":
    unittest.main()
