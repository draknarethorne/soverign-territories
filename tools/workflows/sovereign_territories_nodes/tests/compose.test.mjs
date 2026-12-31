// Run: node tools/workflows/sovereign_territories_nodes/tests/compose.test.mjs (also run by test_naming.py when Node is available).
// test_batch_queue.py checks composeWorkflow against the generated engine workflows; these are the edge cases.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { DEFAULT_LAYOUT, LAYOUTS, composeWorkflow, convertedPrefix, enginePath, enginePrefix, enginePrompt, graphEngine,
  handPrefix, placeEngine, prefixNote, qwenPath, templatePath, withEngine, withEngineField, withVariant } from "../web/compose.js";

// The shared conversion rule: the same cases and layouts as prefix_naming.converted_prefix (test_naming.py).
const shared = JSON.parse(readFileSync(new URL("./converted_prefix_cases.json", import.meta.url), "utf-8"));
assert.deepEqual(LAYOUTS, shared.layouts);
for (const c of shared.cases) {
  assert.deepEqual(convertedPrefix(c.values, c.group), c.error ? null : [c.expected, c.replaced], c.name);
}
const DEFAULT = LAYOUTS[DEFAULT_LAYOUT];
const blank = (group = "") => [DEFAULT_LAYOUT, DEFAULT, "Unknown", "", group, "", "", "", "", ""];
assert.equal(withVariant("{group}/{stage}/{name}"), "{group}/{stage}/{variant}/{name}");
assert.equal(withVariant("{group}/{name}"), "{group}/{name}");

// Paths: the engine copy beside the Qwen workflow, and back; a hand-named workflow's copy carries the engine last.
const qwen = "Female/0_Edit/background/Female_Qwen_Edit_Background.json";
const fire = "Female/0_Edit/background/firered/Female_FireRed_Edit_Background.json";
assert.equal(enginePath(qwen, "firered", "FireRed"), fire);
assert.equal(qwenPath(fire, "firered", "FireRed"), qwen);
assert.equal(enginePath("Female/0_Edit/My_Test.json", "firered", "FireRed"), "Female/0_Edit/firered/My_Test_FireRed.json");
assert.equal(qwenPath("Female/0_Edit/firered/My_Test_FireRed.json", "firered", "FireRed"), "Female/0_Edit/My_Test.json");
assert.equal(qwenPath("Female/0_Edit/firered/Mine_FireRed_Look_FireRed.json", "firered", "FireRed"),
  "Female/0_Edit/Mine_FireRed_Look.json");
