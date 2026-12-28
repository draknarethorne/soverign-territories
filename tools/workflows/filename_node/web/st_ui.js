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

// rows: arrays of cells; numeric columns (by index) are right-aligned.
export function table(headers, rows, numeric = []) {
  const cell = (tag, value, i) => element(tag, { textContent: value ?? "", className: numeric.includes(i) ? "n" : "" });
  return element("table", { className: "st-table" }, [
    element("thead", {}, [element("tr", {}, headers.map((h, i) => cell("th", h, i)))]),
    element("tbody", {}, rows.map((r) => element("tr", {}, r.map((v, i) => cell("td", v, i))))),
  ]);
}
