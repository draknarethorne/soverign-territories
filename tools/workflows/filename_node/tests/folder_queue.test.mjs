// Run: node tools/workflows/filename_node/tests/folder_queue.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { queueFolder } from "../web/folder_queue.js";

function node(runs = 2) {
  return { widgets: [{ name: "image", value: "mine.png" }, { name: "queue_folder", value: "Sisters" },
    { name: "runs_per_image", value: runs }] };
}
const images = ["Sisters/Drakness/a.png", "Sisters/Draknara/b.png"];

// Each image is queued with its own path and the runs count; the selection comes back afterwards.
let n = node();
let seen = [];
let asked = "";
let queued = await queueFolder(n, {
  listImages: async (folder) => (assert.equal(folder, "Sisters"), images),
  queue: async (runs) => (seen.push([n.widgets[0].value, runs]), true),
  confirm: (text) => ((asked = text), true),
  notify: () => assert.fail("no notice expected"),
});
assert.equal(queued, 4);
assert.deepEqual(seen, [["Sisters/Drakness/a.png", 2], ["Sisters/Draknara/b.png", 2]]);
assert.match(asked, /2 image\(s\) from Sisters, 2 run\(s\) each: 4 job\(s\)/);
assert.equal(n.widgets[0].value, "mine.png");

// Declining queues nothing; a refusal stops the batch and still restores the selection.
n = node(1);
seen = [];
queued = await queueFolder(n, { listImages: async () => images, queue: async () => assert.fail(), confirm: () => false, notify: () => {} });
assert.equal(queued, 0);
let notice = "";
queued = await queueFolder(n, {
  listImages: async () => images,
  queue: async () => (seen.push(n.widgets[0].value), seen.length < 2),
  confirm: () => true,
  notify: (text) => (notice = text),
});
assert.equal(queued, 1);
assert.match(notice, /Stopped after 1 of 2/);
assert.equal(n.widgets[0].value, "mine.png");

// An empty folder only says so.
queued = await queueFolder(node(), { listImages: async () => [], queue: async () => assert.fail(), confirm: () => assert.fail(),
  notify: (text) => (notice = text) });
assert.equal(queued, 0);
assert.match(notice, /No images found in Sisters/);
console.log("folder_queue ok");
