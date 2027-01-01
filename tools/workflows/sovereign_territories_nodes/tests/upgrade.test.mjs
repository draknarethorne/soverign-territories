// Run: node tools/workflows/sovereign_territories_nodes/tests/upgrade.test.mjs (also run by test_naming.py when Node is available).
// ST Upgrade (NT10): hand-made workflows rebuilt on the current V2 templates, in the generated layout.
import assert from "node:assert/strict";
import { renameOldNodes, upgradeActions, upgradeBase, upgradeTemplate, upgradeWorkflow } from "../web/compose.js";
import { planUpgrade, upgradeFolders, upgradeRequest, upgradeSources } from "../web/upgrade.js";
import { promptTexts } from "../web/prompt_link.js";

const engines = { qwen: { label: "Qwen", models: ["qwen_image_edit", "qwen"] }, firered: { label: "FireRed", models: ["firered"] } };
const FIRE = { label: "FireRed", template: "ST3_FireRed_Final", turbo: true };
const QWEN = { label: "Qwen" };
// A standard (V1) workflow: prompt subgraph running `model`, one loader and a saver with a literal prefix. A FireRed
// prompt node is positive-only (its second value is the turbo switch).
const v1 = (model, prefix, positiveOnly = false, loaders = 1) => ({
  definitions: { subgraphs: [{ id: "sg", nodes: [{ type: "UNETLoader", widgets_values: [model] }] }] },
  nodes: [positiveOnly ? { type: "sg", widgets_values: ["own pos", true], widgets_values_named: { prompt: "own pos", value: true } }
    : { type: "sg", widgets_values: ["own pos", "own neg"], widgets_values_named: { prompt: "own pos", prompt_1: "own neg" } },
  { type: "SaveImage", widgets_values: [prefix] },
  ...Array.from({ length: loaders }, () => ({ type: "LoadImage", widgets_values: ["a.png"] }))],
});
const template = (positiveOnly) => {
  const wf = v1(positiveOnly ? "firered.safetensors" : "qwen_image_edit_2511.safetensors", "x", positiveOnly);
  wf.nodes[0].widgets_values[0] = wf.nodes[0].widgets_values_named.prompt = "template pos";
  if (!positiveOnly) wf.nodes[0].widgets_values[1] = wf.nodes[0].widgets_values_named.prompt_1 = "template neg";
  wf.nodes[2].type = "STLoadImage";
  wf.nodes.push({ type: "STFilenamePrefix", widgets_values: ["Custom", "t", "Unknown", "", "", "", "", "", "", ""] });
  return wf;
};
const fields = (wf) => wf.nodes.find((n) => n.type === "STFilenamePrefix").widgets_values;
const prompt = (wf) => wf.nodes[0].widgets_values;

// A very old Qwen workflow (no person in its output) rebuilt on the Qwen template: prompts and image kept, and a prefix
// node added in the default preset with blank fields (its path names them at run time).
const old = v1("qwen_image_edit_2511.safetensors", "0_Edit/0b_Background/Bare/0b_Background_Bare");
const path = "_originals/0_Edit/0b_Background/Edit_0b_Background_Bare.json";
const q = upgradeWorkflow(old, template(false), path, "qwen", QWEN, 1, engines);
assert.deepEqual(prompt(q), ["own pos", "own neg"]);
assert.equal(q.nodes[2].widgets_values[0], "a.png");
assert.deepEqual(fields(q), ["Category and character folders",
  "{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}", "Unknown", "", "", "", "", "",
  "", ""], "the default preset, fields blank (named from the path stamp at run time)");
assert.deepEqual(upgradeActions(path, "qwen", ["qwen"], engines, () => true), [
  { engine: "qwen", path, action: "in place", reason: "" }]);
assert.equal(upgradeActions(path, "qwen", ["firered"], engines, () => false)[0].path,
  "_originals/0_Edit/0b_Background/firered/Edit_0b_Background_FireRed_Bare.json");

// A hero's FireRed workflow beside Qwen ones (positive prompt only): its FireRed upgrade keeps its own prompt and
// moves into firered/; its Qwen copy takes the folder's place with the template's negative.
const hero = v1("firered_edit.safetensors", "Drakness/Drakness_FireRed_Elegant", true);
const heroPath = "_originals/1_Alpha/1_Prime/Drakness_FireRed_Elegant.json";
const f = upgradeWorkflow(hero, template(true), heroPath, "firered", FIRE, 1, engines);
assert.equal(prompt(f)[0], "own pos");
assert.deepEqual(fields(f), fields(q));
const toQwen = upgradeWorkflow(hero, template(false), heroPath, "qwen", QWEN, 1, engines);
assert.deepEqual(prompt(toQwen), ["own pos", "template neg"]);
assert.deepEqual(fields(toQwen), fields(q));
// A V2 workflow's own preset and fallbacks are kept; its fields are cleared.
const v2 = v1("qwen_image_edit_2511.safetensors", "x/y");
v2.nodes.push({ type: "STFilenamePrefix", widgets_values: ["Engine first", "x", "Hero", "4", "g", "s", "l", "c", "Qwen", "v"] });
assert.deepEqual(fields(upgradeWorkflow(v2, template(false), path, "qwen", QWEN, 1, engines)).filter((v, i) => i !== 1),
  ["Engine first", "Hero", "4", "", "", "", "", "", ""]);
