"""Validated, declarative likeness thresholds and protection-aware decisions."""
import functools
import html
import json
import math
import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[3]
DEFAULT_POLICY_PATH = ROOT / "data" / "art" / "likeness-engine-policy.json"
POLICY_STATUSES = {"draft", "approved"}


def _number(value, label, minimum=-1.0, maximum=1.0):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a number")
    if not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"{label} must be between {minimum} and {maximum}")
    return float(value)


CAST_SEED_KEYS = frozenset(("seedEnabled", "seedTopCount", "seedReleaseBelow"))
CAST_SEED_DEFAULTS = {"seedTopCount": 9, "seedReleaseBelow": 0.60}
SETTLE_KEYS = frozenset(("finalAuditEnabled", "intakeReleasePotentialMaxPhotos"))
SETTLE_DEFAULTS = {"finalAuditEnabled": True, "intakeReleasePotentialMaxPhotos": 1}


def settle_settings(policy):
    """Return the validated final-audit switch and intake small-Potential release limit.

    ``finalAuditEnabled`` switches the nonmoving rebase final audit, which
    flags red/orange Gallery members but never moves them.
    ``intakeReleasePotentialMaxPhotos`` is the largest existing Potential
    (Gallery photo count) released for rescoring at the start of normal
    intake (0 disables).
    """
    identity = policy.get("identityActions") if isinstance(policy, dict) else None
    if not isinstance(identity, dict):
        raise ValueError("settle settings require identityActions")
    audit = identity.get("finalAuditEnabled", SETTLE_DEFAULTS["finalAuditEnabled"])
    if not isinstance(audit, bool):
        raise ValueError("identityActions/finalAuditEnabled must be a boolean")
    limit = identity.get("intakeReleasePotentialMaxPhotos", SETTLE_DEFAULTS["intakeReleasePotentialMaxPhotos"])
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("identityActions/intakeReleasePotentialMaxPhotos must be a non-negative integer")
    return {"finalAudit": audit, "potentialMaxPhotos": limit}


def cast_seed_settings(policy):
    """Return the validated Sisters/Angels fresh-rebase seed configuration.

    Seeding is opt-in (``seedEnabled``, default false). When enabled,
    ``seedTopCount`` members with the highest own scores, plus every member at
    or above ``seedReleaseBelow``, stay as seed references; other scored cast
    members are released for rescoring against that seed. When disabled, cast
    members use only the ordinary red/orange/unscored release.
    """
    admission = policy.get("castAdmission") if isinstance(policy, dict) else None
    if not isinstance(admission, dict):
        raise ValueError("cast seed settings require castAdmission")
    enabled = admission.get("seedEnabled", False)
    if type(enabled) is not bool:
        raise ValueError("castAdmission/seedEnabled must be true or false")
    top = admission.get("seedTopCount", CAST_SEED_DEFAULTS["seedTopCount"])
    if isinstance(top, bool) or not isinstance(top, int) or top < 1:
        raise ValueError("castAdmission/seedTopCount must be a positive integer")
    below = _number(
        admission.get("seedReleaseBelow", CAST_SEED_DEFAULTS["seedReleaseBelow"]),
        "castAdmission/seedReleaseBelow", 0, 1,
    )
    return {"enabled": enabled, "topCount": top, "releaseBelow": below}


PURPLE_MAXIMUM_DEFAULT = 0.05


def validate_score_bands(bands):
    """Validate the display bands without requiring a current full policy.

    ``purple`` is an optional very-low subset of red; older bound snapshots
    without it use ``PURPLE_MAXIMUM_DEFAULT``.
    """
    required = {"green", "yellow", "orange", "red"}
    if not isinstance(bands, dict) or not required <= set(bands) <= required | {"purple"}:
        raise ValueError("scoreBands must define green, yellow, orange, and red (purple optional)")
    if not all(isinstance(value, dict) for value in bands.values()):
        raise ValueError("scoreBands entries must be objects")
    green = _number(bands["green"].get("minimum"), "green minimum")
    yellow = _number(bands["yellow"].get("minimum"), "yellow minimum")
    orange = _number(bands["orange"].get("minimum"), "orange minimum")
    if not green > yellow > orange:
        raise ValueError("score band minima must descend from green to orange")
    if _number(bands["red"].get("maximumExclusive"), "red maximum") != orange:
        raise ValueError("red maximum must equal the orange minimum")
    if "purple" in bands:
        if not isinstance(bands["purple"], dict) or set(bands["purple"]) != {"maximumExclusive"}:
            raise ValueError("scoreBands/purple must define only maximumExclusive")
        if not _number(bands["purple"]["maximumExclusive"], "purple maximum") < orange:
            raise ValueError("purple maximum must be below the orange minimum")


