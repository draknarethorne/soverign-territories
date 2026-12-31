"""prompt_link.py: the Python twin of web/prompt_link.js, checked against the fixture the JS test also uses."""

import copy
import json
from pathlib import Path
import unittest

import prompt_link

CASES = Path(__file__).resolve().parent / "sovereign_territories_nodes" / "tests" / "prompt_link_cases.json"


class PromptLinkTests(unittest.TestCase):
    def test_every_shared_case_gives_the_graph_the_js_gives(self):
        for case in json.loads(CASES.read_text(encoding="utf-8"))["cases"]:
            with self.subTest(case["name"]):
                graph = copy.deepcopy(case["graph"])
                target = next(n for n in graph["nodes"] if n["id"] == case["target"])
                prompt_link.link_prompt_nodes(graph, target, **case["args"])
                self.assertEqual(graph, case["expected"])

    def test_the_prompt_instance_is_found_before_and_after_linking(self):
        for case in json.loads(CASES.read_text(encoding="utf-8"))["cases"]:
            with self.subTest(case["name"]):
                for graph in (case["graph"], case["expected"]):
                    self.assertEqual(prompt_link.prompt_instance(graph)["id"], case["target"])
        self.assertIsNone(prompt_link.prompt_instance({"nodes": [{"id": 1, "type": "sg", "widgets_values": ["a", "b"]}]}))

    def test_readers_tell_a_v3_graph_from_a_v2_one(self):
        case = json.loads(CASES.read_text(encoding="utf-8"))["cases"][0]
        self.assertIsNone(prompt_link.prompt_texts(case["graph"]))
        self.assertEqual(prompt_link.swap_values(case["graph"]), list(prompt_link.SWAP_DEFAULTS))
        self.assertEqual(prompt_link.prompt_texts(case["expected"]), ["Pose: A.", "blurry"])
        self.assertEqual(prompt_link.swap_values(case["expected"]), [True, "kneeling", "", "_base_sets/female", ""])


if __name__ == "__main__":
    unittest.main()
