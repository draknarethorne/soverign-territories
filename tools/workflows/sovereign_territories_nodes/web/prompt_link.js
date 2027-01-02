// The V3 prompt nodes in a graph (docs/design/st-comfyui-panels.md, "Nodes in a V3 template"): ST Prompt holds the text,
// ST Adaptations swaps and renders it, and the engine's prompt subgraph takes both as linked inputs. One rule for every
// place that builds a V3 graph from another: queue-time engine copies (compose.js) and, later, ST Upgrade and convert.
// Pure (no ComfyUI imports) so it can be tested with plain Node.

export const TEXT = "STPrompt";
export const SWAP = "STAdaptations";
export const SHOW = "STResolvedPrompt";
const PREFIX = "STFilenamePrefix";
// STAdaptations' widgets in order (prompt_nodes.py): adaptations, pose, then the advanced override, set and engine.
export const SWAP_WIDGETS = ["adaptations", "pose", "override", "set", "engine"];
export const SWAP_DEFAULTS = [false, "Use current", "", "", ""];

const topOf = (wf, type) => (wf.nodes ?? []).find((n) => n.type === type) ?? null;

// {text, swap}: the graph's ST Prompt and ST Adaptations (null where missing). A V3 graph has both.
export function promptNodes(wf) {
  return { text: topOf(wf, TEXT), swap: topOf(wf, SWAP) };
}

// [positive, negative] as written in ST Prompt, or null for a graph without one.
export function promptTexts(wf) {
  const v = topOf(wf, TEXT)?.widgets_values;
  return Array.isArray(v) && typeof v[0] === "string" ? [v[0], typeof v[1] === "string" ? v[1] : ""] : null;
}

// ST Adaptations' widget values padded to the node's widgets, or the defaults for a graph without one.
export function swapValues(wf) {
  const v = topOf(wf, SWAP)?.widgets_values;
  return SWAP_DEFAULTS.map((d, i) => (Array.isArray(v) && v[i] !== undefined ? v[i] : d));
}

// The engine's prompt subgraph instance: the first top-level node whose type is one of the graph's subgraphs and whose
// first widget value is text (its prompt), or null. The target linkPromptNodes puts the two nodes in front of.
export function promptInstance(wf) {
  const ids = new Set((wf.definitions?.subgraphs ?? []).map((s) => s.id));
  return (wf.nodes ?? []).find((n) => ids.has(n.type) && Array.isArray(n.widgets_values)
    && n.widgets_values.length >= 2 && typeof n.widgets_values[0] === "string") ?? null;
}

function nextIds(wf) {
  const nodeMax = Math.max(wf.last_node_id ?? 0, ...(wf.nodes ?? []).map((n) => n.id));
  const linkMax = Math.max(wf.last_link_id ?? 0, ...(wf.links ?? []).map((l) => (Array.isArray(l) ? l[0] : l.id)));
  return { node: nodeMax + 1, link: linkMax + 1 };
}

const widgetInput = (name, type) => ({ name, type, widget: { name }, link: null });

function textNode(id, pos, prompt, negative) {
  return {
    id, type: TEXT, pos, size: [400, 260], flags: {}, order: 0, mode: 0,
    inputs: [widgetInput("prompt", "STRING"), widgetInput("negative", "STRING")],
    outputs: [{ name: "prompt", type: "STRING", links: [] }, { name: "negative", type: "STRING", links: [] }],
    properties: { "Node name for S&R": TEXT }, widgets_values: [prompt, negative],
  };
}

function swapNode(id, pos, values) {
  const types = ["BOOLEAN", "COMBO", "STRING", "STRING", "STRING"];
  return {
    id, type: SWAP, pos, size: [400, 200], flags: {}, order: 0, mode: 0,
    inputs: [{ name: "prompt", type: "STRING", link: null }, ...SWAP_WIDGETS.map((w, i) => widgetInput(w, types[i])),
      { name: "negative", type: "STRING", link: null }],
    outputs: [{ name: "prompt", type: "STRING", links: [] }, { name: "variant", type: "STRING", links: [] },
      { name: "summary", type: "STRING", links: [] }, { name: "negative", type: "STRING", links: [] }],
    properties: { "Node name for S&R": SWAP }, widgets_values: [...values],
  };
}

// ST Resolved Prompt: shows the prompt ST Adaptations gives the engine; its one widget is the display (empty until run).
function showNode(id, pos) {
  return {
    id, type: SHOW, pos, size: [400, 300], flags: {}, order: 0, mode: 0,
    inputs: [{ name: "prompt", type: "STRING", link: null }, { name: "negative", type: "STRING", link: null },
      widgetInput("text", "STRING")],
    outputs: [], properties: { "Node name for S&R": SHOW }, widgets_values: [""],
  };
}

