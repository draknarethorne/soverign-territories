// Run: node tools/workflows/sovereign_territories_nodes/tests/batch_queue.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { duration, enginesUnder, engineOf, estimateBatch, imagesByFolder, largeBatchWarning, mergeImages, qwenUnder,
  runBatch, selectWorkflows, workflowFolders } from "../web/batch_queue.js";

// Confirms name what the image choice covers, so "(all categories)" is not mistaken for one folder.
assert.equal(imagesByFolder(["Angels/A/1.png", "Models/m/2.png", "Angels/B/3.png"]), "Angels 2, Models 1");
assert.equal(imagesByFolder([]), "");

const paths = [
  "Female/0_Edit/background/Female_Qwen_Edit_Background.json",
  "Female/0_Edit/background/qwen21/Female_Qwen21_Edit_Background.json",
  "Female/0_Edit/background/qwen21/Female_Qwen21_Edit_Background_Pose.json",
  "Female/0_Edit/background/ideogram/Female_Ideogram_Edit_Background.json",
  "Female/0_Edit/hair/qwen21/Female_Qwen21_Edit_Hair.json",
  "Female/1_Alpha/1_Prime/Female_Qwen_Alpha.json",
  "_templates/ST2_Qwen21_Edit_V2.json",
  "_custom/Curated/0_Edit/a.json",
  "Female/0_Edit/background/notes.txt",
];

// Engines come from the engine folder; a workflow in its stage folder is the original Qwen one.
assert.equal(engineOf(paths[0]), "qwen");
assert.equal(engineOf(paths[1]), "qwen21");

// Folders to choose from: no templates, no engine folders.
assert.deepEqual(workflowFolders(paths), ["Female", "Female/0_Edit", "Female/0_Edit/background", "Female/0_Edit/hair",
  "Female/1_Alpha", "Female/1_Alpha/1_Prime", "_custom", "_custom/Curated", "_custom/Curated/0_Edit"]);
assert.deepEqual(enginesUnder(paths, "Female/0_Edit/background"), ["qwen", "qwen21", "ideogram"]);

// One stage and one engine, or a whole phase across its stages; the folder prefix never matches a sibling name.
assert.deepEqual(selectWorkflows(paths, "Female/0_Edit/background", ["qwen21"]), [paths[1], paths[2]]);
assert.deepEqual(selectWorkflows(paths, "Female/0_Edit", ["qwen21"]), [paths[1], paths[2], paths[4]]);
assert.deepEqual(selectWorkflows(paths, "Female/0_Edit/back", ["qwen21"]), []);
// Several folders, overlapping or not: each workflow once, and the engines of all of them.
assert.deepEqual(selectWorkflows(paths, ["Female/0_Edit/hair", "Female/0_Edit", "Female/1_Alpha"], ["qwen21", "qwen"]),
  [paths[0], paths[1], paths[2], paths[4], paths[5]]);
assert.deepEqual(enginesUnder(paths, ["Female/0_Edit/hair", "Female/1_Alpha"]), ["qwen", "qwen21"]);

// Batch time from per-engine timings; an engine with no timing yet is counted, not guessed.
const estimate = estimateBatch([paths[0], paths[1], paths[3]], ["a", "b"], 2,
  [{ engine: "qwen", mean: 30 }, { engine: "qwen21", mean: 40 }]);
assert.deepEqual(estimate, { seconds: 280, unknown: 4,
  perEngine: { qwen: { jobs: 4, seconds: 120 }, qwen21: { jobs: 4, seconds: 160 }, ideogram: { jobs: 4, seconds: 0 } } });
// A template-list job's engine is named by the caller (its qwen_v3 folder is no known engine folder).
assert.deepEqual(estimateBatch(["x/qwen_v3/X_Qwen_V3_A.json"], ["a"], 1, [{ engine: "qwen", mean: 30 }],
  () => "qwen_v3").perEngine, { qwen_v3: { jobs: 1, seconds: 0 } });
// Template sources: the Qwen workflows under the folders, whatever their stage offers; no copies, templates or text.
assert.deepEqual(qwenUnder(paths, ["Female/0_Edit", "_templates"]), [paths[0]]);
assert.deepEqual([duration(45), duration(750), duration(14700), duration(null)], ["45s", "12m 30s", "4h 05m", "?"]);
// A second confirmation only past 500 jobs or 8 hours; either reason alone is enough, both are named together.
assert.equal(largeBatchWarning(500, 8 * 3600), "");
assert.match(largeBatchWarning(501, 0), /501 jobs \(more than 500\)/);
assert.match(largeBatchWarning(10, 8 * 3600 + 60), /about 8h 01m of work/);
assert.match(largeBatchWarning(4140, 40000), /4,140 jobs.* and about 11h 06m/);
assert.deepEqual(mergeImages([["Models/a.png", "Models/b.png"], ["Models/a.png", "Angels/c.png"]]),
  ["Models/a.png", "Models/b.png", "Angels/c.png"]);

// Every workflow × image pair is queued with its own image; a workflow without one loader is skipped.
const log = [];
let current;
let result = await runBatch(["w1", "bad", "w2"], ["i1", "i2"], 2, {
  load: async (path) => ((current = path), path === "bad" ? "no image loader" : true),
  queue: async (image, runs) => (log.push(`${current}:${image}x${runs}`), true),
  isActive: () => true,
  cancelled: () => false,
  progress: () => {},
});
assert.deepEqual(log, ["w1:i1x2", "w1:i2x2", "w2:i1x2", "w2:i2x2"]);
assert.deepEqual(result, { queued: 8, skipped: ["bad: no image loader"], stopped: "" });

// Leaving the batch tab, a refusal or Cancel stops before the next job.
const stopsAfterOne = async (hooks) => {
  let n = 0;
  return runBatch(["w1"], ["i1", "i2", "i3"], 1, {
    load: async () => true,
    queue: async () => ((n += 1), hooks.accept ? hooks.accept(n) : true),
    isActive: () => (hooks.active ? hooks.active(n) : true),
    cancelled: () => (hooks.cancel ? hooks.cancel(n) : false),
    progress: () => {},
  });
};
result = await stopsAfterOne({ active: (n) => n < 1 });
assert.equal(result.queued, 1);
assert.match(result.stopped, /Another workflow tab became active/);
result = await stopsAfterOne({ accept: (n) => n < 2 });
assert.equal(result.queued, 1);
assert.match(result.stopped, /did not accept w1 with i2/);
result = await stopsAfterOne({ cancel: (n) => n >= 1 });
assert.deepEqual([result.queued, result.stopped], [1, "Cancelled."]);
console.log("batch_queue ok");
