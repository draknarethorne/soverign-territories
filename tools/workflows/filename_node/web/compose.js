// Queue-time composition (NT12 slice 3): an engine's job built from a workspace's Qwen workflow and that engine's stage
// template, so per-engine copies need not be generated in advance. Mirrors the generator in
// tools/workflows/comfy_workflows.py (build_from_master, engine_prompt, patch_wf, set_turbo, set_denoise, align_size,
// randomize_seed) and the V2 prefix fields of v2_workflows.convert; test_batch_queue.py checks it reproduces the
// generated workflows. Pure (no ComfyUI imports) so it can be tested with plain Node.

import ENGINES from "./engines.js";

const PREFIX = "STPOCFilenamePrefix";
const LOADERS = ["LoadImage", "STPOCLoadImage"];
const SAVERS = ["SaveImage", "SaveImageAdvanced", "SaveVideo"];  // first found names the output, as save_node
const PREFIX_WIDGETS = ["layout", "custom_template", "fallback_name", "fallback_id", "group", "stage", "label", "character",
  "engine", "variant"];
// v2_workflows.DEFAULT_TEMPLATE and the default before the engine field.
const DEFAULT_TEMPLATE = "{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}";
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

// engine_prompt: FireRed's identity lock in front of a Prime; a scene's Environment moved up (envFirst) and the
// magic-effects paragraph appended (fx).
export function enginePrompt(info, pos, qwenName, sourceDir) {
  if (info.primeFace && `/${sourceDir}/`.includes("/1_Alpha/1_Prime/")) return `${info.primeFace}\n\n${pos}`;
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
  s.widgets_values[0] = prefix;
  setNamed(s, "filename_prefix", prefix);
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

// v2_workflows.name_template: a static prefix as a {name}/{id} template.
export function nameTemplate(prefix, hero) {
  const folders = prefix.split("/");
  let filename = folders.pop();
  const key = hero ? hero.toLowerCase() : null;
  const replaced = folders.map((part) => (key && part.toLowerCase() === key ? "{name}" : part));
  if (!replaced.includes("{name}")) replaced.unshift("{name}");
  const cut = filename.indexOf("_");
  const [head, rest] = cut < 0 ? [filename, ""] : [filename.slice(0, cut), filename.slice(cut + 1)];
  filename = `{name}_${key && head.toLowerCase() === key && rest ? rest : filename}`;
  return [...replaced, `${filename}_{id}`].join("/");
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

// The workflow's own folder in a workflow path, past an engine folder (engines: the published registry).
function ownFolder(path, engines) {
  const folders = (path ?? "").split("/").slice(0, -1);
  return folders.filter((part) => part.toLowerCase() !== STANDARD && !(engines && part.toLowerCase() in engines)).at(-1) ?? "";
}

// A hand-made literal output prefix for another engine, placed as withEngine places it (no variant folder).
export function handPrefix(prefix, engine, label, from = STANDARD) {
  return withEngine(prefix, from).replace("/{variant}", "").replace("{engine}", engine).replace("{Engine}", label);
}

// The prefix node's values brought to today's fields: an older node (4 or 8 fields) padded with blanks, the old default
// template replaced; null when they cannot be read.
function prefixValues(node) {
  const values = [...(node.widgets_values ?? [])];
  if (values.length < 4 || values.length > PREFIX_WIDGETS.length) return null;
  if (values.length < PREFIX_WIDGETS.length && values[1] === OLD_DEFAULT_TEMPLATE) values[1] = DEFAULT_TEMPLATE;
  while (values.length < PREFIX_WIDGETS.length) values.push("");
  return values;
}

function setPrefixValues(node, values) {
  node.widgets_values = values;
  node.widgets_values_named = Object.fromEntries(PREFIX_WIDGETS.map((k, i) => [k, values[i]]));
}

// A workflow queued as it is whose prefix node names no engine (a hand-made one): the engine its model runs (engines:
// the published registry, choices.engines) is filled in, and a custom template given the engine's place (after the
// workflow's own folder, path its workflow path, when the template names it), so its output sits in its engine's
// folder like every other. Changes wf.
export function withOwnEngine(wf, engines, path = "") {
  const node = top(wf, [PREFIX])[0];
  const values = node && prefixValues(node);
  const engine = values && !String(values[8]).trim() ? graphEngine(wf, engines) : null;
  if (!engine) return wf;
  if (values[0] === "Custom") placeTemplate(values, engine, ownFolder(path, engines));
  values[8] = engines[engine].label;
  setPrefixValues(node, values);
  return wf;
}

// A custom template's engine placed (placeEngine), the render folders it turns into {variant} kept in the variant field
// (one already holding a variant keeps the old placement, so no folder is lost).
function placeTemplate(values, from, stage) {
  const [template, variant] = placeEngine(values[1], from, String(values[9]).trim() ? "" : stage);
  values[1] = template;
  if (variant) values[9] = variant;
}

// v2_workflows.convert/sync_fields: group, stage, label, engine and variant from a generated prefix (the engine folder
// enginePrefix adds splits the stage folders from the render variant), or, where the prefix has another shape, the
// {name} template rebuilt from it; the rest kept from the source. A source saved before the engine field (or before the
// group, stage and label fields) is upgraded as v2_workflows.upgrade_prefix does. fromEngine: the source's own engine,
// whose literal folder or word a hand-made template has where the engine goes; stage: the workflow's own folder.
function setPrefixFields(wf, source, sourcePrefix, prefix, hero, label, fromEngine, stage = "") {
  const node = top(wf, [PREFIX])[0];
  const from = top(source, [PREFIX])[0];
  if (!node || !from) throw new Error("the workflow and the engine template are not both V2");
  const values = prefixValues(from);
  if (!values) throw new Error("its filename prefix node has unexpected fields");
  const folders = prefix.split("/");
  const [head, ...rest] = folders.pop().split("_");
  if (folders.length >= 3 && folders[1].toLowerCase() === hero.toLowerCase() && head.toLowerCase() === hero.toLowerCase()
      && rest.length) {
    const dirs = folders.slice(2);
    const words = label ? label.split("_").length : 1;  // a versioned engine (Qwen_V3) spans two words
    const engine = rest.length > words ? rest.slice(0, words).join("_") : "";
    const at = engine ? dirs.findIndex((part) => part.toLowerCase() === engine.toLowerCase()) : -1;
    values[4] = folders[0];
    values[5] = (at < 0 ? dirs : dirs.slice(0, at)).join("/");
    values[6] = (engine ? rest.slice(words) : rest).join("_");
    values[8] = engine;
    values[9] = at < 0 ? "" : dirs.slice(at + 1).join("/");
  } else if (values[0] === "Custom" && values.slice(4, 7).every((v) => !v) && values.slice(8).every((v) => !v)
      && values[1] === nameTemplate(sourcePrefix, hero)) {
    values[1] = nameTemplate(prefix, hero);
  } else {
    // Edited by hand: its own naming is kept; only the engine (and variant) are added, so the output names its engine.
    if (values[0] === "Custom") placeTemplate(values, fromEngine, stage);
    values[8] = label;
  }
  setPrefixValues(node, values);
}

// The engine's job for the workflow at sourcePath: a copy of the template with the workflow's prompts (adapted as the
// generator does for the engine), output name, denoise and image, the workspace's size and a random seed. A generated
// Qwen workflow's output follows the standard layout; a hand-made one (or one whose output was renamed by hand) keeps
// its own naming with the engine put in, its own engine told from its model (engines: the published registry).
// Throws an Error naming what could not be found, rather than guess.
export function composeWorkflow(source, template, sourcePath, engine, info, megapixels, engines = null) {
  const parts = sourcePath.split("/");
  const qwenName = parts.pop().replace(/\.json$/, "");
  const sourceDir = parts.join("/");
  const engineName = qwenName.replace(/^([^_]+)_Qwen_/, `$1_${info.label}_`);
  const hero = qwenName.split("_")[0];
  const prompt = promptNode(source);
  const saver = saverOf(source);
  const loader = loaderOf(source);
  const [pos, neg] = prompt ? sourcePrompts(prompt) : [null, null];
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
  // A prompt already written for this engine keeps its own wording (no second identity lock or effects paragraph).
  patchPrompt(wf, fromEngine === engine ? pos : enginePrompt(info, pos, qwenName, sourceDir), neg, prefix);
  if (typeof info.turbo === "boolean") setTurbo(wf, info.turbo);
  carryDenoise(wf, source);
  alignSize(wf, megapixels);
  randomizeSeed(wf);
  wf.id = globalThis.crypto.randomUUID();
  const target = loaderOf(wf);
  if (!target) throw new Error("the engine template has no image loader");
  target.widgets_values[0] = loader.widgets_values[0];
  setNamed(target, "image", loader.widgets_values[0]);
  if (isV2(wf)) {
    setPrefixFields(wf, source, saver.widgets_values[0], prefix, hero, info.label, fromEngine, ownFolder(sourcePath, engines));
  }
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
// the workflow's name or folder words call for (comfy_workflows.workflow_template), the name's last words first; null
// when choices (the published st-engine-choices.json) name none.
export function upgradeTemplate(sourcePath, engine, choices) {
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

// v2_workflows.guess_hero, preferring the output's own first word: the person a static prefix names, or "".
function guessHero(sourcePath, prefix) {
  const parts = prefix.split("/");
  const used = new Set([...parts.slice(0, -1), parts.at(-1).split("_")[0]].map((p) => p.toLowerCase()));
  const heads = [parts.at(-1).split("_")[0], sourcePath.split("/").at(-1).split("_")[0]];
  return heads.find((h) => /^[A-Za-z]+$/.test(h) && parts.slice(0, -1).some((p) => p.toLowerCase() === h.toLowerCase()))
    ?? heads.find((h) => /^[A-Za-z]+$/.test(h) && used.has(h.toLowerCase())) ?? "";
}

// NT10 upgrade: a hand-made workflow (a standard one, or V2 with a prefix node of any age) rebuilt on an engine's current
// V2 template, keeping its prompts, image, denoise and its own output naming with the engine put in. A standard
// workflow's static prefix becomes the {name} template convert gives it. Throws an Error naming what it cannot read.
export function upgradeWorkflow(source, template, sourcePath, engine, info, megapixels, engines) {
  const loaders = (source.nodes ?? []).filter((n) => LOADERS.includes(n.type)).length;
  if (loaders !== 1) {
    throw new Error(loaders ? `it has ${loaders} image loaders` : "it has no image loader (text to image is not upgraded yet)");
  }
  if (!isV2(template)) throw new Error("the template is not a V2 template");
  let from = source;
  if (!isV2(source)) {
    const prefix = saverOf(source)?.widgets_values?.[0];
    if (typeof prefix !== "string" || !prefix) throw new Error("it has no save node with a filename prefix");
    const own = graphEngine(source, engines) ?? STANDARD;
    const [template, variant] = placeEngine(nameTemplate(prefix, guessHero(sourcePath, prefix)), own,
      ownFolder(sourcePath, engines));
    const values = ["Custom", template, "Unknown", "", "", "", "", "", "", variant];
    from = { ...source, nodes: [...source.nodes, { type: PREFIX, widgets_values: values }] };
  }
  return composeWorkflow(from, template, sourcePath, engine, info, megapixels, engines);
}