assert.deepEqual(upgradeActions(heroPath, "firered", ["firered", "qwen"], engines, () => false), [
  { engine: "firered", path: "_originals/1_Alpha/1_Prime/firered/Drakness_FireRed_Elegant.json", action: "move", reason: "" },
  { engine: "qwen", path: "_originals/1_Alpha/1_Prime/Drakness_Qwen_Elegant.json", action: "create", reason: "" }]);
// A Qwen workflow's FireRed copy of a Prime keeps its prompt unchanged, as the generator's does.
assert.equal(prompt(upgradeWorkflow(old, template(true), "_o/1_Alpha/1_Prime/Hero_Qwen_X.json", "firered", FIRE, 1,
  engines))[0], "own pos");

// Unreadable shapes are reported, not guessed.
assert.throws(() => upgradeWorkflow(v1("qwen_image_edit", "a/b", false, 2), template(false), path, "qwen", QWEN, 1, engines),
  /2 image loaders/);
const noSaver = v1("qwen_image_edit", "a/b", false, 0);
noSaver.nodes[1].type = "SaveVideo";
assert.throws(() => upgradeWorkflow(noSaver, template(false), path, "qwen", QWEN, 1, engines), /not a text-to-image/);

// Every older generation upgrades (the template versions design's upgrade rule). An early V2 saved under the pre-SC13k
// POC node names (SC16a) is renamed, then converted by the shared rule like any V2 workflow.
const poc = v1("qwen_image_edit_2511.safetensors", "x/y");
poc.nodes[2] = { type: "STPOCLoadImage", title: "ST POC Load Image + Filename", properties: { "Node name for S&R": "STPOCLoadImage" },
  widgets_values: ["a.png"] };
poc.nodes.push({ type: "STPOCFilenamePrefix", widgets_values: ["Custom", "Drakness/0_Edit/{name}_{label}_{id}", "Hero", "", "g", "0_Edit"] });
assert.deepEqual(renameOldNodes(poc).nodes.slice(2).map((n) => n.type), ["STLoadImage", "STFilenamePrefix"]);
assert.equal(renameOldNodes(poc).nodes[2].title, "ST Load Image");
assert.equal(renameOldNodes(q), q, "a workflow without old names is returned as is");
const fromPoc = upgradeWorkflow(poc, template(false), path, "qwen", QWEN, 1, engines);
assert.equal(fromPoc.nodes[2].widgets_values[0], "a.png");
assert.deepEqual(fields(fromPoc), [...fields(q).slice(0, 2), "Hero", ...fields(q).slice(3)],
  "the hard-coded template is replaced by the default preset; only the group is kept");

// SC16b: a text-to-image workflow (no image loader, one SaveImage) is upgraded in place on the text template's prefix
// and preview nodes: its own graph and prompt kept, the prefix linked to the saver, its filename input unlinked.
const OUT = ["filename_prefix", "summary", "group", "category", "character", "stage", "engine", "variant", "name", "label", "id",
  "source_stem", "status"];
