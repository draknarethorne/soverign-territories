// What the ST Queue tab's options share: reading the workspace through ComfyUI's API, building a job's graph
// (installed or composed, NT12 slice 3) and queueing jobs through a reused workflow tab. Only one queueing pass runs
// at a time (`busy`), since it drives the active workflow.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { findLoader } from "./folder_queue.js";
import { composedFrom, duration, estimateBatch, largeBatchWarning, runBatch } from "./batch_queue.js";
import { composeWorkflow, templatePath, withEngineField } from "./compose.js";
import { isScratchTab, stampGraph } from "./stamp.js";
import { templateJobs, templateNames } from "./templates.js";

export async function json(url, options) {
  const response = await api.fetchApi(url, options);
  const text = await response.text();
  let body = {};
  try { body = text ? JSON.parse(text) : {}; } catch { body = { error: text.slice(0, 200) }; }
  if (!response.ok) {
    // An empty 404 is a route this ComfyUI has not loaded: it was started before the ST nodes were updated.
    throw new Error(body.error ?? (response.status === 404 && url.startsWith("/sovereign/")
      ? "this ComfyUI needs a restart (once its queue is empty) to load the updated ST nodes" : response.statusText));
  }
  return body;
}
export const post = (url, body) => json(url, { method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body ?? {}) });

export const listWorkflows = () => json("/userdata?dir=workflows&recurse=true&split=false&full_info=false");
export const readWorkflow = (path) => json(`/userdata/${encodeURIComponent(`workflows/${path}`)}`);
// The workspace's engine choices written by deploy, with `versions` ({path: version} for every workflow whose stamp
// names a version other than the baseline, read by the server), or null (every engine offered and ticked, as before).
export const workflowVersions = () => json("/sovereign/workflow_versions").then((b) => b.versions ?? {}).catch(() => ({}));
export const engineChoices = async () => {
  const [choices, versions] = await Promise.all([
    json(`/userdata/${encodeURIComponent("st-engine-choices.json")}`).catch(() => null), workflowVersions()]);
  return choices && { ...choices, versions };
};
export const imageFolders = async () =>
  (await json("/object_info/STFolderQueue")).STFolderQueue.input.required.queue_folder[0];
export const folderImages = async (folder, cap) =>
  (await json(`/sovereign/queue_folder?folder=${encodeURIComponent(folder)}&cap=${encodeURIComponent(cap)}`)).images;
// The ST Jobs summary (recent timings, what is already waiting), or null on a ComfyUI not yet restarted for it.
export const jobSummary = () => json("/sovereign/jobs?recent=0&upcoming=0").catch(() => null);
// The published ST Adaptations catalogue (st-slot-choices.json), or null when the install has none yet.
export const slotChoices = () => json("/sovereign/slot_choices").catch(() => null);

// "≈ 3h 10m (qwen21 2h 40m, sensenova 30m); after the 1,200 already waiting, done ≈ 23:05"
export function estimateText(p, summary) {
  if (!summary) return "Time estimate: restart ComfyUI (when its queue is empty) to enable ST Jobs timings.";
  const e = estimateBatch(p.workflows, p.images, p.runs, summary.timings.engine, p.engineFor);
  const parts = Object.entries(e.perEngine).map(([engine, r]) =>
    `${engine} ${r.jobs} job(s) ${r.seconds ? duration(r.seconds) : "no timing yet"}`);
  const finish = new Date(summary.estimate.finish + e.seconds * 1000);
  return `Time ≈ ${duration(e.seconds)}${e.unknown ? ` + ${e.unknown} job(s) of untimed engines` : ""}\n  ${parts.join("\n  ")}\n`
    + `Already waiting: ${summary.waiting} job(s) ≈ ${duration(summary.estimate.seconds)}; `
    + `all done ≈ ${finish.toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" })}`;
}

// After the first confirmation: true unless the batch is large (largeBatchWarning) and the user then declines. The
// estimate uses ST Jobs timings when this ComfyUI has them; without them only the job count can trigger it.
export async function confirmLarge(p, jobs) {
  const summary = await jobSummary();
  const seconds = summary ? estimateBatch(p.workflows, p.images, p.runs, summary.timings.engine, p.engineFor).seconds : 0;
  const text = largeBatchWarning(jobs, seconds);
  return !text || window.confirm(text);
}

// Composed jobs name their output with {engine}/{variant}, which a ComfyUI started before the engine fields were added
// rejects at validation ("Use only {name}, ..."): every composed job then fails while the installed ones run. Checked
// once per page load, so a composed job is refused up front instead.
let engineFields;
const engineFieldsLoaded = () => (engineFields ??= json("/object_info/STFilenamePrefix").then((o) => {
  const input = o.STFilenamePrefix?.input ?? {};
  return "engine" in (input.required ?? {}) || "engine" in (input.optional ?? {});
}).catch(() => true));
const RESTART = "this ComfyUI needs a restart (once its queue is empty) to load the updated ST filename node; "
  + "until then only the installed (pre-generated) workflows run";

