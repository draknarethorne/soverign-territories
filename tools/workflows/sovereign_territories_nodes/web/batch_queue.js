// The ST Queue panel's Folders option logic (formerly the ST Batch tab): choose workflows and input images, then queue every pair in one pass.
// Pure (no ComfyUI imports) so it can be tested with plain Node.
import { enginePath, qwenPath } from "./compose.js";
import ENGINES from "./engines.js";

export const ORIGINAL = ENGINES.standard;
// Engine folders the generator writes (workflows/workspaces.json engines); the standard engine and MiniMax add none.
export const ENGINE_FOLDERS = Object.values(ENGINES.engines).map((e) => e.folder).filter(Boolean);
const HIDDEN = /^(_templates|_archive|zz_|\.)/i;

const parent = (path) => path.split("/").slice(0, -1);
const visible = (path) => path.endsWith(".json") && !path.split("/").some((part) => HIDDEN.test(part));

const ENGINE_KEYS = Object.keys(ENGINES.engines);
const STAGE_FOLDER = /^\d+[a-z]?_(.+)$/;

// A workflow's template version: its extra.st_version stamp as the server lists it (choices.versions, by path; see
// workflowVersions in queue_common.js), else the baseline. Short V3 names carry no version or engine word.
export const versionIn = (path, choices) => choices?.versions?.[path] ?? ENGINES.baseline;

// The engine folder a workflow sits in, or null: a generated engine folder (firered), or, for a later version, any
// engine's own folder (a V3 qwen/ copy beside the Qwen21 main file).
function engineFolder(path, version) {
  const folder = parent(path).at(-1)?.toLowerCase();
  if (ENGINE_FOLDERS.includes(folder)) return folder;
  return version !== ENGINES.baseline && ENGINE_KEYS.includes(folder) ? folder : null;
}

// The engine of a workflow path: its engine folder, else its version's standard engine (Qwen for V2, Qwen21 for V3).
export function engineOf(path, version = ENGINES.baseline) {
  return engineFolder(path, version) ?? ENGINES.standardByVersion[version] ?? ORIGINAL;
}
export const engineIn = (path, choices) => engineOf(path, versionIn(path, choices));
export const inEngineFolder = (path, choices) => engineFolder(path, versionIn(path, choices)) !== null;
// The engine a workflow runs when no engine is named: its version's standard.
export const standardIn = (path, choices) => ENGINES.standardByVersion[versionIn(path, choices)] ?? ORIGINAL;

// Every folder that holds workflows, directly or below, as "Female", "Female/0_Edit", ... Engine folders are left
// out: the engine checkboxes choose them.
export function workflowFolders(paths, choices = null) {
  const folders = new Set();
  for (const path of paths.filter(visible)) {
    const parts = parent(path);
    if (inEngineFolder(path, choices)) parts.pop();
    for (let i = 1; i <= parts.length; i += 1) folders.add(parts.slice(0, i).join("/"));
  }
  return [...folders].sort();
}

// The workflow paths to choose from: the installed ones, plus where an engine the workspace can compose
// (choices.compose, NT12 slice 3) would have its copy of a Qwen workflow that it has no pre-generated copy of.
export function candidates(paths, choices = null) {
  const real = paths.filter(visible);
  const have = new Set(real);
  const out = [...real];
  for (const [engine, rule] of Object.entries(choices?.compose ?? {})) {
    for (const path of real) {
      if (engineIn(path, choices) !== ORIGINAL) continue;
      const copy = enginePath(path, engine, rule.label);
      if (copy && !have.has(copy)) {
        have.add(copy);
        out.push(copy);
      }
    }
  }
  return out;
}

// For a candidate with no installed workflow: {engine, source} to compose it from; null for an installed workflow.
export function composedFrom(path, paths, choices = null) {
  if (paths.includes(path)) return null;
  const engine = engineOf(path);
  const rule = choices?.compose?.[engine];
  const source = rule ? qwenPath(path, engine, rule.label) : null;
  return source && paths.includes(source) ? { engine, source } : null;
}

