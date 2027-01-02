// A pop-up shared by the ST panels and nodes (docs/design/st-comfyui-panels.md "Pop-up pickers and adaptation groups"):
// a title, a scrolling body and Cancel / Done. Esc cancels; Ctrl+Enter, or Enter outside a text box, is Done. Keys
// stay inside the pop-up, so typing in it never reaches ComfyUI's shortcuts. Returns { root, close }.
import { button, element, ensureStyle } from "./st_ui.js";

export function openDialog({ title, body, footer = null, width = 640, doneText = "Done", onDone = null, onCancel = null }) {
  ensureStyle();
  const opener = document.activeElement;
  const done = button(doneText, "primary");
  const cancel = button("Cancel");
  const x = element("button", { className: "st-dialog-x", textContent: "×", title: "Cancel (Esc)" });
  const panel = element("div", { className: "st-dialog", role: "dialog", ariaModal: "true", ariaLabel: title,
    style: `width:min(${width}px,94vw)` }, [
    element("div", { className: "st-dialog-head" }, [element("span", { textContent: title }), x]),
    element("div", { className: "st-dialog-body" }, [body]),
    element("div", { className: "st-dialog-foot" }, [element("div", { style: "flex:1;opacity:.85" },
      footer ? [footer] : []), cancel, done]),
  ]);
  const back = element("div", { className: "st-dialog-back" }, [panel]);
  let closed = false;
  const close = () => {
    if (closed) return;
    closed = true;
    back.remove();
    opener?.focus?.();
  };
  const finish = async (ok) => {
    if (ok && onDone && (await onDone()) === false) return;  // onDone may return false to keep the pop-up open
    if (!ok) onCancel?.();
    close();
  };
  done.onclick = () => finish(true);
  cancel.onclick = x.onclick = () => finish(false);
  back.onmousedown = (e) => { if (e.target === back) finish(false); };
  back.addEventListener("keydown", (e) => {
    e.stopPropagation();
    const typing = e.target.matches?.("textarea, input[type=text], input[type=search], input:not([type])");
    if (e.key === "Escape") { e.preventDefault(); finish(false); }
    else if (e.key === "Enter" && (e.ctrlKey || (!typing && e.target.tagName !== "BUTTON"))) { e.preventDefault(); finish(true); }
    else if (e.key === "Tab") {
      const stops = [...panel.querySelectorAll("button, input, select, textarea, [tabindex]")].filter((n) => !n.disabled
        && n.offsetParent !== null);
      if (!stops.length) return;
      const [first, last] = [stops[0], stops.at(-1)];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  back.addEventListener("keyup", (e) => e.stopPropagation());
  document.body.append(back);
  (panel.querySelector("input[type=search]") ?? done).focus();
  return { root: panel, close };
}
