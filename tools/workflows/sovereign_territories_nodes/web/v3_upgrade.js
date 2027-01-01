// V2 to V3 in place (docs/design/st-comfyui-panels.md "ST Upgrade"): ST Prompt and ST Adaptations go in front of the
// engine's prompt subgraph, its text moves into ST Prompt unchanged, and the workflow is stamped V3. One rule for ST
// Upgrade and deploy convert; the Python twin is tools/workflows/v3_upgrade.py, kept equal by
// tests/v3_upgrade_cases.json. Pure (no ComfyUI imports) so it can be tested with plain Node.
import { linkPromptNodes, promptInstance, promptTexts } from "./prompt_link.js";
import { VERSION_KEY } from "./workflow_stamps.js";

export const V3 = "V3";
// tools/prompts/slot_text.py LINE, the same pattern without its group names; test_v3_upgrade.py keeps them equal.
export const LINE = /^([A-Z][A-Za-z'-]*(?: (?:&|[A-Za-z'-]+))*):[ \t]*(.*)$/gm;
const isDict = (v) => v !== null && typeof v === "object" && !Array.isArray(v);

// [positive, negative] the prompt subgraph instance holds; the negative "" for an engine that takes only a positive
// prompt (FireRed and Ideogram: their second value is the turbo switch).
export function instancePrompts(node) {
  const named = node.widgets_values_named;
  if (isDict(named) && typeof named.prompt === "string") {
    return [named.prompt, typeof named.prompt_1 === "string" ? named.prompt_1 : ""];
  }
  const v = node.widgets_values;
  return [v[0], typeof v[1] === "string" ? v[1] : ""];
}

// The options (slots) whose lines the text holds, from the published catalogue's line keywords (legacy ones too):
// [{slot, lines: [keyword as written]}], in catalogue order. Reported before upgrading, so the user sees what a
// workflow can be adapted on.
export function slotsFound(text, catalogue) {
  const written = [...String(text ?? "").matchAll(LINE)].map((m) => m[1]);
  const out = [];
  for (const [slot, rule] of Object.entries(catalogue?.slots ?? {})) {
    const lines = written.filter((kw) => (rule.lines ?? []).some((l) => l.keyword === kw || (l.legacy ?? []).includes(kw)));
    if (lines.length) out.push({ slot, lines });
  }
  return out;
}

// {workflow, changed, slots, error}: a copy upgraded to V3, or the graph unchanged when it already holds ST Prompt.
// error names why a graph cannot be upgraded (no prompt subgraph); the workflow is then the original.
export function upgradeToV3(workflow, catalogue) {
  const texts = promptTexts(workflow);
  if (texts) return { workflow, changed: false, slots: slotsFound(texts[0], catalogue), error: "" };
  const wf = structuredClone(workflow);
  const target = promptInstance(wf);
  if (!target) return { workflow, changed: false, slots: [], error: "no prompt subgraph with a text prompt in it" };
  const [prompt, negative] = instancePrompts(target);
  linkPromptNodes(wf, target, { prompt, negative });
  wf.extra = { ...(isDict(wf.extra) ? wf.extra : {}), [VERSION_KEY]: V3 };
  return { workflow: wf, changed: true, slots: slotsFound(prompt, catalogue), error: "" };
}
