// Run: node tools/workflows/filename_node/tests/compose.test.mjs (also run by test_naming.py when Node is available).
// test_batch_queue.py checks composeWorkflow against the generated engine workflows; these are the edge cases.
import assert from "node:assert/strict";
import { composeWorkflow, enginePath, enginePrefix, enginePrompt, nameTemplate, qwenPath, templatePath, withEngine }
  from "../web/compose.js";

// Paths: the engine copy beside the Qwen workflow, and back; only generated Qwen names compose.
const qwen = "Female/0_Edit/background/Female_Qwen_Edit_Background.json";
const fire = "Female/0_Edit/background/firered/Female_FireRed_Edit_Background.json";
assert.equal(enginePath(qwen, "firered", "FireRed"), fire);
assert.equal(qwenPath(fire, "firered", "FireRed"), qwen);
assert.equal(enginePath("Female/0_Edit/My_Test.json", "firered", "FireRed"), null);
assert.equal(qwenPath("Female/0_Edit/background/Female_FireRed_Edit_Background.json", "firered", "FireRed"), null);
assert.equal(templatePath({ nodes: [{ type: "STPOCFilenamePrefix" }] }, { template: "ST3_FireRed_Final" }),
  "_templates/ST3_FireRed_Final_V2.json");
assert.equal(templatePath({ nodes: [] }, { template: "ST3_FireRed_Final" }), "_templates/ST3_FireRed_Final.json");

// Output folder: the engine folder after the workflow's folders, before a render subsection; anything else is refused.
assert.equal(enginePrefix("g/female/0_Edit/background/Female_Qwen_Edit_Background", "Female/0_Edit/background",
  "Female_Qwen_Edit_Background", "Female_FireRed_Edit_Background", "firered"),
"g/female/0_Edit/background/firered/Female_FireRed_Edit_Background");
assert.equal(enginePrefix("g/female/5_Scenes/glamour/Pool/Female_Qwen_Scene_Pool", "5_Scenes/glamour",
  "Female_Qwen_Scene_Pool", "Female_FireRed_Scene_Pool", "firered"),
"g/female/5_Scenes/glamour/firered/Pool/Female_FireRed_Scene_Pool");
assert.throws(() => enginePrefix("g/female/other/Female_Qwen_X", "Female/moved", "Female_Qwen_X", "Female_FireRed_X",
  "firered"), /does not follow its workflow folder/);
assert.throws(() => enginePrefix("g/female/x/Renamed", "x", "Female_Qwen_X", "Female_FireRed_X", "firered"),
  /is not its workflow name/);

// FireRed prompts: identity lock before a Prime; Signature's environment moved up, effects appended to scenes.
const fr = { primeFace: "LOCK", envFirst: ["Signature"], fx: "FX" };
assert.equal(enginePrompt(fr, "P", "Female_Qwen_Alpha_1_Prime", "Female/1_Alpha/1_Prime"), "LOCK\n\nP");
assert.equal(enginePrompt(fr, "P", "Female_Qwen_Scene_Pool", "5_Scenes/glamour"), "P\n\nFX");
assert.equal(enginePrompt(fr, "Maintain strict fidelity.\n\nShe stands.\nEnvironment: a hall\n\nLight.",
  "Female_Qwen_Scene_Signature", "5_Scenes/signature"),
"Maintain strict fidelity.\n\nBackground: replace the plain studio backdrop of the incoming image completely with this "
  + "environment: a hall\n\nShe stands.\nLight.\n\nFX");
assert.equal(enginePrompt({}, "P", "Female_Qwen_Scene_Pool", "5_Scenes/glamour"), "P");
assert.equal(nameTemplate("g/female/angelica/1_Alpha/Angelica_Qwen_Alpha", "Angelica"),
  "g/female/{name}/1_Alpha/{name}_Qwen_Alpha_{id}");

