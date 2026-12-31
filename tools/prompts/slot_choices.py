"""Read the published slot catalogue (st-slot-choices.json) and name a swapped prompt's variant.

Catalogue shape: {"version", "slots": {slot: registry part}, "choices": {slot: [entry, ...]},
"sets": {"<set>": {slot: [choice id, ...]}}}; an entry is {"id", "name", "group", "lines": {line key: text}}.
The whole library is "choices"; a set lists the ids it offers (empty or missing: the whole library).
"""
from __future__ import annotations

import json
from pathlib import Path

try:  # the node package (flat copy)
    from .slot_registry import SlotError
except ImportError:  # the repository: tools/prompts
    from slot_registry import SlotError

NONE = "None"


def load_choices(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def choices_for(catalogue: dict, slot: str, set_name: str = "") -> list[dict]:
    """The entries a slot offers for a set (whole library when the set is blank or lists none), library order."""
    entries = catalogue.get("choices", {}).get(slot, [])
    ids = catalogue.get("sets", {}).get(set_name, {}).get(slot) if set_name else None
    if not ids:
        return list(entries)
    wanted = set(ids)
    return [e for e in entries if e["id"] in wanted]


def combo_values(catalogue: dict, slot: str, set_name: str = "") -> list[str]:
    """Combo widget values: choice ids, with None first only where the slot is omittable."""
    ids = [e["id"] for e in choices_for(catalogue, slot, set_name)]
    return ([NONE] if catalogue.get("slots", {}).get(slot, {}).get("omittable") else []) + ids


def entry(catalogue: dict, slot: str, choice_id: str) -> dict | None:
    """A choice by id from the whole library (a saved workflow keeps working if its set narrows), None for None."""
    if choice_id == NONE:
        return None
    for e in catalogue.get("choices", {}).get(slot, []):
        if e["id"] == choice_id:
            return e
    raise SlotError(f"{slot}: unknown choice '{choice_id}'")


def variant_of(report: dict) -> str:
    """The variant name a swap gives the output (blank: none). One swapped slot names it by its choice id;
    overrides give no variant. Several swapped slots wait on Q-095bbee8af3a-1."""
    swapped = [r["choice"] for k, r in report.items() if k != "override" and r.get("status") == "swapped"]
    if len(swapped) > 1:
        raise SlotError("several swapped slots: the variant rule is not decided yet (Q-095bbee8af3a-1)")
    return swapped[0] if swapped else ""