const under = (paths, folders, choices) => {
  const prefixes = [folders].flat().map((f) => `${f}/`);
  return candidates(paths, choices).filter((p) => prefixes.some((x) => p.startsWith(x)) && offered(p, choices));
};

// The workflows under the chosen folder(s) (subfolders included) whose engine is chosen and, with the workspace's
// engine choices, offered for the workflow's stage; once each, in path order. Composed ones included.
// Folders may overlap ("Female/0_Edit" and "Female/0_Edit/background"); a workflow under both is listed once.
export function selectWorkflows(paths, folders, engines, choices = null) {
  return [...new Set(under(paths, folders, choices).filter((p) => engines.includes(engineIn(p, choices))))].sort();
}

// The installed Qwen workflows under the folder(s), whatever their stage offers: what a template from the template list
// is composed from. V3 workflows (Qwen21 by default) are not among them.
export function qwenUnder(paths, folders, choices = null) {
  const prefixes = [folders].flat().map((f) => `${f}/`);
  return paths.filter((p) => visible(p) && engineIn(p, choices) === ORIGINAL
    && versionIn(p, choices) === ENGINES.baseline && prefixes.some((x) => p.startsWith(x))).sort();
}

// The engines present or composable (and offered) under the folder(s), the original Qwen first.
export function enginesUnder(paths, folders, choices = null) {
  const found = new Set(under(paths, folders, choices).map((p) => engineIn(p, choices)));
  return [ORIGINAL, ...ENGINE_FOLDERS].filter((e) => found.has(e));
}

// The engines ticked to start with: those pre-selected for the stage of at least one workflow under the folder(s);
// when none of them has workflows there, each workflow's standard engine (Qwen, always pre-generated, or Qwen21 for
// V3) where it has one.
export function preselectedUnder(paths, folders, choices = null) {
  const under_ = under(paths, folders, choices);
  const engine = (p) => engineIn(p, choices);
  const found = new Set(under_.filter((p) => !choices || choicesFor(p, choices).preselect.includes(engine(p)))
    .map(engine));
  if (!found.size) under_.filter((p) => engine(p) === standardIn(p, choices)).forEach((p) => found.add(engine(p)));
  return [ORIGINAL, ...ENGINE_FOLDERS].filter((e) => found.has(e));
}

// The stage of a workflow from its file name, as comfy_workflows.stage_of: Hero_Qwen_Alpha_1_Prime -> alpha.
// The engine and stage words come from the workspace's engine choices (st-engine-choices.json, written by deploy).
// A later version's short name (Background.json) has no stage word: its stage folder names it (0_Edit -> edit).
export function stageOf(path, choices) {
  const name = path.split("/").at(-1);
  const m = name.match(new RegExp(`^[^_]+_(?:${choices.engineWords.join("|")})_(.+?)(?:\\.json)?$`));
  if (!m) return versionIn(path, choices) === ENGINES.baseline ? "other" : folderStage(path, choices);
  const parts = m[1].split("_");
  if (parts[0] === "X") return parts.length > 1 && parts[1] === "Head" ? "head" : "poses";
  return choices.stageWords[parts[0]] ?? parts[0].toLowerCase();
}

function folderStage(path, choices) {
  const word = parent(path).map((f) => f.match(STAGE_FOLDER)?.[1]).find(Boolean);
  return word ? choices.stageWords[word] ?? word.toLowerCase() : "other";
}

// {offer, preselect} for a workflow: its stage's entry, else the workspace default.
export function choicesFor(path, choices) {
  return choices.stages[stageOf(path, choices)] ?? choices.default;
}

// Without engine choices (a workspace not yet deployed with them) every engine is offered, as before.
export const offered = (path, choices) => !choices || choicesFor(path, choices).offer.includes(engineIn(path, choices));

