// The loader's "Queue folder" button: queue the workflow once per image in the chosen input folder.
// Pure logic (no ComfyUI imports) so it can be tested with plain Node.

export const BUTTON = "Queue folder";

// Sets the loader's own image to each file in turn and queues it, so every job records the real input path.
// queue(runs) must resolve true once ComfyUI accepts the job; the first refusal stops the batch.
export async function queueFolder(node, { listImages, queue, confirm, notify }) {
  const find = (name) => node.widgets?.find((w) => w.name === name);
  const image = find("image");
  const folder = find("queue_folder");
  if (!image || !folder) return 0;
  const runs = Math.max(1, Math.floor(Number(find("runs_per_image")?.value) || 1));
  const images = await listImages(folder.value);
  if (!images.length) {
    notify(`No images found in ${folder.value}.`);
    return 0;
  }
  const total = images.length * runs;
  if (!confirm(`Queue ${images.length} image(s) from ${folder.value}, ${runs} run(s) each: ${total} job(s)?`)) return 0;

  const original = image.value;
  let done = 0;
  try {
    for (const path of images) {
      image.value = path;
      if (!(await queue(runs))) {
        notify(`Stopped after ${done} of ${images.length} image(s): ComfyUI did not accept ${path}.`);
        break;
      }
      done += 1;
    }
  } finally {
    image.value = original;
    node.setDirtyCanvas?.(true, true);
  }
  return done * runs;
}
