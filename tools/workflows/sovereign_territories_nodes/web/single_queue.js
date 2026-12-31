// The ST Queue panel's logic (NT12 slice 4): one or more chosen workflows, or the one open in ComfyUI, queued for
// several engines and images. Workflows are grouped by their Qwen workflow (the "base"): an engine's copy and the
// Qwen workflow it comes from are one choice, and the engine checkboxes pick the copies. Engines follow ST Batch:
// installed copies, or ones composed at queue time (slice 3), offered per stage by the workspace's engine choices.
// Pure (no ComfyUI imports) so it can be tested with plain Node.
import { ENGINE_FOLDERS, ORIGINAL, candidates, composedFrom, engineOf, offered, choicesFor } from "./batch_queue.js";

const parent = (path) => path.split("/").slice(0, -1).join("/");

// The workflow a path belongs to: itself for a Qwen (or hand-named) workflow, else its engine copy's source one folder
// up: D/firered/Hero_FireRed_X.json -> D/Hero_Qwen_X.json, D/firered/My_Test_FireRed.json -> D/My_Test.json (which
// need not exist).
export function baseOf(path) {
  if (engineOf(path) === ORIGINAL) return path;
  const parts = path.split("/");
  const stem = parts.pop().replace(/\.json$/, "");
  const folder = parts.pop();
  const suffix = `_${folder}`.toLowerCase();
  if (stem.toLowerCase().endsWith(suffix) && stem.length > suffix.length) {
    return [...parts, `${stem.slice(0, -suffix.length)}.json`].join("/");
  }
  return [...parts, `${stem.replace(/^([^_]+)_[^_]+_/, "$1_Qwen_")}.json`].join("/");
}

// The choices of one folder: each base whose workflows sit directly in it or in its engine folders, in name order,
// with the engines that have a candidate for it (installed or composable).
export function workflowsIn(paths, folder, choices = null) {
  const bases = new Map();
  for (const path of candidates(paths, choices)) {
    const base = baseOf(path);
    if (parent(base) !== folder) continue;
    if (!bases.has(base)) bases.set(base, new Set());
    bases.get(base).add(engineOf(path));
  }
  return [...bases.keys()].sort().map((base) => ({ base, name: base.split("/").at(-1).replace(/\.json$/, ""),
    engines: [ORIGINAL, ...ENGINE_FOLDERS].filter((e) => bases.get(base).has(e)), installed: paths.includes(base) }));
}

// Every candidate of the chosen bases that its stage offers: [{engine, path}], base order then engine order.
function offeredFor(bases, paths, choices) {
  const chosen = new Set(bases);
  const order = [ORIGINAL, ...ENGINE_FOLDERS];
  return candidates(paths, choices).filter((p) => chosen.has(baseOf(p)) && offered(p, choices))
    .map((path) => ({ engine: engineOf(path), path }))
    .sort((a, b) => bases.indexOf(baseOf(a.path)) - bases.indexOf(baseOf(b.path))
      || order.indexOf(a.engine) - order.indexOf(b.engine));
}

// The engines to show for the chosen bases, and those ticked to start with: pre-selected for a chosen workflow's
// stage, else Qwen where a chosen base has it; `own` (the open workflow's engine) is always shown and ticked.
export function enginesFor(bases, paths, choices = null, own = null) {
  const jobs = offeredFor(bases, paths, choices);
  const order = [ORIGINAL, ...ENGINE_FOLDERS];
  const shown = new Set(jobs.map((j) => j.engine));
  const ticked = new Set(jobs.filter((j) => !choices || choicesFor(j.path, choices).preselect.includes(j.engine))
    .map((j) => j.engine));
  if (!ticked.size && shown.has(ORIGINAL)) ticked.add(ORIGINAL);
  if (own) {
    shown.add(own);
    ticked.add(own);
  }
  return { shown: order.filter((e) => shown.has(e)), ticked: order.filter((e) => ticked.has(e)) };
}

// The jobs for chosen bases and engines, each with how its graph is built:
//   installed  the workspace's workflow file          composed  from the saved Qwen workflow (slice 3)
//   open       the open graph as it is, unsaved edits included
//   from-open  composed from the open Qwen graph, so its unsaved edits reach the other engines too
// open: {path, modified} of the open workflow (path null when it was never saved), or null in folder mode.
export function queueJobs(bases, engines, paths, choices = null, open = null) {
  const jobs = offeredFor(bases, paths, choices).filter((j) => engines.includes(j.engine))
    .map((j) => ({ ...j, how: composedFrom(j.path, paths, choices) ? "composed" : "installed" }));
  if (!open) return jobs;
  if (!open.path) return [{ engine: ORIGINAL, path: null, how: "open" }];
  const own = engineOf(open.path);
  const out = jobs.filter((j) => j.path !== open.path);
  if (engines.includes(own)) out.unshift({ engine: own, path: open.path, how: "open" });
  if (own !== ORIGINAL) return out;
  return out.map((j) => {
    const composable = Boolean(choices?.compose?.[j.engine]);
    if (j.how === "composed" || (composable && open.modified && j.how === "installed")) return { ...j, how: "from-open" };
    return j;
  });
}

// Preview lines, one per job: "  firered: D/firered/Hero_FireRed_X.json (composed from the open workflow)".
export function describeJobs(jobs) {
  const note = { installed: "", composed: " (composed from the saved Qwen workflow)", open: " (the open workflow as it is)",
    "from-open": " (composed from the open workflow)", template: " (template %s, composed from the saved Qwen workflow)",
    "template-open": " (template %s, composed from the open workflow)" };
  return jobs.map((j) => `  ${j.engine}: ${j.path ?? "(unsaved open workflow)"}${
    note[j.how].replace("%s", j.info?.template ?? "")}`);
}

// A plain copy of a graph. ComfyUI keeps the open workflow's state behind reactive proxies, which structuredClone
// rejects (DataCloneError), so copy through JSON; a graph is plain JSON when saved anyway.
export const plainCopy = (graph) => JSON.parse(JSON.stringify(graph));
