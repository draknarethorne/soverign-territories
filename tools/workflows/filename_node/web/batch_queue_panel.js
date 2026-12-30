import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { composedFrom, engineOf, enginesUnder, imagesByFolder, jobCount, mergeImages, preselectedUnder, qwenUnder, selectWorkflows,
  workflowFolders } from "./batch_queue.js";
import { addTemplateJobs, busy, composeWith, confirmLarge, engineChoices, estimateText, folderImages, followControls,
  followRunningJobs, imageFolders, jobSummary, listWorkflows, outcome, post, queueInTab, readJob, readWorkflow,
  showChosenImages, skippedText, templateSelect } from "./queue_common.js";
import { button, element, ensureStyle, field, title } from "./st_ui.js";

const TAB = "ST Batch";
const EVENT = "sovereign-batch";
const state = { show: null, changed: null };

// Shows progress in the panel when it is open, else nowhere (the final line also goes to a toast).
const show = (text) => state.show?.(text);

// Loads each workflow into the reused "ST Batch" tab, sets its image and queues; returns runBatch's result.
// A workflow the workspace has no pre-generated copy of is composed from its Qwen workflow and the engine's template;
// one from the template list (byPath) from its Qwen workflow and the picked template.
async function execute(p, byPath = new Map()) {
  const [paths, choices] = await Promise.all([listWorkflows(), engineChoices()]);
  const build = async (path) => {
    const t = byPath.get(path);
    if (!t) return await readJob(path, paths, choices);
    return await composeWith(await readWorkflow(t.source), t.source, t.engine, t.info, choices?.megapixels, choices?.engines);
  };
  return await queueInTab(TAB, p.workflows, p.images, p.runs, build,
    (done, total, path) => show(`Queued ${done} of ${total}\n${path}`));
}

