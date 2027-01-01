// Fits nodes to what they show. Pure logic (no ComfyUI imports) so it can be tested with plain Node.
// - Text boxes: the frontend shares a node's spare height between its multiline boxes. ST Prompt keeps the negative
//   box short so the prompt gets the room; a box fed by a link shows no text, so it shrinks to its label on any node.
// - Advanced inputs: a node's minimum size leaves out advanced inputs while they are folded behind "Show advanced
//   inputs", so loading a workflow does not stretch the node to room it never shows.

export const FIELD_HEIGHTS = {
  STPrompt: { prompt: { min: 160 }, negative: { min: 56, max: 110 } },
};

export function isWired(node, widget) {
  return (node.inputs ?? []).some((input) => input.widget?.name === widget.name && input.link != null);
}

// Wraps each multiline box's getMinHeight/getMaxHeight; undefined falls back to the frontend's own size.
export function fitTextFields(node, sizes = FIELD_HEIGHTS[node.comfyClass ?? node.type] ?? {}) {
  let fitted = 0;
  for (const widget of node.widgets ?? []) {
    if (widget.type !== "customtext" || widget.__stFit) continue;
    widget.options ??= {};
    const own = sizes[widget.name] ?? {};
    const min = widget.options.getMinHeight;
    const max = widget.options.getMaxHeight;
    widget.options.getMinHeight = () => (isWired(node, widget) ? 0 : own.min ?? min?.());
    widget.options.getMaxHeight = () => (isWired(node, widget) ? 0 : own.max ?? max?.());
    widget.__stFit = true;
    fitted += 1;
  }
  return fitted;
}

// foldsAdvanced() is asked at each call: true while advanced inputs are folded away (Vue nodes, not always shown).
export function fitMinimumSize(node, foldsAdvanced) {
  if (node.__stFitSize || typeof node.computeSize !== "function") return false;
  if (!(node.widgets ?? []).some((w) => w.options?.advanced)) return false;
  const original = node.computeSize;
  node.computeSize = function (...args) {
    const folded = foldsAdvanced() ? (this.widgets ?? []).filter((w) => w.options?.advanced && !w.hidden) : [];
    for (const widget of folded) widget.hidden = true;
    try {
      return original.apply(this, args);
    } finally {
      for (const widget of folded) widget.hidden = false;
    }
  };
  node.__stFitSize = true;
  return true;
}
