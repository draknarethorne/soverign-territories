"""The scene a workflow renders, read from its path: the one rule the generator (engine_prompt), the ST Adaptations
node and compose.js share for engine rendering (docs/design/art-prompt-slots.md, shared slot module contract).

Standard library only and no file access: bin\\comfy-nodes.cmd copies this file unchanged into each install's node
package; edit it here.

- scene_of(path, engine_words): "Garden" for .../Ava_Qwen_Scene_Garden.json, also for a pre-generated engine copy
  named ..._Scene_Garden_FireRed when "FireRed" is among engine_words; "" for a workflow that is not a scene.
  V3 short names (open-topics AT30) will read the scene from the folder layout here, once approved.
"""
from __future__ import annotations

import re

SCENE = re.compile(r"_Scene_(.+)$")


def scene_of(path: str, engine_words=()) -> str:
    name = (path or "").replace("\\", "/").rsplit("/", 1)[-1]
    if name.casefold().endswith(".json"):
        name = name[:-len(".json")]
    for word in sorted(engine_words, key=len, reverse=True):
        if word and name.casefold().endswith("_" + word.casefold()):
            name = name[:-len(word) - 1]
            break
    match = SCENE.search(name)
    return match.group(1) if match else ""
