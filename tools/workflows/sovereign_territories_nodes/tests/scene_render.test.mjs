// Run: node tools/workflows/sovereign_territories_nodes/tests/scene_render.test.mjs (also run by test_naming.py when Node is available).
// sceneOf and render against the fixture test_adaptations.py checks scene_of and render with, so both keep one rule.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { render } from "../web/engine_render.js";
import { sceneOf } from "../web/scene_naming.js";

const cases = JSON.parse(readFileSync(new URL("./scene_render_cases.json", import.meta.url), "utf-8"));

for (const [path, scene] of cases.scene) assert.equal(sceneOf(path, cases.words), scene, path);
assert.equal(sceneOf("a/Ava_Scene_Garden_FireRed.json"), "Garden_FireRed");  // no engine words: nothing is dropped
for (const c of cases.render) {
  assert.equal(render(c.text, c.rule, c.scene), c.expected, JSON.stringify(c));
  assert.equal(render(c.expected, c.rule, c.scene), c.expected, `idempotent: ${JSON.stringify(c)}`);
}

console.log("scene_render tests passed");
