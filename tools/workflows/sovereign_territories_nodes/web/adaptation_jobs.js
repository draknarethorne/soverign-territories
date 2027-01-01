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
export const allLabel = (catalogue, slot) => `(all ${optionLabel(catalogue, slot).toLowerCase()}s)`;
export const modeLabels = (catalogue, slot) => ({ workflow: WORKFLOW, current: USE_CURRENT,
  all: allLabel(catalogue, slot), pick: "Choose ..." });

// Every choice an option can be given in the panel, across sets, in library order.
export const allChoices = (catalogue, slot) => (catalogue?.choices?.[slot] ?? []).map((c) => c.id);

const settingOf = (selection, slot) => {
  const s = selection?.options?.[slot];
  return MODES.includes(s?.mode) ? s : { mode: "workflow", picks: [] };
};

// True when Adaptations is on and at least one option asks for something other than the workflow's own choice.
export const asksForChoices = (selection) => Boolean(selection?.on)
  && SLOTS.some((slot) => settingOf(selection, slot).mode !== "workflow");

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
  for (const slot of SLOTS) {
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

// Sets the job's ST Adaptations widgets (switched on, each option's value); returns the graph.
export function applyVariant(graph, values) {
  if (!values) return graph;
  const node = promptNodes(graph).swap;
  if (!node) return graph;
  const current = swapValues(graph);
  for (const [slot, value] of Object.entries(values)) current[SWAP_WIDGETS.indexOf(slot)] = value;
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
