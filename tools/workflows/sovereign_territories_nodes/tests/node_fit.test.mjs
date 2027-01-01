// Run: node tools/workflows/sovereign_territories_nodes/tests/node_fit.test.mjs (also run by test_naming.py when Node is available).
// Node fitting: ST Prompt's short negative box, a box fed by a link shrinking, and a minimum size without folded advanced inputs.
import assert from "node:assert/strict";
import { fitMinimumSize, fitTextFields } from "../web/node_fit.js";

const box = (name, options = {}) => ({ name, type: "customtext", options });
const heights = (w) => [w.options.getMinHeight(), w.options.getMaxHeight()];

const prompt = box("prompt");
const negative = box("negative");
const stPrompt = { comfyClass: "STPrompt", widgets: [prompt, negative], inputs: [] };
assert.equal(fitTextFields(stPrompt), 2);
assert.deepEqual(heights(prompt), [160, undefined]);
assert.deepEqual(heights(negative), [56, 110]);
assert.equal(fitTextFields(stPrompt), 0, "fitted once");

// Any node: a wired box shrinks, and gets the frontend's own size back once unwired.
const text = box("positive_prompt", { getMinHeight: () => 50 });
const combo = { name: "sampler", type: "combo", options: {} };
const input = { name: "positive_prompt", widget: { name: "positive_prompt" }, link: 7 };
const other = { type: "Sub", widgets: [text, combo], inputs: [input] };
assert.equal(fitTextFields(other), 1);
assert.deepEqual(heights(text), [0, 0]);
input.link = null;
assert.deepEqual(heights(text), [50, undefined]);
assert.equal(combo.options.getMinHeight, undefined, "only multiline boxes");

// Minimum size: folded advanced inputs are left out while measuring, then shown again; unfolded they count.
const advanced = { name: "fallback_id", options: { advanced: true } };
const alreadyHidden = { name: "gone", options: { advanced: true }, hidden: true };
const plain = { name: "group", options: {} };
const prefix = { widgets: [plain, advanced, alreadyHidden], computeSize() { return [300, 40 * this.widgets.filter((w) => !w.hidden).length]; } };
let folded = true;
assert.equal(fitMinimumSize(prefix, () => folded), true);
assert.deepEqual(prefix.computeSize(), [300, 40]);
assert.equal(advanced.hidden, false, "shown again after measuring");
assert.equal(alreadyHidden.hidden, true, "a hidden input stays hidden");
folded = false;
assert.deepEqual(prefix.computeSize(), [300, 80]);
assert.equal(fitMinimumSize(prefix, () => true), false, "wrapped once");
assert.equal(fitMinimumSize({ widgets: [plain], computeSize: () => [1, 1] }, () => true), false, "no advanced inputs, no wrap");
console.log("node_fit tests passed");
