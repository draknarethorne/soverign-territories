"""Run from the repository root; ComfyUI and model dependencies are not required."""

from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]
sys.path.insert(0, str(PACKAGE))
import convert  # noqa: E402
from naming import DEFAULT_TEMPLATE, build_prefix, parse_identity  # noqa: E402


class FilenameNamingTests(unittest.TestCase):
    def test_source_name_and_large_id_survive_in_default_prefix(self):
        prefix, identity = build_prefix("drakness_image_7500527121164427158_944x1104.png")
        self.assertEqual(identity.image_id, "7500527121164427158")
        self.assertEqual(prefix, "POC/drakness/1_Alpha/1_Prime/drakness_7500527121164427158_Qwen_Image")
        self.assertEqual(identity.warnings, ())

    def test_names_with_underscores_and_shot_ids(self):
        identity = parse_identity(r"selected\Jane_Doe_shot_20260918101800_944x1104.png [input]")
        self.assertEqual((identity.name, identity.image_id), ("Jane_Doe", "20260918101800"))

    def test_library_pic_content_id_survives_into_generated_output(self):
        prefix, identity = build_prefix("catalina_pic_1A2b3c4d_944x1104.png")
        self.assertEqual((identity.name, identity.image_id), ("catalina", "pic_1a2b3c4d"))
        self.assertEqual(prefix, "POC/catalina/1_Alpha/1_Prime/catalina_pic_1a2b3c4d_Qwen_Image")
        self.assertEqual(identity.warnings, ())
        reloaded = parse_identity(prefix.rsplit("/", 1)[-1] + "_00001_.png [output]")
        self.assertEqual((reloaded.name, reloaded.image_id, reloaded.warnings),
                         ("catalina", "pic_1a2b3c4d", ()))
        edit, _ = build_prefix(
            "catalina_pic_1a2b3c4d.jpg", "Custom", "x/{name}/{name}_Qwen_Edit_Background_{id}",
        )
        reloaded_edit = parse_identity(edit + "_00001_.png [output]")
        self.assertEqual((reloaded_edit.name, reloaded_edit.image_id), ("catalina", "pic_1a2b3c4d"))
        self.assertEqual(parse_identity("various_pic_1a2b3c4d.png").name, "Unknown")

    def test_folder_paths_and_pasted_quotes_do_not_change_identity(self):
        for filename in (
            r"B:\Sovereign Territories\Various\Catalina\944x1104\gallery\full\catalina_pic_1a2b3c4d_944x1104.png",
            "people/catalina_pic_1a2b3c4d_944x1104.png [input]",
            '"B:\\Sovereign Territories\\Catalina\\catalina_pic_1a2b3c4d.jpg"',
            '"catalina_pic_1a2b3c4d.jpg"',
            "'catalina_pic_1a2b3c4d.jpg'",
        ):
            with self.subTest(filename=filename):
                identity = parse_identity(filename)
                self.assertEqual((identity.name, identity.image_id, identity.warnings),
                                 ("catalina", "pic_1a2b3c4d", ()))

    def test_edit_output_keeps_subject_and_source_id_when_loaded_into_alpha(self):
        edit, _ = build_prefix(
            "jacinta_alden_shot_20260922113957_944x1104.png",
            "Custom", "sovereign-females/{name}/0_Edit/background/{name}_Qwen_Edit_Background_{id}",
        )
        alpha, identity = build_prefix(
            edit + "_00001_.png [output]",
            "Custom", "sovereign-females/{name}/1_Alpha/1_Prime/{name}_Qwen_Alpha_1_Prime_{id}",
        )
        self.assertEqual(
            alpha, "sovereign-females/jacinta_alden/1_Alpha/1_Prime/jacinta_alden_Qwen_Alpha_1_Prime_20260922113957",
        )
        self.assertEqual(identity.warnings, ())

    def test_generated_qwen_handles_old_prefix_and_does_not_use_save_counter_as_id(self):
        for filename, expected_id in (
            ("Jane_Doe_7500527121164427158_Qwen_Image_00001_.png", "7500527121164427158"),
            ("Jane_Doe_qwen_Edit_file-0123456789ab_00001_.png", "file-0123456789ab"),
            ("Jane_Doe_Qwen_Alpha_1_00001_.png", "missing-id"),
            ("Jane_Doe_FireRed_Alpha_2_Bare_Base_20260922113957_00001_.png", "20260922113957"),
        ):
            with self.subTest(filename=filename):
                identity = parse_identity(filename, fallback_id="missing-id")
                self.assertEqual((identity.name, identity.image_id), ("Jane_Doe", expected_id))
        self.assertEqual(parse_identity("Female_Qwen_Edit_20260922113957_00001_.png").name, "Unknown")

    def test_missing_parts_fall_back_independently(self):
        named = parse_identity("Angelica_photo_944x1104.png")
        self.assertEqual(named.name, "Angelica")
        self.assertTrue(named.image_id.startswith("file-"))
        self.assertEqual(len(named.warnings), 1)
        generic = parse_identity("various_image_7500732784539999043.png")
        self.assertEqual((generic.name, generic.image_id), ("Unknown", "7500732784539999043"))
        numeric = parse_identity("7500732784539999043.png")
        self.assertEqual((numeric.name, numeric.image_id), ("Unknown", "7500732784539999043"))
        self.assertEqual(parse_identity("alpha_male_photo_944x1104.png").name, "Unknown")

    def test_unrecognized_filename_has_stable_fallbacks_and_override(self):
        first = parse_identity("holiday.png")
        second = parse_identity(r"another\holiday.png")
        self.assertEqual(first, second)
        self.assertEqual(len(first.warnings), 2)
        override = parse_identity("holiday.png", "Test Person", "test-001")
        self.assertEqual((override.name, override.image_id), ("Test Person", "test-001"))

    def test_preset_and_custom_template(self):
        filename = "Jane_image_123.png"
        prefix, _ = build_prefix(filename, "By source image")
        self.assertEqual(prefix, "POC/Jane/123/Jane_123_Qwen_Image")
        prefix, _ = build_prefix(filename, "Custom", r"Tests\{name}\{source_stem}_{id}")
        self.assertEqual(prefix, "Tests/Jane/Jane_image_123_123")

    def test_unsafe_paths_and_invalid_placeholders_fail_explicitly(self):
        for template in (
            "../{name}", "/{name}", "C:/{name}", "{name}//{id}", "{name}/",
            "CON/{id}", "{name}/..", "{name}/bad.", "{workflow}", "{name.upper}",
            "{id!r}", "{id:>20}", "{",
        ):
            with self.subTest(template=template), self.assertRaises(ValueError):
                build_prefix("Jane_image_123.png", "Custom", template)
        with self.assertRaises(ValueError):
            build_prefix("Jane_image_123.png", "Unknown layout")
        with self.assertRaises(ValueError):
            parse_identity("")

    def test_untrusted_names_cannot_inject_path_components(self):
        prefix, identity = build_prefix('Jane:Test_image_123.png')
        self.assertEqual(identity.name, "Jane-Test")
        self.assertEqual(prefix, "POC/Jane-Test/1_Alpha/1_Prime/Jane-Test_123_Qwen_Image")


