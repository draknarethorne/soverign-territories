"""Engine rendering of a complete prompt: the one rule set the generator (engine_prompt) and the panels
(compose.js enginePrompt) both apply. Idempotent, so the ST Adaptations node can always run it.

rule: an engine's prompt rules as `compose_rules` publishes them: `envFirst` (scene names whose Environment line
moves up beside the fidelity paragraph as a backdrop replacement) and `fx` (a paragraph appended to every scene).
"""
from __future__ import annotations

import re

SCENE = re.compile(r"_Scene_(.+)$")
ENVIRONMENT = re.compile(r"^Environment: (.*)\n\n?", re.M)
FIDELITY = re.compile(r"^Maintain strict fidelity.*\n\n", re.M)
BACKDROP = "Background: replace the plain studio backdrop of the incoming image completely with this environment: "


def render(text: str, rule: dict | None, workflow_name: str) -> str:
    """The prompt the engine should get. workflow_name: the Qwen-named workflow stem (…_Scene_<Name>)."""
    scene = SCENE.search(workflow_name or "")
    if not rule or not scene:
        return text
    if scene.group(1) in (rule.get("envFirst") or []):
        env = ENVIRONMENT.search(text)
        if env:
            rest = text[:env.start()] + text[env.end():]
            anchor = FIDELITY.search(rest)
            if anchor:
                text = rest[:anchor.end()] + BACKDROP + env.group(1) + "\n\n" + rest[anchor.end():]
    fx = rule.get("fx")
    if fx and not text.endswith(fx):
        text = text + "\n\n" + fx
    return text
