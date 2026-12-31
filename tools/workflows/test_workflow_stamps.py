"""workflow_stamps.py: the Python twin of web/workflow_stamps.js, checked against the fixture the JS test also uses."""

import json
from pathlib import Path
import unittest

import workflow_stamps

CASES = Path(__file__).resolve().parent / "sovereign_territories_nodes" / "tests" / "workflow_stamps_cases.json"


class WorkflowStampsTests(unittest.TestCase):
    def test_every_shared_case_reads_as_the_js_reads_it(self):
        shared = json.loads(CASES.read_text(encoding="utf-8"))
        for case in shared["cases"]:
            with self.subTest(case["name"]):
                wf, versions = case["workflow"], shared["versions"]
                self.assertEqual([workflow_stamps.workflow_version(wf, versions),
                                  workflow_stamps.standard_engine(wf, versions), workflow_stamps.workflow_set(wf)],
                                 [case["version"], case["standard"], case["set"]])


if __name__ == "__main__":
    unittest.main()