assert.equal(qwenPath("Female/0_Edit/background/Female_FireRed_Edit_Background.json", "firered", "FireRed"), null);
// A hand-made name following its folder carries the engine after the folder's words, its variant after it, and back.
for (const [own, copy] of [
  ["_c/0_Edit/0b_Background/0b_Background_Custom_Bare.json", "_c/0_Edit/0b_Background/firered/0b_Background_FireRed_Custom_Bare.json"],
  ["_o/0_Edit/0b_Background/Edit_0b_Background_Bare.json", "_o/0_Edit/0b_Background/firered/Edit_0b_Background_FireRed_Bare.json"],
  ["_o/1_Alpha/1_Prime/Alpha_1_Prime.json", "_o/1_Alpha/1_Prime/firered/Alpha_1_Prime_FireRed.json"]]) {
  assert.equal(enginePath(own, "firered", "FireRed"), copy);
  assert.equal(qwenPath(copy, "firered", "FireRed"), own);
}
assert.equal(templatePath({ nodes: [{ type: "STFilenamePrefix" }] }, { template: "ST3_FireRed_Final" }),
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

// FireRed prompts: a Prime is unchanged; Signature's environment moved up, effects appended to scenes.
const fr = { envFirst: ["Signature"], fx: "FX" };
assert.equal(enginePrompt(fr, "P", "Female_Qwen_Alpha_1_Prime", "Female/1_Alpha/1_Prime"), "P");
assert.equal(enginePrompt(fr, "P", "Female_Qwen_Scene_Pool", "5_Scenes/glamour"), "P\n\nFX");
assert.equal(enginePrompt(fr, "Maintain strict fidelity.\n\nShe stands.\nEnvironment: a hall\n\nLight.",
  "Female_Qwen_Scene_Signature", "5_Scenes/signature"),
"Maintain strict fidelity.\n\nBackground: replace the plain studio backdrop of the incoming image completely with this "
  + "environment: a hall\n\nShe stands.\nLight.\n\nFX");
assert.equal(enginePrompt({}, "P", "Female_Qwen_Scene_Pool", "5_Scenes/glamour"), "P");

// A workflow with nothing to take values from is reported rather than guessed.
const info = { label: "FireRed", template: "ST3_FireRed_Final" };
assert.throws(() => composeWorkflow({ nodes: [] }, { nodes: [] }, qwen, "firered", info, 1), /no prompt subgraph/);
const graph = (prefix, fields, layout = "Custom") => ({
  definitions: { subgraphs: [{ id: "sg", nodes: [] }] },
  nodes: [{ type: "sg", widgets_values: ["pos", "neg"] }, { type: "SaveImage", widgets_values: [prefix] },
    { type: "STLoadImage", widgets_values: ["a.png"] },
    { type: "STFilenamePrefix", widgets_values: [layout, ...fields] }],
});
// A hand-edited prefix node keeps its own naming and gains the engine (and variant), placed as the standard layout does.
assert.equal(withEngine("{name}/mine_{id}"), "{name}/{engine}/{variant}/mine_{Engine}_{id}");
assert.equal(withEngine("{name}/qwen/{name}_Qwen_look_{id}"), "{name}/{engine}/{variant}/{name}_{Engine}_look_{id}");
assert.equal(withEngine("out/{variant}/single"), "out/{engine}/{variant}/single_{Engine}");
assert.equal(withEngine("x/{engine}/{name}_{id}"), "x/{engine}/{name}_{id}");
// With the workflow's own folder named, the engine follows it and the render folders below become the variant.
assert.deepEqual(placeEngine("f/{name}/0_Edit/0b_Background/Custom-Bare/{name}_Qwen_Edit_0b_Background_Custom_Bare_{id}",
  "qwen", "0b_Background"),
["f/{name}/0_Edit/0b_Background/{engine}/{variant}/{name}_{Engine}_Edit_0b_Background_Custom_Bare_{id}", "Custom-Bare"]);
assert.deepEqual(placeEngine("f/{name}/0_Edit/0b_Background/{name}_Qwen_Edit_0b_Background_{id}", "qwen", "0b_Background"),
  ["f/{name}/0_Edit/0b_Background/{engine}/{variant}/{name}_{Engine}_Edit_0b_Background_{id}", ""]);
assert.deepEqual(placeEngine("f/{name}/other/Basic/{name}_x_{id}", "qwen", "0b_Background"),
  ["f/{name}/other/Basic/{engine}/{variant}/{name}_{Engine}_x_{id}", ""]);
// The composed job's prefix node is the source's, converted by the shared rule: a literal template takes the default
// preset, a preset stays, the fields are blank (the path stamp names them at run time) and a generated source keeps its
// group. Its saver still carries the engine's literal output name.
const source = graph("g/x/female/0_Edit/background/Female_Qwen_Edit_Background",
  ["{name}/mine_{id}", "Unknown", "", "", "", "", "", "", "Pose"]);
const mine = composeWorkflow(source, graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen, "firered", info, 1);
assert.deepEqual(mine.nodes[3].widgets_values, blank());
assert.equal(mine.nodes[3].widgets_values_named.custom_template, DEFAULT);
const preset = composeWorkflow(graph("g/x/female/0_Edit/background/Female_Qwen_Edit_Background",
  ["t", "Unknown", "", "mine", "", "", ""], "Person folder"), graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen,
"firered", info, 1);
assert.deepEqual(preset.nodes[3].widgets_values, ["Person folder", LAYOUTS["Person folder"], "Unknown", "", "mine", "", "",
  "", "", ""]);
const ok = graph("g/female/0_Edit/background/Female_Qwen_Edit_Background", ["t", "Unknown", "", "g", "0_Edit/background",
  "Qwen_Edit_Background", ""]);
const composed = composeWorkflow(ok, graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen, "firered", info, 1);
assert.deepEqual(composed.nodes[3].widgets_values, blank("g"));
assert.equal(composed.nodes[1].widgets_values[0], "g/female/0_Edit/background/firered/Female_FireRed_Edit_Background");
assert.equal(composed.nodes[2].widgets_values[0], "a.png");
// Queued, the job's engine field names the engine it runs (never saved).
const told = withEngineField(structuredClone(composed), "FireRed");
assert.deepEqual(told.nodes[3].widgets_values, [...blank("g").slice(0, 8), "FireRed", ""]);
assert.equal(told.nodes[3].widgets_values_named.engine, "FireRed");
const short = graph("x", ["t", "Unknown", ""]);
assert.deepEqual(withEngineField(structuredClone(short), "FireRed"), short, "an unconverted node is left alone");
// A render subsection's job is converted the same way; its variant comes from the stamp.
const pool = graph("g/female/5_Scenes/glamour/Pool/Female_Qwen_Scene_Pool", ["t", "Unknown", "", "g", "5_Scenes/glamour",
  "Scene_Pool", "", "Qwen", "Pool"]);
const scene = composeWorkflow(pool, graph("x", ["t", "Unknown", "", "", "", "", "", "", ""]),
  "5_Scenes/glamour/Female_Qwen_Scene_Pool.json", "firered", info, 1);
assert.deepEqual(scene.nodes[3].widgets_values, blank("g"));
assert.equal(scene.nodes[1].widgets_values[0], "g/female/5_Scenes/glamour/firered/Pool/Female_FireRed_Scene_Pool");
// A template from the template list: its own file, and a versioned engine (Qwen_V3) kept whole in the output name.
const v3 = { label: "Qwen_V3", template: "ST2_Qwen_Edit_V3", file: "ST2_Qwen_Edit_V3.json" };
assert.equal(templatePath(ok, v3), "_templates/ST2_Qwen_Edit_V3.json");
const versioned = composeWorkflow(ok, graph("x", ["t", "Unknown", "", "", "", "", ""]), qwen, "qwen_v3", v3, 1);
assert.equal(versioned.nodes[1].widgets_values[0], "g/female/0_Edit/background/qwen_v3/Female_Qwen_V3_Edit_Background");
assert.deepEqual(versioned.nodes[3].widgets_values, blank("g"));
// The ST Upgrade preview names what converting the prefix node does.
assert.equal(prefixNote({ nodes: [] }), "filename prefix node added (default layout, blank fields)");
assert.equal(prefixNote(source), "custom template {name}/mine_{id} replaced by the default layout");
assert.equal(prefixNote(composed), "");

// The engine a graph runs, from its diffusion model and the published registry (inside a subgraph too); the longest
// model part wins, an unknown model is no engine.
const engines = { qwen: { label: "Qwen", models: ["qwen"] }, qwen21: { label: "Qwen21", models: ["qwen_image_2.1"] } };
const model = (name) => ({ definitions: { subgraphs: [{ id: "m", nodes: [{ type: "UNETLoader", widgets_values: [name] }] }] },
  nodes: [] });
assert.equal(graphEngine(model("qwen_image_2.1_int8.safetensors"), engines), "qwen21");
assert.equal(graphEngine(model("qwen_image_edit_2511.safetensors"), engines), "qwen");
assert.equal(graphEngine(model("flux1-dev.safetensors"), engines), null);
assert.equal(graphEngine(model("qwen_image_edit.safetensors"), null), null);

// A hand-made literal output name: the source engine's word and folder become the target's, or the engine is put in.
assert.equal(handPrefix("_custom/T/0_Edit/Female_Qwen_Edit_Basic", "qwen21", "Qwen21"),
  "_custom/T/0_Edit/qwen21/Female_Qwen21_Edit_Basic");
assert.equal(handPrefix("out/ideogram/Mine_Ideogram_Look", "qwen21", "Qwen21", "ideogram"), "out/qwen21/Mine_Qwen21_Look");
assert.equal(handPrefix("out/single", "firered", "FireRed"), "out/firered/single_FireRed");

// A hand-named workflow with an old 4-field prefix node (as in a _custom folder) composes: its saver keeps its own naming
// with the target engine put in (the source engine told from its model); its node takes the default preset, blank, with
// the workspace's group at run time.
const custom = graph("_custom/T/Curated/0_Edit/0b_Background/Female_Qwen_Edit_Background_Basic",
  ["females/{name}/0_Edit/0b_Background/Basic/{name}_Qwen_Edit_0b_Background_Basic_{id}", "Unknown", ""]);
custom.definitions.subgraphs[0].nodes.push({ type: "UNETLoader", widgets_values: ["qwen_image_edit_2511.safetensors"] });
custom.nodes[3].widgets_values.splice(4, 0, "g");
const customPath = "_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json";
const q21 = composeWorkflow(custom, graph("x", ["t", "Unknown", "", "", "", "", "", "", ""]), customPath, "qwen21",
  { label: "Qwen21", template: "ST2_Qwen21_Edit" }, 1, engines);
assert.equal(q21.nodes[1].widgets_values[0], "_custom/T/Curated/0_Edit/0b_Background/qwen21/Female_Qwen21_Edit_Background_Basic");
assert.deepEqual(q21.nodes[3].widgets_values, blank(), "a hand-made source's group is the workspace's");

// A V3 source (ST Prompt and ST Adaptations) is not rendered at queue time: its nodes travel into the engine copy with
// every widget, linked to the engine's prompt subgraph, and ST Adaptations renders for the engine at run time. The same
// source without them (V2) is still rendered here.
const fx = { ...info, fx: "FX" };
const engineCopy = () => ({
  last_node_id: 4, last_link_id: 0, definitions: { subgraphs: [{ id: "sg", nodes: [] }] },
  nodes: [
    { id: 1, type: "sg", pos: [0, 0], widgets_values: ["t", 1], outputs: [],
      inputs: [{ name: "prompt", type: "STRING", widget: { name: "prompt" }, link: null }] },
    { id: 2, type: "SaveImage", widgets_values: ["x"] }, { id: 3, type: "STLoadImage", widgets_values: ["b.png"] },
    { id: 4, type: "STFilenamePrefix", widgets_values: ["t", "Unknown", "", "", "", "", "", "", ""],
      inputs: [{ name: "variant", type: "STRING", widget: { name: "variant" }, link: null }] }],
  links: [],
});
const poolPath = "5_Scenes/glamour/Female_Qwen_Scene_Pool.json";
assert.equal(composeWorkflow(pool, engineCopy(), poolPath, "firered", fx, 1).nodes[0].widgets_values[0], "pos\n\nFX");
const pool3 = structuredClone(pool);
pool3.nodes.push({ type: "STPrompt", widgets_values: ["Pose: A.", "neg"] },
  { type: "STAdaptations", widgets_values: [true, "kneeling", "Gaze: up.", "_base_sets/female", "Qwen"] });
const job = composeWorkflow(pool3, engineCopy(), poolPath, "firered", fx, 1);
const byType = (t) => job.nodes.find((n) => n.type === t);
assert.deepEqual(byType("STPrompt").widgets_values, ["Pose: A.", "neg"]);
assert.deepEqual(byType("STAdaptations").widgets_values, [true, "kneeling", "Gaze: up.", "_base_sets/female", ""],
  "the selections travel; an engine named for the source is cleared for this one");
assert.equal(job.nodes[0].widgets_values[0], "", "the engine's own prompt widget is linked, not written");
assert.equal(job.nodes[0].inputs[0].link, job.links.find((l) => l[1] === byType("STAdaptations").id && l[2] === 0)[0]);
assert.equal(job.nodes[3].inputs[0].link, job.links.find((l) => l[1] === byType("STAdaptations").id && l[2] === 1)[0]);
assert.equal(job.nodes[1].widgets_values[0], "g/female/5_Scenes/glamour/firered/Pool/Female_FireRed_Scene_Pool");
console.log("compose tests passed");
