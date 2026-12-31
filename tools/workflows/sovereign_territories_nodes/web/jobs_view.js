// The light ST Jobs summary for a ComfyUI started before the /sovereign/jobs route was installed. Built from ComfyUI's
// own /api/jobs list, which is cheap but has no stage or engine for jobs still waiting: those come only from the
// output folders of finished jobs. Same shape as sovereign_territories_nodes/jobs.py summarize(), with light: true and no estimate.

import ENGINES from "./engines.js";

export const ORIGINAL = ENGINES.standard;
export const ENGINE_FOLDERS = Object.keys(ENGINES.engines);
const SAMPLES = 50;
const BATCH_GAP_MS = 120_000;

// "sovereign-females\Angels\Angelica\0_Edit\deluxe\qwen21\Seated" -> person, stage, engine, variant.
export function describeOutput(subfolder) {
  const parts = String(subfolder ?? "").split(/[\\/]/).filter(Boolean);
  const rest = parts.slice(3);
  const at = rest.findIndex((p) => ENGINE_FOLDERS.includes(p.toLowerCase()));
  const [stage, engine, variant] = at >= 0
    ? [rest.slice(0, at), rest[at].toLowerCase(), rest.slice(at + 1)]
    : [rest.slice(0, 2), parts.length ? ORIGINAL : "?", rest.slice(2)];
  return { person: parts.slice(1, 3).join("/") || "?", stage: stage.join("/") || "?", engine,
    variant: variant.join("/") || "base" };
}

const stats = (values) => {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  const median = sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
  const round = (x) => Math.round(x * 10) / 10;
  return { n: values.length, median: round(median), mean: round(values.reduce((a, b) => a + b, 0) / values.length) };
};

// active: /api/jobs pending and in_progress items; finished: completed and failed items (any order). Times in ms.
export function lightSummary(active, finished, nowMs, sinceMs, recent = 10) {
  const running = active.filter((j) => j.status === "in_progress");
  const waiting = active.filter((j) => j.status === "pending").sort((a, b) => a.priority - b.priority);
  const timed = finished.filter((j) => j.execution_start_time && j.execution_end_time)
    .sort((a, b) => a.execution_end_time - b.execution_end_time)
    .map((j) => ({ ...describeOutput(j.preview_output?.subfolder), state: j.status === "completed" ? "success" : "error",
      end: j.execution_end_time, seconds: (j.execution_end_time - j.execution_start_time) / 1000,
      image: j.preview_output?.filename ? { filename: j.preview_output.filename,
        subfolder: j.preview_output.subfolder ?? "", type: j.preview_output.type ?? "output" } : null }));
  const byEngine = new Map();
  const byPair = new Map();
  for (const j of timed.filter((t) => t.state === "success")) {
    (byEngine.get(j.engine) ?? byEngine.set(j.engine, []).get(j.engine)).push(j.seconds);
    const key = `${j.stage}\u0000${j.engine}`;
    (byPair.get(key) ?? byPair.set(key, []).get(key)).push(j.seconds);
  }
  const batches = [];
  for (const j of waiting) {
    const last = batches.at(-1);
    if (last && j.create_time && last.lastTime && j.create_time - last.lastTime <= BATCH_GAP_MS) {
      last.jobs += 1;
      last.lastTime = j.create_time;
    } else {
      batches.push({ created: j.create_time, lastTime: j.create_time, jobs: 1 });
    }
  }
  const lastEnd = timed.at(-1)?.end;
  const today = timed.filter((t) => t.end >= sinceMs);
  return {
    light: true,
    now: nowMs,
    running: running.map(() => ({ person: "?", stage: "?", engine: "?", variant: "base",
      elapsed: lastEnd ? Math.round((nowMs - lastEnd) / 1000) : null, expected: null })),
    waiting: waiting.length,
    today: { done: today.filter((t) => t.state === "success").length,
      failed: today.filter((t) => t.state === "error").length, interrupted: 0 },
    estimate: null,
    waitingBy: null,
    batches: batches.map(({ created, jobs }) => ({ created, jobs, people: [], engines: [], stages: [] })),
    timings: {
      engine: [...byEngine].sort().map(([engine, v]) => ({ engine, ...stats(v.slice(-SAMPLES)) })),
      stage: [...byPair].sort().map(([key, v]) => {
        const [stage, engine] = key.split("\u0000");
        return { stage, engine, ...stats(v.slice(-SAMPLES)) };
      }),
    },
    recent: timed.slice(-recent).reverse().map((t) => ({ ...t, seconds: Math.round(t.seconds * 10) / 10 })),
    next: [],
  };
}
