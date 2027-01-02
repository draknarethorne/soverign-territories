// ST Queue's Adaptations row (docs/design/st-comfyui-panels.md "Pop-up pickers and adaptation groups"): the switch,
// a summary of what is chosen and Choose…, which opens a pop-up with a tab per group. Each option there has its
// setting (adaptation_jobs.js MODES) and, for Choose, a filterable list of the catalogue's choices. state is the
// panel memory's {on, only, options}, changed in place (on Done) so the selections survive switching sidebar tabs.
import { SLOTS, groupLabel } from "./adaptations.js";
import { MODES, allChoices, modeLabels, optionLabel, selectionSummary, slotGroups } from "./adaptation_jobs.js";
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
  const list = checkList({ items, picked, placeholder: `Filter ${optionLabel(catalogue, slot).toLowerCase()}s`,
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

// Opens the pop-up on a copy of the options; Done writes them back (and switches Adaptations on when an option
// changes something). tab: the group to open on.
export function chooseAdaptations(state, catalogue, { tab = null, onDone = () => {} } = {}) {
  const draft = copyOptions(state.options);
  for (const slot of SLOTS) draft[slot] ??= { mode: "workflow", picks: [] };
  const groups = slotGroups(catalogue);
  let current = groups.find((g) => g.id === tab) ?? groups[0];
  const tabs = element("div", { className: "st-tabs", role: "tablist" });
  const page = element("div", { style: "display:flex;flex-direction:column;gap:12px" });
  const foot = element("span");
  const changed = () => {
    const { text, warn } = countText({ options: draft }, catalogue);
    foot.textContent = text;
    foot.className = warn ? "st-warn" : "";
    for (const b of tabs.children) {
      const g = groups.find((x) => x.id === b.dataset.group);
      const n = g.slots.filter((slot) => draft[slot].mode !== "workflow").length;
      b.textContent = n ? `${g.label} (${n})` : g.label;
    }
  };
  const showTab = () => {
    for (const b of tabs.children) b.classList.toggle("on", b.dataset.group === current.id);
    page.replaceChildren(...current.slots.map((slot) => optionSection(catalogue, slot, draft[slot], changed)));
  };
  tabs.append(...groups.map((g) => {
    const b = element("button", { className: "st-tab", role: "tab" });
    b.dataset.group = g.id;
    b.onclick = () => { current = g; showTab(); };
    return b;
  }));
  showTab();
  changed();
  openDialog({
    title: "Adaptations",
    width: 760,
    body: element("div", { style: "display:flex;flex-direction:column;gap:10px" }, [tabs, page]),
    footer: foot,
    onDone: () => {
      state.options = draft;
      if (SLOTS.some((slot) => draft[slot].mode !== "workflow")) state.on = true;
      onDone();
    },
  });
}

export function adaptationsControls(state) {
  const { input: toggle, row: toggleRow } = toggleSwitch("Adaptations", state.on,
    { title: "Off (Use current prompt): queue each prompt as saved. On: change the options chosen with Choose…" });
  state.only ??= true;
  const { input: onlyToggle, row: onlyRow } = toggleSwitch("Only workflows with ST Adaptations", state.only,
    { title: "On: leave out workflows that cannot take the chosen options (no ST Adaptations node). "
      + "Off: queue them as saved too." });
  onlyToggle.onchange = () => { state.only = onlyToggle.checked; };
  const choose = button("Choose…");
  choose.title = "Choose each option's setting and choices in a pop-up";
  const text = element("div", { className: "st-summary-text" });
  const details = element("div", { style: "display:flex;flex-direction:column;gap:4px;padding-left:12px" }, [text, onlyRow]);
  const root = element("div", { style: "margin:6px 0;display:flex;flex-direction:column;gap:4px" }, [
    element("div", { className: "st-summary" }, [toggleRow, element("span", { style: "flex:1" }), choose]), details]);
  let catalogue = null;

  const draw = () => {
    toggle.checked = state.on;
    choose.disabled = !catalogue;
    details.style.display = state.on || !catalogue ? "" : "none";
    onlyRow.style.display = state.on && catalogue ? "" : "none";
    if (!catalogue) {
      text.textContent = "This install has no published choices yet (comfy-nodes --apply writes them).";
      text.className = "st-summary-text";
      return;
    }
    const { lines, perWorkflow, upTo, problems } = selectionSummary(state, catalogue);
    text.className = `st-summary-text${problems.length ? " st-warn" : ""}`;
    text.textContent = !lines.length ? "On, but every option uses each workflow's own setting. Choose… to change one."
      : `${lines.join("\n")}\n${problems.length ? problems.join("\n")
        : perWorkflow === null ? `Up to ${upTo} job(s) per workflow, by its set.` : `${perWorkflow} job(s) per workflow.`}`;
  };
  toggle.onchange = () => { state.on = toggle.checked; draw(); };
  choose.onclick = () => chooseAdaptations(state, catalogue, { onDone: draw });
  draw();
  return { root, load: (published) => { catalogue = published; draw(); } };
}
