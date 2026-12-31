// Stamps every prompt queued from this browser (Run, ST Queue, ST Batch, the command-line batch and the folder queue
// button all reach api.queuePrompt) with its workflow path and the prefix node's cache key (stamp.js).
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { ST_TABS } from "./queue_common.js";
import { queueSource, stampPayload } from "./stamp.js";

app.registerExtension({
  name: "Sovereign.PathStamp",
  setup() {
    if (api.queuePrompt.stStamped) return;
    const original = api.queuePrompt.bind(api);
    const stamped = async (number, data, ...rest) => {
      try {
        const store = app.extensionManager?.workflow;
        stampPayload(data, queueSource(store?.openWorkflows, store?.activeWorkflow, data?.workflow?.id, ST_TABS));
      } catch (e) {
        console.warn("Sovereign path stamp:", e);
      }
      return original(number, data, ...rest);
    };
    stamped.stStamped = true;
    api.queuePrompt = stamped;
  },
});
