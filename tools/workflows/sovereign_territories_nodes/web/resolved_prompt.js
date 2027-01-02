import { app } from "../../scripts/app.js";

// ST Resolved Prompt (resolved_prompt.py): its text field shows the last run's prompt and is not for editing.
const field = (node) => node.widgets?.find((w) => w.name === "text");

// Only the textarea is locked: options.read_only would also make the widget drop its saved value on load.
function readOnly(node) {
  const w = field(node);
  if (!w) return;
  const el = w.inputEl ?? w.element;
  if (el && "readOnly" in el) el.readOnly = true;
}

app.registerExtension({
  name: "Sovereign.ResolvedPrompt",
  beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== "STResolvedPrompt") return;
    const created = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function (...args) {
      const result = created?.apply(this, args);
      readOnly(this);
      return result;
    };
    const executed = nodeType.prototype.onExecuted;
    nodeType.prototype.onExecuted = function (message, ...rest) {
      const result = executed?.apply(this, [message, ...rest]);
      const text = message?.text;
      const w = field(this);
      if (w && text != null) {
        w.value = Array.isArray(text) ? text.join("") : String(text);
        this.setDirtyCanvas?.(true, true);
      }
      return result;
    };
  },
});
