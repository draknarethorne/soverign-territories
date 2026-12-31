// Queue-time composition (NT12 slice 3): an engine's job built from a workspace's Qwen workflow and that engine's stage
// template, so per-engine copies need not be generated in advance. Mirrors the generator in
// tools/workflows/comfy_workflows.py (build_from_master, engine_prompt, patch_wf, set_turbo, set_denoise, align_size,
// randomize_seed) and the V2 prefix fields of v2_workflows.convert; test_batch_queue.py checks it reproduces the
// generated workflows. Pure (no ComfyUI imports) so it can be tested with plain Node.

import ENGINES from "./engines.js";
import { SWAP_WIDGETS, linkPromptNodes, promptTexts, swapValues } from "./prompt_link.js";

const PREFIX = "STFilenamePrefix";
const LOADER = "STLoadImage";
const LOADERS = ["LoadImage", LOADER];
// v2_workflows.OLD_TYPES: node types before the SC13k rename, no longer registered; renamed before an upgrade (SC16a).
const OLD_TYPES = { STPOCLoadImage: LOADER, STPOCFilenamePrefix: PREFIX };
const OLD_TITLES = { "ST POC Load Image + Filename": "ST Load Image", "ST POC Filename Prefix": "ST Filename Prefix" };
const PREVIEW = "PreviewAny";
const SAVERS = ["SaveImage", "SaveImageAdvanced", "SaveVideo"];  // first found names the output, as save_node
const PREFIX_WIDGETS = ["layout", "custom_template", "fallback_name", "fallback_id", "group", "stage", "label", "character",
  "engine", "variant"];
// A copy of tools/naming/prefix_naming.py's layouts (test_naming.py checks they match) and the default before the
// engine field.
export const DEFAULT_LAYOUT = "Category and character folders";
export const LAYOUTS = {
  "Character folder, person file": "{group}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}",
  "Character folder and file": "{group}/{character}/{stage}/{variant}/{engine}/{character}_{Engine}_{label}_{name}_{id}",
  [DEFAULT_LAYOUT]: "{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}",
  "Person folder": "{group}/{character}/{name}/{stage}/{variant}/{engine}/{Engine}_{label}_{id}",
  "Variant below engine": "{group}/{category}/{character}/{stage}/{engine}/{variant}/{name}_{Engine}_{label}_{id}",
  "Engine before stage": "{group}/{category}/{character}/{engine}/{stage}/{variant}/{name}_{Engine}_{label}_{id}",
  "Engine first": "{group}/{engine}/{category}/{character}/{stage}/{variant}/{name}_{Engine}_{label}_{id}",
};
const DEFAULT_TEMPLATE = LAYOUTS[DEFAULT_LAYOUT];
const OLD_DEFAULT_TEMPLATE = "{group}/{category}/{character}/{stage}/{name}_{label}_{id}";
const SAMPLERS = ["KSampler", "KSamplerAdvanced", "SamplerCustom", "SamplerCustomAdvanced"];
const isDict = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
export const STANDARD = ENGINES.standard;  // workflows/workspaces.json engines: the standard engine (Qwen)
export const STANDARD_LABEL = ENGINES.engines[STANDARD].label;
const GENERATED = new RegExp(`^[^_]+_${STANDARD_LABEL}_.`);  // a generated standard workflow name: Hero_Qwen_X

// The engine a graph runs, from its diffusion model, for a hand-made workflow whose name and folder do not say: the
// engine whose model-name part (engines.<engine>.models in workspaces.json, published by deploy as choices.engines) is
// in the model's file name, the longest part winning; null when no known model is loaded.
const MODEL_LOADERS = ["UNETLoader", "UnetLoaderGGUF", "CheckpointLoaderSimple"];
export function graphEngine(wf, engines) {
  const keys = Object.entries(engines ?? {}).flatMap(([engine, e]) => (e.models ?? []).map((m) => [m.toLowerCase(), engine]))
    .sort((a, b) => b[0].length - a[0].length);
  for (const node of [...(wf.nodes ?? []), ...subgraphNodes(wf)]) {
    const model = MODEL_LOADERS.includes(node.type) && Array.isArray(node.widgets_values) ? node.widgets_values[0] : null;
    if (typeof model !== "string") continue;
    const found = keys.find(([key]) => model.toLowerCase().includes(key));
    if (found) return found[1];
  }
  return null;
}

