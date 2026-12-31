import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { attachAdaptations } from "./adaptations.js";

// The published catalogue (st-slot-choices.json), fetched once per page; null when the install has none yet.
let catalogue;
const loadCatalogue = () => (catalogue ??= api.fetchApi("/sovereign/slot_choices")
  .then((r) => (r.ok ? r.json() : null)).catch(() => null));

app.registerExtension({
  name: "Sovereign.Adaptations",
  beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== "STAdaptations") return;
    const attach = (node) => loadCatalogue().then((c) => c && (node.__stAdaptations?.refresh() ?? attachAdaptations(node, c)));

    const created = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function (...args) {
      const result = created?.apply(this, args);
      attach(this);
      return result;
    };
    const configured = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function (...args) {
      const result = configured?.apply(this, args);
      attach(this);
      return result;
    };
  },
});
