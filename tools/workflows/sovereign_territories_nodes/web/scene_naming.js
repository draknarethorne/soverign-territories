// The scene a workflow renders, read from its path: the JS twin of tools/naming/scene_naming.py (scene_of), kept equal
// by the shared fixture tests/scene_render_cases.json. Pure (no ComfyUI imports) so it is tested with plain Node.

const SCENE = /_Scene_(.+)$/;

// "Garden" for .../Ava_Qwen_Scene_Garden.json, also for an engine copy named ..._Scene_Garden_FireRed when "FireRed" is
// among engineWords; "" for a workflow that is not a scene.
export function sceneOf(path, engineWords = []) {
  let name = (path ?? "").replace(/\\/g, "/").split("/").pop();
  if (name.toLowerCase().endsWith(".json")) name = name.slice(0, -".json".length);
  const words = [...engineWords].filter(Boolean).sort((a, b) => b.length - a.length);
  for (const word of words) {
    if (name.toLowerCase().endsWith(`_${word.toLowerCase()}`)) {
      name = name.slice(0, -word.length - 1);
      break;
    }
  }
  return name.match(SCENE)?.[1] ?? "";
}
