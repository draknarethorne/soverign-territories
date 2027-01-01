"""The negative-prompt line of a swapped option (Q-3747a11e71cd-12, option (a)).

A catalogue choice may carry "negatives" (a body view's list as written). The generator writes them as the negative
prompt's first line, ", ".join(negatives) + ",", so a swapped pose must carry its own line, not the default's. No
marker: the first line is the current option's when it equals any published choice's line (spaces trimmed).
Pure, so it is tested outside ComfyUI; ST Adaptations calls it after the positive swap.
"""

try:  # installed: the node package
    from .adaptations import NONE, USE_CURRENT
except ImportError:  # the tests: the package folder on sys.path
    from adaptations import NONE, USE_CURRENT  # noqa: E402


def negative_line(entry: dict | None) -> str:
    """The line the generator writes for a choice, or "" when it has no negatives."""
    items = [str(n).strip() for n in (entry or {}).get("negatives") or () if str(n).strip()]
    return ", ".join(items) + "," if items else ""


def swap_negative(negative: str, adaptations: bool, picks: dict[str, str], catalogue: dict | None) -> tuple[str, str]:
    """(negative for the engine, a summary line or ""). Off, or no option chosen: the negative unchanged, byte for byte.
    A chosen option replaces the first line when it is a published choice's line (dropped when the choice has none),
    else adds its line first and keeps the written negative below it."""
    chosen = {s: v for s, v in picks.items() if v and v != USE_CURRENT} if adaptations else {}
    if not chosen or not catalogue:
        return negative, ""
    text, notes = negative, []
    for slot, choice in chosen.items():
        entries = catalogue.get("choices", {}).get(slot, [])
        known = {line for line in (negative_line(e) for e in entries) if line}
        wanted = "" if choice == NONE else negative_line(next((e for e in entries if e.get("id") == choice), None))
        first, newline, rest = text.partition("\n")
        label = catalogue.get("slots", {}).get(slot, {}).get("label", slot)
        if first.strip() in known:
            if wanted == first.strip():
                outcome = "kept"
            elif wanted:
                text, outcome = wanted + newline + rest, "replaced"
            else:
                text, outcome = rest, "removed"
            notes.append(f"{label} negative: {outcome}")
        elif wanted:
            text = wanted + ("\n" + text if text else "")
            notes.append(f"{label} negative: added")
    return text, "\n".join(notes)
