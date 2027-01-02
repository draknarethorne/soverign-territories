// The ST Queue sidebar tab (NT12 slice 4, SC11): queue the workflow open now, workflows chosen across folders, or
// every workflow under chosen folders (formerly the ST Batch tab), for several engines and input images. It also
// takes batches sent by the command line (bin\batch-queue.cmd). Selection logic: single_queue.js and batch_queue.js.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { engineIn, imagesByFolder, jobCount, mergeImages, workflowFolders } from "./batch_queue.js";
import { stampGraph } from "./stamp.js";
import { applyVariant, asksForChoices, expandJobs } from "./adaptation_jobs.js";
import { adaptationsControls } from "./adaptations_panel.js";
import { busy, composeFrom, composeWith, confirmLarge, engineChoices, estimateText, folderImages, followControls,
  followRunningJobs, imageFolders, jobSummary, listWorkflows, outcome, post, queueInTab, readJob, readWorkflow,
  showChosenImages, skippedText, slotChoices, ST_TABS, templateSelect } from "./queue_common.js";
import { baseOf, choose, describeJobs, folderJobs, planJobs, plainCopy, SOURCES, sourceEngines, sourceOf,
  workflowsIn } from "./single_queue.js";
import { isScratchTab } from "./stamp.js";
import { button, element, ensureStyle, field, title } from "./st_ui.js";

const TAB = "ST Queue";
const EVENT = "sovereign-batch";
const SOURCE_KEY = "Sovereign.queueSource";
const state = { changed: null, show: null };
// What the user chose, kept while the sidebar shows another tab (render() rebuilds the panel each time it opens).
const memory = { chosen: [], browse: "", folders: [], images: [], cap: 10, runs: 1, templates: [], ticks: new Map(),
  summary: "", adaptations: { on: false, options: {} } };
const show = (text) => {
  memory.summary = text;
  state.show?.(text);
};

// The workflow open in ComfyUI: {path (null if never saved), modified, filename, workflow}, or an error message.
function openWorkflow() {
  const wf = app.extensionManager.workflow?.activeWorkflow;
  if (!wf) return "No workflow is open.";
  if (isScratchTab(wf.filename, ST_TABS)) return `The "${wf.filename}" tab is where jobs are queued; open the workflow to queue.`;
  wf.changeTracker?.checkState?.();
  return { path: wf.isTemporary ? null : wf.path.replace(/^workflows\//, ""), modified: Boolean(wf.isModified),
    filename: wf.filename, workflow: wf };
}

// The open graph as it is now (unsaved edits included), copied before any job replaces what the canvas shows.
const snapshot = (open) => plainCopy(open.workflow.activeState ?? app.rootGraph.serialize());

// One job's graph. graph/openPath: the open workflow's snapshot and path, for jobs built from it.
async function buildJob(job, paths, choices, graph = null, openPath = null) {
  if (job.how === "open") return stampGraph(plainCopy(graph), openPath);
  if (job.how === "from-open") return await composeFrom(plainCopy(graph), openPath, job.engine, choices);
  if (job.how === "template-open") {
    return await composeWith(plainCopy(graph), openPath, job.engine, job.info, choices?.megapixels, choices?.engines);
  }
  if (job.how === "template") {
    return await composeWith(await readWorkflow(job.source), job.source, job.engine, job.info, choices?.megapixels,
      choices?.engines);
  }
  return await readJob(job.path, paths, choices);
}

// The queue entries for jobs queued as saved (no Adaptations choices): one per job, keyed by its path.
const entriesOf = (jobs) => jobs.map((job) => ({ key: job.path ?? "(unsaved open workflow)", job, values: null }));

// Queues the entries ({key, job, values}) one by one in the reused "ST Queue" tab; returns runBatch's result. A job
// built while planning (graphs, for Adaptations choices) is copied per entry with its choices set; others are built here.
function execute(entries, images, runs, build, graphs = new Map(), catalogue = null) {
  const byKey = new Map(entries.map((e) => [e.key, e]));
  return queueInTab(TAB, entries.map((e) => e.key), images, runs, async (key) => {
    const { job, values } = byKey.get(key);
    const graph = graphs.get(job);
    return graph ? applyVariant(plainCopy(graph), values, catalogue) : await build(job);
  }, (done, total, key) => show(`Queued ${done} of ${total}\n${key}`));
}

// A batch sent by tools/workflows/batch_queue.py: the first browser to claim it asks here (unless sent with --yes),
// queues it as a folders selection and reports back. A large batch still asks. The panel need not be open.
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
      const [paths, choices] = await Promise.all([listWorkflows(), engineChoices()]);
      result = await execute(entriesOf(folderJobs(p.workflows, paths, choices)), p.images, p.runs,
        (job) => buildJob(job, paths, choices));
    }
  } catch (e) {
    result.stopped = String(e.message ?? e);
  }
  const text = outcome(result, jobs);
  show(text);
  app.extensionManager.toast?.add({ severity: result.stopped ? "warn" : "info", summary: TAB, detail: text, life: 10000 });
  await post(`/sovereign/batch/${id}/result`, result).catch(() => {});
}

