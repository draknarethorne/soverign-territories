"""Recorded protection descriptions and independent reference selection."""


def describe(record):
    """Describe recorded decisions without asserting fresh confidence."""
    if not record:
        return "No recorded protection decision"
    if record.get("automaticProtectionOverride") == "disabled":
        return "Manual opt-out: auto-protection disabled until explicitly protected again"
    provenance = record.get("protectionProvenance")
    if provenance and record.get("protected"):
        if provenance.get("rule") == "trustedNamedIntake":
            entry = (
                f"A15 green-rival move from {provenance['movedFromFolder']}"
                if provenance.get("movedFromFolder") else "trusted named intake"
            )
            return (
                f"Protected · {entry} · {provenance['homeFolder']} · "
                f"{provenance['band']} ({provenance['ownScore']:.3f}) · run {provenance['runId']}"
            )
        return (
            f"Protected · legacy automatic rule {provenance['recipeVersion']} · "
            f"{provenance['policyVersion']} · {provenance['reason']}"
        )
    return "Explicitly protected" if record.get("protected") else "Unprotected; automatic evidence gates apply"


def _independent(rows, policy):
    maximum = policy["identityActions"]["independentEvidenceMaximumSimilarity"]
    chosen, hashes = [], set()
    for row in sorted(rows, key=lambda item: item["photoId"]):
        if row["sha256"] in hashes:
            continue
        if all(float(row["vector"] @ other["vector"]) <= maximum for other in chosen):
            chosen.append(row)
            hashes.add(row["sha256"])
    return chosen
