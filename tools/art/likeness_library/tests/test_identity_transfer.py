import copy
import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.art.likeness_library import (
    actions, cast_workflow, derivatives, identity_transfer, metadata, person_rename, retained_preparation,
)

RULES = [
    {"category": "Potentials", "minimumUsablePhotos": 1, "maximumUsablePhotos": 2},
    {"category": "Prospects", "minimumUsablePhotos": 3, "maximumUsablePhotos": 4},
    {"category": "Models", "minimumUsablePhotos": 5},
]
SERAPHINE = "Angels/Seraphine"
DRAKNESS = "Sisters/Drakness"


class IdentityTransferTests(unittest.TestCase):
    def setUp(self):
        scratch = actions.ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="identity-transfer-", dir=scratch)
        self.addCleanup(self.temp.cleanup)
        base = pathlib.Path(self.temp.name)
        self.root = base / "library"
        self.kits = base / "kits"
        (self.kits / "angel-primes").mkdir(parents=True)
        (self.kits / "drakness.json").write_text(json.dumps({"hero": "Drakness", "slug": "drakness"}), encoding="utf-8")
        (self.kits / "draknava.json").write_text(json.dumps({"hero": "Draknava", "slug": "draknava"}), encoding="utf-8")
        (self.kits / "angel-primes" / "seraphine.json").write_text(
            json.dumps({"hero": "Seraphine", "slug": "seraphine"}), encoding="utf-8")
        self.catalog = {"schemaVersion": 1, "actions": [], "people": {}, "photos": {}}
        self.alice = self.person("Models/Alice Smith", "Alice Smith", photos=6, history=b"name: Alice Smith\r\n")
        self.holder = self.person(SERAPHINE, "Seraphine", photos=3, name="Bella Jones", marker="x_seraphine.txt")
        self.sister = self.person(DRAKNESS, "Drakness", photos=1, name="Cara Lane", marker="x_drakness.txt")
        self.saved = None

    def person(self, folder, display, *, photos, name=None, marker=None, history=None):
        pid = f"person_{len(self.catalog['people']) + 1:032x}"
        path = self.root / folder
        (path / "gallery").mkdir(parents=True)
        if marker:
            (path / marker).write_bytes(b"")
        name = name or display
        (path / "gallery" / f"z_{name.lower().replace(' ', '_')}.txt").write_bytes(
            history if history is not None else f"name: {name}\n2026-12-01 arrived\n".encode("utf-8"))
        for number in range(photos):
            photo = path / "gallery" / f"pic_{len(self.catalog['photos']):08x}.jpg"
            photo.write_bytes(f"{folder}-{number}".encode("utf-8"))
            self.catalog["photos"][metadata.photo_id_from_name(photo.name)] = {
                "contentSha256": metadata.content_sha256(photo), "protected": False,
                "membership": {
                    "personId": pid, "status": "supported", "coreUse": True,
                    "reason": "fixture", "referenceVersion": "a" * 64,
                },
            }
        record = {"id": pid, "displayName": display, "folder": folder, "folderHistory": []}
        if marker:
            category, character = folder.split("/")
            record["cast"] = {"category": category, "character": character,
                              "markerSHA256": metadata.content_sha256(path / marker), "runId": "fixture"}
            record["names"] = {"originalName": name, "currentName": name, "originalSource": "recorded-history"}
        self.catalog["people"][pid] = record
        return pid

    def plan(self, **kwargs):
        with mock.patch.object(identity_transfer, "_workflow_mode", return_value=kwargs.pop("mode", "report")):
            return identity_transfer.plan(self.root, self.catalog, {}, RULES, kits_root=self.kits, **kwargs)

    def save(self, updated):
        self.saved = copy.deepcopy(updated)

    def apply(self, planned, **kwargs):
        batch, _backup, updated = identity_transfer.apply(
            planned, self.catalog, {}, backup_fn=lambda *_args: "backup", save_fn=self.save, **kwargs)
        return batch, updated

    def undo(self, batch, catalog, **kwargs):
        reverse = identity_transfer.plan_undo(self.root, catalog, {}, batch)
        return identity_transfer.undo(reverse, catalog, {}, backup_fn=lambda *_args: "backup", save_fn=self.save,
                                      **kwargs)[1]

    def trees(self):
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*")) if path.is_file()
        }

    def test_promote_into_occupied_slot_demotes_holder_by_count_and_undo_restores_exactly(self):
        before_tree, before_catalog = self.trees(), copy.deepcopy(self.catalog)
        planned = self.plan(promote="Alice Smith", to=SERAPHINE, today=datetime.date(2026, 12, 20))
        self.assertEqual([(move["source"], move["destination"]) for move in planned["moves"]],
                         [(SERAPHINE, "Prospects/Bella Jones"), ("Models/Alice Smith", SERAPHINE)])
        self.assertEqual(self.trees(), before_tree)
        batch, updated = self.apply(planned)

        slot = self.root / SERAPHINE
        self.assertEqual(sorted(path.name for path in slot.iterdir()), ["gallery", "x_seraphine.txt"])
        self.assertEqual((slot / "gallery" / "z_alice_smith.txt").read_bytes(),
                         b"name: Alice Smith\r\n2026-12-20 promoted to Angels/Seraphine from Models/Alice Smith\r\n")
        demoted = self.root / "Prospects" / "Bella Jones"
        self.assertFalse(list(demoted.glob("x_*")))
        self.assertIn(b"returned from Angels/Seraphine to Prospects/Bella Jones",
                      (demoted / "gallery" / "z_bella_jones.txt").read_bytes())
        self.assertFalse((self.root / "Models" / "Alice Smith").exists())
        alice = updated["people"][self.alice]
        self.assertEqual((alice["folder"], alice["displayName"], alice["folderHistory"]),
                         (SERAPHINE, "Seraphine", ["Models/Alice Smith"]))
        self.assertEqual(alice["cast"]["runId"], batch)
        self.assertEqual(alice["names"]["currentName"], "Alice Smith")
        bella = updated["people"][self.holder]
        self.assertEqual((bella["folder"], bella["displayName"], "cast" in bella),
                         ("Prospects/Bella Jones", "Bella Jones", False))
        self.assertEqual({row["type"] for row in updated["actions"]}, {"person-transferred"})
        self.assertEqual(metadata.validation_errors(updated), [])

        self.assertEqual(self.undo(batch, updated)["people"], before_catalog["people"])
        self.assertEqual(self.trees(), before_tree)
        self.assertEqual(sum(1 for row in self.saved["actions"] if row["type"] == "action-undone"), 2)

    def test_promote_into_empty_slot_creates_marker_and_history(self):
        self.catalog["people"].pop(self.holder)
        self.catalog["photos"] = {photo_id: record for photo_id, record in self.catalog["photos"].items()
                                  if record["membership"]["personId"] != self.holder}
        for path in sorted((self.root / SERAPHINE).rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        (self.root / SERAPHINE).rmdir()
        pid = self.person("Prospects/Dana Ray", "Dana Ray", photos=0, history=b"")
        (self.root / "Prospects" / "Dana Ray" / "gallery" / "z_dana_ray.txt").unlink()
        _batch, updated = self.apply(self.plan(promote="Prospects/Dana Ray", to="Angels/seraphine"))
        slot = self.root / SERAPHINE
        self.assertEqual((slot / "x_seraphine.txt").read_bytes(), b"")
        self.assertTrue((slot / "gallery" / "z_dana_ray.txt").read_text(encoding="utf-8").startswith("name: Dana Ray\n"))
        self.assertEqual(updated["people"][pid]["cast"]["markerSHA256"], metadata.content_sha256(slot / "x_seraphine.txt"))

    def test_demote_alone_and_swap_keep_markers_with_their_slots(self):
        planned = self.plan(demote=DRAKNESS)
        self.assertEqual(planned["moves"][0]["destination"], "Potentials/Cara Lane")
        _batch, updated = self.apply(planned)
        self.catalog = updated
        self.assertFalse((self.root / DRAKNESS).exists())
        self.assertEqual(updated["people"][self.sister]["folder"], "Potentials/Cara Lane")

        self.catalog = self.apply(self.plan(promote="Cara Lane", to=DRAKNESS))[1]
        _batch, swapped = self.apply(self.plan(swap=[SERAPHINE, DRAKNESS]))
        self.assertEqual(swapped["people"][self.holder]["folder"], DRAKNESS)
        self.assertEqual(swapped["people"][self.sister]["folder"], SERAPHINE)
        self.assertEqual(sorted(path.name for path in (self.root / DRAKNESS).glob("x_*")), ["x_drakness.txt"])
        self.assertEqual(sorted(path.name for path in (self.root / SERAPHINE).glob("x_*")), ["x_seraphine.txt"])
        self.assertTrue((self.root / DRAKNESS / "gallery" / "z_bella_jones.txt").is_file())

    def test_refusals(self):
        with self.assertRaisesRegex(ValueError, "no Angels character kit"):
            self.plan(promote="Alice Smith", to="Angels/Nobody")
        with self.assertRaisesRegex(ValueError, "only Models, Prospects or Potentials"):
            self.plan(promote=SERAPHINE, to=DRAKNESS)
        with self.assertRaisesRegex(ValueError, "two occupied slots"):
            self.plan(swap=[SERAPHINE, "Sisters/Draknava"])
        self.person("Prospects/Bella Jones", "Bella Jones", photos=1)
        with self.assertRaisesRegex(ValueError, "collides with an existing catalogue identity"):
            self.plan(promote="Alice Smith", to=SERAPHINE)

    def test_tree_change_after_planning_rolls_back_and_undo_requires_newest_batch(self):
        before = self.trees()
        planned = self.plan(promote="Alice Smith", to=SERAPHINE)
        (self.root / "Models" / "Alice Smith" / "gallery" / "late.txt").write_bytes(b"late")
        with self.assertRaisesRegex(ValueError, "changed since planning"):
            self.apply(planned)
        (self.root / "Models" / "Alice Smith" / "gallery" / "late.txt").unlink()
        self.assertEqual(self.trees(), before)
        self.assertFalse(list(self.root.glob(identity_transfer.STAGING_PREFIX + "*")))

        first, updated = self.apply(self.plan(promote="Alice Smith", to=SERAPHINE))
        self.catalog = updated
        second, updated = self.apply(self.plan(demote=DRAKNESS))
        with self.assertRaisesRegex(ValueError, "only the newest"):
            identity_transfer.plan_undo(self.root, updated, {}, first)
        errors, _plan, _rows = actions.plan_undo(updated, self.root, cfg={})
        self.assertIn(f"transfer --undo {second}", errors[0])

    def stage_retained(self, folder):
        rows = []
        for photo in sorted((self.root / folder / "gallery").glob("pic_*.jpg")):
            preparation = self.root / "_reports" / "fixture-preparation" / photo.stem
            preparation.mkdir(parents=True)
            (preparation / "original.jpg").write_bytes(photo.read_bytes())
            (preparation / "detail.html").write_text('<body><a href="../original.jpg">Original</a></body>',
                                                     encoding="utf-8")
            row = {
                "source": photo.relative_to(self.root).as_posix(), "photoId": metadata.photo_id_from_name(photo.name),
                "sourceSha256": metadata.content_sha256(photo), "retained": "original.jpg",
                "detail": "detail.html", "detailSha256": metadata.content_sha256(preparation / "detail.html"),
                "processing": {"final": "original"}, "sourceScope": {"matchingDomain": "general"},
                "outcome": "compared", "variants": {},
            }
            retained_preparation.stage_photo(
                self.root, row["source"], preparation, row, recipe={"id": "fixture"}, storage_mode="full")
            rows.append(photo.relative_to(self.root / folder).as_posix())
        return rows

    def test_retained_sets_follow_photos_through_journal_and_undo(self):
        alice = self.stage_retained("Models/Alice Smith")
        bella = self.stage_retained(SERAPHINE)
        before = self.trees()
        planned = self.plan(promote="Alice Smith", to=SERAPHINE)
        self.assertEqual(len(planned["transfers"]), len(alice) + len(bella))
        batch, updated = self.apply(planned)
        for relative in alice:
            self.assertIsNotNone(retained_preparation.verify_link(self.root, f"{SERAPHINE}/{relative}"))
        for relative in bella:
            self.assertIsNotNone(retained_preparation.verify_link(self.root, f"Prospects/Bella Jones/{relative}"))
        journal = json.loads(actions._retained_journal(self.root, batch, {}).read_text(encoding="utf-8"))
        self.assertEqual(journal["status"], "applied")
        self.undo(batch, updated)
        after = self.trees()
        journal_name = actions._retained_journal(self.root, batch, {}).relative_to(self.root).as_posix()
        after.pop(journal_name)
        self.assertEqual(after, before)

    def test_unowned_retained_files_hold_the_transfer(self):
        owner = self.root / retained_preparation._processing_prefix(self.root) / "Models" / "Alice Smith"
        owner.mkdir(parents=True)
        (owner / "stray.txt").write_bytes(b"history")
        with self.assertRaisesRegex(ValueError, "stale or invalid|historical or unowned"):
            self.plan(promote="Alice Smith", to=SERAPHINE)
        (owner / "stray.txt").unlink()
        self.stage_retained("Models/Alice Smith")
        (owner / "stray.txt").write_bytes(b"history")
        with self.assertRaisesRegex(ValueError, "stale or invalid|historical or unowned"):
            self.plan(promote="Alice Smith", to=SERAPHINE)

    def padded(self, folder, pid):
        names = []
        for photo in sorted((self.root / folder / "gallery").glob("pic_*.jpg")):
            target = self.root / folder / derivatives.relative_target(pathlib.Path("gallery") / photo.name, "padded")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"padded")
            names.append(target.name)
        return names

    def test_local_selection_is_rewritten_and_restored(self):
        alice = self.padded("Models/Alice Smith", self.alice)
        holder = self.padded(SERAPHINE, self.holder)
        cfg = {"photos": {"Seraphine": holder[0]}, "flows": {}}
        selection = self.root / "_likeness" / "sandbox-workflow-selections.json"
        relative = selection.relative_to(self.root).as_posix()
        patches = [
            mock.patch.object(cast_workflow, "_selection_path", return_value=(relative, selection)),
            mock.patch.object(cast_workflow, "_selection_base_config", side_effect=lambda value: value),
            mock.patch.object(cast_workflow, "effective_for_root", side_effect=lambda value, _root: value),
            mock.patch.object(identity_transfer, "_workflow_mode", return_value="local"),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        planned = identity_transfer.plan(self.root, self.catalog, cfg, RULES, promote="Alice Smith", to=SERAPHINE,
                                         kits_root=self.kits)
        batch, _backup, updated = identity_transfer.apply(
            planned, self.catalog, cfg, backup_fn=lambda *_args: "backup", save_fn=self.save)
        rows = json.loads(selection.read_text(encoding="utf-8"))["selections"]
        self.assertEqual([(row["hero"], row["after"], row["base"]) for row in rows],
                         [("Seraphine", alice[0], holder[0])])
        self.assertTrue(rows[0]["photoPath"].startswith(SERAPHINE + "/gallery/"))
        reverse = identity_transfer.plan_undo(self.root, updated, cfg, batch)
        identity_transfer.undo(reverse, updated, cfg, backup_fn=lambda *_args: "backup", save_fn=self.save)
        self.assertFalse(selection.exists())

    def test_shared_mode_repoints_and_restores_through_workflow_helper(self):
        alice = self.padded("Models/Alice Smith", self.alice)
        holder = self.padded(SERAPHINE, self.holder)
        cfg = {"photos": {"Seraphine": holder[0]}, "flows": {}}
        calls = []
        with mock.patch.object(identity_transfer, "_workflow_mode", return_value="shared"):
            planned = identity_transfer.plan(self.root, self.catalog, cfg, RULES, promote="Alice Smith",
                                             to=SERAPHINE, kits_root=self.kits)
        repoint = lambda _cfg, renames, dry_run: calls.append(  # noqa: E731
            {hero: (old, path.relative_to(self.root).as_posix()) for hero, (old, path) in renames.items()})
        batch, _backup, updated = identity_transfer.apply(
            planned, self.catalog, cfg, backup_fn=lambda *_args: "backup", save_fn=self.save, repoint_fn=repoint)
        self.assertEqual(calls[0]["Seraphine"][0], holder[0])
        self.assertTrue(calls[0]["Seraphine"][1].startswith(SERAPHINE + "/") and calls[0]["Seraphine"][1].endswith(alice[0]))
        reverse = identity_transfer.plan_undo(self.root, updated, cfg, batch)
        identity_transfer.undo(reverse, updated, cfg, backup_fn=lambda *_args: "backup", save_fn=self.save,
                               repoint_fn=repoint)
        self.assertEqual(calls[1]["Seraphine"][0], alice[0])
        self.assertTrue(calls[1]["Seraphine"][1].startswith("Prospects/Bella Jones/")
                        or calls[1]["Seraphine"][1].startswith(SERAPHINE + "/"))
        self.assertTrue(calls[1]["Seraphine"][1].endswith(holder[0]))

    def test_demotion_category_uses_count_ranges(self):
        self.assertEqual(identity_transfer.demotion_category(RULES, 7), ("Models", None))
        self.assertEqual(identity_transfer.demotion_category(RULES, 4), ("Prospects", None))
        category, warning = identity_transfer.demotion_category(RULES, 0)
        self.assertEqual(category, "Potentials")
        self.assertIn("below every category minimum", warning)


if __name__ == "__main__":
    unittest.main()
