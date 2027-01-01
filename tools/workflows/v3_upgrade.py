"""V2 to V3 in place (docs/design/st-comfyui-panels.md "ST Upgrade"): the Python twin of
sovereign_territories_nodes/web/v3_upgrade.js, kept equal by the shared fixture
sovereign_territories_nodes/tests/v3_upgrade_cases.json. ST Prompt and ST Adaptations go in front of the engine's
prompt subgraph, its text moves into ST Prompt unchanged, and the workflow is stamped V3. One rule for ST Upgrade and
deploy convert.
"""
from __future__ import annotations

import copy
from pathlib import Path
import sys

from prompt_link import link_prompt_nodes, prompt_instance, prompt_texts
from workflow_stamps import VERSION_KEY

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prompts"))
from slot_text import LINE  # noqa: E402  Beacon's slot-line rule, shared rather than copied

V3 = "V3"


def instance_prompts(node: dict) -> list[str]:
    """[positive, negative] the prompt subgraph instance holds; the negative "" for an engine that takes only a positive
    prompt (FireRed and Ideogram: their second value is the turbo switch)."""
    named = node.get("widgets_values_named")
    if isinstance(named, dict) and isinstance(named.get("prompt"), str):
        return [named["prompt"], named["prompt_1"] if isinstance(named.get("prompt_1"), str) else ""]
    v = node["widgets_values"]
    return [v[0], v[1] if isinstance(v[1], str) else ""]


def slots_found(text: str, catalogue: dict | None) -> list[dict]:
    """The options (slots) whose lines the text holds, from the published catalogue's line keywords (legacy ones too):
    [{"slot", "lines": [keyword as written]}], in catalogue order."""
    written = [m.group(1) for m in LINE.finditer(text or "")]
    out = []
    for slot, rule in ((catalogue or {}).get("slots") or {}).items():
        keywords = {kw for line in rule.get("lines") or [] for kw in (line.get("keyword"), *(line.get("legacy") or []))}
        lines = [kw for kw in written if kw in keywords]
        if lines:
            out.append({"slot": slot, "lines": lines})
    return out


def upgrade_to_v3(workflow: dict, catalogue: dict | None) -> dict:
    """{"workflow", "changed", "slots", "error"}: a copy upgraded to V3, or the graph unchanged when it already holds
    ST Prompt. error names why a graph cannot be upgraded (no prompt subgraph); the workflow is then the original."""
    texts = prompt_texts(workflow)
    if texts is not None:
        return {"workflow": workflow, "changed": False, "slots": slots_found(texts[0], catalogue), "error": ""}
    wf = copy.deepcopy(workflow)
    target = prompt_instance(wf)
    if target is None:
        return {"workflow": workflow, "changed": False, "slots": [], "error": "no prompt subgraph with a text prompt in it"}
    prompt, negative = instance_prompts(target)
    link_prompt_nodes(wf, target, prompt, negative)
    wf["extra"] = {**(wf["extra"] if isinstance(wf.get("extra"), dict) else {}), VERSION_KEY: V3}
    return {"workflow": wf, "changed": True, "slots": slots_found(prompt, catalogue), "error": ""}