def validate_policy(policy):
    """Reject incomplete or internally inconsistent policy before any run uses it."""
    if not isinstance(policy, dict):
        raise ValueError("likeness policy must be a JSON object")
    required = {
        "schemaVersion",
        "version",
        "status",
        "runtimeSettings",
        "categoryOrder",
        "scoreBands",
        "categoryAssignmentRules",
        "highCastSimilarityMinimum",
        "castReviewMinimum",
        "smallGroupCastReviewMinimum",
        "photoRouting",
        "identityActions",
        "lookalikeGroups",
        "categoryPolicies",
        "protection",
    }
    optional = {"smallGroupMaximumUsablePhotos", "rebaseProtection", "familyNaming", "groupCastReviewEnabled", "castAdmission"}
    if not required <= set(policy) or set(policy) - required - optional:
        missing = sorted(required - set(policy))
        extra = sorted(set(policy) - required - optional)
        raise ValueError(f"likeness policy keys mismatch; missing={missing}, extra={extra}")
    if "groupCastReviewEnabled" in policy and not isinstance(policy["groupCastReviewEnabled"], bool):
        raise ValueError("groupCastReviewEnabled must be a boolean")
    small_group_maximum = policy.get("smallGroupMaximumUsablePhotos", 4)
    if (
        isinstance(small_group_maximum, bool) or not isinstance(small_group_maximum, int)
        or small_group_maximum < 1
    ):
        raise ValueError("smallGroupMaximumUsablePhotos must be a positive integer")
    if policy["schemaVersion"] != 1:
        raise ValueError("unsupported likeness policy schemaVersion")
    if not isinstance(policy["version"], str) or not policy["version"].strip():
        raise ValueError("likeness policy version must be a non-empty string")
    if policy["status"] not in POLICY_STATUSES:
        raise ValueError("likeness policy status must be draft or approved")
    admission = policy.get("castAdmission")
    if "castAdmission" in policy:
        required_admission = {"reviewMinimum", "minimumIndependentReferences", "approvedClosePairs"}
        if not isinstance(admission, dict) or not (
            required_admission <= set(admission) <= required_admission | CAST_SEED_KEYS
        ):
            raise ValueError("castAdmission keys are incomplete or unsupported")
        _number(admission["reviewMinimum"], "castAdmission/reviewMinimum", 0, 1)
        cast_seed_settings(policy)
        minimum = admission["minimumIndependentReferences"]
        if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum < 2:
            raise ValueError("castAdmission requires at least two independent destination references")
        pairs = admission["approvedClosePairs"]
        if not isinstance(pairs, list):
            raise ValueError("castAdmission/approvedClosePairs must be an array")
        seen_pairs = set()
        for pair in pairs:
            if not isinstance(pair, list) or len(pair) != 2 or any(
                not isinstance(folder, str) or folder.count("/") != 1
                or folder.split("/")[0] not in ("Sisters", "Angels")
                or not folder.split("/")[1].strip()
                or folder.split("/")[1] in (".", "..") or "\\" in folder or ":" in folder
                for folder in pair
            ) or pair[0].casefold() == pair[1].casefold():
                raise ValueError("approved close pairs require two distinct cast folders")
            key = frozenset(folder.casefold() for folder in pair)
            if key in seen_pairs:
                raise ValueError("approved close pairs must be unique in both directions")
            seen_pairs.add(key)
    runtime = policy["runtimeSettings"]
    required_runtime = {
        "mixed", "pool", "minCluster", "odd", "alike", "minFace", "multiFace",
        "singles", "rematch", "rematchCast", "different", "castMerge",
    }
    if not required_runtime <= set(runtime) <= required_runtime | {"dominantFaceSecondaryMaximum"}:
        raise ValueError("runtimeSettings keys are incomplete or unsupported")
    for key in ("mixed", "pool"):
        if not isinstance(runtime[key], list) or not runtime[key] or any(
            not isinstance(value, str) or not value for value in runtime[key]
        ):
            raise ValueError(f"runtimeSettings/{key} must be a non-empty path list")
    for key in ("odd", "alike", "multiFace", "singles", "rematch", "rematchCast", "castMerge"):
        _number(runtime[key], f"runtimeSettings/{key}")
    if "dominantFaceSecondaryMaximum" in runtime:
        # Matching-only dominant-face gate; multiFace keeps its reference meaning.
        dominant = _number(runtime["dominantFaceSecondaryMaximum"], "runtimeSettings/dominantFaceSecondaryMaximum", 0., 1.)
        if dominant <= 0 or dominant < runtime["multiFace"]:
            raise ValueError("runtimeSettings/dominantFaceSecondaryMaximum must be positive and at least multiFace")
    if runtime["minCluster"] != 1 or isinstance(runtime["minCluster"], bool):
        raise ValueError("runtimeSettings/minCluster must be 1 to preserve small groups")
    if isinstance(runtime["minFace"], bool) or not isinstance(runtime["minFace"], int) or runtime["minFace"] < 1:
        raise ValueError("runtimeSettings/minFace must be a positive integer")
    if not isinstance(runtime["different"], list) or any(
        not isinstance(pair, list) or len(pair) != 2
        or any(not isinstance(value, str) or not value for value in pair)
        for pair in runtime["different"]
    ):
        raise ValueError("runtimeSettings/different must contain folder pairs")

    categories = policy["categoryOrder"]
    if (
        not isinstance(categories, list)
        or not categories
        or any(not isinstance(category, str) or not category.strip() for category in categories)
        or len({category.casefold() for category in categories}) != len(categories)
    ):
        raise ValueError("categoryOrder must contain unique, non-empty category names")
    category_policies = policy["categoryPolicies"]
    if not isinstance(category_policies, dict) or set(category_policies) != set(categories):
        raise ValueError("categoryPolicies must define exactly the categories in categoryOrder")
    rebase = policy.get("rebaseProtection")
    if rebase is not None:
        if (
            not isinstance(rebase, dict)
            or set(rebase) != {"enabled", "minimumOwnCoreSimilarities"}
            or not isinstance(rebase["enabled"], bool)
            or not isinstance(rebase["minimumOwnCoreSimilarities"], dict)
            or not rebase["minimumOwnCoreSimilarities"]
            or set(rebase["minimumOwnCoreSimilarities"]) - set(categories)
        ):
            raise ValueError("invalid rebaseProtection policy")
        for category, minimum in rebase["minimumOwnCoreSimilarities"].items():
            if minimum is not None:
                _number(minimum, f"rebaseProtection/{category}", 0, 1)
    family = policy.get("familyNaming")
    if family is not None:
        overrides = family.get("castSurnameOverrides", {}) if isinstance(family, dict) else None
        if (
            not isinstance(family, dict)
            or set(family) - {
                "enabled", "directCastMinimumSimilarity", "secondaryMinimumSimilarityExclusive",
                "castSurnameOverrides", "secondarySurnameLinksEnabled",
            }
            or not isinstance(family.get("enabled"), bool)
            or not isinstance(overrides, dict)
            or any(
                not isinstance(folder, str) or folder.split("/", 1)[0] not in ("Angels", "Sisters")
                or folder.count("/") != 1 or not isinstance(surname, str)
                or len(surname.split()) != 1 or not surname[:1].isalpha()
                for folder, surname in overrides.items()
            )
        ):
            raise ValueError("invalid familyNaming policy")
        if not isinstance(family.get("secondarySurnameLinksEnabled", True), bool):
            raise ValueError("familyNaming/secondarySurnameLinksEnabled must be boolean")
        for field, default in (
            ("directCastMinimumSimilarity", .4), ("secondaryMinimumSimilarityExclusive", .35),
        ):
            _number(family.get(field, default), f"familyNaming/{field}", 0, 1)
    for category, rules in category_policies.items():
        required_category_keys = {
            "identityProtectedByDefault",
            "automaticMergeEnabled",
            "automaticSplitEnabled",
            "automaticPhotoRoutingEnabled",
            "identityCoreMinimumSimilarity",
            "reviewSuggestionBelowSimilarity",
            "splitCandidateBelowSimilarity",
            "minimumUsablePhotosForOutlierActions",
            "photoRouteMinimum", "photoRouteMargin", "reviewAdmissionEnabled", "mergeMinimum",
        }
        if set(rules) - {
            "unmatchedOutlierSplitEnabled", "galleryAdmissionEnabled", "galleryAdmissionMinimumSimilarity",
            "reviewRouteMinimum", "reviewRouteMargin",
        } != required_category_keys:
            raise ValueError(f"categoryPolicies/{category} keys are incomplete or unsupported")
        if "galleryAdmissionEnabled" in rules and (
            not isinstance(rules["galleryAdmissionEnabled"], bool)
            or rules["galleryAdmissionEnabled"] and category not in ("Sisters", "Angels")
        ):
            raise ValueError("Gallery admission is available only for Sisters and Angels")
        if "galleryAdmissionMinimumSimilarity" in rules:
            _number(rules["galleryAdmissionMinimumSimilarity"],
                    f"{category} Gallery admission minimum", 0, 1)
        if category in ("Sisters", "Angels") and admission is not None and (
            admission["reviewMinimum"] > rules.get("galleryAdmissionMinimumSimilarity", rules["photoRouteMinimum"])
        ):
            raise ValueError("cast Review minimum must not exceed its Gallery minimum")
        if "unmatchedOutlierSplitEnabled" in rules and not isinstance(rules["unmatchedOutlierSplitEnabled"], bool):
            raise ValueError(f"categoryPolicies/{category}/unmatchedOutlierSplitEnabled must be boolean")
        for key in (
            "identityProtectedByDefault",
            "automaticMergeEnabled",
            "automaticSplitEnabled",
            "automaticPhotoRoutingEnabled",
            "reviewAdmissionEnabled",
        ):
            if not isinstance(rules[key], bool):
                raise ValueError(f"categoryPolicies/{category}/{key} must be boolean")
        _number(rules["photoRouteMinimum"], f"{category} photo route minimum")
        _number(rules["photoRouteMargin"], f"{category} photo route margin", 0, 2)
        if "reviewRouteMinimum" in rules:
            _number(rules["reviewRouteMinimum"], f"{category} Review minimum")
        if "reviewRouteMargin" in rules:
            _number(rules["reviewRouteMargin"], f"{category} Review margin", 0, 2)
        _number(rules["mergeMinimum"], f"{category} merge minimum")
        core_min = _number(
            rules["identityCoreMinimumSimilarity"],
            f"{category} identity core minimum",
        )
        review_below = _number(
            rules["reviewSuggestionBelowSimilarity"],
            f"{category} review suggestion threshold",
        )
        split_below = _number(
            rules["splitCandidateBelowSimilarity"],
            f"{category} split candidate threshold",
        )
        if split_below > core_min or split_below > review_below:
            raise ValueError(f"categoryPolicies/{category} outlier thresholds conflict")
        minimum_photos = rules["minimumUsablePhotosForOutlierActions"]
        if isinstance(minimum_photos, bool) or not isinstance(minimum_photos, int) or minimum_photos < 1:
            raise ValueError(f"categoryPolicies/{category} minimum usable photo count must be positive")

    sisters = category_policies.get("Sisters", {})
    angels = category_policies.get("Angels", {})
    if sisters.get("galleryAdmissionEnabled") and angels.get("galleryAdmissionEnabled") and (
        sisters.get("galleryAdmissionMinimumSimilarity", sisters["photoRouteMinimum"])
        < angels.get("galleryAdmissionMinimumSimilarity", angels["photoRouteMinimum"])
    ):
        raise ValueError("Sisters Gallery admission minimum must not be lower than Angels")

    validate_score_bands(policy["scoreBands"])

    cast_review = _number(policy["castReviewMinimum"], "cast review minimum")
    high_cast = _number(policy["highCastSimilarityMinimum"], "high cast review minimum")
    if high_cast < cast_review:
        raise ValueError("high cast review minimum must be at or above cast review minimum")
    small_group_cast_review = _number(
        policy["smallGroupCastReviewMinimum"],
        "small-group cast review minimum",
    )
    if not cast_review <= small_group_cast_review < high_cast:
        raise ValueError(
            "small-group cast review minimum must be at or above cast review minimum "
            "and below the high cast review minimum"
        )
    assignment_rules = policy["categoryAssignmentRules"]
    if not isinstance(assignment_rules, list) or not assignment_rules:
        raise ValueError("categoryAssignmentRules must be a non-empty list")
    seen_routes = set()
    for index, rule in enumerate(assignment_rules):
        required_rule_keys = {"category", "minimumUsablePhotos"}
        optional_rule_keys = {
            "maximumUsablePhotos",
            "minimumCastSimilarity",
            "maximumCastSimilarityExclusive",
        }
        if (
            not isinstance(rule, dict)
            or not required_rule_keys <= set(rule)
            or set(rule) - required_rule_keys - optional_rule_keys
        ):
            raise ValueError(f"categoryAssignmentRules/{index} has invalid keys")
        category = rule["category"]
        if category not in category_policies:
            raise ValueError(f"categoryAssignmentRules/{index} references an unconfigured category")
        if category in seen_routes:
            raise ValueError(f"categoryAssignmentRules has duplicate route for {category}")
        seen_routes.add(category)
        minimum_photos = rule["minimumUsablePhotos"]
        maximum_photos = rule.get("maximumUsablePhotos")
        if isinstance(minimum_photos, bool) or not isinstance(minimum_photos, int) or minimum_photos < 1:
            raise ValueError(f"categoryAssignmentRules/{index} minimumUsablePhotos must be positive")
        if maximum_photos is not None and (
            isinstance(maximum_photos, bool)
            or not isinstance(maximum_photos, int)
            or maximum_photos < minimum_photos
        ):
            raise ValueError(f"categoryAssignmentRules/{index} maximumUsablePhotos is invalid")
        minimum_cast = rule.get("minimumCastSimilarity")
        maximum_cast = rule.get("maximumCastSimilarityExclusive")
        if minimum_cast is not None:
            minimum_cast = _number(minimum_cast, f"categoryAssignmentRules/{index} minimum cast score")
        if maximum_cast is not None:
            maximum_cast = _number(maximum_cast, f"categoryAssignmentRules/{index} maximum cast score")
        if minimum_cast is not None and maximum_cast is not None and minimum_cast >= maximum_cast:
            raise ValueError(f"categoryAssignmentRules/{index} cast score range is invalid")

    identity = policy["identityActions"]
    if set(identity) - {"independentEvidenceMaximumSimilarity", "formationLinkage"} - SETTLE_KEYS != {
        "matchReviewMinimum",
        "autoMergeMinimum",
        "autoMergeMinimumMargin",
        "autoMergeMinimumIndependentPhotos",
        "splitReviewMaximum",
        "splitMinimumAlternativeSimilarity",
        "splitMinimumMargin",
        "splitMinimumIndependentPhotos",
        "identityClusterMinimumSimilarity",
    }:
        raise ValueError("identityActions keys are incomplete or unsupported")
    if identity.get("formationLinkage", "average") not in ("average", "centroid"):
        raise ValueError("identityActions/formationLinkage must be average or centroid")
    if "independentEvidenceMaximumSimilarity" in identity:
        _number(identity["independentEvidenceMaximumSimilarity"], "independent evidence maximum similarity")
    merge_min = _number(identity["autoMergeMinimum"], "automatic merge minimum")
    _number(identity["identityClusterMinimumSimilarity"], "identity cluster minimum")
    review_min = _number(identity["matchReviewMinimum"], "match review minimum")
    split_max = _number(identity["splitReviewMaximum"], "split review maximum")
    alternative_min = _number(
        identity["splitMinimumAlternativeSimilarity"], "split alternative minimum"
    )
    _number(identity["autoMergeMinimumMargin"], "automatic merge margin", 0.0, 2.0)
    _number(identity["splitMinimumMargin"], "split minimum margin", 0.0, 2.0)
    for key in ("autoMergeMinimumIndependentPhotos", "splitMinimumIndependentPhotos"):
        if isinstance(identity[key], bool) or not isinstance(identity[key], int) or identity[key] < 2:
            raise ValueError(f"{key} must be an integer of at least 2")
    if merge_min < review_min or split_max > review_min or alternative_min < review_min:
        raise ValueError("identity action thresholds conflict with the review threshold")
    settle_settings(policy)

    lookalikes = policy["lookalikeGroups"]
    if not {"suggestionMinimumSimilarity", "automaticAssociationEnabled"} <= set(lookalikes) or set(lookalikes) - {
        "suggestionMinimumSimilarity", "automaticAssociationEnabled",
        "associationMinimumSimilarity", "associationMaximumSimilarityExclusive", "minimumIndependentPhotos", "minimumReferenceMargin",
    }:
        raise ValueError("lookalikeGroups keys are incomplete or unsupported")
    _number(lookalikes["suggestionMinimumSimilarity"], "lookalike suggestion minimum")
    if not isinstance(lookalikes["automaticAssociationEnabled"], bool):
        raise ValueError("lookalikeGroups automaticAssociationEnabled must be boolean")
    if lookalikes["automaticAssociationEnabled"]:
        if not {"associationMinimumSimilarity", "associationMaximumSimilarityExclusive", "minimumIndependentPhotos", "minimumReferenceMargin"} <= set(lookalikes):
            raise ValueError("automatic lookalike association requires explicit evidence gates")
    if "associationMaximumSimilarityExclusive" in lookalikes:
        maximum = _number(lookalikes["associationMaximumSimilarityExclusive"], "lookalike association maximum")
        minimum = _number(lookalikes.get("associationMinimumSimilarity", lookalikes["suggestionMinimumSimilarity"]), "lookalike association minimum")
        if minimum < lookalikes["suggestionMinimumSimilarity"] or maximum <= minimum:
            raise ValueError("lookalike association band must be nonempty")
    if "minimumReferenceMargin" in lookalikes:
        _number(lookalikes["minimumReferenceMargin"], "lookalike reference margin", 0, 1)
    if "minimumIndependentPhotos" in lookalikes and (
        isinstance(lookalikes["minimumIndependentPhotos"], bool)
        or not isinstance(lookalikes["minimumIndependentPhotos"], int)
        or lookalikes["minimumIndependentPhotos"] < 2
    ):
        raise ValueError("lookalike minimumIndependentPhotos must be an integer >= 2")

    photo_routing = policy["photoRouting"]
    if set(photo_routing) - {"namedReviewMinimum", "lowerCategory"} != {
        "reviewMinimum",
        "automaticRouteMinimum",
        "minimumMargin",
        "minimumOwnCoreLead",
    }:
        raise ValueError("photoRouting keys are incomplete or unsupported")
    route_review = _number(photo_routing["reviewMinimum"], "photo route review minimum")
    route_auto = _number(photo_routing["automaticRouteMinimum"], "automatic route minimum")
    if route_auto < route_review:
        raise ValueError("automatic photo routing threshold must be at or above review minimum")
    _number(photo_routing["minimumMargin"], "photo route minimum margin", 0.0, 2.0)
    _number(photo_routing["minimumOwnCoreLead"], "photo route minimum own-core lead", 0.0, 2.0)
    if "namedReviewMinimum" in photo_routing and _number(
            photo_routing["namedReviewMinimum"], "named-intake Review minimum") > route_review:
        raise ValueError("named-intake Review minimum must be at or below the review minimum")
    if "lowerCategory" in photo_routing:
        lower = photo_routing["lowerCategory"]
        if not isinstance(lower, dict) or set(lower) != {"reviewMaximumLead"}:
            raise ValueError("photoRouting/lowerCategory keys are incomplete or unsupported")
        _number(lower["reviewMaximumLead"], "lower-category review maximum lead", 0., 2.)

    protection = policy["protection"]
    if set(protection) - {"automatic"} != {
        "identityBlocksAutomaticMoves",
        "photoBlocksAutomaticRemoval",
        "photoBlocksReviewRouting",
        "protectedPhotoMayBeExcludedFromCore",
    } or any(not isinstance(value, bool) for key, value in protection.items() if key != "automatic"):
        raise ValueError("protection policy is incomplete or invalid")
    if not all(value for key, value in protection.items() if key != "automatic"):
        raise ValueError("protection policy must preserve every approved protection rule")
    automatic = protection.get("automatic")
    if rebase and rebase["enabled"] and automatic is None:
        raise ValueError("rebase protection requires automatic protection evidence gates")
    if automatic is not None:
        if not isinstance(automatic, dict) or set(automatic) != {
            "enabled", "recipeVersion", "minimumOwnCoreSimilarity", "minimumRivalMargin",
            "minimumIndependentReferences", "minimumEstablishedPhotos",
        }:
            raise ValueError("automatic protection policy is incomplete or invalid")
        if not isinstance(automatic["enabled"], bool) or automatic["recipeVersion"] != "independent-gallery-loo-v1":
            raise ValueError("unsupported automatic protection recipe")
        if rebase and rebase["enabled"] and not automatic["enabled"]:
            raise ValueError("rebase protection requires enabled automatic protection evidence gates")
        _number(automatic["minimumOwnCoreSimilarity"], "automatic protection own core similarity", 0, 1)
        _number(automatic["minimumRivalMargin"], "automatic protection rival margin", 0, 2)
        for key in ("minimumIndependentReferences", "minimumEstablishedPhotos"):
            if isinstance(automatic[key], bool) or not isinstance(automatic[key], int) or automatic[key] < 2:
                raise ValueError(f"automatic protection {key} must be an integer >= 2")
        if automatic["minimumEstablishedPhotos"] <= automatic["minimumIndependentReferences"]:
            raise ValueError("establishment must exceed leave-one-out reference count")
        if "independentEvidenceMaximumSimilarity" not in identity:
            raise ValueError("automatic protection requires an independent evidence similarity ceiling")
    return policy


