"""The files ST tools publish beside an install's workflows folder (ComfyUI/user/default) for the ST nodes and tabs, and
the one write-if-changed rule every generated file uses (the published files and the repository's web/engines.js).
"""
from __future__ import annotations

import pathlib

ENGINE_CHOICES_FILE = "st-engine-choices.json"  # engines the ST tabs offer and pre-select, by stage
SLOT_CHOICES_FILE = "st-slot-choices.json"  # ST Adaptations' options and choices, built from data/art (Beacon's builder)
WORKSPACE_FILE = "st-workspace.json"  # {"workspace": "Sovereign Test"}; the prefix node's group for workflows naming none


def user_dir(comfy: pathlib.Path) -> pathlib.Path:
    """An install's ComfyUI/user/default, given its ComfyUI folder."""
    return comfy / "user" / "default"


def write_if_changed(path: pathlib.Path, text: str, dry_run: bool = False) -> bool:
    """Writes text (LF line ends) unless the file already holds it; True when it was (or would be) new or changed."""
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return False
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return True
