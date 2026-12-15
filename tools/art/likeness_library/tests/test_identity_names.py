"""Original-name continuity without matching by name."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from likeness_library import identity_names  # noqa: E402


class IdentityNameTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.person = {
            "id": "person_" + "a" * 32, "displayName": "Draknara", "folder": "Sisters/Draknara",
            "folderHistory": [], "identityAnchors": [],
        }
        self.folder = self.root / self.person["folder"]
        (self.folder / "gallery").mkdir(parents=True)

    def test_missing_cast_history_never_becomes_original_person_name(self):
        self.assertIsNone(identity_names.snapshot(self.person, self.folder))
        names = identity_names.renamed(self.person, "New Person", self.folder)
        self.assertIsNone(names["originalName"])
        self.assertEqual(names["originalSource"], "unavailable")
        self.assertEqual(names["currentName"], "New Person")

    def test_full_person_name_requires_two_tokens(self):
        self.assertTrue(identity_names.is_full_person_name("Camaris Bloom"))
        self.assertFalse(identity_names.is_full_person_name("Camaris"))

    def test_earliest_explicit_rename_history_survives_subsequent_rename(self):
        (self.folder / "gallery" / "z_new_person.txt").write_text(
            "name: New Person\n2026-10-01 renamed from First Person (Models/First Person)\n"
            "2026-10-02 renamed from Later Person (Models/Later Person)\n", encoding="utf-8",
        )
        names = identity_names.renamed(self.person, "Family Person", self.folder)
        self.assertEqual(names["originalName"], "First Person")
        self.person["names"] = names
        result = identity_names.presentation(self.person, self.folder)
        self.assertEqual(result["characterName"], "Draknara")
        self.assertEqual(result["currentPersonName"], "Family Person")
        self.assertEqual(result["originalPersonName"], "First Person")
        self.assertEqual(identity_names.renamed(self.person, "Again Person", self.folder)["originalName"], "First Person")

if __name__ == "__main__":
    unittest.main()