def load_policy(path=None):
    """Load and validate the configured policy, failing explicitly on bad data."""
    policy_path = pathlib.Path(path) if path else DEFAULT_POLICY_PATH
    try:
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot load likeness policy {policy_path}: {error}") from error
    return validate_policy(policy)


@functools.lru_cache(maxsize=1)
def default_policy():
    return load_policy()


def effective_settings(cfg, policy=None):
    """Resolve compatibility names from one policy; reject behavioral overrides."""
    config = policy or default_policy()
    settings = json.loads(json.dumps(config["runtimeSettings"]))
    settings.update({
        "assign": config["photoRouting"]["automaticRouteMinimum"],
        "margin": config["photoRouting"]["minimumMargin"],
        "cluster": config["identityActions"]["identityClusterMinimumSimilarity"],
    })
    overrides = cfg.get("likeness", {})
    for name, value in overrides.items():
        if name in settings and value != settings[name]:
            raise ValueError(
                f"likeness/{name} conflicts with policy; migrate the value into "
                "likeness-engine-policy.json or an explicit run policy"
            )
    settings.update(overrides)
    return settings


def formation_minimums(policy=None):
    """Return the score-band minimums that gate new identity formation.

    New identities use the display bands so formation and scoring cannot
    disagree: every member of a new Potential must reach the yellow minimum
    against the rest of its group; a new five-plus-photo identity (Prospect or
    Model) requires green for every member, otherwise it forms as a Potential.
    ``identityActions.identityClusterMinimumSimilarity`` is retained only for
    legacy and experimental callers and does not gate SIMPLE formation.
    """
    bands = (policy or default_policy())["scoreBands"]
    return {"potential": bands["yellow"]["minimum"], "established": bands["green"]["minimum"]}


