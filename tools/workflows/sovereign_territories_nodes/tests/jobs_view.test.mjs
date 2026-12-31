// Run: node tools/workflows/sovereign_territories_nodes/tests/jobs_view.test.mjs (also run by test_naming.py when Node is available)
import assert from "node:assert/strict";
import { describeOutput, lightSummary } from "../web/jobs_view.js";

// The output folder carries universe, category, person, stage, engine folder and variant; the original Qwen has none.
assert.deepEqual(describeOutput("sovereign-females\\Angels\\Angelica\\0_Edit\\deluxe\\qwen21\\Seated"),
  { person: "Angels/Angelica", stage: "0_Edit/deluxe", engine: "qwen21", variant: "Seated" });
assert.deepEqual(describeOutput("sovereign-females/Models/Catalina/0_Edit/background/Basic"),
  { person: "Models/Catalina", stage: "0_Edit/background", engine: "qwen", variant: "Basic" });
assert.equal(describeOutput(undefined).engine, "?");

const at = (minutes) => Date.UTC(2026, 11, 23, 10, minutes);
const done = (minutes, seconds, subfolder, status = "completed") => ({ status,
  execution_start_time: at(minutes) - seconds * 1000, execution_end_time: at(minutes), preview_output: { subfolder } });
const active = [
  { status: "pending", priority: 7, create_time: at(30) },
  { status: "in_progress", priority: 1 },
  { status: "pending", priority: 3, create_time: at(1) },
  { status: "pending", priority: 5, create_time: at(2) },
];
const finished = [
  done(5, 40, "u/Angels/Angelica/0_Edit/deluxe/qwen21/Seated"),
  done(3, 30, "u/Angels/Angelica/0_Edit/deluxe/qwen21/Seated"),
  done(4, 99, "u/Angels/Angelica/0_Edit/background/ideogram/Basic", "failed"),
  done(-120, 20, "u/Models/Cat/0_Edit/background/qwen21/Basic"),
];
const s = lightSummary(active, finished, at(6), at(0), 2);
assert.equal(s.light, true);
assert.deepEqual([s.running.length, s.waiting, s.estimate, s.waitingBy], [1, 3, null, null]);
assert.equal(s.running[0].elapsed, 60);
// Waiting jobs in queue order, split where creation times are more than two minutes apart.
assert.deepEqual(s.batches.map((b) => [b.created, b.jobs]), [[at(1), 2], [at(30), 1]]);
assert.deepEqual(s.today, { done: 2, failed: 1, interrupted: 0 });
// Timings use successful jobs only.
assert.deepEqual(s.timings.engine, [{ engine: "qwen21", n: 3, median: 30, mean: 30 }]);
assert.deepEqual(s.timings.stage.map((t) => [t.stage, t.n]), [["0_Edit/background", 1], ["0_Edit/deluxe", 2]]);
assert.deepEqual(s.recent.map((r) => [r.engine, r.state, r.seconds]), [["qwen21", "success", 40], ["ideogram", "error", 99]]);
// A finished job's preview output becomes its thumbnail; none without a file name.
const shown = lightSummary([], [{ ...done(1, 5, "u/Models/Cat/0_Edit/pose/qwen21/A"),
  preview_output: { filename: "a.png", subfolder: "u/Models/Cat/0_Edit/pose/qwen21/A", type: "output" } }], at(6), at(0));
assert.deepEqual(shown.recent[0].image, { filename: "a.png", subfolder: "u/Models/Cat/0_Edit/pose/qwen21/A", type: "output" });
assert.equal(s.recent[0].image, null);
console.log("jobs_view ok");