// Where a hand-made name's words naming its own folder end (0b_Background/Edit_0b_Background_Bare -> after
// "Edit_0b_Background"), or -1: the folder's name matched whole words, case-insensitively, its last place first.
function folderEnd(stem, folder) {
  if (!folder) return -1;
  const s = stem.toLowerCase();
  const f = folder.toLowerCase();
  for (let i = s.lastIndexOf(f); i >= 0; i = i ? s.lastIndexOf(f, i - 1) : -1) {
    const end = i + f.length;
    if ((i === 0 || s[i - 1] === "_") && (end === s.length || s[end] === "_")) return end;
  }
  return -1;
}

// A workflow path's copy for another engine: D/Hero_Qwen_X.json -> D/firered/Hero_FireRed_X.json for a generated Qwen
// name; a hand-made name following its folder gets the engine after the folder's words, its variant after it
// (0b_Background/0b_Background_Basic.json -> 0b_Background/firered/0b_Background_FireRed_Basic.json); any other
// hand-made name gets the engine as a last word, so the copy leads back to it: D/My_Test.json ->
// D/firered/My_Test_FireRed.json.
export function enginePath(path, engine, label) {
  const parts = path.split("/");
  const name = parts.pop();
  if (!name.endsWith(".json")) return null;
  const stem = name.slice(0, -5);
  const end = folderEnd(stem, parts.at(-1));
  const copy = GENERATED.test(stem) ? stem.replace(/^([^_]+)_Qwen_/, `$1_${label}_`)
    : end >= 0 ? `${stem.slice(0, end)}_${label}${stem.slice(end)}` : `${stem}_${label}`;
  return [...parts, engine, `${copy}.json`].join("/");
}

// The workflow an engine path is composed from: D/firered/Hero_FireRed_X.json -> D/Hero_Qwen_X.json,
// D/firered/My_Test_FireRed.json -> D/My_Test.json, 0b_Background/firered/0b_Background_FireRed_Basic.json ->
// 0b_Background/0b_Background_Basic.json.
export function qwenPath(path, engine, label) {
  const parts = path.split("/");
  const stem = parts.pop().replace(/\.json$/, "");
  if (parts.at(-1)?.toLowerCase() !== engine) return null;
  parts.pop();
  const end = folderEnd(stem, parts.at(-1));
  const after = end >= 0 ? stem.slice(end) : "";
  if (end > 0 && after.toLowerCase().startsWith(`_${label.toLowerCase()}`)
      && [undefined, "_"].includes(after[label.length + 1])) {
    return [...parts, `${stem.slice(0, end)}${after.slice(label.length + 1)}.json`].join("/");
  }
  if (stem.endsWith(`_${label}`) && stem.length > label.length + 1) {
    return [...parts, `${stem.slice(0, -label.length - 1)}.json`].join("/");
  }
  if (!stem.startsWith(`${stem.split("_")[0]}_${label}_`)) return null;
  return [...parts, `${stem.replace(new RegExp(`^([^_]+)_${label}_`), "$1_Qwen_")}.json`].join("/");
}

// The stage template a composed job starts from, in the source workflow's form (the _V2 twin for a V2 workflow), or the
// template file chosen by name in the template list.
export function templatePath(source, info) {
  if (info.file) return `_templates/${info.file}`;
  return `_templates/${info.template}${isV2(source) ? "_V2" : ""}.json`;
}

const top = (wf, types) => (wf.nodes ?? []).filter((n) => types.includes(n.type));
const isV2 = (wf) => top(wf, [PREFIX]).length > 0;
const subgraphNodes = (wf) => (wf.definitions?.subgraphs ?? []).flatMap((sg) => sg.nodes ?? []);

function promptNode(wf) {
  const ids = new Set((wf.definitions?.subgraphs ?? []).map((s) => s.id));
  return (wf.nodes ?? []).find((n) => ids.has(n.type) && Array.isArray(n.widgets_values)
    && n.widgets_values.length >= 2 && typeof n.widgets_values[0] === "string") ?? null;
}

const saverOf = (wf) => SAVERS.map((t) => top(wf, [t])[0]).find(Boolean) ?? null;
const loaderOf = (wf) => (wf.nodes ?? []).find((n) => LOADERS.includes(n.type)) ?? null;

