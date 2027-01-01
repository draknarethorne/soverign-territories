// The ST Upgrade sidebar tab (NT10): rebuilds hand-made `_` workflows on the current V2 templates. A workflow is
// replaced in place on its own engine's standard template (or moved into its engine's folder, the generated layout),
// and copies are made for the other engines ticked. The template version choice (default the baseline) can bring them
// to V3 by the shared rule (v3_upgrade.js). Everything replaced or removed is backed up first by the server
// (<install>/.sovereign/workflow-backups/<run>/). Planning: upgrade.js; writing: upgrade.py.
import { app } from "../../scripts/app.js";
import { STANDARD } from "./compose.js";
import ENGINES from "./engines.js";
import { engineChoices, listWorkflows, post, readWorkflow, slotChoices } from "./queue_common.js";
import { button, element, ensureStyle, field, table, title, toggleSwitch } from "./st_ui.js";
import { planUpgrade, upgradeFolders, upgradeRequest, upgradeSources } from "./upgrade.js";
import { V3 } from "./v3_upgrade.js";

const TAB = "ST Upgrade";
const ACTIONS = { "in place": "replace in place", move: "move to engine folder", create: "new copy", replace: "replace (backed up)",
  conflict: "skip" };

function render(root) {
  ensureStyle();
  const inputStyle = "width:100%;background:var(--comfy-input-bg);color:var(--input-text);border:1px solid var(--border-color)";
  const folder = element("select", { size: 10, style: inputStyle });
  const { input: deep, row: deepRow } = toggleSwitch("Include subfolders", true);
  const { input: own, row: ownRow } = toggleSwitch("Its own engine (standard template)", true, { title: "Rebuild it on "
    + "its own engine's standard template: Qwen in place; another engine moved into its engine folder (9_Heroes/firered/) "
    + "as the generated layout keeps it." });
  const engines = element("div", { style: "display:flex;flex-wrap:wrap;gap:8px" });
  const { input: replace, row: replaceRow } = toggleSwitch("Replace copies already there (backed up first)", false,
    { title: "Otherwise a copy already there is left alone and reported" });
  const version = element("select", { style: inputStyle }, (ENGINES.active ?? [ENGINES.baseline]).map((v) => element("option",
    { value: v, textContent: v === ENGINES.baseline ? `${v} (current baseline)` : v })));
  version.value = ENGINES.baseline;
  const preview = button("Preview");
  const apply = button("Upgrade", "primary");
  const status = element("div", { style: "white-space:pre-wrap;margin-top:6px" });
  const result = element("div", {});
  apply.disabled = true;
  root.replaceChildren(element("div", { style: "padding:8px;display:flex;flex-direction:column;gap:4px;font-size:13px" }, [
    title("Upgrade hand-made workflows to the current templates."),
    element("div", { style: "opacity:.8;font-size:12px", textContent: "Prompts, image, denoise and output naming are kept; "
      + "the engine is told from each workflow's model. _raw and _templates are never touched." }),
    field("Folder", folder),
    deepRow,
    ownRow,
    element("div", { style: "margin:6px 0" }, [element("div", { textContent: "Also make copies for",
      style: "opacity:.8;font-size:12px" }), engines]),
    replaceRow,
    element("div", { title: `${V3} adds ST Prompt (the prompt, moved unchanged) and ST Adaptations (set to use the prompt `
      + "as written) in front of the engine's prompt; the preview lists the options each prompt already holds. A workflow "
      + "already V3 stays V3." }, [field("Template version", version)]),
    element("div", { style: "display:flex;gap:6px;margin-top:6px" }, [preview, apply]),
    status, result]));

  let paths = [];
  let choices = null;
  let catalogue;
  let planned = null;
  const templates = {};

  const opts = () => ({ own: own.checked, replace: replace.checked, version: version.value, catalogue,
    engines: [...engines.querySelectorAll("input:checked")].map((c) => c.value) });
  const stale = () => { planned = null; apply.disabled = true; };
  [folder, deep, own, replace, version].forEach((c) => { c.onchange = stale; });
  engines.onchange = stale;

  async function makePlan() {
    if (!choices?.megapixels) throw new Error("This install has no engine choices yet (deploy publishes them).");
    if (!folder.value) throw new Error("Pick a folder.");
    const list = upgradeSources(paths, folder.value, deep.checked);
    if (!list.length) throw new Error("No hand-made workflows in that folder.");
    if (version.value === V3 && catalogue === undefined) catalogue = await slotChoices();
    status.textContent = `Reading ${list.length} workflow(s)...`;
    const sources = await Promise.all(list.map(async (path) => ({ path, workflow: await readWorkflow(path).catch(() => null) })));
    let { plan, needed } = planUpgrade(sources, templates, choices, opts(), paths);
    if (needed.length) {
      await Promise.all(needed.map(async (t) => { templates[t] = await readWorkflow(t).catch(() => null); }));
      const missing = needed.filter((t) => !templates[t]);
      if (missing.length) throw new Error(`Missing template(s): ${missing.join(", ")} (deploy --templates copies them).`);
      ({ plan } = planUpgrade(sources, templates, choices, opts(), paths));
    }
    return plan;
  }

  function show(plan) {
    const rows = plan.flatMap((s) => (s.error ? [[s.path, s.from ?? "?", "", "skip", s.error]]
      : s.rows.map((r) => [s.path, s.from, r.path === s.path ? "(same file)" : r.path, ACTIONS[r.action] ?? r.action, r.reason])));
    const count = (a) => plan.flatMap((s) => s.rows).filter((r) => r.action === a).length;
    const skipped = plan.filter((s) => s.error).length + count("conflict");
    status.textContent = `${plan.length} workflow(s): ${count("in place")} in place, ${count("move")} moved, `
      + `${count("create")} new copies, ${count("replace")} replaced, ${skipped} skipped.`;
    result.replaceChildren(table(["Workflow", "Engine", "Writes to", "Action", "Why"], rows));
  }

  preview.onclick = async () => {
    stale();
    result.replaceChildren();
    try {
      planned = await makePlan();
      show(planned);
      apply.disabled = !planned.some((s) => upgradeRequest(s).writes.length);
    } catch (e) { status.textContent = String(e.message ?? e); }
  };

  apply.onclick = async () => {
    if (!planned) return;
    const requests = planned.map((s) => ({ path: s.path, ...upgradeRequest(s) })).filter((r) => r.writes.length);
    const writes = requests.reduce((n, r) => n + r.writes.length, 0);
    const moves = requests.filter((r) => r.removes.length).length;
    if (!window.confirm(`Upgrade ${requests.length} workflow(s): write ${writes} file(s), move ${moves} into engine folders?\n`
        + "Every file replaced or moved is backed up first. Close any of these workflows open in a tab without saving, "
        + "or saving it later overwrites the upgrade.")) return;
    apply.disabled = preview.disabled = true;
    const failed = [];
    let backups = "";
    for (const [i, r] of requests.entries()) {
      status.textContent = `Upgrading ${i + 1} of ${requests.length}\n${r.path}`;
      try {
        const done = await post("/sovereign/upgrade", { writes: r.writes, removes: r.removes });
        backups = done.backupFolder || backups;
      } catch (e) { failed.push(`${r.path}: ${e.message ?? e}`); }
    }
    planned = null;
    paths = await listWorkflows().catch(() => paths);
    await app.extensionManager.workflow?.syncWorkflows?.().catch?.(() => {});
    status.textContent = `Upgraded ${requests.length - failed.length} of ${requests.length} workflow(s).`
      + (backups ? `\nBackups: ${backups}` : "") + (failed.length ? `\nFailed:\n  ${failed.join("\n  ")}` : "");
    preview.disabled = false;
  };

  Promise.all([listWorkflows(), engineChoices()]).then(([workflowPaths, engineChoice]) => {
    paths = workflowPaths;
    choices = engineChoice;
    folder.replaceChildren(...upgradeFolders(paths).map((f) => element("option", { value: f, textContent: f })));
    const offered = [STANDARD, ...Object.keys(choices?.compose ?? {})];
    engines.replaceChildren(...offered.map((e) => element("label", {}, [
      element("input", { type: "checkbox", value: e }), ` ${choices?.engines?.[e]?.label ?? e}`])));
    if (!choices) status.textContent = "This install has no engine choices yet (deploy publishes them).";
  }).catch((e) => { status.textContent = `Could not read the workspace: ${e.message ?? e}`; });
}

app.registerExtension({
  name: "Sovereign.Upgrade",
  setup() {
    app.extensionManager.registerSidebarTab({
      id: "sovereign-upgrade",
      icon: "pi pi-sync",
      title: TAB,
      tooltip: "Sovereign upgrade: rebuild hand-made workflows on the current templates, with engine copies",
      type: "custom",
      render: render,
    });
  },
});
