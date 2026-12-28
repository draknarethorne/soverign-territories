// The ST Batch panel's logic: choose workflows and input images, then queue every pair in one pass.
// Pure (no ComfyUI imports) so it can be tested with plain Node.

export const ORIGINAL = "qwen";
// Engine folders the generator writes (tools/generators/source_naming.py ENGINE_FOLDERS); Qwen and MiniMax add none.
export const ENGINE_FOLDERS = ["firered", "qwen21", "ideogram", "sensenova"];
const HIDDEN = /^(_templates|_archive|zz_|\.)/i;

const parent = (path) => path.split("/").slice(0, -1);
const visible = (path) => path.endsWith(".json") && !path.split("/").some((part) => HIDDEN.test(part));

// The engine of a workflow path: its engine folder, or "qwen" for a workflow sitting in its stage folder.
export function engineOf(path) {
  const folder = parent(path).at(-1)?.toLowerCase();
  return ENGINE_FOLDERS.includes(folder) ? folder : ORIGINAL;
}

// Every folder that holds workflows, directly or below, as "Female", "Female/0_Edit", ... Engine folders are left
// out: the engine checkboxes choose them.
export function workflowFolders(paths) {
  const folders = new Set();
  for (const path of paths.filter(visible)) {
    const parts = parent(path);
    if (ENGINE_FOLDERS.includes(parts.at(-1)?.toLowerCase())) parts.pop();
    for (let i = 1; i <= parts.length; i += 1) folders.add(parts.slice(0, i).join("/"));
  }
  return [...folders].sort();
}

// The workflows under a folder (subfolders included) whose engine is chosen, in path order.
export function selectWorkflows(paths, folder, engines) {
  const prefix = `${folder}/`;
  return paths.filter((p) => visible(p) && p.startsWith(prefix) && engines.includes(engineOf(p)))
    .sort();
}

// The engines present under a folder, the original Qwen first.
export function enginesUnder(paths, folder) {
  const found = new Set(paths.filter((p) => visible(p) && p.startsWith(`${folder}/`)).map(engineOf));
  return [ORIGINAL, ...ENGINE_FOLDERS].filter((e) => found.has(e));
}

// Unique images from the chosen input folders, in the order chosen.
export function mergeImages(lists) {
  return [...new Set(lists.flat())];
}

export function jobCount(workflows, images, runs) {
  return workflows.length * images.length * runs;
}

// Queues every workflow × image pair, one workflow at a time so each is loaded once.
// load(path) shows the workflow in the batch tab and resolves its single image loader, or an error message.
// queue(image, runs) sets the image and queues; it resolves true once ComfyUI accepts the job.
// isActive() must stay true (the batch tab is still showing); cancelled() stops between jobs.
export async function runBatch(workflows, images, runs, { load, queue, isActive, cancelled, progress }) {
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
        result.stopped = "Another workflow tab became active; stay on the ST Batch tab while it queues.";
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
