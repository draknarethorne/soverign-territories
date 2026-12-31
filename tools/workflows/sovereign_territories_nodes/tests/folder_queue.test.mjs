// Run: node tools/workflows/sovereign_territories_nodes/tests/folder_queue.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { findLoader, queueFolder } from "../web/folder_queue.js";

function control(runs = 2, cap) {
  const widgets = [{ name: "queue_folder", value: "Sisters" }, { name: "runs_per_image", value: runs }];
  if (cap !== undefined) widgets.push({ name: "max_images_per_character", value: cap });
  return { type: "STFolderQueue", widgets };
}
const loader = () => ({ type: "STLoadImage", widgets: [{ name: "image", value: "mine.png" }] });
const images = ["Sisters/Drakness/a.png", "Sisters/Draknara/b.png"];

// The queue node drives the workflow's one loader: each image is queued with its own path, then the selection returns.
let l = loader();
let seen = [];
let asked = "";
let queued = await queueFolder(control(2, 25), l, {
  listImages: async (folder, cap) => (assert.equal(folder, "Sisters"), assert.equal(cap, 25), images),
  queue: async (runs) => (seen.push([l.widgets[0].value, runs]), true),
  confirm: (text) => ((asked = text), true),
  notify: () => assert.fail("no notice expected"),
});
assert.equal(queued, 4);
assert.deepEqual(seen, [["Sisters/Drakness/a.png", 2], ["Sisters/Draknara/b.png", 2]]);
assert.match(asked, /2 image\(s\) from Sisters \(at most 25 per character\), 2 run\(s\) each: 4 job\(s\)/);
assert.equal(l.widgets[0].value, "mine.png");

// A missing cap asks for the default; declining queues nothing.
let capAsked;
queued = await queueFolder(control(1), loader(), { listImages: async (_, cap) => ((capAsked = cap), images),
  queue: async () => assert.fail(), confirm: () => false, notify: () => {} });
assert.equal(capAsked, 10);
assert.equal(queued, 0);

// A refusal stops the batch and still restores the selection.
l = loader();
seen = [];
let notice = "";
queued = await queueFolder(control(1), l, {
  listImages: async () => images,
  queue: async () => (seen.push(l.widgets[0].value), seen.length < 2),
  confirm: () => true,
  notify: (text) => (notice = text),
});
assert.equal(queued, 1);
assert.match(notice, /Stopped after 1 of 2/);
assert.equal(l.widgets[0].value, "mine.png");

// Switching to another workflow tab stops the batch before ComfyUI can queue that tab instead.
l = loader();
seen = [];
let active = true;
queued = await queueFolder(control(1), l, {
  listImages: async () => images,
  queue: async () => (seen.push(l.widgets[0].value), (active = false), true),
  confirm: () => true,
  notify: (text) => (notice = text),
  isActive: () => active,
});
assert.equal(queued, 1);
assert.deepEqual(seen, ["Sisters/Drakness/a.png"]);
assert.match(notice, /Stopped after 1 of 2 image\(s\): another workflow tab became active/);
assert.equal(l.widgets[0].value, "mine.png");

// ST Queue's Cancel stops it between images, and the selection still returns.
l = loader();
let cancel = false;
queued = await queueFolder(control(1), l, {
  listImages: async () => images,
  queue: async () => ((cancel = true), true),
  confirm: () => true,
  notify: (text) => (notice = text),
  cancelled: () => cancel,
});
assert.equal(queued, 1);
assert.match(notice, /Stopped after 1 of 2 image\(s\): cancelled/);
assert.equal(l.widgets[0].value, "mine.png");

// An empty folder only says so.
queued = await queueFolder(control(), loader(), { listImages: async () => [], queue: async () => assert.fail(),
  confirm: () => assert.fail(), notify: (text) => (notice = text) });
assert.equal(queued, 0);
assert.match(notice, /No images found in Sisters/);

// Exactly one active loader, standard or filename-naming; bypassed loaders don't count.
const one = loader();
assert.equal(findLoader([control(), one, { type: "SaveImage" }]).loader, one);
assert.equal(findLoader([{ type: "LoadImage" }, { type: "LoadImage", mode: 4 }]).loader.type, "LoadImage");
assert.match(findLoader([loader(), { type: "LoadImage" }]).error, /2 image loaders/);
assert.match(findLoader([control()]).error, /no image loader/);
console.log("folder_queue ok");