// The template list's multi-select, filled with the install's ST templates; chosen() gives the names picked.
export function templateSelect(element, style) {
  const select = element("select", { multiple: true, size: 5, style,
    title: "Each picked template runs as its own engine beside the ticked engines, composed from the Qwen workflows; "
      + "a version other than V2 is kept apart (ST2_Qwen_Edit_V3 -> qwen_v3)." });
  return { select, fill: (paths) => select.replaceChildren(...templateNames(paths)
    .map((n) => element("option", { value: n, textContent: n }))),
  chosen: () => [...select.selectedOptions].map((o) => o.value) };
}

// The template jobs for the chosen Qwen workflows that are not already planned, with what could not be composed.
export function addTemplateJobs(bases, names, paths, choices, planned) {
  const have = new Set(planned);
  const { jobs, skipped } = templateJobs(bases, names, paths, choices);
  return { jobs: jobs.filter((j) => !have.has(j.path) && have.add(j.path)), skipped };
}
export const skippedText = (skipped) => (skipped.length ? `\nNot composed with a template (${skipped.length}):\n  `
  + `${skipped.slice(0, 10).join("\n  ")}${skipped.length > 10 ? `\n  ... and ${skipped.length - 10} more` : ""}` : "");

// An engine's job composed from a Qwen workflow graph (saved or open), with a message saying what is missing.
export const composeFrom = (source, sourcePath, engine, choices) =>
  composeWith(source, sourcePath, engine, choices.compose[engine], choices.megapixels, choices.engines);

// The same for an explicit rule ({label, template, file?, prompt rules}): an engine's or one from the template list.
// Stamped with the source's path (a saved workflow's: an unsaved one is never composed), from which the prefix node
// takes stage, label and variant; its engine field names the engine it runs, since the stamped name is the source's.
export async function composeWith(source, sourcePath, engine, info, megapixels, engines = null) {
  if (!megapixels) throw new Error("this install has no engine choices yet (deploy publishes them with its size)");
  if (!await engineFieldsLoaded()) throw new Error(RESTART);
  const template = await readWorkflow(templatePath(source, info)).catch(() => {
    throw new Error(`composing it needs ${templatePath(source, info)} (deploy --templates copies it)`);
  });
  try {
    const job = composeWorkflow(source, template, sourcePath, engine, info, megapixels, engines);
    return stampGraph(withEngineField(job, info.label), sourcePath);
  } catch (e) {
    throw new Error(`cannot compose it from ${sourcePath}: ${e.message ?? e}`);
  }
}

