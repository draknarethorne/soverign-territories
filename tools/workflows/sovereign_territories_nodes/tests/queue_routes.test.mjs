// Run: node tools/workflows/sovereign_territories_nodes/tests/queue_routes.test.mjs (also run by test_naming.py when Node is available).
// The ST Queue and ST Batch job routes (queue_common.js readJob, composeWith) stamp every job graph with the workflow
// path it came from (SC13e, SC13g). ComfyUI's app and api modules are stubbed: api serves an in-memory workspace.
import assert from "node:assert/strict";
import { registerHooks } from "node:module";

const stub = (name) => `data:text/javascript,export const ${name} = globalThis.__st_${name};`;
registerHooks({
  resolve(specifier, context, next) {
    if (specifier.endsWith("/scripts/app.js")) return { url: stub("app"), shortCircuit: true };
    if (specifier.endsWith("/scripts/api.js")) return { url: stub("api"), shortCircuit: true };
    return next(specifier, context);
  },
});

const PREFIX = "STFilenamePrefix";
const graph = (prefix, fields, loader = "LoadImage") => ({
  definitions: { subgraphs: [{ id: "sg", nodes: [] }] },
  nodes: [{ type: "sg", widgets_values: ["pos", "neg"] }, { type: "SaveImage", widgets_values: [prefix] },
    { type: loader, widgets_values: ["a.png"] }, { type: PREFIX, widgets_values: fields }],
  extra: { ds: { scale: 1 } },
});
const qwen = "Female/0_Edit/background/Female_Qwen_Edit_Background.json";
const files = {
  [qwen]: graph("sovereign-females/female/0_Edit/background/Female_Qwen_Edit_Background",
    ["Category and character folders", "x", "Unknown", "", "sovereign-females", "", "", "", "", ""]),
  "_templates/ST3_FireRed_Final_V2.json": graph("x", ["Custom", "t", "Unknown", "", "", "", "", "", "", ""], "STLoadImage"),
};
const respond = (body, status = 200) => ({ ok: status < 400, status, statusText: String(status),
  text: async () => JSON.stringify(body) });
globalThis.__st_app = { extensionManager: {} };
globalThis.__st_api = {
  fetchApi: async (url) => {
    if (url === "/object_info/STFilenamePrefix") return respond({ [PREFIX]: { input: { optional: { engine: [] } } } });
    const path = decodeURIComponent(url.replace(/^\/userdata\//, "")).replace(/^workflows\//, "");
    return path in files ? respond(structuredClone(files[path])) : respond({ error: "not found" }, 404);
  },
};
const { composeWith, readJob } = await import("../web/queue_common.js");

const FIRE = { label: "FireRed", template: "ST3_FireRed_Final" };
const choices = { compose: { firered: FIRE }, megapixels: 1, engines: null };
const paths = Object.keys(files);
const prefix = (wf) => wf.nodes.find((n) => n.type === PREFIX).widgets_values;

// An installed workflow: its own path, everything else as saved.
const installed = await readJob(qwen, paths, choices);
assert.deepEqual(installed.extra, { ds: { scale: 1 }, st_source: qwen });
assert.deepEqual(prefix(installed), files[qwen].nodes[3].widgets_values);
// An engine with no installed copy: composed from the Qwen workflow and stamped with its path; the engine field names
// the engine it runs, the other fields stay blank and the set's group is kept.
const fire = "Female/0_Edit/background/firered/Female_FireRed_Edit_Background.json";
const composed = await readJob(fire, paths, choices);
assert.equal(composed.extra.st_source, qwen);
assert.deepEqual(prefix(composed), ["Category and character folders",
  "{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}", "Unknown", "",
  "sovereign-females", "", "", "", "FireRed", ""]);
assert.equal(composed.nodes[1].widgets_values[0], "sovereign-females/female/0_Edit/background/firered/Female_FireRed_Edit_Background");
// A template job from an open, edited Qwen workflow (ST Queue's template-open route) carries its saved path too.
const open = await composeWith(structuredClone(files[qwen]), qwen, "firered", FIRE, 1);
assert.equal(open.extra.st_source, qwen);
console.log("queue route tests passed");
