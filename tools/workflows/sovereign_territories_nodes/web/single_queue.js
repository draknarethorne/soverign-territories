// The ST Queue panel's logic (NT12 slice 4, SC11): the workflow open in ComfyUI, workflows chosen across folders, or
// every workflow under chosen folders, queued for several engines and images. Workflows are grouped by their Qwen
// workflow (the "base"): an engine's copy and the Qwen workflow it comes from are one choice, and the engine
// checkboxes pick the copies. Engines are installed copies, or ones composed at queue time (slice 3), offered per
// stage by the workspace's engine choices. Pure (no ComfyUI imports) so it can be tested with plain Node.
import { ENGINE_FOLDERS, ORIGINAL, candidates, composedFrom, engineIn, enginesUnder, inEngineFolder, offered,
  choicesFor, preselectedUnder, qwenUnder, selectWorkflows, standardIn, versionIn } from "./batch_queue.js";
import ENGINES from "./engines.js";
import { templateJobs } from "./templates.js";

const parent = (path) => path.split("/").slice(0, -1).join("/");

// The workflow a path belongs to: itself outside an engine folder (a Qwen, hand-named or V3 workflow), else its
// engine copy's source one folder up: D/firered/Hero_FireRed_X.json -> D/Hero_Qwen_X.json,
// D/firered/My_Test_FireRed.json -> D/My_Test.json (which need not exist); a V3 copy keeps its short name:
// D/qwen/Background.json -> D/Background.json.
export function baseOf(path, choices = null) {
  if (!inEngineFolder(path, choices)) return path;
  const parts = path.split("/");
  const name = parts.pop();
  const folder = parts.pop();
  if (versionIn(path, choices) !== ENGINES.baseline) return [...parts, name].join("/");
  const stem = name.replace(/\.json$/, "");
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
    const base = baseOf(path, choices);
    if (parent(base) !== folder) continue;
    if (!bases.has(base)) bases.set(base, new Set());
    bases.get(base).add(engineIn(path, choices));
  }
  return [...bases.keys()].sort().map((base) => ({ base, name: base.split("/").at(-1).replace(/\.json$/, ""),
    engines: [ORIGINAL, ...ENGINE_FOLDERS].filter((e) => bases.get(base).has(e)), installed: paths.includes(base) }));
}

// Every candidate of the chosen bases that its stage offers: [{engine, path}], base order then engine order.
function offeredFor(bases, paths, choices) {
  const chosen = new Set(bases);
  const order = [ORIGINAL, ...ENGINE_FOLDERS];
  const baseIn = (p) => baseOf(p, choices);
  return candidates(paths, choices).filter((p) => chosen.has(baseIn(p)) && offered(p, choices))
    .map((path) => ({ engine: engineIn(path, choices), path }))
    .sort((a, b) => bases.indexOf(baseIn(a.path)) - bases.indexOf(baseIn(b.path))
      || order.indexOf(a.engine) - order.indexOf(b.engine));
}