def score_band(score, policy=None):
    """Return the configured display-only similarity color."""
    if score is None:
        raise ValueError("similarity score cannot be None")
    score = _number(score, "similarity score", -1.0, 1.0)
    bands = (policy or default_policy())["scoreBands"]
    if score >= bands["green"]["minimum"]:
        return "green"
    if score >= bands["yellow"]["minimum"]:
        return "yellow"
    if score >= bands["orange"]["minimum"]:
        return "orange"
    return "red"


def purple_maximum(policy=None):
    """Return the exclusive upper bound of purple, the very-low subset of red."""
    bands = (policy or default_policy())["scoreBands"]
    return float(bands.get("purple", {}).get("maximumExclusive", PURPLE_MAXIMUM_DEFAULT))


def is_purple(score, policy=None):
    """Return True only for an available score strictly below the purple bound."""
    return score is not None and score_band(score, policy) == "red" and score < purple_maximum(policy)


def display_band(score, policy=None):
    """Return the display color; decisions keyed on ``red`` keep using score_band."""
    return "purple" if is_purple(score, policy) else score_band(score, policy)


def render_score_legend(policy=None):
    config = policy or default_policy()
    bands = config["scoreBands"]
    purple = purple_maximum(config)
    labels = (
        ("green", f"≥{bands['green']['minimum']:.2f}"),
        ("yellow", f"≥{bands['yellow']['minimum']:.2f}"),
        ("orange", f"≥{bands['orange']['minimum']:.2f}"),
        ("red", f"<{bands['red']['maximumExclusive']:.2f}"),
        ("purple", f"<{purple:.2f}"),
    )
    return "".join(
        f'<span class="score-badge score-{color}">{label}</span>'
        for color, label in labels
    )