const textTemplate = {
  nodes: [{ id: 3, type: "STFilenamePrefix", pos: [0, 0], size: [480, 430], inputs: [{ name: "filename", link: null },
    { name: "layout", link: null }], outputs: OUT.map((name) => ({ name, type: "STRING", links: null })),
  widgets_values: ["Category and character folders", "t", "Unknown", "", "", "", "", "", "", ""] },
  { id: 4, type: "PreviewAny", inputs: [{ name: "source", link: null }], outputs: [{ name: "STRING", links: null }] }],
  links: [],
};
const textWf = () => {
  const wf = v1("qwen_image_2512.safetensors", "brand/icon/Hero_Qwen_Brand_Icon", false, 0);
  wf.nodes.forEach((n, i) => { n.id = i + 1; n.pos = [100, 100]; n.size = [300, 300]; });
  wf.nodes[1].inputs = [{ name: "images", link: 7 }];
  wf.links = [[7, 1, 0, 2, 0, "IMAGE"]];
  wf.last_node_id = 2;
  wf.last_link_id = 7;
  return wf;
};
const textPath = "_custom/brand/icon/Hero_Qwen_Brand_Icon.json";
const t1 = upgradeWorkflow(textWf(), textTemplate, textPath, "qwen", QWEN, 1, engines);
const tPrefix = t1.nodes.find((n) => n.type === "STFilenamePrefix");
const tSaver = t1.nodes.find((n) => n.type === "SaveImage");
assert.deepEqual(prompt(t1), ["own pos", "own neg"]);
assert.deepEqual(fields(t1), fields(q));
assert.equal(tPrefix.inputs[0].link, null, "no input image: filename stays unlinked");
const toSaver = t1.links.find((l) => l[1] === tPrefix.id && l[3] === tSaver.id);
assert.deepEqual([toSaver[2], tSaver.inputs[toSaver[4]].name, tSaver.inputs[toSaver[4]].link], [0, "filename_prefix", toSaver[0]]);
const toPreview = t1.links.find((l) => l[1] === tPrefix.id && l[3] !== tSaver.id);
assert.equal(t1.nodes.find((n) => n.id === toPreview[3]).type, "PreviewAny");
assert.equal(toPreview[2], OUT.indexOf("summary"));
assert.deepEqual([t1.last_node_id, t1.last_link_id], [4, 9]);
// Upgrading it again (or a text V2 with a hard-coded Custom template) replaces its prefix and preview: one of each, the
// fields converted, the saver's old link gone.
const custom = structuredClone(t1);
custom.nodes.find((n) => n.type === "STFilenamePrefix").widgets_values = ["Custom", "brand/{name}_{id}", "Hero", "", "x", "s"];
const t2 = upgradeWorkflow(custom, textTemplate, textPath, "qwen", QWEN, 1, engines);
assert.deepEqual(t2.nodes.map((n) => n.type).filter((t) => t.startsWith("ST") || t === "PreviewAny"), ["STFilenamePrefix", "PreviewAny"]);
assert.deepEqual(fields(t2).slice(0, 3), ["Category and character folders", fields(q)[1], "Hero"]);
assert.deepEqual(fields(t2).slice(3), ["", "", "", "", "", "", ""]);
assert.equal(t2.links.length, 3);
assert.equal(t2.nodes.find((n) => n.type === "SaveImage").inputs.filter((i) => i.name === "filename_prefix").length, 1);

// Paths: the Qwen place of a workflow, and what each target does; a FireRed workflow with no engine word may only be
// replaced by its Qwen copy when it moves away itself; copies already there are skipped unless replacing is ticked.
assert.equal(upgradeBase("_c/x/firered/My_Test_FireRed.json", "firered", "FireRed"), "_c/x/My_Test.json");
assert.equal(upgradeBase("_c/x/My_Look_FireRed.json", "firered", "FireRed"), "_c/x/My_Look.json");
const bare = "_originals/9_Heroes/Drakness_Elegant.json";
assert.equal(upgradeActions(bare, "firered", ["qwen"], engines, () => false)[0].action, "conflict");
assert.deepEqual(upgradeActions(bare, "firered", ["firered", "qwen"], engines, () => false).map((r) => [r.path, r.action]), [
  ["_originals/9_Heroes/firered/Drakness_Elegant_FireRed.json", "move"], [bare, "replace"]]);
const there = (p) => p.includes("/firered/");
assert.equal(upgradeActions(path, "qwen", ["firered"], engines, there)[0].action, "conflict");
assert.equal(upgradeActions(path, "qwen", ["firered"], engines, there, true)[0].action, "replace");

// Templates: an engine's own; for Qwen the stage the name or folder words call for.
const choices = { stageWords: { Edit: "edit", View: "poses", Alpha: "alpha" }, compose: { firered: FIRE }, engines, megapixels: 1,
  qwenTemplates: { default: "ST2_Qwen_Edit", poses: "ST1_Qwen_A_Pose", text: "ST0_Qwen_Text",
    byStage: { edit: "ST2_Qwen_Edit", polish: "ST4_Qwen_Polish" } } };
assert.equal(upgradeTemplate("_c/9_Heroes/Drakness_Polish.json", "qwen", choices), "_templates/ST4_Qwen_Polish_V2.json");
assert.equal(upgradeTemplate("_c/2_Views/Hero_View_Back.json", "qwen", choices), "_templates/ST1_Qwen_A_Pose_V2.json");
assert.equal(upgradeTemplate("_c/1_Alpha/a.json", "qwen", choices), "_templates/ST2_Qwen_Edit_V2.json");
assert.equal(upgradeTemplate("_c/1_Alpha/a.json", "firered", choices), "_templates/ST3_FireRed_Final_V2.json");
assert.equal(upgradeTemplate(textPath, "qwen", choices, true), "_templates/ST0_Qwen_Text_V2.json");
assert.equal(upgradeTemplate(textPath, "firered", choices, true), null);

