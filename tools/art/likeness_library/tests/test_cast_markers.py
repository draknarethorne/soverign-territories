import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.art.likeness_library import cast_markers, metadata, normal_products, normal_transaction, sandbox


class CastMarkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pool = self.root / "Various"
        self.pool.mkdir()
        self.sets = self.root / "sets"
        self._hero(self.sets / "drakn-sisters" / "draknoxa", "Sisters")
        self._hero(self.sets / "angel-primes" / "female" / "haniya", "Angels")
        self._hero(self.sets / "sovereign-females" / "female" / "mirela", None)
        self.catalog = {"people": {}}

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def _hero(folder, category):
        folder.mkdir(parents=True)
        data = {"identity": f"data/art/heroes/{folder.name}.json"}
        if category:
            data["castCategory"] = category
        (folder / "_hero.json").write_text(json.dumps(data), encoding="utf-8")

    def _seed(self, name, marker=None, person_marker=None):
        folder = self.pool / name
        gallery = folder / "gallery"
        gallery.mkdir(parents=True)
        (gallery / "photo.jpg").write_bytes(b"photo")
        if marker is not None:
            (folder / marker).write_bytes(b"")
        if person_marker is not None:
            (folder / person_marker).write_bytes(b"name: Original Person\n2026-12-01 history\n")
        return (name, folder, {"gallery": [gallery / "photo.jpg"]})

    def test_valid_markers_resolve_category_character_and_source_hash(self):
        seeds = [
            self._seed("Zara Lane", "x_draknoxa.txt", "z_zara.txt"),
            self._seed("Kylie Voss", "x_haniya.txt"),
        ]
        result = cast_markers.validate(self.root, seeds, self.catalog, sets_root=self.sets)
        self.assertEqual(
            [(row["sourceFolder"], row["category"], row["character"]) for row in result],
            [("Various/Kylie Voss", "Angels", "Haniya"),
             ("Various/Zara Lane", "Sisters", "Draknoxa")],
        )
        self.assertEqual(result[1]["sourceMarker"], "Various/Zara Lane/x_draknoxa.txt")
        self.assertEqual(len(result[1]["markerSHA256"]), 64)
        self.assertEqual(result[1]["personMarker"], "Various/Zara Lane/z_zara.txt")
        self.assertEqual(result[1]["personMarkerDestination"], "Sisters/Draknoxa/gallery/z_zara.txt")
        self.assertEqual(len(result[1]["personMarkerSHA256"]), 64)

    def test_cast_heroes_come_from_hero_files_with_cast_category(self):
        heroes = cast_markers.cast_heroes(self.sets)
        self.assertEqual(sorted(heroes), ["draknoxa", "haniya"])
        self.assertEqual(heroes["haniya"]["castSource"], "angel-primes/female/haniya/_hero.json")
        seed = self._seed("Zara Lane", "x_draknoxa.txt")
        binding = cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)[0]
        source = self.sets / binding["castSource"]
        self.assertEqual(binding["castSourceSHA256"], metadata.content_sha256(source))

        not_cast = self._seed("Mira Vale", "x_mirela.txt")
        with self.assertRaisesRegex(ValueError, "unknown character marker"):
            cast_markers.validate(self.root, [seed, not_cast], self.catalog, sets_root=self.sets)
        self._hero(self.sets / "angel-primes" / "male" / "draknoxa", "Angels")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            cast_markers.cast_heroes(self.sets)

    def test_unknown_character_and_multiple_markers_stop(self):
        seed = self._seed("Unknown Person", "x_not-in-kits.txt")
        with self.assertRaisesRegex(ValueError, "unknown character marker"):
            cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)

        (seed[1] / "x_draknoxa.txt").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "more than one"):
            cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)

    def test_duplicate_character_and_existing_slot_stop(self):
        first = self._seed("Zara Lane", "x_draknoxa.txt")
        second = self._seed("Other Person", "x_DRAKNOXA.txt")
        with self.assertRaisesRegex(ValueError, "marked by both"):
            cast_markers.validate(self.root, [first, second], self.catalog, sets_root=self.sets)

        (second[1] / "x_DRAKNOXA.txt").unlink()
        self.catalog["people"]["person_1"] = {"folder": "Sisters/Draknoxa"}
        with self.assertRaisesRegex(ValueError, "already cast"):
            cast_markers.validate(self.root, [first], self.catalog, sets_root=self.sets)

    def test_marker_without_photos_stops(self):
        folder = self.pool / "No Photos"
        folder.mkdir()
        (folder / "x_draknoxa.txt").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "no incoming photos"):
            cast_markers.validate(self.root, [], self.catalog, sets_root=self.sets)

    def test_multiple_person_markers_stop_and_missing_marker_uses_person_name(self):
        seed = self._seed("Zara Lane", "x_draknoxa.txt", "z_zara.txt")
        (seed[1] / "z_old_name.txt").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "more than one z_ person marker"):
            cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)

        (seed[1] / "z_old_name.txt").unlink()
        (seed[1] / "z_zara.txt").unlink()
        binding = cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)[0]
        self.assertIsNone(binding["personMarker"])
        self.assertIsNone(binding["personMarkerSHA256"])
        self.assertEqual(binding["personMarkerDestination"], "Sisters/Draknoxa/gallery/z_zara_lane.txt")

    def test_cast_marker_staging_preserves_identity_file_bytes_and_records_removals(self):
        seed = self._seed("Zara Lane", "x_draknoxa.txt", "z_mia.txt")
        (seed[1] / "z_mia.txt").write_bytes(b"name: Mia Wolfe\n2026-12-01 renamed from Mia\n")
        binding = cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)[0]
        stage = self.root / "run" / "publication"
        stage.mkdir(parents=True)

        removed, staged = normal_products._stage_cast_markers(self.root, stage, [binding])

        self.assertEqual(
            (stage / "Sisters" / "Draknoxa" / "x_draknoxa.txt").read_bytes(),
            (seed[1] / "x_draknoxa.txt").read_bytes(),
        )
        self.assertEqual(
            (stage / "Sisters" / "Draknoxa" / "gallery" / "z_mia.txt").read_bytes(),
            (seed[1] / "z_mia.txt").read_bytes(),
        )
        self.assertEqual(set(removed), {binding["sourceMarker"], binding["personMarker"]})
        self.assertEqual(set(staged), {binding["markerDestination"], binding["personMarkerDestination"]})

    def test_cast_marker_transaction_installs_files_and_consumes_sources(self):
        seed = self._seed("Zara Lane", "x_draknoxa.txt", "z_mia.txt")
        (seed[1] / "z_mia.txt").write_bytes(b"name: Mia Wolfe\n2026-12-01 renamed from Mia\n")
        binding = cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)[0]
        stage = self.root / "run" / "publication"
        stage.mkdir(parents=True)
        removed, staged = normal_products._stage_cast_markers(self.root, stage, [binding])

        with mock.patch.object(sandbox, "is_sandbox_working_path", return_value=True):
            normal_transaction.publish(
                self.root, stage, sorted(removed),
                journal=self.root / "run" / "publication-journal.json",
                bindings={}, profile="lean", run_id="cast-marker-test",
                expected_sources=removed, expected_staged=staged,
                exclusive_targets=list(staged), exclusive_directories=[binding["castFolder"]],
                disposable_no_backup=True,
            )

        self.assertFalse((seed[1] / "x_draknoxa.txt").exists())
        self.assertFalse((seed[1] / "z_mia.txt").exists())
        self.assertEqual(
            (self.root / binding["markerDestination"]).read_bytes(), b"",
        )
        self.assertEqual(
            (self.root / binding["personMarkerDestination"]).read_bytes(),
            b"name: Mia Wolfe\n2026-12-01 renamed from Mia\n",
        )

    def test_catalogue_person_keeps_z_name_and_records_cast_assignment(self):
        seed = self._seed("Zara Lane", "x_draknoxa.txt", "z_mia.txt")
        (seed[1] / "z_mia.txt").write_bytes(b"name: Mia Wolfe\n2026-12-01 history\n")
        binding = cast_markers.validate(self.root, [seed], self.catalog, sets_root=self.sets)[0]
        stage = self.root / "run" / "publication"
        stage.mkdir(parents=True)
        normal_products._stage_cast_markers(self.root, stage, [binding])
        person_id = "person_" + "a" * 32
        catalog = {
            "schemaVersion": 1,
            "people": {
                person_id: {
                    "id": person_id, "displayName": "Draknoxa", "folder": "Sisters/Draknoxa",
                    "folderHistory": [],
                },
            },
            "photos": {}, "actions": [],
        }

        normal_products._mark_cast_staged(catalog, stage, [binding], "l3-test")

        person = catalog["people"][person_id]
        self.assertEqual(person["cast"], {
            "category": "Sisters", "character": "Draknoxa",
            "markerSHA256": binding["markerSHA256"], "runId": "l3-test",
        })
        self.assertEqual(person["names"]["originalName"], "Mia Wolfe")
        self.assertEqual(person["names"]["currentName"], "Mia Wolfe")

    def test_catalogue_cast_assignment_must_match_character_folder(self):
        person_id = "person_" + "a" * 32
        data = {
            "schemaVersion": 1,
            "people": {
                person_id: {
                    "id": person_id, "displayName": "Draknoxa", "folder": "Sisters/Draknoxa",
                    "folderHistory": [],
                    "cast": {
                        "category": "Sisters", "character": "Draknoxa",
                        "markerSHA256": "a" * 64, "runId": "l3-test",
                    },
                },
            },
            "photos": {}, "actions": [],
        }
        self.assertEqual(metadata.validation_errors(data), [])
        data["people"][person_id]["cast"]["character"] = "Other"
        self.assertTrue(any("assignment does not match" in error for error in metadata.validation_errors(data)))


if __name__ == "__main__":
    unittest.main()
