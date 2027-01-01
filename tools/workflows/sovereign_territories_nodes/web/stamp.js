// The path stamp and cache key (SC13e, docs/design/st-filename-prefix.md "Path stamp"): every queued workflow carries
// the saved path it came from in workflow.extra.st_source, so the prefix node can derive stage, label and variant, and
// each prefix node in the queued prompt gets an st_key input (the stamp and the prompt's model files). ComfyUI's cache
// signature includes every input value, so an identical re-queue reuses the cached prefix while a changed path or model
// runs the node again; the node never declares st_key, so validation and the node itself ignore it.
// Pure (no ComfyUI imports) so it can be tested with plain Node; stamp_hook.js applies it to every queued prompt.

export const PREFIX = "STFilenamePrefix";
// ST Adaptations reads the same stamp and models (the engine rendering and its workflow name), so it is keyed too.
const PREFIXES = [PREFIX, "STAdaptations"];
export const KEY = "st_key";
const MODEL_FILE = /\.(safetensors|gguf|ckpt|pt|pth|bin|sft)$/i;

// A graph stamped with the workflow path its job came from (relative to the workflows folder; "" or null: none). A job
// composed for another engine is stamped with its Qwen source's path. Changes and returns graph.
export function stampGraph(graph, path) {
  graph.extra = { ...(graph.extra ?? {}) };
  if (path) graph.extra.st_source = path.replace(/^workflows\//, "");
  else delete graph.extra.st_source;
  return graph;
}

// Whether a tab is one of the ST scratch tabs (scratch: their names), including a duplicate that ComfyUI names
// "ST Queue (2)" when a graph is loaded under a name already open.
export function isScratchTab(filename, scratch) {
  return typeof filename === "string" && scratch.has(filename.replace(/ \(\d+\)$/, ""));
}

// The workflow path of the tab a prompt is queued from: open is ComfyUI's workflow store entries ({filename, path,
// isTemporary, activeState}), active the active one, id the queued workflow's id, scratch the ST tab names. A tab whose
// graph has that id wins (the active one first); else the active tab. undefined: keep the stamp the graph already has
// (an ST tab, which holds its job's own stamp); null: an unsaved workflow, stamped with nothing.
export function queueSource(open, active, id, scratch) {
  const same = (open ?? []).filter((w) => id && w.activeState?.id === id);
  const tab = same.includes(active) ? active : same.length === 1 ? same[0] : active;
  if (!tab) return null;
  if (isScratchTab(tab.filename, scratch)) return undefined;
  if (tab.isTemporary || !tab.path) return null;
  return tab.path.replace(/^workflows\//, "");
}

// The prompt's model files, sorted: every string input naming a model file (diffusion model, checkpoint, LoRA ...).
export function modelFiles(output) {
  const files = new Set();
  for (const node of Object.values(output ?? {})) {
    for (const value of Object.values(node?.inputs ?? {})) {
      if (typeof value === "string" && MODEL_FILE.test(value)) files.add(value);
    }
  }
  return [...files].sort();
}

// The payload api.queuePrompt sends ({output, workflow}) stamped for the tab it was queued from (source from
// queueSource), with the cache key on each prefix node. Changes and returns data.
export function stampPayload(data, source) {
  if (!data?.workflow || !data.output) return data;
  if (source !== undefined) stampGraph(data.workflow, source);
  const key = JSON.stringify([data.workflow.extra?.st_source ?? "", modelFiles(data.output)]);
  for (const node of Object.values(data.output)) {
    if (PREFIXES.includes(node?.class_type) && node.inputs) node.inputs[KEY] = key;
  }
  return data;
}