// A workflow with nothing to take values from is reported rather than guessed.
const info = { label: "FireRed", template: "ST3_FireRed_Final" };
assert.throws(() => composeWorkflow({ nodes: [] }, { nodes: [] }, qwen, "firered", info, 1), /no Qwen prompt subgraph/);
const graph = (prefix, fields, layout = "Custom") => ({
  definitions: { subgraphs: [{ id: "sg", nodes: [] }] },
  nodes: [{ type: "sg", widgets_values: ["pos", "neg"] }, { type: "SaveImage", widgets_values: [prefix] },
    { type: "STPOCLoadImage", widgets_values: ["a.png"] },
    { type: "STPOCFilenamePrefix", widgets_values: [layout, ...fields] }],
});
// A hand-edited prefix node keeps its own naming and gains the engine (and variant), placed as the standard layout does.
assert.equal(withEngine("{name}/mine_{id}"), "{name}/{engine}/{variant}/mine_{Engine}_{id}");
assert.equal(withEngine("{name}/qwen/{name}_Qwen_look_{id}"), "{name}/{engine}/{variant}/{name}_{Engine}_look_{id}");
assert.equal(withEngine("out/{variant}/single"), "out/{engine}/{variant}/single_{Engine}");
assert.equal(withEngine("x/{engine}/{name}_{id}"), "x/{engine}/{name}_{id}");
const source = graph("g/x/female/0_Edit/background/Female_Qwen_Edit_Background",
  ["{name}/mine_{id}", "Unknown", "", "", "", "", "", "", "Pose"]);
const mine = composeWorkflow(source, graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen, "firered", info, 1);
assert.deepEqual(mine.nodes[3].widgets_values, ["Custom", "{name}/{engine}/{variant}/mine_{Engine}_{id}", "Unknown", "",
  "", "", "", "", "FireRed", "Pose"]);
const preset = composeWorkflow(graph("g/x/female/0_Edit/background/Female_Qwen_Edit_Background",
  ["t", "Unknown", "", "mine", "", "", ""], "Person folder"), graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen,
"firered", info, 1);
assert.deepEqual(preset.nodes[3].widgets_values, ["Person folder", "t", "Unknown", "", "mine", "", "", "", "FireRed", ""]);
const ok = graph("g/female/0_Edit/background/Female_Qwen_Edit_Background", ["t", "Unknown", "", "g", "0_Edit/background",
  "Qwen_Edit_Background", ""]);
const composed = composeWorkflow(ok, graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen, "firered", info, 1);
// A source saved before the engine field gains it; the engine leaves the stage and the label.
assert.deepEqual(composed.nodes[3].widgets_values, ["Custom", "t", "Unknown", "", "g", "0_Edit/background",
  "Edit_Background", "", "FireRed", ""]);
assert.equal(composed.nodes[1].widgets_values[0], "g/female/0_Edit/background/firered/Female_FireRed_Edit_Background");
assert.equal(composed.nodes[2].widgets_values[0], "a.png");
// A render subsection after the engine folder is the variant.
const pool = graph("g/female/5_Scenes/glamour/Pool/Female_Qwen_Scene_Pool", ["t", "Unknown", "", "g", "5_Scenes/glamour",
  "Scene_Pool", "", "Qwen", "Pool"]);
const scene = composeWorkflow(pool, graph("x", ["t", "Unknown", "", "", "", "", "", "", ""]),
  "5_Scenes/glamour/Female_Qwen_Scene_Pool.json", "firered", info, 1);
assert.deepEqual(scene.nodes[3].widgets_values.slice(4), ["g", "5_Scenes/glamour", "Scene_Pool", "", "FireRed", "Pool"]);
// A template from the template list: its own file, and a versioned engine (Qwen_V3) kept whole in the engine field.
const v3 = { label: "Qwen_V3", template: "ST2_Qwen_Edit_V3", file: "ST2_Qwen_Edit_V3.json" };
assert.equal(templatePath(ok, v3), "_templates/ST2_Qwen_Edit_V3.json");
const versioned = composeWorkflow(ok, graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen, "qwen_v3", v3, 1);
assert.equal(versioned.nodes[1].widgets_values[0], "g/female/0_Edit/background/qwen_v3/Female_Qwen_V3_Edit_Background");
assert.deepEqual(versioned.nodes[3].widgets_values.slice(4), ["g", "0_Edit/background", "Edit_Background", "", "Qwen_V3",
  ""]);
console.log("compose tests passed");
