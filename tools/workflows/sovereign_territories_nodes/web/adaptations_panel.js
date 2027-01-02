// ST Queue's Adaptations row (docs/design/st-comfyui-panels.md "Pop-up pickers and adaptation groups"): the switch,
// a tile per group and, in it, a row per option with its own Choose… pop-up and each chosen thing on a line of its
// own. The pop-up has the option's setting (adaptation_jobs.js MODES) and, for Choose, a filterable list. state is the
// panel memory's {on, only, options}, changed in place (on Done) so the selections survive switching sidebar tabs.
import { groupLabel } from "./adaptations.js";
import { MODES, modeLabels, optionLabel, optionPlural, selectionSummary, slotGroups, slotItems } from "./adaptation_jobs.js";
import { openDialog } from "./st_dialog.js";
import { checkList } from "./st_picker.js";
import { button, element, toggleSwitch } from "./st_ui.js";

const copyOptions = (options) => Object.fromEntries(Object.entries(options ?? {})
  .map(([slot, s]) => [slot, { mode: s.mode, picks: [...(s.picks ?? [])] }]));

// The pop-up's text under the lists: what each workflow expands into, and any option that would queue nothing.
function countText(selection, catalogue) {
  const { perWorkflow, upTo, problems, lines } = selectionSummary({ ...selection, on: true }, catalogue);
  if (problems.length) return { text: problems.join(" "), warn: true };
  if (!lines.length) return { text: "Every option uses each workflow's own setting: nothing changes.", warn: false };
  return { text: perWorkflow === null ? `Each workflow with ST Adaptations: up to ${upTo} job(s), by its set.`
    : `Each workflow with ST Adaptations: ${perWorkflow} job(s).`, warn: false };
}

// One option's section in the pop-up: its label, the setting as a segmented choice and, for Choose, the list.
function optionSection(catalogue, slot, setting, changed) {
  const labels = modeLabels(catalogue, slot);
  const seg = element("div", { className: "st-seg", role: "radiogroup", ariaLabel: optionLabel(catalogue, slot) });
  const picked = new Set(setting.picks);
  const items = (catalogue?.choices?.[slot] ?? []).map((c) => ({ id: c.id, label: c.name ?? c.id,
    group: groupLabel(catalogue, slot, c.group) }));
  const list = checkList({ items, picked, placeholder: `Filter ${optionPlural(catalogue, slot)}`,
    onChange: () => { setting.picks = [...picked]; changed(); } });
  const draw = () => {
    for (const b of seg.children) b.classList.toggle("on", b.dataset.mode === setting.mode);
    list.root.style.display = setting.mode === "pick" ? "" : "none";
  };
  seg.append(...MODES.map((mode) => {
    const b = element("button", { textContent: mode === "pick" ? "Choose" : labels[mode], role: "radio" });
    b.dataset.mode = mode;
    b.onclick = () => { setting.mode = mode; draw(); changed(); };
    return b;
  }));
  draw();
  return element("div", { style: "display:flex;flex-direction:column;gap:6px" }, [
    element("div", { style: "display:flex;gap:10px;align-items:center;flex-wrap:wrap" }, [
      element("span", { textContent: optionLabel(catalogue, slot), style: "font-weight:600;min-width:70px" }), seg]),
    list.root]);
}

// One option's pop-up (one pop-up per slot: you choose one thing at a time). It edits a copy of the option's setting;
// Done writes it back and switches Adaptations on when the option now changes something.
export function chooseSlot(state, catalogue, slot, { onDone = () => {} } = {}) {
  const setting = copyOptions({ [slot]: state.options?.[slot] ?? { mode: "workflow", picks: [] } })[slot];
  const foot = element("span");
  const changed = () => {
    const { text, warn } = countText({ options: { ...state.options, [slot]: setting } }, catalogue);
    foot.textContent = text;
    foot.className = warn ? "st-warn" : "";
  };
  const body = optionSection(catalogue, slot, setting, changed);
  changed();
  openDialog({
    title: optionLabel(catalogue, slot),
    width: 760,
    body,
    footer: foot,
    onDone: () => {
      state.options = { ...(state.options ?? {}), [slot]: setting };
      if (setting.mode !== "workflow") state.on = true;
      onDone();
    },
  });
}