// The prefix an engine's workflow writes to: its engine folder after the source folders (before a render subsection),
// its name word in the file name. sourceDir: the Qwen workflow's folder in the workspace, which ends with the source folders.
export function enginePrefix(prefix, sourceDir, qwenName, engineName, engine) {
  const dirs = prefix.split("/");
  const file = dirs.pop();
  const own = sourceDir.split("/").filter(Boolean).map((p) => p.toLowerCase());
  if (file !== qwenName) throw new Error(`its output name ${file} is not its workflow name ${qwenName}`);
  const endsWith = (list) => own.length > 0 && list.length >= own.length
    && own.every((part, i) => list[list.length - own.length + i].toLowerCase() === part);
  if (endsWith(dirs)) return [...dirs, engine, engineName].join("/");
  if (endsWith(dirs.slice(0, -1))) return [...dirs.slice(0, -1), engine, dirs.at(-1), engineName].join("/");
  throw new Error(`its output folder ${dirs.join("/")} does not follow its workflow folder ${sourceDir}`);
}

// engine_prompt: a scene's Environment moved up (envFirst) and the magic-effects paragraph appended (fx).
export function enginePrompt(info, pos, qwenName, sourceDir) {
  const scene = qwenName.match(/_Scene_(.+)$/);
  if (!scene || !(info.envFirst || info.fx)) return pos;
  if ((info.envFirst ?? []).includes(scene[1])) {
    const env = pos.match(/^Environment: (.*)\n\n?/m);
    if (env) {
      const rest = pos.slice(0, env.index) + pos.slice(env.index + env[0].length);
      const anchor = rest.match(/^Maintain strict fidelity.*\n\n/m);
      if (anchor) {
        const end = anchor.index + anchor[0].length;
        pos = `${rest.slice(0, end)}Background: replace the plain studio backdrop of the incoming image completely with this `
          + `environment: ${env[1]}\n\n${rest.slice(end)}`;
      }
    }
  }
  return info.fx ? `${pos}\n\n${info.fx}` : pos;
}

function setNamed(node, key, value, always = false) {
  if (isDict(node.widgets_values_named) && (always || key in node.widgets_values_named)) node.widgets_values_named[key] = value;
}

// The source's prompts: [positive, negative], the negative null for an engine that takes only a positive prompt
// (FireRed, Ideogram: their second value is the turbo switch).
function sourcePrompts(node) {
  const named = node.widgets_values_named;
  const values = node.widgets_values;
  if (isDict(named) && typeof named.prompt === "string") {
    return [named.prompt, typeof named.prompt_1 === "string" ? named.prompt_1 : null];
  }
  return typeof values[0] === "string" ? [values[0], typeof values[1] === "string" ? values[1] : null] : [null, null];
}

// neg: null keeps the template's own negative prompt (a positive-only source has none to give).
function patchPrompt(wf, pos, neg, prefix) {
  const n = promptNode(wf);
  const s = saverOf(wf);
  if (!n || !s) throw new Error("the engine template has no prompt subgraph or save node");
  const named = n.widgets_values_named;
  const hasNeg = (!isDict(named) || "prompt_1" in named) && neg !== null;  // FireRed and Ideogram take only a positive prompt
  n.widgets_values[0] = pos;
  if (hasNeg) n.widgets_values[1] = neg;
  setNamed(n, "prompt", pos, true);
  if (hasNeg) setNamed(n, "prompt_1", neg, true);
  setPrefix(s, prefix);
}

function setPrefix(saver, prefix) {
  saver.widgets_values[0] = prefix;
  setNamed(saver, "filename_prefix", prefix);
}

// A V3 source's prompt nodes carried into the engine copy with all their widgets, linked to its prompt subgraph; the
// swap node renders for the engine at run time. An engine the source names explicitly is cleared for another engine.
function carryPromptNodes(wf, source, pos, neg, prefix, sameEngine) {
  const target = promptNode(wf);
  const s = saverOf(wf);
  if (!target || !s) throw new Error("the engine template has no prompt subgraph or save node");
  const swap = swapValues(source);
  if (!sameEngine) swap[SWAP_WIDGETS.indexOf("engine")] = "";
  linkPromptNodes(wf, target, { prompt: pos, negative: neg ?? "", swap });
  setPrefix(s, prefix);
}

function setTurbo(wf, on) {
  const n = promptNode(wf);
  if (n && typeof n.widgets_values[1] === "boolean") {
    n.widgets_values[1] = on;
    setNamed(n, "value", on, isDict(n.widgets_values_named));
  }
  for (const node of subgraphNodes(wf)) if (node.type === "PrimitiveBoolean") node.widgets_values[0] = on;
}

