"""v3_upgrade.py: the Python twin of web/v3_upgrade.js, checked against the fixture the JS test also uses."""

import copy
import json
from pathlib import Path
import unittest

import v3_upgrade

CASES = Path(__file__).resolve().parent / "sovereign_territories_nodes" / "tests" / "v3_upgrade_cases.json"


class V3UpgradeTests(unittest.TestCase):
    def test_every_shared_case_upgrades_as_the_js_does(self):
        shared = json.loads(CASES.read_text(encoding="utf-8"))
        for case in shared["cases"]:
            with self.subTest(case["name"]):
                before = copy.deepcopy(case["workflow"])
                self.assertEqual(v3_upgrade.upgrade_to_v3(case["workflow"], shared["catalogue"]), case["expected"])
                self.assertEqual(case["workflow"], before, "the input is never changed")


if __name__ == "__main__":
    unittest.main()
