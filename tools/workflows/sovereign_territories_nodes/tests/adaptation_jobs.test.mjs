// Run: node tools/workflows/sovereign_territories_nodes/tests/adaptation_jobs.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { applyVariant, asksForChoices, expandJobs, graphVariants } from "../web/adaptation_jobs.js";

const catalogue = {
  slots: { pose: { label: "Pose", omittable: false } },
  groups: { pose: [{ id: "action", label: "Action" }] },
  choices: { pose: [{ id: "kneel", name: "Kneeling", group: "action" }, { id: "run", name: "Running", group: "action" },
    { id: "leap", name: "Leaping", group: "action" }] },
  sets: { heroes: { pose: ["kneel", "leap"] } },
};
const v3 = (pose = "Use current", set = "heroes") => ({ nodes: [{ id: 7, type: "STAdaptations",
  widgets_values: [false, pose, "", set, ""] }] });
const v2 = () => ({ nodes: [{ id: 1, type: "CLIPTextEncode", widgets_values: ["a prompt"] }] });
const on = (mode, picks = []) => ({ on: true, options: { pose: { mode, picks } } });

// Off, or on with every option on its workflow setting: one job each, queued as saved.
for (const selection of [{ on: false, options: { pose: { mode: "all" } } }, on("workflow")]) {
  assert.equal(asksForChoices(selection), false);
  assert.deepEqual(graphVariants(v3("run"), selection, catalogue), { variants: [{ values: null, label: "" }], unchanged: false });
}

// (all poses) follows the workflow's set; a blank set offers the whole library.
assert.deepEqual(graphVariants(v3(), on("all"), catalogue).variants.map((v) => v.values.pose), ["kneel", "leap"]);
assert.deepEqual(graphVariants(v3("Use current", ""), on("all"), catalogue).variants.map((v) => v.values.pose),
  ["kneel", "run", "leap"]);

// Picked choices run as given, labelled by name; Use current forces the prompt's own text.
const picked = graphVariants(v3(), on("pick", ["run", "kneel", "run"]), catalogue).variants;
assert.deepEqual(picked.map((v) => v.label), ["Pose: Action › Running", "Pose: Action › Kneeling"]);
assert.deepEqual(graphVariants(v3("kneel"), on("current"), catalogue).variants[0].values, { pose: "Use current" });

// A graph without ST Adaptations runs once as saved and is reported.
assert.deepEqual(graphVariants(v2(), on("pick", ["run"]), catalogue), { variants: [{ values: null, label: "" }], unchanged: true });

// A job's swap widgets: switched on with the choice; other widgets kept; nothing changed for a saved-as-is job.
const job = applyVariant(v3("Use current"), { pose: "leap" });
assert.deepEqual(job.nodes[0].widgets_values, [true, "leap", "", "heroes", ""]);
assert.deepEqual(applyVariant(v3("run"), null).nodes[0].widgets_values, [false, "run", "", "heroes", ""]);

// Expanded entries: one per choice for V3 graphs, keyed with the label; V2 graphs once, listed as unchanged.
const { entries, unchanged } = expandJobs([{ path: "a.json" }, { path: "b.json" }], ["a.json", "b.json"], [v3(), v2()],
  on("all"), catalogue);
assert.deepEqual(entries.map((e) => [e.key, e.values]), [["a.json [Pose: Action › Kneeling]", { pose: "kneel" }],
  ["a.json [Pose: Action › Leaping]", { pose: "leap" }], ["b.json", null]]);
assert.deepEqual(unchanged, ["b.json"]);

// Only workflows with ST Adaptations: the V2 graph is left out, still reported; a failed build still keeps its entry.
const only = expandJobs([{ path: "a.json" }, { path: "b.json" }, { path: "c.json" }], ["a.json", "b.json", "c.json"],
  [v3(), v2(), null], { ...on("pick", ["run"]), only: true }, catalogue);
assert.deepEqual([only.entries.map((e) => e.key), only.unchanged],
  [["a.json [Pose: Action › Running]", "c.json"], ["b.json"]]);

// A job that could not be built keeps one entry (queueing reports why) and is not counted as unchanged.
const failed = expandJobs([{ path: "c.json" }], ["c.json"], [null], on("all"), catalogue);
assert.deepEqual([failed.entries.map((e) => e.key), failed.unchanged], [["c.json"], []]);
console.log("adaptation_jobs ok");
