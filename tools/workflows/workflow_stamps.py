"""The ST stamps a workflow carries in workflow.extra: the Python twin of
sovereign_territories_nodes/web/workflow_stamps.js, kept equal by the shared fixture
sovereign_territories_nodes/tests/workflow_stamps_cases.json (docs/design/st-comfyui-panels.md, "Workflow stamps").

- extra.st_version: the template version. Each master template carries its own; the generator keeps the template's
  extra as it refills, and ST Upgrade writes it as it adds the V3 nodes (Q-095bbee8af3a-15). Without a stamp, a graph
  holding ST Prompt reads as V3, and anything else as the baseline.
- extra.st_set: the art set whose choices ST Adaptations offers. A filled `set` widget on the node overrides it.
"""
from __future__ import annotations

from prompt_link import SWAP, SWAP_WIDGETS, prompt_texts

VERSION_KEY = "st_version"
SET_KEY = "st_set"
PROMPT_NODE_VERSION = "V3"  # the version that introduced ST Prompt: the fallback for an unstamped graph holding it


def _extra(wf: dict) -> dict:
    extra = wf.get("extra")
    return extra if isinstance(extra, dict) else {}


def workflow_version(wf: dict, versions: dict) -> str:
    """The workflow's template version: its st_version stamp, else V3 when it holds ST Prompt, else the baseline.
    versions: the registry's versions ({"baseline", "standardByVersion", ...}, as in web/engines.js)."""
    stamp = _extra(wf).get(VERSION_KEY)
    if isinstance(stamp, str) and stamp.strip():
        return stamp.strip()
    return PROMPT_NODE_VERSION if prompt_texts(wf) is not None else versions["baseline"]


def standard_engine(wf: dict, versions: dict) -> str:
    """The standard engine of the workflow's version (the registry's standard for a version it does not list)."""
    return versions["standardByVersion"].get(workflow_version(wf, versions), versions["standard"])


def workflow_set(wf: dict) -> str:
    """The art set ST Adaptations offers: the node's filled `set` widget (an override), else extra.st_set, else ""."""
    node = next((n for n in wf.get("nodes") or [] if n.get("type") == SWAP), None)
    values = (node or {}).get("widgets_values")
    at = SWAP_WIDGETS.index("set")
    own = values[at] if isinstance(values, list) and len(values) > at else ""
    if isinstance(own, str) and own.strip():
        return own.strip()
    stamp = _extra(wf).get(SET_KEY)
    return stamp.strip() if isinstance(stamp, str) else ""
