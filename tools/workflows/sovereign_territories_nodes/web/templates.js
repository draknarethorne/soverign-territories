// The template list of ST Queue and ST Batch: any ST template in the install's _templates folder, picked by name and
// run as its own job beside (or instead of) the engine checkboxes, so a new template (a V3 one included) is usable as
// soon as it is deployed. Pure (no ComfyUI imports) so it can be tested with plain Node.
import { enginePath } from "./compose.js";

// ST<n>_<Engine>_<Stage>[_V<k>]; V2 is the standard form, an unsuffixed file the form before it.
const ST_TEMPLATE = /^ST\d+_([A-Za-z0-9]+)_(.+?)(?:_V(\d+))?$/;
export const STANDARD_VERSION = 2;

// The ST templates of an install, by name: each with a version suffix, plus an unsuffixed one only where it has no
// suffixed twin. Stock downloads (no ST name) need converting to the ST shape before they are listed.
export function templateNames(paths) {
  const names = paths.filter((p) => /^_templates\/[^/]+\.json$/.test(p)).map((p) => p.slice(11, -5))
    .filter((n) => ST_TEMPLATE.test(n));
  const suffixed = new Set(names.filter((n) => /_V\d+$/.test(n)).map((n) => n.replace(/_V\d+$/, "")));
  return names.filter((n) => /_V\d+$/.test(n) || !suffixed.has(n)).sort();
}

// What a template runs as: its engine from its name (ST2_Qwen21_Edit_V2 -> Qwen21), the version added when it is not
// the standard one (ST2_Qwen_Edit_V3 -> Qwen_V3, folder qwen_v3), and the prompt rules of a known engine of that
// name (FireRed's turbo and effects rules, for one). null for a name that is not an ST template.
export function templateEngine(name, choices = null) {
  const m = name.match(ST_TEMPLATE);
  if (!m) return null;
  const version = m[3] ? Number(m[3]) : null;
  const label = version && version !== STANDARD_VERSION ? `${m[1]}_V${version}` : m[1];
  const known = Object.values(choices?.compose ?? {}).find((r) => r.label.toLowerCase() === m[1].toLowerCase());
  return { engine: label.toLowerCase(), info: { ...(known ?? {}), label, template: name, file: `${name}.json` } };
}

// The template jobs for the chosen Qwen workflows: [{engine, path, source, how: "template", info}], workflow order
// then template order, where path is where the template's copy of the workflow would sit. A workflow without a
// generated Qwen name, or not installed, cannot be composed and is listed in skipped.
export function templateJobs(bases, names, paths, choices = null) {
  const jobs = [];
  const skipped = [];
  for (const base of bases) {
    for (const name of names) {
      const t = templateEngine(name, choices);
      const path = t && paths.includes(base) ? enginePath(base, t.engine, t.info.label) : null;
      if (path) jobs.push({ engine: t.engine, path, source: base, how: "template", info: t.info });
      else skipped.push(`${base} with ${name}: ${paths.includes(base) ? "not a generated Qwen workflow" : "not installed"}`);
    }
  }
  return { jobs, skipped };
}