def classify_category(
    usable_photo_count,
    cast_similarity=None,
    policy=None,
    *,
    best_cast_folder=None,
    second_cast_folder=None,
    cast_margin=None,
):
    """Classify a candidate group, holding small cast-like groups for review."""
    config = policy or default_policy()
    if isinstance(usable_photo_count, bool) or not isinstance(usable_photo_count, int):
        raise ValueError("usable photo count must be an integer")
    if usable_photo_count < 0:
        raise ValueError("usable photo count cannot be negative")
    if cast_similarity is not None:
        cast_similarity = _number(cast_similarity, "cast similarity")
    if cast_margin is not None:
        cast_margin = _number(cast_margin, "cast match margin", 0.0, 2.0)

    def review_result(reason):
        category_rules = config["categoryPolicies"].get(
            best_cast_folder.split("/", 1)[0] if best_cast_folder else "", {},
        )
        minimum_margin = max(
            config["photoRouting"]["minimumMargin"], category_rules.get("photoRouteMargin", 0.),
        )
        destination = (
            f"{best_cast_folder}/review"
            if best_cast_folder
            and category_rules.get("reviewAdmissionEnabled", False)
            and cast_margin is not None
            and cast_margin >= minimum_margin
            else None
        )
        alternatives = [
            folder for folder in (best_cast_folder, second_cast_folder) if folder
        ]
        return {
            "category": "Review",
            "reviewRequired": True,
            "reason": reason,
            "castSimilarity": cast_similarity,
            "reviewDestination": destination,
            "reviewAlternatives": alternatives,
        }

    if usable_photo_count == 0:
        return {
            "category": None,
            "reviewRequired": True,
            "reason": "no usable photos",
            "castSimilarity": cast_similarity,
            "reviewDestination": None,
            "reviewAlternatives": [],
        }
    group_cast_review = config.get("groupCastReviewEnabled", True)
    if group_cast_review and cast_similarity is not None and cast_similarity >= config["highCastSimilarityMinimum"]:
        reason = (
            "high cast similarity may indicate a same-person match; do not auto-classify"
        )
        if (
            second_cast_folder
            and cast_margin is not None
            and cast_margin < config["photoRouting"]["minimumMargin"]
        ):
            reason = "high similarity to multiple cast identities; hold for ambiguous cast review"
        return review_result(reason)
    if (
        group_cast_review
        and usable_photo_count <= config.get("smallGroupMaximumUsablePhotos", 4)
        and cast_similarity is not None
        and cast_similarity >= config["smallGroupCastReviewMinimum"]
    ):
        if (
            second_cast_folder
            and cast_margin is not None
            and cast_margin < config["photoRouting"]["minimumMargin"]
        ):
            reason = "small group has close matches to multiple cast identities; hold for ambiguous cast review"
        else:
            reason = (
                "small group falls in the configured Model resemblance band; "
                "review cast match before assigning it as a Potential"
            )
        return review_result(reason)
    if usable_photo_count < min(rule["minimumUsablePhotos"] for rule in config["categoryAssignmentRules"]):
        return {
            "category": "Review",
            "reviewRequired": True,
            "reason": "too few usable photos to form an identity",
            "castSimilarity": cast_similarity,
            "reviewDestination": None,
            "reviewAlternatives": [],
        }
    for rule in config["categoryAssignmentRules"]:
        if usable_photo_count < rule["minimumUsablePhotos"]:
            continue
        if rule.get("maximumUsablePhotos") is not None and usable_photo_count > rule["maximumUsablePhotos"]:
            continue
        if (
            rule.get("minimumCastSimilarity") is not None
            and (
                cast_similarity is None
                or cast_similarity < rule["minimumCastSimilarity"]
            )
        ):
            continue
        if (
            rule.get("maximumCastSimilarityExclusive") is not None
            and (group_cast_review or rule["category"] != "Models")
            and cast_similarity is not None
            and cast_similarity >= rule["maximumCastSimilarityExclusive"]
        ):
            continue
        review_required = (
            cast_similarity is not None
            and cast_similarity >= config["castReviewMinimum"]
        )
        category_rules = config["categoryPolicies"][rule["category"]]
        if category_rules["identityProtectedByDefault"]:
            return {
                "category": "Review",
                "reviewRequired": True,
                "reason": "configured destination category is identity-protected",
                "castSimilarity": cast_similarity,
                "reviewDestination": None,
                "reviewAlternatives": [],
            }
        return {
            "category": rule["category"],
            "reviewRequired": review_required,
            "reason": (
                "lookalike score meets the visual-review threshold"
                if review_required
                else f"matches configured {rule['category']} assignment rule"
            ),
            "castSimilarity": cast_similarity,
            "reviewDestination": None,
            "reviewAlternatives": [],
        }
    return review_result("no configured category-assignment rule matched")


