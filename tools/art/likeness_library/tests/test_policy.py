"""Tests for the shared, declarative likeness policy."""
import copy
import pathlib
import sys
import unittest

from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from tools.art.likeness_library.policy import (  # noqa: E402
    DEFAULT_POLICY_PATH,
    cast_seed_settings,
    classify_category,
    display_band,
    evaluate_identity_action,
    evaluate_photo_consistency,
    evaluate_photo_route,
    is_purple,
    load_policy,
    render_policy_panel,
    render_score_legend,
    score_band,
    validate_policy,
)


class LikenessPolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = load_policy()
        self.policy["groupCastReviewEnabled"] = True

    def test_individual_association_keeps_competing_groups_without_category_gaps(self):
        policy = load_policy()
        self.assertFalse(policy["groupCastReviewEnabled"])
        for count, score, expected in ((1, .9, "Review"), (2, .2, "Review"), (3, .2, "Potentials"),
                                        (4, .46, "Potentials"), (5, .55, "Prospects"),
                                        (9, .39, "Prospects"), (10, .2, "Models"), (19, .9, "Models")):
            with self.subTest(count=count, score=score):
                result = classify_category(
                    count, score, policy, best_cast_folder="Angels/Angelica", cast_margin=.2,
                )
                self.assertEqual(result["category"], expected)
                self.assertIsNone(result["reviewDestination"])
                self.assertEqual(result["castSimilarity"], score)
        legacy = copy.deepcopy(policy)
        del legacy["groupCastReviewEnabled"]
        self.assertEqual(classify_category(19, .9, legacy)["category"], "Review")
        for value in (0, None, "false"):
            policy["groupCastReviewEnabled"] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "groupCastReviewEnabled"):
                validate_policy(policy)

    def test_versioned_policy_matches_its_schema(self):
        schema_path = ROOT / "data" / "art" / "_schema" / "likeness-engine-policy.schema.json"
        schema = __import__("json").loads(schema_path.read_text(encoding="utf-8"))
        errors = list(Draft7Validator(schema).iter_errors(self.policy))
        self.assertEqual(errors, [])
        self.assertEqual(DEFAULT_POLICY_PATH, ROOT / "data" / "art" / "likeness-engine-policy.json")

    def test_lower_photo_routing_is_scoped_and_validated(self):
        for score, lead, expected in (
            (.149, .2, "no-match"), (.15, .02, "auto-route"),
            (.2, .009, "review"), (.2, .01, "review"), (.2, .011, "auto-route"),
        ):
            with self.subTest(score=score, lead=lead):
                result = evaluate_photo_route(
                    "Models", score=score, margin=lead, policy=self.policy, propose=True,
                    lower_category_routing=True,
                )
                self.assertEqual(result["decision"], expected)
        self.assertEqual(
            evaluate_photo_route("Models", score=.2, margin=.2, policy=self.policy, propose=True)["decision"],
            "no-match",
        )
        self.assertEqual(
            evaluate_photo_route("Angels", score=.2, margin=.2, policy=self.policy, propose=True)["decision"],
            "blocked",
        )
        for invalid in (
            {}, {"reviewMaximumLead": True}, {"reviewMaximumLead": float("nan")},
            {"reviewMaximumLead": .01, "extra": 1},
        ):
            policy = copy.deepcopy(self.policy)
            policy["photoRouting"]["lowerCategory"] = invalid
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                validate_policy(policy)
        legacy = copy.deepcopy(self.policy)
        del legacy["photoRouting"]["lowerCategory"]
        validate_policy(legacy)
        self.assertEqual(
            evaluate_photo_route("Models", score=.2, margin=.2, policy=legacy, propose=True)["decision"],
            "no-match",
        )

    def test_cast_pair_settings_reject_invalid_support_paths_and_duplicate_pairs(self):
        for change in (
            {"minimumIndependentReferences": 1},
            {"minimumIndependentReferences": True},
            {"reviewMinimum": float("nan")},
            {"approvedClosePairs": [["Sisters/Drakness", "Models/Fragment"]]},
            {"approvedClosePairs": [["Sisters/../Drakness", "Angels/Nyxene"]]},
            {"approvedClosePairs": [["Sisters/Drakness", "Sisters/Drakness"]]},
            {"approvedClosePairs": [
                ["Sisters/Drakness", "Angels/Nyxene"], ["Angels/Nyxene", "Sisters/Drakness"],
            ]},
        ):
            policy = copy.deepcopy(self.policy)
            policy["castAdmission"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_policy(policy)

    def test_settle_settings_default_and_reject_invalid_values(self):
        from tools.art.likeness_library.policy import settle_settings

        self.assertEqual(settle_settings(self.policy), {"finalAudit": True, "potentialMaxPhotos": 1})
        legacy = copy.deepcopy(self.policy)
        for key in ("finalAuditEnabled", "intakeReleasePotentialMaxPhotos"):
            del legacy["identityActions"][key]
        validate_policy(legacy)
        self.assertEqual(settle_settings(legacy), {"finalAudit": True, "potentialMaxPhotos": 1})
        custom = copy.deepcopy(self.policy)
        custom["identityActions"].update(finalAuditEnabled=False, intakeReleasePotentialMaxPhotos=2)
        validate_policy(custom)
        self.assertEqual(settle_settings(custom), {"finalAudit": False, "potentialMaxPhotos": 2})
        for key, value in (("finalAuditEnabled", 1), ("finalAuditEnabled", "yes"),
                           ("intakeReleasePotentialMaxPhotos", 1.5)):
            invalid = copy.deepcopy(self.policy)
            invalid["identityActions"][key] = value
            with self.assertRaisesRegex(ValueError, key):
                validate_policy(invalid)
        unknown = copy.deepcopy(self.policy)
        unknown["identityActions"]["settlePasses"] = 3
        with self.assertRaisesRegex(ValueError, "identityActions keys"):
            validate_policy(unknown)

    def test_cast_seed_settings_default_and_reject_invalid_values(self):
        defaults = {"enabled": False, "topCount": 9, "releaseBelow": .60}
        self.assertEqual(cast_seed_settings(self.policy), defaults)
        self.assertEqual((self.policy["castAdmission"]["seedEnabled"], self.policy["castAdmission"]["seedTopCount"],
                          self.policy["castAdmission"]["seedReleaseBelow"]), (False, 9, .60))
        legacy = copy.deepcopy(self.policy)
        for key in ("seedEnabled", "seedTopCount", "seedReleaseBelow"):
            del legacy["castAdmission"][key]
        validate_policy(legacy)
        self.assertEqual(cast_seed_settings(legacy), defaults)
        custom = copy.deepcopy(self.policy)
        custom["castAdmission"].update(seedEnabled=True, seedTopCount=3, seedReleaseBelow=0)
        validate_policy(custom)
        self.assertEqual(cast_seed_settings(custom), {"enabled": True, "topCount": 3, "releaseBelow": 0.})
        for change in (
            {"seedEnabled": 1}, {"seedEnabled": "true"},
            {"seedTopCount": 0}, {"seedTopCount": True}, {"seedTopCount": 1.5}, {"seedTopCount": "9"},
            {"seedReleaseBelow": 1.01}, {"seedReleaseBelow": -.1}, {"seedReleaseBelow": float("nan")},
            {"seedReleaseBelow": True}, {"seedRelease": .6},
        ):
            policy = copy.deepcopy(self.policy)
            policy["castAdmission"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_policy(policy)
        schema_path = ROOT / "data" / "art" / "_schema" / "likeness-engine-policy.schema.json"
        schema = __import__("json").loads(schema_path.read_text(encoding="utf-8"))
        for change in ({"seedTopCount": 0}, {"seedReleaseBelow": 2}):
            policy = copy.deepcopy(self.policy)
            policy["castAdmission"].update(change)
            with self.subTest(schema=change):
                self.assertTrue(list(Draft7Validator(schema).iter_errors(policy)))

    def test_score_bands_use_existing_gallery_boundaries(self):
        self.assertEqual(score_band(0.55, self.policy), "green")
        self.assertEqual(score_band(0.5499, self.policy), "yellow")
        self.assertEqual(score_band(0.30, self.policy), "yellow")
        self.assertEqual(score_band(0.2999, self.policy), "orange")
        self.assertEqual(score_band(0.15, self.policy), "orange")
        self.assertEqual(score_band(0.1499, self.policy), "red")

    def test_purple_is_strict_policy_subset_of_red(self):
        self.assertEqual(score_band(0.0499, self.policy), "red")
        self.assertEqual(display_band(0.0499, self.policy), "purple")
        self.assertEqual(display_band(0.05, self.policy), "red")
        self.assertEqual(display_band(0.15, self.policy), "orange")
        self.assertFalse(is_purple(None, self.policy))
        self.assertIn("score-purple", render_score_legend(self.policy))

        shifted = copy.deepcopy(self.policy)
        shifted["scoreBands"]["purple"]["maximumExclusive"] = 0.08
        self.assertEqual(display_band(0.07, shifted), "purple")

        legacy = copy.deepcopy(self.policy)
        del legacy["scoreBands"]["purple"]
        validate_policy(legacy)
        self.assertTrue(is_purple(0.0499, legacy))
        self.assertFalse(is_purple(0.05, legacy))

        for bound in (0.15, 0.2):
            invalid = copy.deepcopy(self.policy)
            invalid["scoreBands"]["purple"]["maximumExclusive"] = bound
            with self.subTest(bound=bound), self.assertRaisesRegex(ValueError, "purple maximum"):
                validate_policy(invalid)

    def test_small_cast_like_groups_are_held_before_potential_classification(self):
        held = classify_category(
            4,
            0.46,
            self.policy,
            best_cast_folder="Angels/Angelica",
            second_cast_folder="Sisters/Draknara",
            cast_margin=0.30,
        )
        self.assertEqual(held["category"], "Review")
        self.assertEqual(held["reviewDestination"], "Angels/Angelica/review")
        self.assertEqual(
            held["reviewAlternatives"],
            ["Angels/Angelica", "Sisters/Draknara"],
        )
        self.assertIn("before assigning it as a Potential", held["reason"])

        ambiguous = classify_category(
            3,
            0.431,
            self.policy,
            best_cast_folder="Angels/angelica",
            second_cast_folder="Angels/sammara",
            cast_margin=0.029,
        )
        self.assertEqual(ambiguous["category"], "Review")
        self.assertIsNone(ambiguous["reviewDestination"])
        self.assertEqual(
            ambiguous["reviewAlternatives"],
            ["Angels/angelica", "Angels/sammara"],
        )
        self.assertIn("ambiguous cast review", ambiguous["reason"])

        below_hold = classify_category(4, 0.39, self.policy)
        self.assertEqual(below_hold["category"], "Potentials")
        self.assertTrue(below_hold["reviewRequired"])

        no_cast_match = classify_category(4, None, self.policy)
        self.assertEqual(no_cast_match["category"], "Potentials")

    def test_classification_uses_count_ladder_and_preserves_cast_review(self):
        self.assertEqual(classify_category(5, 0.39, self.policy)["category"], "Prospects")
        self.assertEqual(classify_category(5, 0.40, self.policy)["category"], "Prospects")
        self.assertEqual(classify_category(9, 0.5499, self.policy)["category"], "Prospects")
        self.assertEqual(classify_category(10, None, self.policy)["category"], "Models")
        high_cast = classify_category(
            5,
            0.55,
            self.policy,
            best_cast_folder="Angels/Angelica",
            second_cast_folder="Angels/sammara",
            cast_margin=0.20,
        )
        self.assertEqual(high_cast["category"], "Review")
        self.assertTrue(high_cast["reviewRequired"])
        self.assertEqual(high_cast["reviewDestination"], "Angels/Angelica/review")

    def test_small_group_cast_review_threshold_must_fit_between_cues(self):
        invalid = copy.deepcopy(self.policy)
        invalid["smallGroupCastReviewMinimum"] = 0.29
        with self.assertRaisesRegex(ValueError, "small-group cast review minimum"):
            validate_policy(invalid)
        invalid = copy.deepcopy(self.policy)
        invalid["smallGroupCastReviewMinimum"] = 0.55
        with self.assertRaisesRegex(ValueError, "small-group cast review minimum"):
            validate_policy(invalid)

    def test_small_group_size_and_outlier_flags_are_validated_policy_controls(self):
        policy = copy.deepcopy(self.policy)
        policy["smallGroupMaximumUsablePhotos"] = 2
        validate_policy(policy)
        self.assertEqual(classify_category(3, .46, policy)["category"], "Potentials")
        del policy["smallGroupMaximumUsablePhotos"]
        validate_policy(policy)
        self.assertEqual(classify_category(3, .46, policy)["category"], "Review")
        for invalid_value in (True, 0, 1.5):
            policy["smallGroupMaximumUsablePhotos"] = invalid_value
            with self.assertRaisesRegex(ValueError, "smallGroupMaximumUsablePhotos"):
                validate_policy(policy)
        policy = copy.deepcopy(self.policy)
        policy["categoryPolicies"]["Potentials"]["unmatchedOutlierSplitEnabled"] = "yes"
        with self.assertRaises(ValueError):
            validate_policy(policy)

    def test_protected_configured_destination_keeps_complete_review_result_shape(self):
        policy = copy.deepcopy(self.policy)
        policy["categoryPolicies"]["Models"]["identityProtectedByDefault"] = True
        result = classify_category(10, .45, policy)
        self.assertEqual(result["category"], "Review")
        self.assertIsNone(result["reviewDestination"])
        self.assertEqual(result["reviewAlternatives"], [])

    def test_potential_similarity_at_yellow_prompts_visual_review(self):
        self.assertEqual(
            self.policy["lookalikeGroups"]["suggestionMinimumSimilarity"],
            0.30,
        )
        self.assertTrue(self.policy["lookalikeGroups"]["automaticAssociationEnabled"])
        self.assertEqual(self.policy["lookalikeGroups"]["minimumIndependentPhotos"], 5)
        # Legacy linkage key now equals the yellow band; SIMPLE formation reads scoreBands.
        self.assertEqual(
            self.policy["identityActions"]["identityClusterMinimumSimilarity"],
            self.policy["scoreBands"]["yellow"]["minimum"],
        )
        result = evaluate_identity_action(
            "merge",
            "Potentials",
            score=0.30,
            margin=0.0,
            evidence_count=1,
            policy=self.policy,
        )
        self.assertEqual(result["decision"], "review")

    def test_category_rules_distinguish_core_membership_from_review_actions(self):
        orange_potential = evaluate_photo_consistency(
            "Prospects",
            score=0.20,
            usable_photo_count=4,
            policy=self.policy,
        )
        self.assertTrue(orange_potential["coreMember"])
        self.assertEqual(orange_potential["decision"], "review")

        red_potential = evaluate_photo_consistency(
            "Potentials",
            score=0.10,
            usable_photo_count=4,
            policy=self.policy,
        )
        self.assertFalse(red_potential["coreMember"])
        self.assertEqual(red_potential["decision"], "split-review")

        red_single = evaluate_photo_consistency(
            "Potentials",
            score=None,
            usable_photo_count=1,
            policy=self.policy,
        )
        self.assertTrue(red_single["coreMember"])
        self.assertEqual(red_single["decision"], "keep")

        orange_sister = evaluate_photo_consistency(
            "Sisters",
            score=0.20,
            usable_photo_count=4,
            policy=self.policy,
        )
        self.assertFalse(orange_sister["coreMember"])
        self.assertEqual(orange_sister["decision"], "keep")

        red_sister = evaluate_photo_consistency(
            "Sisters",
            score=0.10,
            usable_photo_count=4,
            policy=self.policy,
        )
        self.assertEqual(red_sister["decision"], "review")

        workflow_photo = evaluate_photo_consistency(
            "Sisters",
            score=0.10,
            usable_photo_count=4,
            workflow_selected=True,
            policy=self.policy,
        )
        self.assertEqual(workflow_photo["decision"], "keep")

    def test_draft_never_automates_and_approval_requires_all_merge_evidence(self):
        args = {
            "action": "merge",
            "category": "Potentials",
            "score": 0.60,
            "margin": 0.15,
            "evidence_count": 2,
        }
        self.assertEqual(evaluate_identity_action(**args, policy=self.policy)["decision"], "review")

        approved = copy.deepcopy(self.policy)
        approved["status"] = "approved"
        self.assertEqual(
            evaluate_identity_action(**args, policy=approved)["decision"],
            "auto-merge",
        )
        self.assertEqual(
            evaluate_identity_action(
                **{**args, "margin": 0.05}, policy=approved
            )["decision"],
            "review",
        )
        self.assertEqual(
            evaluate_identity_action(
                **{**args, "evidence_count": 1}, policy=approved
            )["decision"],
            "review",
        )

    def test_protection_blocks_automatic_actions(self):
        approved = copy.deepcopy(self.policy)
        approved["status"] = "approved"
        decision = evaluate_identity_action(
            "merge",
            "Prospects",
            score=0.80,
            margin=0.20,
            evidence_count=3,
            identity_protected=True,
            policy=approved,
        )
        self.assertEqual(decision["decision"], "blocked")
        photo_decision = evaluate_identity_action(
            "merge",
            "Prospects",
            score=0.80,
            margin=0.20,
            evidence_count=3,
            photo_protected=True,
            policy=approved,
        )
        self.assertEqual(photo_decision["decision"], "keep")
        self.assertEqual(
            evaluate_identity_action(
                "merge",
                "Sisters",
                score=0.80,
                margin=0.20,
                evidence_count=3,
                policy=approved,
            )["decision"],
            "blocked",
        )

    def test_split_requires_low_score_alternative_evidence_and_approval(self):
        args = {
            "action": "split",
            "category": "Potentials",
            "score": 0.10,
            "margin": 0.25,
            "evidence_count": 2,
        }
        self.assertEqual(evaluate_identity_action(**args, policy=self.policy)["decision"], "review")
        approved = copy.deepcopy(self.policy)
        approved["status"] = "approved"
        self.assertEqual(
            evaluate_identity_action(**args, policy=approved)["decision"],
            "auto-split",
        )
        self.assertEqual(
            evaluate_identity_action(
                **{**args, "margin": 0.05}, policy=approved
            )["decision"],
            "review",
        )

    def test_invalid_category_or_band_configuration_is_rejected(self):
        invalid = copy.deepcopy(self.policy)
        invalid["categoryPolicies"].pop("Potentials")
        with self.assertRaisesRegex(ValueError, "categoryPolicies"):
            validate_policy(invalid)
        invalid = copy.deepcopy(self.policy)
        invalid["scoreBands"]["yellow"]["minimum"] = 0.60
        with self.assertRaisesRegex(ValueError, "score band minima"):
            validate_policy(invalid)

    def test_gallery_panel_discloses_all_policy_values(self):
        panel = render_policy_panel(self.policy)
        self.assertIn("Draft - review only", panel)
        self.assertIn("&quot;autoMergeMinimum&quot;: 0.55", panel)
        self.assertIn("&quot;identityBlocksAutomaticMoves&quot;: true", panel)

    def test_photo_routing_uses_draft_review_and_protection_boundaries(self):
        self.assertEqual(
            evaluate_photo_route(
                "Prospects", score=0.40, margin=0.15, policy=self.policy
            )["decision"],
            "review",
        )
        approved = copy.deepcopy(self.policy)
        approved["status"] = "approved"
        self.assertEqual(
            evaluate_photo_route(
                "Prospects", score=0.60, margin=0.15, policy=approved
            )["decision"],
            "auto-route",
        )
        self.assertEqual(
            evaluate_photo_route(
                "Prospects", score=0.60, margin=0.15, identity_protected=True,
                policy=approved,
            )["decision"],
            "blocked",
        )
        self.assertEqual(
            evaluate_photo_route(
                "Prospects", score=0.60, margin=0.15, photo_protected=True,
                policy=approved,
            )["decision"],
            "keep",
        )


if __name__ == "__main__":
    unittest.main()