const selected = (select) => [...select.selectedOptions].map((o) => o.value);
const reselect = (select, values) => {
  const want = new Set(values);
  for (const o of select.options) o.selected = want.has(o.value);
};

function render(root) {
  ensureStyle();
  root.replaceChildren();
  const box = element("div", { style: "padding:8px;display:flex;flex-direction:column;gap:4px;font-size:13px" });
  root.append(box);
  const inputStyle = "width:100%;background:var(--comfy-input-bg);color:var(--input-text);border:1px solid var(--border-color)";
  const source = element("select", { style: inputStyle });
  source.append(...SOURCES.map((s) => element("option", { value: s.id, textContent: s.label })));
  source.value = sourceOf(localStorage.getItem(SOURCE_KEY));
  const openLine = element("div", { style: "white-space:pre-wrap;opacity:.9" });
  const browse = element("select", { size: 8, style: inputStyle });
  const picks = element("select", { multiple: true, size: 10, style: inputStyle });
  const chosenLine = element("div", { style: "white-space:pre-wrap;opacity:.85" });
  const clear = button("Clear chosen");
  const folders = element("select", { multiple: true, size: 10, style: inputStyle });
  const images = element("select", { multiple: true, size: 8, style: inputStyle });
  const imagesChosen = element("div", { style: "opacity:.85" });
  const cap = element("input", { type: "number", min: 1, max: 500, value: memory.cap, style: inputStyle });
  const runs = element("input", { type: "number", min: 1, max: 64, value: memory.runs, style: inputStyle });
  const engines = element("div", { style: "display:flex;flex-wrap:wrap;gap:8px" });
  const templates = templateSelect(element, inputStyle);
  const adaptations = adaptationsControls(memory.adaptations);
  const summary = element("div", { style: "white-space:pre-wrap;margin-top:6px" });
  const preview = button("Preview");
  const queue = button("Queue", "primary");
  const cancel = button("Cancel", "danger");
  const parts = {
    open: element("div", {}, [openLine]),
    chosen: element("div", {}, [field("Browse a folder", browse),
      field("Its workflows (Ctrl+click for several; picks in other folders stay chosen; engine copies are chosen below)",
        picks), element("div", { style: "display:flex;gap:6px;align-items:center" }, [chosenLine, clear])]),
    folders: element("div", {}, [field("Workflow folders, subfolders included (Ctrl+click for several)", folders)]),
  };
  box.append(
    title("Queue workflows for several engines and images."),
    field("Input images (Ctrl+click for several)", images), imagesChosen,
    field("At most images per character", cap),
    field("Runs per image", runs),
    field("Workflows from", source), parts.open, parts.chosen, parts.folders,
    field("Engines", engines),
    field("Templates, each as its own engine (Ctrl+click for several, optional)", templates.select),
    adaptations.root,
    element("div", { style: "display:flex;gap:6px;margin-top:6px" }, [preview, queue, cancel]),
    followControls(element, button, (text) => { summary.textContent = text; }),
    summary,
  );
  summary.textContent = memory.summary;
  state.show = (text) => { summary.textContent = text; };

  let paths = [];
  let choices = null;
  let catalogue = null;  // the published ST Adaptations choices, or null
  let open = null;  // the open workflow used, as openWorkflow() returned it
  const now = () => source.value;
  const bases = () => (now() === "open" ? (open?.path ? [baseOf(open.path, choices)] : []) : now() === "chosen" ? memory.chosen : []);
  const chosenEngines = () => [...engines.querySelectorAll("input:checked")].map((c) => c.value);
  // The open workflow's own engine, always offered and ticked for it (a never-saved workflow counts as Qwen).
  const ownEngine = () => (now() === "open" && open ? engineIn(open.path ?? "", choices) : null);

  const showEngines = () => {
    for (const c of engines.querySelectorAll("input")) memory.ticks.set(c.value, c.checked);
    const { shown: list, ticked } = sourceEngines(now(), { bases: bases(), folders: memory.folders, paths, choices,
      own: ownEngine() });
    engines.replaceChildren(...list.map((engine) => {
      const c = element("input", { type: "checkbox", value: engine,
        checked: memory.ticks.has(engine) ? memory.ticks.get(engine) : ticked.includes(engine) });
      c.onchange = () => memory.ticks.set(engine, c.checked);
      return element("label", {}, [c, ` ${engine}`]);
    }));
  };
  const showChosen = () => {
    const n = memory.chosen.length;
    chosenLine.textContent = `Chosen: ${n} workflow(s)${n ? `\n  ${memory.chosen.slice(0, 8)
      .map((b) => b.split("/").at(-1).replace(/\.json$/, "")).join("\n  ")}${n > 8 ? `\n  ... and ${n - 8} more` : ""}` : ""}`;
    clear.disabled = !n;
  };
  const showSource = () => {
    for (const [id, part] of Object.entries(parts)) part.style.display = id === now() ? "" : "none";
    queue.textContent = now() === "folders" ? "Queue all" : "Queue";
    showEngines();
  };
  const readOpen = () => {
    const found = openWorkflow();
    open = typeof found === "string" ? null : found;
    openLine.textContent = typeof found === "string" ? found
      : `${found.path ?? `${found.filename} (never saved: queued as it is, Qwen only)`}`
        + `${found.modified ? "\nUnsaved edits are included: other engines are composed from this graph where they can be." : ""}`;
    if (now() === "open") showEngines();
  };
  const showPicks = () => {
    picks.replaceChildren(...workflowsIn(paths, browse.value, choices).map((w) => element("option", { value: w.base,
      textContent: `${w.name}  [${w.engines.join(", ")}]${w.installed ? "" : " (no Qwen workflow)"}` })));
    reselect(picks, memory.chosen);
  };
  source.onchange = () => {
    localStorage.setItem(SOURCE_KEY, now());
    showSource();
  };
  browse.onchange = () => {
    memory.browse = browse.value;
    showPicks();
  };
  picks.onchange = () => {
    memory.chosen = choose(memory.chosen, [...picks.options].map((o) => o.value), selected(picks));
    showChosen();
    showEngines();
  };
  clear.onclick = () => {
    memory.chosen = [];
    reselect(picks, []);
    showChosen();
    showEngines();
  };
  folders.onchange = () => {
    memory.folders = selected(folders);
    showEngines();
  };
  images.onchange = () => {
    memory.images = selected(images);
    showChosenImages(images, imagesChosen);
  };
  cap.onchange = () => { memory.cap = cap.value; };
  runs.onchange = () => { memory.runs = runs.value; };
  templates.select.onchange = () => { memory.templates = templates.chosen(); };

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

  async function plan() {
    if (now() === "open") {
      readOpen();
      if (!open) throw new Error(openLine.textContent);
    }
    let planned;
    try {
      planned = planJobs(now(), { bases: bases(), folders: memory.folders, engines: chosenEngines(),
        templates: templates.chosen(), paths, choices, open: open && { path: open.path, modified: open.modified } });
    } catch (e) {
      throw new Error(`${e.message}${skippedText(e.skipped ?? [])}`);
    }
    const imageFolders_ = selected(images);
    if (!imageFolders_.length) throw new Error("Choose at least one input image folder.");
    const n = Math.max(1, Math.floor(Number(runs.value) || 1));
    const all = mergeImages(await Promise.all(imageFolders_.map((f) => folderImages(f, Math.floor(Number(cap.value) || 10)))));
    // Adaptations choices: each job's graph is built now (its set and ST Adaptations decide its choices) and kept for
    // queueing; a job that cannot be built is queued as planned, where its build reports why.
    let entries = entriesOf(planned.jobs);
    let unchanged = [];
    const graphs = new Map();
    const adapted = asksForChoices(memory.adaptations);
    if (adapted) {
      const graph = now() === "open" ? snapshot(open) : null;
      const built = await Promise.all(planned.jobs.map((j) => buildJob(j, paths, choices, graph, open?.path).catch(() => null)));
      planned.jobs.forEach((j, i) => built[i] && graphs.set(j, built[i]));
      ({ entries, unchanged } = expandJobs(planned.jobs, entries.map((e) => e.key), built, memory.adaptations, catalogue));
      if (!entries.length) {
        throw new Error("None of these workflows has ST Adaptations, so none can take the chosen options. Switch off "
          + "\"Only workflows with ST Adaptations\" to queue them as saved.");
      }
    }
    const keys = entries.map((e) => e.key);
    const engineByKey = new Map(entries.map((e) => [e.key, e.job.engine]));
    return { ...planned, entries, graphs, adapted, unchanged, keys, workflows: keys, imageFolders: imageFolders_,
      images: all, runs: n, total: jobCount(keys, all, n), engineFor: (k) => engineByKey.get(k) ?? engineIn(k, choices) };
  }
  const adaptationsText = (p) => (!p.adapted ? "" : `\nAdaptations: ${p.keys.length} job(s) from ${p.jobs.length} `
    + `workflow job(s); ${p.jobs.length - p.unchanged.length} of ${p.jobs.length} have ST Adaptations.`
    + (p.unchanged.length ? `\n${memory.adaptations.only ? "Left out" : "Run as saved"} (no ST Adaptations, `
      + `${p.unchanged.length}):\n  ${p.unchanged.slice(0, 10)
      .join("\n  ")}${p.unchanged.length > 10 ? `\n  ... and ${p.unchanged.length - 10} more` : ""}` : ""));
  const describe = (p, summaryData) => `${p.keys.length} workflow job(s) × ${p.images.length} image(s) × ${p.runs} `
    + `run(s) = ${p.total} job(s)\n${estimateText(p, summaryData)}\nImages from: ${p.imageFolders.join(", ")} `
    + `(${imagesByFolder(p.images)})\n`
    + `${now() === "folders" ? `Workflow folders: ${memory.folders.join(", ")}\n` : ""}`
    + `Workflows:\n${describeJobs(p.jobs).join("\n")}${adaptationsText(p)}${skippedText(p.skipped)}`;

  preview.onclick = async () => {
    try {
      const [p, jobs] = await Promise.all([plan(), jobSummary()]);
      show(describe(p, jobs));
    } catch (e) { show(String(e.message ?? e)); }
  };

  queue.onclick = async () => {
    if (busy.running) return;
    let p;
    try { p = await plan(); } catch (e) { show(String(e.message ?? e)); return; }
    let graph = null;
    try { if (now() === "open") graph = snapshot(open); } catch (e) { show(`Could not copy the open workflow: ${e.message ?? e}`); return; }
    const openPath = open?.path;
    if (!window.confirm(`Queue ${p.total} job(s)?\n${p.keys.length} workflow job(s) × ${p.images.length} image(s) × `
        + `${p.runs} run(s).\nImages chosen: ${p.imageFolders.join(", ")} (${imagesByFolder(p.images)})`
        + `\nThe workflows load one by one in the "${TAB}" tab; stay on it until queueing finishes.`)) return;
    if (!await confirmLarge(p, p.total)) return;
    try {
      show(outcome(await execute(p.entries, p.images, p.runs, (job) => buildJob(job, paths, choices, graph, openPath),
        p.graphs, catalogue), p.total));
    } catch (e) {
      show(`Stopped: ${e.message ?? e}`);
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
  showChosen();

  Promise.all([listWorkflows(), imageFolders(), engineChoices(), slotChoices()]).then(([workflowPaths, imageList,
    engineChoice, published]) => {
    paths = workflowPaths;
    choices = engineChoice;
    catalogue = published;
    adaptations.load(published);
    engines.title = choices ? "Offered and pre-ticked per stage by workspaces.json engineChoices (published by deploy)."
      : "No engine choices published yet (deploy writes them); every engine is offered.";
    images.replaceChildren(...imageList.map((f) => element("option", { value: f, textContent: f })));
    reselect(images, memory.images);
    showChosenImages(images, imagesChosen);
    const all = workflowFolders(paths, choices);
    const options = () => all.map((f) => element("option", { value: f, textContent: f }));
    browse.replaceChildren(...options());
    folders.replaceChildren(...options());
    if (memory.browse) browse.value = memory.browse;
    reselect(folders, memory.folders);
    memory.folders = selected(folders);
    memory.chosen = memory.chosen.filter((b) => paths.includes(b) || workflowsIn(paths, b.split("/").slice(0, -1).join("/"),
      choices).some((w) => w.base === b));
    templates.fill(paths);
    reselect(templates.select, memory.templates);
    showPicks();
    showChosen();
    readOpen();
    showSource();
  }).catch((e) => { show(`Could not read the workspace: ${e.message ?? e}`); });
}

app.registerExtension({
  name: "Sovereign.SingleQueue",
  setup() {
    api.addEventListener(EVENT, ({ detail }) => { fromCommandLine(detail); });
    followRunningJobs();
    app.extensionManager.registerSidebarTab({
      id: "sovereign-single-queue",
      icon: "pi pi-play-circle",
      title: TAB,
      tooltip: "Sovereign queue: the open workflow, chosen workflows or whole folders × engines × images",
      type: "custom",
      render: render,
    });
  },
});
