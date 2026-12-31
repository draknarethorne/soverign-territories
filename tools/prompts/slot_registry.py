"""The prompt slot registry: which slots exist and which keyword lines carry them.

Shared by the generator, the slot checker, ST Upgrade and the ST Adaptations node, so it imports nothing from the
repository: `comfy-nodes` copies it flat into the node package (as it does `prefix_naming.py`).
Contract: docs/design/art-prompt-slots.md, "Shared slot module contract".
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


class SlotError(ValueError):
    """A prompt cannot be swapped as asked (unknown slot or choice, missing line). Never silently kept."""


@dataclass(frozen=True)
class SlotLine:
    key: str
    keyword: str
    legacy: tuple[str, ...] = ()


@dataclass(frozen=True)
class Slot:
    id: str
    label: str
    group: str
    lines: tuple[SlotLine, ...]
    primary: str
    swappable: bool = True
    omittable: bool = False

    def line(self, key: str) -> SlotLine:
        for line in self.lines:
            if line.key == key:
                return line
        raise SlotError(f"{self.id}: no line '{key}'")


class Registry:
    def __init__(self, data: dict):
        self.slots: dict[str, Slot] = {}
        self._keywords: dict[str, tuple[Slot, SlotLine, bool]] = {}
        for slot_id, conf in data.get("slots", {}).items():
            lines = tuple(SlotLine(ln["key"], ln["keyword"], tuple(ln.get("legacy", ()))) for ln in conf["lines"])
            slot = Slot(slot_id, conf.get("label", slot_id), conf.get("group", conf.get("label", slot_id)), lines,
                        conf.get("primary", lines[0].key), conf.get("swappable", True), conf.get("omittable", False))
            slot.line(slot.primary)
            self.slots[slot_id] = slot
            for line in lines:
                for word, legacy in [(line.keyword, False)] + [(w, True) for w in line.legacy]:
                    if word in self._keywords:
                        raise SlotError(f"keyword '{word}' is registered twice")
                    self._keywords[word] = (slot, line, legacy)

    @classmethod
    def from_file(cls, path: str | Path) -> "Registry":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def slot(self, slot_id: str) -> Slot:
        try:
            return self.slots[slot_id]
        except KeyError:
            raise SlotError(f"unknown slot '{slot_id}'") from None

    def keyword(self, word: str) -> tuple[Slot, SlotLine, bool] | None:
        """(slot, line, is_legacy) for a line keyword, or None when it is not registered."""
        return self._keywords.get(word)

    def published(self) -> dict:
        """The registry part the panels need, written into st-slot-choices.json."""
        return {s.id: {"label": s.label, "group": s.group, "omittable": s.omittable, "swappable": s.swappable,
                       "primary": s.primary,
                       "lines": [{"key": ln.key, "keyword": ln.keyword, "legacy": list(ln.legacy)} for ln in s.lines]}
                for s in self.slots.values()}