// An ST Adaptations saved before the pose negatives (Q-3747a11e71cd-12) gains the optional negative input, after its
// widgets, and the fourth output, negative.
function withNegative(swapper) {
  swapper.inputs ??= [];
  if (!swapper.inputs.some((i) => i.name === "negative")) swapper.inputs.push({ name: "negative", type: "STRING", link: null });
  swapper.outputs ??= [];
  if (swapper.outputs.length < 4) swapper.outputs.push({ name: "negative", type: "STRING", links: [] });
}

// Links origin's output slot to the target's named input, replacing any link the input had.
function connect(wf, ids, origin, slot, target, inputName) {
  const at = (target.inputs ?? []).findIndex((i) => i.name === inputName);
  if (at < 0) return false;
  const input = target.inputs[at];
  if (input.link !== null && input.link !== undefined) {
    wf.links = wf.links.filter((l) => (Array.isArray(l) ? l[0] : l.id) !== input.link);
    for (const n of wf.nodes) for (const o of n.outputs ?? []) if (o.links) o.links = o.links.filter((x) => x !== input.link);
  }
  const id = ids.link++;
  wf.links.push([id, origin.id, slot, target.id, at, input.type]);
  input.link = id;
  origin.outputs[slot].links = [...(origin.outputs[slot].links ?? []), id];
  return true;
}

// The value of a subgraph instance's widget input, whose place in widgets_values is its place among the widget inputs.
function widgetIndex(node, name) {
  return (node.inputs ?? []).filter((i) => i.widget).findIndex((i) => i.widget.name === name);
}

// Puts ST Prompt and ST Adaptations in front of `target`, the engine's prompt subgraph instance: refilled when the graph
// already has them (a V3 template), added beside the target otherwise. The target's own prompt widgets are emptied:
// linked, they are not used, and ST Prompt is the only place the prompt is edited. The negative goes through ST
// Adaptations (which swaps the pose's negative line) only when the target takes one (prompt_1; FireRed and Ideogram take
// only a positive prompt). ST Adaptations' variant goes to the
// prefix node's variant, empty when nothing is swapped so the path stamp still applies. ST Resolved Prompt shows what
// ST Adaptations gives the engine (and its negative, when the target takes one); an existing one is emptied.
export function linkPromptNodes(wf, target, { prompt, negative = "", swap = SWAP_DEFAULTS }) {
  wf.nodes ??= [];
  wf.links ??= [];
  const ids = nextIds(wf);
  let { text, swap: swapper } = promptNodes(wf);
  let show = topOf(wf, SHOW);
  const [x, y] = target.pos ?? [0, 0];
  if (text) text.widgets_values = [prompt, negative];
  else wf.nodes.push(text = textNode(ids.node++, [x - 900, y], prompt, negative));
  const values = SWAP_DEFAULTS.map((d, i) => (swap[i] !== undefined ? swap[i] : d));
  if (swapper) {
    swapper.widgets_values = values;
    withNegative(swapper);
  } else wf.nodes.push(swapper = swapNode(ids.node++, [x - 450, y], values));
  connect(wf, ids, text, 0, swapper, "prompt");
  connect(wf, ids, swapper, 0, target, "prompt");
  const takesNegative = (target.inputs ?? []).some((i) => i.name === "prompt_1");
  if (takesNegative) {
    connect(wf, ids, text, 1, swapper, "negative");
    connect(wf, ids, swapper, 3, target, "prompt_1");
  }
  for (const [name, on] of [["prompt", true], ["prompt_1", takesNegative]]) {
    const at = widgetIndex(target, name);
    if (on && at >= 0 && Array.isArray(target.widgets_values)) target.widgets_values[at] = "";
    if (on && target.widgets_values_named && name in target.widgets_values_named) target.widgets_values_named[name] = "";
  }
  const prefix = topOf(wf, PREFIX);
  if (prefix) connect(wf, ids, swapper, 1, prefix, "variant");
  if (show) show.widgets_values = [""];
  else wf.nodes.push(show = showNode(ids.node++, [x - 450, y + 260]));
  connect(wf, ids, swapper, 0, show, "prompt");
  if (takesNegative) connect(wf, ids, swapper, 3, show, "negative");
  wf.last_node_id = Math.max(wf.last_node_id ?? 0, ids.node - 1);
  wf.last_link_id = ids.link - 1;
  return { text, swap: swapper, show };
}
