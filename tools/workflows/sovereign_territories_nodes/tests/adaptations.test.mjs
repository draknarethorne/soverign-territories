// Run: node tools/workflows/sovereign_territories_nodes/tests/adaptations.test.mjs (also run by test_naming.py when Node is available).
// ST Adaptations' drop-down: labels and the set-narrowed values.
import assert from "node:assert/strict";
import { NONE, USE_CURRENT, attachAdaptations, choiceLabel, optionValues } from "../web/adaptations.js";

const catalogue = {
  slots: { pose: { omittable: false }, lighting: { omittable: true } },
  choices: {
    pose: [{ id: "bow-draw-aim", name: "Bow Draw and Aim", group: "action" }, { id: "slow-walk", name: "Slow walk", group: "walking-poses" }],
    lighting: [{ id: "warm", name: "Warm" }],
  },
  sets: { "sovereign-females": { pose: ["slow-walk"] } },
};

assert.equal(choiceLabel(catalogue, "pose", "bow-draw-aim"), "Action › Bow Draw and Aim");
assert.equal(choiceLabel(catalogue, "pose", "slow-walk"), "Walking poses › Slow walk");
assert.equal(choiceLabel(catalogue, "lighting", "warm"), "Warm");
assert.equal(choiceLabel(catalogue, "pose", USE_CURRENT), USE_CURRENT);
assert.equal(choiceLabel(catalogue, "pose", "gone"), "gone");

// Blank or unknown set: the whole library; a set narrows; None only where omittable; a saved value stays offered.
assert.deepEqual(optionValues(catalogue, "pose", "", USE_CURRENT), [USE_CURRENT, "bow-draw-aim", "slow-walk"]);
assert.deepEqual(optionValues(catalogue, "pose", "nope", USE_CURRENT), [USE_CURRENT, "bow-draw-aim", "slow-walk"]);
assert.deepEqual(optionValues(catalogue, "pose", "sovereign-females", "bow-draw-aim"), [USE_CURRENT, "slow-walk", "bow-draw-aim"]);
assert.deepEqual(optionValues(catalogue, "lighting", "", NONE), [USE_CURRENT, NONE, "warm"]);

// Attached to a node: labels on the pose widget, and editing the set narrows the values.
const pose = { name: "pose", value: USE_CURRENT, options: { values: [] } };
const set = { name: "set", value: "" };
const node = { widgets: [{ name: "adaptations", value: false }, pose, set] };
attachAdaptations(node, catalogue);
assert.equal(pose.options.getOptionLabel("slow-walk"), "Walking poses › Slow walk");
assert.equal(pose.options.values.length, 3);
set.value = "sovereign-females";
set.callback();
assert.deepEqual(pose.options.values, [USE_CURRENT, "slow-walk"]);
assert.equal(attachAdaptations(node, catalogue), null);

console.log("adaptations tests passed");
