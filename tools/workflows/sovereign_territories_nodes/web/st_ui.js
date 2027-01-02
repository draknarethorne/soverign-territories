// Small DOM helpers shared by the ST sidebar tabs, with buttons that look like buttons in any ComfyUI theme.

const STYLE_ID = "st-ui-style";
const CSS = `
.st-btn{padding:4px 12px;border-radius:6px;border:1px solid var(--border-color,#555);cursor:pointer;
  background:var(--comfy-input-bg,#333);color:var(--input-text,#ddd);font-size:13px;line-height:1.4}
.st-btn:hover:not(:disabled){filter:brightness(1.25)}
.st-btn:disabled{opacity:.45;cursor:not-allowed}
.st-btn.primary{background:var(--p-primary-color,#3b82f6);border-color:var(--p-primary-color,#3b82f6);
  color:var(--p-primary-contrast-color,#fff);font-weight:600}
.st-btn.danger{border-color:#c0504d;color:#f08a87}
.st-table{border-collapse:collapse;width:100%;font-size:12px}
.st-table th,.st-table td{padding:2px 6px;text-align:left;border-bottom:1px solid var(--border-color,#444)}
.st-table td.n,.st-table th.n{text-align:right;font-variant-numeric:tabular-nums}
.st-head{font-weight:600;margin-top:10px}
.st-title{font-weight:600;font-size:14px;padding-bottom:4px;border-bottom:1px solid var(--border-color,#444)}
.st-mark{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.st-mark::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--st-mark,#888)}
.st-mark.success{--st-mark:#4caf50}.st-mark.error{--st-mark:#e5534b}.st-mark.interrupted{--st-mark:#e0a030}
.st-bar{height:6px;border-radius:3px;background:var(--border-color,#444);overflow:hidden;margin-top:4px}
.st-bar>div{height:100%;background:var(--p-primary-color,#3b82f6);transition:width 1s linear}
.st-bar.over>div{background:#e0a030}
.st-thumb{width:36px;height:42px;object-fit:cover;border-radius:3px;cursor:zoom-in;display:block}
.st-thumb:hover{outline:1px solid var(--p-primary-color,#3b82f6)}
.st-lightbox{position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.85);display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:8px;cursor:zoom-out;color:#ddd;font-size:13px}
.st-toggle{display:inline-flex;align-items:center;gap:6px;cursor:pointer}
.st-switch{appearance:none;-webkit-appearance:none;flex:none;margin:0;width:30px;height:16px;border-radius:8px;
  position:relative;cursor:pointer;background:var(--border-color,#555);transition:background .15s}
.st-switch::after{content:"";position:absolute;top:2px;left:2px;width:12px;height:12px;border-radius:50%;
  background:#fff;transition:left .15s}
.st-switch:checked{background:var(--p-primary-color,#3b82f6)}
.st-switch:checked::after{left:16px}
.st-switch:focus-visible{outline:2px solid var(--p-primary-color,#3b82f6);outline-offset:2px}
.st-lightbox img{max-width:92vw;max-height:86vh;object-fit:contain;box-shadow:0 4px 24px #000}
.st-dialog-back{position:fixed;inset:0;z-index:9000;background:rgba(0,0,0,.55);display:flex;align-items:center;
  justify-content:center}
.st-dialog{display:flex;flex-direction:column;max-height:86vh;border-radius:8px;overflow:hidden;font-size:13px;
  background:var(--comfy-menu-bg,#222);color:var(--fg-color,#ddd);border:1px solid var(--border-color,#555);
  box-shadow:0 8px 32px rgba(0,0,0,.6)}
.st-dialog-head{display:flex;align-items:center;justify-content:space-between;padding:8px 12px;font-weight:600;
  font-size:14px;border-bottom:1px solid var(--border-color,#444)}
.st-dialog-x{background:none;border:none;color:inherit;font-size:18px;cursor:pointer;opacity:.7;padding:0 4px}
.st-dialog-x:hover{opacity:1}
.st-dialog-body{padding:10px 12px;overflow:auto;display:flex;flex-direction:column;gap:8px}
.st-dialog-foot{display:flex;gap:8px;align-items:center;padding:8px 12px;border-top:1px solid var(--border-color,#444)}
.st-input{background:var(--comfy-input-bg,#333);color:var(--input-text,#ddd);border:1px solid var(--border-color,#555);
  border-radius:4px;padding:3px 6px;font-size:13px}
.st-input:focus{outline:1px solid var(--p-primary-color,#3b82f6);outline-offset:0}
.st-tabs{display:flex;gap:2px;border-bottom:1px solid var(--border-color,#444)}
.st-tab{background:none;border:none;border-bottom:2px solid transparent;color:inherit;padding:4px 10px;cursor:pointer;
  opacity:.75;font-size:13px}
.st-tab:hover{opacity:1}
.st-tab.on{opacity:1;border-bottom-color:var(--p-primary-color,#3b82f6);font-weight:600}
.st-seg{display:inline-flex;border:1px solid var(--border-color,#555);border-radius:6px;overflow:hidden;flex-wrap:wrap}
.st-seg button{background:var(--comfy-input-bg,#333);color:var(--input-text,#ddd);border:none;padding:3px 10px;
  cursor:pointer;font-size:12px;border-right:1px solid var(--border-color,#555)}
.st-seg button:last-child{border-right:none}
.st-seg button.on{background:var(--p-primary-color,#3b82f6);color:var(--p-primary-contrast-color,#fff)}
.st-checklist{overflow-y:auto;overflow-x:hidden;border:1px solid var(--border-color,#444);border-radius:4px;
  padding:4px 6px}
.st-checklist-cols{column-width:200px;column-gap:16px}
.st-checklist-group{font-weight:600;opacity:.8;margin:6px 0 2px;column-span:all;font-size:12px}
.st-checklist-item{display:block;padding:1px 0;cursor:pointer;break-inside:avoid;white-space:nowrap;overflow:hidden;
  text-overflow:ellipsis}
.st-summary{display:flex;align-items:center;gap:8px;padding:4px 6px;border:1px solid var(--border-color,#444);
  border-radius:6px}
.st-summary-text{flex:1;white-space:pre-wrap;opacity:.9;font-size:12px}
.st-warn{color:#e0a030}
.st-group-tile{border:1px solid var(--border-color,#444);border-radius:6px;padding:6px 8px;display:flex;flex-direction:column;gap:6px}
.st-group-title{font-weight:600;font-size:12px;opacity:.8;text-transform:uppercase;letter-spacing:.04em}
.st-slot{display:flex;flex-direction:column;gap:3px}
.st-slot-head{display:flex;align-items:center;gap:8px}
.st-slot-label{font-weight:600;min-width:60px}
.st-slot-mode{flex:1;opacity:.85;font-size:12px}
.st-item-lines{display:flex;flex-direction:column;gap:2px;padding-left:12px;max-height:180px;overflow-y:auto}
.st-item-line{display:flex;align-items:center;gap:6px;font-size:12px}
.st-item-line>span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.st-item-remove{background:none;border:none;color:inherit;opacity:.6;cursor:pointer;padding:0 4px;font-size:14px}
.st-item-remove:hover{opacity:1;color:#e06060}
`;

