// Run: node tools/workflows/sovereign_territories_nodes/tests/adaptation_jobs.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { allLabel, applyVariant, asksForChoices, expandJobs, graphVariants, overrideWith, panelSlots, selectionSummary, slotGroups,
  slotItems } from "../web/adaptation_jobs.js";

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

// The pop-up's tabs: a slot's published group (a label or {id, label}), else a tab of its own under its option label.
assert.deepEqual(slotGroups(catalogue), [{ id: "pose", label: "Pose", slots: ["pose"] }]);
assert.deepEqual(slotGroups({ slots: { pose: { group: "Figure" }, gaze: { group: { id: "figure", label: "Figure" } } } },
  ["pose", "gaze"]), [{ id: "Figure", label: "Figure", slots: ["pose"] }, { id: "figure", label: "Figure", slots: ["gaze"] }]);
assert.deepEqual(slotGroups({ slots: { pose: { group: { id: "figure", label: "Figure" } },
  gaze: { group: { id: "figure", label: "Figure" } } } }, ["pose", "gaze"]), [{ id: "figure", label: "Figure", slots: ["pose", "gaze"] }]);

// The summary: nothing changed; picks named (duplicates once, long lists shortened) and counted; all depends on the
// set, bounded by the library; Choose with nothing chosen is a problem, since it would queue nothing.
assert.deepEqual(selectionSummary(on("workflow"), catalogue), { lines: [], perWorkflow: 1, upTo: 1, problems: [] });
assert.deepEqual(selectionSummary(on("pick", ["run", "kneel", "run"]), catalogue),
  { lines: ["Pose: Running, Kneeling"], perWorkflow: 2, upTo: 2, problems: [] });
assert.deepEqual(selectionSummary(on("pick", ["run", "kneel", "leap"]), catalogue, { shown: 1 }).lines,
  ["Pose: Running and 2 more"]);
assert.deepEqual(selectionSummary(on("all"), catalogue),
  { lines: ["Pose: all in each workflow's set (up to 3)"], perWorkflow: null, upTo: 3, problems: [] });
assert.deepEqual(selectionSummary(on("current"), catalogue).lines, ["Pose: Use current"]);
const empty = selectionSummary(on("pick"), catalogue);
assert.deepEqual([empty.lines, empty.perWorkflow, empty.problems],
  [["Pose: (none chosen)"], 0, ["Pose: Choose is set but nothing is chosen."]]);

// The panel's line items: one per pick (duplicates once, labelled with the group), one line for Use current or all,
// none for the workflow's own setting.
assert.deepEqual(slotItems({ mode: "pick", picks: ["run", "kneel", "run"] }, catalogue, "pose"),
  [{ id: "run", label: "Action › Running" }, { id: "kneel", label: "Action › Kneeling" }]);
assert.deepEqual(slotItems({ mode: "all" }, catalogue, "pose"), [{ id: null, label: "(all poses) in each workflow's set" }]);
assert.deepEqual(slotItems({ mode: "current" }, catalogue, "pose"), [{ id: null, label: "Use current" }]);
assert.deepEqual(slotItems({ mode: "workflow" }, catalogue, "pose"), []);
assert.deepEqual(slotItems(undefined, catalogue, "pose"), []);

// A second option in its own group (Lighting in Scene), with no ST Adaptations widget: the panel offers it from the
// catalogue, the jobs are the cross product, and the job writes it into the override field. Wearing waits for the
// Wardrobe node (colour tokens and footwear defaults), so the panel leaves it out.
const two = {
  ...catalogue,
  slots: { ...catalogue.slots, lighting: { label: "Lighting", group: { id: "scene", label: "Scene" }, omittable: true,
    primary: "lighting", lines: [{ key: "lighting", keyword: "Lighting", legacy: [] }] },
  wearing: { label: "Wearing", group: { id: "wardrobe", label: "Wardrobe" }, swappable: true,
    lines: [{ key: "wearing", keyword: "Wearing", legacy: [] }] } },
  groups: { ...catalogue.groups, lighting: [{ id: "studio", label: "Studio" }] },
  choices: { ...catalogue.choices, lighting: [{ id: "rim", name: "Rim", group: "studio", lines: { lighting: "Rim light." } },
    { id: "flash", name: "Flash", group: "studio", lines: { lighting: "Direct flash." } }] },
};
assert.deepEqual(panelSlots(two), ["pose", "lighting"]);
assert.deepEqual(panelSlots(null), ["pose"]);
assert.deepEqual(slotGroups(two), [{ id: "pose", label: "Pose", slots: ["pose"] }, { id: "scene", label: "Scene", slots: ["lighting"] }]);
assert.equal(allLabel(two, "lighting"), "(all lighting)");
const both = { on: true, options: { pose: { mode: "pick", picks: ["run", "kneel"] }, lighting: { mode: "pick", picks: ["rim"] } } };
assert.equal(asksForChoices({ on: true, options: { lighting: { mode: "pick", picks: ["rim"] } } }), true);
assert.deepEqual(graphVariants(v3(), both, two).variants.map((v) => v.label),
  ["Pose: Action › Running, Lighting: Studio › Rim", "Pose: Action › Kneeling, Lighting: Studio › Rim"]);
assert.deepEqual(selectionSummary(both, two).lines, ["Pose: Running, Kneeling", "Lighting: Rim"]);
assert.equal(selectionSummary({ on: true, options: { lighting: { mode: "all" } } }, two).upTo, 2);
const lit = applyVariant({ nodes: [{ id: 7, type: "STAdaptations", widgets_values: [false, "Use current", "Head: up\nLighting: old", "heroes", ""] }] },
  { pose: "run", lighting: "flash" }, two);
assert.deepEqual(lit.nodes[0].widgets_values, [true, "run", "Head: up\nLighting: Direct flash.", "heroes", ""]);
assert.equal(overrideWith("Lighting: old\n\nHead: up", two, "lighting", "Use current"), "Head: up");
assert.equal(overrideWith("", two, "lighting", "rim"), "Lighting: Rim light.");
console.log("adaptation_jobs ok");
