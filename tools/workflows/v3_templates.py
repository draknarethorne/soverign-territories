"""The V3 stage templates (PV5, Phase 1a): each `<name>_V3.json` is its `<name>_V2.json` twin upgraded by the shared
V2-to-V3 rule (`v3_upgrade.upgrade_to_v3`: ST Prompt and ST Adaptations in front of the prompt subgraph, the text moved
unchanged, stamped `extra.st_version: "V3"`). A hand arrangement already in the V3 file is kept. Built by
`python tools/workflows/v2_workflows.py templates [--apply]` after the V2 twins, so one command keeps all of them current.
"""
from __future__ import annotations

import json
import pathlib
import uuid

from v2_workflows import TEMPLATES, keep_layout, template_text
from v3_upgrade import upgrade_to_v3

# Phase 1a: the first V3 template only (Qwen21 is V3's standard engine; user, December 31).
V3_TEMPLATES = ("ST2_Qwen21_Edit",)


def build_v3(v2: dict, name: str) -> dict:
    result = upgrade_to_v3(v2, None)
    if result["error"]:
        raise ValueError(f"{name}_V2.json: {result['error']}")
    wf = result["workflow"]
    wf["id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sovereign-v3-template/{name}_V3"))  # ComfyUI keys tabs by id
    return wf


def build_templates(apply: bool, folder: pathlib.Path = TEMPLATES) -> list[str]:
    """Write each V3 template whose content differs from its V2 twin's upgrade; returns the names that differ."""
    changed = []
    for name in V3_TEMPLATES:
        source, target = folder / f"{name}_V2.json", folder / f"{name}_V3.json"
        if not source.is_file():
            continue
        built = build_v3(json.loads(source.read_text(encoding="utf-8")), name)
        if target.is_file():
            built = keep_layout(built, json.loads(target.read_text(encoding="utf-8")))
        text = template_text(built)
        state = "current" if target.is_file() and target.read_text(encoding="utf-8") == text else (
            "update" if target.is_file() else "new")
        print(f"  {state:8} {target.name}")
        if state != "current":
            changed.append(target.name)
            if apply:
                target.write_text(text, encoding="utf-8")
    print(f"{len(changed)} V3 template file(s) to write ({'applied' if apply else 'preview; add --apply to write'})")
    return changed
