// A checkbox list for the ST pop-ups (st_dialog.js): a filter box, All / None for what is shown, a count, and the
// items under group headings. The pure helpers (filterItems, groupItems) are tested with plain Node.
import { button, element, toggleSwitch } from "./st_ui.js";

// Items whose label, group or id holds every word of the query (case-insensitive); a blank query keeps all. With
// only (a Set), just the items in it.
export function filterItems(items, query, only = null) {
  const words = String(query ?? "").toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length && !only) return items;
  return items.filter((item) => {
    if (only && !only.has(item.id)) return false;
    const text = `${item.label ?? ""} ${item.group ?? ""} ${item.id}`.toLowerCase();
    return words.every((w) => text.includes(w));
  });
}

// [{group, items}] in the order the groups first appear; items without a group come under "".
export function groupItems(items) {
  const groups = new Map();
  for (const item of items) {
    const key = item.group ?? "";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item);
  }
  return [...groups].map(([group, list]) => ({ group, items: list }));
}

// items: [{id, label, group?}]; picked: a Set changed in place; onChange(picked) after every change.
// Returns { root, refresh } (refresh redraws, e.g. after picked was changed from outside).
export function checkList({ items, picked, onChange = () => {}, height = 420, placeholder = "Filter" }) {
  const filter = element("input", { type: "search", placeholder, className: "st-input", style: "flex:1" });
  const all = button("All");
  const none = button("None");
  const count = element("span", { style: "opacity:.8;white-space:nowrap" });
  const { input: onlyChosen, row: onlyRow } = toggleSwitch("Show only chosen", false);
  const cols = element("div", { className: "st-checklist-cols" });
  const list = element("div", { className: "st-checklist", style: `max-height:${height}px` }, [cols]);
  const shown = () => filterItems(items, filter.value, onlyChosen.checked ? picked : null);
  const changed = () => {
    count.textContent = `${picked.size} of ${items.length} chosen`;
    onChange(picked);
  };
  const draw = () => {
    const groups = groupItems(shown());
    cols.replaceChildren(...(groups.length ? groups.flatMap(({ group, items: members }) => [
      ...(group ? [element("div", { className: "st-checklist-group", textContent: group })] : []),
      ...members.map((item) => {
        const box = element("input", { type: "checkbox", checked: picked.has(item.id) });
        box.onchange = () => {
          if (box.checked) picked.add(item.id); else picked.delete(item.id);
          changed();
        };
        return element("label", { className: "st-checklist-item", title: item.id }, [box, ` ${item.label ?? item.id}`]);
      }),
    ]) : [element("div", { style: "opacity:.7;padding:6px", textContent: onlyChosen.checked && !picked.size
      ? "Nothing is chosen yet." : "Nothing matches the filter." })]));
    count.textContent = `${picked.size} of ${items.length} chosen`;
  };
  const setShown = (on) => {
    for (const item of shown()) { if (on) picked.add(item.id); else picked.delete(item.id); }
    draw();
    changed();
  };
  all.title = "Choose every item shown (the filter narrows it)";
  none.title = "Clear every item shown";
  all.onclick = () => setShown(true);
  none.onclick = () => setShown(false);
  filter.oninput = draw;
  onlyChosen.onchange = draw;
  draw();
  const root = element("div", { style: "display:flex;flex-direction:column;gap:6px" }, [
    element("div", { style: "display:flex;gap:6px;align-items:center" }, [filter, all, none, onlyRow, count]), list]);
  return { root, refresh: draw };
}