def evaluate_photo_consistency(
    category,
    *,
    score,
    usable_photo_count,
    identity_protected=False,
    photo_protected=False,
    workflow_selected=False,
    policy=None,
):
    """Apply category-specific core, Review, and split-candidate thresholds."""
    config = policy or default_policy()
    rules = config["categoryPolicies"].get(category)
    if rules is None:
        raise ValueError(f"category has no likeness policy: {category}")
    if (
        isinstance(usable_photo_count, bool)
        or not isinstance(usable_photo_count, int)
        or usable_photo_count < 1
    ):
        raise ValueError("usable photo count must be a positive integer")
    if score is not None:
        score = _number(score, "photo core similarity")

    core_member = (
        usable_photo_count == 1
        if score is None
        else score >= rules["identityCoreMinimumSimilarity"]
    )
    if photo_protected and not (score is None and usable_photo_count == 1):
        core_member = False

    if score is None:
        return {
            "coreMember": core_member,
            "decision": "keep",
            "reason": "single or unscored photo; no outlier action",
        }
    if photo_protected or workflow_selected or identity_protected:
        return {
            "coreMember": core_member,
            "decision": "keep",
            "reason": "protection blocks automatic Review or split routing",
        }
    if usable_photo_count < rules["minimumUsablePhotosForOutlierActions"]:
        return {
            "coreMember": core_member,
            "decision": "keep",
            "reason": (
                "not enough usable photos for this category's outlier actions"
            ),
        }
    if score >= rules["reviewSuggestionBelowSimilarity"]:
        return {
            "coreMember": core_member,
            "decision": "keep",
            "reason": "score is above this category's Review suggestion threshold",
        }
    if (
        score < rules["splitCandidateBelowSimilarity"]
        and usable_photo_count >= rules["minimumUsablePhotosForOutlierActions"]
        and rules["automaticSplitEnabled"]
    ):
        return {
            "coreMember": core_member,
            "decision": "split-review",
            "reason": (
                "red outlier is excluded from the core; split/routing candidate "
                "requires review under the draft policy"
            ),
        }
    return {
        "coreMember": core_member,
        "decision": "review",
        "reason": (
            "score is below this category's Review suggestion threshold; "
            "the photo remains in the identity core when its core threshold allows it"
        ),
    }


