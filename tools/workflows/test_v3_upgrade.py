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

    def test_the_js_line_rule_is_the_shared_slot_text_rule(self):
        import re

        js = (CASES.parents[1] / "web" / "v3_upgrade.js").read_text(encoding="utf-8")
        source = re.search(r"export const LINE = /(.+)/gm;", js).group(1)
        self.assertEqual(source, re.sub(r"\?P<\w+>", "", v3_upgrade.LINE.pattern))


class V3TemplateTests(unittest.TestCase):
    def test_v3_templates_are_current_upgrades_of_their_v2_twins(self):
        import contextlib
        import io

        import v3_templates
        from prompt_link import prompt_texts
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(v3_templates.build_templates(apply=False), [],
                             "run: python tools/workflows/v2_workflows.py templates --apply")
        for name in v3_templates.V3_TEMPLATES:
            v2 = json.loads((v3_templates.TEMPLATES / f"{name}_V2.json").read_text(encoding="utf-8"))
            v3 = json.loads((v3_templates.TEMPLATES / f"{name}_V3.json").read_text(encoding="utf-8"))
            self.assertEqual(v3["extra"]["st_version"], "V3")
            self.assertEqual(prompt_texts(v3), v3_upgrade.instance_prompts(v3_upgrade.prompt_instance(v2)))


if __name__ == "__main__":
    unittest.main()
