// ST Adaptations: each option's drop-down shows "group › name" and, when the node names a set (its own `set` widget,
// else the workflow's extra.st_set stamp), offers that set's choices first-class while keeping any saved value. Pure
// logic (no ComfyUI imports) so it is tested with plain Node.
import { setStamp } from "./workflow_stamps.js";

export const USE_CURRENT = "Use current";
export const NONE = "None";
export const SLOTS = ["pose"];

// The published group label (st-slot-choices.json groups, data not code); a group the catalogue does not label shows
// as its folder id.
export function groupLabel(catalogue, slot, group) {
  if (!group) return "";
  return catalogue?.groups?.[slot]?.find((g) => g.id === group)?.label ?? group;
}

export function choiceLabel(catalogue, slot, value) {
  if (value === USE_CURRENT || value === NONE) return value;
  const choice = catalogue?.choices?.[slot]?.find((c) => c.id === value);
  if (!choice) return value;
  const group = groupLabel(catalogue, slot, choice.group);
  return group ? `${group} › ${choice.name ?? value}` : (choice.name ?? value);
}

// The values the picker offers: Use current, None where omittable, then the set's choices in library order (the whole
// library when the set is blank or unknown). The saved value always stays offered.
export function optionValues(catalogue, slot, set, current) {
  const all = catalogue?.choices?.[slot] ?? [];
  const named = (set && catalogue?.sets?.[set]?.[slot]) || null;
  const ids = (named ? all.filter((c) => named.includes(c.id)) : all).map((c) => c.id);
  const head = [USE_CURRENT, ...(catalogue?.slots?.[slot]?.omittable ? [NONE] : [])];
  const values = [...head, ...ids];
  if (current && !values.includes(current)) values.push(current);
  return values;
}

export function attachAdaptations(node, catalogue) {
  if (!node?.widgets || node.__stAdaptations) return null;
  const set = node.widgets.find((w) => w.name === "set");
  const refresh = () => {
    for (const slot of SLOTS) {
      const widget = node.widgets.find((w) => w.name === slot);
      if (!widget?.options) continue;
      widget.options.getOptionLabel = (value) => choiceLabel(catalogue, slot, value);
      widget.options.values = optionValues(catalogue, slot, String(set?.value ?? "").trim() || setStamp(node.graph),
        widget.value);
    }
    node.setDirtyCanvas?.(true, true);
  };
  if (set) {
    const original = set.callback;
    set.callback = function (...args) {
      const result = original?.apply(this, args);
      refresh();
      return result;
    };
  }
  refresh();
  node.__stAdaptations = { refresh };
  return node.__stAdaptations;
}
