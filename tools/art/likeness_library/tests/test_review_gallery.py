#!/usr/bin/env python3
"""Tests for the local, read-only likeness review gallery."""
import pathlib
import runpy
import contextlib
import copy
import shutil
import subprocess
import tempfile
import unittest
import json
import hashlib
import os
from types import SimpleNamespace
from unittest import mock

import numpy as np
from jsonschema import Draft7Validator
from PIL import Image

from tools.art import likeness
from tools.art.likeness_library.cross_reference import score_band
from tools.art.likeness_library import engine
from tools.art.likeness_library import normal_transaction
from tools.art.likeness_library import review_gallery

ROOT = pathlib.Path(__file__).resolve().parents[4]


class ReviewGalleryTests(unittest.TestCase):
    def test_saved_hold_explanations_bind_current_photo_and_refuse_ambiguous_evidence(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp", prefix="review-hold-") as temporary:
            root = pathlib.Path(temporary).resolve()
            destination = "Various/review/various_image_123.jpg"
            photo_id = "photo:image_123"
            digest = hashlib.sha256(b"native").hexdigest()
            source_digest = hashlib.sha256(b"source").hexdigest()
            catalog = {"photos": {photo_id: {
                "contentSha256": digest, "membership": {"referenceVersion": "ref"},
            }}}
            catalog_path = root / ".likeness-library.json"
            catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
            source = "Various/Named/gallery/image_123.jpg"
            move = {"photoId": photo_id, "source": source, "destination": destination,
                    "sha256": source_digest, "referenceVersion": "ref"}
            assessment = {
                "photoId": photo_id, "source": source, "status": "hold",
                "reason": "trusted source did not independently qualify for its asserted identity",
                "decision": {"photoId": photo_id, "reason": "existing identity match needs review",
                             "bestMatch": "Models/Example", "bestScore": .42,
                             "routingEvidence": {"margin": .02}},
            }
            plan = {"moves": [move], "sourceHashes": {source: source_digest},
                    "trustedFinalSourceAssessment": [assessment]}
            runs = root / "_reports" / "runs"
            runs.mkdir(parents=True)
            journal_path = runs / "publication-journal.json"
            journal = {"kind": "normal-publication", "status": "applied", "root": str(root),
                       "runId": "run", "bindings": {}, "after": {
                           ".likeness-library.json": hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
                           destination: digest,
                       }}
            journal_path.write_text(json.dumps(journal), encoding="utf-8")
            receipt = {"kind": "normal-rebase-receipt", "status": "applied", "root": str(root),
                       "runId": "run", "bindings": {}, "journal": str(journal_path),
                       "plan": plan, "moves": [move], "sourceHashes": plan["sourceHashes"],
                       "publishedNative": [{"photoId": photo_id, "native": destination, "sha256": digest}]}
            path = runs / "normal-rebase-run.json"
            path.write_text(json.dumps(receipt), encoding="utf-8")

            key = (photo_id, destination, digest)
            saved, warnings = review_gallery.saved_hold_explanations({}, root, catalog)
            self.assertEqual(warnings, [])
            described = review_gallery.describe_saved_hold(saved[key])
            self.assertEqual(described["tag"], "Rival")
            self.assertIn("saved lead", described["text"])
            self.assertIn("Models/Example 0.420", described["text"])

            path.unlink()
            native_path = root / destination
            native_path.parent.mkdir(parents=True)
            native_path.write_bytes(b"native")
            journal.update(status="publishing", pendingFinalizer=["_reports/library"])
            journal_path.write_text(json.dumps(journal), encoding="utf-8")
            pending = {**receipt, "status": "publishing"}
            saved, warnings = review_gallery.saved_hold_explanations(
                {}, root, catalog, publication_evidence=pending,
            )
            self.assertEqual(warnings, [])
            self.assertEqual(review_gallery.describe_saved_hold(saved[key])["tag"], "Rival")
            native_path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "native bytes differ"):
                review_gallery.saved_hold_explanations({}, root, catalog, publication_evidence=pending)
            native_path.write_bytes(b"native")
            journal.pop("pendingFinalizer")
            with self.assertRaisesRegex(ValueError, "not finalizing"):
                journal_path.write_text(json.dumps(journal), encoding="utf-8")
                review_gallery.saved_hold_explanations({}, root, catalog, publication_evidence=pending)
            journal["status"] = "applied"
            journal_path.write_text(json.dumps(journal), encoding="utf-8")
            path.write_text(json.dumps(receipt), encoding="utf-8")

            (runs / "normal-rebase-other.json").write_text(json.dumps(receipt), encoding="utf-8")
            saved, _ = review_gallery.saved_hold_explanations({}, root, catalog)
            self.assertNotIn(key, saved)
            (runs / "normal-rebase-other.json").unlink()
            receipt["publishedNative"][0]["photoId"] = "photo:image_999"
            path.write_text(json.dumps(receipt), encoding="utf-8")
            saved, _ = review_gallery.saved_hold_explanations({}, root, catalog)
            self.assertNotIn(key, saved)
            receipt["publishedNative"][0]["photoId"] = photo_id
            receipt["moves"][0]["referenceVersion"] = "different"
            path.write_text(json.dumps(receipt), encoding="utf-8")
            saved, _ = review_gallery.saved_hold_explanations({}, root, catalog)
            self.assertNotIn(key, saved)
            receipt["moves"][0]["referenceVersion"] = "ref"
            path.write_text(json.dumps(receipt), encoding="utf-8")
            journal["after"][destination] = "changed"
            journal_path.write_text(json.dumps(journal), encoding="utf-8")
            saved, _ = review_gallery.saved_hold_explanations({}, root, catalog)
            self.assertNotIn(key, saved)
            self.assertIn("unavailable", review_gallery.describe_saved_hold(None)["text"])

    def test_hold_explanations_distinguish_low_match_and_face_quality(self):
        gate = {
            "photoId": "photo:image_1",
            "reason": "match-only dominant-face photo has no existing match and cannot found a new identity",
            "singlePhotoGate": {"bestRivalScore": .037, "reviewMinimum": .15},
        }
        released = review_gallery.describe_saved_hold(("run", {
            "reason": "trusted source did not reach a voting band for its asserted identity",
            "sourceFolder": "Models/Molly Duval", "scores": {"Models/Molly Duval": .037},
        }, gate))
        self.assertEqual(released["tag"], "Released")
        self.assertIn("Released from Models/Molly Duval (own score 0.037)", released["text"])
        self.assertIn("below the 0.150 needed to send it to an identity's Review", released["text"])
        self.assertNotIn("non-voting", released["text"])
        low = review_gallery.describe_saved_hold(("run", {"reason": "a recorded rejection excludes this photo"}, gate))
        self.assertEqual(low["tag"], "Low match")
        self.assertIn("Saved assessment: a recorded rejection excludes this photo.", low["text"])
        face = review_gallery.describe_saved_hold((
            "run", {"reason": "trusted source lacks eligible single-face quality"}, {},
        ))
        self.assertEqual(face["tag"], "Face")
        self.assertNotIn("Unusable", face["text"])
        supported = review_gallery.describe_saved_hold((
            "run", {"reason": "post-settle support requires a new joint source assessment"},
            {"reason": "qualified photo match against frozen identity core"},
        ))
        self.assertEqual(supported["tag"], "Reassess")
        self.assertIn("new joint source assessment", supported["text"])
        unavailable = review_gallery.describe_saved_hold((
            "run", {"reason": "candidate-independent reference is unavailable"}, {},
        ))
        self.assertEqual(unavailable["tag"], "Reference")

    def test_collection_works_from_standalone_launcher_module(self):
        standalone = runpy.run_path(str(pathlib.Path(review_gallery.__file__)))
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            settings = likeness.settings({})
            space = likeness.Space([], settings, mean=[0., 0.])
            with mock.patch.object(likeness, "library_people", return_value=[]), \
                    mock.patch.object(likeness, "cleanup_hold", return_value=set()):
                items, _warnings = standalone["collect_items"](
                    {}, settings, root, likeness.Cache(root / "cache.json"), space,
                    {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []},
                    embed=lambda _: {"v": [1., 0.], "px": 100, "faces": 1, "s": .95},
                )
            self.assertEqual(items, [])

    def test_deferred_gallery_measurement_is_explained(self):
        photo = likeness.Photo(
            pathlib.Path("deferred.jpg"), "Potentials", "Example", "digest",
            {"faces": -1, "normalDeferredMeasurement": True},
        )
        context = review_gallery.score_context(
            photo, bucket="Gallery", core_size=0, core_mode="none", core_member=False,
            sufficient=False, min_face=60, group="Potentials", keep=.5, odd=.3,
        )
        self.assertTrue(photo.measurementDeferred)
        self.assertTrue(any("Measurement unavailable:" in detail for detail in context["details"]))

    def test_many_diagnostics_are_collapsed_counted_and_preserved(self):
        warnings = [f"Catalogue folder not found: Old {i} → Folder {i}" for i in range(210)]
        warnings += ["Other <important> diagnostic"]
        page = review_gallery.render_html([], "now", warnings, section_links=[])
        self.assertIn('<details class="warnings"><summary>Diagnostics: 211 warnings', page)
        self.assertNotIn('<details class="warnings" open', page)
        self.assertIn("Catalogue folder not found: Old 0 → Folder 0", page)
        self.assertIn("Catalogue folder not found: Old 209 → Folder 209", page)
        self.assertIn("Other &lt;important&gt; diagnostic", page)
        self.assertIn(".warnings ul{max-height:24rem;overflow:auto", page)
        self.assertLess(page.index("</details>"), page.index('id="query"'))
        self.assertEqual(page.count("<li>"), len(warnings))

    def _publish_retired_catalogue_fixture(self):
        temporary = tempfile.TemporaryDirectory(dir=ROOT / "tmp", prefix="review-retirement-")
        self.addCleanup(temporary.cleanup)
        root = pathlib.Path(temporary.name) / "Working"
        root.mkdir()
        folder = "Potentials/Archived"
        person_id = "person_" + "a" * 32
        catalog = {
            "schemaVersion": 1,
            "people": {
                person_id: {
                    "id": person_id, "displayName": "Archived Name", "folder": folder,
                    "folderHistory": [], "identityAnchors": [], "protected": False,
                },
            },
            "photos": {},
            "actions": [],
        }
        catalog_bytes = json.dumps(catalog, sort_keys=True).encode("utf-8")
        catalog_path = root / ".likeness-library.json"
        catalog_path.write_bytes(catalog_bytes)

        source = f"{folder}/gallery/archived_image_123.jpg"
        source_path = root / source
        source_path.parent.mkdir(parents=True)
        source_bytes = b"recoverable original"
        source_path.write_bytes(source_bytes)

        run = root / "_reports" / "runs" / "review-retirement"
        stage = run / "publication"
        target = "Models/Current/gallery/current_image_456.jpg"
        staged_catalog = stage / ".likeness-library.json"
        staged_catalog.parent.mkdir(parents=True)
        staged_catalog.write_bytes(catalog_bytes)
        staged_photo = stage / target
        staged_photo.parent.mkdir(parents=True)
        staged_photo.write_bytes(source_bytes)
        journal = run / "publication-journal.json"
        normal_transaction.publish(
            root, stage, [source], journal=journal, bindings={}, profile="fast",
            run_id="review-retirement", expected_sources={
                source: hashlib.sha256(source_bytes).hexdigest(),
            },
            retire_folders=[{
                "source": folder, "destination": f"_retired/{folder}",
            }],
        )
        return root, catalog, person_id, folder, journal, catalog_bytes

    def _collect_with_people(self, root, catalog, people=()):
        settings = likeness.settings({})
        space = likeness.Space([], settings, mean=[0., 0.])
        with mock.patch.object(likeness, "library_people", return_value=list(people)), \
                mock.patch.object(likeness, "cleanup_hold", return_value=set()):
            return review_gallery.collect_items(
                {}, settings, root, likeness.Cache(root / "cache.json"), space, catalog,
                embed=lambda _: {"v": [1., 0.], "px": 100, "faces": 1, "s": .95},
            )

    def test_verified_retirement_is_separately_reported_not_warned_as_missing(self):
        root, catalog, person_id, folder, journal, _ = self._publish_retired_catalogue_fixture()

        retired = review_gallery.recoverable_retired_catalogue({}, root, catalog)
        self.assertEqual(len(retired), 1)
        self.assertEqual(retired[0]["personId"], person_id)
        self.assertEqual(retired[0]["folder"], folder)
        self.assertEqual(retired[0]["retiredFolder"], f"_retired/{folder}")
        self.assertEqual(retired[0]["journal"], journal.relative_to(root).as_posix())

        _, warnings = self._collect_with_people(root, catalog)
        self.assertFalse(any("Catalogue folder not found:" in warning for warning in warnings))
        page = review_gallery.render_html(
            [], "now", warnings, section_links=[], retired_catalogue=retired,
        )
        self.assertIn("Recoverably retired catalogue records: 1", page)
        self.assertIn("Archived Name", page)
        self.assertIn(person_id, page)
        self.assertIn("_retired/Potentials/Archived", page)
        self.assertIn("publication-journal.json", page)
        self.assertIn("no identity merge is inferred", page)

    def test_ambiguous_stale_or_changed_retirement_evidence_keeps_missing_warning(self):
        root, catalog, _, folder, _, catalog_bytes = self._publish_retired_catalogue_fixture()
        conflicting_catalog = copy.deepcopy(catalog)
        conflicting_id = "person_" + "b" * 32
        conflicting_catalog["people"][conflicting_id] = {
            "id": conflicting_id, "displayName": "Ambiguous Copy", "folder": folder,
            "folderHistory": [], "identityAnchors": [], "protected": False,
        }
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, conflicting_catalog))
        _, warnings = self._collect_with_people(root, conflicting_catalog)
        self.assertIn("Catalogue folder not found: Archived Name → Potentials/Archived", warnings)
        self.assertIn("Catalogue folder not found: Ambiguous Copy → Potentials/Archived", warnings)

        source = root / folder
        source.mkdir()
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(root, catalog)
        self.assertIn(
            "Catalogue folder not found: Archived Name → Potentials/Archived", warnings,
        )
        source.rmdir()

        catalog_path = root / ".likeness-library.json"
        catalog_path.write_bytes(catalog_bytes + b"\n")
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(root, catalog)
        self.assertIn(
            "Catalogue folder not found: Archived Name → Potentials/Archived", warnings,
        )
        catalog_path.write_bytes(catalog_bytes)

        (root / "_retired" / folder / "later-edit.txt").write_bytes(b"changed")
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(root, catalog)
        self.assertIn(
            "Catalogue folder not found: Archived Name → Potentials/Archived", warnings,
        )

    def test_malformed_retirement_journals_keep_missing_warning(self):
        root, catalog, _, _, journal, _ = self._publish_retired_catalogue_fixture()
        original = json.loads(journal.read_text(encoding="utf-8"))
        warning = "Catalogue folder not found: Archived Name → Potentials/Archived"

        malformed = copy.deepcopy(original)
        malformed["externalAfter"] = []
        journal.write_text(json.dumps(malformed), encoding="utf-8")
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(root, catalog)
        self.assertIn(warning, warnings)

        malformed = copy.deepcopy(original)
        malformed["retiredFolders"].append(None)
        journal.write_text(json.dumps(malformed), encoding="utf-8")
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(root, catalog)
        self.assertIn(warning, warnings)

        malformed = copy.deepcopy(original)
        malformed["retiredFolders"].append({})
        journal.write_text(json.dumps(malformed), encoding="utf-8")
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(root, catalog)
        self.assertIn(warning, warnings)

    def test_unexpected_recovery_error_is_not_suppressed(self):
        root, catalog, _, _, _, _ = self._publish_retired_catalogue_fixture()
        with mock.patch.object(
            review_gallery.normal_transaction, "recover",
            side_effect=RuntimeError("unexpected verifier failure"),
        ):
            with self.assertRaisesRegex(RuntimeError, "unexpected verifier failure"):
                review_gallery.recoverable_retired_catalogue({}, root, catalog)

    def test_recovered_publication_no_longer_appears_as_retired(self):
        root, catalog, _, folder, journal, _ = self._publish_retired_catalogue_fixture()
        normal_transaction.recover(root, journal, apply=True)
        self.assertFalse(review_gallery.recoverable_retired_catalogue({}, root, catalog))
        _, warnings = self._collect_with_people(
            root, catalog, [(folder, root / folder)],
        )
        self.assertFalse(any("Catalogue folder not found:" in warning for warning in warnings))

    def test_appearance_metadata_is_distinct_from_identity_and_safe_in_script(self):
        group_id = "group_" + "b" * 32
        catalog = {"photos": {"photo:a": {"membership": {"groupId": group_id,
                    "status": "supported", "coreUse": False, "reason": "</script>"}}},
                   "photoGroups": {group_id: {"name": "<name>", "sourcePersonIds": ["person:old"]}}}
        value = review_gallery.group_views.describe(catalog, "photo:a")
        self.assertEqual(value["membership"]["status"], "supported")
        self.assertFalse(value["membership"]["coreUse"])
        self.assertEqual(value["group"]["sourcePersonIds"], ["person:old"])
        self.assertEqual(value["label"], "<name>")
        self.assertIn("Appearance group (within identity)", review_gallery.SCRIPT)
        self.assertIn('detail.textContent="Appearance group (within identity): "+parts.join', review_gallery.SCRIPT)
        self.assertIn("textContent", review_gallery.SCRIPT)

    def test_entry_provenance_is_explained_as_evidence(self):
        def text(entry):
            return review_gallery.group_views.entry_text({"assignmentEvidence": {"entry": entry}})

        self.assertEqual(text({"origin": "trustedFolder", "suppliedFolder": "Sisters/Slot",
                               "sourcePath": "Various/Slot/gallery/a.jpg"}),
                         "Entry: own trusted folder Sisters/Slot · source Various/Slot/gallery/a.jpg")
        self.assertTrue(text({"origin": "trustedRival", "suppliedFolder": "Models/Molly", "sourcePath": "x",
                              "rule": "green-rival-lead", "runId": "r1"})
                        .startswith("Entry: trusted rival from Models/Molly · A15 green-rival move"))
        self.assertTrue(text({"origin": "nonTrusted", "sourcePath": "x"}).startswith("Entry: non-trusted source"))
        self.assertIsNone(review_gallery.group_views.entry_text({"assignmentEvidence": {}}))
        self.assertIn("r.photoEntryInfo", review_gallery.SCRIPT)

    def test_report_output_is_validated_before_catalog_or_collection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory) / "library"
            cfg = {"storageRoots": {"reports": "operations/reports"}}
            with mock.patch.object(review_gallery.likeness, "build",
                                   return_value=(cfg, {}, root, None, None)), \
                    mock.patch.object(review_gallery.metadata, "load_catalog",
                                      side_effect=RuntimeError("catalog boundary")) as catalog:
                for output in (root / "Various" / "gallery", root.parent / "outside", "..\\outside"):
                    with self.subTest(output=output), self.assertRaises(ValueError):
                        review_gallery.main(["--out", str(output)])
                catalog.assert_not_called()
                with mock.patch.object(review_gallery.likeness.cw, "storage_output_path",
                                       wraps=review_gallery.likeness.cw.storage_output_path) as resolve:
                    with self.assertRaisesRegex(RuntimeError, "catalog boundary"):
                        review_gallery.main(["--out", "custom"])
                    resolve.assert_called_once_with(cfg, "reports", "custom", root=root)
            self.assertFalse(root.exists())

    def test_exact_alignment_is_the_lossless_crop_passed_to_sface(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            models = root / "model-cache" / "models"
            models.mkdir(parents=True)
            (models / "face_detection_yunet_2023mar.onnx").write_bytes(b"detector")
            (models / "face_recognition_sface_2021dec.onnx").write_bytes(b"recognizer")
            source = root / "prepared-final.png"
            source.write_bytes(b"final prepared source")
            aligned = np.arange(60, dtype=np.uint8).reshape((4, 5, 3))
            seen = {}

            class Detector:
                def setInputSize(self, _size):
                    pass

                def setScoreThreshold(self, _threshold):
                    pass

                def detect(self, _image):
                    row = [0, 0, 20, 20] + [0] * 10 + [0.99]
                    return None, np.asarray([row], dtype=float)

            class Recognizer:
                def alignCrop(self, _image, _face):
                    return aligned

                def feature(self, crop):
                    seen["feature"] = crop
                    return np.asarray([np.r_[1.0, np.zeros(127)]])

            def encode(_extension, crop):
                seen["encoded"] = crop.copy()
                return True, np.frombuffer(b"png" + crop.tobytes(), dtype=np.uint8)

            cv2 = SimpleNamespace(
                __version__="test-opencv",
                IMREAD_COLOR=1,
                imdecode=lambda _raw, _mode: np.zeros((100, 100, 3), dtype=np.uint8),
                imencode=encode,
            )
            embedder = engine.Embedder(root / "model-cache")
            embedder.configure_evidence(root / "library" / "_likeness" / "general" / "face-evidence")
            embedder.det, embedder.rec = Detector(), Recognizer()
            embedder.model_provenance, embedder.model_id = embedder._model_identity(cv2)
            with mock.patch.dict("sys.modules", {"cv2": cv2}):
                result = embedder(source)

            evidence = result["alignmentEvidence"]
            target = embedder.evidence_root / evidence["artifact"]
            self.assertIs(seen["feature"], aligned)
            np.testing.assert_array_equal(seen["encoded"], seen["feature"])
            self.assertEqual(target.read_bytes(), b"png" + aligned.tobytes())
            self.assertEqual(evidence["sourceSha256"], hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(evidence["alignmentSha256"], hashlib.sha256(target.read_bytes()).hexdigest())
            self.assertFalse(embedder.needs_alignment_evidence(result, source))

    @unittest.skipUnless(os.name == "nt", "Windows MAX_PATH regression")
    def test_long_alignment_path_persists_reuses_and_verifies_without_shortening_ids(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.ExitStack() as cleanup:
            root = pathlib.Path(directory) / ("library-" + "x" * 90)
            root.mkdir()
            source = root / "source.jpg"
            source.write_bytes(b"source image")
            embedder = engine.Embedder(root / "model-cache")
            embedder.configure_evidence(root / "_likeness" / "general" / "face-evidence", root)
            embedder.model_provenance = {
                "detector": {"name": "YuNet"},
                "recognizer": {"name": "SFace"},
                "opencv": "test",
                "alignment": "FaceRecognizerSF.alignCrop",
            }
            embedder.model_id = hashlib.sha256(json.dumps(
                embedder.model_provenance, sort_keys=True, separators=(",", ":"),
            ).encode("utf-8")).hexdigest()
            artifact = f"{hashlib.sha256(source.read_bytes()).hexdigest()}-{embedder.model_id}.png"
            target = embedder.evidence_root / artifact
            self.assertGreaterEqual(len(str(target)), 260)
            cleanup.callback(pathlib.Path("\\\\?\\" + str(target)).unlink, missing_ok=True)
            cv2 = SimpleNamespace(
                imencode=lambda _extension, _image: (True, np.frombuffer(b"png", dtype=np.uint8)),
            )
            with mock.patch.dict("sys.modules", {"cv2": cv2}):
                evidence = embedder._save_alignment(source, np.ones((3, 3, 3), dtype=np.uint8))
                self.assertEqual(embedder._save_alignment(source, np.ones((3, 3, 3)))["artifact"], artifact)
            self.assertEqual(evidence["artifact"], artifact)
            data = {"faces": 1, "alignmentEvidence": evidence}
            self.assertFalse(embedder.needs_alignment_evidence(data, source))
            photo = likeness.Photo(source, "Prospects", "Example", "cache-key", data)
            out = root / "_reports" / "library"
            result = review_gallery.alignment_evidence(photo, root, out)
            self.assertEqual(result["state"], "verified")
            self.assertNotIn("%3F", result["href"])
            pathlib.Path("\\\\?\\" + str(target)).write_bytes(b"tampered")
            self.assertTrue(embedder.needs_alignment_evidence(data, source))
            self.assertEqual(review_gallery.alignment_evidence(photo, root, out)["state"], "invalid")

    def test_read_only_embedding_does_not_persist_exact_crop(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source = root / "source.png"
            source.write_bytes(b"source")
            evidence_root = root / "_likeness" / "general" / "face-evidence"
            embedder = engine.Embedder(root / "model-cache")
            embedder.configure_evidence(evidence_root)
            crop = np.ones((3, 3, 3), dtype=np.uint8)
            embedder.model_id = "a" * 64
            embedder.model_provenance = {"recognizer": {"name": "SFace"}}
            cv2 = SimpleNamespace(
                __version__="test-opencv",
                IMREAD_COLOR=1,
                imdecode=lambda _raw, _mode: np.zeros((100, 100, 3), dtype=np.uint8),
                imencode=lambda _extension, _image: (True, np.frombuffer(b"png", dtype=np.uint8)),
            )
            detector = SimpleNamespace(
                setInputSize=lambda _size: None,
                setScoreThreshold=lambda _threshold: None,
                detect=lambda _image: (None, np.asarray([[0, 0, 20, 20] + [0] * 10 + [0.99]])),
            )
            recognizer = SimpleNamespace(
                alignCrop=lambda _image, _face: crop,
                feature=lambda _aligned: np.asarray([np.r_[1.0, np.zeros(127)]]),
            )
            embedder.det, embedder.rec = detector, recognizer
            with likeness.domains.activate("general", read_only=True), mock.patch.dict("sys.modules", {"cv2": cv2}):
                result = embedder(source)
            self.assertEqual(result["alignmentEvidence"]["state"], "read-only-not-persisted")
            self.assertFalse(evidence_root.exists())

    def test_legacy_cache_entry_is_recomputed_and_saved_with_alignment_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source = root / "Prospects" / "Example" / "gallery" / "photo.jpg"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"prepared source")
            cache = engine.Cache(root / "_likeness" / "general" / "cache.json")
            digest = cache.sha(source)
            cache.emb[digest] = {
                "faces": 1, "s": 0.95, "v": [1.0] * 128, "box": [0.2, 0.2, 0.4, 0.4], "px": 30,
            }

            class RefreshingEmbedder:
                calls = 0

                def needs_alignment_evidence(self, data, _path):
                    return "alignmentEvidence" not in data

                def __call__(self, _path):
                    self.calls += 1
                    return {
                        "faces": 1, "s": 0.95, "v": [0.5] * 128,
                        "box": [0.2, 0.2, 0.4, 0.4], "px": 30,
                        "alignmentEvidence": {"state": "persisted", "sourceSha256": "source-bound"},
                    }

            embedder = RefreshingEmbedder()
            with mock.patch.object(
                engine.cw, "photo_folders", return_value=[("Prospects", "Example", source.parent.parent)]
            ), likeness.domains.activate("general"):
                engine.read_library({}, root, cache, embedder, {"mixed": [], "pool": []}, progress=False)

            saved = json.loads(cache.path.read_text(encoding="utf-8"))
            self.assertEqual(embedder.calls, 1)
            self.assertEqual(saved["emb"][digest]["alignmentEvidence"]["state"], "persisted")
            self.assertEqual(saved["emb"][digest]["v"], [0.5] * 128)

    def test_gallery_links_only_verified_source_and_crop_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source = root / "Prospects" / "Example" / "gallery" / "photo.jpg"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"source image")
            out = root / "_reports" / "library"
            evidence_root = root / "_likeness" / "general" / "face-evidence"
            evidence_root.mkdir(parents=True)
            source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
            model = {
                "detector": {
                    "name": "YuNet", "file": "yunet.onnx", "sha256": "b" * 64,
                },
                "recognizer": {
                    "name": "SFace", "file": "sface.onnx", "sha256": "c" * 64,
                },
                "opencv": "test",
                "alignment": "FaceRecognizerSF.alignCrop",
            }
            model_id = hashlib.sha256(
                json.dumps(model, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            crop = b"lossless aligned crop"
            artifact = f"{source_sha}-{model_id}.png"
            (evidence_root / artifact).write_bytes(crop)
            crop_sha = hashlib.sha256(crop).hexdigest()
            photo = likeness.Photo(source, "Prospects", "Example", "cache-key", {
                "faces": 1,
                "alignmentEvidence": {
                    "state": "persisted", "sourceSha256": source_sha, "modelId": model_id,
                    "artifact": artifact, "artifactSha256": crop_sha, "alignmentSha256": crop_sha,
                    "model": model,
                    "width": 5, "height": 4,
                },
            })
            evidence = review_gallery.alignment_evidence(photo, root, out)
            self.assertEqual(evidence["state"], "verified")
            self.assertEqual(evidence["sourceSha256"], source_sha)
            self.assertNotIn("base64", json.dumps(evidence).lower())
            (evidence_root / artifact).write_bytes(b"tampered")
            self.assertEqual(review_gallery.alignment_evidence(photo, root, out)["state"], "invalid")

    def test_render_navigation_and_exact_source_deep_link_are_available(self):
        page = review_gallery.render_html([], "now")
        self.assertIn('>Rendering</a>', page)
        self.assertIn('generate.href=generationIndex+"?source="+encodeURIComponent(r.generationSource)', page)
        self.assertIn('generate.textContent="Generate / Test"', page)
        self.assertIn('id="generation-index" type="application/json">"../../_generation/index.html"</script>', page)

    def test_render_deep_link_tracks_custom_report_depth(self):
        page = review_gallery.render_html([], "now", reports_prefix="../../../")
        self.assertIn('id="generation-index" type="application/json">"../../../../_generation/index.html"</script>', page)

    def test_identity_header_separates_evidence_and_existing_actions(self):
        page = review_gallery.render_html([], "now")
        for label, kind in (("Reference photo", "identity-reference"),
                            ("Identity details", "identity-details"),
                            ("Manual actions", "identity-actions")):
            self.assertIn(f'panel("{label}","{kind}")', page)
        self.assertIn('referencePanel.append(card(reference,true))', page)
        self.assertNotIn('if(!photos.some(item=>item.photoId===reference.photoId))', page)
        self.assertIn('label.append(select); actionsPanel.append(label)', page)
        self.assertIn('label.append(scope,input,stage,cancel,status);actionsPanel.append(label)', page)
        self.assertIn('detailsPanel.append(details)', page)
        self.assertIn('fact("Fixed cast slot"', page)
        self.assertIn('fact("Current person name"', page)
        self.assertIn('fact("Original person name"', page)
        self.assertIn('" (filters and page limit apply)"', page)
        self.assertIn('if(info.identityProtected&&!confirm(', page)
        self.assertIn('if(staged.size||others)', page)
        self.assertIn("No supported identity action is available", page)

    def test_card_use_guidance_is_shared_and_not_an_assignment_rule(self):
        page = review_gallery.render_html([], "now")
        guidance = json.loads(page.split(
            '<script id="card-use-guidance" type="application/json">'
        )[1].split("</script>")[0])
        self.assertEqual(guidance, review_gallery.gallery_chrome.CARD_USE_GUIDANCE)
        self.assertEqual(set(guidance), {"Potentials", "Prospects", "Models"})
        self.assertIn("Not a rarity rule or automatic assignment.", page)

    def test_location_grouping_is_separate_from_filtering_and_sorting(self):
        page = review_gallery.render_html([], "now")
        self.assertIn(
            '<label>Grouping <select id="grouping"><option value="mixed">Mixed</option>'
            '<option value="split">Split Gallery / Review</option></select></label>', page,
        )
        self.assertIn("function appendPhotoGroups(container,items)", page)
        self.assertIn('["Gallery","Review"].map(bucket=>[bucket,items.filter(item=>item.bucket===bucket)])', page)
        self.assertIn("appendPhotoGroups(section,photos)", page)
        self.assertIn("appendPhotoGroups(grid,page)", page)
        self.assertIn("const page=visible.slice(0,shown)", page)
        self.assertIn('article.classList.add("review-photo")', page)
        self.assertIn("scoreCeiling,grouping]", page)
        self.assertNotIn('grouping.addEventListener("change",()=>staged.clear()', page)

    def test_category_first_destinations_keep_folder_keys_and_staging_guards(self):
        page = review_gallery.render_html([], "now")
        self.assertIn('"Destination category for "+r.name', page)
        self.assertIn('"Destination identity for "+r.name', page)
        self.assertIn("folder!==r.folder&&item.personId", page)
        self.assertIn("folder.startsWith(destinationCategory.value", page)
        self.assertIn('new Option(folder.slice(folder.indexOf("/")+1),folder)', page)
        self.assertIn("destinationFolder:destination.value", page)
        self.assertIn("destinationPersonId:records.find(item=>item.folder===destination.value)?.personId", page)
        self.assertIn("destinationCategory.addEventListener", page)
        self.assertIn('restoreDestination();destinationControls.hidden=action.value!=="match-accepted"', page)
        self.assertIn("Apply or cancel the standalone identity rename before staging photo actions.", page)
        self.assertIn("Stage identity protection separately from photo actions for that identity.", page)

    def test_person_protection_export_is_separate_from_photo_decisions(self):
        person_id = "person_" + "a" * 32
        person = {"id": person_id, "protected": False}
        decision = review_gallery.person_protection_action("Models/Example", person_id, person)
        self.assertEqual(decision, {
            "type": "person-protected", "personId": person_id,
            "personFolder": "Models/Example", "expectedProtected": False,
        })
        schema = json.loads(
            (review_gallery.ROOT / "data" / "art" / "_schema" / "likeness-action-manifest.schema.json")
            .read_text(encoding="utf-8")
        )
        document = {
            "manifestVersion": 1, "generatedAt": "2026-10-22T09:30:00-05:00",
            "source": "people-gallery-review", "actions": [decision],
        }
        self.assertEqual(list(Draft7Validator(schema).iter_errors(document)), [])
        person["protected"] = True
        self.assertEqual(
            review_gallery.person_protection_action("Prospects/Example", person_id, person)["type"],
            "person-unprotected",
        )
        for folder in ("Angels/Example", "Sisters/Example", "Potentials/Example", "Various"):
            self.assertIsNone(review_gallery.person_protection_action(folder, person_id, person))
        self.assertIsNone(review_gallery.person_protection_action("Models/Example", None, None))
        person["mergedInto"] = "person_" + "b" * 32
        self.assertIsNone(review_gallery.person_protection_action("Models/Example", person_id, person))
        page = review_gallery.render_html([{
            "folder": "Models/Example", "group": "Models", "personProtectionAction": decision,
        }], "now")
        people_data = json.loads(page.split('<script id="people-data" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(people_data["Models/Example"]["personProtectionAction"], decision)
        self.assertIn("actions.push(...stagedPeople.values())", page)
        self.assertIn("Identity protection (not photo protection)", page)

    def test_pool_root_is_not_a_person_and_holds_are_rendered_once(self):
        st = likeness.settings({})
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            with mock.patch.object(
                likeness.cw, "photo_folders",
                return_value=[("Various", "Various", root / "Various")],
            ):
                self.assertEqual(likeness.library_people({}, st, root), [])
            review = root / "Various" / "review"
            review.mkdir(parents=True)
            (review / "person_image_123456.jpg").write_bytes(b"photo")
            cache = likeness.Cache(root / "cache.json")
            space = likeness.Space([], st, mean=[0., 0.])
            with mock.patch.object(likeness, "library_people", return_value=[]), \
                    mock.patch.object(likeness, "cleanup_hold", return_value=set()):
                items, _ = review_gallery.collect_items(
                    {}, st, root, cache, space,
                    {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []},
                    embed=lambda _: {"v": [1., 0.], "px": 100, "faces": 1, "s": .95},
                )
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["folder"], "Various")
            self.assertEqual(items[0]["state"], "Hold")
            self.assertTrue(items[0]["stageable"])
            self.assertEqual(
                [kind for kind, _ in items[0]["stageOptions"]], ["photo-retired", "photo-junked"],
            )
            self.assertFalse(items[0]["scoreContext"]["coreMember"])
            page = review_gallery.render_html(
                [{key: value for key, value in item.items() if not key.startswith("_")} for item in items],
                "now",
            )
            self.assertIn('"Various"', page)
            self.assertIn('identityId.className="detail identity-id"', page)
            self.assertIn('"unassigned (Various hold)"', page)

    def test_various_gallery_and_review_holds_preserve_locations_without_identity_core(self):
        for locations in (("gallery",), ("gallery", "review")):
            with self.subTest(locations=locations), tempfile.TemporaryDirectory() as directory:
                root = pathlib.Path(directory)
                st = likeness.settings({})
                for i, bucket in enumerate(locations):
                    folder = root / "Various" / bucket
                    folder.mkdir(parents=True)
                    (folder / f"person_image_{123450 + i}.jpg").write_bytes(f"photo-{i}".encode())
                cache = likeness.Cache(root / "cache.json")
                space = likeness.Space([], st, mean=[0., 0.])
                with mock.patch.object(likeness, "library_people", return_value=[]), \
                        mock.patch.object(likeness, "cleanup_hold", return_value=set()):
                    items, warnings = review_gallery.collect_items(
                        {}, st, root, cache, space,
                        {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []},
                        embed=lambda _: {"v": [1., 0.], "px": 100, "faces": 1, "s": .95},
                    )
                self.assertFalse(warnings)
                self.assertEqual(len(items), len(locations))
                self.assertEqual({item["bucket"] for item in items},
                                 {bucket.title() for bucket in locations})
                self.assertEqual(len({item["photoId"] for item in items}), len(items))
                self.assertTrue(all(item["folder"] == "Various" and item["personId"] is None
                                    and item["state"] == "Hold" and not item["primaryReference"]
                                    and not item["scoreContext"]["coreMember"] for item in items))
                for item in items:
                    self.assertEqual(item["_photo"].path.parent.name, item["bucket"].lower())
                    self.assertEqual([kind for kind, _ in item["stageOptions"]],
                                     ["photo-retired", "photo-junked"])
                page = review_gallery.render_html(
                    [{k: v for k, v in item.items() if not k.startswith("_")} for item in items], "now")
                self.assertIn('person.add(new Option(requestedPerson+" (unavailable)",requestedPerson))', page)
                self.assertIn('"bucket": "Gallery"', page)

    def test_closest_other_uses_each_photo_vector_and_skips_other_sides(self):
        photo = SimpleNamespace(
            usable=lambda min_face: min_face == 60,
            vec=np.array([1.0, 0.0]),
        )
        centroids = {
            "Prospects/Sophie": np.array([1.0, 0.0]),
            "Angels/Angelica": np.array([0.8, 0.6]),
            "Prospects/Ruby": np.array([0.6, 0.8]),
            "Artists/Studio/Person": np.array([1.0, 0.0]),
        }

        self.assertEqual(
            review_gallery.closest_other(photo, "Prospects/Sophie", centroids, 60),
            "Angels/Angelica (0.80)",
        )
        self.assertEqual(
            review_gallery.closest_other(photo, "Prospects/Sophie", centroids, 80),
            "",
        )

    def test_render_uses_supplied_category_policy(self):
        policy = copy.deepcopy(review_gallery.default_policy())
        policy["categoryOrder"].insert(3, "Demons")
        policy["categoryPolicies"]["Demons"] = copy.deepcopy(
            policy["categoryPolicies"]["Prospects"]
        )

        page = review_gallery.render_html([], "now", policy=policy)

        self.assertIn('"Demons"', page)
        self.assertIn('id="category-order"', page)

    def test_three_photo_matches_are_score_ranked_bounded_and_deterministic(self):
        photo = SimpleNamespace(usable=lambda minimum: minimum == 60, vec=np.array([1., 0.]))
        vectors = {
            "Prospects/Self": np.array([1., 0.]),
            "Models/Beth": np.array([.8, .6]),
            "Angels/Alice": np.array([.8, .6]),
            "Potentials/Cara": np.array([.7, np.sqrt(.51)]),
            "Sisters/Dana": np.array([.6, .8]),
            "Artists/Studio/Other": np.array([1., 0.]),
        }
        matches = review_gallery.closest_matches(photo, "Prospects/Self", vectors, 60)
        self.assertEqual([row["folder"] for row in matches], [
            "Angels/Alice", "Models/Beth", "Potentials/Cara",
        ])
        self.assertEqual(matches[0], {
            "folder": "Angels/Alice", "category": "Angels", "name": "Alice", "score": .8,
        })
        self.assertEqual(review_gallery.closest_matches(photo, "Prospects/Self", vectors, 80), [])
        page = review_gallery.render_html([{
            "folder": "Prospects/Self", "group": "Prospects", "bucket": "Review",
            "closestMatches": matches,
        }], "now")
        data = json.loads(page.split('<script id="review-data" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(data[0]["closestMatches"], matches)
        self.assertIn("recalculated similarity, not the saved routing decision", page)

    def test_review_explains_approval_protection_and_policy_core_eligibility(self):
        policy = review_gallery.default_policy()["categoryPolicies"]["Angels"]
        context = review_gallery.score_context(
            SimpleNamespace(usable=lambda _: True, px=100, faces=1),
            bucket="Review", core_size=4, core_mode="trusted", core_member=False,
            sufficient=True, min_face=60, group="Angels", keep=.3, odd=.15,
            category_policy=policy,
        )
        details = "\n".join(context["details"])
        self.assertIn("changes location only", details)
        self.assertIn("Protect photo does not approve a Review photo", details)
        self.assertIn("unless it is also a valid anchor", details)
        self.assertIn(f"{policy['identityCoreMinimumSimilarity']:.2f} similarity threshold", details)
        self.assertIn("not the displayed Review score alone", details)
        self.assertFalse(context["coreMember"])

    def test_primary_reference_prefers_workflow_anchor_core_then_best_scored(self):
        def item(folder, name, *, score, bucket="Gallery", selected=False, anchor=False, state="Consistent"):
            return {
                "folder": folder,
                "name": name,
                "score": score,
                "bucket": bucket,
                "workflowSelected": selected,
                "identityAnchor": anchor,
                "state": state,
                "primaryReference": False,
                "referenceLabel": "",
            }

        items = [
            item("Prospects/Workflow", "gallery.jpg", score=0.9),
            item("Prospects/Workflow", "workflow.jpg", score=-0.5, bucket="Review", selected=True),
            item("Prospects/Anchor", "anchor-low.jpg", score=0.3, anchor=True),
            item("Prospects/Anchor", "anchor-high.jpg", score=0.7, anchor=True),
            item("Prospects/Core", "core-low.jpg", score=0.2, state="Core member"),
            item("Prospects/Core", "core-high.jpg", score=0.8, state="Core member"),
            item("Prospects/Provisional", "best.jpg", score=0.1),
            item("Prospects/Provisional", "outlier.jpg", score=-0.5),
            item("Prospects/Unscored", "unknown.jpg", score=None),
        ]
        review_gallery.assign_primary_references(items)
        references = [entry for entry in items if entry["primaryReference"]]
        self.assertEqual(
            {entry["folder"]: entry["name"] for entry in references},
            {
                "Prospects/Workflow": "workflow.jpg",
                "Prospects/Anchor": "anchor-high.jpg",
                "Prospects/Core": "core-high.jpg",
                "Prospects/Provisional": "best.jpg",
            },
        )
        self.assertEqual(
            {entry["referenceLabel"] for entry in references},
            {
                "Workflow-selected photo",
                "User-confirmed identity anchor",
                "Score-ranked provisional core member",
                "Score-ranked reference · provisional, not confirmed",
            },
        )

    def test_actions_are_location_aware_and_manifest_schema_is_versioned(self):
        gallery = review_gallery.action_options("Gallery", "photo:image_123")
        self.assertEqual(
            [action for action, _label in gallery],
            ["anchor-added", "photo-protected", "sent-to-review", "rejected-to-various", "match-accepted", "photo-retired", "photo-junked"],
        )
        review = review_gallery.action_options("Review", "photo:image_123", protected=True)
        self.assertEqual(
            [action for action, _label in review],
            ["photo-unprotected", "rejected-to-various", "review-approved"],
        )
        self.assertEqual(
            review_gallery.action_options("Gallery", "photo:image_123", stageable=False),
            [],
        )
        self.assertIn(
            ("workflow-photo-selected", "Select as workflow photo"),
            review_gallery.action_options(
                "Gallery", "photo:image_123", workflow_photo=True
            ),
        )
        self.assertTrue(review_gallery.action_folder_supported("Prospects/Sophie"))
        self.assertTrue(review_gallery.action_folder_supported("Artists/Example/Person"))
        self.assertTrue(review_gallery.action_folder_supported("Models/Legacy"))
        schema_path = review_gallery.ROOT / "data/art/_schema/likeness-action-manifest.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        validator = Draft7Validator(schema)
        manifest = {
            "manifestVersion": 1,
            "generatedAt": "2026-10-20T12:00:00Z",
            "source": "people-gallery-review",
            "actions": [{
                "type": "sent-to-review",
                "photoId": "photo:image_123",
                "contentSha256": "a" * 64,
                "sourceBucket": "Gallery",
                "personFolder": "Prospects/Sophie",
                "personId": "person_" + "b" * 32,
            }],
        }
        self.assertEqual(list(validator.iter_errors(manifest)), [])
        manifest["actions"][0]["sourceBucket"] = "Review"
        self.assertTrue(list(validator.iter_errors(manifest)))
        manifest["actions"][0]["sourceBucket"] = "Gallery"
        manifest["actions"][0]["contentSha256"] = "stale"
        self.assertTrue(list(validator.iter_errors(manifest)))

    def test_collection_scores_review_against_gallery_without_including_it(self):
        self._check_review_collection(new_arrival=False)

    def test_new_arrival_does_not_influence_regrouped_review_cores(self):
        self._check_review_collection(new_arrival=True)

    def test_collection_labels_deferred_gallery_measurement(self):
        self._check_review_collection(new_arrival=False, deferred=True)

    def test_single_photo_identity_is_labelled_not_yet_scoreable(self):
        # Items (c, e): a one-photo Potential has no leave-one-out score yet.
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "Potentials" / "Solo"
            gallery_dir = folder / "gallery"
            gallery_dir.mkdir(parents=True)
            path = gallery_dir / "solo_image_777777.jpg"
            path.write_bytes(b"single photo")
            photo = likeness.Photo(path, "Potentials", "Solo", path.name, {"faces": 1, "px": 100, "v": [1., 0.]})
            photo.vec = likeness.nz(photo.raw)

            class Cache:
                emb = {}

                def sha(self, _path):
                    return "single-content"

                def save(self):
                    return None

            space = SimpleNamespace(photos=[photo], mean=np.zeros(2), ranking=lambda *_a, **_k: [])
            with mock.patch.object(likeness, "library_people", return_value=[("Potentials/Solo", folder)]), \
                    mock.patch.object(likeness, "status_of", return_value="Potentials"), \
                    mock.patch.object(likeness, "cleanup_hold", return_value=set()), \
                    mock.patch.object(review_gallery, "closest_other", return_value=None), \
                    mock.patch.object(review_gallery.originals, "images",
                                      side_effect=lambda directory: [path] if directory == gallery_dir else []):
                items, _warnings = review_gallery.collect_items(
                    {}, {"minFace": 60, "odd": .15, "mixed": []}, pathlib.Path(tmp), Cache(), space,
                    {"schemaVersion": 1, "people": {}, "photos": {}, "actions": []},
                    embed=lambda _path: {"faces": 1, "px": 100, "v": [1., 0.]},
                )
            item = next(item for item in items if item["bucket"] == "Gallery")
            self.assertIsNone(item["score"])
            self.assertEqual(item["state"], "Single photo")
            self.assertIn("single photo – not yet scoreable", item["reason"])
            self.assertTrue(item["scoreContext"]["singlePhoto"])
            self.assertIn("single photo – not yet scoreable", item["scoreDetails"][0])
            page = review_gallery.render_html(
                [{key: value for key, value in entry.items() if not key.startswith("_")} for entry in items], "now",
            )
            self.assertIn('r.scoreContext?.singlePhoto?"single photo – not yet scoreable":"not scored"', page)

    def _check_review_collection(self, *, new_arrival, deferred=False):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "Prospects" / "Sophie"
            gallery_dir, review_dir = folder / "gallery", folder / "review"
            gallery_dir.mkdir(parents=True)
            review_dir.mkdir()
            gallery_paths = [gallery_dir / f"sophie_image_{n}.jpg" for n in (111111, 222222, 333333)]
            review_path = review_dir / "sophie_image_444444.jpg"
            for path in gallery_paths + [review_path]:
                path.write_bytes(b"test photo")

            def photo(path, vector):
                record = {"faces": 1, "px": 100, "v": vector}
                return likeness.Photo(path, "Prospects", "Sophie", path.name, record)

            active = [
                photo(gallery_paths[0], [1.0, 0.0]),
                photo(gallery_paths[1], [0.99, 0.01]),
                photo(gallery_paths[2], [0.98, 0.02]),
            ]
            for item in active:
                item.vec = likeness.nz(item.raw)
            if deferred:
                path = gallery_dir / "sophie_image_555555.jpg"
                path.write_bytes(b"deferred photo")
                gallery_paths.append(path)
                active.append(likeness.Photo(
                    path, "Prospects", "Sophie", path.name,
                    {"faces": -1, "normalDeferredMeasurement": True},
                ))

            class Cache:
                def __init__(self):
                    self.emb = {}
                    self.saved = 0

                def sha(self, _path):
                    return "review-content"

                def save(self):
                    self.saved += 1

            cache = Cache()
            space = SimpleNamespace(
                photos=active,
                mean=np.zeros(2),
                ranking=lambda *_args, **_kwargs: [],
            )
            cfg = {"photos": {"Sophie": gallery_paths[0].name}}
            settings = {"minFace": 60, "odd": 0.15, "mixed": []}
            anchor_id = "photo:image_222222"
            group_id = "group_" + "a" * 32
            data = {
                "photoGroups": {group_id: {"name": "Appearance", "sourcePersonIds": ["person_old"]}},
                "people": {
                    "person_test": {
                        "id": "person_test",
                        "folder": "Prospects/Sophie",
                        "displayName": "Sophie",
                        "identityAnchors": [anchor_id],
                    }
                },
                "photos": {
                    "photo:image_111111": {
                        "contentSha256": hashlib.sha256(gallery_paths[0].read_bytes()).hexdigest(),
                        "protected": False,
                        "membership": {"groupId": group_id, "status": "supported", "coreUse": True},
                    },
                    anchor_id: {
                        "contentSha256": hashlib.sha256(gallery_paths[1].read_bytes()).hexdigest(),
                        "protected": False,
                        "membership": {"groupId": group_id, "status": "tentative",
                                       "coreUse": False, "reason": "reviewed"},
                    },
                    "photo:image_444444": {
                        "contentSha256": hashlib.sha256(review_path.read_bytes()).hexdigest(),
                        "protected": False,
                        "membership": {"groupId": group_id, "status": "tentative",
                                       "coreUse": False, "reason": "hold"},
                    }
                },
            }
            if not new_arrival:
                data["photos"]["photo:image_333333"] = {
                    "contentSha256": hashlib.sha256(gallery_paths[2].read_bytes()).hexdigest(),
                    "protected": False,
                    "membership": {"groupId": group_id, "status": "supported", "coreUse": True},
                }
            if deferred:
                data["photos"]["photo:image_555555"] = {
                    "contentSha256": hashlib.sha256(gallery_paths[3].read_bytes()).hexdigest(),
                    "protected": False,
                    "membership": {"groupId": group_id, "status": "supported", "coreUse": True},
                }
            original_data = json.loads(json.dumps(data))
            embedding = lambda _path: {"faces": 1, "px": 100, "v": [-1.0, 0.0]}
            with mock.patch.object(
                likeness, "library_people", return_value=[("Prospects/Sophie", folder)]
            ), mock.patch.object(
                likeness, "status_of", return_value="Prospects"
            ), mock.patch.object(
                likeness, "cleanup_hold", return_value=set()
            ), mock.patch.object(
                review_gallery,
                "closest_other",
                return_value="Angels/Camaris (0.46)",
            ), mock.patch.object(
                review_gallery.originals,
                "images",
                side_effect=lambda path: gallery_paths if path == gallery_dir else [review_path],
            ), mock.patch.object(
                review_gallery, "audit_person", wraps=review_gallery.audit_person,
            ) as audit:
                items, _warnings = review_gallery.collect_items(
                    cfg, settings, pathlib.Path(tmp), cache, space, data, embed=embedding
                )

            review_item = next(item for item in items if item["bucket"] == "Review")
            gallery_item = next(item for item in items if item["bucket"] == "Gallery")
            selected_item = next(item for item in items if item["name"] == gallery_paths[0].name)
            anchor_item = next(item for item in items if item["name"] == gallery_paths[1].name)
            arrival_item = next(item for item in items if item["name"] == gallery_paths[2].name)
            if deferred:
                deferred_item = next(item for item in items if item["name"] == gallery_paths[3].name)
                self.assertIsNone(deferred_item["score"])
                self.assertEqual(deferred_item["reason"], "Face measurement deferred; no inference was run")
                self.assertTrue(any("Measurement unavailable:" in detail
                                    for detail in deferred_item["scoreDetails"]))
            self.assertEqual(len(audit.call_args_list), 2)
            for call in audit.call_args_list:
                self.assertEqual("photo:image_333333" in call.kwargs["excluded_ids"], new_arrival)
            self.assertEqual(arrival_item["membershipExcluded"], new_arrival)
            self.assertEqual(arrival_item["scoreContext"]["coreMember"], not new_arrival)
            self.assertEqual(anchor_item["appearance"]["group"]["name"], "Appearance")
            self.assertEqual(review_item["appearance"]["membership"]["reason"], "hold")
            self.assertEqual(review_item["state"], "Review")
            self.assertLess(review_item["score"], 0)
            self.assertIn("never enters its core", review_item["reason"])
            self.assertEqual(review_item["photoId"], "photo:image_444444")
            self.assertEqual(review_item["personId"], "person_test")
            self.assertEqual(review_item["scoreContext"]["facePixels"], 100)
            self.assertEqual(review_item["scoreContext"]["coreSize"], 1 if new_arrival else 2)
            self.assertFalse(review_item["scoreContext"]["coreMember"])
            self.assertEqual(review_item["best_other"], "Angels/Camaris (0.46)")
            self.assertEqual(gallery_item["best_other"], "Angels/Camaris (0.46)")
            self.assertTrue(any("Review photos are excluded from the core" in detail
                                for detail in review_item["scoreDetails"]))
            self.assertEqual(
                review_item["contentSha256"],
                hashlib.sha256(review_path.read_bytes()).hexdigest(),
            )
            self.assertEqual(len(gallery_item["contentSha256"]), 64)
            self.assertTrue(selected_item["workflowSelected"])
            self.assertTrue(selected_item["primaryReference"])
            self.assertEqual(selected_item["referenceLabel"], "Workflow-selected photo")
            self.assertFalse(anchor_item["identityAnchor"])
            self.assertEqual(anchor_item["state"], "Excluded from core")
            self.assertTrue(anchor_item["membershipExcluded"])
            self.assertFalse(anchor_item["primaryReference"])
            self.assertFalse(review_item["identityAnchor"])
            self.assertEqual(data, original_data)
            self.assertTrue(all(path.read_bytes() == b"test photo" for path in gallery_paths[:3] + [review_path]))
            if deferred:
                self.assertEqual(gallery_paths[3].read_bytes(), b"deferred photo")
            self.assertTrue(review_item["stageable"])
            self.assertEqual(
                [action for action, _label in review_item["stageOptions"]],
                ["photo-protected", "rejected-to-various", "review-approved", "match-rejected", "match-accepted", "photo-retired", "photo-junked"],
            )
            self.assertEqual(cache.saved, 1)

    def test_closest_other_uses_each_photo_vector_and_excludes_ineligible_sources(self):
        photo = SimpleNamespace(
            usable=lambda min_face: min_face == 60,
            vec=np.array([1.0, 0.0]),
        )
        centroids = {
            "Prospects/Sophie": np.array([1.0, 0.0]),
            "Angels/Angelica": np.array([0.8, 0.6]),
            "Prospects/Ruby": np.array([0.6, 0.8]),
            "Artists/Studio/Person": np.array([1.0, 0.0]),
        }

        self.assertEqual(
            review_gallery.closest_other(photo, "Prospects/Sophie", centroids, 60),
            "Angels/Angelica (0.80)",
        )
        self.assertEqual(
            review_gallery.closest_other(photo, "Prospects/Sophie", centroids, 80),
            "",
        )

    def test_render_is_local_lazy_filtered_and_bounded(self):
        items = [
            {
                "folder": f"Prospects/Person {index}",
                "group": "Prospects",
                "bucket": "Review" if index % 2 else "Gallery",
                "name": f"photo_{index}.jpg",
                "score": index / 1000,
                "state": "Review" if index % 2 else "Core member",
                "comparison": "provisional core",
                "reason": "report only",
                "best_other": "",
                "thumbnail": f"people_gallery_review_files/{index}.jpg",
                "href": f"file:///C:/library/photo_{index}.jpg",
            }
            for index in range(205)
        ]
        page = review_gallery.render_html(items, "now")
        self.assertIn('class="page-header"', page)
        self.assertIn('class="header-side"', page)
        self.assertIn('class="score-legend"', page)
        self.assertIn("205 photos", page)
        self.assertIn("pageSize=100", page)
        self.assertIn('image.loading="lazy"', page)
        self.assertIn('id="bucket"', page)
        self.assertIn('id="mode"', page)
        self.assertIn('id="person"', page)
        self.assertIn('id="group"', page)
        self.assertIn('id="card-size"', page)
        self.assertIn('id="framing"', page)
        self.assertIn('class="filter-controls"', page)
        self.assertIn('class="search-control"', page)
        self.assertIn('placeholder="folder, filename, reason, closest identity"', page)
        self.assertIn('class="filter-options"', page)
        self.assertIn('class="sort-controls"', page)
        self.assertIn('<span class="count" id="count"></span>', page)
        self.assertLess(page.index('<span class="count" id="count"></span>'), page.index(">Order <select"))
        self.assertLess(page.index(">Order <select"), page.index("Low-score cutoff"))
        self.assertIn("function fillPeople()", page)
        self.assertIn('new URLSearchParams(location.search).get("person")', page)
        self.assertIn('option value="identity">Core identity first', page)
        self.assertIn('option value="high">Highest identity score', page)
        self.assertIn('fill(group,categoryOrder.filter', page)
        self.assertIn('new Map(categoryOrder.map', page)
        self.assertIn("const folderOrder=new Map()", page)
        self.assertIn("image.dataset.head=r.thumbnailHead", page)
        self.assertIn("photo-grid", page)
        self.assertIn('id="score-ceiling"', page)
        self.assertIn("function groupCards(items)", page)
        self.assertIn("function primaryFor(folder)", page)
        self.assertIn("if(reference) {", page)
        self.assertIn("referencePanel.append(card(reference,true))", page)
        self.assertIn('sort.value==="high" ? b.score-a.score : a.score-b.score', page)
        self.assertIn('mode.value==="review"', page)
        self.assertIn('mode.value==="low"', page)
        self.assertIn('option value="review">Review queue', page)
        self.assertIn('option value="low">Low scores', page)
        self.assertIn('id="download"', page)
        self.assertIn("manifestVersion:1", page)
        self.assertIn("contentSha256:record.contentSha256", page)
        self.assertIn("file:///C:/library/photo_0.jpg", page)
        self.assertNotIn("https://", page)
        self.assertNotIn("data:image", page)
        self.assertIn("205", page)

    def test_review_search_finds_displayed_closest_identities(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is required to exercise the generated search function")
        script = review_gallery.SCRIPT
        start = script.index("function rivalEvidence(")
        end = script.index("\n}", script.index("function matchesQuery(")) + 2
        search = script[start:end]
        cases = [
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "closestMatches": [{"folder": "Angels/Sammara", "category": "Angels",
                                  "name": "Sammara", "score": .42}]}, "SAMMARA", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "best_other": "Sisters/Draknara (0.4)"}, "draknara", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review"}, "noelle", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "closestMatches": [], "best_other": ""}, "missing", False],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "appearance": {"membership": {"assignmentEvidence": {"trustedCoreConflict": {
                  "scores": {"Models/Noelle": .2, "Models/Hidden Rival": .4}, "reason": "conflict",
              }}}}}, "protected core conflict", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "appearance": {"membership": {"assignmentEvidence": {"trustedCoreConflict": {
                  "scores": {"Models/Noelle": .2, "Models/Hidden Rival": .4}, "reason": "conflict",
              }}}}}, "hidden rival", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "appearance": {"membership": {"assignmentEvidence": {"trustedRivalFlag": {
                  "scores": {"Models/Noelle": .02, "Models/Flagged Rival": .4}, "reason": "flag",
              }}}}}, "rival conflict", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "appearance": {"membership": {"assignmentEvidence": {"trustedRivalFlag": {
                  "scores": {"Models/Noelle": .02, "Models/Flagged Rival": .4}, "reason": "flag",
              }}}}}, "flagged rival", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "appearance": {"membership": {"assignmentEvidence": {"trustedRivalMove": {
                  "scores": {"Models/Old": .3, "Models/Noelle": .6}, "reason": "moved",
              }}}}}, "moved to green rival", True],
            [{"folder": "Models/Noelle", "name": "photo.jpg", "reason": "review",
              "closestMatches": [{"folder": "Angels/Sammara", "category": "Angels",
                                  "name": "Sammara", "score": .42}],
              "best_other": "Hidden fallback"}, "hidden fallback", False],
        ]
        program = search + """
const cases=JSON.parse(require("fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(cases.map(([record, query])=>matchesQuery(record,query.toLocaleLowerCase()))));
"""
        result = subprocess.run([node, "-e", program], input=json.dumps(cases),
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), [case[2] for case in cases])
        self.assertIn("(!person.value||r.folder===person.value)", script)
        self.assertIn("matchesQuery(r,q)", script)

    def test_render_shows_deduplicated_person_classification_and_full_rankings(self):
        item = {
            "folder": "Models/Freya",
            "group": "Models",
            "bucket": "Gallery",
            "name": "freya.jpg",
            "photoId": "photo:image_123",
            "personId": "person_123",
            "identityProtected": True,
            "score": 0.8,
            "scoreContext": {
                "coreSize": 4,
                "coreMode": "provisional",
                "coreMember": True,
                "facePixels": 120,
                "faceCount": 1,
            },
            "scoreDetails": [
                "Face gate: 60px minimum; this image has a 120px face and 1 detected face(s).",
                "Score method: leave this photo out when it is a core member.",
            ],
            "state": "Core member",
            "comparison": "provisional core",
            "reason": "consistent",
            "best_other": "",
            "identityMatches": [
                {"key": "Angels/Camaris", "category": "Angels", "name": "Camaris", "score": 0.51},
            ],
            "thumbnail": "people_gallery_review_files/freya.jpg",
            "href": "file:///C:/library/freya.jpg",
        }

        page = review_gallery.render_html([item], "now")

        self.assertIn('id="people-data"', page)
        self.assertIn('"Models/Freya"', page)
        self.assertIn("category-models", page)
        self.assertIn("Full library likeness rankings", page)
        self.assertIn('"identityProtected": true', page)
        self.assertIn('badge-protected-identity', page)
        self.assertIn("score-yellow", page)
        self.assertIn("Closest by category:", page)
        self.assertIn('link.href="people_gallery_review.html?"+query.toString()', page)
        self.assertIn('["Sisters", "Angels", "Models", "Prospects", "Potentials", "Artists"]', page)
        self.assertIn('r.photoId.replace(/^photo:/,"").replace(/^image_/,"")', page)
        self.assertIn('r.personId||(r.folder==="Various"?"unassigned (Various hold)":"not catalogued")', page)
        self.assertIn("Core size: \"+r.scoreContext.coreSize+\" photos", page)
        self.assertIn('provisional · no trusted anchors', page)
        self.assertIn('r.folder.split("/").slice(1).join("/")', page)
        self.assertIn('r.bucket==="Gallery"?"Gallery photo":"Review photo"', page)
        self.assertIn('faceLink.title="Open face crop"', page)
        self.assertIn('summary.textContent="Scoring & action details"', page)
        self.assertIn('list.className="detail-list"', page)
        self.assertNotIn('r.scoreContext.coreMember?" · in core"', page)
        self.assertIn("Scoring & action details", page)

    def test_generated_review_data_drives_tentative_cast_admission_details(self):
        items = []
        for photo_id, mode, score, margin, alternative_folder, alternative_score in (
            ("optimistic", "optimistic-gallery", 0.74, 0.08, "Angels/Rival & One", 0.66),
            ("ambiguous", "ambiguous-review", 0.51, 0.02, "Sisters/Other", 0.49),
        ):
            items.append({
                "folder": "Sisters/Primary",
                "group": "Sisters",
                "bucket": "Review" if mode == "ambiguous-review" else "Gallery",
                "name": photo_id + ".jpg",
                "score": score,
                "state": "Review" if mode == "ambiguous-review" else "Core member",
                "comparison": "provisional core",
                "reason": "selected cast candidate",
                "best_other": "",
                "thumbnail": f"people_gallery_review_files/{photo_id}.jpg",
                "href": "file:///C:/library/" + photo_id + ".jpg",
                "appearance": {"membership": {
                    "status": "tentative", "coreUse": False, "reason": "provisional",
                    "assignmentDisposition": "provisional",
                    "assignmentEvidence": {"castAdmission": {
                        "mode": mode, "winner": "Sisters/Primary",
                        "score": score, "margin": margin,
                        "alternatives": [{"folder": alternative_folder, "score": alternative_score}],
                        "closePairs": [],
                    }},
                }},
            })

        page = review_gallery.render_html(items, "now")
        payload = page.split('<script id="review-data" type="application/json">', 1)[1]
        generated_items = json.loads(payload.split("</script>", 1)[0])
        self.assertEqual(
            [item["appearance"]["membership"]["assignmentEvidence"]["castAdmission"]["mode"]
             for item in generated_items],
            ["optimistic-gallery", "ambiguous-review"],
        )

        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is required to exercise generated assignment rendering data")
        script = review_gallery.SCRIPT
        start = script.index("function assignmentSummary(")
        end = script.index("\n}", start) + 2
        summary_function = script[start:end]
        program = summary_function + """
const items=JSON.parse(require("fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(items.map(item=>assignmentSummary(item))));
"""
        result = subprocess.run(
            [node, "-e", program], input=json.dumps(generated_items),
            capture_output=True, text=True, check=True,
        )
        summaries = json.loads(result.stdout)
        self.assertEqual([summary["label"] for summary in summaries], [
            "High rival / unconfirmed", "Tentative / ambiguous review",
        ])
        self.assertEqual([summary["articleClass"] for summary in summaries], [
            "optimistic-membership", "ambiguous-review",
        ])
        self.assertEqual([summary["badgeClass"] for summary in summaries], [
            "badge-optimistic-membership", "badge-ambiguous-review",
        ])
        self.assertEqual([summary["score"] for summary in summaries], ["0.74", "0.51"])
        self.assertEqual([summary["margin"] for summary in summaries], ["0.08", "0.02"])
        self.assertEqual([summary["winner"] for summary in summaries], [
            "Sisters/Primary", "Sisters/Primary",
        ])
        self.assertEqual([summary["alternatives"][0]["score"] for summary in summaries], [
            "0.66", "0.49",
        ])
        self.assertEqual([summary["alternatives"][0]["folder"] for summary in summaries], [
            "Angels/Rival & One", "Sisters/Other",
        ])
        self.assertIn("not core-authoritative, and not protected", summaries[0]["explanation"])
        self.assertIn("never a core/reference vote", summaries[1]["explanation"])

    def test_render_preserves_protected_conflict_scores_for_gallery(self):
        conflict = {
            "homeFolder": "Models/Home", "scores": {"Models/Home": .229, "Models/Rival": .335},
            "referenceVersion": "a" * 64, "reason": "rival needs review",
        }
        item = {
            "folder": "Models/Home", "group": "Models", "bucket": "Gallery", "name": "photo.jpg",
            "photoId": "photo:image_123", "score": .229, "state": "Core member",
            "comparison": "own core", "reason": "protected", "best_other": "",
            "thumbnail": "photo.jpg", "href": "file:///C:/library/photo.jpg",
            "appearance": {"membership": {
                "status": "supported", "coreUse": True,
                "assignmentEvidence": {"trustedCoreConflict": conflict},
            }, "group": {}, "label": "Primary photos"},
        }
        page = review_gallery.render_html([item], "now")
        payload = page.split('<script id="review-data" type="application/json">', 1)[1]
        generated = json.loads(payload.split("</script>", 1)[0])
        self.assertEqual(generated[0]["appearance"]["membership"]["assignmentEvidence"]
                         ["trustedCoreConflict"], conflict)
        self.assertIn("Protected core conflict · saved intake evidence", page)
        self.assertIn('folder===conflict.homeFolder?" · supplied identity":" · rival"', page)

    def test_conflict_display_shows_top_five_plus_lower_supplied_identity(self):
        from tools.art.likeness_library import normal_finish
        scores = {f"Models/R{index}": .5 - index / 100 for index in range(7)}
        cases = [
            {"homeFolder": "Models/Home", "scores": {**scores, "Models/Home": .1}},
            {"homeFolder": "Models/R2", "scores": scores},
            {"homeFolder": "Models/Home", "scores": {"Models/Home": .2, "Models/B": .3, "Models/A": .3}},
        ]
        expected = [
            [[f"Models/R{index}", .5 - index / 100] for index in range(5)] + [["Models/Home", .1]],
            [[f"Models/R{index}", .5 - index / 100] for index in range(5)],
            [["Models/A", .3], ["Models/B", .3], ["Models/Home", .2]],
        ]
        self.assertEqual([[list(row) for row in normal_finish.conflict_rows(case)] for case in cases], expected)
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is required to exercise the generated conflict display")
        script = review_gallery.SCRIPT
        start = script.index("function conflictRows(")
        program = script[start:script.index("\n}", start) + 2] + """
const cases=JSON.parse(require("fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(cases.map(conflictRows)));
"""
        result = subprocess.run([node, "-e", program], input=json.dumps(cases),
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), expected)

    def test_review_category_hierarchy_is_shared_by_sections_and_rankings(self):
        self.assertEqual(
            review_gallery.SECTIONS,
            ("Sisters", "Angels", "Models", "Prospects", "Potentials", "Artists"),
        )
        self.assertEqual(review_gallery.GROUP_ORDER, review_gallery.SECTIONS)
        self.assertEqual(score_band(0.55), "green")
        self.assertEqual(score_band(0.30), "yellow")
        self.assertEqual(score_band(0.15), "orange")
        self.assertEqual(score_band(0.149), "red")

    def test_render_escapes_untrusted_photo_and_warning_text(self):
        item = {
            "folder": "Prospects/Sophie",
            "group": "Prospects",
            "bucket": "Gallery",
            "name": "</script><script>alert(1)</script>",
            "score": None,
            "state": "Unscored",
            "comparison": "none",
            "reason": "safe",
            "best_other": "",
            "thumbnail": "people_gallery_review_files/photo.jpg",
            "href": "file:///C:/photo.jpg",
        }
        page = review_gallery.render_html([item], "now", ["<img src=x onerror=alert(1)>"])
        self.assertNotIn("</script><script>alert(1)", page)
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", page)

    def test_thumbnail_cache_reuses_derivative_by_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            from likeness_library import derivatives, verification_reads
            source = pathlib.Path(tmp) / "Person" / "gallery" / "photo.jpg"
            source.parent.mkdir(parents=True)
            Image.new("RGB", (800, 1000), "white").save(source)
            photo = SimpleNamespace(sha="abc123", path=source, box=(0.3, 0.2, 0.25, 0.25))
            derivatives.maintain(source, photo.box, 250, apply=True)
            item = {
                "folder": "Prospects/Sophie",
                "group": "Prospects",
                "bucket": "Gallery",
                "name": source.name,
                "score": 0.9,
                "state": "Core member",
                "comparison": "provisional core",
                "reason": "consistent",
                "best_other": "",
                "_photo": photo,
            }
            out = pathlib.Path(tmp) / "report"
            first, _ = review_gallery.write_thumbnails([item], out)
            before = {path.name: path.read_bytes()
                      for path in (out / "people_gallery_review_files").glob("*.jpg")}
            with verification_reads.session(pathlib.Path(tmp)):
                second, _ = review_gallery.write_thumbnails([item], out)
            self.assertEqual(first, second)
            self.assertEqual(before, {path.name: path.read_bytes()
                                     for path in (out / "people_gallery_review_files").glob("*.jpg")})
            self.assertEqual(first[0]["thumbnail"], second[0]["thumbnail"])
            self.assertEqual(first[0]["thumbnailHead"], second[0]["thumbnailHead"])
            self.assertEqual(first[0]["thumbnailFace"], second[0]["thumbnailFace"])
            self.assertIn("photo_chest_", first[0]["thumbnail"])
            self.assertIn("photo_head_", first[0]["thumbnailHead"])
            self.assertIn("photo_face_", first[0]["thumbnailFace"])
            self.assertEqual(first[0]["derivativeDiagnostics"], [])
            self.assertEqual(len(list((out / "people_gallery_review_files").glob("*.jpg"))), 3)
            with Image.open(out / first[0]["thumbnailFace"]) as face:
                self.assertEqual(face.size, (320, 320))

    def test_failed_content_seal_does_not_publish_review_or_history(self):
        from likeness_library import verification_reads
        scratch = pathlib.Path(__file__).resolve().parents[4] / "tmp"
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            root = pathlib.Path(tmp)
            out = root / "_reports" / "library"
            out.mkdir(parents=True)
            report = out / "people_gallery_review.html"
            history = out / "intake_runs.html"
            report.write_bytes(b"existing review")
            history.write_bytes(b"existing history")
            native = root / "source.bin"
            native.write_bytes(b"original")
            cfg = {"storageRoots": {"reports": "_reports"}}
            index = SimpleNamespace(history_html=lambda: "new history")

            def mutate(_items, _out, _work):
                verification_reads.sha256(native)
                native.write_bytes(b"modified")
                return [], out / "people_gallery_review_files"

            with mock.patch.object(review_gallery.likeness, "build",
                                   return_value=(cfg, {}, root, None, None)), \
                    mock.patch.object(review_gallery.metadata, "load_catalog", return_value={}), \
                    mock.patch.object(review_gallery, "collect_items", return_value=([], [])), \
                    mock.patch.object(review_gallery.preparation_provenance, "build_index", return_value=index), \
                    mock.patch.object(review_gallery, "write_thumbnails", side_effect=mutate), \
                    self.assertRaisesRegex(ValueError, "content changed"):
                review_gallery.main(["--root", str(root)])
            self.assertEqual(report.read_bytes(), b"existing review")
            self.assertEqual(history.read_bytes(), b"existing history")


if __name__ == "__main__":
    unittest.main()
