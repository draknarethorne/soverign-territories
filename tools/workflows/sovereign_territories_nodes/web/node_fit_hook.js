import { app } from "../../scripts/app.js";
import { fitMinimumSize, fitTextFields } from "./node_fit.js";

const setting = (id) => app.extensionManager?.setting?.get?.(id);
const foldsAdvanced = () => setting("Comfy.VueNodes.Enabled") === true && setting("Comfy.Node.AlwaysShowAdvancedWidgets") !== true;

function fit(node) {
  fitTextFields(node);
  fitMinimumSize(node, foldsAdvanced);
}

app.registerExtension({
  name: "Sovereign.NodeFit",
  nodeCreated: fit,
  loadedGraphNode: fit,
});
