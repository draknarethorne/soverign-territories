// What the ST Batch and ST Queue tabs share: reading the workspace through ComfyUI's API, building a job's graph
// (installed or composed, NT12 slice 3) and queueing jobs through a reused workflow tab. Only one of the two tabs
// queues at a time (`busy`), since both drive the active workflow.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { findLoader } from "./folder_queue.js";
import { composedFrom, duration, estimateBatch, runBatch } from "./batch_queue.js";
import { composeWorkflow, templatePath } from "./compose.js";

export async function json(url, options) {
  const response = await api.fetchApi(url, options);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error ?? response.statusText);
  return body;
}
export const post = (url, body) => json(url, { method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body ?? {}) });

export const listWorkflows = () => json("/userdata?dir=workflows&recurse=true&split=false&full_info=false");
export const readWorkflow = (path) => json(`/userdata/${encodeURIComponent(`workflows/${path}`)}`);
// The workspace's engine choices written by deploy, or null (every engine offered and ticked, as before).
export const engineChoices = () => json(`/userdata/${encodeURIComponent("st-engine-choices.json")}`).catch(() => null);
export const imageFolders = async () =>
  (await json("/object_info/STFolderQueue")).STFolderQueue.input.required.queue_folder[0];
export const folderImages = async (folder, cap) =>
  (await json(`/sovereign/queue_folder?folder=${encodeURIComponent(folder)}&cap=${encodeURIComponent(cap)}`)).images;
// The ST Jobs summary (recent timings, what is already waiting), or null on a ComfyUI not yet restarted for it.
export const jobSummary = () => json("/sovereign/jobs?recent=0&upcoming=0").catch(() => null);

// "≈ 3h 10m (qwen21 2h 40m, sensenova 30m); after the 1,200 already waiting, done ≈ 23:05"
export function estimateText(p, summary) {
  if (!summary) return "Time estimate: restart ComfyUI (when its queue is empty) to enable ST Jobs timings.";
  const e = estimateBatch(p.workflows, p.images, p.runs, summary.timings.engine);
  const parts = Object.entries(e.perEngine).map(([engine, r]) =>
    `${engine} ${r.jobs} job(s) ${r.seconds ? duration(r.seconds) : "no timing yet"}`);
  const finish = new Date(summary.estimate.finish + e.seconds * 1000);
  return `Time ≈ ${duration(e.seconds)}${e.unknown ? ` + ${e.unknown} job(s) of untimed engines` : ""}\n  ${parts.join("\n  ")}\n`
    + `Already waiting: ${summary.waiting} job(s) ≈ ${duration(summary.estimate.seconds)}; `
    + `all done ≈ ${finish.toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" })}`;
}

// An engine's job composed from a Qwen workflow graph (saved or open), with a message saying what is missing.
export async function composeFrom(source, sourcePath, engine, choices) {
  const info = choices.compose[engine];
  const template = await readWorkflow(templatePath(source, info)).catch(() => {
    throw new Error(`composing it needs ${templatePath(source, info)} (deploy --templates copies it)`);
  });
  try {
    return composeWorkflow(source, template, sourcePath, engine, info, choices.megapixels);
  } catch (e) {
    throw new Error(`cannot compose it from ${sourcePath}: ${e.message ?? e}`);
  }
}

// The graph to queue for a chosen path: the installed workflow, or one composed for an engine with no copy of it.
export async function readJob(path, paths, choices) {
  const from = composedFrom(path, paths, choices);
  if (!from) return await readWorkflow(path);
  return await composeFrom(await readWorkflow(from.source), from.source, from.engine, choices);
}

export const outcome = (result, jobs) => `Queued ${result.queued} of ${jobs} job(s).`
  + (result.stopped ? `\nStopped: ${result.stopped}` : "")
  + (result.skipped.length ? `\nSkipped:\n${result.skipped.map((s) => `  ${s}`).join("\n")}` : "");

// The line under an image list naming what is selected now; a Shift+click range from the top includes
// "(all categories)", which covers every folder.
export function showChosenImages(select, line) {
  const chosen = [...select.selectedOptions].map((o) => o.value);
  line.textContent = !chosen.length ? "Selected: none"
    : `Selected: ${chosen.join(", ")}${chosen.some((c) => c.startsWith("(")) ? " (every folder)" : ""}`;
}

// Shared by both tabs; `listeners` are called when `running` changes so each can enable or disable its buttons.
export const busy = { running: false, cancel: false, listeners: new Set() };
const changed = () => busy.listeners.forEach((f) => f());

// Loads each job's graph (build(key) -> graph, or throws a message) into the reused workflow tab `tabName`, sets its
// image and queues; returns runBatch's result. keys name the jobs in progress and skip messages.
export async function queueInTab(tabName, keys, images, runs, build, progress) {
  if (busy.running) throw new Error("The other ST tab is still queueing; wait for it or cancel it.");
  busy.running = true;
  busy.cancel = false;
  changed();
  const workflowStore = app.extensionManager.workflow;
  let tab = workflowStore.openWorkflows.find((w) => w.filename === tabName);
  let loader;
  try {
    return await runBatch(keys, images, runs, {
      tab: tabName,
      load: async (key) => {
        let graph;
        try { graph = await build(key); } catch (e) { return String(e.message ?? e); }
        await app.loadGraphData(graph, true, true, tab ?? tabName);
        tab ??= workflowStore.activeWorkflow;
        const found = findLoader(app.rootGraph.nodes);
        loader = found.loader;
        return loader ? true : found.error;
      },
      queue: async (image, count) => {
        loader.widgets.find((w) => w.name === "image").value = image;
        return await app.queuePrompt(0, count);
      },
      isActive: () => workflowStore.activeWorkflow === tab && app.rootGraph.getNodeById(loader.id) === loader,
      cancelled: () => busy.cancel,
      progress,
    });
  } finally {
    busy.running = false;
    changed();
  }
}
