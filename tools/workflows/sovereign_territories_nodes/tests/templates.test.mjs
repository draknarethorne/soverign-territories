// Run: node tools/workflows/sovereign_territories_nodes/tests/templates.test.mjs (also run by test_naming.py when Node is available).
import assert from "node:assert/strict";
import { templateEngine, templateJobs, templateNames } from "../web/templates.js";

// Listed: ST templates by name, the suffixed form of a pair, the unsuffixed only when alone; stock downloads are not.
const paths = ["_templates/ST2_Qwen_Edit.json", "_templates/ST2_Qwen_Edit_V2.json", "_templates/ST2_Qwen_Edit_V3.json",
  "_templates/ST7_MiniMax_Video.json", "_templates/image_flux_basic.json", "_templates/sub/ST1_X_Y_V2.json",
  "Female/0_Edit/background/Female_Qwen_Edit_Background.json", "Female/0_Edit/My_Test.json"];
assert.deepEqual(templateNames(paths), ["ST2_Qwen_Edit_V2", "ST2_Qwen_Edit_V3", "ST7_MiniMax_Video"]);

// Engine: the standard version is the plain engine; another version is part of it; a known engine's rules carry over.
const choices = { compose: { firered: { label: "FireRed", template: "ST3_FireRed_Final", primeFace: "LOCK" } } };
assert.deepEqual(templateEngine("ST2_Qwen_Edit_V3"), { engine: "qwen_v3",
  info: { label: "Qwen_V3", template: "ST2_Qwen_Edit_V3", file: "ST2_Qwen_Edit_V3.json" } });
assert.equal(templateEngine("ST2_Qwen21_Edit_V2").engine, "qwen21");
assert.deepEqual(templateEngine("ST3_FireRed_Edit_V2", choices).info, { label: "FireRed", template: "ST3_FireRed_Edit_V2",
  primeFace: "LOCK", file: "ST3_FireRed_Edit_V2.json" });
assert.equal(templateEngine("image_flux_basic"), null);

// Jobs: each chosen workflow with each template, beside it in the engine's folder (a hand-named one with the engine as
// its last word); one not installed is reported, not guessed.
const { jobs, skipped } = templateJobs(["Female/0_Edit/background/Female_Qwen_Edit_Background.json",
  "Female/0_Edit/My_Test.json", "Female/gone/Female_Qwen_Gone.json"], ["ST2_Qwen_Edit_V3"], paths);
assert.deepEqual(jobs.map((j) => [j.engine, j.path, j.how]), [["qwen_v3",
  "Female/0_Edit/background/qwen_v3/Female_Qwen_V3_Edit_Background.json", "template"],
["qwen_v3", "Female/0_Edit/qwen_v3/My_Test_Qwen_V3.json", "template"]]);
assert.deepEqual(skipped, ["Female/gone/Female_Qwen_Gone.json with ST2_Qwen_Edit_V3: not installed"]);
console.log("templates tests passed");
