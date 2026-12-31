"""ST Adaptations: swap the chosen options (slots) in a complete prompt, then render it for the engine that runs it.

Pure, so it is tested outside ComfyUI. The slot rules are Beacon's shared modules (tools/prompts), copied flat into the
node package by bin\\comfy-nodes.cmd; the catalogue is the install's published st-slot-choices.json and the engine
rules the "compose" part of its st-engine-choices.json. Design: docs/design/st-comfyui-panels.md, "Prompt slots in the
nodes and panels".
"""

import json
from pathlib import Path
import sys

try:  # installed: bin\comfy-nodes.cmd copies the shared modules into this package
    from .engine_render import render
    from .slot_choices import NONE, choices_for, entry, variant_of
    from .slot_registry import Registry, SlotError
    from .slot_text import swap
except ImportError:  # the repository: tools/prompts
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "prompts"))
    from engine_render import render  # noqa: E402
    from slot_choices import NONE, choices_for, entry, variant_of  # noqa: E402
    from slot_registry import Registry, SlotError  # noqa: E402
    from slot_text import swap  # noqa: E402

USE_CURRENT = "Use current"  # an option's default: the prompt's own text, no swap
CATALOGUE_FILE = "st-slot-choices.json"  # published per install (ComfyUI/user/default) by comfy-nodes and deploy
SLOTS = ("pose",)  # Phase 1a: Pose only; later slots join as widgets after it


def read_json(path) -> dict | None:
    """A published JSON file, or None when it is missing or unreadable (the node then offers Use current only)."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def option_values(catalogue: dict | None, slot: str) -> list[str]:
    """The drop-down's values: Use current, None only where omittable, then every choice id in the whole library (a set
    narrows what the picker shows, never what a saved workflow may hold)."""
    if not catalogue:
        return [USE_CURRENT]
    ids = [e["id"] for e in choices_for(catalogue, slot)]
    omittable = catalogue.get("slots", {}).get(slot, {}).get("omittable")
    return [USE_CURRENT, *([NONE] if omittable else []), *ids]


def engine_rule(engine: str, engine_choices: dict | None) -> tuple[str, dict | None]:
    """(engine key, its prompt rule) for an engine named in either form (firered, FireRed); ("", None) when unknown or
    the engine has no rule (the standard engine)."""
    wanted = engine.strip().casefold()
    if not wanted:
        return "", None
    for key, rule in ((engine_choices or {}).get("compose") or {}).items():
        if wanted in (key.casefold(), str(rule.get("label", "")).casefold()):
            return key, rule
    return wanted, None


def workflow_stem(source: str, engine_words=()) -> str:
    """The workflow name the engine rendering reads its scene from: the stamped path's stem, a trailing engine word
    dropped (a pre-generated engine copy's own name). A composed copy is stamped with its standard workflow's path."""
    stem = Path(source.replace("\\", "/")).stem if source.strip() else ""
    for word in sorted(engine_words, key=len, reverse=True):
        if word and stem.casefold().endswith("_" + word.casefold()):
            return stem[:-len(word) - 1]
    return stem


def adapt(text: str, adaptations: bool, picks: dict[str, str], override: str, catalogue: dict | None,
          engine: str = "", engine_choices: dict | None = None, source: str = "") -> tuple[str, str, str]:
    """(prompt for the engine, variant, summary). picks: slot -> the drop-down value. Off, or every option at Use
    current with no override: the text is unchanged before rendering. Rendering always runs and is idempotent."""
    report: dict = {}
    if adaptations:
        chosen = {slot: value for slot, value in picks.items() if value and value != USE_CURRENT}
        if (chosen or override.strip()) and not catalogue:
            raise SlotError(f"no published choices ({CATALOGUE_FILE}); run bin\\comfy-nodes.cmd --apply for this install")
        if chosen or override.strip():
            registry = Registry({"slots": catalogue["slots"]})
            text, report = swap(text, registry, {s: entry(catalogue, s, v) for s, v in chosen.items()}, override)
    key, rule = engine_rule(engine, engine_choices)
    words = (engine_choices or {}).get("engineWords") or ()
    rendered = render(text, rule, workflow_stem(source, words))
    variant = variant_of(report)
    return rendered, variant, summary(adaptations, report, catalogue, key, rendered != text)


def _name(catalogue: dict | None, slot: str, choice: str) -> str:
    for e in (catalogue or {}).get("choices", {}).get(slot, []):
        if e["id"] == choice:
            return e.get("name") or choice
    return choice


def summary(adaptations: bool, report: dict, catalogue: dict | None, engine: str, rendered: bool) -> str:
    """What the node shows after a run: each option's outcome, then the engine rendering."""
    if not adaptations:
        lines = ["Adaptations: off (Use current prompt)"]
    elif not report:
        lines = ["Adaptations: on, nothing chosen (prompt unchanged)"]
    else:
        lines = ["Adaptations: on"]
        for slot, r in report.items():
            if slot == "override":
                lines += [f"Override {k}: {v}" for k, v in r["lines"].items()]
                continue
            label = (catalogue or {}).get("slots", {}).get(slot, {}).get("label", slot)
            if r["status"] == "emptied":
                lines.append(f"{label}: None")
                continue
            note = f" (folded into {slot}: {', '.join(r['folded'])})" if r.get("folded") else ""
            lines.append(f"{label}: {_name(catalogue, slot, r['choice'])}{note}")
    lines.append(f"Engine rendering: {engine or 'standard'}" + (" (applied)" if rendered else " (no change)"))
    return "\n".join(lines)