// One line item under an option: its label and, for a pick, a remove button.
function itemLine(label, onRemove) {
  const line = element("div", { className: "st-item-line" }, [element("span", { textContent: label, title: label })]);
  if (onRemove) {
    const x = element("button", { className: "st-item-remove", textContent: "×", title: `Remove ${label}` });
    x.onclick = onRemove;
    line.append(x);
  }
  return line;
}

export function adaptationsControls(state) {
  const { input: toggle, row: toggleRow } = toggleSwitch("Adaptations", state.on,
    { title: "Off (Use current prompt): queue each prompt as saved. On: change the options chosen below." });
  state.only ??= true;
  state.options ??= {};
  const { input: onlyToggle, row: onlyRow } = toggleSwitch("Only workflows with ST Adaptations", state.only,
    { title: "On: leave out workflows that cannot take the chosen options (no ST Adaptations node). "
      + "Off: queue them as saved too." });
  onlyToggle.onchange = () => { state.only = onlyToggle.checked; };
  const tiles = element("div", { style: "display:flex;flex-direction:column;gap:6px" });
  const text = element("div", { className: "st-summary-text" });
  const details = element("div", { style: "display:flex;flex-direction:column;gap:6px;padding-left:12px" },
    [tiles, text, onlyRow]);
  const root = element("div", { style: "margin:6px 0;display:flex;flex-direction:column;gap:4px" }, [
    element("div", { className: "st-summary" }, [toggleRow]), details]);
  let catalogue = null;

  // One option's row in its group tile: label, current setting, Choose… and the line items under it.
  const slotRow = (slot) => {
    const setting = state.options[slot] ?? { mode: "workflow", picks: [] };
    const choose = button("Choose…");
    choose.title = `Choose the ${optionLabel(catalogue, slot).toLowerCase()} setting and choices in a pop-up`;
    choose.onclick = () => chooseSlot(state, catalogue, slot, { onDone: draw });
    const mode = setting.mode === "pick" ? `Chosen (${new Set(setting.picks ?? []).size})`
      : modeLabels(catalogue, slot)[setting.mode] ?? modeLabels(catalogue, slot).workflow;
    const items = slotItems(setting, catalogue, slot).map(({ id, label }) => itemLine(label, id === null ? null : () => {
      setting.picks = (setting.picks ?? []).filter((p) => p !== id);
      state.options[slot] = setting;
      draw();
    }));
    return element("div", { className: "st-slot" }, [
      element("div", { className: "st-slot-head" }, [
        element("span", { className: "st-slot-label", textContent: optionLabel(catalogue, slot) }),
        element("span", { className: "st-slot-mode", textContent: mode }), choose]),
      ...(items.length ? [element("div", { className: "st-item-lines" }, items)] : [])]);
  };

  const draw = () => {
    toggle.checked = state.on;
    details.style.display = state.on || !catalogue ? "" : "none";
    onlyRow.style.display = state.on && catalogue ? "" : "none";
    if (!catalogue) {
      tiles.replaceChildren();
      text.textContent = "This install has no published choices yet (comfy-nodes --apply writes them).";
      text.className = "st-summary-text";
      return;
    }
    tiles.replaceChildren(...slotGroups(catalogue).map((g) => element("div", { className: "st-group-tile" }, [
      ...(g.slots.length === 1 && g.label === optionLabel(catalogue, g.slots[0]) ? []
        : [element("div", { className: "st-group-title", textContent: g.label })]), ...g.slots.map(slotRow)])));
    const { lines, perWorkflow, upTo, problems } = selectionSummary(state, catalogue);
    text.className = `st-summary-text${problems.length ? " st-warn" : ""}`;
    text.textContent = problems.length ? problems.join("\n")
      : !lines.length ? "Every option uses each workflow's own setting. Choose… to change one."
        : perWorkflow === null ? `Up to ${upTo} job(s) per workflow, by its set.` : `${perWorkflow} job(s) per workflow.`;
  };
  toggle.onchange = () => { state.on = toggle.checked; draw(); };
  draw();
  return { root, load: (published) => { catalogue = published; draw(); } };
}
