// The ST stamps a workflow carries in workflow.extra (docs/design/st-comfyui-panels.md, "Workflow stamps"); the Python
// twin is tools/workflows/workflow_stamps.py, kept equal by tests/workflow_stamps_cases.json.
// - extra.st_version: the template version. Without one, a graph holding ST Prompt reads as V3, anything else as the
//   baseline.
// - extra.st_set: the art set whose choices ST Adaptations offers. A filled `set` widget on the node overrides it.
// Pure (no ComfyUI imports) so it can be tested with plain Node.
import { SWAP, SWAP_WIDGETS, promptTexts } from "./prompt_link.js";

export const VERSION_KEY = "st_version";
export const SET_KEY = "st_set";
const PROMPT_NODE_VERSION = "V3";  // the version that introduced ST Prompt: the fallback for an unstamped graph holding it

const extraOf = (wf) => (wf?.extra && typeof wf.extra === "object" && !Array.isArray(wf.extra) ? wf.extra : {});
const text = (v) => (typeof v === "string" ? v.trim() : "");

// The workflow's template version. versions: the registry's versions ({baseline, standardByVersion, ...}, engines.js).
export function workflowVersion(wf, versions) {
  const stamp = text(extraOf(wf)[VERSION_KEY]);
  if (stamp) return stamp;
  return promptTexts(wf ?? {}) !== null ? PROMPT_NODE_VERSION : versions.baseline;
}

// The standard engine of the workflow's version (the registry's standard for a version it does not list).
export function standardEngine(wf, versions) {
  return versions.standardByVersion[workflowVersion(wf, versions)] ?? versions.standard;
}

// The set stamp alone, for a live node whose own widget is read separately (adaptations.js).
export const setStamp = (wf) => text(extraOf(wf)[SET_KEY]);

// The art set ST Adaptations offers: the node's filled `set` widget (an override), else extra.st_set, else "".
export function workflowSet(wf) {
  const node = (wf?.nodes ?? []).find((n) => n.type === SWAP);
  const own = text(node?.widgets_values?.[SWAP_WIDGETS.indexOf("set")]);
  return own || setStamp(wf);
}
