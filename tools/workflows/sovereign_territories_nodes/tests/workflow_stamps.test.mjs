// workflow_stamps.js: each workflow's version, standard engine and set, from the fixture test_workflow_stamps.py also
// checks tools/workflows/workflow_stamps.py with, so the two keep one rule.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { standardEngine, workflowSet, workflowVersion } from "../web/workflow_stamps.js";

const shared = JSON.parse(readFileSync(new URL("./workflow_stamps_cases.json", import.meta.url), "utf-8"));
for (const c of shared.cases) {
  assert.deepEqual([workflowVersion(c.workflow, shared.versions), standardEngine(c.workflow, shared.versions),
    workflowSet(c.workflow)], [c.version, c.standard, c.set], c.name);
}
console.log("workflow_stamps ok");
