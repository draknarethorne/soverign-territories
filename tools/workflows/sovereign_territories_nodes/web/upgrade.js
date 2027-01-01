// ST Upgrade planning (NT10): which hand-made workflows a folder holds and what upgrading each to the chosen engines
// writes, moves or skips. Pure (no ComfyUI imports) so it can be tested with plain Node; upgrade_panel.js reads the
// files and posts the plan to /sovereign/upgrade (upgrade.py), which backs up everything it replaces or removes.
import { graphEngine, isTextWorkflow, prefixNote, renameOldNodes, STANDARD, STANDARD_LABEL, upgradeActions, upgradeTemplate,
  upgradeWorkflow } from "./compose.js";
import { upgradeToV3, V3 } from "./v3_upgrade.js";

// Never upgraded: downloaded originals, deploy's templates and archives (upgrade.py refuses them too).
const PROTECTED = ["_raw", "_templates", "_archive"];
const handMade = (path) => {
  const top = path.split("/")[0].toLowerCase();
  return path.includes("/") && top.startsWith("_") && !PROTECTED.includes(top) && path.endsWith(".json");
};

// The folders of hand-made workflows, every level, for the folder list.
export function upgradeFolders(paths) {
  const folders = new Set();
  for (const path of paths.filter(handMade)) {
    const parts = path.split("/").slice(0, -1);
    for (let i = 1; i <= parts.length; i += 1) folders.add(parts.slice(0, i).join("/"));
  }
  return [...folders].sort();
}

// The hand-made workflows in `folder`, and in its subfolders when `deep`.
export function upgradeSources(paths, folder, deep = true) {
  const prefix = `${folder}/`;
  return paths.filter((p) => handMade(p) && p.startsWith(prefix) && (deep || !p.slice(prefix.length).includes("/"))).sort();
}

// The rule upgradeWorkflow takes for an engine: Qwen's is its name word alone, another engine's its published rule.
const ruleFor = (engine, choices) => (engine === STANDARD ? { label: STANDARD_LABEL } : choices.compose?.[engine] ?? null);

// A rebuilt workflow brought to the chosen version: V3 adds ST Prompt and ST Adaptations by the shared rule
// (v3_upgrade.js, as v2_workflows.py --version V3 does); any other choice, the baseline, leaves it as rebuilt (a V3 source
// stays V3: composeWorkflow carries its prompt nodes). Throws naming why it cannot.
function toVersion(wf, version, catalogue) {
  if (version !== V3) return { wf, note: "" };
  const r = upgradeToV3(wf, catalogue ?? null);
  if (r.error) throw new Error(`not upgradable to V3: ${r.error}`);
  const options = r.slots.map((s) => `${s.slot} (${s.lines.join(", ")})`).join(", ") || "none found";
  return { wf: r.workflow, note: r.changed ? `V3: ST Prompt and ST Adaptations added; options ${options}` : "" };
}

// The upgrade plan: one entry per source {path, from, rows: [{engine, path, action, reason, template, workflow?}],
// error} for sources [{path, workflow}] (workflow null when unreadable), templates {path: graph} read so far,
// opts {own (its own engine, rebuilt on the standard template), engines (more engines to make copies for), replace
// (existing copies, backed up), version (the template version: "V3" adds the prompt nodes; default the baseline),
// catalogue (the published ST Adaptations catalogue, for the V3 options note)}. A target taken by an earlier source of
// the same plan is a conflict too. needed() lists template paths still to read; plan again once they are in `templates`.
export function planUpgrade(sources, templates, choices, opts, paths) {
  const known = new Set(paths);
  const claimed = new Set();
  const needed = new Set();
  const plan = sources.map(({ path, workflow: saved }) => {
    if (!saved) return { path, from: null, rows: [], error: "cannot read it" };
    const workflow = renameOldNodes(saved);  // an early V2 saved under the old POC node names (SC16a)
    const text = isTextWorkflow(workflow);
    const from = graphEngine(workflow, choices.engines);
    if (!from) return { path, from, rows: [], error: "no known engine model in it (workspaces.json engines.<engine>.models)" };
    const targets = [...new Set([...(opts.own ? [from] : []), ...opts.engines])];
    if (!targets.length) return { path, from, rows: [], error: "no engine ticked" };
    const rows = upgradeActions(path, from, targets, choices.engines, (p) => known.has(p) || claimed.has(p), opts.replace)
      .map((row) => {
        if (row.action === "conflict") return row;
        if (text && row.engine !== from) {
          return { ...row, action: "conflict", reason: "a text-to-image workflow is upgraded in place only (its own engine)" };
        }
        if (claimed.has(row.path)) return { ...row, action: "conflict", reason: "another workflow above upgrades to it" };
        const rule = ruleFor(row.engine, choices);
        const template = rule && upgradeTemplate(path, row.engine, choices, text);
        if (!template) return { ...row, action: "conflict", reason: `no ${row.engine} template is published` };
        if (!templates[template]) {
          needed.add(template);
          return { ...row, template };
        }
        try {
          const built = upgradeWorkflow(workflow, templates[template], path, row.engine, rule, choices.megapixels,
            choices.engines);
          const { wf, note } = toVersion(built, opts.version, opts.catalogue);
          return { ...row, template, workflow: wf, reason: [row.reason, prefixNote(workflow), note].filter(Boolean).join("; ") };
        } catch (e) {
          return { ...row, template, action: "conflict", reason: String(e.message ?? e) };
        }
      });
    rows.filter((r) => r.action !== "conflict").forEach((r) => claimed.add(r.path));
    return { path, from, rows, error: "" };
  });
  return { plan, needed: [...needed] };
}

// What to post for one source: its writes, and the source itself to move away when its own engine's copy lives
// elsewhere now (and no other copy takes its place).
export function upgradeRequest(entry) {
  const rows = entry.rows.filter((r) => r.workflow && r.action !== "conflict");
  const moved = rows.some((r) => r.action === "move") && !rows.some((r) => r.path === entry.path);
  return { writes: rows.map((r) => ({ path: r.path, workflow: r.workflow })), removes: moved ? [entry.path] : [] };
}
