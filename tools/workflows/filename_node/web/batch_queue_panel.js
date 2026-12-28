import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { findLoader } from "./folder_queue.js";
import { enginesUnder, jobCount, mergeImages, runBatch, selectWorkflows, workflowFolders } from "./batch_queue.js";

const TAB = "ST Batch";
const state = { running: false, cancel: false };

async function json(url) {
  const response = await api.fetchApi(url);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error ?? response.statusText);
  return body;
}

const listWorkflows = () => json("/userdata?dir=workflows&recurse=true&split=false&full_info=false");
const readWorkflow = (path) => json(`/userdata/${encodeURIComponent(`workflows/${path}`)}`);
const imageFolders = async () => (await json("/object_info/STFolderQueue")).STFolderQueue.input.required.queue_folder[0];
const folderImages = async (folder, cap) =>
  (await json(`/sovereign/queue_folder?folder=${encodeURIComponent(folder)}&cap=${encodeURIComponent(cap)}`)).images;

function element(tag, props = {}, children = []) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

const field = (label, input) => element("label", { style: "display:block;margin:6px 0" },
  [element("div", { textContent: label, style: "opacity:.8;font-size:12px" }), input]);

function render(root) {
  root.replaceChildren();
  const box = element("div", { style: "padding:8px;display:flex;flex-direction:column;gap:4px;font-size:13px" });
  root.append(box);
  const inputStyle = "width:100%;background:var(--comfy-input-bg);color:var(--input-text);border:1px solid var(--border-color)";
  const images = element("select", { multiple: true, size: 8, style: inputStyle });
  const cap = element("input", { type: "number", min: 1, max: 500, value: 10, style: inputStyle });
  const runs = element("input", { type: "number", min: 1, max: 64, value: 1, style: inputStyle });
  const folder = element("select", { style: inputStyle });
  const engines = element("div", { style: "display:flex;flex-wrap:wrap;gap:8px" });
  const summary = element("div", { style: "white-space:pre-wrap;margin-top:6px" });
  const preview = element("button", { textContent: "Preview", className: "p-button p-button-sm" });
  const queue = element("button", { textContent: "Queue all", className: "p-button p-button-sm" });
  const cancel = element("button", { textContent: "Cancel", className: "p-button p-button-sm", disabled: true });
  box.append(
    element("div", { textContent: "Queue every chosen workflow for every chosen image.", style: "font-weight:600" }),
    field("Input images (Ctrl+click for several)", images),
    field("At most images per character", cap),
    field("Runs per image", runs),
    field("Workflow folder (subfolders included)", folder),
    field("Engines", engines),
    element("div", { style: "display:flex;gap:6px;margin-top:6px" }, [preview, queue, cancel]),
    summary,
  );

  let paths = [];
  const chosenEngines = () => [...engines.querySelectorAll("input:checked")].map((c) => c.value);
  const showEngines = () => {
    const previous = new Set(chosenEngines());
    engines.replaceChildren(...enginesUnder(paths, folder.value).map((engine) => {
      const box = element("input", { type: "checkbox", value: engine, checked: !previous.size || previous.has(engine) });
      return element("label", {}, [box, ` ${engine}`]);
    }));
  };
  folder.onchange = showEngines;

  async function plan() {
    const chosen = [...images.selectedOptions].map((o) => o.value);
    if (!chosen.length) throw new Error("Choose at least one input image folder.");
    const workflows = selectWorkflows(paths, folder.value, chosenEngines());
    if (!workflows.length) throw new Error("No workflows in that folder for the chosen engines.");
    const n = Math.max(1, Math.floor(Number(runs.value) || 1));
    const all = mergeImages(await Promise.all(chosen.map((f) => folderImages(f, Math.floor(Number(cap.value) || 10)))));
    return { chosen, workflows, images: all, runs: n, jobs: jobCount(workflows, all, n) };
  }
  const describe = (p) => `${p.workflows.length} workflow(s) × ${p.images.length} image(s) × ${p.runs} run(s) = ${p.jobs} job(s)\n`
    + `Images from: ${p.chosen.join(", ")}\nWorkflows:\n${p.workflows.map((w) => `  ${w}`).join("\n")}`;

  preview.onclick = async () => {
    try { summary.textContent = describe(await plan()); } catch (e) { summary.textContent = String(e.message ?? e); }
  };

  queue.onclick = async () => {
    if (state.running) return;
    let p;
    try { p = await plan(); } catch (e) { summary.textContent = String(e.message ?? e); return; }
    if (!window.confirm(`Queue ${p.jobs} job(s)?\n${p.workflows.length} workflow(s) × ${p.images.length} image(s) × `
        + `${p.runs} run(s).\nThe workflows load one by one in the "${TAB}" tab; stay on it until queueing finishes.`)) return;
    state.running = true;
    state.cancel = false;
    queue.disabled = preview.disabled = true;
    cancel.disabled = false;
    const workflowStore = app.extensionManager.workflow;
    let tab = workflowStore.openWorkflows.find((w) => w.filename === TAB);
    let loader;
    try {
      const result = await runBatch(p.workflows, p.images, p.runs, {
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
        progress: (done, total, path) => { summary.textContent = `Queued ${done} of ${total}\n${path}`; },
      });
      summary.textContent = `Queued ${result.queued} of ${p.jobs} job(s).`
        + (result.stopped ? `\nStopped: ${result.stopped}` : "")
        + (result.skipped.length ? `\nSkipped:\n${result.skipped.map((s) => `  ${s}`).join("\n")}` : "");
    } catch (e) {
      summary.textContent = `Stopped: ${e.message ?? e}`;
    } finally {
      state.running = false;
      queue.disabled = preview.disabled = false;
      cancel.disabled = true;
    }
  };
  cancel.onclick = () => { state.cancel = true; };

  Promise.all([listWorkflows(), imageFolders()]).then(([workflowPaths, folders]) => {
    paths = workflowPaths;
    images.replaceChildren(...folders.map((f) => element("option", { value: f, textContent: f })));
    folder.replaceChildren(...workflowFolders(paths).map((f) => element("option", { value: f, textContent: f })));
    showEngines();
  }).catch((e) => { summary.textContent = `Could not read the workspace: ${e.message ?? e}`; });
}

app.registerExtension({
  name: "Sovereign.BatchQueue",
  setup() {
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
