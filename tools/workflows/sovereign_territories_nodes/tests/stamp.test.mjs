// Run: node tools/workflows/sovereign_territories_nodes/tests/stamp.test.mjs (also run by test_naming.py when Node is available).
// The path stamp and cache key every queued prompt carries (SC13e).
import assert from "node:assert/strict";
import { isScratchTab, KEY, modelFiles, queueSource, stampGraph, stampPayload } from "../web/stamp.js";

const ST_TABS = new Set(["ST Live", "ST Queue", "ST Batch"]);
const tab = (filename, path, id, isTemporary = false) => ({ filename, path, isTemporary, activeState: { id } });
const saved = tab("0b_Background_Basic.json", "workflows/_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json", "a");
const other = tab("Other.json", "workflows/_custom/Other.json", "b");
const scratch = tab("ST Batch", "workflows/ST Batch.json", "c", true);
const unsaved = tab("Unsaved Workflow.json", "workflows/Unsaved Workflow.json", "d", true);

// The tab whose graph was queued, relative to the workflows folder; the active one when the id matches none.
assert.equal(queueSource([saved, other], other, "a", ST_TABS), "_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json");
assert.equal(queueSource([saved, other], other, "zzz", ST_TABS), "_custom/Other.json");
// Two tabs of the same workflow: the active one.
const copy = tab("Copy.json", "workflows/Copy.json", "a");
assert.equal(queueSource([saved, copy], copy, "a", ST_TABS), "Copy.json");
// An ST tab keeps its job's own stamp; an unsaved workflow has none.
assert.equal(queueSource([scratch], scratch, "c", ST_TABS), undefined);
// A duplicate ComfyUI opened as "ST Queue (3)" is still an ST tab (it lost the stamp before, January 1, 2027).
const duplicate = tab("ST Queue (3)", "workflows/ST Queue (3).json", "e", true);
assert.equal(queueSource([duplicate], duplicate, "e", ST_TABS), undefined);
assert.equal(isScratchTab("ST Live (12)", ST_TABS), true);
assert.equal(isScratchTab("ST Queue copy", ST_TABS), false);
assert.equal(isScratchTab(undefined, ST_TABS), false);
assert.equal(queueSource([unsaved], unsaved, "d", ST_TABS), null);
assert.equal(queueSource([], null, "d", ST_TABS), null);

// A job graph is stamped on a copy of its extra; none removes an old stamp.
const graph = { extra: { ds: { scale: 1 } } };
const before = graph.extra;
assert.deepEqual(stampGraph(graph, "workflows/_custom/A/B.json").extra, { ds: { scale: 1 }, st_source: "_custom/A/B.json" });
assert.deepEqual(before, { ds: { scale: 1 } });
assert.deepEqual(stampGraph(graph, null).extra, { ds: { scale: 1 } });

const output = () => ({
  1: { class_type: "UNETLoader", inputs: { unet_name: "qwen_image_2.1_edit_fp8.safetensors" } },
  2: { class_type: "LoraLoaderModelOnly", inputs: { lora_name: "Lightning-4steps.safetensors", model: ["1", 0] } },
  3: { class_type: "STFilenamePrefix", inputs: { filename: ["5", 1], layout: "Category and character folders" } },
  4: { class_type: "CLIPTextEncode", inputs: { text: "a photo.png of her" } },
});
assert.deepEqual(modelFiles(output()), ["Lightning-4steps.safetensors", "qwen_image_2.1_edit_fp8.safetensors"]);

// The queued payload: stamped for its tab, and the prefix node keyed by the stamp and the model files.
const payload = (extra = {}) => ({ output: output(), workflow: { id: "a", extra } });
const run = stampPayload(payload(), "_custom/A/B.json");
assert.equal(run.workflow.extra.st_source, "_custom/A/B.json");
const key = run.output[3].inputs[KEY];
assert.deepEqual(JSON.parse(key), ["_custom/A/B.json", ["Lightning-4steps.safetensors", "qwen_image_2.1_edit_fp8.safetensors"]]);
assert.equal(run.output[1].inputs[KEY], undefined);
// ST Adaptations reads the stamp and the model too, so it gets the same key.
const adapted = payload();
adapted.output[6] = { class_type: "STAdaptations", inputs: { prompt: ["7", 0], adaptations: false, pose: "Use current" } };
assert.equal(stampPayload(adapted, "_custom/A/B.json").output[6].inputs[KEY], key);
// The same workflow re-queued keys the same (ComfyUI reuses the cached prefix); a moved workflow or another model not.
assert.equal(stampPayload(payload(), "_custom/A/B.json").output[3].inputs[KEY], key);
assert.notEqual(stampPayload(payload(), "_custom/A/C.json").output[3].inputs[KEY], key);
const fire = payload();
fire.output[1].inputs.unet_name = "firered_edit.safetensors";
assert.notEqual(stampPayload(fire, "_custom/A/B.json").output[3].inputs[KEY], key);
// An ST tab (undefined) keeps the job's stamp; an unsaved workflow (null) loses any it was loaded with.
assert.equal(stampPayload(payload({ st_source: "_custom/Job.json" }), undefined).workflow.extra.st_source, "_custom/Job.json");
assert.equal(stampPayload(payload({ st_source: "_custom/Job.json" }), null).workflow.extra.st_source, undefined);
assert.deepEqual(stampPayload(undefined, "x"), undefined);

console.log("stamp tests passed");