// The engines to show for the chosen bases, and those ticked to start with: pre-selected for a chosen workflow's
// stage, else each chosen workflow's standard engine (Qwen, or Qwen21 for V3) where it has one; `own` (the open
// workflow's engine) is always shown and ticked.
export function enginesFor(bases, paths, choices = null, own = null) {
  const jobs = offeredFor(bases, paths, choices);
  const order = [ORIGINAL, ...ENGINE_FOLDERS];
  const shown = new Set(jobs.map((j) => j.engine));
  const ticked = new Set(jobs.filter((j) => !choices || choicesFor(j.path, choices).preselect.includes(j.engine))
    .map((j) => j.engine));
  if (!ticked.size) jobs.filter((j) => j.engine === standardIn(j.path, choices)).forEach((j) => ticked.add(j.engine));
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
  const own = engineIn(open.path, choices);
  const out = jobs.filter((j) => j.path !== open.path);
  if (engines.includes(own)) out.unshift({ engine: own, path: open.path, how: "open" });
  if (own !== ORIGINAL || versionIn(open.path, choices) !== ENGINES.baseline) return out;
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

// The three "Workflows from" options, in the order the drop-down lists them.
export const SOURCES = [
  { id: "open", label: "The open workflow" },
  { id: "chosen", label: "Chosen workflows" },
  { id: "folders", label: "Folders (every workflow, subfolders included)" },
];
export const sourceOf = (id) => (SOURCES.some((s) => s.id === id) ? id : SOURCES[0].id);

// Chosen workflows across folders: what is selected in the folder being browsed (inFolder: that folder's bases)
// replaces that folder's earlier picks, and picks made in other folders stay. Returns the new sorted list.
export function choose(chosen, inFolder, selected) {
  const here = new Set(inFolder);
  return [...new Set([...chosen.filter((b) => !here.has(b)), ...selected.filter((b) => here.has(b))])].sort();
}

// The folders option's jobs, in queueJobs' shape: every offered workflow under the folders for the ticked engines.
// The command-line batch (bin\batch-queue.cmd) sends the same workflow list, so it goes through here too.
export const folderJobs = (workflows, paths, choices = null) => workflows
  .map((path) => ({ engine: engineIn(path, choices), path, how: composedFrom(path, paths, choices) ? "composed" : "installed" }));

// The engines shown and pre-ticked for a source: the open and chosen workflows by their bases, folders by what is
// under them.
export function sourceEngines(source, { bases = [], folders = [], paths, choices = null, own = null }) {
  if (source !== "folders") return enginesFor(bases, paths, choices, own);
  return { shown: enginesUnder(paths, folders, choices), ticked: preselectedUnder(paths, folders, choices) };
}

// Every source's jobs, one shape: {jobs: [{engine, path, how, source?, info?}], skipped}. Template jobs (the template
// list) are added for the chosen bases, or every Qwen workflow under the folders, unless a job already has that path.
// open: {path, modified} of the open workflow for the "open" source. Throws a message when there is nothing to queue.
export function planJobs(source, { bases = [], folders = [], engines, templates = [], paths, choices = null, open = null }) {
  let jobs;
  let from = bases;
  if (source === "folders") {
    if (!folders.length) throw new Error("Choose at least one workflow folder.");
    jobs = folderJobs(selectWorkflows(paths, folders, engines, choices), paths, choices);
    from = qwenUnder(paths, folders, choices);
  } else {
    if (source === "chosen" && !bases.length) throw new Error("Choose at least one workflow.");
    jobs = queueJobs(bases, engines, paths, choices, source === "open" ? open : null);
  }
  let skipped = [];
  if (templates.length && source === "open" && !open?.path) {
    skipped = ["the open workflow: never saved, so it has no Qwen workflow name to compose a template from"];
  } else if (templates.length) {
    const added = templateJobs(from, templates, paths, choices);
    const have = new Set(jobs.map((j) => j.path));
    // The open Qwen workflow with unsaved edits: the template is composed from the graph as it is now.
    const fromOpen = source === "open" && open.modified && open.path === from[0];
    jobs.push(...added.jobs.filter((j) => !have.has(j.path) && have.add(j.path))
      .map((j) => (fromOpen ? { ...j, how: "template-open" } : j)));
    skipped = added.skipped;
  }
  if (!jobs.length) {
    const what = source === "folders" ? "No workflows in those folders for the chosen engines or templates."
      : "No jobs: tick at least one engine the chosen workflows have, or pick a template.";
    throw Object.assign(new Error(what), { skipped });
  }
  return { jobs, skipped };
}

// A plain copy of a graph. ComfyUI keeps the open workflow's state behind reactive proxies, which structuredClone
// rejects (DataCloneError), so copy through JSON; a graph is plain JSON when saved anyway.
export const plainCopy = (graph) => JSON.parse(JSON.stringify(graph));
