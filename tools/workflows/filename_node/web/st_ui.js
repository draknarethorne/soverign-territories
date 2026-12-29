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
.st-thumb{width:36px;height:42px;object-fit:cover;border-radius:3px;cursor:zoom-in;display:block}
.st-thumb:hover{outline:1px solid var(--p-primary-color,#3b82f6)}
.st-lightbox{position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.85);display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:8px;cursor:zoom-out;color:#ddd;font-size:13px}
.st-lightbox img{max-width:92vw;max-height:86vh;object-fit:contain;box-shadow:0 4px 24px #000}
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