function denoiseIndex(node) {
  const named = node.widgets_values_named;
  const values = node.widgets_values;
  if (!isDict(named) || !("denoise" in named) || !Array.isArray(values)) return null;
  const keys = Object.keys(named);
  if (keys.length === values.length && keys.every((k, i) => values[i] === named[k])) return keys.indexOf("denoise");
  const hits = values.flatMap((v, i) => (typeof v === "number" && v === named.denoise ? [i] : []));
  return hits.length === 1 ? hits[0] : null;
}

function startsFromBlank(wf) {
  let found = false;
  for (const sg of wf.definitions?.subgraphs ?? []) {
    const nodes = new Map((sg.nodes ?? []).map((n) => [n.id, n]));
    const links = new Map((sg.links ?? []).filter(isDict).map((l) => [l.id, l]));
    const encoded = (node, depth = 0) => node.type === "VAEEncode" || (depth < 8 && (node.inputs ?? []).some((i) =>
      i.type === "LATENT" && links.has(i.link) && nodes.has(links.get(i.link).origin_id)
      && encoded(nodes.get(links.get(i.link).origin_id), depth + 1)));
    for (const n of sg.nodes ?? []) {
      if (!SAMPLERS.includes(n.type)) continue;
      found = true;
      if (encoded(n)) return false;
    }
  }
  return found;
}

function carryDenoise(wf, source) {
  const value = promptNode(source)?.widgets_values_named?.denoise;
  const n = promptNode(wf);
  const idx = value === undefined || value === null || !n ? null : denoiseIndex(n);
  if (idx === null) return;
  const v = startsFromBlank(wf) ? 1 : value;
  n.widgets_values_named.denoise = v;
  n.widgets_values[idx] = v;
}

// align_size's node half: the resize-to-total-pixels nodes keep the workspace's standard size.
function alignSize(wf, megapixels) {
  for (const node of subgraphNodes(wf)) {
    const linked = new Set((node.inputs ?? []).filter((i) => i.link !== null && i.link !== undefined).map((i) => i.name));
    const wv = node.widgets_values;
    let pairs;
    if (node.type === "ImageScaleToTotalPixels" && !linked.has("megapixels")) {
      pairs = [[1, "megapixels", megapixels], [2, "resolution_steps", Math.max(wv[2], 16)]];
    } else if (node.type === "ResizeImageMaskNode" && wv?.[0] === "scale total pixels" && !linked.has("resize_type.megapixels")) {
      pairs = [[1, "resize_type.megapixels", megapixels]];
    } else continue;
    for (const [idx, key, val] of pairs) {
      wv[idx] = val;
      setNamed(node, key, val);
    }
  }
}

function randomizeSeed(wf) {
  for (const node of subgraphNodes(wf)) {
    if (!["KSampler", "KSamplerAdvanced", "RandomNoise"].includes(node.type)) continue;
    const wv = node.widgets_values;
    const named = node.widgets_values_named;
    if (Array.isArray(wv) && wv.length > 1 && ["fixed", "increment", "decrement"].includes(wv[1])) wv[1] = "randomize";
    if (isDict(named) && ["fixed", "increment", "decrement"].includes(named.control_after_generate)) {
      named.control_after_generate = "randomize";
    }
  }
}

// A hand-made template given the engine as the standard layout places it: {engine}/{variant} folders before the file
// and {Engine} after the file's first word, a literal folder or word of the source's engine (`from`, Qwen by default)
// standing in for them (an empty variant drops its folder). A template already naming the engine is kept. With the
// workflow's own folder (`stage`) among the template's folders, the engine folder goes right after it and the literal
// render folders below it become {variant}: [template, the variant they held ("" for none)].
export function placeEngine(template, from = STANDARD, stage = "") {
  if (/\{(engine|Engine)\}/.test(template)) return [template, ""];
  let folders = template.split("/");
  const words = folders.pop().split("_");
  const qwenDir = folders.findIndex((part) => part.toLowerCase() === from);
  const variantDir = folders.indexOf("{variant}");
  const stageDir = stage ? folders.findLastIndex((part) => part.toLowerCase() === stage.toLowerCase()) : -1;
  const below = stageDir >= 0 ? folders.slice(stageDir + 1) : [];
  let variant = "";
  if (qwenDir >= 0) folders[qwenDir] = "{engine}";
  else if (variantDir >= 0) folders.splice(variantDir, 0, "{engine}");
  else if (below.length && below.every((part) => !part.includes("{"))) {
    variant = below.join("/");
    folders = [...folders.slice(0, stageDir + 1), "{engine}"];
  } else folders.push("{engine}");
  if (!template.includes("{variant}")) folders.splice(folders.indexOf("{engine}") + 1, 0, "{variant}");
  const qwenWord = words.findIndex((word) => word.toLowerCase() === from);
  if (qwenWord >= 0) words[qwenWord] = "{Engine}";
  else words.splice(Math.min(1, words.length), 0, "{Engine}");
  return [[...folders, words.join("_")].join("/"), variant];
}