// A batch sent by tools/workflows/batch_queue.py: the first browser to claim it asks here (unless sent with --yes),
// queues it and reports back. A large batch still asks.
async function fromCommandLine({ id, jobs }) {
  if (busy.running) return;
  let p;
  try { p = await post(`/sovereign/batch/${id}/claim`); } catch { return; }  // another browser took it
  let result = { queued: 0, skipped: [], stopped: "" };
  try {
    if (!p.approved && !window.confirm(`The command line asks to queue ${jobs} job(s):\n${p.workflows.length} workflow(s) × `
        + `${p.images.length} image(s) × ${p.runs} run(s).\nThe workflows load one by one in the "${TAB}" tab; `
        + "stay on it until queueing finishes.")) {
      result.stopped = "Declined in the browser.";
    } else if (!await confirmLarge(p, jobs)) {
      result.stopped = "Large batch declined in the browser.";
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
  const imagesChosen = element("div", { style: "opacity:.85" });
  const cap = element("input", { type: "number", min: 1, max: 500, value: 10, style: inputStyle });
  const runs = element("input", { type: "number", min: 1, max: 64, value: 1, style: inputStyle });
  const folder = element("select", { multiple: true, size: 10, style: inputStyle });
  const engines = element("div", { style: "display:flex;flex-wrap:wrap;gap:8px" });
  const templates = templateSelect(element, inputStyle);
  const summary = element("div", { style: "white-space:pre-wrap;margin-top:6px" });
  const preview = button("Preview");
  const queue = button("Queue all", "primary");
  const cancel = button("Cancel", "danger");
  box.append(
    title("Queue every chosen workflow for every chosen image."),
    field("Input images (Ctrl+click for several)", images), imagesChosen,
    field("At most images per character", cap),
    field("Runs per image", runs),
    field("Workflow folders, subfolders included (Ctrl+click for several)", folder),
    field("Engines", engines),
    field("Templates, each as its own engine (Ctrl+click for several, optional)", templates.select),
    element("div", { style: "display:flex;gap:6px;margin-top:6px" }, [preview, queue, cancel]),
    followControls(element, button, (text) => { summary.textContent = text; }),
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
  images.onchange = () => showChosenImages(images, imagesChosen);

  async function plan() {
    const chosen = [...images.selectedOptions].map((o) => o.value);
    if (!chosen.length) throw new Error("Choose at least one input image folder.");
    const folders = chosenFolders();
    if (!folders.length) throw new Error("Choose at least one workflow folder.");
    const engineJobs = selectWorkflows(paths, folders, chosenEngines(), choices);
    const added = addTemplateJobs(qwenUnder(paths, folders), templates.chosen(), paths, choices, engineJobs);
    const byPath = new Map(added.jobs.map((j) => [j.path, j]));
    const workflows = [...engineJobs, ...added.jobs.map((j) => j.path)];
    if (!workflows.length) throw new Error(`No workflows in those folders for the chosen engines or templates.${
      skippedText(added.skipped)}`);
    const n = Math.max(1, Math.floor(Number(runs.value) || 1));
    const all = mergeImages(await Promise.all(chosen.map((f) => folderImages(f, Math.floor(Number(cap.value) || 10)))));
    return { chosen, folders, workflows, byPath, skipped: added.skipped, images: all, runs: n,
      jobs: jobCount(workflows, all, n), engineFor: (w) => byPath.get(w)?.engine ?? engineOf(w) };
  }
  const describe = (p, jobs) => `${p.workflows.length} workflow(s) × ${p.images.length} image(s) × ${p.runs} run(s) = ${p.jobs} job(s)\n`
    + `${estimateText(p, jobs)}\nImages from: ${p.chosen.join(", ")} (${imagesByFolder(p.images)})\nWorkflow folders: ${p.folders.join(", ")}\n`
    + `Workflows (* composed at queue time from the Qwen workflow; + with a picked template):\n`
    + `${p.workflows.map((w) => `  ${p.byPath.has(w) ? `+ [${p.byPath.get(w).info.template}] `
      : composedFrom(w, paths, choices) ? "* " : ""}${w}`).join("\n")}${skippedText(p.skipped)}`;

  preview.onclick = async () => {
    try {
      const [p, jobs] = await Promise.all([plan(), jobSummary()]);
      summary.textContent = describe(p, jobs);
    } catch (e) { summary.textContent = String(e.message ?? e); }
  };

  queue.onclick = async () => {
    if (busy.running) return;
    let p;
    try { p = await plan(); } catch (e) { summary.textContent = String(e.message ?? e); return; }
    if (!window.confirm(`Queue ${p.jobs} job(s)?\n${p.workflows.length} workflow(s) × ${p.images.length} image(s) × `
        + `${p.runs} run(s).\nImages chosen: ${p.chosen.join(", ")} (${imagesByFolder(p.images)})`
        + `\nThe workflows load one by one in the "${TAB}" tab; stay on it until queueing finishes.`)) return;
    if (!await confirmLarge(p, p.jobs)) return;
    try {
      summary.textContent = outcome(await execute(p, p.byPath), p.jobs);
    } catch (e) {
      summary.textContent = `Stopped: ${e.message ?? e}`;
    }
  };
  cancel.onclick = () => { busy.cancel = true; };
  state.show = (text) => { summary.textContent = text; };
  busy.listeners.delete(state.changed);
  state.changed = () => {
    queue.disabled = preview.disabled = busy.running;
    cancel.disabled = !busy.running;
  };
  busy.listeners.add(state.changed);
  state.changed();

  Promise.all([listWorkflows(), imageFolders(), engineChoices()]).then(([workflowPaths, folders, engineChoice]) => {
    paths = workflowPaths;
    choices = engineChoice;
    engines.title = choices ? "Offered and pre-ticked per stage by workspaces.json engineChoices (published by deploy)."
      : "No engine choices published yet (deploy writes them); every engine is offered.";
    images.replaceChildren(...folders.map((f) => element("option", { value: f, textContent: f })));
    showChosenImages(images, imagesChosen);
    folder.replaceChildren(...workflowFolders(paths).map((f) => element("option", { value: f, textContent: f })));
    templates.fill(paths);
    showEngines();
  }).catch((e) => { summary.textContent = `Could not read the workspace: ${e.message ?? e}`; });
}

app.registerExtension({
  name: "Sovereign.BatchQueue",
  setup() {
    api.addEventListener(EVENT, ({ detail }) => { fromCommandLine(detail); });
    followRunningJobs();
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