def evaluate_identity_action(
    action,
    category,
    *,
    score,
    margin=None,
    evidence_count=1,
    identity_protected=False,
    photo_protected=False,
    policy=None,
    propose=False,
):
    """Return a protection-aware action decision; draft policies never automate."""
    config = policy or default_policy()
    category_rules = config["categoryPolicies"].get(category)
    if category_rules is None:
        raise ValueError(f"category has no likeness policy: {category}")
    if action not in {"merge", "split"}:
        raise ValueError(f"unsupported identity action: {action}")
    if isinstance(evidence_count, bool) or not isinstance(evidence_count, int) or evidence_count < 1:
        raise ValueError("evidence count must be a positive integer")
    score = _number(score, "action score")

    if action == "merge":
        if photo_protected:
            return {"decision": "keep", "reason": "protected photo cannot be moved or review-routed"}
        if identity_protected or category_rules["identityProtectedByDefault"]:
            return {"decision": "blocked", "reason": "protected identity cannot be moved into or out of"}
        identity = config["identityActions"]
        if score < identity["matchReviewMinimum"]:
            return {"decision": "no-match", "reason": "below visual review threshold"}
        margin = _number(margin, "match margin", 0.0, 2.0) if margin is not None else 0.0
        qualifies = (
            (config["status"] == "approved" or propose)
            and category_rules["automaticMergeEnabled"]
            and score >= category_rules["mergeMinimum"]
            and margin >= identity["autoMergeMinimumMargin"]
            and evidence_count >= identity["autoMergeMinimumIndependentPhotos"]
        )
        if qualifies:
            return {"decision": "auto-merge", "reason": "category merge thresholds satisfied",
                    "authorizationRequired": config["status"] != "approved"}
        return {
            "decision": "review",
            "reason": (
                "draft policy; candidate requires visual review"
                if config["status"] == "draft"
                else "merge evidence does not meet every automatic threshold"
            ),
        }

    if identity_protected or category_rules["identityProtectedByDefault"]:
        return {"decision": "blocked", "reason": "protected identity cannot be split automatically"}
    identity = config["identityActions"]
    if score >= identity["splitReviewMaximum"]:
        return {"decision": "keep", "reason": "own-core score is not in the outlier band"}
    margin = _number(margin, "split margin", 0.0, 2.0) if margin is not None else 0.0
    alternative_score = _number(
        0.0 if margin is None else score + margin,
        "alternative similarity",
    )
    if photo_protected:
        return {
            "decision": "keep",
            "reason": "protected photo may remain workflow-usable outside the identity core",
        }
    qualifies = (
        (config["status"] == "approved" or propose)
        and category_rules["automaticSplitEnabled"]
        and evidence_count >= identity["splitMinimumIndependentPhotos"]
        and alternative_score >= identity["splitMinimumAlternativeSimilarity"]
        and margin >= identity["splitMinimumMargin"]
    )
    if qualifies:
        return {"decision": "auto-split", "reason": "category split thresholds satisfied",
                "authorizationRequired": config["status"] != "approved"}
    return {
        "decision": "review",
        "reason": (
            "low own-core score; inspect before splitting"
            if config["status"] == "draft"
            else "split evidence does not meet every automatic threshold"
        ),
    }