export const withEngine = (template, from = STANDARD) => placeEngine(template, from)[0];

// A hand-made literal output prefix for another engine, placed as withEngine places it (no variant folder).
export function handPrefix(prefix, engine, label, from = STANDARD) {
  return withEngine(prefix, from).replace("/{variant}", "").replace("{engine}", engine).replace("{Engine}", label);
}

// prefix_naming.with_variant: an older template without {variant} gets it straight after {stage}.
export const withVariant = (template) => (template.includes("{variant}") || !template.includes("{stage}") ? template
  : template.replace("{stage}", "{stage}/{variant}"));

// prefix_naming.converted_prefix, the conversion rule ST Upgrade, compose and deploy share: [values, the replaced
// template or ""] for a prefix node's widgets_values of any age (4, 8 or 10), or null for another number. A preset keeps
// its pattern; a Custom template gets {variant} after {stage} and shows as the preset it then matches, and one with
// literal text is replaced by the default preset. Stage, label, character, engine and variant are cleared, group is
// `group`, and the fallback name and id stay.
export function convertedPrefix(values, group = "") {
  if (!Array.isArray(values) || values.length < 4 || values.length > PREFIX_WIDGETS.length) return null;
  let [layout, template] = values;
  let replaced = "";
  if (Object.hasOwn(LAYOUTS, layout)) template = LAYOUTS[layout];
  else {
    template = template === OLD_DEFAULT_TEMPLATE ? DEFAULT_TEMPLATE : withVariant(String(template ?? ""));
    if (!template || template.replace(/\{[A-Za-z_]+\}/g, "").replace(/[/_]/g, "")) {
      replaced = String(values[1] ?? "");
      template = DEFAULT_TEMPLATE;
    }
    layout = Object.keys(LAYOUTS).find((name) => LAYOUTS[name] === template) ?? "Custom";
  }
  return [[layout, template, values[2] || "Unknown", values[3], group, "", "", "", "", ""], replaced];
}

function setPrefixValues(node, values) {
  node.widgets_values = values;
  node.widgets_values_named = Object.fromEntries(PREFIX_WIDGETS.map((k, i) => [k, values[i]]));
}

// What converting the workflow's prefix node does, for the ST Upgrade preview: a node added, a template replaced, or "".
export function prefixNote(wf) {
  const node = top(wf, [PREFIX])[0];
  if (!node) return "filename prefix node added (default layout, blank fields)";
  const converted = convertedPrefix(node.widgets_values);
  return converted?.[1] ? `custom template ${converted[1]} replaced by the default layout` : "";
}

// The composed job's prefix node: the source's, converted (convertedPrefix). A generated workflow keeps its set's group;
// a hand-made one (under a workspace-only _ folder) takes the workspace's at run time.
function setPrefixFields(wf, source, sourcePath) {
  const node = top(wf, [PREFIX])[0];
  const from = top(source, [PREFIX])[0];
  if (!node || !from) throw new Error("the workflow and the engine template are not both V2");
  const handMade = sourcePath.startsWith("_");
  const converted = convertedPrefix(from.widgets_values, handMade ? "" : String(from.widgets_values?.[4] ?? ""));
  if (!converted) throw new Error("its filename prefix node has unexpected fields");
  setPrefixValues(node, converted[0]);
}

// A queue-time job's prefix node told the engine it runs (never saved): the stamp names the source's workflow, so this
// keeps that name's engine word from being reported as a mismatch.
export function withEngineField(wf, label) {
  const node = top(wf, [PREFIX])[0];
  if (node && Array.isArray(node.widgets_values) && node.widgets_values.length === PREFIX_WIDGETS.length) {
    setPrefixValues(node, [...node.widgets_values.slice(0, 8), label, node.widgets_values[9]]);
  }
  return wf;
}

