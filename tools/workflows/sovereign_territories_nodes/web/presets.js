import { app } from "../../scripts/app.js";
import { attachPresets } from "./preset_sync.js";

const NODES = ["STFilenamePrefix", "STPOCFilenamePrefix"];  // with the prototype's name (SC13m)

app.registerExtension({
  name: "Sovereign.FilenamePrefixPresets",
  beforeRegisterNodeDef(nodeType, nodeData) {
    if (!NODES.includes(nodeData?.name)) return;
    const presets = nodeData.input?.required?.layout?.[1]?.presets ?? {};

    const created = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function (...args) {
      const result = created?.apply(this, args);
      attachPresets(this, presets)?.layoutChanged();
      return result;
    };

    // After a saved workflow loads, show the pattern of a preset it was saved with.
    const configured = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function (...args) {
      const result = configured?.apply(this, args);
      (this.__stPresets ?? attachPresets(this, presets))?.layoutChanged();
      return result;
    };
  },
});
