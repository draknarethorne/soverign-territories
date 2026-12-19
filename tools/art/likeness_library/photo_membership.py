"""Presentation of assignment and entry evidence recorded on individual photos."""


def label(membership):
    disposition = membership.get("assignmentDisposition")
    status = membership.get("status")
    if disposition == "provisional":
        return "Provisional container; not a certified identity; no reference authority"
    if disposition == "tentative-parent":
        return "Tentative parent assignment; no reference authority"
    if status == "supported" and membership.get("personId"):
        return "Assigned to identity"
    if status == "unresolved":
        return "Unresolved"
    if status == "quality-hold":
        return "Quality hold; no reference authority"
    if status == "tentative":
        return "Tentative; no reference authority"
    return "Unassigned"


def entry_text(membership):
    """Explain how a photo entered the library; evidence, not a rule."""
    entry = ((membership or {}).get("assignmentEvidence") or {}).get("entry")
    if not isinstance(entry, dict):
        return None
    origin, supplied = entry.get("origin"), entry.get("suppliedFolder")
    if origin == "trustedFolder":
        text = f"Entry: own trusted folder {supplied}"
    elif origin == "trustedRival" and entry.get("rule") == "green-rival-lead":
        text = f"Entry: trusted rival from {supplied} · A15 green-rival move"
    elif origin == "trustedRival":
        text = f"Entry: trusted rival from {supplied} · rival match, nonvoting"
    elif origin == "nonTrusted":
        text = "Entry: non-trusted source"
    else:
        return None
    if entry.get("sourcePath"):
        text += f" · source {entry['sourcePath']}"
    if entry.get("runId"):
        text += f" · run {entry['runId']}"
    return text