// The engine's job for the workflow at sourcePath: a copy of the template with the workflow's prompts (adapted as the
// generator does for the engine), output name, denoise and image, the workspace's size and a random seed. A V2 job's
// prefix node is the source's, converted (setPrefixFields); the path stamp names the rest at run time. A standard
// job's static prefix follows the generated layout, or a hand-made one's own naming with the engine put in, its own
// engine told from its model (engines: the published registry).
// Throws an Error naming what could not be found, rather than guess.
export function composeWorkflow(source, template, sourcePath, engine, info, megapixels, engines = null) {
  const parts = sourcePath.split("/");
  const qwenName = parts.pop().replace(/\.json$/, "");
  const sourceDir = parts.join("/");
  const engineName = qwenName.replace(/^([^_]+)_Qwen_/, `$1_${info.label}_`);
  const prompt = promptNode(source);
  const saver = saverOf(source);
  const loader = loaderOf(source);
  const v3 = promptTexts(source);
  const [pos, neg] = v3 ?? (prompt ? sourcePrompts(prompt) : [null, null]);
  if (!prompt || !saver || !loader || typeof pos !== "string") {
    throw new Error("it has no prompt subgraph, save node and image loader to take values from");
  }
  if (isV2(source) !== isV2(template)) throw new Error("the workflow and the engine template are not the same form");
  const fromEngine = graphEngine(source, engines) ?? STANDARD;
  let prefix = null;
  if (GENERATED.test(qwenName)) {
    try { prefix = enginePrefix(saver.widgets_values[0], sourceDir, qwenName, engineName, engine); } catch { /* hand-named output */ }
  }
  prefix ??= handPrefix(saver.widgets_values[0], engine, info.label, fromEngine);
  const wf = structuredClone(template);
  if (v3) carryPromptNodes(wf, source, pos, neg, prefix, fromEngine === engine);
  // A prompt already written for this engine keeps its own wording (no second effects paragraph).
  else patchPrompt(wf, fromEngine === engine ? pos : enginePrompt(info, pos, qwenName, sourceDir), neg, prefix);
  if (typeof info.turbo === "boolean") setTurbo(wf, info.turbo);
  carryDenoise(wf, source);
  alignSize(wf, megapixels);
  randomizeSeed(wf);
  wf.id = globalThis.crypto.randomUUID();
  const target = loaderOf(wf);
  if (!target) throw new Error("the engine template has no image loader");
  target.widgets_values[0] = loader.widgets_values[0];
  setNamed(target, "image", loader.widgets_values[0]);
  if (isV2(wf)) setPrefixFields(wf, source, sourcePath);
  return wf;
}

// The Qwen place of a workflow in the generated layout: a workflow in its engine's folder leads back as qwenPath does;
// another engine's workflow outside its folder takes Qwen for its engine word (Hero_FireRed_X -> Hero_Qwen_X), loses a
// last engine word (My_Test_FireRed -> My_Test) or keeps its name.
export function upgradeBase(sourcePath, from, fromLabel) {
  if (from === STANDARD) return qwenPath(sourcePath, STANDARD, STANDARD_LABEL) ?? sourcePath;
  const back = qwenPath(sourcePath, from, fromLabel);
  if (back) return back;
  const parts = sourcePath.split("/");
  const stem = parts.pop().replace(/\.json$/, "");
  const words = stem.split("_");
  const key = fromLabel.toLowerCase();
  if (words.length > 2 && words[1].toLowerCase() === key) words[1] = STANDARD_LABEL;
  else if (words.length > 1 && words.at(-1).toLowerCase() === key) words.pop();
  return [...parts, `${words.join("_")}.json`].join("/");
}

// What upgrading the workflow at sourcePath (running engine `from`) to each target engine does, in the generated layout
// (Qwen in the workflow's folder, another engine in <folder>/<engine>/ with its word in the name): {engine, path, action,
// reason}, action one of "in place", "move" (the source is removed after its copy is written), "create", "replace"
// (an existing copy, backed up first) or "conflict" (skipped, reason says why). exists(path): whether a workflow is there.
export function upgradeActions(sourcePath, from, targets, engines, exists, replace = false) {
  const label = (e) => engines?.[e]?.label ?? e;
  const base = upgradeBase(sourcePath, from, label(from));
  const pathFor = (e) => (e === STANDARD ? base : enginePath(base, e, label(e)));
  const moving = targets.includes(from) && pathFor(from) !== sourcePath;
  return targets.map((engine) => {
    const path = pathFor(engine);
    if (engine === from) return { engine, path, action: path === sourcePath ? "in place" : "move", reason: "" };
    if (path === sourcePath) {
      return moving ? { engine, path, action: "replace", reason: `takes the place of the moved ${label(from)} workflow` }
        : { engine, path, action: "conflict", reason: `it would replace this ${label(from)} workflow; tick ${label(from)} too to move it` };
    }
    if (!exists(path)) return { engine, path, action: "create", reason: "" };
    return replace ? { engine, path, action: "replace", reason: "an existing copy, backed up first" }
      : { engine, path, action: "conflict", reason: "a workflow is already there" };
  });
}