export function ensureStyle() {
  if (document.getElementById(STYLE_ID)) return;
  document.head.append(Object.assign(document.createElement("style"), { id: STYLE_ID, textContent: CSS }));
}

export function element(tag, props = {}, children = []) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

export const field = (label, input) => element("label", { style: "display:block;margin:6px 0" },
  [element("div", { textContent: label, style: "opacity:.8;font-size:12px" }), input]);

export const button = (text, kind = "") => element("button", { textContent: text, className: `st-btn ${kind}`.trim() });

// An on/off setting drawn as a switch, like the BOOLEAN toggles on nodes; lists of choices keep plain checkboxes.
// Still a checkbox input, so .checked and onchange work as before. Returns { row, input }.
export function toggleSwitch(text, checked = false, props = {}) {
  const input = element("input", { type: "checkbox", className: "st-switch", checked, role: "switch" });
  return { input, row: element("label", { className: "st-toggle", ...props }, [input, text]) };
}

// The one-line heading at the top of every ST tab, so the tabs look alike.
export const title = (text, props = {}) => element("div", { className: "st-title", textContent: text, ...props });

// A job result with a coloured dot: success green, error red, interrupted amber, anything else grey.
export const marker = (state) => element("span", { className: `st-mark ${state}`, textContent: state });

// A progress bar for a running job; set(elapsed, expected) in seconds. Past the expected time it stays full and turns
// amber rather than claiming a finish time; with no expected time it hides.
export function progressBar() {
  const fill = element("div");
  const bar = element("div", { className: "st-bar" }, [fill]);
  bar.set = (elapsed, expected) => {
    bar.style.display = expected ? "" : "none";
    if (!expected) return;
    fill.style.width = `${Math.min(100, Math.max(0, (100 * (elapsed ?? 0)) / expected))}%`;
    bar.classList.toggle("over", (elapsed ?? 0) > expected);
  };
  return bar;
}

// Shows an image full size over the page; a click or Escape closes it.
export function lightbox(src, caption = "") {
  const box = element("div", { className: "st-lightbox", title: "Close" },
    [element("img", { src, alt: caption }), element("div", { textContent: caption })]);
  const close = () => { box.remove(); document.removeEventListener("keydown", onKey, true); };
  const onKey = (e) => { if (e.key === "Escape") { e.stopPropagation(); close(); } };
  box.onclick = close;
  document.addEventListener("keydown", onKey, true);
  document.body.append(box);
}

// A small clickable thumbnail that opens `full` (default: src) in the lightbox.
export const thumbnail = (src, caption, full = src) => {
  const img = element("img", { src, className: "st-thumb", loading: "lazy", title: caption, alt: caption });
  img.onclick = () => lightbox(full, caption);
  return img;
};

// rows: arrays of cells (text, or a DOM node); numeric columns (by index) are right-aligned.
export function table(headers, rows, numeric = []) {
  const cell = (tag, value, i) => value instanceof Node
    ? element(tag, { className: numeric.includes(i) ? "n" : "" }, [value])
    : element(tag, { textContent: value ?? "", className: numeric.includes(i) ? "n" : "" });
  return element("table", { className: "st-table" }, [
    element("thead", {}, [element("tr", {}, headers.map((h, i) => cell("th", h, i)))]),
    element("tbody", {}, rows.map((r) => element("tr", {}, r.map((v, i) => cell("td", v, i))))),
  ]);
}
