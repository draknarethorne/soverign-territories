import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { findLoader } from "./folder_queue.js";
import { duration, enginesUnder, estimateBatch, jobCount, mergeImages, preselectedUnder, runBatch, selectWorkflows,
  workflowFolders } from "./batch_queue.js";
import { button, element, ensureStyle, field } from "./st_ui.js";

const TAB = "ST Batch";
const EVENT = "sovereign-batch";
const state = { running: false, cancel: false, show: null };

async function json(url, options) {
  const response = await api.fetchApi(url, options);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error ?? response.statusText);
  return body;
}
const post = (url, body) => json(url, { method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body ?? {}) });

const listWorkflows = () => json("/userdata?dir=workflows&recurse=true&split=false&full_info=false");
const readWorkflow = (path) => json(`/userdata/${encodeURIComponent(`workflows/${path}`)}`);
// The workspace's engine choices written by deploy, or null (every engine offered and ticked, as before).
const engineChoices = () => json(`/userdata/${encodeURIComponent("st-engine-choices.json")}`).catch(() => null);
const imageFolders = async () => (await json("/object_info/STFolderQueue")).STFolderQueue.input.required.queue_folder[0];
const folderImages = async (folder, cap) =>
  (await json(`/sovereign/queue_folder?folder=${encodeURIComponent(folder)}&cap=${encodeURIComponent(cap)}`)).images;
// The ST Jobs summary (recent timings, what is already waiting), or null on a ComfyUI not yet restarted for it.
const jobSummary = () => json("/sovereign/jobs?recent=0&upcoming=0").catch(() => null);

// "≈ 3h 10m (qwen21 2h 40m, sensenova 30m); after the 1,200 already waiting, done ≈ 23:05"
function estimateText(p, summary) {
  if (!summary) return "Time estimate: restart ComfyUI (when its queue is empty) to enable ST Jobs timings.";
  const e = estimateBatch(p.workflows, p.images, p.runs, summary.timings.engine);
  const parts = Object.entries(e.perEngine).map(([engine, r]) =>
    `${engine} ${r.jobs} job(s) ${r.seconds ? duration(r.seconds) : "no timing yet"}`);
  const finish = new Date(summary.estimate.finish + e.seconds * 1000);
  return `Time ≈ ${duration(e.seconds)}${e.unknown ? ` + ${e.unknown} job(s) of untimed engines` : ""}\n  ${parts.join("\n  ")}\n`
    + `Already waiting: ${summary.waiting} job(s) ≈ ${duration(summary.estimate.seconds)}; `
    + `all done ≈ ${finish.toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" })}`;
}

// Shows progress in the panel when it is open, else nowhere (the final line also goes to a toast).
const show = (text) => state.show?.(text);

