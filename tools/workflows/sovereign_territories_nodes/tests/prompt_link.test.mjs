// prompt_link.js: ST Prompt and ST Adaptations put in front of an engine's prompt subgraph, with their links.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { SWAP_DEFAULTS, linkPromptNodes, promptInstance, promptNodes, promptTexts, swapValues } from "../web/prompt_link.js";

const input = (name, type, link = null) => ({ name, type, widget: { name }, link });
// A V2 engine copy: prompt subgraph instance (with or without a negative), prefix node and saver, as in _templates.
export function engineGraph(negative = true) {
  return {
    last_node_id: 20, last_link_id: 30,
    definitions: { subgraphs: [{ id: "sg", nodes: [] }] },
    nodes: [
      { id: 10, type: "sg", pos: [1000, 100], inputs: [input("prompt", "STRING"), ...(negative ? [input("prompt_1", "STRING")] : []),
        input("seed", "INT"), { name: "images.image_1", type: "IMAGE", link: 30 }],
      widgets_values: ["template text", ...(negative ? ["template neg"] : []), 7], outputs: [{ name: "IMAGE", links: [] }] },
      { id: 11, type: "SaveImage", widgets_values: ["x"], inputs: [], outputs: [] },
      { id: 12, type: "STLoadImage", widgets_values: ["a.png"], inputs: [], outputs: [{ name: "IMAGE", links: [30] }] },
      { id: 13, type: "STFilenamePrefix", widgets_values: ["Custom", "t", "Unknown", "", "", "", "", "", "", ""],
        inputs: [{ name: "filename", type: "STRING", link: null }, input("variant", "STRING")], outputs: [] },
    ],
    links: [[30, 12, 0, 10, 3, "IMAGE"]],
  };
}

const linked = (wf, to, name) => {
  const node = wf.nodes.find((n) => n.id === to);
  const id = node.inputs.find((i) => i.name === name).link;
  const l = wf.links.find((x) => x[0] === id);
  return l ? [wf.nodes.find((n) => n.id === l[1]).type, l[2]] : null;
};

// Inserted: the text feeds the swap node, the swap node the prompt and the prefix variant, the negative the engine's.
const wf = engineGraph();
const swap = [true, "kneeling", "", "_base_sets/female", ""];
linkPromptNodes(wf, wf.nodes[0], { prompt: "Pose: A.", negative: "blurry", swap });
assert.deepEqual(promptTexts(wf), ["Pose: A.", "blurry"]);
assert.deepEqual(swapValues(wf), swap);
assert.deepEqual(linked(wf, promptNodes(wf).swap.id, "prompt"), ["STPrompt", 0]);
assert.deepEqual(linked(wf, 10, "prompt"), ["STAdaptations", 0]);
assert.deepEqual(linked(wf, promptNodes(wf).swap.id, "negative"), ["STPrompt", 1]);
const showId = wf.nodes.find((n) => n.type === "STResolvedPrompt").id;
assert.deepEqual(linked(wf, showId, "prompt"), ["STAdaptations", 0], "the display shows what the engine is given");
assert.deepEqual(linked(wf, showId, "negative"), ["STAdaptations", 3]);
assert.deepEqual(linked(wf, 10, "prompt_1"), ["STAdaptations", 3], "the negative goes through the swap (pose negatives)");
assert.deepEqual(linked(wf, 13, "variant"), ["STAdaptations", 1]);
assert.deepEqual(wf.nodes[0].widgets_values, ["", "", 7], "the linked widgets are emptied; the others kept");
assert.deepEqual(linked(wf, 10, "images.image_1"), ["STLoadImage", 0], "existing links stay");
assert.equal(wf.last_node_id, 23);
assert.equal(wf.last_link_id, 37);
assert.equal(new Set(wf.links.map((l) => l[0])).size, wf.links.length, "link ids are unique");

// Positive-only engine (FireRed, Ideogram): no negative link; the text node keeps its negative.
const fr = engineGraph(false);
linkPromptNodes(fr, fr.nodes[0], { prompt: "P", negative: "N" });
assert.equal(fr.links.filter((l) => l[1] === promptNodes(fr).text.id).length, 1);
assert.equal(fr.links.filter((l) => l[1] === promptNodes(fr).swap.id && l[2] === 3).length, 0, "no negative output link");
assert.deepEqual(fr.nodes[0].widgets_values, ["", 7]);
assert.deepEqual(swapValues(fr), SWAP_DEFAULTS);

// A graph that already has the nodes (a V3 template) is refilled and relinked, never given a second pair.
linkPromptNodes(wf, wf.nodes[0], { prompt: "Pose: B.", swap: [false] });
assert.equal(wf.nodes.filter((n) => n.type === "STPrompt").length, 1);
assert.equal(wf.nodes.filter((n) => n.type === "STAdaptations").length, 1);
assert.equal(wf.nodes.filter((n) => n.type === "STResolvedPrompt").length, 1);
assert.deepEqual(promptTexts(wf), ["Pose: B.", ""]);
assert.deepEqual(swapValues(wf), [false, "Use current", "", "", ""]);
assert.deepEqual(linked(wf, 10, "prompt"), ["STAdaptations", 0]);
const used = new Set(wf.links.map((l) => l[0]));
for (const n of wf.nodes) for (const o of n.outputs ?? []) for (const id of o.links ?? []) assert.ok(used.has(id), "no stale output link");

// A graph without the nodes reads as V2.
assert.equal(promptTexts(engineGraph()), null);
assert.deepEqual(swapValues(engineGraph()), SWAP_DEFAULTS);

// The fixture test_prompt_link.py also checks tools/workflows/prompt_link.py with, so the two keep one rule.
const shared = JSON.parse(readFileSync(new URL("./prompt_link_cases.json", import.meta.url), "utf-8"));
for (const c of shared.cases) {
  for (const g of [c.graph, c.expected]) assert.equal(promptInstance(g)?.id, c.target, `prompt instance: ${c.name}`);
  const graph = structuredClone(c.graph);
  linkPromptNodes(graph, graph.nodes.find((n) => n.id === c.target), c.args);
  assert.deepEqual(graph, c.expected, c.name);
}
const padded = shared.cases.find((c) => c.name.includes("padded")).expected;
assert.equal(padded.nodes.find((n) => n.type === "STAdaptations").widgets_values.length, SWAP_DEFAULTS.length);
console.log("prompt_link tests passed");