// Folders and sources: hand-made _ folders only, never _raw or _templates.
const paths = ["_raw/a/x.json", "_templates/ST2_Qwen_Edit_V2.json", "Female/0_Edit/Female_Qwen_Edit.json", heroPath,
  "_originals/1_Alpha/1_Prime/deep/One.json"];
assert.deepEqual(upgradeFolders(paths), ["_originals", "_originals/1_Alpha", "_originals/1_Alpha/1_Prime",
  "_originals/1_Alpha/1_Prime/deep"]);
assert.deepEqual(upgradeSources(paths, "_originals/1_Alpha/1_Prime", false), [heroPath]);
assert.equal(upgradeSources(paths, "_originals").length, 2);

// The plan reads its templates first, then moves the FireRed workflow and adds its Qwen copy; a target an earlier
// source already writes is a conflict, an unknown model an error.
const opts = { own: true, engines: ["qwen"], replace: false };
const sources = [{ path: heroPath, workflow: hero }, { path: "_originals/1_Alpha/1_Prime/Drakness_Qwen_Elegant.json",
  workflow: v1("qwen_image_edit", "x/y") }, { path: "_originals/u.json", workflow: v1("flux.safetensors", "x/y") },
{ path: "_originals/bad.json", workflow: null }];
const first = planUpgrade(sources, {}, choices, opts, paths);
assert.deepEqual(first.needed.sort(), ["_templates/ST2_Qwen_Edit_V2.json", "_templates/ST3_FireRed_Final_V2.json"]);
const { plan } = planUpgrade(sources, { "_templates/ST2_Qwen_Edit_V2.json": template(false),
  "_templates/ST3_FireRed_Final_V2.json": template(true) }, choices, opts, paths);
assert.deepEqual(plan[0].rows.map((r) => r.action), ["move", "create"]);
assert.deepEqual(plan[0].rows.map((r) => r.reason), Array(2).fill("filename prefix node added (default layout, blank fields)"));
assert.deepEqual(plan[1].rows.map((r) => [r.action, r.reason]), [["conflict", "another workflow above upgrades to it"]]);
assert.match(plan[2].error, /no known engine/);
assert.equal(plan[3].error, "cannot read it");
const request = upgradeRequest(plan[0]);
assert.deepEqual([request.writes.map((w) => w.path), request.removes], [[
  "_originals/1_Alpha/1_Prime/firered/Drakness_FireRed_Elegant.json", "_originals/1_Alpha/1_Prime/Drakness_Qwen_Elegant.json"],
[heroPath]]);
// A text workflow plans an in-place upgrade on the text template only; another engine's copy is not offered.
const textOpts = { own: true, engines: ["firered"], replace: false };
const textSources = [{ path: textPath, workflow: textWf() }];
assert.deepEqual(planUpgrade(textSources, {}, choices, textOpts, [textPath]).needed, ["_templates/ST0_Qwen_Text_V2.json"]);
const textPlan = planUpgrade(textSources, { "_templates/ST0_Qwen_Text_V2.json": textTemplate }, choices, textOpts, [textPath]).plan[0];
assert.deepEqual(textPlan.rows.map((r) => [r.engine, r.action, r.path]), [["qwen", "in place", textPath],
  ["firered", "conflict", textPlan.rows[1].path]]);
assert.match(textPlan.rows[1].reason, /in place only/);
assert.ok(textPlan.rows[0].workflow.nodes.some((n) => n.type === "STFilenamePrefix"));

// The V3 choice runs the shared V2-to-V3 rule on each rebuilt workflow and names the options its prompt holds; the
// baseline (no version) leaves the rebuild as it is.
const v3Source = [{ path: "_originals/0_Edit/Pose.json", workflow: v1("qwen_image_edit", "x/y") }];
v3Source[0].workflow.nodes[0].widgets_values[0] = v3Source[0].workflow.nodes[0].widgets_values_named.prompt = "Pose: kneeling.";
const qwenTemplates = { "_templates/ST2_Qwen_Edit_V2.json": template(false) };
const catalogue = { slots: { pose: { lines: [{ keyword: "Pose", legacy: [] }] } } };
const [v3Row] = planUpgrade(v3Source, qwenTemplates, choices, { own: true, engines: [], version: "V3", catalogue }, [])
  .plan[0].rows;
assert.equal(v3Row.workflow.extra.st_version, "V3");
assert.deepEqual(promptTexts(v3Row.workflow), ["Pose: kneeling.", "own neg"]);
assert.match(v3Row.reason, /V3: ST Prompt and ST Adaptations added; options pose \(Pose\)$/);
const [v2Row] = planUpgrade(v3Source, qwenTemplates, choices, { own: true, engines: [] }, []).plan[0].rows;
assert.equal(promptTexts(v2Row.workflow), null);
console.log("upgrade tests passed");
