import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { BUTTON, queueFolder } from "./folder_queue.js";

const NODE = "STPOCLoadImage";

async function listImages(folder) {
  const response = await api.fetchApi(`/sovereign/queue_folder?folder=${encodeURIComponent(folder)}`);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error ?? response.statusText);
  return body.images;
}

app.registerExtension({
  name: "Sovereign.QueueFolder",
  beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== NODE) return;
    const created = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function (...args) {
      const result = created?.apply(this, args);
      let running = false;
      const button = this.addWidget("button", BUTTON, null, async () => {
        if (running) return;
        running = true;
        try {
          await queueFolder(this, {
            listImages,
            queue: (runs) => app.queuePrompt(0, runs),
            confirm: (text) => window.confirm(text),
            notify: (text) => window.alert(text),
          });
        } catch (error) {
          window.alert(`Queue folder: ${error?.message ?? error}`);
        } finally {
          running = false;
        }
      });
      button.serialize = false;
      return result;
    };
  },
});