// The _templates V2 file an upgrade to `engine` rebuilds on: that engine's stage template, or for Qwen the stage template
// the workflow's name or folder words call for (comfy_workflows.workflow_template), the name's last words first; for a
// text-to-image workflow (`text`) the published text template; null when choices (the published st-engine-choices.json)
// name none.
export function upgradeTemplate(sourcePath, engine, choices, text = false) {
  if (text) {
    const stem = engine === STANDARD ? choices.qwenTemplates?.text : null;
    return stem ? `_templates/${stem}_V2.json` : null;
  }
  if (engine !== STANDARD) {
    const stem = choices.compose?.[engine]?.template;
    return stem ? `_templates/${stem}_V2.json` : null;
  }
  const t = choices.qwenTemplates ?? {};
  const stages = Object.entries({ ...choices.stageWords, Polish: "polish" }).map(([w, s]) => [w.toLowerCase(), s]);
  const words = sourcePath.replace(/\.json$/, "").split(/[/_]/).reverse();
  const stage = words.map((w) => stages.find(([k]) => k === w.toLowerCase())?.[1]).find(Boolean);
  const stem = stage === "poses" ? t.poses : t.byStage?.[stage] ?? t.default;
  return stem ? `_templates/${stem}_V2.json` : null;
}

// v2_workflows.rename_old_nodes: a copy with nodes saved under the pre-SC13k type names (OLD_TYPES) given their current
// type, search name and title, in the graph and its subgraphs (the workflow itself when none are found).
export function renameOldNodes(wf) {
  const old = (n) => Object.hasOwn(OLD_TYPES, n?.type);
  if (![...(wf.nodes ?? []), ...subgraphNodes(wf)].some(old)) return wf;
  const out = structuredClone(wf);
  for (const node of [...(out.nodes ?? []), ...subgraphNodes(out)].filter(old)) {
    node.type = OLD_TYPES[node.type];
    if (node.properties && Object.hasOwn(OLD_TYPES, node.properties["Node name for S&R"])) {
      node.properties["Node name for S&R"] = node.type;
    }
    if (Object.hasOwn(OLD_TITLES, node.title)) node.title = OLD_TITLES[node.title];
  }
  return out;
}

// A text-to-image graph (v2_workflows.convert's text mode): no image loader anywhere and one SaveImage.
export function isTextWorkflow(wf) {
  const loaders = [...(wf.nodes ?? []), ...subgraphNodes(wf)].filter((n) => LOADERS.includes(n.type)).length;
  const savers = (wf.nodes ?? []).filter((n) => SAVERS.includes(n.type));
  return loaders === 0 && savers.length === 1 && savers[0].type === "SaveImage";
}

