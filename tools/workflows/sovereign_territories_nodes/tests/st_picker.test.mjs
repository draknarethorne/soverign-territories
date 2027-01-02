// Run: node tools/workflows/sovereign_territories_nodes/tests/st_picker.test.mjs (also run by test_naming.py when Node is available)
// The pop-up checkbox list's filter and grouping.
import assert from "node:assert/strict";
import { filterItems, groupItems } from "../web/st_picker.js";

const items = [{ id: "kneel", label: "Kneeling", group: "Action" }, { id: "slow-walk", label: "Slow walk", group: "Walking" },
  { id: "crouched-forward-camera", label: "Crouched forward", group: "Action" }, { id: "plain", label: "Plain" }];

// A blank filter keeps all; every word must match the label, group or id, in any case.
assert.equal(filterItems(items, "  "), items);
assert.deepEqual(filterItems(items, "ACTION").map((i) => i.id), ["kneel", "crouched-forward-camera"]);
assert.deepEqual(filterItems(items, "action camera").map((i) => i.id), ["crouched-forward-camera"]);
assert.deepEqual(filterItems(items, "walk slow").map((i) => i.id), ["slow-walk"]);
assert.deepEqual(filterItems(items, "nothing"), []);

// Show only chosen: just the picked items, still narrowed by the filter.
assert.deepEqual(filterItems(items, "", new Set(["plain", "kneel"])).map((i) => i.id), ["kneel", "plain"]);
assert.deepEqual(filterItems(items, "kneel", new Set(["plain", "kneel"])).map((i) => i.id), ["kneel"]);

// Groups in first-seen order, members kept in order; an item without a group comes under "".
assert.deepEqual(groupItems(items).map((g) => [g.group, g.items.map((i) => i.id)]),
  [["Action", ["kneel", "crouched-forward-camera"]], ["Walking", ["slow-walk"]], ["", ["plain"]]]);
console.log("st_picker ok");
