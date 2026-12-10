"""Saved SIMPLE reports preserve source accounting without rerunning the pipeline."""
import contextlib
import copy
import hashlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.art.likeness_library import (
    actions, normal_recap, normal_transaction, policy, rebase_recap,
)


ROOT = pathlib.Path(__file__).resolve().parents[4]


class NormalRecapTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="normal-recap-", dir=scratch)
        self.addCleanup(temporary.cleanup)
        self.root = pathlib.Path(temporary.name)
        self.library = self.root / "_reports" / "library"
        self.library.mkdir(parents=True)
        self.report = self.root / "_reports" / "runs" / "run.json"
        self.report.parent.mkdir()
        self.a = "Angels/Ava/gallery/ava_image_1.jpg"
        self.b = "Various/gallery/image_2.jpg"
        self.target = "Models/Bea/gallery/bea_image_2.jpg"
        self.held = "Various/review/image_3.jpg"
        self.h1 = hashlib.sha256(b"original1").hexdigest()
        self.h2 = hashlib.sha256(b"original2").hexdigest()
        self.h3 = hashlib.sha256(b"original3").hexdigest()
        self.native = hashlib.sha256(b"prepared2").hexdigest()
        for name in (self.a, self.target, self.held):
            path = self.root / pathlib.PurePosixPath(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"not read by report rendering")
        for name in ("people_gallery.html",):
            (self.library / name).write_text("<html></html>", encoding="utf-8")
        self.thumb = self.library / "people_gallery_review_files" / "thumb.jpg"
        self.thumb.parent.mkdir()
        self.thumb.write_bytes(b"existing thumbnail")
        sources = [
            {"source": self.a, "sourceHash": self.h1, "photoId": "photo:image_1"},
            {"source": self.b, "sourceHash": self.h2, "photoId": "photo:image_2"},
            {"source": self.target, "sourceHash": self.h2, "photoId": "photo:image_2"},
            {"source": self.held, "sourceHash": self.h3, "photoId": "photo:image_3"},
        ]
        move = {"source": self.b, "destination": self.target, "sha256": self.h2,
                "photoId": "photo:image_2", "reason": "qualified admission"}
        self.receipt = {
            "kind": "normal-rebase-receipt", "schemaVersion": 1, "status": "applied",
            "root": str(self.root), "runId": "run1", "profile": "lean",
            "moves": [move], "sourceHashes": {r["source"]: r["sourceHash"] for r in sources},
            "publishedNative": [{"native": self.target, "sha256": self.native}],
            "plan": {
                "sourceRows": sources, "sourceHashes": {r["source"]: r["sourceHash"] for r in sources},
                "moves": [move], "exactAliasTargets": {self.target: {"source": self.b, "sha256": self.h2}},
                "frozenConsistencyCheck": {"passCount": 1, "lowMemberChecks": [{}, {}],
                                          "recommendations": [{"photoId": "photo:image_1",
                                                               "reason": "protected recommendation only"}]},
            },
        }
        self.records = [self.record(self.a, "photo:image_1", self.h1),
                        self.record(self.target, "photo:image_2", self.native),
                        self.record(self.held, "photo:image_3", self.h3)]
        self.save()

    def record(self, path, identifier, checksum):
        person, bucket = rebase_recap.person_and_bucket(path)
        return {
            "folder": person, "bucket": bucket.title(), "name": pathlib.PurePosixPath(path).name,
            "photoId": identifier, "contentSha256": checksum, "score": .1,
            "scoreContext": {"coreMember": False}, "identityProtected": True,
            "workflowSelected": True, "identityAnchor": False, "reason": "saved explanation",
            "comparison": "saved own core", "closestMatches": [{"folder": "Sisters/Sia", "score": .7}],
            "thumbnail": "people_gallery_review_files/thumb.jpg",
        }

    def save(self):
        self.report.write_text(json.dumps(self.receipt), encoding="utf-8")
        self.review = self.library / "people_gallery_review.html"
        self.review.write_text('<html><script id="review-data" type="application/json">'
                               + json.dumps(self.records) + "</script></html>", encoding="utf-8")

    def run_report(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return rebase_recap.main([str(self.report), *args])

    def test_saved_core_reconstruction_warning_is_visible_and_escaped(self):
        self.receipt["plan"]["coreDiagnostics"] = [
            "Prospects/Sophie: previously supported coreUse members omitted: orange<1>"
        ]
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "preview.html")
        self.assertIn("Reference reconstruction diagnostics", page)
        self.assertIn("orange&lt;1&gt;", page)
        self.assertNotIn("orange<1>", page)
        self.assertIn("not a change to catalogue membership", page)

    def test_preview_displays_bound_core_conflicts_and_disconnected_components(self):
        self.receipt.update(kind="normal-rebase-preview", status="preview", publishedNative=[])
        plan = self.receipt["plan"]
        plan["trustedSourceAssessmentPublicationBlocked"] = True
        plan["initialTrustedCoreContinuity"] = {
            "protectedPhotoIds": ["photo:image_1", "photo:image_3"],
            "lostPhotoIds": [],
            "conflictedPhotoIds": ["photo:image_1"],
            "disconnectedCoreGroups": {"Models/<Home>": [["photo:image_1"], ["photo:missing"]]},
        }
        plan["trustedSourceAssessment"] = [{
            "photoId": "photo:image_1", "sourceFolder": "Models/<Home>",
            "intakeCoreProtectionConflict": {
                "scores": {"Models/<Home>": .21, "Prospects/<Rival>": .31},
                "reason": "review <conflict>",
            },
        }]
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "preview.html")
        self.assertIn("2 initially supported voters protected", page)
        self.assertIn("later home 0.210, highest rival Prospects/&lt;Rival&gt; 0.310", page)
        self.assertIn("review &lt;conflict&gt;", page)
        self.assertIn("Models/&lt;Home&gt;: disconnected supported components", page)
        self.assertIn("does not prove different people", page)
        self.assertIn("photo:missing: source unavailable or ambiguous", page)
        self.assertIn("Angels/Ava/gallery/ava_image_1.jpg", page)

    def test_preview_photo_uses_existing_source_not_uninstalled_destination(self):
        source = self.root / pathlib.PurePosixPath(self.b)
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(b"preview source")
        self.receipt.update(kind="normal-rebase-preview", status="preview", publishedNative=[])
        self.receipt["plan"]["trustedSourceAssessmentPublicationBlocked"] = True
        self.save()
        data = normal_recap.collect(self.report)
        row = next(item for item in data["rows"] if item["source"] == self.b)
        with mock.patch.object(rebase_recap, "_file_verification",
                               side_effect=AssertionError("no native hash campaign")):
            thumb = rebase_recap._thumb(row, data, self.library)
            links = rebase_recap._destination_links(row, data, self.library)
            page = normal_recap.render(data, self.library / "preview.html")
        self.assertIn("Various/gallery/image_2.jpg", thumb)
        self.assertIn('target="_blank" rel="noopener noreferrer"', thumb)
        self.assertNotIn("Models/Bea/gallery/bea_image_2.jpg", thumb)
        self.assertIn("Source photo (not rehashed)", links)
        self.assertIn("publication blocked", page.lower())
        self.assertIn("<th>Provisional destination (publication blocked)</th>", page)
        self.assertIn("<th>Provisional change</th>", page)
        self.assertIn("not a publishable move plan", page)
        source.unlink()
        self.assertIn("Source photo unavailable", rebase_recap._thumb(row, data, self.library))
        self.assertNotIn("<a ", rebase_recap._destination_links(row, data, self.library))

    def test_blocked_preview_shows_approved_review_separately_from_placeholders(self):
        source = self.root / pathlib.PurePosixPath(self.b)
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(b"preview source")
        self.receipt.update(kind="normal-rebase-preview", status="preview", publishedNative=[])
        plan = self.receipt["plan"]
        plan["trustedSourceAssessmentPublicationBlocked"] = True
        plan["approvedTrustedReviewChoices"] = [{
            "photoId": "photo:image_2", "source": self.b, "sourceSha256": self.h2,
            "sourceFolder": "Models/Original", "approvedReviewDestination": "Prospects/<Bea>",
        }, {
            "photoId": "photo:image_3", "source": self.held, "sourceSha256": self.h1,
            "sourceFolder": "Models/Other", "approvedReviewDestination": "Models/Other",
        }]
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "preview.html")
        self.assertIn("Approved Review choices awaiting publication", page)
        self.assertIn("not installed or final moves", page)
        self.assertIn("Prospects/&lt;Bea&gt;/review", page)
        self.assertIn("Various/gallery/image_2.jpg", page)
        self.assertIn("Source unavailable or ambiguous", page)
        self.assertIn("Provisional destination (publication blocked)", page)
        data["trustedSourceAssessmentPublicationBlocked"] = False
        self.assertNotIn("Approved Review choices awaiting publication",
                         normal_recap.render(data, self.library / "preview.html"))

    def test_applied_photo_without_cached_thumbnail_links_current_native(self):
        data = normal_recap.collect(self.report)
        row = next(item for item in data["rows"] if item["source"] == self.a)
        row["preview"] = None
        thumb = rebase_recap._thumb(row, data, self.library)
        self.assertIn("Angels/Ava/gallery/ava_image_1.jpg", thumb)
        self.assertIn('target="_blank" rel="noopener noreferrer"', thumb)
        row["supersededVersion"] = True
        self.assertNotIn("<img", rebase_recap._thumb(row, data, self.library))
        links = rebase_recap._destination_links(row, data, self.library)
        self.assertIn("Superseded", links)
        self.assertNotIn("<a ", links)

    def test_older_preview_joint_evidence_is_noted_as_retired_not_rendered(self):
        self.receipt.update(kind="normal-rebase-preview", status="preview", publishedNative=[])
        self.receipt["plan"]["trustedSourceAssessmentPublicationBlocked"] = True
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "preview.html")
        self.assertNotIn("diagnostic retired", page)
        self.receipt["plan"]["trustedJointGroupingDiagnostic"] = {"status": "deferred"}
        self.receipt["plan"]["trustedJointGroupingEvidence"] = {
            "stabilizedRegrouping": {"dispositions": {"decisions": [
                {"photoId": "photo:image_1", "status": "hold", "reason": "old <evidence>"},
                {"photoId": "photo:image_1", "status": "hold"},
            ]}},
        }
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "preview.html")
        self.assertIn("Deep joint regrouping diagnostic retired", page)
        self.assertIn("Provisional destination (publication blocked)", page)
        self.assertNotIn("Joint diagnostic", page)
        self.assertNotIn("old &lt;evidence&gt;", page)
        self.assertFalse(hasattr(rebase_recap, "_joint_diagnostic_cell"))

    def test_preview_explains_current_red_candidate_without_claiming_release(self):
        data = {"trustedRedCandidates": {"photo:image_1": {
            "sourceFolder": "Prospects/<Home>", "ownScore": .087, "bestRivalScore": .2,
        }}, "trustedRedRoutingPreview": {"photo:image_1": {
            "destination": "Potentials/<Group>", "reason": "grouped <hypothesis>",
        }}}
        row = {"photoId": "photo:image_1"}
        rendered = rebase_recap._trusted_red_candidate_cell(row, data, {"photo:image_1": 1})
        self.assertIn("Prospects/&lt;Home&gt;", rendered)
        self.assertIn("0.087", rendered)
        self.assertIn("0.200", rendered)
        self.assertIn("does not release or route", rendered)
        self.assertIn("not the planned placement", rendered)
        self.assertIn("Potentials/&lt;Group&gt;", rendered)
        self.assertIn("grouped &lt;hypothesis&gt;", rendered)
        self.assertEqual(rebase_recap._trusted_red_candidate_cell(row, data, {"photo:image_1": 2}), "")

    def test_preview_distinguishes_blocked_red_diagnostic_from_evaluated(self):
        data = {"rows": [], "trustedRedCandidates": {}, "trustedRedAssessmentStatus": "blocked"}
        rendered = rebase_recap._all_rows(data, pathlib.Path("."))
        self.assertIn("assessment blocked", rendered)
        self.assertIn("does not mean there are no red photos", rendered)
        data["trustedRedAssessmentStatus"] = "evaluated"
        rendered = rebase_recap._all_rows(data, pathlib.Path("."))
        self.assertIn("0 met the diagnostic safeguards", rendered)
        self.assertIn("not a complete count", rendered)
        del data["trustedRedAssessmentStatus"]
        self.assertNotIn("Independent red", rebase_recap._all_rows(data, pathlib.Path(".")))

    def test_receipt_red_diagnostics_are_collected_and_rendered(self):
        self.receipt.update(kind="normal-rebase-preview", status="preview", publishedNative=[])
        evidence = {"photoId": "photo:image_1", "sourceFolder": "Prospects/<Home>",
                    "ownScore": .087, "bestRivalScore": .2}
        self.receipt["plan"]["trustedRedAssessmentStatus"] = "evaluated"
        self.receipt["plan"]["trustedRedCandidates"] = [evidence]
        self.save()
        data = normal_recap.collect(self.report)
        self.assertEqual(data["trustedRedCandidates"]["photo:image_1"], evidence)
        page = normal_recap.render(data, self.library / "preview.html")
        self.assertIn("Prospects/&lt;Home&gt;", page)
        self.assertIn("does not release or route", page)
        self.receipt["plan"]["trustedRedCandidates"].append(evidence)
        self.save()
        with self.assertRaisesRegex(ValueError, "duplicate trusted red candidate"):
            normal_recap.collect(self.report)

    def test_preview_shows_receipt_bound_selected_preparation_and_original(self):
        source = self.root / pathlib.PurePosixPath(self.b)
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(b"preview source")
        folder = self.root / "_reports" / "preparation"
        image = folder / "candidates" / "selected.png"
        image.parent.mkdir(parents=True)
        image.write_bytes(b"prepared")
        manifest = folder / "manifest.json"
        payload = json.dumps({"photos": [{
            "source": self.b, "sourceSha256": self.h2,
            "recommendation": {"use": "composition"},
            "variants": {"composition": {"path": "candidates/selected.png",
                                          "sha256": hashlib.sha256(b"prepared").hexdigest()}},
        }]}).encode()
        manifest.write_bytes(payload)
        self.receipt.update(kind="normal-rebase-preview", status="preview", publishedNative=[])
        self.receipt["plan"].update(preparationRoot=str(folder), preparationManifestSHA256=hashlib.sha256(payload).hexdigest())
        self.save()
        data = normal_recap.collect(self.report)
        row = next(item for item in data["rows"] if item["source"] == self.b)
        thumb = rebase_recap._thumb(row, data, self.library)
        self.assertIn("Various/gallery/image_2.jpg", thumb)
        self.assertIn("candidates/selected.png", thumb)
        self.assertIn("Selected preparation: composition", thumb)
        self.assertIn("not rehashed; not installed", thumb)
        out = self.library / "preview-with-preparation.html"
        self.assertEqual(self.run_report("--out", str(out), "--dry-run"), 0)
        self.assertFalse(out.exists())
        self.assertEqual(self.run_report("--out", str(out), "--apply"), 0)
        self.assertEqual(self.run_report("--out", str(out), "--check"), 0)
        assets = list((self.library / "preview-with-preparation-files").iterdir())
        self.assertEqual(len(assets), 1)
        self.assertEqual(assets[0].read_bytes(), b"prepared")
        assets[0].write_bytes(b"changed")
        self.assertEqual(self.run_report("--out", str(out), "--check"), 1)
        image.unlink()
        self.assertIn("Selected prepared photo unavailable", rebase_recap._thumb(row, data, self.library))
        manifest.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "manifest differs"):
            normal_recap.collect(self.report)

    def test_retirement_report_describes_reset_only_recovery(self):
        self.receipt["plan"]["disposableNoBackup"] = True
        self.receipt["plan"]["emptiedIdentityRetirement"] = {"folders": []}
        self.save()
        data = normal_recap.collect(self.report)
        section = normal_recap._retirement_section(data, self.library)
        self.assertIn("reset-only publication transaction", section)
        self.assertIn("requires a clean Sandbox reset", section)
        self.assertNotIn("recovery restores", section)

    def test_ordered_steps_show_measured_current_reuse_and_publication(self):
        names = [
            "source-inventory-and-sha256",
            "stable-id-normalization-and-version-selection",
            "accepted-profile-preparation",
            "source-bound-measurement-and-frozen-cores",
            "bounded-two-round-admission",
            "bound-admission-and-retained-member-check",
            "final-rival-family-viewer-publication",
        ]
        plan = self.receipt["plan"]
        plan["phaseLog"] = [
            {"phase": name, "status": "complete", "durationSeconds": index + .125}
            for index, name in enumerate(names)
        ]
        plan["phaseLog"][2]["timingScope"] = "current reuse verification"
        plan["phaseLog"][-1]["timingScope"] = "current transaction; excludes receipt and recap"
        admission = next(row for row in plan["phaseLog"] if row["phase"] == "bounded-two-round-admission")
        admission["steps"] = [
            {"step": "two-round admission", "durationSeconds": 12.34},
            {"step": "malformed", "durationSeconds": float("nan")},
        ]
        plan.update(sourceRowCount=4, preparationInputCount=3, candidateCount=2,
                    assignedCount=1, heldCount=1, preparationReusedFromPreview=True,
                    formationReplanPhaseLogs=[[
                        {"phase": "accepted-profile-preparation", "status": "complete", "durationSeconds": 500.0},
                        {"phase": "bounded-two-round-admission", "status": "complete", "durationSeconds": 6.5},
                        {"phase": "final-rival-family-viewer-publication", "status": "apply-only"},
                    ]])
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "recap.html")
        summary = page[page.index("Ordered processing summary"):page.index("Processing step details")]
        self.assertEqual([summary.index(name) for name in names], sorted(summary.index(name) for name in names))
        self.assertLess(page.index("Ordered processing summary"), page.index("<h2 id=flows>"))
        self.assertIn("6.125 seconds measured", page)
        self.assertIn("current reuse verification", page)
        self.assertIn("Historical preparation was reused; its duration is not measured by this run", page)
        self.assertIn("preparationInputCount: 3", page)
        self.assertIn("published moves: 1", page)
        self.assertIn("excludes receipt and recap", page)
        self.assertIn("Sub-steps (settle included): two-round admission 12.3s.", page)
        self.assertNotIn("malformed", page)
        self.assertIn("Category pass 1: 506.5 seconds measured, not counted above.", page)

    def test_legacy_and_incomplete_steps_never_invent_duration_or_publication(self):
        self.receipt["plan"]["phaseLog"] = [
            {"phase": "accepted-profile-preparation", "status": "complete"},
            {"phase": "final-rival-family-viewer-publication", "status": "apply-only",
             "durationSeconds": 123},
        ]
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertIn("apply-only; duration unavailable", page)
        self.assertIn("applied receipt records publication", page)
        self.assertNotIn("123.000 seconds", page)
        self.assertNotIn("published moves", page)
        self.receipt["plan"]["phaseLog"][0]["durationSeconds"] = float("nan")
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertNotIn("nan seconds", page)
        self.receipt["plan"].pop("phaseLog")
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertIn("Phase records and timings unavailable", page)

    def test_fresh_selection_counts_and_timing_in_ordered_summary_and_detail(self):
        plan = self.receipt["plan"]
        plan["phaseLog"] = [
            {"phase": "fresh-source-measurement", "status": "complete", "durationSeconds": 1.},
            {"phase": "fresh-source-release-selection", "status": "complete", "durationSeconds": 2.125},
            {"phase": "fresh-post-release-frozen-cores", "status": "complete", "durationSeconds": 3.},
        ]
        plan.update(freshGalleryCount=30, freshSelectedCount=7, freshBlockedCount=0,
                    freshUnavailableCount=2, freshNonVotingCount=4)
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "recap.html")
        summary = page[page.index("Ordered processing summary"):page.index("Processing step details")]
        detail = page[page.index("Processing step details"):page.index("<h2 id=flows>")]
        self.assertLess(summary.index("fresh-source-measurement"), summary.index("fresh-source-release-selection"))
        self.assertLess(summary.index("fresh-source-release-selection"), summary.index("fresh-post-release-frozen-cores"))
        for section in (summary, detail):
            self.assertIn("2.125 seconds measured", section)
            self.assertIn("freshSelectedCount: 7", section)
            self.assertIn("freshBlockedCount: 0", section)
            self.assertIn("freshUnavailableCount: 2", section)
        self.assertIn("assess initial Gallery own-core release", detail)
        del plan["freshBlockedCount"]
        plan["phaseLog"][1].pop("durationSeconds")
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertIn("freshBlockedCount: unavailable", page)
        self.assertIn("fresh-source-release-selection</a> — complete; duration unavailable", page)

    def test_cast_seed_release_section_lists_scores_outcomes_and_workflow_proposals(self):
        plan = self.receipt["plan"]
        plan["phaseLog"] = [
            {"phase": "fresh-source-release-selection", "status": "complete", "durationSeconds": 1.},
            {"phase": "bounded-two-round-admission", "status": "complete", "durationSeconds": 1.},
        ]
        plan.update(freshCastSeedIdentityCount=1, freshCastSeedKeptCount=9, freshCastSeedReleaseCount=1,
                    freshCastSeedReturnedCount=0, freshCastWorkflowReplacementCount=1)
        plan["freshCastSeed"] = {
            "topCount": 9, "releaseBelow": .6, "configurationChanged": False,
            "summary": {"identityCount": 1, "seedKeptCount": 9, "seedReleaseCount": 1, "seedReturnedCount": 0},
            "identities": [{
                "identity": "Angels/Ava", "memberCount": 11, "seedSize": 9, "seedPhotoIds": [],
                "seedBandExemptCount": 1,
                "releasedCount": 2, "seedReleaseCount": 1, "returnedCount": 1,
                "released": [
                    {"photoId": "photo:image_1", "currentPath": self.a, "sha256": self.h1,
                     "beforeScore": .5612, "beforeBand": "green", "seedRank": 10,
                     "selectionReasons": ["cast-seed-release"], "outcome": "elsewhere",
                     "finalPath": "Sisters/Sia/review/ava_image_1.jpg", "afterScore": .4321,
                     "afterBestMatch": "Sisters/Sia", "afterBestScore": .5123, "workflowSelected": True},
                    {"photoId": "photo:image_9", "currentPath": "Angels/Ava/gallery/ava_image_9.jpg",
                     "sha256": self.h3, "beforeScore": .2, "beforeBand": "orange", "seedRank": 11,
                     "selectionReasons": ["band:orange"], "outcome": "returned-gallery",
                     "finalPath": "Angels/Ava/gallery/ava_image_9.jpg", "afterScore": None,
                     "afterBestMatch": None, "afterBestScore": None, "workflowSelected": False},
                ],
            }],
            "workflowReplacementProposals": [{
                "identity": "Angels/Ava", "photoId": "photo:image_1", "currentPath": self.a,
                "outcome": "elsewhere", "finalPath": "Sisters/Sia/review/ava_image_1.jpg",
                "replacement": {"photoId": "photo:image_2", "currentPath": self.target,
                                "finalPath": self.target, "ownScore": .8771},
                "basis": "highest initial own score",
            }],
        }
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "recap.html")
        section = page[page.index('<h2 id="cast-seed">'):]
        section = section[:section.index("</section>")]
        self.assertIn("top 9 photos by own score, no matter what their score is (including red or orange)", section)
        self.assertIn("Unscored members cannot be ranked and are released as before.", section)
        self.assertIn("Members: 11; seed size: 9 (1 kept despite a red/orange band); released: 2 "
                      "(1 by the seed rule); returned to Gallery: 1.", section)
        self.assertIn("cast-seed-release", section)
        for text in ("0.561", "0.432", "0.512", "Placed elsewhere", "Sisters/Sia/review/ava_image_1.jpg",
                     "Returned to same Gallery", "Workflow-selected", "photo:image_2", "own score 0.877"):
            self.assertIn(text, section)
        self.assertIn("<img", section)
        self.assertIn("configuration was not changed", section)
        self.assertIn("freshCastSeedReleaseCount: 1", page)
        self.assertIn("freshCastWorkflowReplacementCount: 1", page)
        del plan["freshCastSeed"]
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertNotIn('id="cast-seed"', page)

    def test_settle_pass_section_lists_passes_timings_and_did_not_settle(self):
        plan = self.receipt["plan"]
        plan["phaseLog"] = [
            {"phase": "bounded-two-round-admission", "status": "complete", "durationSeconds": 1.},
            {"phase": "settle-pass-1", "status": "complete", "durationSeconds": .25, "settlePass": 1,
             "releasedCount": 1, "movedCount": 1, "remainingFlaggedCount": 2,
             "retainedUnderMinimumCount": 1, "newIdentityCount": 0},
            {"phase": "bound-admission-and-retained-member-check", "status": "complete", "durationSeconds": 1.},
        ]
        plan.update(settlePassCount=1, settleReleasedCount=1, settleMovedCount=1, settleDidNotSettleCount=2)
        plan["settle"] = {
            "maximumPasses": 1, "passCount": 1, "converged": True,
            "passes": [
                {"pass": 1, "memberCount": 9, "scoredCount": 9, "flaggedCount": 3, "releasedCount": 1,
                 "movedCount": 1, "remainingFlaggedCount": 2, "movedPhotoIds": ["photo:image_9"],
                 "released": [{"photoId": "photo:image_9", "identity": "Models/Mia", "score": .04,
                               "band": "red", "outcome": "Prospects/Fixture/review", "moved": True}],
                 "newIdentities": [], "singlePhotoReductions": [],
                 "retainedUnderMinimum": [{
                     "identity": "Potentials/Pair", "photoIds": ["photo:pair_1", "photo:pair_2"],
                     "minimumUsablePhotos": 3,
                 }]},
            ],
            "didNotSettle": [
                {"photoId": "photo:image_3", "identity": "Models/Mia", "score": .04, "band": "red",
                 "reason": "core reference member; audit flag only", "releasedInPasses": [],
                 "bestRival": "Potentials/Pair", "bestRivalScore": .38, "rivalLead": .34},
                {"photoId": "photo:image_4", "identity": "Angels/Ava", "score": .2, "band": "orange",
                 "reason": "core reference member; audit flag only", "releasedInPasses": [],
                 "bestRival": None, "bestRivalScore": None, "rivalLead": None},
            ],
        }
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        summary = page[page.index("Ordered processing summary"):page.index("Processing step details")]
        self.assertLess(summary.index("bounded-two-round-admission"), summary.index("settle-pass-1"))
        self.assertLess(summary.index("settle-pass-1"), summary.index("bound-admission-and-retained-member-check"))
        self.assertIn(
            "0.250 seconds measured; releasedCount: 1; movedCount: 1; remainingFlaggedCount: 2; "
            "retainedUnderMinimumCount: 1",
            summary,
        )
        self.assertIn("it does not move photos", page)
        self.assertIn("This older run recorded moves under the retired settlement rule.", page)
        section = page[page.index('<h2 id="settle">'):]
        section = section[:section.index("</section>")]
        for text in ("1 audit pass ran", "0.250 s",
                     "Prospects/Fixture/review", "0.040", "red",
                     "Provisional identities retained below minimum", "Potentials/Pair",
                     "photo:pair_1, photo:pair_2", "minimum 3", "Did not settle (2)",
                     "core reference member; audit flag only", "Potentials/Pair",
                     "0.380", "0.340", "none found", "photo:image_4"):
            self.assertIn(text, section)
        self.assertLess(section.index("Final audit"), section.index("Did not settle"))
        self.assertNotIn("settle-lost-cores", section)
        plan["settleLostCoreWarnings"] = ["Potentials/Pair"]
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertIn('id="settle-lost-cores"', page)
        self.assertIn("<li>Potentials/Pair</li>", page)
        plan["settle"]["didNotSettle"] = []
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertIn("Did not settle (0)", page)
        self.assertIn("no planned Gallery member is still red or orange", page)
        del plan["settle"]
        self.save()
        page = normal_recap.render(normal_recap.collect(self.report), self.library / "recap.html")
        self.assertNotIn('id="settle"', page)

    def test_red_candidates_use_snapshot_policy_and_unrounded_own_scores(self):
        bands = copy.deepcopy(policy.load_policy())
        bands["scoreBands"]["red"]["maximumExclusive"] = .2
        bands["scoreBands"]["orange"]["minimum"] = .2
        self.records[0]["score"] = .199999
        self.records[0]["photoProtectionInfo"] = "Explicitly protected"
        self.records[1]["score"] = .2
        self.records[2]["score"] = None
        self.receipt["plan"]["referenceSnapshots"] = {
            "1": {"referenceVersion": "first-version", "photoIds": {"Angels/Ava": ["photo:image_1"]}},
            "2": {"referenceVersion": "second-version", "photoIds": {"Angels/Ava": []}},
        }
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")

        data = normal_recap.collect(self.report)
        self.assertEqual(data["redScoreCount"], 1)
        self.assertEqual(data["unscoredCount"], 1)
        self.assertEqual(data["redScoreCutoff"], .2)
        self.assertIn("red own-core similarity", data["auditRecords"][0]["flags"])
        self.assertNotIn("red own-core similarity", data["auditRecords"][1]["flags"])
        self.assertNotIn("red own-core similarity", data["auditRecords"][2]["flags"])
        audit = normal_recap.render(data, self.library / "recap-audit.html", audit=True)
        self.assertIn("1 red own-core score", audit)
        self.assertIn("1 unscored", audit)
        self.assertIn("0.2", audit)
        self.assertIn("Unrounded: 0.199999", audit)
        self.assertIn("Receipt source: " + self.a, audit)
        self.assertIn("Recorded native SHA-256: " + self.h1, audit)
        self.assertIn("This saved audit does not propose or apply a release destination", audit)
        self.assertIn("photo protection: Explicitly protected", audit)
        self.assertIn("not the separate Artist domain", audit)
        self.assertIn("Round 1 (first-version): Angels/Ava", audit)
        self.assertIn("Round 2 (second-version): not listed", audit)

    def test_missing_snapshot_policy_does_not_infer_red_scores(self):
        data = normal_recap.collect(self.report)
        self.assertIsNone(data["redScoreCutoff"])
        self.assertIsNone(data["redScoreCount"])
        self.assertFalse(any("red own-core similarity" in item["flags"] for item in data["auditRecords"]))
        audit = normal_recap.render(data, self.library / "recap-audit.html", audit=True)
        self.assertIn("red score band unavailable", audit)

    def test_single_photo_identity_is_labelled_not_plain_unscored(self):
        # Items (c, e): a one-photo identity has no leave-one-out score by construction.
        self.records[0]["score"] = None
        self.records[0]["scoreContext"]["singlePhoto"] = True
        self.records[1]["score"] = None
        self.save()
        data = normal_recap.collect(self.report)
        self.assertEqual((data["singlePhotoCount"], data["unscoredCount"]), (1, 1))
        self.assertIn("single photo – not yet scoreable", data["auditRecords"][0]["flags"])
        self.assertNotIn("own score unavailable", data["auditRecords"][0]["flags"])
        audit = normal_recap.render(data, self.library / "recap-audit.html", audit=True)
        self.assertIn("1 single photo – not yet scoreable", audit)

    def test_recap_lists_dominant_face_evidence_and_remaining_various_reasons(self):
        plan = self.receipt["plan"]
        quality = {"class": "dominant-face", "matchEligible": True, "referenceEligible": False,
                   "reason": "dominant main face; other faces are below 50% of its area; match-only",
                   "faces": 2, "secondaryRatio": .4, "px": 180, "minFace": 60}
        photo_id = plan["sourceRows"][0]["photoId"]
        plan.setdefault("assignments", []).append({"photoId": photo_id, "faceQuality": quality,
                                                   "reason": "qualified photo match"})
        self.save()
        data = normal_recap.collect(self.report)
        page = normal_recap.render(data, self.library / "recap.html")
        self.assertIn("Face quality: dominant-face matches and holds", page)
        self.assertIn("dominant-face · match-only, no reference vote", page)
        self.assertIn("second/main area 0.4", page)

    def test_red_audit_discloses_incomplete_matched_review_core(self):
        bands = policy.load_policy()
        self.records[0]["scoreContext"]["coreSize"] = 2
        path = "Angels/Ava/gallery/ava_image_4.jpg"
        digest = hashlib.sha256(path.encode()).hexdigest()
        source = {"source": path, "sourceHash": digest, "photoId": "photo:image_4"}
        self.receipt["plan"]["sourceRows"].append(source)
        self.receipt["plan"]["sourceHashes"][path] = digest
        self.receipt["sourceHashes"][path] = digest
        member = self.record(path, "photo:image_4", digest)
        member["scoreContext"]["coreMember"] = True
        member["score"] = .5
        self.records.append(member)
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        audit = normal_recap.render(normal_recap.collect(self.report), self.library / "recap-audit.html", audit=True)
        self.assertIn("Saved Review core: 1 matched of 2 reported", audit)
        self.assertIn(path + " / photo:image_4 / recorded SHA-256: " + digest, audit)
        self.assertIn("current bytes and reference eligibility were not verified", audit)

    def test_opt_in_red_native_binding_refuses_changed_photo_or_missing_core(self):
        bands = policy.load_policy()
        self.records[0]["scoreContext"]["coreSize"] = 1
        self.records[1]["score"] = .5
        self.records[2]["score"] = .5
        path = "Angels/Ava/gallery/ava_image_4.jpg"
        payload = b"core native"
        digest = hashlib.sha256(payload).hexdigest()
        source = {"source": path, "sourceHash": digest, "photoId": "photo:image_4"}
        self.receipt["plan"]["sourceRows"].append(source)
        self.receipt["plan"]["sourceHashes"][path] = digest
        self.receipt["sourceHashes"][path] = digest
        member = self.record(path, "photo:image_4", digest)
        member["scoreContext"]["coreMember"] = True
        member["score"] = .5
        self.records.append(member)
        replacement_path = "Angels/Ava/gallery/ava_image_5.jpg"
        replacement_payload = b"replacement native"
        replacement_hash = hashlib.sha256(replacement_payload).hexdigest()
        replacement_source = {
            "source": replacement_path, "sourceHash": replacement_hash, "photoId": "photo:image_5",
        }
        self.receipt["plan"]["sourceRows"].append(replacement_source)
        self.receipt["plan"]["sourceHashes"][replacement_path] = replacement_hash
        self.receipt["sourceHashes"][replacement_path] = replacement_hash
        replacement = self.record(replacement_path, "photo:image_5", replacement_hash)
        replacement["score"] = .6
        replacement["workflowSelected"] = False
        self.records.append(replacement)
        (self.root / pathlib.PurePosixPath(self.a)).write_bytes(b"original1")
        (self.root / pathlib.PurePosixPath(path)).write_bytes(payload)
        (self.root / pathlib.PurePosixPath(replacement_path)).write_bytes(replacement_payload)
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        out = self.library / "bound.html"
        manifest = normal_recap.publish(self.report, out=out, apply=True, bind_red_natives=True)
        self.assertEqual(manifest["redNativeBindings"], 3)
        candidate, = manifest["redCandidates"]
        self.assertEqual(candidate["photoId"], "photo:image_1")
        self.assertEqual(candidate["currentPath"], self.a)
        self.assertEqual(candidate["nativeSha256"], self.h1)
        self.assertEqual(candidate["score"], .1)
        self.assertEqual(candidate["reviewCore"], [{"photoId": "photo:image_4", "path": path, "sha256": digest}])
        self.assertEqual(candidate["workflowReplacementCandidates"], [
            {"photoId": "photo:image_5", "currentPath": replacement_path,
             "nativeSha256": replacement_hash, "score": .6, "scoreContext": {"coreMember": False}},
            {"photoId": "photo:image_4", "currentPath": path,
             "nativeSha256": digest, "score": .5, "scoreContext": {"coreMember": True}},
        ])
        normal_recap.publish(self.report, out=out, check=True, bind_red_natives=True)
        (self.root / pathlib.PurePosixPath(replacement_path)).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "current native differs"):
            normal_recap.publish(self.report, out=out, check=True, bind_red_natives=True)
        (self.root / pathlib.PurePosixPath(replacement_path)).write_bytes(replacement_payload)
        (self.root / pathlib.PurePosixPath(path)).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "current native differs"):
            normal_recap.publish(self.report, out=out, check=True, bind_red_natives=True)
        member["scoreContext"]["coreMember"] = False
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "incomplete Review core"):
            normal_recap.publish(self.report, out=out, bind_red_natives=True)
        member["scoreContext"]["coreMember"] = True
        self.records[0]["photoId"] = None
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unbound Review photo ID"):
            normal_recap.publish(self.report, out=out, bind_red_natives=True)

    def test_workflow_selection_audit_binds_config_but_does_not_claim_consumers(self):
        bands = policy.load_policy()
        self.records[1]["score"] = .5
        self.records[2]["score"] = .5
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        cfg = {
            "photos": {"Ava": "ava_image_1_944x1104.png", "Other": "unknown.png"},
            "flows": {"portrait": {"photos": {"Ava": "ava_image_1_944x1104.png"}}},
        }
        config_path = self.root / "workspaces.json"
        schema_path = self.root / "workspaces.schema.json"
        config_path.write_text(json.dumps(cfg), encoding="utf-8")
        schema_path.write_text("{}", encoding="utf-8")
        out = self.library / "workflow.html"
        with mock.patch.object(actions.cw, "CFG_PATH", config_path), \
             mock.patch.object(actions.cw, "CFG_SCHEMA_PATH", schema_path), \
             mock.patch.object(actions.cw, "validate_config", side_effect=lambda value: value), \
             mock.patch.object(actions.cw, "work_root", return_value=self.root / "production"):
            manifest = normal_recap.publish(self.report, out=out, apply=True, inspect_workflow_selections=True)
            self.assertIn(str(config_path), manifest["inputs"])
            audit = out.with_name("workflow-audit.html").read_text(encoding="utf-8")
            self.assertIn("does not match this receipt root", audit)
            self.assertIn("1 selection(s) have no identifiable photo ID", audit)
            self.assertIn("base / Ava / ava_image_1_944x1104.png", audit)
            self.assertIn("flow portrait / Ava / ava_image_1_944x1104.png", audit)
            self.assertIn("not the actual workflow files or workspace consumers", audit)
            normal_recap.publish(self.report, out=out, check=True, inspect_workflow_selections=True)
            cfg["photos"]["Ava"] = "ava_image_999_944x1104.png"
            config_path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bindings are missing or stale"):
                normal_recap.publish(self.report, out=out, check=True, inspect_workflow_selections=True)

    def test_workflow_selection_audit_can_bind_alternate_config_without_changing_default(self):
        default = self.root / "workspaces.json"
        alternate = self.root / "sandbox-workspaces.json"
        schema = self.root / "workspaces.schema.json"
        default_bytes = b'{"photos":{"Ava":"ava_image_1.png"}}'
        default.write_bytes(default_bytes)
        alternate.write_text('{"photos":{"Ava":"ava_image_2.png"}}', encoding="utf-8")
        schema.write_text("{}", encoding="utf-8")
        out = self.library / "alternate-workflow.html"
        with mock.patch.object(actions.cw, "CFG_PATH", default), \
             mock.patch.object(actions.cw, "CFG_SCHEMA_PATH", schema), \
             mock.patch.object(actions.cw, "validate_config", side_effect=lambda value: value), \
             mock.patch.object(actions.cw, "work_root", return_value=self.root / "production"):
            with self.assertRaisesRegex(ValueError, "requires workflow selection inspection"):
                normal_recap.publish(self.report, out=out, workflow_configuration_path=alternate)
            manifest = normal_recap.publish(
                self.report, out=out, apply=True, inspect_workflow_selections=True,
                workflow_configuration_path=alternate,
            )
            self.assertIn(str(alternate), manifest["inputs"])
            self.assertNotIn(str(default), manifest["inputs"])
            self.assertEqual(default.read_bytes(), default_bytes)
            data = normal_recap.collect(self.report)
            normal_recap._attach_workflow_selection_bindings(data, configuration_path=alternate)
            self.assertEqual(data["workflowConfig"]["bindings"][0]["filename"], "ava_image_2.png")
            audit = out.with_name("alternate-workflow-audit.html").read_text(encoding="utf-8")
            self.assertIn(str(alternate), audit)
            self.assertIn("not the actual workflow files or workspace consumers", audit)
            normal_recap.publish(
                self.report, out=out, check=True, inspect_workflow_selections=True,
                workflow_configuration_path=alternate,
            )
            alternate.write_text('{"photos":{"Ava":"ava_image_3.png"}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bindings are missing or stale"):
                normal_recap.publish(
                    self.report, out=out, check=True, inspect_workflow_selections=True,
                    workflow_configuration_path=alternate,
                )

    def test_stale_snapshot_score_is_not_classified(self):
        bands = policy.load_policy()
        self.records[0]["contentSha256"] = self.h3
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        data = normal_recap.collect(self.report)
        self.assertEqual(data["snapshotMatched"], 2)
        self.assertEqual(data["redScoreCount"], 2)
        self.assertTrue(any("Missing/stale Review evidence" in item for item in data["snapshotDiagnostics"]))
        self.assertFalse(any(item["row"]["destination"] == self.a for item in data["auditRecords"]))

    def test_workflow_red_replacement_is_a_non_red_same_owner_gallery_candidate(self):
        bands = policy.load_policy()
        self.records[0]["workflowSelected"] = False
        replacements = (
            ("Angels/Ava/gallery/ava_image_4.jpg", "photo:image_4", .21),
            ("Angels/Ava/gallery/ava_image_5.jpg", "photo:image_5", .12),
            ("Angels/Ava/review/ava_image_6.jpg", "photo:image_6", .8),
        )
        for path, photo_id, score in replacements:
            digest = hashlib.sha256(path.encode()).hexdigest()
            source = {"source": path, "sourceHash": digest, "photoId": photo_id}
            self.receipt["plan"]["sourceRows"].append(source)
            self.receipt["plan"]["sourceHashes"][path] = digest
            self.receipt["sourceHashes"][path] = digest
            record = self.record(path, photo_id, digest)
            record["score"] = score
            record["workflowSelected"] = False
            self.records.append(record)
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        data = normal_recap.collect(self.report)
        red = next(item for item in data["auditRecords"] if item["row"]["destination"] == self.a)
        self.assertEqual(red["workflowReplacementCandidates"], [])
        cfg = {"photos": {}, "flows": {"portrait": {"photos": {"Ava": "ava_image_1_944x1104.png"}}}}
        config_path = self.root / "workspaces.json"
        schema_path = self.root / "workspaces.schema.json"
        config_path.write_text(json.dumps(cfg), encoding="utf-8")
        schema_path.write_text("{}", encoding="utf-8")
        with mock.patch.object(actions.cw, "CFG_PATH", config_path), \
             mock.patch.object(actions.cw, "CFG_SCHEMA_PATH", schema_path), \
             mock.patch.object(actions.cw, "validate_config", side_effect=lambda value: value), \
             mock.patch.object(actions.cw, "work_root", return_value=self.root):
            normal_recap._attach_workflow_selection_bindings(data)
            def observe_binding(current):
                selected = next(item for item in current["auditRecords"] if item["row"]["destination"] == self.a)
                self.assertEqual(
                    [item["row"]["destination"] for item in selected["workflowReplacementCandidates"]],
                    [replacements[0][0]],
                )
                current["redNativeBindings"] = 0

            with mock.patch.object(normal_recap, "_bind_red_native_evidence", side_effect=observe_binding):
                manifest = normal_recap.publish(
                    self.report, out=self.library / "configured.html",
                    bind_red_natives=True, inspect_workflow_selections=True,
                )
            configured_red = next(item for item in manifest["redCandidates"] if item["currentPath"] == self.a)
            self.assertEqual(configured_red["workflowReplacementCandidates"][0]["photoId"], "photo:image_4")
        self.assertEqual(
            [item["row"]["destination"] for item in red["workflowReplacementCandidates"]],
            [replacements[0][0]],
        )
        audit = normal_recap.render(data, self.library / "recap-audit.html", audit=True)
        self.assertIn("workflow eligibility not verified", audit)
        self.assertIn("ava_image_4.jpg", audit)

    def test_invalid_snapshot_score_or_band_fails_explicitly(self):
        bands = copy.deepcopy(policy.load_policy())
        bands["scoreBands"]["red"]["maximumExclusive"] = .14
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "red maximum must equal the orange minimum"):
            normal_recap.collect(self.report)

        bands["scoreBands"]["red"]["maximumExclusive"] = .15
        self.records[0]["score"] = float("nan")
        self.save()
        page = self.review.read_text(encoding="utf-8").replace(
            "</html>", '<script id="likeness-policy-data" type="application/json">'
            + json.dumps(bands) + "</script></html>",
        )
        self.review.write_text(page, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "similarity score must be between"):
            normal_recap.collect(self.report)

    def test_archived_copies_are_accounted_for_without_borrowing_keeper_scores(self):
        destination = "_duplicates/run1/0123456789abcdef01234567/" + self.target
        plan = self.receipt["plan"]
        plan.pop("exactAliasTargets")
        for row in plan["sourceRows"]:
            if row["source"] == self.b:
                row["collisionRule"] = "exact-byte keeper"
            if row["source"] == self.target:
                row.update(sourceStatus="duplicate-archive", reason="exact-byte copy")
        plan["duplicateArchives"] = {self.target: {
            "source": self.target, "destination": destination, "sha256": self.h2,
            "photoId": "photo:image_2", "reason": "exact-byte copy", "selectedSource": self.b,
        }}
        self.receipt["publishedNative"].append({"native": destination, "sha256": self.h2})
        self.save()
        data = normal_recap.collect(self.report)
        archived = next(row for row in data["rows"] if row["duplicateArchive"])
        self.assertEqual(archived["destination"], destination)
        self.assertIsNone(archived["score"])
        self.assertNotIn("_duplicates", data["newIdentities"])
        self.assertEqual(data["snapshotMatched"], 3)
        page = normal_recap.render(data, self.library / "recap.html")
        self.assertIn('id="collisions"', page)
        self.assertIn("exact-byte keeper", page)
        self.assertIn(destination, page)
        self.assertIn('href="#collisions"', page)
        self.assertIn("1 duplicate archive(s)", page)
        self.assertIn("duplicate archives only; no identity rename", page)
        self.receipt["publishedNative"][-1]["sha256"] = self.h3
        self.save()
        with self.assertRaisesRegex(ValueError, "unbound duplicate archive"):
            normal_recap.collect(self.report)

    def test_content_duplicate_and_junk_destinations_have_distinct_verified_recap_rows(self):
        plan = self.receipt["plan"]
        extra, junk_path = "Various/gallery/image_4.jpg", "_junk/" + self.held
        archived_path = "_duplicates/run1/" + extra
        keeper, _incoming, _target, junked = plan["sourceRows"]
        keeper["contentVoteCanonical"] = True
        junked.update(group="Various", sourceStatus="confirmed-no-face-junk")
        plan["sourceRows"].append({
            "source": extra, "sourceHash": self.h1, "photoId": "photo:image_4", "group": "Various",
            "sourceStatus": "duplicate-archive", "crossIdExactArchive": True,
        })
        plan["sourceHashes"][extra] = self.receipt["sourceHashes"][extra] = self.h1
        plan["duplicateArchives"] = {extra: {
            "source": extra, "destination": archived_path, "sha256": self.h1,
            "photoId": "photo:image_4", "reason": "exact-byte copy under another ID",
            "selectedSource": self.a, "selectedPhotoId": "photo:image_1",
        }}
        plan["junkStorage"] = "_junk"
        plan["junkDispositions"] = {self.held: {
            "source": self.held, "destination": junk_path, "sha256": self.h3,
            "photoId": "photo:image_3", "faces": 0, "reason": "confirmed no detected face",
        }}
        self.receipt["publishedNative"] += [
            {"native": archived_path, "sha256": self.h1}, {"native": junk_path, "sha256": self.h3},
        ]
        self.records.pop()
        self.save()
        data = normal_recap.collect(self.report)
        self.assertEqual(data["collisionGroups"], {})
        self.assertEqual(data["snapshotMatched"], 2)
        self.assertEqual(data["snapshotDiagnostics"], [])
        self.assertNotIn("_junk", data["newIdentities"])
        page = normal_recap.render(data, self.library / "recap.html")
        keeper_final = next(row["destination"] for row in data["rows"] if row["source"] == self.a)
        for expected in ("Duplicates: identical bytes under different photo IDs", archived_path, junk_path,
                         "1 duplicate archive(s) + 1 recoverable junk disposition(s)",
                         "Keeper final location", keeper_final):
            self.assertIn(expected, page)
        plan["duplicateArchives"][extra]["selectedPhotoId"] = "photo:image_5"
        self.save()
        with self.assertRaisesRegex(ValueError, "unbound duplicate archive evidence"):
            normal_recap.collect(self.report)

    def test_named_gallery_identical_copy_archive_is_listed_with_keeper_link(self):
        # Item (a): copies outside Various (for example a Potentials Gallery) are archived too.
        plan = self.receipt["plan"]
        extra = "Potentials/Florence/gallery/florence_image_4.jpg"
        archived_path = "_duplicates/run1/token/" + extra
        keeper = plan["sourceRows"][0]
        keeper["contentVoteCanonical"] = True
        plan["sourceRows"].append({
            "source": extra, "sourceHash": self.h1, "photoId": "photo:image_4", "group": "Potentials",
            "sourceStatus": "duplicate-archive", "crossIdExactArchive": True,
        })
        plan["sourceHashes"][extra] = self.receipt["sourceHashes"][extra] = self.h1
        plan["duplicateArchives"] = {extra: {
            "source": extra, "destination": archived_path, "sha256": self.h1,
            "photoId": "photo:image_4", "reason": "identical bytes under a different stable ID",
            "selectedSource": self.a, "selectedPhotoId": "photo:image_1",
        }}
        self.receipt["publishedNative"].append({"native": archived_path, "sha256": self.h1})
        self.save()
        data = normal_recap.collect(self.report)
        self.assertEqual([row["source"] for row in data["contentArchives"]], [extra])
        page = normal_recap.render(data, self.library / "recap.html")
        keeper_final = next(row["destination"] for row in data["rows"] if row["source"] == self.a)
        self.assertIn("Potentials/Florence", page)
        self.assertIn(archived_path, page)
        self.assertIn(">" + keeper_final + "</a>", page)

    def test_applied_report_preserves_transaction_bound_preview_reports(self):
        self.receipt["status"] = "preview"
        self.receipt["kind"] = "normal-rebase-preview"
        self.save()
        self.assertEqual(self.run_report("--apply"), 0)
        folder = self.library / "rebase-recap"
        preview = (folder / "run1.html").read_text(encoding="utf-8")
        self.assertIn('href="../../library/people_gallery.html"', preview)
        self.assertIn("../../_assets/gallery-banner.jpg", preview)
        before = {path: path.read_bytes() for path in folder.iterdir() if path.is_file()}
        journal = self.report.parent / "publication-journal.json"
        journal.write_text(json.dumps({
            "kind": "normal-publication", "status": "applied", "root": str(self.root),
            "after": {path.relative_to(self.root).as_posix(): hashlib.sha256(payload).hexdigest()
                      for path, payload in before.items()},
            "removed": [],
        }), encoding="utf-8")
        self.receipt["status"] = "applied"
        self.receipt["kind"] = "normal-rebase-receipt"
        self.save()
        self.assertEqual(self.run_report("--apply"), 0)
        normal_transaction.verify(self.root, journal)
        self.assertEqual({path: path.read_bytes() for path in before}, before)
        applied = (folder / "applied" / "run1.html").read_text(encoding="utf-8")
        self.assertIn('href="../../../library/people_gallery.html"', applied)
        self.assertIn("../../../_assets/gallery-banner.jpg", applied)
        self.assertEqual(self.run_report("--check"), 0)

    def test_preview_apply_check_conserve_aliases_and_use_existing_navigation_without_hashing_photos(self):
        before = self.report.read_bytes()
        out = self.library / "rebase-recap" / "applied" / "run1.html"
        with mock.patch.object(rebase_recap, "_file_verification",
                               side_effect=AssertionError("no native hash campaign")):
            self.assertEqual(self.run_report("--dry-run"), 0)
            self.assertFalse(out.exists())
            self.assertEqual(self.run_report("--apply"), 0)
            self.assertEqual(self.run_report("--check"), 0)
        self.assertEqual(self.report.read_bytes(), before)
        page = out.read_text(encoding="utf-8")
        audit = out.with_name("run1-audit.html").read_text(encoding="utf-8")
        self.assertIn("4 physical source rows", page)
        self.assertIn("3 distinct destinations + 1", page)
        self.assertIn('href="#flows"', page)
        self.assertNotRegex(page, r'href="#[^"]+" target="_blank"')
        self.assertIn('target="_blank" rel="noopener noreferrer"', page)
        self.assertIn("people_gallery_review.html?person=", page)
        self.assertIn("Current photo (not rehashed)", page)
        self.assertIn("protected recommendation only", audit)
        self.assertIn("workflow reference outside active core", audit)
        self.assertIn('href="run1.html#flows"', audit)

    def test_unbound_moves_and_unproven_alias_coalescence_refuse(self):
        original = copy.deepcopy(self.receipt)
        for change in ("move", "alias", "hash"):
            self.receipt = copy.deepcopy(original)
            if change == "move":
                self.receipt["plan"]["moves"][0]["photoId"] = "photo:wrong"
            elif change == "alias":
                self.receipt["plan"]["exactAliasTargets"] = {}
            else:
                self.receipt["plan"]["sourceRows"][0]["sourceHash"] = self.h2
            self.save()
            self.assertEqual(self.run_report("--apply"), 1)
            self.assertFalse((self.library / "rebase-recap").exists())

    def replacement(self):
        previous = hashlib.sha256(b"previous native").hexdigest()
        target = self.receipt["plan"]["sourceRows"][2]
        target.update(
            sourceHash=previous, sourceStatus="preserved-version", selectedSource=self.b,
        )
        self.receipt["plan"]["sourceRows"][1]["sourceStatus"] = "incoming-update"
        self.receipt["sourceHashes"][self.target] = previous
        self.receipt["plan"]["sourceHashes"][self.target] = previous
        self.receipt["plan"]["exactAliasTargets"] = {}
        self.receipt["plan"]["incomingUpdates"] = {"photo:image_2": {
            "source": self.b, "owner": "Models/Bea", "previousSource": self.target,
            "previousHash": previous, "sourceHash": self.h2,
        }}

    def test_bound_replacement_preserves_prior_version_without_an_extra_current_vote(self):
        self.replacement()
        self.save()
        before = self.report.read_bytes()
        data = normal_recap.collect(self.report)
        self.assertEqual(data["physicalSources"], 4)
        self.assertEqual(data["physicalDestinations"], 3)
        self.assertEqual(data["coalescedAliases"], 0)
        self.assertEqual(data["supersededVersions"], 1)
        previous = next(row for row in data["rows"] if row["source"] == self.target)
        self.assertEqual(previous["kind"], "superseded-version")
        self.assertEqual(previous["preparedSHA256"], previous["sha256"])
        self.assertIsNone(previous["preview"])
        current = next(item for item in data["auditRecords"] if item["row"]["photoId"] == "photo:image_2")
        self.assertEqual(current["row"]["source"], self.b)
        self.assertEqual(data["snapshotMatched"], 3)
        self.assertEqual(self.run_report("--apply"), 0)
        self.assertEqual(self.run_report("--check"), 0)
        page = (self.library / "rebase-recap" / "applied" / "run1.html").read_text(encoding="utf-8")
        self.assertIn("1 superseded native versions", page)
        self.assertEqual(self.report.read_bytes(), before)

    def test_replacement_requires_exact_old_new_and_classification_bindings(self):
        self.replacement()
        original = copy.deepcopy(self.receipt)
        for field in ("source", "owner", "previousSource", "previousHash", "sourceHash", "sourceStatus", "selectedSource"):
            with self.subTest(field=field):
                self.receipt = copy.deepcopy(original)
                if field in ("sourceStatus", "selectedSource"):
                    self.receipt["plan"]["sourceRows"][2][field] = "wrong"
                else:
                    self.receipt["plan"]["incomingUpdates"]["photo:image_2"][field] = "wrong"
                self.save()
                with self.assertRaises(ValueError):
                    normal_recap.collect(self.report)

    def test_stale_review_hash_or_id_is_not_presented_as_current_score_evidence(self):
        self.records[0]["contentSha256"] = self.h2
        self.records[1]["photoId"] = "photo:wrong"
        self.save()
        data = normal_recap.collect(self.report)
        self.assertEqual(data["snapshotMatched"], 1)
        self.assertEqual(len(data["snapshotDiagnostics"]), 2)
        self.assertEqual(len(data["auditRecords"]), 1)

    def test_missing_review_id_pairs_only_by_exact_physical_path_and_native_hash(self):
        self.records[0]["photoId"] = None
        self.save()
        data = normal_recap.collect(self.report)
        self.assertEqual(data["snapshotMatched"], 3)
        self.assertEqual(data["snapshotIdUnavailable"], 1)
        self.assertEqual(len(data["auditRecords"]), 3)

    def test_check_refuses_output_tampering_and_changed_review_input(self):
        self.assertEqual(self.run_report("--apply"), 0)
        out = self.library / "rebase-recap" / "applied" / "run1-audit.html"
        out.write_text("changed", encoding="utf-8")
        self.assertEqual(self.run_report("--check"), 1)
        self.assertEqual(self.run_report("--apply"), 0)
        out.with_name("index.html").unlink()
        self.assertEqual(self.run_report("--check"), 1)
        self.assertEqual(self.run_report("--apply"), 0)
        self.records[0]["reason"] = "later evidence"
        self.save()
        self.assertEqual(self.run_report("--check"), 1)

    def test_same_source_run_comparison_and_different_source_refusal(self):
        other = self.report.with_name("other.json")
        value = copy.deepcopy(self.receipt)
        value["runId"] = "other"
        other.write_text(json.dumps(value), encoding="utf-8")
        self.assertEqual(self.run_report("--compare", str(other), "--apply"), 0)
        page = (self.library / "rebase-recap" / "applied" / "run1.html").read_text(encoding="utf-8")
        self.assertIn("0 photos placed differently", page)
        value["sourceHashes"][self.a] = self.h2
        value["plan"]["sourceHashes"][self.a] = self.h2
        value["plan"]["sourceRows"][0]["sourceHash"] = self.h2
        other.write_text(json.dumps(value), encoding="utf-8")
        self.assertEqual(self.run_report("--compare", str(other), "--apply"), 1)


if __name__ == "__main__":
    unittest.main()
