// Keeps the prefix node's custom_template box showing the pattern of the chosen layout preset.
// Pure logic (no ComfyUI imports) so it can be tested with plain Node.

export const CUSTOM = "Custom";
export const SAVED = "st_poc_custom_template";

export function attachPresets(node, presets) {
  const layout = node.widgets?.find((w) => w.name === "layout");
  const text = node.widgets?.find((w) => w.name === "custom_template");
  if (!layout || !text || node.__stPresets) return null;
  node.properties ??= {};
  let busy = false;

  const redraw = () => node.setDirtyCanvas?.(true, true);

  // A preset was chosen (or loaded): remember the typed text once, then show the preset's pattern.
  // Custom chosen from the list: bring the typed text back.
  const layoutChanged = () => {
    const pattern = presets[layout.value];
    busy = true;
    try {
      if (pattern !== undefined) {
        if (!(SAVED in node.properties) && text.value !== pattern) node.properties[SAVED] = text.value;
        text.value = pattern;
      } else if (layout.value === CUSTOM && SAVED in node.properties) {
        text.value = node.properties[SAVED];
        delete node.properties[SAVED];
      }
    } finally {
      busy = false;
    }
    redraw();
  };

  // Editing the box while a preset is selected makes the edited text the Custom template.
  const textChanged = () => {
    if (busy || layout.value === CUSTOM || text.value === presets[layout.value]) return;
    layout.value = CUSTOM;
    delete node.properties[SAVED];
    redraw();
  };

  const wrap = (widget, handler) => {
    const original = widget.callback;
    widget.callback = function (...args) {
      const result = original?.apply(this, args);
      handler();
      return result;
    };
  };
  wrap(layout, layoutChanged);
  wrap(text, textChanged);
  const element = text.inputEl ?? text.element;
  element?.addEventListener?.("input", () => queueMicrotask(textChanged));

  node.__stPresets = { layoutChanged, textChanged };
  return node.__stPresets;
}
