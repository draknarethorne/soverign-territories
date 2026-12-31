// Run: node tools/workflows/sovereign_territories_nodes/tests/preset_sync.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { attachPresets, SAVED } from "../web/preset_sync.js";

const presets = { "Character folder and file": "{group}/{character}/{stage}/{character}_{label}_{name}_{id}" };
const [preset, pattern] = Object.entries(presets)[0];

function node(layout = "Custom", template = "{group}/{character}/{stage}/mine_{id}") {
  return { widgets: [{ name: "layout", value: layout }, { name: "custom_template", value: template }] };
}
const pick = (n, value) => { n.widgets[0].value = value; n.widgets[0].callback(value); };
const type = (n, value) => { n.widgets[1].value = value; n.widgets[1].callback(value); };

// Picking a preset shows its pattern; picking Custom brings the typed template back.
let n = node();
attachPresets(n, presets);
pick(n, preset);
assert.equal(n.widgets[1].value, pattern);
assert.equal(n.properties[SAVED], "{group}/{character}/{stage}/mine_{id}");
pick(n, "Custom");
assert.equal(n.widgets[1].value, "{group}/{character}/{stage}/mine_{id}");
assert.ok(!(SAVED in n.properties));

// Editing the shown pattern switches to Custom and keeps the edit.
pick(n, preset);
type(n, pattern + "_v2");
assert.equal(n.widgets[0].value, "Custom");
assert.equal(n.widgets[1].value, pattern + "_v2");
assert.ok(!(SAVED in n.properties));

// A workflow saved with a preset and an old template shows the preset's pattern once loaded.
n = node(preset, "POC/{name}/{id}");
attachPresets(n, presets).layoutChanged();
assert.equal(n.widgets[1].value, pattern);
assert.equal(n.properties[SAVED], "POC/{name}/{id}");

// Custom with nothing saved, and a second attach, change nothing.
n = node();
const sync = attachPresets(n, presets);
sync.layoutChanged();
assert.equal(n.widgets[1].value, "{group}/{character}/{stage}/mine_{id}");
assert.equal(attachPresets(n, presets), null);
console.log("preset_sync ok");
