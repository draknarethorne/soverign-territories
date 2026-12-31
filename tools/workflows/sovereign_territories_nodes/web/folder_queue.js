// The ST Folder Queue node's button: queue the workflow once per image in the chosen input folder.
// Pure logic (no ComfyUI imports) so it can be tested with plain Node. The loop is ST Queue's (batch_queue.runBatch),
// with this workflow as its one job, so both queue, stop and cancel the same way.
import { runBatch } from "./batch_queue.js";

export const BUTTON = "Queue folder";
export const CAP = 10;
export const LOADERS = ["STLoadImage", "LoadImage"];

// The workflow's single image loader, or an error message when it has none or several.
export function findLoader(nodes) {
  const loaders = (nodes ?? []).filter((n) => LOADERS.includes(n.type) && n.mode !== 4);
  if (loaders.length === 1) return { loader: loaders[0] };
  return { error: loaders.length
    ? `This workflow has ${loaders.length} image loaders; the folder queue needs exactly one.`
    : "This workflow has no image loader to queue." };
}

// Sets the loader's image to each file in turn and queues it, so every job records the real input path.
// queue(runs) must resolve true once ComfyUI accepts the job; the first refusal stops the batch.
// ComfyUI queues whichever workflow tab is active, so isActive() must stay true for every image: once the
// user switches tabs the batch stops, rather than queue the other tab with its own selected image.
// cancelled() (ST Queue's Cancel) stops it between images.
export async function queueFolder(control, loader, { listImages, queue, confirm, notify, isActive = () => true,
  cancelled = () => false }) {
  const find = (node, name) => node?.widgets?.find((w) => w.name === name);
  const image = find(loader, "image");
  const folder = find(control, "queue_folder");
  if (!image || !folder) return 0;
  const runs = Math.max(1, Math.floor(Number(find(control, "runs_per_image")?.value) || 1));
  const cap = Math.max(1, Math.floor(Number(find(control, "max_images_per_character")?.value) || CAP));
  const images = await listImages(folder.value, cap);
  if (!images.length) {
    notify(`No images found in ${folder.value}.`);
    return 0;
  }
  const total = images.length * runs;
  if (!confirm(`Queue ${images.length} image(s) from ${folder.value} (at most ${cap} per character), `
      + `${runs} run(s) each: ${total} job(s)?`)) return 0;

  const original = image.value;
  let refused = "";
  try {
    const result = await runBatch([folder.value], images, runs, {
      load: async () => true,
      queue: async (path, count) => {
        image.value = path;
        if (await queue(count)) return true;
        refused = path;
        return false;
      },
      isActive,
      cancelled,
      progress: () => {},
    });
    if (result.stopped) {
      const why = refused ? `ComfyUI did not accept ${refused}.`
        : cancelled() ? "cancelled."
          : "another workflow tab became active. Stay on this tab until the folder is queued.";
      notify(`Stopped after ${result.queued / runs} of ${images.length} image(s): ${why}`);
    }
    return result.queued;
  } finally {
    image.value = original;
    loader.setDirtyCanvas?.(true, true);
  }
}
