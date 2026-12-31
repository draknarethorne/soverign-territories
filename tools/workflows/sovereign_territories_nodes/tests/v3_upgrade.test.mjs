// v3_upgrade.js: V2 to V3 in place, from the fixture test_v3_upgrade.py also checks tools/workflows/v3_upgrade.py with.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { promptTexts, swapValues, SWAP_DEFAULTS } from "../web/prompt_link.js";
import { upgradeToV3 } from "../web/v3_upgrade.js";
import { workflowVersion } from "../web/workflow_stamps.js";

const shared = JSON.parse(readFileSync(new URL("./v3_upgrade_cases.json", import.meta.url), "utf-8"));
for (const c of shared.cases) {
  const before = structuredClone(c.workflow);
  const r = upgradeToV3(c.workflow, shared.catalogue);
  assert.deepEqual({ workflow: r.workflow, changed: r.changed, slots: r.slots, error: r.error }, c.expected, c.name);
  assert.deepEqual(c.workflow, before, `the input is never changed: ${c.name}`);
}

// The text moves unchanged, the swap node starts at its defaults, and the workflow reads as V3 by its stamp.
const [first, positiveOnly] = shared.cases.map((c) => c.expected.workflow);
assert.deepEqual(promptTexts(first), [shared.cases[0].workflow.nodes.find((n) => n.id === 10).widgets_values[0], "blurry"]);
assert.deepEqual(swapValues(first), SWAP_DEFAULTS);
assert.equal(first.extra.st_version, "V3");
assert.equal(workflowVersion({ ...first, nodes: [] }, { baseline: "V2" }), "V3");
assert.deepEqual(promptTexts(positiveOnly), ["Pose: walking.", ""]);
console.log("v3_upgrade ok");
