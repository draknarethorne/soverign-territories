// ST Queue's Adaptations (docs/design/st-comfyui-panels.md "Panels"): what each option asks for, the jobs one workflow
// graph expands into, and the ST Adaptations widgets set in each job. Pure (no ComfyUI imports), tested with plain Node.
import { NONE, SLOTS, USE_CURRENT, choiceLabel, optionValues } from "./adaptations.js";
import { SWAP_WIDGETS, promptNodes, swapValues } from "./prompt_link.js";
import { workflowSet } from "./workflow_stamps.js";

// An option's setting in the panel: "workflow" keeps each workflow's own saved choice (the default), "current" forces
// the prompt's own text, "all" runs every choice the workflow's set offers, "pick" runs the chosen ids.
export const MODES = ["workflow", "current", "all", "pick"];
export const WORKFLOW = "Use workflow setting";

export const optionLabel = (catalogue, slot) => catalogue?.slots?.[slot]?.label ?? slot;
// "poses", but "lighting": an option named by a mass noun in -ing takes no s.
export const optionPlural = (catalogue, slot) => {
  const word = optionLabel(catalogue, slot).toLowerCase();
  return word.endsWith("ing") ? word : `${word}s`;
};
export const allLabel = (catalogue, slot) => `(all ${optionPlural(catalogue, slot)})`;
export const modeLabels = (catalogue, slot) => ({ workflow: WORKFLOW, current: USE_CURRENT,
  all: allLabel(catalogue, slot), pick: "Choose ..." });

// Every choice an option can be given in the panel, across sets, in library order.
export const allChoices = (catalogue, slot) => (catalogue?.choices?.[slot] ?? []).map((c) => c.id);

// Options a job applies through ST Adaptations' override field until their group node has a widget: plain text
// only. Wearing and Footwear wait for the Wardrobe node (colour tokens and footwear defaults need the node).
export const OVERRIDE_SLOTS = ["lighting"];

// The options the panel offers: the swappable slots the catalogue publishes that a job can apply (the node's own
// SLOTS, and OVERRIDE_SLOTS through the override field), in the catalogue's order; SLOTS when there is no catalogue.
export const panelSlots = (catalogue) => (catalogue?.slots
  ? Object.keys(catalogue.slots).filter((slot) => catalogue.slots[slot]?.swappable !== false
    && (SLOTS.includes(slot) || OVERRIDE_SLOTS.includes(slot)))
  : SLOTS);

const settingOf = (selection, slot) => {
  const s = selection?.options?.[slot];
  return MODES.includes(s?.mode) ? s : { mode: "workflow", picks: [] };
};

// True when Adaptations is on and at least one option asks for something other than the workflow's own choice.
export const asksForChoices = (selection) => Boolean(selection?.on)
  && Object.keys(selection?.options ?? {}).some((slot) => settingOf(selection, slot).mode !== "workflow");

// The pop-up's tabs: [{id, label, slots}] in first-seen order. A slot's group is the catalogue's slots[slot].group
// (a label, or {id, label}); a slot without one is a tab of its own under its option label.
export function slotGroups(catalogue, slots = panelSlots(catalogue)) {
  const tabs = [];
  for (const slot of slots) {
    const g = catalogue?.slots?.[slot]?.group;
    const id = (typeof g === "object" ? g?.id : g) || slot;
    const label = (typeof g === "object" ? g?.label : g) || (g ? id : optionLabel(catalogue, slot));
    const tab = tabs.find((t) => t.id === id);
    if (tab) tab.slots.push(slot);
    else tabs.push({ id, label, slots: [slot] });
  }
  return tabs;
}

// What the selection asks, for the panel's summary and the pop-up's footer: {lines, perWorkflow, problems}. lines
// name each changed option ("Pose: Kneeling, Running"); perWorkflow is the jobs each workflow with ST Adaptations
// expands into, or null when an "all" option makes it depend on the workflow's set (upTo then bounds it);
// problems lists options set to Choose with nothing chosen (they would queue nothing).
export function selectionSummary(selection, catalogue, { shown = 3 } = {}) {
  const lines = [];
  const problems = [];
  let perWorkflow = 1;
  let upTo = 1;
  for (const slot of panelSlots(catalogue)) {
    const s = settingOf(selection, slot);
    const label = optionLabel(catalogue, slot);
    if (s.mode === "workflow") continue;
    if (s.mode === "current") lines.push(`${label}: ${USE_CURRENT}`);
    if (s.mode === "all") {
      const n = allChoices(catalogue, slot).length;
      lines.push(`${label}: all in each workflow's set (up to ${n})`);
      perWorkflow = null;
      upTo *= n;
    }
    if (s.mode === "pick") {
      const picks = [...new Set(s.picks ?? [])];
      if (!picks.length) problems.push(`${label}: Choose is set but nothing is chosen.`);
      const names = picks.slice(0, shown).map((id) => catalogue?.choices?.[slot]?.find((c) => c.id === id)?.name ?? id);
      lines.push(`${label}: ${names.join(", ")}${picks.length > shown ? ` and ${picks.length - shown} more` : ""}`
        .replace(/: $/, ": (none chosen)"));
      if (perWorkflow !== null) perWorkflow *= picks.length;
      upTo *= picks.length;
    }
  }
  return { lines, perWorkflow, upTo, problems };
}

