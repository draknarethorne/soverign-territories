// Run: node tools/workflows/sovereign_territories_nodes/tests/single_queue.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { enginesUnder, preselectedUnder, selectWorkflows } from "../web/batch_queue.js";
import { baseOf, choose, describeJobs, enginesFor, folderJobs, planJobs, plainCopy, queueJobs, SOURCES, sourceEngines, sourceOf,
  workflowsIn } from "../web/single_queue.js";

const D = "Female/1_Alpha/1_Prime";
const qwen = `${D}/Female_Qwen_Alpha_1_Prime.json`;
const firered = `${D}/firered/Female_FireRed_Alpha_1_Prime.json`;
const minimax = `${D}/Female_MiniMax_Alpha_1_Prime.json`;
const onlyQwen21 = `${D}/qwen21/Female_Qwen21_Alpha_1_Prime_Pose.json`;
const paths = [qwen, firered, onlyQwen21, `${D}/sub/Female_Qwen_Alpha_1_Prime_Other.json`, "_templates/ST2_Qwen.json"];

// One choice per Qwen workflow: an engine copy belongs to the Qwen name one folder up, whether or not it exists.
assert.equal(baseOf(qwen), qwen);
assert.equal(baseOf(firered), qwen);
assert.equal(baseOf(onlyQwen21), `${D}/Female_Qwen_Alpha_1_Prime_Pose.json`);
assert.equal(baseOf("_custom/0_Edit/qwen21/0b_Background_Basic_Qwen21.json"), "_custom/0_Edit/0b_Background_Basic.json");

// A folder lists its own workflows (not a subfolder's), with each one's engines.
assert.deepEqual(workflowsIn(paths, D), [
  { base: qwen, name: "Female_Qwen_Alpha_1_Prime", engines: ["qwen", "firered"], installed: true },
  { base: `${D}/Female_Qwen_Alpha_1_Prime_Pose.json`, name: "Female_Qwen_Alpha_1_Prime_Pose", engines: ["qwen21"],
    installed: false },
]);

// Engine choices published by deploy: FireRed and Ideogram composable, Ideogram offered but not pre-selected.
const choices = {
  engineWords: ["Qwen", "Qwen21", "FireRed", "Ideogram", "MiniMax"], stageWords: { Alpha: "alpha" }, stages: {},
  default: { offer: ["qwen", "firered", "ideogram", "qwen21"], preselect: ["qwen"] },
  compose: { firered: { label: "FireRed" }, ideogram: { label: "Ideogram" } },
};

// A V3 short name (its stamp listed in choices.versions) is its own base in the main folder, though it runs Qwen21, and
// its qwen/ copy belongs to it by the same short name; the open V3 workflow is queued as Qwen21, with no Qwen
// composing from it.
{
  const v3 = "Female/0_Edit/background/Background.json";
  const v3Qwen = "Female/0_Edit/background/qwen/Background.json";
  const v3Choices = { ...choices, default: { offer: ["qwen", "qwen21"], preselect: [] }, versions: { [v3]: "V3", [v3Qwen]: "V3" } };
  assert.equal(baseOf(v3, v3Choices), v3);
  assert.equal(baseOf(v3Qwen, v3Choices), v3);
  assert.deepEqual(workflowsIn([v3, v3Qwen], "Female/0_Edit/background", v3Choices),
    [{ base: v3, name: "Background", engines: ["qwen", "qwen21"], installed: true }]);
  assert.deepEqual(enginesFor([v3], [v3, v3Qwen], v3Choices), { shown: ["qwen", "qwen21"], ticked: ["qwen21"] });
  assert.deepEqual(queueJobs([v3], ["qwen21"], [v3, v3Qwen], v3Choices, { path: v3, modified: true }),
    [{ engine: "qwen21", path: v3, how: "open" }]);
}

const ideogram = `${D}/ideogram/Female_Ideogram_Alpha_1_Prime.json`;
assert.deepEqual(workflowsIn(paths, D, choices)[0].engines, ["qwen", "firered", "ideogram"]);
assert.deepEqual(enginesFor([qwen], paths, choices), { shown: ["qwen", "firered", "ideogram"], ticked: ["qwen"] });
// The open workflow's own engine is always ticked.
assert.deepEqual(enginesFor([qwen], paths, choices, "firered").ticked, ["qwen", "firered"]);
// Not offered for the stage: not shown.
assert.deepEqual(enginesFor([qwen], paths, { ...choices, default: { offer: ["qwen"], preselect: [] } }).shown, ["qwen"]);

// Folder picks: installed copies, or composed from the saved Qwen workflow.
assert.deepEqual(queueJobs([qwen], ["qwen", "firered", "ideogram"], paths, choices), [
  { engine: "qwen", path: qwen, how: "installed" },
  { engine: "firered", path: firered, how: "installed" },
  { engine: "ideogram", path: ideogram, how: "composed" },
]);

// The open Qwen workflow: itself as open; composable engines from its graph once it has unsaved edits (an installed
// copy would lack them), else the installed copy (the same graph).
assert.deepEqual(queueJobs([qwen], ["qwen", "firered", "ideogram"], paths, choices, { path: qwen, modified: false }), [
  { engine: "qwen", path: qwen, how: "open" },
  { engine: "firered", path: firered, how: "installed" },
  { engine: "ideogram", path: ideogram, how: "from-open" },
]);
assert.deepEqual(queueJobs([qwen], ["firered"], paths, choices, { path: qwen, modified: true }),
  [{ engine: "firered", path: firered, how: "from-open" }]);