def evaluate_cast_admission(category, *, score, margin, independent_support,
                            quality_eligible, rejection_history=False, metadata_stale=False,
                            protected=False, policy=None):
    """The staged cast Gallery gate is separate from slot/identity protection."""
    config = policy or default_policy()
    rules = config["categoryPolicies"].get(category, {})
    if score is not None:
        _number(score, "cast admission score")
    _number(margin, "cast admission margin", 0, 2)
    if isinstance(independent_support, bool) or not isinstance(independent_support, int) or independent_support < 0:
        raise ValueError("cast admission independent support must be a nonnegative integer")
    reason = (
        "cast Gallery admission is not approved" if not rules.get("galleryAdmissionEnabled") else
        "quality or stale-byte gate" if not quality_eligible or metadata_stale else
        "manual protection or rejection evidence requires review" if protected or rejection_history else
        "own-core similarity or all-category rival margin below admission minimum"
        if score is None or score < rules.get("galleryAdmissionMinimumSimilarity", rules["photoRouteMinimum"])
        or margin < rules["photoRouteMargin"] else
        "insufficient independent frozen destination-core support"
        if independent_support < config["protection"]["automatic"]["minimumIndependentReferences"] else None
    )
    return {"decision": "hold" if reason else "admit", "reason": reason or
            f"approved {category} Gallery admission against one frozen all-category reference set"}


LOWER_CATEGORIES = frozenset(("Models", "Prospects", "Potentials"))


def lower_photo_route(policy, category):
    """Individual lower-category route thresholds, separate from group formation gates."""
    lower = policy["photoRouting"].get("lowerCategory") if category in LOWER_CATEGORIES else None
    if lower is None:
        return None
    return {**lower, "minimum": policy["scoreBands"]["orange"]["minimum"]}


def lower_decisive_lead(lead, maximum):
    return lead > maximum and not math.isclose(lead, maximum, rel_tol=0., abs_tol=1e-12)


def evaluate_photo_route(
    category,
    *,
    score,
    margin,
    identity_protected=False,
    photo_protected=False,
    workflow_selected=False,
    policy=None,
    propose=False,
    lower_category_routing=False,
):
    """Decide whether a candidate photo may be routed into an identity."""
    config = policy or default_policy()
    category_rules = config["categoryPolicies"].get(category)
    if category_rules is None:
        raise ValueError(f"category has no likeness policy: {category}")
    score = _number(score, "photo match score")
    margin = _number(margin, "photo match margin", 0.0, 2.0)
    if photo_protected or workflow_selected:
        return {"decision": "keep", "reason": "protected or workflow-selected photo"}
    if identity_protected or category_rules["identityProtectedByDefault"]:
        return {"decision": "blocked", "reason": "protected identity cannot receive automatic moves"}
    routing = config["photoRouting"]
    if type(lower_category_routing) is not bool:
        raise ValueError("lower-category photo routing must be explicit")
    lower = lower_photo_route(config, category) if lower_category_routing else None
    if score < (lower["minimum"] if lower else routing["reviewMinimum"]):
        return {"decision": "no-match", "reason": "below visual review threshold"}
    if (
        (config["status"] == "approved" or propose)
        and category_rules["automaticPhotoRoutingEnabled"]
        and (lower_decisive_lead(margin, lower["reviewMaximumLead"]) if lower else
             score >= category_rules["photoRouteMinimum"] and margin >= category_rules["photoRouteMargin"])
    ):
        return {
            "decision": "auto-route", "reason": "category photo-match thresholds satisfied",
            "authorizationRequired": config["status"] != "approved",
        }
    return {
        "decision": "review",
        "reason": (
            "draft policy; candidate requires visual review"
            if config["status"] == "draft"
            else "photo route does not meet every automatic threshold"
        ),
    }


def render_policy_panel(policy=None):
    """Render the complete, versioned policy in a compact gallery disclosure."""
    config = policy or default_policy()
    status_label = "Draft - review only" if config["status"] == "draft" else "Approved policy"
    raw = html.escape(json.dumps(config, indent=2, ensure_ascii=True))
    return (
        '<details class="policy-panel"><summary>'
        f'Likeness policy: {html.escape(status_label)} | inspect all thresholds'
        f"</summary><pre>{raw}</pre></details>"
    )
