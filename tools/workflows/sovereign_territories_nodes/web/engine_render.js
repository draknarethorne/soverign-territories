// Engine rendering of a complete prompt: the JS twin of tools/prompts/engine_render.py (render), kept equal by the
// shared fixture tests/scene_render_cases.json. Idempotent. Pure (no ComfyUI imports) so it is tested with plain Node.
//
// rule: an engine's prompt rules as compose_rules publishes them: envFirst (scene names whose Environment line moves up
// beside the fidelity paragraph as a backdrop replacement) and fx (a paragraph appended to every scene).

const ENVIRONMENT = /^Environment: (.*)\n\n?/m;
const FIDELITY = /^Maintain strict fidelity.*\n\n/m;
const BACKDROP = "Background: replace the plain studio backdrop of the incoming image completely with this environment: ";

// scene: the workflow's scene name (scene_naming.js sceneOf), "" if none.
export function render(text, rule, scene) {
  if (!rule || !scene) return text;
  if ((rule.envFirst ?? []).includes(scene)) {
    const env = text.match(ENVIRONMENT);
    if (env) {
      const rest = text.slice(0, env.index) + text.slice(env.index + env[0].length);
      const anchor = rest.match(FIDELITY);
      if (anchor) {
        const end = anchor.index + anchor[0].length;
        text = `${rest.slice(0, end)}${BACKDROP}${env[1]}\n\n${rest.slice(end)}`;
      }
    }
  }
  const fx = rule.fx;
  return fx && !text.endsWith(fx) ? `${text}\n\n${fx}` : text;
}