// SC16b: a text-to-image workflow upgraded in place, as v2_workflows.convert's text mode does: its own graph, size,
// sampler and prompt kept; any prefix node (and the preview it feeds) replaced by the text template's, unlinked from
// any input, its fields converted by the shared rule (convertedPrefix; the group left to the workspace).
function upgradeText(source, template) {
  const proto = top(template, [PREFIX])[0];
  if (!proto) throw new Error("the text template is not a V2 template");
  const protoPreview = top(template, [PREVIEW])[0];
  const wf = structuredClone(source);
  const old = top(wf, [PREFIX]);
  if (old.length > 1) throw new Error(`it has ${old.length} filename prefix nodes`);
  const links = wf.links ?? [];
  const oldIds = new Set(old.map((n) => n.id));
  for (const link of links) {
    const target = (wf.nodes ?? []).find((n) => n.id === link[3]);
    if (oldIds.has(link[1]) && target?.type === PREVIEW) oldIds.add(target.id);
  }
  const values = convertedPrefix(old[0]?.widgets_values ?? [DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", ""], "");
  if (!values) throw new Error("its filename prefix node has unexpected fields");
  const place = old[0] ? { pos: old[0].pos, size: old[0].size } : null;
  const gone = new Set(links.filter((l) => oldIds.has(l[1]) || oldIds.has(l[3])).map((l) => l[0]));
  wf.nodes = (wf.nodes ?? []).filter((n) => !oldIds.has(n.id));
  wf.links = links.filter((l) => !gone.has(l[0]));
  for (const node of wf.nodes) {
    for (const item of node.inputs ?? []) if (gone.has(item.link)) item.link = null;
    for (const out of node.outputs ?? []) {
      const kept = (out.links ?? []).filter((i) => !gone.has(i));
      if (out.links) out.links = kept.length ? kept : null;
    }
  }
  const saver = top(wf, ["SaveImage"])[0];
  let slot = (saver.inputs ?? []).findIndex((i) => i.name === "filename_prefix");
  if (slot < 0) {
    saver.inputs = [...(saver.inputs ?? []), { localized_name: "filename_prefix", name: "filename_prefix", type: "STRING",
      widget: { name: "filename_prefix" }, link: null }];
    slot = saver.inputs.length - 1;
  }
  const nodeId = Math.max(wf.last_node_id ?? 0, ...wf.nodes.map((n) => n.id)) + 1;
  const linkId = Math.max(wf.last_link_id ?? 0, ...wf.links.map((l) => l[0])) + 1;
  const [x, y] = saver.pos ?? [0, 0];
  const pos = place?.pos ?? [x, y + (saver.size?.[1] ?? 320) + 60];
  const size = place?.size ?? proto.size ?? [480, 430];
  const prefix = { ...structuredClone(proto), id: nodeId, pos, size, order: wf.nodes.length };
  prefix.inputs = (prefix.inputs ?? []).map((i) => ({ ...i, link: null }));
  const summary = prefix.outputs.findIndex((o) => o.name === "summary");
  prefix.outputs = prefix.outputs.map((o, i) => ({ ...o, links: i === 0 ? [linkId] : i === summary && protoPreview ? [linkId + 1] : null }));
  setPrefixValues(prefix, values[0]);
  saver.inputs[slot].link = linkId;
  wf.nodes.push(prefix);
  wf.links.push([linkId, nodeId, 0, saver.id, slot, "STRING"]);
  if (protoPreview) {
    const preview = { ...structuredClone(protoPreview), id: nodeId + 1, pos: [pos[0], pos[1] + size[1] + 40], order: wf.nodes.length };
    preview.inputs = (preview.inputs ?? []).map((i, n) => ({ ...i, link: n === 0 ? linkId + 1 : null }));
    preview.outputs = (preview.outputs ?? []).map((o) => ({ ...o, links: null }));
    wf.nodes.push(preview);
    wf.links.push([linkId + 1, nodeId, summary, nodeId + 1, 0, "STRING"]);
  }
  wf.last_node_id = nodeId + (protoPreview ? 1 : 0);
  wf.last_link_id = linkId + (protoPreview ? 1 : 0);
  return wf;
}

// NT10 upgrade: a hand-made workflow (a standard one, or V2 with a prefix node of any age) rebuilt on an engine's current
// V2 template, keeping its prompts, image and denoise; its prefix node converted by the shared rule (convertedPrefix), a
// standard workflow getting the default layout with blank fields. A text-to-image workflow is upgraded in place on the
// text template's prefix node instead (upgradeText), and nodes under the old POC names are renamed first. Throws an
// Error naming what it cannot read.
export function upgradeWorkflow(source, template, sourcePath, engine, info, megapixels, engines) {
  source = renameOldNodes(source);
  if (isTextWorkflow(source)) return upgradeText(source, template);
  const loaders = (source.nodes ?? []).filter((n) => LOADERS.includes(n.type)).length;
  if (loaders !== 1) {
    throw new Error(loaders ? `it has ${loaders} image loaders` : "it has no image loader and is not a text-to-image workflow");
  }
  if (!isV2(template)) throw new Error("the template is not a V2 template");
  let from = source;
  if (!isV2(source)) {
    const prefix = saverOf(source)?.widgets_values?.[0];
    if (typeof prefix !== "string" || !prefix) throw new Error("it has no save node with a filename prefix");
    const values = [DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "", "", "", "", "", "", ""];
    from = { ...source, nodes: [...source.nodes, { type: PREFIX, widgets_values: values }] };
  }
  return composeWorkflow(from, template, sourcePath, engine, info, megapixels, engines);
}
