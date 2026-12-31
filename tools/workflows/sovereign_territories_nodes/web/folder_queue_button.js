import { app } from "../../scripts/app.js";
import { BUTTON, findLoader, queueFolder } from "./folder_queue.js";
import { busy, exclusively, folderImages } from "./queue_common.js";

const NODE = "STFolderQueue";

// The tab the batch started on is still showing: same workflow, and its graph still holds this loader.
function staysActive(loader) {
  const workflow = () => app.extensionManager?.workflow?.activeWorkflow;
  const started = workflow();
  return () => workflow() === started && (app.rootGraph ?? app.graph)?.getNodeById?.(loader.id) === loader;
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
        const { loader, error } = findLoader(this.graph?._nodes ?? app.graph._nodes);
        if (!loader) {
          window.alert(`Queue folder: ${error}`);
          return;
        }
        // One queueing pass at a time, shared with ST Queue (whose Cancel also stops this one): two passes would
        // queue each other's workflow. The open graph is queued as it is, so its own ST Adaptations choices, prefix
        // fields and path stamp (stamp_hook.js) apply exactly as for Run.
        try {
          await exclusively(() => queueFolder(this, loader, {
            listImages: folderImages,
            queue: (runs) => app.queuePrompt(0, runs),
            confirm: (text) => window.confirm(text),
            notify: (text) => window.alert(text),
            isActive: staysActive(loader),
            cancelled: () => busy.cancel,
          }));
        } catch (failure) {
          window.alert(`Queue folder: ${failure?.message ?? failure}`);
        }
      });
      button.serialize = false;
      return result;
    };
  },
});
