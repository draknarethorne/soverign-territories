// ST Queue's Adaptations controls (docs/design/st-comfyui-panels.md "Panels"): the switch and, when it is on, each
// option's setting (adaptation_jobs.js MODES) with its choices. state is the panel memory's {on, options}, changed in
// place so the selections survive switching sidebar tabs. Choices come from the published st-slot-choices.json.
import { SLOTS, choiceLabel } from "./adaptations.js";
import { MODES, allChoices, modeLabels, optionLabel } from "./adaptation_jobs.js";
import { element, toggleSwitch } from "./st_ui.js";

export function adaptationsControls(state, inputStyle) {
  const { input: toggle, row: toggleRow } = toggleSwitch("Adaptations", state.on,
    { title: "Off (Use current prompt): queue each prompt as saved. On: change the options below." });
  const note = element("span", { style: "opacity:.8" });
  state.only ??= true;
  const { input: onlyToggle, row: onlyRow } = toggleSwitch("Only workflows with ST Adaptations", state.only,
    { title: "On: leave out workflows that cannot take the chosen options (no ST Adaptations node). "
      + "Off: queue them as saved too." });
  onlyToggle.onchange = () => { state.only = onlyToggle.checked; };
  const options = element("div", { style: "display:flex;flex-direction:column;gap:4px;padding-left:12px" });
  const root = element("div", { style: "margin:6px 0" }, [
    element("div", { style: "display:flex;gap:8px;align-items:center" }, [toggleRow, note]),
    options]);
  let catalogue = null;

  const showNote = () => {
    const changed = SLOTS.filter((slot) => (state.options[slot]?.mode ?? "workflow") !== "workflow").length;
    note.textContent = !state.on ? "Off: use current prompt"
      : catalogue ? `On (${changed} option(s) changed; the rest use each workflow's setting)`
        : "On, but this install has no published choices yet (comfy-nodes --apply writes them)";
  };
  const draw = () => {
    options.style.display = state.on ? "" : "none";
    options.replaceChildren(...(catalogue ? [onlyRow] : []), ...(catalogue ? SLOTS : []).map((slot) => {
      const setting = (state.options[slot] ??= { mode: "workflow", picks: [] });
      const labels = modeLabels(catalogue, slot);
      const mode = element("select", { style: inputStyle });
      mode.append(...MODES.map((m) => element("option", { value: m, textContent: labels[m] })));
      mode.value = setting.mode;
      const picks = element("select", { multiple: true, size: 8, style: inputStyle,
        title: "Ctrl+click for several: each choice is its own job for every workflow with this option." });
      picks.append(...allChoices(catalogue, slot).map((id) => element("option", { value: id,
        textContent: choiceLabel(catalogue, slot, id), selected: setting.picks.includes(id) })));
      picks.style.display = setting.mode === "pick" ? "" : "none";
      mode.onchange = () => {
        setting.mode = mode.value;
        picks.style.display = mode.value === "pick" ? "" : "none";
        showNote();
      };
      picks.onchange = () => { setting.picks = [...picks.selectedOptions].map((o) => o.value); };
      return element("div", {}, [element("div", { textContent: optionLabel(catalogue, slot), style: "opacity:.8;font-size:12px" }),
        mode, picks]);
    }));
    showNote();
  };
  toggle.onchange = () => {
    state.on = toggle.checked;
    draw();
  };
  draw();
  return { root, load: (published) => { catalogue = published; draw(); } };
}
