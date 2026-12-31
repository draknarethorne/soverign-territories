"""Find and swap slot lines in a complete prompt.

A slot line is `Keyword: value` on its own line, the keyword registered in the slot registry (active or legacy).
Swapping replaces only line values, keeps the keyword as written, and never appends a missing line: a chosen
slot's parts whose own line is absent fold into the slot's primary line; a missing primary line is an error.
With nothing chosen and no override the text is returned unchanged (exact pass-through).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

try:  # the node package (flat copy)
    from .slot_registry import Registry, SlotError
except ImportError:  # the repository: tools/prompts
    from slot_registry import Registry, SlotError

LINE = re.compile(r"^(?P<kw>[A-Z][A-Za-z'-]*(?: (?:&|[A-Za-z'-]+))*):[ \t]*(?P<value>.*)$", re.M)


@dataclass(frozen=True)
class Found:
    slot: str
    line: str
    keyword: str
    legacy: bool
    start: int  # value span in the text
    end: int
    value: str


def slots_in(text: str, registry: Registry) -> tuple[list[Found], list[str]]:
    """The registered slot lines in a prompt, and problems (duplicate line, legacy keyword)."""
    found, problems, seen = [], [], set()
    for m in LINE.finditer(text):
        hit = registry.keyword(m.group("kw"))
        if not hit:
            continue
        slot, line, legacy = hit
        found.append(Found(slot.id, line.key, m.group("kw"), legacy, m.start("value"), m.end("value"), m.group("value")))
        if (slot.id, line.key) in seen:
            problems.append(f"{slot.id}: duplicate '{line.keyword}:' line")
        seen.add((slot.id, line.key))
        if legacy:
            problems.append(f"{slot.id}: legacy keyword '{m.group('kw')}:' (active '{line.keyword}:')")
    return found, problems


def _sentence(part: str) -> str:
    part = part.strip()
    return part if not part or part[-1] in ".!?;" else part + "."


def _apply(text: str, edits: list[tuple[int, int, str]]) -> str:
    for start, end, value in sorted(edits, reverse=True):
        text = text[:start] + value + text[end:]
    return text


def _lines_of(found: list[Found], slot_id: str) -> dict[str, Found]:
    out: dict[str, Found] = {}
    for f in found:
        if f.slot == slot_id:
            if f.line in out:
                raise SlotError(f"{slot_id}: the prompt has more than one '{f.keyword}:' line")
            out[f.line] = f
    return out


def swap(text: str, registry: Registry, choices: dict[str, dict | None], override: str = "") -> tuple[str, dict]:
    """Swap the chosen slots. choices: slot id -> a published choice entry ({"id", "lines": {line key: text}}) or
    None (empty the slot, only where omittable); an absent slot is kept. override: `Keyword: value` lines applied
    after the choices. Returns the new text and a report per slot."""
    if not choices and not override.strip():
        return text, {}
    found, _ = slots_in(text, registry)
    edits: list[tuple[int, int, str]] = []
    report: dict[str, dict] = {}
    for slot_id, entry in choices.items():
        slot = registry.slot(slot_id)
        present = _lines_of(found, slot_id)
        if entry is None:
            if not slot.omittable:
                raise SlotError(f"{slot_id}: cannot be emptied")
            for f in present.values():
                line_start = text.rfind("\n", 0, f.start) + 1
                line_end = text.find("\n", f.end)
                edits.append((line_start, len(text) if line_end < 0 else line_end + 1, ""))
            report[slot_id] = {"status": "emptied", "lines": sorted(present)}
            continue
        if not slot.swappable:
            raise SlotError(f"{slot_id}: not swappable")
        primary = present.get(slot.primary)
        if primary is None:
            raise SlotError(f"{slot_id}: the prompt has no '{slot.line(slot.primary).keyword}:' line "
                            f"for choice '{entry.get('id')}'")
        parts = entry.get("lines") or {}
        unknown = set(parts) - {ln.key for ln in slot.lines}
        if unknown:
            raise SlotError(f"{slot_id}: choice '{entry.get('id')}' has unknown lines {sorted(unknown)}")
        replaced, folded = [], []
        for line in slot.lines:
            if line.key not in parts or line.key == slot.primary:
                continue
            if line.key in present:
                f = present[line.key]
                edits.append((f.start, f.end, parts[line.key].strip()))
                replaced.append(line.key)
            else:
                folded.append(line.key)
        main = [_sentence(parts[k]) for k in folded] + [parts.get(slot.primary, "").strip()]
        edits.append((primary.start, primary.end, " ".join(p for p in main if p)))
        replaced.append(slot.primary)
        untouched = sorted(set(present) - set(replaced))
        report[slot_id] = {"status": "swapped", "choice": entry.get("id"), "replaced": replaced, "folded": folded,
                           "untouched": untouched}
    text = _apply(text, edits)
    if override.strip():
        text, report["override"] = _override(text, registry, override)
    return text, report


def _override(text: str, registry: Registry, override: str) -> tuple[str, dict]:
    applied = {}
    for raw in override.splitlines():
        if not raw.strip():
            continue
        m = LINE.match(raw.strip())
        hit = registry.keyword(m.group("kw")) if m else None
        if not hit:
            raise SlotError(f"override: '{raw.strip()}' is not a registered 'Keyword: value' line")
        slot, line, _ = hit
        found, _ = slots_in(text, registry)
        present = _lines_of(found, slot.id)
        if line.key not in present:
            raise SlotError(f"override: the prompt has no '{line.keyword}:' line")
        f = present[line.key]
        text = text[:f.start] + m.group("value").strip() + text[f.end:]
        applied[f"{slot.id}.{line.key}"] = m.group("value").strip()
    return text, {"status": "override", "lines": applied}