// Loads each workflow into the reused "ST Batch" tab, sets its image and queues; returns runBatch's result.
async function execute(p) {
  state.running = true;
  state.cancel = false;
  state.changed?.();
  const workflowStore = app.extensionManager.workflow;
  let tab = workflowStore.openWorkflows.find((w) => w.filename === TAB);
  let loader;
  try {
    return await runBatch(p.workflows, p.images, p.runs, {
      load: async (path) => {
        await app.loadGraphData(await readWorkflow(path), true, true, tab ?? TAB);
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
      cancelled: () => state.cancel,
      progress: (done, total, path) => show(`Queued ${done} of ${total}\n${path}`),
    });
  } finally {
    state.running = false;
    state.changed?.();
  }
}

const outcome = (result, jobs) => `Queued ${result.queued} of ${jobs} job(s).`
  + (result.stopped ? `\nStopped: ${result.stopped}` : "")
  + (result.skipped.length ? `\nSkipped:\n${result.skipped.map((s) => `  ${s}`).join("\n")}` : "");

// A batch sent by tools/workflows/batch_queue.py: the first browser to claim it asks here, queues it and reports back.
async function fromCommandLine({ id, jobs }) {
  if (state.running) return;
  let p;
  try { p = await post(`/sovereign/batch/${id}/claim`); } catch { return; }  // another browser took it
  let result = { queued: 0, skipped: [], stopped: "" };
  try {
    if (!window.confirm(`The command line asks to queue ${jobs} job(s):\n${p.workflows.length} workflow(s) × `
        + `${p.images.length} image(s) × ${p.runs} run(s).\nThe workflows load one by one in the "${TAB}" tab; `
        + "stay on it until queueing finishes.")) {
      result.stopped = "Declined in the browser.";
    } else {
      result = await execute(p);
    }
  } catch (e) {
    result.stopped = String(e.message ?? e);
  }
  const text = outcome(result, jobs);
  show(text);
  app.extensionManager.toast?.add({ severity: result.stopped ? "warn" : "info", summary: TAB, detail: text, life: 10000 });
  await post(`/sovereign/batch/${id}/result`, result).catch(() => {});
}

function render(root) {
  ensureStyle();
  root.replaceChildren();
  const box = element("div", { style: "padding:8px;display:flex;flex-direction:column;gap:4px;font-size:13px" });
  root.append(box);
  const inputStyle = "width:100%;background:var(--comfy-input-bg);color:var(--input-text);border:1px solid var(--border-color)";
  const images = element("select", { multiple: true, size: 8, style: inputStyle });
  const cap = element("input", { type: "number", min: 1, max: 500, value: 10, style: inputStyle });
  const runs = element("input", { type: "number", min: 1, max: 64, value: 1, style: inputStyle });
  const folder = element("select", { multiple: true, size: 10, style: inputStyle });
  const engines = element("div", { style: "display:flex;flex-wrap:wrap;gap:8px" });
  const summary = element("div", { style: "white-space:pre-wrap;margin-top:6px" });
  const preview = button("Preview");
  const queue = button("Queue all", "primary");
  const cancel = button("Cancel", "danger");
  box.append(
    element("div", { textContent: "Queue every chosen workflow for every chosen image.", style: "font-weight:600" }),
    field("Input images (Ctrl+click for several)", images),
    field("At most images per character", cap),
    field("Runs per image", runs),
    field("Workflow folders, subfolders included (Ctrl+click for several)", folder),
    field("Engines", engines),
    element("div", { style: "display:flex;gap:6px;margin-top:6px" }, [preview, queue, cancel]),
    summary,
  );

  let paths = [];
  let choices = null;
  const shown = new Map();  // engine -> ticked, kept while the folder choice changes
  const chosenFolders = () => [...folder.selectedOptions].map((o) => o.value);
  const chosenEngines = () => [...engines.querySelectorAll("input:checked")].map((c) => c.value);
  const showEngines = () => {
    for (const c of engines.querySelectorAll("input")) shown.set(c.value, c.checked);
    const preselected = new Set(preselectedUnder(paths, chosenFolders(), choices));
    engines.replaceChildren(...enginesUnder(paths, chosenFolders(), choices).map((engine) => {
      const box = element("input", { type: "checkbox", value: engine,
        checked: shown.has(engine) ? shown.get(engine) : preselected.has(engine) });
      return element("label", {}, [box, ` ${engine}`]);
    }));
  };
  folder.onchange = showEngines;

  async function plan() {
    const chosen = [...images.selectedOptions].map((o) => o.value);
    if (!chosen.length) throw new Error("Choose at least one input image folder.");
    const folders = chosenFolders();
    if (!folders.length) throw new Error("Choose at least one workflow folder.");
    const workflows = selectWorkflows(paths, folders, chosenEngines(), choices);
    if (!workflows.length) throw new Error("No workflows in those folders for the chosen engines.");
    const n = Math.max(1, Math.floor(Number(runs.value) || 1));
    const all = mergeImages(await Promise.all(chosen.map((f) => folderImages(f, Math.floor(Number(cap.value) || 10)))));
    return { chosen, folders, workflows, images: all, runs: n, jobs: jobCount(workflows, all, n) };
  }
  const describe = (p, jobs) => `${p.workflows.length} workflow(s) × ${p.images.length} image(s) × ${p.runs} run(s) = ${p.jobs} job(s)\n`
    + `${estimateText(p, jobs)}\nImages from: ${p.chosen.join(", ")}\nWorkflow folders: ${p.folders.join(", ")}\n`
    + `Workflows:\n${p.workflows.map((w) => `  ${w}`).join("\n")}`;

  preview.onclick = async () => {
    try {
      const [p, jobs] = await Promise.all([plan(), jobSummary()]);
      summary.textContent = describe(p, jobs);
    } catch (e) { summary.textContent = String(e.message ?? e); }
  };

  queue.onclick = async () => {
    if (state.running) return;
    let p;
    try { p = await plan(); } catch (e) { summary.textContent = String(e.message ?? e); return; }
    if (!window.confirm(`Queue ${p.jobs} job(s)?\n${p.workflows.length} workflow(s) × ${p.images.length} image(s) × `
        + `${p.runs} run(s).\nThe workflows load one by one in the "${TAB}" tab; stay on it until queueing finishes.`)) return;
    try {
      summary.textContent = outcome(await execute(p), p.jobs);
    } catch (e) {
      summary.textContent = `Stopped: ${e.message ?? e}`;
    }
  };
  cancel.onclick = () => { state.cancel = true; };
  state.show = (text) => { summary.textContent = text; };
  state.changed = () => {
    queue.disabled = preview.disabled = state.running;
    cancel.disabled = !state.running;
  };
  state.changed();

  Promise.all([listWorkflows(), imageFolders(), engineChoices()]).then(([workflowPaths, folders, engineChoice]) => {
    paths = workflowPaths;
    choices = engineChoice;
    engines.title = choices ? "Offered and pre-ticked per stage by workspaces.json engineChoices (published by deploy)."
      : "No engine choices published yet (deploy writes them); every engine is offered.";
    images.replaceChildren(...folders.map((f) => element("option", { value: f, textContent: f })));
    folder.replaceChildren(...workflowFolders(paths).map((f) => element("option", { value: f, textContent: f })));
    showEngines();
  }).catch((e) => { summary.textContent = `Could not read the workspace: ${e.message ?? e}`; });
}

app.registerExtension({
  name: "Sovereign.BatchQueue",
  setup() {
    api.addEventListener(EVENT, ({ detail }) => { fromCommandLine(detail); });
    app.extensionManager.registerSidebarTab({
      id: "sovereign-batch-queue",
      icon: "pi pi-list-check",
      title: TAB,
      tooltip: "Sovereign batch queue: many workflows × many images",
      type: "custom",
      render: render,
    });
  },
});