// The panel's line items under one option, one per chosen thing: [{id, label}]. id is the choice's id for picks (so
// the line can remove it), null for the single line of Use current or all; the workflow's own setting lists nothing.
export function slotItems(setting, catalogue, slot) {
  const mode = MODES.includes(setting?.mode) ? setting.mode : "workflow";
  if (mode === "current") return [{ id: null, label: USE_CURRENT }];
  if (mode === "all") return [{ id: null, label: `${allLabel(catalogue, slot)} in each workflow's set` }];
  if (mode === "pick") return [...new Set(setting.picks ?? [])].map((id) => ({ id, label: choiceLabel(catalogue, slot, id) }));
  return [];
}

// The values one option takes in a graph's jobs: [undefined] keeps the workflow's own; otherwise one job per value.
export function slotValues(setting, catalogue, slot, set) {
  if (setting.mode === "current") return [USE_CURRENT];
  if (setting.mode === "all") return optionValues(catalogue, slot, set, null).filter((v) => v !== USE_CURRENT && v !== NONE);
  if (setting.mode === "pick") return [...new Set(setting.picks ?? [])];
  return [undefined];
}

// The jobs one graph expands into: {variants: [{values, label}], unchanged}. values null: queued as saved. A graph
// without ST Adaptations gives one job as saved, and unchanged says a choice was asked that it cannot take.
export function graphVariants(graph, selection, catalogue) {
  const asked = asksForChoices(selection);
  if (!asked) return { variants: [{ values: null, label: "" }], unchanged: false };
  if (!promptNodes(graph).swap) return { variants: [{ values: null, label: "" }], unchanged: true };
  const set = workflowSet(graph);
  let variants = [{}];
  for (const slot of panelSlots(catalogue)) {
    const values = slotValues(settingOf(selection, slot), catalogue, slot, set);
    variants = variants.flatMap((v) => values.map((value) => (value === undefined ? v : { ...v, [slot]: value })));
  }
  return {
    variants: variants.map((values) => ({
      values: Object.keys(values).length ? values : null,
      label: Object.entries(values).map(([slot, v]) => `${optionLabel(catalogue, slot)}: ${choiceLabel(catalogue, slot, v)}`)
        .join(", "),
    })),
    unchanged: false,
  };
}

// The override text with one slot's lines replaced: its registered keyword lines dropped, then, for a choice, each
// of the choice's lines written as "Keyword: text" (Use current leaves the prompt's own lines).
export function overrideWith(override, catalogue, slot, value) {
  const lines = catalogue?.slots?.[slot]?.lines ?? [];
  const keywords = new Set(lines.flatMap((ln) => [ln.keyword, ...(ln.legacy ?? [])]));
  const kept = String(override ?? "").split(/\r?\n/)
    .filter((raw) => raw.trim() && !keywords.has(raw.trim().split(":")[0].trim()));
  const choice = value === USE_CURRENT ? null : catalogue?.choices?.[slot]?.find((c) => c.id === value);
  const added = choice ? lines.filter((ln) => choice.lines?.[ln.key]).map((ln) => `${ln.keyword}: ${choice.lines[ln.key]}`) : [];
  return [...kept, ...added].join("\n");
}

// Sets the job's ST Adaptations widgets (switched on, each option's value); returns the graph. An option without a
// widget of its own (Lighting, until its group node) is written into the override field from the catalogue.
export function applyVariant(graph, values, catalogue = null) {
  if (!values) return graph;
  const node = promptNodes(graph).swap;
  if (!node) return graph;
  const current = swapValues(graph);
  const at = SWAP_WIDGETS.indexOf("override");
  for (const [slot, value] of Object.entries(values)) {
    if (SWAP_WIDGETS.includes(slot)) current[SWAP_WIDGETS.indexOf(slot)] = value;
    else current[at] = overrideWith(current[at], catalogue, slot, value);
  }
  current[SWAP_WIDGETS.indexOf("adaptations")] = true;
  node.widgets_values = current;
  return graph;
}

// Each job's entries for the queue: [{key, job, values}], keyed "<job key> [Pose: ...]" when a job has several or a
// labelled variant; unchanged lists the job keys that run as saved although a choice was asked, or that are left out
// when the selection's `only` is set (only workflows that can take the choices). A job whose graph is null (it could
// not be built) keeps one entry, so queueing reports why.
export function expandJobs(jobs, keys, graphs, selection, catalogue) {
  const entries = [];
  const unchanged = [];
  jobs.forEach((job, i) => {
    const { variants, unchanged: same } = graphs[i] ? graphVariants(graphs[i], selection, catalogue)
      : { variants: [{ values: null, label: "" }], unchanged: false };
    if (same) unchanged.push(keys[i]);
    if (same && selection?.only) return;
    for (const v of variants) entries.push({ key: v.label ? `${keys[i]} [${v.label}]` : keys[i], job, values: v.values });
  });
  return { entries, unchanged };
}