// Unique images from the chosen input folders, in the order chosen.
export function mergeImages(lists) {
  return [...new Set(lists.flat())];
}

// "Angels 51, Models 23": the chosen images per top-level folder, so a confirm shows what the image choice covers.
export function imagesByFolder(images) {
  const counts = new Map();
  for (const image of images) {
    const top = image.split("/")[0];
    counts.set(top, (counts.get(top) ?? 0) + 1);
  }
  return [...counts].map(([folder, n]) => `${folder} ${n}`).join(", ");
}

export function jobCount(workflows, images, runs) {
  return workflows.length * images.length * runs;
}

// Expected seconds for a batch from recent per-engine timings ([{engine, mean}], the ST Jobs summary); jobs of an
// engine with no timing yet are counted as unknown rather than guessed. engineFor names a job's engine where its path
// alone does not (a template-list job such as qwen_v3).
export function estimateBatch(workflows, images, runs, engineTimings, engineFor = engineOf) {
  const mean = new Map((engineTimings ?? []).map((t) => [t.engine, t.mean]));
  const perEngine = {};
  let seconds = 0;
  let unknown = 0;
  for (const path of workflows) {
    const engine = engineFor(path);
    const jobs = images.length * runs;
    const row = (perEngine[engine] ??= { jobs: 0, seconds: 0 });
    row.jobs += jobs;
    if (mean.has(engine)) {
      row.seconds += jobs * mean.get(engine);
      seconds += jobs * mean.get(engine);
    } else {
      unknown += jobs;
    }
  }
  return { seconds: Math.round(seconds), unknown, perEngine };
}

// 4h 05m, 12m 30s or 45s.
export function duration(seconds) {
  if (seconds == null || !Number.isFinite(seconds)) return "?";
  const s = Math.max(0, Math.round(seconds));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  if (h) return `${h}h ${String(m).padStart(2, "0")}m`;
  return m ? `${m}m ${String(s % 60).padStart(2, "0")}s` : `${s}s`;
}

// No hard ceiling on a batch, but one over 500 jobs or 8 hours estimated asks a second time (user, December 28):
// the second confirmation's text, or "" when none is needed.
export const LARGE_JOBS = 500;
export const LARGE_SECONDS = 8 * 3600;
export function largeBatchWarning(jobs, seconds) {
  const reasons = [];
  if (jobs > LARGE_JOBS) reasons.push(`${jobs.toLocaleString("en-US")} jobs (more than ${LARGE_JOBS})`);
  if (seconds > LARGE_SECONDS) reasons.push(`about ${duration(seconds)} of work (more than 8 hours)`);
  return reasons.length ? `Large batch: ${reasons.join(" and ")}.\n\nAre you sure you want to queue all of it?` : "";
}

// Queues every workflow × image pair, one workflow at a time so each is loaded once.
// load(path) shows the workflow in the batch tab and resolves its single image loader, or an error message.
// queue(image, runs) sets the image and queues; it resolves true once ComfyUI accepts the job.
// isActive() must stay true (the batch tab is still showing); cancelled() stops between jobs; tab names it in messages.
export async function runBatch(workflows, images, runs, { load, queue, isActive, cancelled, progress, tab = "ST Queue" }) {
  const result = { queued: 0, skipped: [], stopped: "" };
  const total = jobCount(workflows, images, runs);
  for (const path of workflows) {
    const loaded = await load(path);
    if (loaded !== true) {
      result.skipped.push(`${path}: ${loaded}`);
      continue;
    }
    for (const image of images) {
      if (cancelled()) {
        result.stopped = "Cancelled.";
        return result;
      }
      if (!isActive()) {
        result.stopped = `Another workflow tab became active; stay on the ${tab} tab while it queues.`;
        return result;
      }
      if (!(await queue(image, runs))) {
        result.stopped = `ComfyUI did not accept ${path} with ${image}.`;
        return result;
      }
      result.queued += runs;
      progress(result.queued, total, path);
    }
  }
  return result;
}
