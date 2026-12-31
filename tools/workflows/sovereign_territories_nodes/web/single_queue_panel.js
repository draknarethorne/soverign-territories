// The ST Queue sidebar tab (NT12 slice 4): queue one workflow, the one open now or a few picked from a folder, for
// several engines and input images. ST Batch stays the tab for whole folders. Selection logic: single_queue.js.
import { app } from "../../scripts/app.js";
import { engineOf, imagesByFolder, jobCount, mergeImages, workflowFolders } from "./batch_queue.js";
import { stampGraph } from "./stamp.js";
import { addTemplateJobs, busy, composeFrom, composeWith, confirmLarge, engineChoices, estimateText, folderImages,
  followControls, followRunningJobs, imageFolders, jobSummary, listWorkflows, outcome, queueInTab, readJob, readWorkflow,
  showChosenImages, skippedText, ST_TABS, templateSelect } from "./queue_common.js";
import { baseOf, describeJobs, enginesFor, plainCopy, queueJobs, workflowsIn } from "./single_queue.js";
import { button, element, ensureStyle, field, title } from "./st_ui.js";

const TAB = "ST Queue";
const SCRATCH = ST_TABS;
const state = { changed: null };

// The workflow open in ComfyUI: {path (null if never saved), modified, filename, workflow}, or an error message.
function openWorkflow() {
  const wf = app.extensionManager.workflow?.activeWorkflow;
  if (!wf) return "No workflow is open.";
  if (SCRATCH.has(wf.filename)) return `The "${wf.filename}" tab is where jobs are queued; open the workflow to queue.`;
  wf.changeTracker?.checkState?.();
  return { path: wf.isTemporary ? null : wf.path.replace(/^workflows\//, ""), modified: Boolean(wf.isModified),
    filename: wf.filename, workflow: wf };
}

// The open graph as it is now (unsaved edits included), copied before any job replaces what the canvas shows.
const snapshot = (open) => plainCopy(open.workflow.activeState ?? app.rootGraph.serialize());

function render(root) {
  ensureStyle();
  root.replaceChildren();
  const box = element("div", { style: "padding:8px;display:flex;flex-direction:column;gap:4px;font-size:13px" });
  root.append(box);
  const inputStyle = "width:100%;background:var(--comfy-input-bg);color:var(--input-text);border:1px solid var(--border-color)";
  const source = element("select", { style: inputStyle });
  source.append(element("option", { value: "open", textContent: "The workflow open now" }),
    element("option", { value: "folder", textContent: "Workflows picked from a folder" }));
  const openLine = element("div", { style: "white-space:pre-wrap;opacity:.9" });
  const folder = element("select", { size: 8, style: inputStyle });
  const picks = element("select", { multiple: true, size: 10, style: inputStyle });
  const images = element("select", { multiple: true, size: 8, style: inputStyle });
  const imagesChosen = element("div", { style: "opacity:.85" });
  const cap = element("input", { type: "number", min: 1, max: 500, value: 10, style: inputStyle });
  const runs = element("input", { type: "number", min: 1, max: 64, value: 1, style: inputStyle });
  const engines = element("div", { style: "display:flex;flex-wrap:wrap;gap:8px" });
  const templates = templateSelect(element, inputStyle);
  const summary = element("div", { style: "white-space:pre-wrap;margin-top:6px" });
  const preview = button("Preview");
  const queue = button("Queue", "primary");
  const cancel = button("Cancel", "danger");
  const openPart = element("div", {}, [openLine]);
  const folderPart = element("div", {}, [field("Workflow folder", folder),
    field("Workflows (Ctrl+click for several; engine copies are chosen below)", picks)]);
  box.append(
    title("Queue chosen workflows for several engines and images."),
    field("Input images (Ctrl+click for several)", images), imagesChosen,
    field("At most images per character", cap),
    field("Runs per image", runs),
    field("Workflows", source), openPart, folderPart,
    field("Engines", engines),
    field("Templates, each as its own engine (Ctrl+click for several, optional)", templates.select),
    element("div", { style: "display:flex;gap:6px;margin-top:6px" }, [preview, queue, cancel]),
    followControls(element, button, (text) => { summary.textContent = text; }),
    summary,
  );
  images.onchange = () => showChosenImages(images, imagesChosen);

  let paths = [];
  let choices = null;
  let open = null;  // the open workflow used, as openWorkflow() returned it
  const shown = new Map();  // engine -> ticked, kept while the workflow choice changes
  const isOpen = () => source.value === "open";
  const bases = () => (isOpen() ? (open?.path ? [baseOf(open.path)] : []) : [...picks.selectedOptions].map((o) => o.value));
  const chosenEngines = () => [...engines.querySelectorAll("input:checked")].map((c) => c.value);
  // The open workflow's own engine, always offered and ticked for it (a never-saved workflow counts as Qwen).
  const ownEngine = () => (isOpen() && open ? engineOf(open.path ?? "") : null);

  const showEngines = () => {
    for (const c of engines.querySelectorAll("input")) shown.set(c.value, c.checked);
    const { shown: list, ticked } = enginesFor(bases(), paths, choices, ownEngine());
    engines.replaceChildren(...list.map((engine) => {
      const c = element("input", { type: "checkbox", value: engine,
        checked: shown.has(engine) ? shown.get(engine) : ticked.includes(engine) });
      return element("label", {}, [c, ` ${engine}`]);
    }));
  };

  const showSource = () => {
    openPart.style.display = isOpen() ? "" : "none";
    folderPart.style.display = isOpen() ? "none" : "";
    showEngines();
  };
  const readOpen = () => {
    const found = openWorkflow();
    open = typeof found === "string" ? null : found;
    openLine.textContent = typeof found === "string" ? found
      : `${found.path ?? `${found.filename} (never saved: queued as it is, Qwen only)`}`
        + `${found.modified ? "\nUnsaved edits are included: other engines are composed from this graph where they can be." : ""}`;
    showEngines();
  };
  const showPicks = () => {
    picks.replaceChildren(...workflowsIn(paths, folder.value, choices).map((w) => element("option", { value: w.base,
      textContent: `${w.name}  [${w.engines.join(", ")}]${w.installed ? "" : " (no Qwen workflow)"}` })));
    showEngines();
  };
  source.onchange = showSource;
  // Follow the open tab while the panel is shown; refresh only when it changes, so ticked engines are kept.
  const openKey = () => {
    const wf = app.extensionManager.workflow?.activeWorkflow;
    return wf ? `${wf.path}|${wf.filename}|${Boolean(wf.isModified)}` : "";
  };
  let lastOpen = null;
  const followOpen = setInterval(() => {
    if (!root.isConnected) return clearInterval(followOpen);
    const key = openKey();
    if (key !== lastOpen) { lastOpen = key; readOpen(); }
  }, 1000);
  folder.onchange = showPicks;
  picks.onchange = showEngines;

  async function plan() {
    if (isOpen()) {
      readOpen();
      if (!open) throw new Error(openLine.textContent);
    }
    const chosen = bases();
    if (!isOpen() && !chosen.length) throw new Error("Pick at least one workflow.");
    const jobs = queueJobs(chosen, chosenEngines(), paths, choices, isOpen() ? { path: open.path, modified: open.modified } : null);
    const named = templates.chosen();
    let added = { jobs: [], skipped: [] };
    if (named.length && isOpen() && !open.path) {
      added.skipped.push(`${open.filename}: never saved, so it has no Qwen workflow name to compose a template from`);
    } else if (named.length) {
      added = addTemplateJobs(chosen, named, paths, choices, jobs.map((j) => j.path));
      // The open Qwen workflow with unsaved edits: the template is composed from the graph as it is now.
      if (isOpen() && open.modified && open.path === chosen[0]) {
        added.jobs = added.jobs.map((j) => ({ ...j, how: "template-open" }));
      }
    }
    jobs.push(...added.jobs);
    if (!jobs.length) {
      throw new Error(`No jobs: tick at least one engine the chosen workflows have, or pick a template.${
        skippedText(added.skipped)}`);
    }
    const folders = [...images.selectedOptions].map((o) => o.value);
    if (!folders.length) throw new Error("Choose at least one input image folder.");
    const n = Math.max(1, Math.floor(Number(runs.value) || 1));
    const all = mergeImages(await Promise.all(folders.map((f) => folderImages(f, Math.floor(Number(cap.value) || 10)))));
    const keys = jobs.map((j) => j.path ?? "(unsaved open workflow)");
    const engineByKey = new Map(jobs.map((j, i) => [keys[i], j.engine]));
    return { jobs, keys, workflows: keys, folders, images: all, runs: n, total: jobCount(keys, all, n),
      skipped: added.skipped, engineFor: (k) => engineByKey.get(k) ?? engineOf(k) };
  }
  const describe = (p, summaryData) => `${p.jobs.length} workflow job(s) × ${p.images.length} image(s) × ${p.runs} `
    + `run(s) = ${p.total} job(s)\n${estimateText(p, summaryData)}\nImages from: ${p.folders.join(", ")} `
    + `(${imagesByFolder(p.images)})\n`
    + `Workflows:\n${describeJobs(p.jobs).join("\n")}${skippedText(p.skipped)}`;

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
    let graph = null;
    try { if (isOpen()) graph = snapshot(open); } catch (e) { summary.textContent = `Could not copy the open workflow: ${e.message ?? e}`; return; }
    const openPath = open?.path;
    if (!window.confirm(`Queue ${p.total} job(s)?\n${p.jobs.length} workflow job(s) × ${p.images.length} image(s) × `
        + `${p.runs} run(s).\nImages chosen: ${p.folders.join(", ")} (${imagesByFolder(p.images)})`
        + `\nThe workflows load one by one in the "${TAB}" tab; stay on it until queueing finishes.`)) return;
    if (!await confirmLarge(p, p.total)) return;
    const byKey = new Map(p.jobs.map((j, i) => [p.keys[i], j]));
    const build = async (key) => {
      const job = byKey.get(key);
      if (job.how === "open") return stampGraph(plainCopy(graph), openPath);
      if (job.how === "from-open") return await composeFrom(plainCopy(graph), openPath, job.engine, choices);
      if (job.how === "template-open") {
        return await composeWith(plainCopy(graph), openPath, job.engine, job.info, choices?.megapixels, choices?.engines);
      }
      if (job.how === "template") {
        return await composeWith(await readWorkflow(job.source), job.source, job.engine, job.info, choices?.megapixels, choices?.engines);
      }
      return await readJob(job.path, paths, choices);
    };
    try {
      summary.textContent = outcome(await queueInTab(TAB, p.keys, p.images, p.runs, build,
        (done, total, key) => { summary.textContent = `Queued ${done} of ${total}\n${key}`; }), p.total);
    } catch (e) {
      summary.textContent = `Stopped: ${e.message ?? e}`;
    }
  };
  cancel.onclick = () => { busy.cancel = true; };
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
    readOpen();
    showSource();
  }).catch((e) => { summary.textContent = `Could not read the workspace: ${e.message ?? e}`; });
}

app.registerExtension({
  name: "Sovereign.SingleQueue",
  setup() {
    followRunningJobs();
    app.extensionManager.registerSidebarTab({
      id: "sovereign-single-queue",
      icon: "pi pi-play-circle",
      title: TAB,
      tooltip: "Sovereign queue: chosen workflows × engines × images",
      type: "custom",
      render: render,
    });
  },
});
