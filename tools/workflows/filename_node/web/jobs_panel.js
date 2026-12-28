import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { duration } from "./batch_queue.js";
import { lightSummary } from "./jobs_view.js";
import { button, element, ensureStyle, table } from "./st_ui.js";

// ST Jobs: what this ComfyUI is running and still has waiting (by engine, stage, person and batch), with time
// estimates from its own recent per-stage, per-engine timings, and the last finished and next waiting jobs.
// A ComfyUI started before the /sovereign/jobs route was installed gets a light summary (counts, batches, recent
// jobs and timings, no breakdown of what is waiting) from ComfyUI's own /api/jobs until it is restarted.
const TAB = "ST Jobs";
const REFRESH_MS = 5000;

const clock = (ms) => (ms ? new Date(ms).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "");
const day = (ms) => (ms ? new Date(ms).toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" }) : "?");
const count = (n) => Number(n ?? 0).toLocaleString();
const job = (j) => `${j.person} · ${j.stage} · ${j.engine}${j.variant && j.variant !== "base" ? ` · ${j.variant}` : ""}`;
const top = (pairs, n = 3) => pairs.slice(0, n).map(([name, k]) => `${name} ${count(k)}`).join(", ")
  + (pairs.length > n ? `, +${pairs.length - n} more` : "");

function section(title, body) {
  return element("div", {}, [element("div", { className: "st-head", textContent: title }), body]);
}

function view(s) {
  const parts = [];
  const est = s.estimate;
  const run = s.running[0];
  const total = element("b", { textContent: count(s.waiting + s.running.length) });
  parts.push(element("div", { style: "font-size:14px;line-height:1.5" }, [
    element("div", {}, [total, ` job(s) in the queue: ${s.running.length} running, ${count(s.waiting)} waiting`]),
    element("div", { textContent: est
      ? `Time left ≈ ${duration(est.seconds)}, all done ≈ ${day(est.finish)}`
        + (est.unknown ? ` (+${count(est.unknown)} job(s) of engines with no timing yet)` : "")
      : "Breakdown by engine and finish estimate: restart this ComfyUI once its queue is empty." }),
    element("div", { style: "opacity:.8", textContent: `Today: ${count(s.today.done)} done, ${count(s.today.failed)} failed, `
      + `${count(s.today.interrupted)} interrupted` }),
  ]));
  if (run && !s.light) {
    parts.push(section("Running", element("div", { textContent: `${job(run)}\n`
      + `${run.elapsed != null ? `${duration(run.elapsed)} so far` : ""}`
      + `${run.expected != null ? ` of ≈ ${duration(run.expected)}` : ""}`, style: "white-space:pre-wrap" })));
  }
  if (s.waiting && s.waitingBy) {
    parts.push(section("Waiting by engine", table(["Engine", "Jobs", "Time ≈", "Untimed"],
      s.waitingBy.engine.map((r) => [r.engine, count(r.jobs), duration(r.seconds), r.unknown ? count(r.unknown) : ""]),
      [1, 2, 3])));
    parts.push(section("Waiting by stage", table(["Stage", "Jobs"],
      s.waitingBy.stage.map(([name, n]) => [name, count(n)]), [1])));
    parts.push(section("Waiting by person", table(["Person", "Jobs"],
      s.waitingBy.person.map(([name, n]) => [name, count(n)]), [1])));
    parts.push(section(`Batches waiting (${s.batches.length}, in queue order)`, table(["Queued at", "Jobs", "People", "Engines", "Stages"],
      s.batches.map((b) => [clock(b.created), count(b.jobs), top(b.people), top(b.engines), top(b.stages, 2)]), [1])));
  } else if (s.waiting) {
    parts.push(section(`Batches waiting (${s.batches.length}, in queue order)`, table(["Queued at", "Jobs"],
      s.batches.map((b) => [clock(b.created), count(b.jobs)]), [1])));
  }
  parts.push(section("Last finished", table(["At", "Job", "Took", "Result"],
    s.recent.map((r) => [clock(r.end), job(r), `${r.seconds}s`, r.state]), [2])));
  if (s.next.length) {
    parts.push(section("Next up", table(["#", "Job"], s.next.map((j, i) => [i + 1, job(j)]), [0])));
  }
  parts.push(section("Timings (recent successful jobs)", table(["Engine", "Stage", "Jobs", "Median", "Mean"], [
    ...s.timings.engine.map((t) => [t.engine, "all", t.n, `${t.median}s`, `${t.mean}s`]),
    ...s.timings.stage.map((t) => [t.engine, t.stage, t.n, `${t.median}s`, `${t.mean}s`]),
  ], [2, 3, 4])));
  return parts;
}

async function light() {
  const list = async (query) => {
    const response = await api.fetchApi(`/api/jobs?${query}`);
    if (!response.ok) throw new Error(`HTTP ${response.status} from /api/jobs`);
    return (await response.json()).jobs;
  };
  const [active, finished] = await Promise.all([list("status=pending,in_progress&sort_order=asc"),
    list("status=completed,failed&limit=1000")]);
  return lightSummary(active, finished, Date.now(), new Date().setHours(0, 0, 0, 0));
}

function render(root) {
  ensureStyle();
  const status = element("div", { style: "opacity:.7;font-size:12px" });
  const refresh = button("Refresh");
  const body = element("div", { style: "display:flex;flex-direction:column;gap:6px" });
  root.replaceChildren(element("div", { style: "padding:8px;display:flex;flex-direction:column;gap:6px;font-size:13px" }, [
    element("div", { style: "display:flex;gap:8px;align-items:center" }, [
      element("div", { textContent: "Queue summary", style: "font-weight:600;flex:1" }), refresh]),
    status, body]));

  let busy = false;
  async function load() {
    if (busy) return;
    busy = true;
    try {
      const response = await api.fetchApi("/sovereign/jobs?recent=10&upcoming=10");
      const summary = response.status === 404 ? await light() : response.ok ? await response.json() : null;
      if (!summary) throw new Error(`HTTP ${response.status}`);
      body.replaceChildren(...view(summary));
      status.textContent = `Updated ${new Date().toLocaleTimeString()}; refreshes every ${REFRESH_MS / 1000}s while open.`
        + (summary.light ? " Light summary: this ComfyUI started before ST Jobs was installed." : "");
    } catch (e) {
      status.textContent = `Could not read the queue: ${e.message ?? e}`;
    } finally {
      busy = false;
    }
  }
  refresh.onclick = load;
  load();
  // Poll only while the tab is shown; ComfyUI removes the panel's content when another tab is chosen.
  const timer = setInterval(() => (root.isConnected ? load() : clearInterval(timer)), REFRESH_MS);
}

app.registerExtension({
  name: "Sovereign.Jobs",
  setup() {
    app.extensionManager.registerSidebarTab({
      id: "sovereign-jobs",
      icon: "pi pi-chart-bar",
      title: TAB,
      tooltip: "Sovereign jobs: queue summary, time estimates and recent jobs",
      type: "custom",
      render: render,
    });
  },
});
