import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { BUTTON, findLoader, queueFolder } from "./folder_queue.js";

const NODE = "STFolderQueue";
// One folder queue at a time across all tabs: two loops would queue each other's workflow.
let running = false;

// The tab the batch started on is still showing: same workflow, and its graph still holds this loader.
function staysActive(loader) {
  const workflow = () => app.extensionManager?.workflow?.activeWorkflow;
  const started = workflow();
  return () => workflow() === started && (app.rootGraph ?? app.graph)?.getNodeById?.(loader.id) === loader;
}

async function listImages(folder, cap) {
  const query = `folder=${encodeURIComponent(folder)}&cap=${encodeURIComponent(cap)}`;
  const response = await api.fetchApi(`/sovereign/queue_folder?${query}`);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error ?? response.statusText);
  return body.images;
}

app.registerExtension({
  name: "Sovereign.FolderQueue",
  beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== NODE) return;
    // Like a Note: kept in the saved workflow, left out of every job ComfyUI runs.
    nodeType.prototype.isVirtualNode = true;
    const created = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function (...args) {
      const result = created?.apply(this, args);
      const button = this.addWidget("button", BUTTON, null, async () => {
        if (running) {
          window.alert("Queue folder: another folder is still being queued; wait for it to finish.");
          return;
        }
        const { loader, error } = findLoader(this.graph?._nodes ?? app.graph._nodes);
        if (!loader) {
          window.alert(`Queue folder: ${error}`);
          return;
        }
        running = true;
        try {
          await queueFolder(this, loader, {
            listImages,
            queue: (runs) => app.queuePrompt(0, runs),
            confirm: (text) => window.confirm(text),
            notify: (text) => window.alert(text),
            isActive: staysActive(loader),
          });
        } catch (failure) {
          window.alert(`Queue folder: ${failure?.message ?? failure}`);
        } finally {
          running = false;
        }
      });
      button.serialize = false;
      return result;
    };
  },
});