// An open engine copy: itself as open, the others as for a folder pick (never composed from a non-Qwen graph).
assert.deepEqual(queueJobs([qwen], ["qwen", "firered", "ideogram"], paths, choices, { path: firered, modified: true }), [
  { engine: "firered", path: firered, how: "open" },
  { engine: "qwen", path: qwen, how: "installed" },
  { engine: "ideogram", path: ideogram, how: "composed" },
]);
// A never-saved workflow is queued as it is.
assert.deepEqual(queueJobs([], ["qwen", "firered"], paths, choices, { path: null, modified: true }),
  [{ engine: "qwen", path: null, how: "open" }]);
// A hand-named workflow open in its folder is queued even when its stage offers nothing.
const curated = "_custom/Curated/my_take.json";
assert.deepEqual(queueJobs([curated], ["qwen"], [curated], { ...choices, default: { offer: [], preselect: [] } },
  { path: curated, modified: false }), [{ engine: "qwen", path: curated, how: "open" }]);
// MiniMax copies sit in the stage folder and are their own choice (no engine folder to group them by).
assert.equal(baseOf(minimax), minimax);

assert.deepEqual(describeJobs([{ engine: "ideogram", path: ideogram, how: "from-open" }]),
  [`  ideogram: ${ideogram} (composed from the open workflow)`]);

// SC11: chosen workflows survive browsing another folder; reselecting in a folder replaces only that folder's picks.
const other = "Female/2_Beta/Female_Qwen_Beta.json";
let chosen = choose([], [qwen, `${D}/Female_Qwen_Alpha_1_Prime_Pose.json`], [qwen]);
chosen = choose(chosen, [other], [other]);
assert.deepEqual(chosen, [qwen, other]);
assert.deepEqual(choose(chosen, [qwen, `${D}/Female_Qwen_Alpha_1_Prime_Pose.json`], []), [other]);
assert.deepEqual(choose(chosen, [other], ["not/in/this/folder.json"]), [qwen], "a pick must belong to the browsed folder");

// Every source plans the same shape: {jobs: [{engine, path, how, ...}], skipped}, with template jobs added alike.
const withTemplate = [...paths, "_templates/ST2_Qwen21_Edit_V2.json"];
const shape = (plan) => ({ keys: Object.keys(plan).sort(), job: plan.jobs.every((j) => "engine" in j && "path" in j && "how" in j) });
const plans = {
  open: planJobs("open", { bases: [qwen], engines: ["qwen"], templates: ["ST2_Qwen21_Edit_V2"], paths: withTemplate, choices,
    open: { path: qwen, modified: true } }),
  chosen: planJobs("chosen", { bases: [qwen], engines: ["qwen"], templates: ["ST2_Qwen21_Edit_V2"], paths: withTemplate, choices }),
  folders: planJobs("folders", { folders: [D], engines: ["qwen"], templates: ["ST2_Qwen21_Edit_V2"], paths: withTemplate, choices }),
};
for (const plan of Object.values(plans)) assert.deepEqual(shape(plan), { keys: ["jobs", "skipped"], job: true });
assert.deepEqual(plans.open.jobs.map((j) => j.how), ["open", "template-open"]);
assert.deepEqual(plans.chosen.jobs.map((j) => j.how), ["installed", "template"]);
assert.deepEqual(plans.folders.jobs.map((j) => [j.how, j.path]), [["installed", qwen],
  ["installed", `${D}/sub/Female_Qwen_Alpha_1_Prime_Other.json`], ["template", plans.chosen.jobs[1].path],
  ["template", `${D}/sub/qwen21/Female_Qwen21_Alpha_1_Prime_Other.json`]]);
assert.throws(() => planJobs("chosen", { engines: ["qwen"], paths, choices }), /Choose at least one workflow/);
assert.throws(() => planJobs("folders", { engines: ["qwen"], paths, choices }), /Choose at least one workflow folder/);
assert.equal(planJobs("open", { engines: [], templates: ["ST2_Qwen21_Edit_V2"], paths: withTemplate, choices,
  open: { path: null, modified: true } }).skipped.length, 1, "a never-saved workflow has no name to compose a template from");

// The command-line batch sends the folders option's workflow list: it maps to the same jobs.
const sent = selectWorkflows(paths, [D], ["qwen", "firered", "ideogram"], choices);
assert.deepEqual(folderJobs(sent, paths, choices),
  planJobs("folders", { folders: [D], engines: ["qwen", "firered", "ideogram"], paths, choices }).jobs);
assert.ok(folderJobs(sent, paths, choices).some((j) => j.engine === "ideogram" && j.how === "composed"));

// Engines per source: folders use what is under them; the others the chosen bases.
assert.deepEqual(sourceEngines("folders", { folders: [D], paths, choices }),
  { shown: enginesUnder(paths, [D], choices), ticked: preselectedUnder(paths, [D], choices) });
assert.deepEqual(sourceEngines("chosen", { bases: [qwen], paths, choices }), enginesFor([qwen], paths, choices));
assert.equal(sourceOf("folders"), "folders");
assert.equal(sourceOf("folder"), "open", "an unknown remembered choice falls back to the open workflow");
assert.deepEqual(SOURCES.map((s) => s.id), ["open", "chosen", "folders"]);
console.log("single_queue tests passed");

// The open workflow's state is a reactive proxy: structuredClone rejects it, so the queue copies it through JSON.
const reactive = new Proxy({ nodes: [{ id: 1, widgets_values: ["a"] }] }, {});
assert.throws(() => structuredClone(reactive));
const copy = plainCopy(reactive);
assert.deepEqual(copy, { nodes: [{ id: 1, widgets_values: ["a"] }] });
copy.nodes[0].id = 2;
assert.equal(reactive.nodes[0].id, 1);