class FakeLoadImage:
    RETURN_TYPES = ("IMAGE", "MASK")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image": (["example.png"], {"image_upload": True})}}

    @classmethod
    def IS_CHANGED(cls, image):
        return "core-hash"

    @classmethod
    def VALIDATE_INPUTS(cls, image):
        return True

    def load_image(self, image):
        return "image-tensor", "mask-tensor"


class NodeIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        core = types.ModuleType("nodes")
        core.LoadImage = FakeLoadImage
        spec = importlib.util.spec_from_file_location(
            "st_filename_poc_test", PACKAGE / "__init__.py",
            submodule_search_locations=[str(PACKAGE)],
        )
        cls.module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.module
        with patch.dict(sys.modules, {"nodes": core}):
            spec.loader.exec_module(cls.module)

    @classmethod
    def tearDownClass(cls):
        for name in ("st_filename_poc_test.naming", "st_filename_poc_test"):
            sys.modules.pop(name, None)

    def test_loader_delegates_without_changing_pixels_mask_or_selected_filename(self):
        with patch.object(FakeLoadImage, "load_image", return_value=("pixels", "mask")) as load:
            result = self.module.STPOCLoadImage().load_with_filename("Jane_image_123.png")
        load.assert_called_once_with("Jane_image_123.png")
        self.assertEqual(result, ("pixels", "mask", "Jane_image_123.png"))
        self.assertIs(self.module.STPOCLoadImage.INPUT_TYPES.__func__, FakeLoadImage.INPUT_TYPES.__func__)
        self.assertIs(self.module.STPOCLoadImage.IS_CHANGED.__func__, FakeLoadImage.IS_CHANGED.__func__)
        self.assertIs(self.module.STPOCLoadImage.VALIDATE_INPUTS.__func__, FakeLoadImage.VALIDATE_INPUTS.__func__)

    def test_prefix_node_exposes_fallback_status_and_logs_warning(self):
        node = self.module.STPOCFilenamePrefix()
        with self.assertLogs(self.module.LOGGER, level="WARNING"):
            prefix, name, image_id, status = node.make_prefix("holiday.png", "Prime study", DEFAULT_TEMPLATE, "Unknown", "")
        self.assertEqual(name, "Unknown")
        self.assertIn(image_id, prefix)
        self.assertIn("No reliable person name", status)
        self.assertIn("No reliable image ID", status)

    def test_loader_does_not_swallow_core_loading_errors(self):
        with patch.object(FakeLoadImage, "load_image", side_effect=OSError("unreadable image")):
            with self.assertRaisesRegex(OSError, "unreadable image"):
                self.module.STPOCLoadImage().load_with_filename("missing.png")

    def test_workflow_wires_filename_to_prefix_and_prefix_to_standard_saver(self):
        workflow = json.loads((ROOT / "workflows" / "_templates" / "ST2_Qwen_Edit_V2.json").read_text(encoding="utf-8"))
        prefix = assert_wired(self, workflow)
        self.assertEqual(prefix["widgets_values"], ["Prime study", DEFAULT_TEMPLATE, "Unknown", ""])
        original = json.loads((ROOT / "workflows" / "_templates" / "ST2_Qwen_Edit.json").read_text(encoding="utf-8"))
        self.assertEqual(workflow["definitions"], original["definitions"])


