import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { duration } from "./batch_queue.js";
import { lightSummary } from "./jobs_view.js";
import { followRunningJobs } from "./queue_common.js";
import { button, element, ensureStyle, marker, progressBar, table, thumbnail, title } from "./st_ui.js";

// ST Jobs: what this ComfyUI is running and still has waiting (by engine, stage, person and batch), with time
// estimates from its own recent per-stage, per-engine timings, and the last finished and next waiting jobs.
// A ComfyUI started before the /sovereign/jobs route was installed gets a light summary (counts, batches, recent
// jobs and timings, no breakdown of what is waiting) from ComfyUI's own /api/jobs until it is restarted.
const TAB = "ST Jobs";
const ID = "sovereign-jobs";
const UPCOMING = 5;
// The panel refreshes when ComfyUI reports a queue change or a finished job (at most every MIN_GAP_MS), with a slow
// poll as a fallback for missed events.
const MIN_GAP_MS = 1500;
const FALLBACK_MS = 30000;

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
  // Next up, running and last finished read top to bottom like ComfyUI's job history: the next job sits just above
  // the running one, which sits just above the most recently finished.
  if (s.light) {
    parts.push(section("Next up", element("div", { style: "opacity:.8",
      textContent: "Available after this ComfyUI restarts (once its queue is empty)." })));
  } else if (s.waiting) {
    const next = s.next.slice(0, UPCOMING);
    parts.push(section(`Next up (${next.length} of ${count(s.waiting)} waiting)`,
      table(["#", "Job"], next.map((j, i) => [i + 1, job(j)]).reverse(), [0])));
  }
  if (run && !s.light) {
    // Ticks every second between refreshes; the timer ends when the panel is redrawn or closed.
    const text = element("div", { style: "white-space:pre-wrap" });
    const bar = progressBar();
    const shownAt = Date.now();
    const tick = () => {
      const elapsed = run.elapsed != null ? run.elapsed + (Date.now() - shownAt) / 1000 : null;
      text.textContent = `${job(run)}\n${elapsed != null ? `${duration(elapsed)} so far` : ""}`
        + `${run.expected != null ? ` of ≈ ${duration(run.expected)}` : ""}`;
      bar.set(elapsed, run.expected);
    };
    tick();
    const timer = setInterval(() => (text.isConnected ? tick() : clearInterval(timer)), 1000);
    parts.push(section("Running", element("div", {}, [text, bar])));
  }
  parts.push(section("Last finished", table(["", "At", "Job", "Took", "Result"],
    s.recent.map((r) => [r.image ? thumbnail(viewUrl(r.image, true), job(r), viewUrl(r.image)) : "",
      clock(r.end), job(r), `${r.seconds}s`, marker(r.state)]), [3])));
  parts.push(section("Timings (recent successful jobs)", table(["Engine", "Stage", "Jobs", "Median", "Mean"], [
    ...s.timings.engine.map((t) => [t.engine, "all", t.n, `${t.median}s`, `${t.mean}s`]),
    ...s.timings.stage.map((t) => [t.engine, t.stage, t.n, `${t.median}s`, `${t.mean}s`]),
  ], [2, 3, 4])));
  return parts;
}

// ComfyUI's /view URL for a job image; `small` asks for a compressed preview for thumbnails.
function viewUrl(image, small = false) {
  const query = new URLSearchParams({ filename: image.filename, subfolder: image.subfolder ?? "", type: image.type || "output" });
  if (small) query.set("preview", "webp;50");
  return api.apiURL(`/view?${query}`);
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
    element("div", { style: "display:flex;gap:8px;align-items:flex-end" }, [
      title("Queue summary", { style: "flex:1" }), refresh]),
    status, body]));

  let busy = false;
  async function load() {
    if (busy) return;
    busy = true;
    try {
      const response = await api.fetchApi(`/sovereign/jobs?recent=10&upcoming=${UPCOMING}`);
      const summary = response.status === 404 ? await light() : response.ok ? await response.json() : null;
      if (!summary) throw new Error(`HTTP ${response.status}`);
      body.replaceChildren(...view(summary));
      showBadge(summary.waiting + summary.running.length);
      status.textContent = `Updated ${new Date().toLocaleTimeString()}; refreshes as jobs finish while open.`
        + (summary.light ? " Light summary: this ComfyUI started before ST Jobs was installed." : "");
    } catch (e) {
      status.textContent = `Could not read the queue: ${e.message ?? e}`;
    } finally {
      busy = false;
    }
  }
  refresh.onclick = load;
  load();
  // Refresh only while the tab is shown; ComfyUI removes the panel's content when another tab is chosen.
  let pending = null;
  let last = 0;
  const soon = () => {
    if (!root.isConnected) return stop();
    if (pending) return;
    pending = setTimeout(() => { pending = null; last = Date.now(); load(); }, Math.max(0, last + MIN_GAP_MS - Date.now()));
  };
  const events = ["status", "execution_success", "execution_error", "execution_interrupted"];
  const timer = setInterval(soon, FALLBACK_MS);
  function stop() {
    clearInterval(timer);
    clearTimeout(pending);
    events.forEach((e) => api.removeEventListener(e, soon));
  }
  events.forEach((e) => api.addEventListener(e, soon));
}

// The number on the ST Jobs icon: every job running or waiting (ComfyUI's own count, not the 200 job history cap).
function showBadge(total) {
  const tab = app.extensionManager.getSidebarTabs?.().find((t) => t.id === ID);
  if (tab) tab.iconBadge = total > 0 ? total.toLocaleString() : "";
}

app.registerExtension({
  name: "Sovereign.Jobs",
  setup() {
    // The badge follows ComfyUI's status events whether or not the panel is open.
    api.addEventListener("status", ({ detail }) => {
      const remaining = detail?.exec_info?.queue_remaining;
      if (remaining != null) showBadge(remaining);
    });
    followRunningJobs();
    app.extensionManager.registerSidebarTab({
      id: ID,
      icon: "pi pi-chart-bar",
      title: TAB,
      tooltip: "Sovereign jobs: queue summary, time estimates and recent jobs",
      type: "custom",
      render: render,
    });
  },
});