// The graph to queue for a chosen path: the installed workflow, or one composed for an engine with no copy of it;
// stamped with the path it came from.
export async function readJob(path, paths, choices) {
  const from = composedFrom(path, paths, choices);
  if (!from) return stampGraph(await readWorkflow(path), path);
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

// Shared by both tabs and the folder queue button; `listeners` are called when `running` changes so each can enable or
// disable its buttons.
export const busy = { running: false, cancel: false, listeners: new Set() };
const changed = () => busy.listeners.forEach((f) => f());

// Runs one queueing pass (it drives the active workflow tab), refusing while another is running: ST Queue's and the
// folder queue button's passes would otherwise queue each other's workflow.
export async function exclusively(task) {
  if (busy.running) throw new Error("jobs are still being queued (ST Queue or a folder queue); wait for it or cancel it.");
  busy.running = true;
  busy.cancel = false;
  changed();
  try {
    return await task();
  } finally {
    busy.running = false;
    changed();
  }
}

// The number on a sidebar tab's icon ("" hides it). ComfyUI's sidebar tab list is reactive, so the icon updates as
// soon as the value changes.
export function setBadge(id, value) {
  const tab = app.extensionManager.getSidebarTabs?.().find((t) => t.id === id);
  if (tab) tab.iconBadge = value > 0 ? Number(value).toLocaleString() : "";
}
const SIDEBAR_IDS = { "ST Queue": "sovereign-single-queue" };
let viewTimer = null;

// Loads each job's graph (build(key) -> graph, or throws a message) into the reused workflow tab `tabName`, sets its
// image and queues; returns runBatch's result. keys name the jobs in progress and skip messages.
export async function queueInTab(tabName, keys, images, runs, build, progress) {
  return exclusively(() => queueEach(tabName, keys, images, runs, build, progress));
}

async function queueEach(tabName, keys, images, runs, build, progress) {
  const workflowStore = app.extensionManager.workflow;
  let tab = workflowStore.openWorkflows.find((w) => w.filename === tabName);
  let loader;
  const badge = SIDEBAR_IDS[tabName];
  if (badge) setBadge(badge, keys.length * images.length * runs);
  try {
    return await runBatch(keys, images, runs, {
      tab: tabName,
      load: async (key) => {
        let graph;
        try { graph = await build(key); } catch (e) { return String(e.message ?? e); }
        await app.loadGraphData(graph, true, true, tab ?? tabName);
        tab ??= workflowStore.activeWorkflow;
        // Framed like ST Live once the loads pause, not after every job of a fast batch.
        clearTimeout(viewTimer);
        viewTimer = setTimeout(() => applyView(graph), SETTLE_MS);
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
      progress: (done, total, key) => {
        if (badge) setBadge(badge, total - done);
        progress(done, total, key);
      },
    });
  } finally {
    if (badge) setBadge(badge, 0);
  }
}

// Follow finished jobs: each job that finishes is loaded into the "ST Live" tab with its saved images, compares and
// prefix values, as each ComfyUI queue change is reported. Those status events reach every browser session, unlike a
// job's start and image events, which ComfyUI sends only to the session that queued it. It only takes over the
// canvas while one of the ST tabs (ST Live, ST Queue) is showing, never a workflow being edited, and never
// while jobs are being queued.
export const LIVE = "ST Live";
// "ST Batch" (merged into ST Queue, SC11) stays one release so a scratch tab left from before is still recognised.
export const ST_TABS = new Set([LIVE, "ST Queue", "ST Batch"]);
const FOLLOW_KEY = "Sovereign.followRunningJob";
const VIEW_KEY = "Sovereign.liveView";
const VIEWS = ["focus", "fit", "saved"];
export const follow = {
  get enabled() { return localStorage.getItem(FOLLOW_KEY) !== "off"; },
  set enabled(on) { localStorage.setItem(FOLLOW_KEY, on ? "on" : "off"); },
  // "focus": the image and prefix nodes, beside the open sidebar; "fit": the whole graph; "saved": the view saved
  // in the job's workflow.
  get view() { const v = localStorage.getItem(VIEW_KEY); return VIEWS.includes(v) ? v : "focus"; },
  set view(mode) { localStorage.setItem(VIEW_KEY, VIEWS.includes(mode) ? mode : "focus"); },
};
let liveTab = null;
let following = false;
let shownId = null;
let checking = false;

// jobs.running_workflow from ComfyUI's own /queue, for a ComfyUI started before /sovereign/running_workflow existed.
async function runningFromQueue(promptId) {
  const { queue_running: running = [] } = await json("/queue");
  const item = running.find((i) => !promptId || i[1] === promptId);
  const workflow = item?.[3]?.extra_pnginfo?.workflow;
  if (!workflow || typeof workflow !== "object") throw new Error("No running job has a workflow to show.");
  return { id: item[1], workflow };
}

// Loads a job's graph into ST Live, with its finished outputs when given, in the chosen view.
async function showInLive(workflow, outputs) {
  const workflowStore = app.extensionManager.workflow;
  if (liveTab && !workflowStore.openWorkflows.includes(liveTab)) liveTab = null;
  // After a page reload, reuse the ST Live tab still open rather than opening "ST Live (2)".
  liveTab ??= workflowStore.openWorkflows.find((w) => w.filename === LIVE) ?? null;
  await app.loadGraphData(workflow, true, false, liveTab ?? LIVE);
  liveTab ??= workflowStore.activeWorkflow;
  app.nodeOutputs = outputs ?? {};
  await new Promise((resolve) => setTimeout(resolve, SETTLE_MS));
  await applyView(workflow);
}

// Node sizes settle a few frames after loading; framing sooner uses stale, tiny bounds.
const SETTLE_MS = 300;

// Frames the graph just loaded from `workflow` in the chosen view (follow.view).
async function applyView(workflow) {
  const saved = workflow?.extra?.ds;
  if (follow.view === "saved" && saved?.scale) {
    app.canvas.ds.scale = saved.scale;
    app.canvas.ds.offset = [...saved.offset];
  } else if (follow.view !== "focus" || !frameKeyNodes()) {
    await app.extensionManager.command?.execute?.("Comfy.Canvas.FitView");
  }
  app.graph.setDirtyCanvas(true, true);
}

// The nodes a finished job is checked by: its input image, saved and compared output, prefix and resolved values.
const KEY_NODE = /LoadImage|^Save|ImageCompare|FilenamePrefix|PreviewAny/;

// Frames the key nodes in the part of the canvas the open sidebar leaves visible; false when there are none.
function frameKeyNodes() {
  const nodes = (app.graph._nodes ?? []).filter((n) => KEY_NODE.test(n.type));
  if (!nodes.length) return false;
  const left = Math.min(...nodes.map((n) => n.pos[0]));
  const top = Math.min(...nodes.map((n) => n.pos[1] - (globalThis.LiteGraph?.NODE_TITLE_HEIGHT ?? 30)));
  const right = Math.max(...nodes.map((n) => n.pos[0] + n.size[0]));
  const bottom = Math.max(...nodes.map((n) => n.pos[1] + n.size[1]));
  const canvas = app.canvas.canvas.getBoundingClientRect();
  const cover = document.querySelector(".side-bar-panel") ?? document.querySelector(".side-toolbar-container");
  const visLeft = Math.max(0, (cover?.getBoundingClientRect().right ?? canvas.left) - canvas.left);
  // Below the tab bar and the floating Graph and Run toolbars.
  const visTop = 90;
  const width = canvas.width - visLeft;
  const height = canvas.height - visTop;
  if (width < 100 || height < 100) return false;
  const scale = Math.min(1, 0.98 * Math.min(width / (right - left), height / (bottom - top)));
  app.canvas.ds.scale = scale;
  // Centred across the visible width, top-aligned so the images sit under the toolbars.
  app.canvas.ds.offset = [(visLeft + width / 2) / scale - (left + right) / 2, visTop / scale - top];
  return true;
}

// Loads the running job (by prompt id, or whichever is running) into ST Live; returns a message when it cannot.
// Its images arrive only in the session that queued it; they show here once it finishes and is followed.
export async function showRunningJob(promptId) {
  if (busy.running) return "Jobs are being queued; ST Live waits until queueing finishes.";
  let found;
  try {
    found = await json(`/sovereign/running_workflow${promptId ? `?id=${encodeURIComponent(promptId)}` : ""}`)
      .catch((e) => (String(e.message ?? e).includes("restart") ? runningFromQueue(promptId) : Promise.reject(e)));
  } catch (e) {
    return String(e.message ?? e).includes("No running job") ? "No running job has a workflow to show."
      : `Cannot show it: ${e.message ?? e}`;
  }
  await showInLive(found.workflow);
  return null;
}

// The most recently finished job with the graph it was queued from, or null.
async function lastFinished() {
  const [id, item] = Object.entries(await json("/history?max_items=1"))[0] ?? [];
  const workflow = item?.prompt?.[3]?.extra_pnginfo?.workflow;
  return id && workflow && typeof workflow === "object" ? { id, workflow, outputs: item.outputs ?? {} } : null;
}

// Shows the last finished job in ST Live; returns a message when there is none.
export async function showFinishedJob() {
  if (busy.running) return "Jobs are being queued; ST Live waits until queueing finishes.";
  const found = await lastFinished();
  if (!found) return "No finished job has a workflow to show.";
  shownId = found.id;
  await showInLive(found.workflow, found.outputs);
  return null;
}

async function followFinished() {
  const active = app.extensionManager.workflow?.activeWorkflow;
  if (checking || !follow.enabled || busy.running || !isScratchTab(active?.filename, ST_TABS)) return;
  checking = true;
  try {
    const found = await lastFinished();
    if (found && found.id !== shownId && !busy.running) {
      shownId = found.id;
      await showInLive(found.workflow, found.outputs);
    }
  } finally {
    checking = false;
  }
}

export function followRunningJobs() {
  if (following) return;
  following = true;
  api.addEventListener("status", () => { followFinished().catch(() => {}); });
}

// The follow checkbox, view choice and show buttons both ST queue tabs carry.
export function followControls(element, button, report) {
  const box = element("input", { type: "checkbox", checked: follow.enabled });
  box.onchange = () => { follow.enabled = box.checked; };
  box.title = `Load each job into the "${LIVE}" tab as it finishes, with its images, while an ST tab is showing.`;
  const view = element("select", { title: `How "${LIVE}" and the ST Queue tab frame each job` }, [
    element("option", { value: "focus", textContent: "Images and prefix" }),
    element("option", { value: "fit", textContent: "Fit whole graph" }),
    element("option", { value: "saved", textContent: "Workflow's saved view" })]);
  view.value = follow.view;
  view.onchange = () => { follow.view = view.value; };
  const last = button("Show last finished");
  last.onclick = async () => { report(await showFinishedJob() ?? `Showing the last finished job in the "${LIVE}" tab.`); };
  const show = button("Show running job");
  show.onclick = async () => { report(await showRunningJob() ?? `Showing the running job in the "${LIVE}" tab.`); };
  return element("div", { style: "display:flex;gap:8px;align-items:center;margin-top:6px;flex-wrap:wrap" },
    [element("label", {}, [box, " Follow finished jobs"]), view, last, show]);
}