def assert_wired(test, workflow):
    nodes = {node["id"]: node for node in workflow["nodes"]}
    loader = next(node for node in nodes.values() if node["type"] == "STPOCLoadImage")
    prefix = next(node for node in nodes.values() if node["type"] == "STPOCFilenamePrefix")
    saver = next(node for node in nodes.values() if node["type"] == "SaveImage")
    links = {link[0]: link for link in workflow["links"]}
    for destination, input_name, source, output_slot, kind in (
        (prefix, "filename", loader, 2, "STRING"),
        (saver, "filename_prefix", prefix, 0, "STRING"),
    ):
        slot = next(i for i, item in enumerate(destination["inputs"]) if item["name"] == input_name)
        link_id = destination["inputs"][slot]["link"]
        test.assertEqual(links[link_id], [link_id, source["id"], output_slot, destination["id"], slot, kind])
        test.assertIn(link_id, source["outputs"][output_slot]["links"])
    for link_id, source_id, output_slot, target_id, input_slot, kind in workflow["links"]:
        test.assertIn(link_id, nodes[source_id]["outputs"][output_slot]["links"])
        test.assertEqual(nodes[target_id]["inputs"][input_slot]["link"], link_id)
        test.assertEqual(nodes[source_id]["outputs"][output_slot]["type"], kind)
        test.assertEqual(nodes[target_id]["inputs"][input_slot]["type"], kind)
    test.assertGreaterEqual(workflow["last_node_id"], max(nodes))
    test.assertGreaterEqual(workflow["last_link_id"], max(links))
    return prefix


class ConvertTests(unittest.TestCase):
    def static(self, prefix="sovereign-females/female/0_Edit/background/Female_Qwen_Edit_Background"):
        workflow = json.loads((ROOT / "workflows" / "_templates" / "ST2_Qwen_Edit.json").read_text(encoding="utf-8"))
        save = next(node for node in workflow["nodes"] if node["type"] == "SaveImage")
        save["widgets_values"][0] = prefix
        return workflow

    def test_conversion_matches_template_wiring_and_changes_nothing_else(self):
        original = self.static()
        converted, template, warnings = convert.convert(original, stem="Female_Qwen_Edit_Background")
        self.assertEqual(template, "sovereign-females/{name}/0_Edit/background/{name}_Qwen_Edit_Background_{id}")
        self.assertEqual(warnings, [])
        prefix = assert_wired(self, converted)
        self.assertEqual(prefix["widgets_values"], ["Custom", template, "Unknown", ""])
        self.assertEqual(converted["definitions"], original["definitions"])
        before = {node["id"]: node for node in original["nodes"]}
        for node in converted["nodes"]:
            if node["id"] in before and node["type"] not in ("STPOCLoadImage", "SaveImage"):
                self.assertEqual(node, before[node["id"]])
        with self.assertRaisesRegex(convert.Skip, "already converted"):
            convert.convert(converted)

    def test_template_from_hand_made_and_explicit_hero_prefixes(self):
        self.assertEqual(convert.name_template("Drakness/0_Edit/Drakness_Edit_Bg", "Drakness"),
                         "{name}/0_Edit/{name}_Edit_Bg_{id}")
        self.assertEqual(convert.guess_hero("0a_Action_Bikini_Pool", "POC/0_Test/Qwen_Bikini_Pool"), "")
        self.assertEqual(convert.name_template("POC/0_Test/Qwen_Bikini_Pool", ""),
                         "{name}/POC/0_Test/{name}_Qwen_Bikini_Pool_{id}")

    def test_ineligible_graphs_are_skipped(self):
        workflow = self.static()
        workflow["nodes"].append(dict(next(n for n in workflow["nodes"] if n["type"] == "LoadImage"), id=9999))
        with self.assertRaisesRegex(convert.Skip, "found 2 and 1"):
            convert.convert(workflow)

    def test_in_place_backs_up_first_and_is_repeat_safe(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            root, backups = Path(scratch, "workflows"), Path(scratch, "backups")
            source = root / "0_Edit" / "Drakness_Edit_Bg.json"
            source.parent.mkdir(parents=True)
            original = json.dumps(self.static("Drakness/0_Edit/Drakness_Edit_Bg"))
            source.write_text(original, encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit):
                    convert.main(["inplace", str(root), "--apply"])
                convert.main(["inplace", str(root), "--backup-dir", str(backups), "--apply"])
                first = source.read_text(encoding="utf-8")
                convert.main(["inplace", str(root), "--backup-dir", str(backups), "--apply"])
            self.assertEqual(source.read_text(encoding="utf-8"), first)
            saved = list(backups.rglob("Drakness_Edit_Bg.json"))
            self.assertEqual([path.read_text(encoding="utf-8") for path in saved], [original])
            assert_wired(self, json.loads(first))


if __name__ == "__main__":
    unittest.main()
