"""Run from the repository root; ComfyUI and model dependencies are not required."""

import collections
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[2]
sys.path.insert(0, str(PACKAGE))
sys.path.insert(0, str(PACKAGE.parent))
import v2_workflows as convert  # noqa: E402
import naming  # noqa: E402
from naming import (  # noqa: E402
    DEFAULT_LAYOUT, DEFAULT_TEMPLATE, LAYOUT_CHOICES, LAYOUTS, build_prefix, derive_source, parse_identity,
    prompt_engine, trace_source, workspace_group,
)

PRIME = "POC/{name}/1_Alpha/1_Prime/{name}_{id}_Qwen_Image"


class FilenameNamingTests(unittest.TestCase):
    def test_source_name_and_large_id_survive_in_default_prefix(self):
        prefix, identity = build_prefix("drakness_image_7500527121164427158_944x1104.png", "Custom", PRIME)
        self.assertEqual(identity.image_id, "7500527121164427158")
        self.assertEqual(prefix, "POC/drakness/1_Alpha/1_Prime/drakness_7500527121164427158_Qwen_Image")
        self.assertEqual(identity.warnings, ())

    def test_names_with_underscores_and_shot_ids(self):
        identity = parse_identity(r"selected\Jane_Doe_shot_20260918101800_944x1104.png [input]")
        self.assertEqual((identity.name, identity.image_id), ("Jane_Doe", "20260918101800"))

    def test_library_pic_content_id_survives_into_generated_output(self):
        prefix, identity = build_prefix("catalina_pic_1A2b3c4d_944x1104.png", "Custom", PRIME)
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
        prefix, _ = build_prefix(filename, "Person folder", group="g", stage="s", label="l", engine="E")
        self.assertEqual(prefix, "g/Jane/Jane/s/e/E_l_123")
        self.assertNotIn("Prime study", LAYOUT_CHOICES)
        with self.assertRaises(ValueError):
            build_prefix(filename, "By source image")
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
        prefix, identity = build_prefix('Jane:Test_image_123.png', "Custom", PRIME)
        self.assertEqual(identity.name, "Jane-Test")
        self.assertEqual(prefix, "POC/Jane-Test/1_Alpha/1_Prime/Jane-Test_123_Qwen_Image")

    def test_category_and_character_come_from_the_input_folder(self):
        for filename, expected in (
            ("Angels/Angelica/angelica_vale_image_7513772789697085962_944x1104.png",
             ("Angels", "Angelica", "angelica_vale", "7513772789697085962")),
            ("Models/petra_cole/petra_cole_image_7513773530805044436_944x1104.png",
             ("Models", "petra_cole", "petra_cole", "7513773530805044436")),
            (r"B:\Universe\Sisters\Drakness\944x1104\gallery\full\molly_duval_image_7500527121164427158_944x1104.png",
             ("Sisters", "Drakness", "molly_duval", "7500527121164427158")),
            ("molly_duval_image_7500527121164427158_944x1104.png", ("", "molly_duval", "molly_duval", "7500527121164427158")),
            ("sovereign-test/sarazin/1_Alpha/1_Prime/Sarazin_Qwen_Alpha_1_Prime_00001_.png [output]",
             ("", "Sarazin", "Sarazin", None)),
        ):
            with self.subTest(filename=filename):
                identity = parse_identity(filename)
                got = (identity.category, identity.character, identity.name, identity.image_id)
                self.assertEqual(got[:3], expected[:3])
                if expected[3]:
                    self.assertEqual(got[3], expected[3])
        override = parse_identity("Models/petra_cole/petra_cole_image_7513773530805044436_944x1104.png", character="Sarazin")
        self.assertEqual((override.category, override.character, override.name), ("Models", "Sarazin", "petra_cole"))

    def test_presets_fill_workflow_fields_and_keep_character_person_and_id(self):
        source = "Angels/Angelica/angelica_vale_image_7513772789697085962_944x1104.png"
        fields = dict(group="sovereign-females", stage="0_Edit\\background", label="Qwen_Edit_Background")
        expected = {
            "Character folder, person file":
                "sovereign-females/Angelica/0_Edit/background/qwen/angelica_vale_Qwen_Edit_Background_7513772789697085962",
            "Character folder and file":
                "sovereign-females/Angelica/0_Edit/background/qwen/Angelica_Qwen_Edit_Background_angelica_vale_7513772789697085962",
            "Category and character folders":
                "sovereign-females/Angels/Angelica/0_Edit/background/qwen/angelica_vale_Qwen_Edit_Background_7513772789697085962",
            "Person folder":
                "sovereign-females/Angelica/angelica_vale/0_Edit/background/qwen/Qwen_Edit_Background_7513772789697085962",
            "Variant below engine":
                "sovereign-females/Angels/Angelica/0_Edit/background/qwen/angelica_vale_Qwen_Edit_Background_7513772789697085962",
            "Engine before stage":
                "sovereign-females/Angels/Angelica/qwen/0_Edit/background/angelica_vale_Qwen_Edit_Background_7513772789697085962",
            "Engine first":
                "sovereign-females/qwen/Angels/Angelica/0_Edit/background/angelica_vale_Qwen_Edit_Background_7513772789697085962",
        }
        self.assertEqual(LAYOUT_CHOICES[0], "Custom")
        self.assertTrue(set(expected) < set(LAYOUT_CHOICES))
        for layout, prefix in expected.items():
            with self.subTest(layout=layout):
                self.assertEqual(build_prefix(source, layout, **fields)[0], prefix)
        # With a variant, every preset puts it straight after the stage folders, except Variant below engine.
        for layout, prefix in expected.items():
            with self.subTest(layout=layout, variant="Basic"):
                folders = prefix.rsplit("/", 1)[0].split("/")
                at = folders.index("qwen") + 1 if layout == "Variant below engine" else folders.index("background") + 1
                want = "/".join(folders[:at] + ["Basic"] + folders[at:]) + "/" + prefix.rsplit("/", 1)[1]
                self.assertEqual(build_prefix(source, layout, **fields, variant="Basic")[0], want)
        self.assertEqual(build_prefix(source, "Custom", **fields)[0], expected["Category and character folders"])
        custom, _ = build_prefix(source, "Custom", "{group}/{character}/{stage}/{character}_{label}_{id}", **fields)
        self.assertEqual(custom, "sovereign-females/Angelica/0_Edit/background/Angelica_Qwen_Edit_Background_7513772789697085962")
        # Nothing to name the stage or label by (no fields, no workflow path): the no-path layout, with notes.
        bare, identity = build_prefix(source, "Character folder, person file", group="sovereign-females")
        self.assertEqual(bare, "Angels/Angelica/angelica_vale_7513772789697085962")
        self.assertIn("no workflow path", identity.warnings[0])
        self.assertIn("No engine", identity.warnings[1])
        loose, identity = build_prefix("molly_duval_image_7500527121164427158.png", "Category and character folders", **fields)
        self.assertTrue(loose.startswith("sovereign-females/Unsorted/molly_duval/"))
        self.assertIn("Unsorted", identity.warnings[-1])

    def test_blank_fields_come_from_the_workflow_path(self):
        background = ["0b_Background.json", "0b_Background_Basic.json", "0b_Background_Bust.json",
                      "0b_Background_Custom_Bare.json", "notes.txt", "0b_Background_Basic - Copy.json"]
        for source, neighbours, expected in (
            ("_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json", background,
             ("_custom/Curated/0_Edit/0b_Background", "0b_Background_Basic", "Basic", "")),
            # The main workflow keeps the folder; an underscored name is one dashed folder (SC13-D16).
            ("_custom/Curated/0_Edit/0b_Background/0b_Background.json", background,
             ("_custom/Curated/0_Edit/0b_Background", "0b_Background", "", "")),
            ("_custom/Curated/0_Edit/0b_Background/0b_Background_Custom_Bare.json", background,
             ("_custom/Curated/0_Edit/0b_Background", "0b_Background_Custom_Bare", "Custom-Bare", "")),
            ("_custom/Curated/0_Edit/0b_Background/qwen21/0b_Background_Qwen21_Basic.json",
             ["0b_Background_Qwen21.json", "0b_Background_Qwen21_Basic.json", "0b_Background_Basic.json"],
             ("_custom/Curated/0_Edit/0b_Background", "0b_Background_Basic", "Basic", "Qwen21")),
            # Without neighbours a workflow is alone in its folder: no variant.
            ("_custom/Curated/0_Edit/0p_Pose/0p_Pose_Relaxed_Front.json", [],
             ("_custom/Curated/0_Edit/0p_Pose", "0p_Pose_Relaxed_Front", "", "")),
            ("_originals/Drakness/4_Wardrobe/armor/Armor_Alchemist.json", ["Armor.json", "Armor_Alchemist.json"],
             ("_originals/Drakness/4_Wardrobe/armor", "Wardrobe_Armor_Alchemist", "Alchemist", "")),
            # A ComfyUI save counter is not part of the name.
            ("_originals/1_Alpha/Angelica_Qwen_Alpha_2_Bare_Crop_00038_.json",
             ["Angelica_Qwen_Alpha_2_Bare.json", "Angelica_Qwen_Alpha_2_Bare_Crop_00038_.json"],
             ("_originals/1_Alpha", "Alpha_2_Bare_Crop", "Crop", "Qwen")),
            ("Sarazin/1_Alpha/1_Prime/Sarazin_Qwen_Alpha_1_Prime.json", [], ("1_Alpha/1_Prime", "Alpha_1_Prime", "", "Qwen")),
            ("_custom/Curated/9_Heroes/Sarazin.json", [], ("_custom/Curated/9_Heroes", "Heroes_Sarazin", "", "")),
            # The label shows the LAST stage folder once: kept when the name holds its code or word (Scene for
            # 5_Scenes), added when missing; the SC13k rename of the 4_Wardrobe pair gives Stance its own variant.
            ("_originals/Drakness/4_Wardrobe/4_Wardrobe_Armor_Raven.json", [],
             ("_originals/Drakness/4_Wardrobe", "4_Wardrobe_Armor_Raven", "", "")),
            ("_originals/5_Scenes/Scene_Battle.json", [], ("_originals/5_Scenes", "Scene_Battle", "", "")),
            ("_originals/Drakness/4_Wardrobe/Qwen_Armor_Raven_Stance.json",
             ["Qwen_Armor_Raven.json", "Qwen_Armor_Raven_Stance.json"],
             ("_originals/Drakness/4_Wardrobe", "Wardrobe_Armor_Raven_Stance", "Stance", "Qwen")),
            ("Root.json", [], ("", "Root", "", "")),
            ("notes.txt", [], ("", "", "", "")),
        ):
            with self.subTest(source=source):
                found = derive_source(source, neighbours)
                self.assertEqual((found.stage, found.label, found.variant, found.engine), expected)
        photo = "Sisters/Drakness/drakness_image_7500527121164427158_944x1104.png"
        basic = "_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json"
        qwen21 = {"4": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_edit_fp8.safetensors"}}}
        tail = "drakness_Qwen21_0b_Background_Basic_7500527121164427158"
        with patch.object(naming, "neighbour_files", return_value=background):
            prefix, identity = build_prefix(photo, DEFAULT_LAYOUT, workspace="Sovereign Test", source=basic, prompt=qwen21)
            self.assertEqual(prefix, f"sovereign-test/Sisters/Drakness/_custom/Curated/0_Edit/0b_Background/Basic/qwen21/{tail}")
            self.assertEqual(identity.warnings, ())
            # A filled field overrides: the variant over the derived one, the group over the workspace's.
            prefix, _ = build_prefix(photo, DEFAULT_LAYOUT, group="g", variant="Bust", workspace="Sovereign Test",
                                     source=basic, prompt=qwen21)
            self.assertEqual(prefix, f"g/Sisters/Drakness/_custom/Curated/0_Edit/0b_Background/Bust/qwen21/{tail}")
        # A path folder that only matches the variant in case (enhance, Enhance) stays: it is no older variant step.
        enhance = ["Female_Qwen_Edit_Enhance.json", "Female_Qwen_Edit_Enhance_Basic.json",
                   "Female_Qwen_Edit_Enhance_Enhance.json"]
        with patch.object(naming, "neighbour_files", return_value=enhance):
            prefix, _ = build_prefix(photo, DEFAULT_LAYOUT, group="g", source="Female/0_Edit/enhance/" + enhance[2],
                                     prompt={"4": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_edit.gguf"}}})
        self.assertEqual(prefix, "g/Sisters/Drakness/0_Edit/enhance/Enhance/qwen/"
                                 "drakness_Qwen_Edit_Enhance_Enhance_7500527121164427158")
        # Hand-made branches never share output: the same workflow in _custom and _dynamic keeps its _ root, and a
        # folder naming the input's character (_originals/Drakness) is left out, as {character} shows it.
        qwen = {"4": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_edit.gguf"}}}
        with patch.object(naming, "neighbour_files", return_value=[]):
            paths = [build_prefix(photo, DEFAULT_LAYOUT, group="g", source=f"{root}/2_Scene/Scene_Battle.json",
                                  prompt=qwen)[0] for root in ("_custom/Curated", "_dynamic", "_originals/Drakness")]
        self.assertEqual(paths, [f"g/Sisters/Drakness/{root}/2_Scene/qwen/drakness_Qwen_Scene_Battle_7500527121164427158"
                                 for root in ("_custom/Curated", "_dynamic", "_originals")])
        # Stripping a stage that is only the variant leaves the stage out, with a note.
        prefix, identity = build_prefix(photo, DEFAULT_LAYOUT, group="g", stage="Basic", label="l", engine="E",
                                        variant="Basic", source=basic)
        self.assertEqual(prefix, "g/Sisters/Drakness/Basic/e/drakness_E_l_7500527121164427158")
        self.assertIn("No stage", identity.warnings[0])

    def test_engine_comes_from_the_model_and_a_disagreeing_label_is_noted(self):
        firered = {"7": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "FireRed_Image_v1.safetensors"}},
                   "8": {"class_type": "SaveImage", "inputs": {"filename_prefix": "x"}}}
        self.assertEqual(prompt_engine(firered), "FireRed")
        self.assertEqual(prompt_engine({"1": {"class_type": "SaveImage", "inputs": {}}}), "")
        photo = "Jane_image_123.png"
        self.assertEqual(build_prefix(photo, "Person folder", group="g", stage="s", label="Edit", prompt=firered)[0],
                         "g/Jane/Jane/s/firered/FireRed_Edit_123")
        prefix, identity = build_prefix(photo, "Person folder", group="g", stage="s", label="Qwen21_Edit", prompt=firered)
        self.assertEqual(prefix, "g/Jane/Jane/s/firered/FireRed_Edit_123")
        self.assertTrue(any("runs FireRed" in w and "Qwen21" in w for w in identity.warnings), identity.warnings)
        # A filled engine field still wins over the model.
        self.assertEqual(build_prefix(photo, "Person folder", group="g", stage="s", label="Edit", engine="Qwen21",
                                      prompt=firered)[0], "g/Jane/Jane/s/qwen21/Qwen21_Edit_123")
        self.assertEqual(workspace_group("Viper UI"), "viper-ui")
        self.assertEqual(workspace_group(" Sovereign Test "), "sovereign-test")

    def test_trace_follows_saved_prompts_back_to_the_original_photo(self):
        original = "Models/petra_cole/petra_cole_image_7513773530805044436_944x1104.png"
        prime = "sovereign-test/sarazin/1_Alpha/1_Prime/Sarazin_Qwen_Alpha_1_Prime_00001_.png [output]"
        bare = "sovereign-test/sarazin/1_Alpha/2_Bare/Sarazin_Qwen_Alpha_2_Bare_Figure_00001_.png [output]"
        saved = {
            prime: {"12": {"class_type": "LoadImage", "inputs": {"image": original}}, "9": {"class_type": "SaveImage", "inputs": {}}},
            bare: {"41": {"class_type": "STLoadImage", "inputs": {"image": prime}}},
        }
        self.assertEqual(trace_source(bare, saved.get), original)
        self.assertEqual(trace_source(original, saved.get), original)
        identity = parse_identity(trace_source(bare, saved.get), character="Sarazin")
        self.assertEqual((identity.character, identity.name, identity.image_id),
                         ("Sarazin", "petra_cole", "7513773530805044436"))
        two = {prime: {"1": {"class_type": "LoadImage", "inputs": {"image": "a.png"}},
                       "2": {"class_type": "LoadImage", "inputs": {"image": "b.png"}}}}
        self.assertEqual(trace_source(prime, two.get), prime)
        loop = {prime: {"1": {"class_type": "LoadImage", "inputs": {"image": bare}}},
                bare: {"1": {"class_type": "LoadImage", "inputs": {"image": prime}}}}
        self.assertEqual(trace_source(prime, loop.get), bare)
        self.assertEqual(trace_source(prime, lambda image: None), prime)

    def test_trace_and_identity_read_qwen21_renders_kept_as_inputs(self):
        original = "Sisters/Drakness/molly_duval_image_7500527121164427158_1248x1664.png"
        keeper = "Sisters/Drakness/Keepers/1_Alpha/molly_duval_Qwen21_Alpha_2_Bare_Figure_file-11930f4f90a8_00001.png"
        saved = {keeper: {"5": {"class_type": "STLoadImage", "inputs": {"image": original}}}}
        self.assertEqual(trace_source(keeper, saved.get), original)
        identity = parse_identity(keeper)
        self.assertEqual((identity.name, identity.image_id), ("molly_duval", "file-11930f4f90a8"))

    def test_a_generated_heros_folder_and_deploy_folders_above_it_leave_the_stage(self):
        for source, stage in (
            ("female/Angelica/7_Video/backstage/Angelica_MiniMax_Video_Backstage_Fitting.json", "7_Video/backstage"),
            ("corin-tidewalker/1_Alpha/1_Prime/CorinTidewalker_Qwen_Alpha_1_Prime.json", "1_Alpha/1_Prime"),
            ("sovereign-territories/brand/icon/SovereignTerritories_Qwen_Brand_Icon_Darkness.json", "brand/icon"),
            # A hand-made branch keeps every folder, a hero-named one included.
            ("_custom/Curated/Angelica/0_Edit/Angelica_Qwen_Edit_Basic.json", "_custom/Curated/Angelica/0_Edit"),
        ):
            with self.subTest(source=source):
                self.assertEqual(derive_source(source, []).stage, stage)

    def test_a_text_to_image_render_is_named_from_the_workflow(self):
        brand = "sovereign-territories/brand/icon/SovereignTerritories_Qwen_Brand_Icon_Darkness.json"
        with patch.object(naming, "neighbour_files", return_value=[]):
            prefix, identity = build_prefix("", DEFAULT_LAYOUT, workspace="Sovereign Territories", source=brand)
            self.assertEqual(prefix, "sovereign-territories/SovereignTerritories/brand/icon/qwen/"
                                     "SovereignTerritories_Qwen_Brand_Icon_Darkness")
            self.assertEqual(identity.warnings, ())
            prefix, _ = build_prefix("", DEFAULT_LAYOUT, character="Crest", workspace="Sovereign Territories", source=brand)
            self.assertEqual(prefix, "sovereign-territories/Crest/brand/icon/qwen/Crest_Qwen_Brand_Icon_Darkness")
            # A hand-made text workflow has no hero: the fallback name, and a fallback id when one is given.
            prefix, _ = build_prefix("", DEFAULT_LAYOUT, fallback_id="v1", workspace="Sovereign Test",
                                     source="_custom/Curated/SovereignTerritories/Qwen_Logo_Text.json")
            self.assertEqual(prefix, "sovereign-test/_custom/Curated/SovereignTerritories/qwen/Unknown_Qwen_Logo_Text_v1")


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
        for name in ("st_filename_poc_test.naming", "st_filename_poc_test.folders", "st_filename_poc_test"):
            sys.modules.pop(name, None)

    def test_loader_delegates_without_changing_pixels_mask_or_selected_filename(self):
        with patch.object(FakeLoadImage, "load_image", return_value=("pixels", "mask")) as load:
            result = self.module.STLoadImage().load_with_filename("Jane_image_123.png")
        load.assert_called_once_with("Jane_image_123.png")
        self.assertEqual(result, ("pixels", "mask", "Jane_image_123.png", "Jane_image_123.png"))
        self.assertEqual(self.module.STLoadImage.INPUT_TYPES(), FakeLoadImage.INPUT_TYPES())

    def test_loader_also_lists_category_images_so_batch_selections_are_not_missing(self):
        with tempfile.TemporaryDirectory() as root, patch.object(self.module, "input_root", return_value=root):
            keepers = Path(root) / "Sisters" / "Drakness" / "Keepers"
            keepers.mkdir(parents=True)
            (keepers / "a.png").write_bytes(b"")
            (Path(root) / "clipspace").mkdir()
            (Path(root) / "clipspace" / "b.png").write_bytes(b"")
            files, options = self.module.STLoadImage.INPUT_TYPES()["required"]["image"]
        self.assertEqual(files, ["example.png", "Sisters/Drakness/Keepers/a.png"])
        self.assertEqual(options, {"image_upload": True})

    def test_folder_queue_node_offers_the_input_folders_and_never_runs(self):
        queue = self.module.STFolderQueue
        with tempfile.TemporaryDirectory() as root, patch.object(self.module, "input_root", return_value=root):
            (Path(root) / "Sisters" / "Drakness").mkdir(parents=True)
            types = queue.INPUT_TYPES()["required"]
        self.assertEqual(list(types), ["queue_folder", "max_images_per_character", "runs_per_image"])
        self.assertEqual(types["queue_folder"][0], ["(all categories)", "Sisters", "Sisters/Drakness"])
        self.assertEqual(types["max_images_per_character"][1]["default"], 10)
        # No outputs, and a folder this workspace lacks still validates.
        self.assertEqual((queue.RETURN_TYPES, getattr(queue, "OUTPUT_NODE", False)), ((), False))
        self.assertIs(queue.VALIDATE_INPUTS(queue_folder="Angels/Gone", max_images_per_character=25, runs_per_image=2), True)

    def test_queue_folder_listing_walks_categories_with_a_per_character_cap(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            for rel in ([f"Sisters/Drakness/d{i:02}.png" for i in range(8)]
                        + [f"Sisters/Drakness/edits/e{i:02}.png" for i in range(5)]
                        + ["Sisters/Drakness/notes.txt", "Sisters/Drakness/archive/old.png", "Sisters/Draknara/b.JPG",
                           "Angels/Angelica/a.png", "archive/x.png", "3d/y.png", "loose.png"]):
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                (base / rel).write_bytes(b"")
            with patch.object(self.module, "input_root", return_value=root):
                everything, status = self.module.queue_folder_listing("(all categories)")
                sisters, _ = self.module.queue_folder_listing("Sisters/Drakness")
                edits, _ = self.module.queue_folder_listing("Sisters/Drakness/edits")
                wider, _ = self.module.queue_folder_listing("Sisters/Drakness", "12")
                refused = [self.module.queue_folder_listing(f)[1] for f in ("../x", "archive", "Sisters/Drakness/archive", "Nope")]
                refused += [self.module.queue_folder_listing("Sisters", cap)[1] for cap in ("0", "501", "ten")]
        self.assertEqual(status, 200)
        # The cap covers the character's whole tree: 8 of its own images, then the first 2 from its subfolder.
        drakness = [f"Sisters/Drakness/d{i:02}.png" for i in range(8)] + ["Sisters/Drakness/edits/e00.png",
                                                                         "Sisters/Drakness/edits/e01.png"]
        self.assertEqual(everything["images"], ["Angels/Angelica/a.png", "Sisters/Draknara/b.JPG", *drakness])
        self.assertEqual(sisters["images"], drakness)
        self.assertEqual(edits["images"], [f"Sisters/Drakness/edits/e{i:02}.png" for i in range(5)])
        self.assertEqual((wider["cap"], len(wider["images"])), (12, 12))
        self.assertEqual(refused, [400] * 7)

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_queue_folder_script_queues_each_image_and_restores_the_selection(self):
        for script in ("folder_queue.test.mjs", "batch_queue.test.mjs", "jobs_view.test.mjs", "compose.test.mjs",
                       "single_queue.test.mjs", "templates.test.mjs", "upgrade.test.mjs", "stamp.test.mjs",
                       "queue_routes.test.mjs", "adaptations.test.mjs", "prompt_link.test.mjs", "scene_render.test.mjs",
                       "adaptation_jobs.test.mjs", "workflow_stamps.test.mjs", "v3_upgrade.test.mjs",
                       "node_fit.test.mjs", "st_picker.test.mjs"):
            result = subprocess.run(["node", str(PACKAGE / "tests" / script)], capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, f"{script}: {result.stderr}")

    def test_prefix_node_exposes_fallback_status_and_logs_warning(self):
        node = self.module.STFilenamePrefix()
        with self.assertLogs(self.module.LOGGER, level="WARNING"):
            result = node.make_prefix("holiday.png", "Custom", PRIME, "Unknown", "")
        out = dict(zip(self.module.STFilenamePrefix.RETURN_NAMES, result))
        self.assertEqual(out["name"], "Unknown")
        self.assertIn(out["id"], out["filename_prefix"])
        self.assertIn("No reliable person name", out["status"])
        self.assertIn("No reliable image ID", out["status"])
        self.assertEqual(list(self.module.STFilenamePrefix.RETURN_NAMES), list(convert.OUTPUTS))

    def test_engine_and_variant_are_fields_of_their_own_and_appear_once(self):
        node = self.module.STFilenamePrefix()
        source = "Models/victorya_vale/victorya_vale_image_7527116104757984298_944x1104.png"
        fields = ("Unknown", "", "sovereign-females", "4_Wardrobe/armor/themes", "Armor_Alchemist", "", "Qwen21", "Alchemist")
        tail = "victorya_vale_Qwen21_Armor_Alchemist_7527116104757984298"
        for template, folders in (
            (DEFAULT_TEMPLATE, "Models/victorya_vale/4_Wardrobe/armor/themes/Alchemist/qwen21"),
            (LAYOUTS["Variant below engine"], "Models/victorya_vale/4_Wardrobe/armor/themes/qwen21/Alchemist"),
            (LAYOUTS["Engine before stage"], "Models/victorya_vale/qwen21/4_Wardrobe/armor/themes/Alchemist"),
        ):
            with self.subTest(template=template):
                result = node.make_prefix(source, "Custom", template, *fields)
                self.assertEqual(result[0], f"sovereign-females/{folders}/{tail}")
        out = dict(zip(node.RETURN_NAMES, node.make_prefix(source, "Custom", DEFAULT_TEMPLATE, *fields)))
        # {stage} never holds the variant: the variant has its folder of its own.
        self.assertEqual((out["engine"], out["variant"], out["stage"], out["label"]),
                         ("Qwen21", "Alchemist", "4_Wardrobe/armor/themes", "Armor_Alchemist"))
        self.assertIn("variant: Alchemist", out["summary"])
        self.assertTrue(out["summary"].endswith("prefix: " + out["filename_prefix"]))
        # A stage already ending in the filled variant names it once.
        doubled = (*fields[:3], "4_Wardrobe/armor/themes/Alchemist", *fields[4:])
        self.assertEqual(node.make_prefix(source, "Custom", DEFAULT_TEMPLATE, *doubled)[0],
                         f"sovereign-females/Models/victorya_vale/4_Wardrobe/armor/themes/Alchemist/qwen21/{tail}")
        # An empty variant leaves no empty folder; a template without an engine tag keeps it in the file name only,
        # and one without {variant} (an older Custom text) gets it straight after {stage}.
        self.assertEqual(node.make_prefix(source, "Custom", LAYOUTS["Variant below engine"], *fields[:-1], "")[0],
                         f"sovereign-females/Models/victorya_vale/4_Wardrobe/armor/themes/qwen21/{tail}")
        self.assertEqual(node.make_prefix(source, "Custom", "{group}/{stage}/{name}_{label}_{id}", *fields)[0],
                         f"sovereign-females/4_Wardrobe/armor/themes/Alchemist/{tail}")
        self.assertEqual(node.make_prefix(source, "Custom", "{group}/{stage}/{engine}/{name}_{label}_{id}", *fields)[0],
                         f"sovereign-females/4_Wardrobe/armor/themes/Alchemist/qwen21/victorya_vale_Armor_Alchemist_7527116104757984298")
        # An older node (no engine field) takes the engine from its label and its engine folder out of the stage.
        old = node.make_prefix(source, "Custom", DEFAULT_TEMPLATE, "Unknown", "", "sovereign-females",
                               "4_Wardrobe/armor/themes/qwen21/Alchemist", "Qwen21_Armor_Alchemist", "")
        self.assertEqual(old[0], f"sovereign-females/Models/victorya_vale/4_Wardrobe/armor/themes/Alchemist/qwen21/{tail}")

    def test_adaptations_cache_key_changes_when_its_choices_are_republished(self):
        adaptations = self.module.STAdaptations
        names = adaptations.IS_CHANGED.__func__.__globals__  # the loaded prompt_nodes module (not kept in sys.modules)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(names, {"user_file": lambda name: Path(tmp) / name}):
            key = adaptations.IS_CHANGED
            catalogue = Path(tmp) / names["CATALOGUE_FILE"]
            missing = key(pose="crouch")
            catalogue.write_text('{"slots": {}}', encoding="utf-8")
            first = key(pose="crouch")
            self.assertNotEqual(first, missing)
            self.assertEqual(key(pose="back"), first, "the same files keep the cached swap")
            catalogue.write_text('{"slots": {"pose": {}}}', encoding="utf-8")
            self.assertNotEqual(key(pose="crouch"), first, "a republished catalogue runs the swap again")

    def test_prefix_node_needs_no_fields_filled_in(self):
        node = self.module.STFilenamePrefix()
        types = node.INPUT_TYPES()
        self.assertEqual(types["required"]["layout"][1]["default"], DEFAULT_LAYOUT)
        self.assertEqual([k for k, (_, options) in types["optional"].items() if options.get("advanced")],
                         ["stage", "label", "character", "engine", "variant"])
        self.assertEqual([k for k, (_, options) in types["required"].items() if options.get("advanced")],
                         ["fallback_name", "fallback_id"])
        self.assertEqual(types["hidden"], {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"})
        self.assertFalse(hasattr(node, "IS_CHANGED"))  # the queue-time st_key input keys ComfyUI's cache instead
        self.assertNotIn("st_key", {**types["required"], **types["optional"]})  # undeclared: validation ignores it
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "Viper UI" / "ComfyUI"
            (base / "user" / "default").mkdir(parents=True)
            self.assertEqual(self.module.workspace_name(base / "user", base), ("Viper UI", False))
            (base / "user" / "default" / "st-workspace.json").write_text('{"workspace": "Sovereign Test"}', encoding="utf-8")
            self.assertEqual(self.module.workspace_name(base / "user", base), ("Sovereign Test", True))
        photo = "Sisters/Drakness/drakness_image_7500527121164427158_944x1104.png"
        stamp = {"workflow": {"extra": {"st_source": "_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json"}}}
        prompt = {"4": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_edit_fp8.safetensors"}}}
        blank = (DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "", "", "", "", "", "", "")
        with tempfile.TemporaryDirectory() as workflows:
            folder = Path(workflows) / "_custom" / "Curated" / "0_Edit" / "0b_Background"
            folder.mkdir(parents=True)
            for name in ("0b_Background.json", "0b_Background_Basic.json", "0b_Background_Bust.json"):
                (folder / name).write_text("{}", encoding="utf-8")
            with patch.object(self.module.naming, "WORKFLOWS_ROOT", Path(workflows)), \
                    patch.object(self.module, "install_workspace", return_value=("Viper UI", False)), \
                    self.assertLogs(self.module.LOGGER, level="WARNING"):
                out = dict(zip(node.RETURN_NAMES, node.make_prefix(photo, *blank, prompt=prompt, extra_pnginfo=stamp)))
        self.assertEqual(out["filename_prefix"], "viper-ui/Sisters/Drakness/_custom/Curated/0_Edit/0b_Background/Basic/"
                                                 "qwen21/drakness_Qwen21_0b_Background_Basic_7500527121164427158")
        self.assertIn("No published workspace name", out["status"])
        with patch.object(self.module, "install_workspace", return_value=("Sovereign Test", True)):
            out = dict(zip(node.RETURN_NAMES, node.make_prefix(photo, *blank, prompt=prompt, extra_pnginfo=stamp)))
        self.assertTrue(out["filename_prefix"].startswith("sovereign-test/"))
        self.assertEqual(out["status"], "Name and image ID recognized.\nEngine: Qwen21")
        # A filled group (a generated workflow's set) overrides the workspace name.
        with patch.object(self.module, "install_workspace", return_value=("Sovereign Test", True)):
            mine = (DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "", "sovereign-females", "", "", "", "", "")
            out = dict(zip(node.RETURN_NAMES, node.make_prefix(photo, *mine, prompt=prompt, extra_pnginfo=stamp)))
        self.assertTrue(out["filename_prefix"].startswith("sovereign-females/Sisters/Drakness/_custom/Curated/0_Edit/"),
                        out)
        # A text-to-image workflow has no filename input to link: the node names the render from the workflow.
        text = {"workflow": {"extra": {"st_source": "_custom/Curated/SovereignTerritories/Qwen_Logo_Text.json"}}}
        with patch.object(self.module, "install_workspace", return_value=("Sovereign Test", True)), \
                patch.object(self.module.naming, "neighbour_files", return_value=[]):
            out = dict(zip(node.RETURN_NAMES, node.make_prefix(extra_pnginfo=text)))
        self.assertEqual(out["filename_prefix"], "sovereign-test/_custom/Curated/SovereignTerritories/qwen/Unknown_Qwen_Logo_Text")
        self.assertEqual(out["status"], "No input image: named from the workflow.\nEngine: Qwen")

    def test_root_photo_takes_the_category_of_its_person_folder_in_the_inputs(self):
        node = self.module.STFilenamePrefix()
        photo = "victorya_vale_image_7527116104757984298_1248x1664.png"
        fields = ("Unknown", "", "sovereign-females", "0_Edit/background", "Qwen21_Edit_Background")
        with tempfile.TemporaryDirectory() as root, patch.object(self.module, "input_root", return_value=root):
            (Path(root) / "Models" / "Victorya_Vale").mkdir(parents=True)
            result = dict(zip(node.RETURN_NAMES, node.make_prefix(photo, "Custom", DEFAULT_TEMPLATE, *fields)))
            prefix, category = result["filename_prefix"], result["category"]
            self.assertEqual(category, "Models")
            self.assertTrue(prefix.startswith("sovereign-females/Models/victorya_vale/0_Edit/background/"), prefix)
            (Path(root) / "Angels" / "victorya_vale").mkdir(parents=True)
            with self.assertLogs(self.module.LOGGER, level="WARNING"):
                ambiguous, *_ = node.make_prefix(photo, "Custom", DEFAULT_TEMPLATE, *fields)
            self.assertTrue(ambiguous.startswith("sovereign-females/Unsorted/"), ambiguous)

    def test_loader_does_not_swallow_core_loading_errors(self):
        with patch.object(FakeLoadImage, "load_image", side_effect=OSError("unreadable image")):
            with self.assertRaisesRegex(OSError, "unreadable image"):
                self.module.STLoadImage().load_with_filename("missing.png")

    def test_loader_reports_the_traced_original_and_the_selection(self):
        prime = "sovereign-test/sarazin/1_Alpha/1_Prime/Sarazin_Qwen_Alpha_1_Prime_00001_.png [output]"
        original = "Models/petra_cole/petra_cole_image_7513773530805044436_944x1104.png"
        saved = {prime: {"12": {"class_type": "LoadImage", "inputs": {"image": original}}}}
        with patch.object(FakeLoadImage, "load_image", return_value=("pixels", "mask")), \
                patch.object(self.module, "read_prompt", side_effect=saved.get):
            result = self.module.STLoadImage().load_with_filename(prime)
        self.assertEqual(result, ("pixels", "mask", original, prime))
        self.assertEqual(self.module.read_prompt("no-comfy-here.png"), None)
        node = self.module.STFilenamePrefix()
        result = dict(zip(node.RETURN_NAMES, node.make_prefix(
            original, "Character folder and file", DEFAULT_TEMPLATE, "Unknown", "",
            "sovereign-test", "1_Alpha/2_Bare", "Qwen_Alpha_2_Bare_Figure", "Sarazin")))
        self.assertEqual(result["filename_prefix"],
                         "sovereign-test/Sarazin/1_Alpha/2_Bare/qwen/Sarazin_Qwen_Alpha_2_Bare_Figure_petra_cole_7513773530805044436")
        self.assertEqual((result["character"], result["category"]), ("Sarazin", "Models"))
        widgets = self.module.STFilenamePrefix.INPUT_TYPES()
        order = list(widgets["required"]) + list(widgets["optional"])
        self.assertEqual([name for name in order if name != "filename"], list(convert.WIDGETS))
        self.assertTrue(widgets["optional"]["filename"][1]["forceInput"])
        presets = widgets["required"]["layout"][1]["presets"]
        fields = dict(group="g", stage="s", label="l", engine="E", variant="v")
        for layout in widgets["required"]["layout"][0][1:]:
            self.assertEqual(build_prefix(original, layout, "", **fields)[0],
                             build_prefix(original, "Custom", presets[layout], **fields)[0])
        self.assertEqual(self.module.WEB_DIRECTORY, "./web")

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_presets_script_fills_and_restores_the_template_box(self):
        result = subprocess.run(["node", str(PACKAGE / "tests" / "preset_sync.test.mjs")],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_workflow_wires_filename_to_prefix_and_prefix_to_standard_saver(self):
        workflow = json.loads((ROOT / "workflows" / "_templates" / "ST2_Qwen_Edit_V2.json").read_text(encoding="utf-8"))
        prefix = assert_wired(self, workflow)
        self.assertEqual(prefix["widgets_values"], [DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "", "", "", "", "", "", ""])
        self.assertFalse(any(node["type"] == "MarkdownNote" and "POC" in (node.get("title") or "") for node in workflow["nodes"]))
        original = json.loads((ROOT / "workflows" / "_templates" / "ST2_Qwen_Edit.json").read_text(encoding="utf-8"))
        self.assertEqual(workflow["definitions"], original["definitions"])


def assert_wired(test, workflow):
    nodes = {node["id"]: node for node in workflow["nodes"]}
    loader = next(node for node in nodes.values() if node["type"] == "STLoadImage")
    prefix = next(node for node in nodes.values() if node["type"] == "STFilenamePrefix")
    saver = next(node for node in nodes.values() if node["type"] in ("SaveImage", "SaveImageAdvanced", "SaveVideo"))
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
        test.assertIn(nodes[target_id]["inputs"][input_slot]["type"], (kind, "*"))
    test.assertGreaterEqual(workflow["last_node_id"], max(nodes))
    test.assertGreaterEqual(workflow["last_link_id"], max(links))
    preview = next(node for node in nodes.values() if node["type"] == "PreviewAny")
    test.assertEqual(links[preview["inputs"][0]["link"]][1:3], [prefix["id"], convert.OUTPUTS.index("summary")])
    queues = [node for node in nodes.values() if node["type"] == "STFolderQueue"]
    test.assertEqual(len(queues), 1)
    test.assertEqual((queues[0]["outputs"], [i["link"] for i in queues[0]["inputs"]]), ([], [None, None, None]))
    return prefix


class ConvertTests(unittest.TestCase):
    def static(self, prefix="sovereign-females/female/0_Edit/background/Female_Qwen_Edit_Background"):
        workflow = json.loads((ROOT / "workflows" / "_templates" / "ST2_Qwen_Edit.json").read_text(encoding="utf-8"))
        save = next(node for node in workflow["nodes"] if node["type"] == "SaveImage")
        save["widgets_values"][0] = prefix
        return workflow

    @staticmethod
    def blank(group=""):
        """A converted node: the default layout, blank fields and the group (SC13-D1 to D3)."""
        return [DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "", group, "", "", "", "", ""]

    def test_conversion_matches_template_wiring_and_changes_nothing_else(self):
        original = self.static()
        converted, template, warnings = convert.convert(original, stem="Female_Qwen_Edit_Background")
        self.assertEqual(template, DEFAULT_TEMPLATE)
        self.assertEqual(warnings, [])
        prefix = assert_wired(self, converted)
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-females"))
        self.assertEqual(prefix["widgets_values_named"], dict(zip(convert.WIDGETS, self.blank("sovereign-females"))))
        self.assertEqual(converted["definitions"], original["definitions"])
        before = {node["id"]: node for node in original["nodes"]}
        for node in converted["nodes"]:
            if node["id"] in before and node["type"] not in ("STLoadImage", "SaveImage"):
                self.assertEqual(node, before[node["id"]])
        with self.assertRaisesRegex(convert.Skip, "already converted"):
            convert.convert(converted)

    def test_revert_restores_the_standard_graph_and_keeps_edits(self):
        original = self.static()
        converted, _, _ = convert.convert(original, hero="Female")
        convert.loader_node(converted)["widgets_values"][0] = "Models/petra_cole/petra_cole_image_1_944x1104.png"
        reverted = convert.revert(converted)
        self.assertEqual(reverted["links"], original["links"])
        self.assertFalse(convert.is_v2(reverted))
        expected = json.loads(json.dumps(original["nodes"]))
        convert.loader_node({"nodes": expected})["widgets_values"][0] = "Models/petra_cole/petra_cole_image_1_944x1104.png"
        self.assertEqual(reverted["nodes"], expected)
        with self.assertRaisesRegex(convert.Skip, "not converted"):
            convert.revert(original)

    def test_ensure_queue_adds_the_folder_queue_to_older_v2_workflows_once(self):
        converted, _, _ = convert.convert(self.static(), hero="Female")
        converted["nodes"] = [node for node in converted["nodes"] if node["type"] != "STFolderQueue"]
        self.assertTrue(convert.ensure_queue(converted))
        self.assertFalse(convert.ensure_queue(converted))
        assert_wired(self, converted)
        queue = convert.top(converted, "STFolderQueue")[0]
        self.assertEqual(queue["widgets_values"], ["(all categories)", 10, 1])
        self.assertFalse(convert.ensure_queue(self.static()))

    def test_sync_fields_applies_the_shared_rule_with_the_generated_group(self):
        converted, _, _ = convert.convert(self.static(), hero="Female")
        prefix = next(node for node in converted["nodes"] if node["type"] == "STFilenamePrefix")
        prefix["widgets_values"][5:7] = ["1_Alpha", "Alpha_Old"]  # fields filled by an older deploy
        self.assertTrue(convert.sync_fields(converted, "Female"))
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-females"))
        self.assertEqual(prefix["widgets_values_named"]["stage"], "")
        self.assertFalse(convert.sync_fields(converted, "Female"))
        save = next(node for node in converted["nodes"] if node["type"] == "SaveImage")
        save["widgets_values"][0] = "sovereign-test/female/1_Alpha/2_Bare/Female_Qwen_Alpha_2_Bare"
        prefix["widgets_values"][:2] = ["Engine first", "anything"]  # a chosen preset stays
        self.assertTrue(convert.sync_fields(converted, "Female"))
        self.assertEqual(prefix["widgets_values"][:2], ["Engine first", LAYOUTS["Engine first"]])
        self.assertEqual(prefix["widgets_values"][4], "sovereign-test")
        save["widgets_values"][0] = "Drakness/0_Edit/Drakness_Edit_Bg"  # not a generated prefix: the workspace's group
        self.assertTrue(convert.sync_fields(converted, "Female"))
        self.assertEqual(prefix["widgets_values"][4], "")

    def test_sync_fields_upgrades_a_node_saved_before_the_engine_field(self):
        converted, _, _ = convert.convert(self.static(), hero="Female")
        prefix = convert.top(converted, "STFilenamePrefix")[0]
        preview = convert.top(converted, "PreviewAny")[0]
        # The older node: eight widgets, the old default, six outputs with the preview on the prefix output.
        prefix["widgets_values"] = ["Custom", convert.OLD_DEFAULT_TEMPLATE, "Unknown", "", "", "", "", ""]
        prefix["inputs"] = [i for i in prefix["inputs"] if i["name"] not in ("engine", "variant")]
        links = {link[0]: link for link in converted["links"]}
        to_saver, to_preview = prefix["outputs"][0]["links"][0], prefix["outputs"][1]["links"][0]
        links[to_preview][2] = 0
        converted["last_link_id"] += 1
        links[converted["last_link_id"]] = [converted["last_link_id"], prefix["id"], 2, 9000, 0, "STRING"]
        converted["nodes"].append({"id": 9000, "type": "PreviewAny", "outputs": [],
                                   "inputs": [{"name": "source", "type": "*", "link": converted["last_link_id"]}]})
        converted["last_node_id"] = 9000
        converted["links"].append(links[converted["last_link_id"]])
        prefix["outputs"] = [{"name": "filename_prefix", "type": "STRING", "links": [to_saver, to_preview]},
                             {"name": "person_name", "type": "STRING", "links": None},
                             {"name": "image_id", "type": "STRING", "links": [converted["last_link_id"]]},
                             *({"name": n, "type": "STRING", "links": None} for n in ("status", "character", "category"))]
        preview["title"] = "Resolved filename prefix"
        self.assertTrue(convert.sync_fields(converted, "Female"))
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-females"))
        self.assertEqual([i["name"] for i in prefix["inputs"]][-2:], ["engine", "variant"])
        self.assertEqual(links[to_preview][2], convert.OUTPUTS.index("summary"))
        self.assertEqual(links[converted["last_link_id"]][2], convert.OUTPUTS.index("id"))
        self.assertEqual(preview["title"], convert.PREVIEW_TITLE)
        assert_wired(self, converted)
        self.assertFalse(convert.sync_fields(converted, "Female"))

    def test_conversion_rule_matches_the_shared_cases(self):
        """compose.test.mjs checks the JS copy (convertedPrefix, LAYOUTS) against the same file."""
        shared = json.loads((PACKAGE / "tests" / "converted_prefix_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(LAYOUTS, shared["layouts"])
        self.assertEqual(LAYOUT_CHOICES, ["Custom", *shared["layouts"]])
        for case in shared["cases"]:
            with self.subTest(case["name"]):
                if case.get("error"):
                    self.assertRaises(ValueError, convert.converted_prefix, case["values"], case["group"])
                else:
                    self.assertEqual(convert.converted_prefix(case["values"], case["group"]),
                                     (case["expected"], case["replaced"]))

    def test_normalize_saves_the_updated_layout_and_replaces_literal_templates(self):
        converted, _, _ = convert.convert(self.static(), hero="Female")
        prefix = convert.top(converted, "STFilenamePrefix")[0]
        older = "{group}/{category}/{character}/{stage}/{engine}/{name}_{Engine}_{label}_{id}"  # no {variant}
        prefix["widgets_values"] = ["Custom", older, "Unknown", "7", "g", "1_Alpha", "Alpha", "", "Qwen", "x"]
        self.assertEqual(convert.normalize(converted), (True, ""))
        self.assertEqual(prefix["widgets_values"], [DEFAULT_LAYOUT, DEFAULT_TEMPLATE, "Unknown", "7", "", "", "", "", "",
                                                    ""], "shown as the preset it now matches")
        self.assertEqual(convert.normalize(converted), (False, ""))
        literal = "angel-primes/female/{name}/1_Alpha/{name}_FireRed_Alpha_1_Prime_{id}"
        prefix["widgets_values"][:2] = ["Custom", literal]
        self.assertEqual(convert.normalize(converted), (True, literal))
        self.assertEqual(prefix["widgets_values"][:2], [DEFAULT_LAYOUT, DEFAULT_TEMPLATE])
        own = "{group}/{character}/{stage}/{label}/{name}_{id}"  # tags only: kept, given its variant
        prefix["widgets_values"][:2] = ["Custom", own]
        convert.normalize(converted)
        self.assertEqual(prefix["widgets_values"][:2], ["Custom", "{group}/{character}/{stage}/{variant}/{label}/{name}_{id}"])

    def test_template_from_hand_made_and_explicit_hero_prefixes(self):
        sarazin, template, _ = convert.convert(self.static("sovereign-test/sarazin/1_Alpha/1_Prime/Sarazin_Qwen_Alpha_1_Prime"),
                                               stem="Sarazin_Qwen_Alpha_1_Prime")
        prefix = next(node for node in sarazin["nodes"] if node["type"] == "STFilenamePrefix")
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-test"))
        self.assertEqual(template, DEFAULT_TEMPLATE)
        hand, _, _ = convert.convert(self.static("Drakness/0_Edit/Drakness_Edit_Bg"), stem="Drakness_Edit_Bg")
        self.assertEqual(convert.top(hand, "STFilenamePrefix")[0]["widgets_values"], self.blank())
        mine, _, _ = convert.convert(self.static(), stem="Female_Qwen_Edit_Background", group="")
        self.assertEqual(convert.top(mine, "STFilenamePrefix")[0]["widgets_values"], self.blank())
        self.assertEqual(convert.guess_hero("0a_Action_Bikini_Pool", "POC/0_Test/Qwen_Bikini_Pool"), "")

    def test_video_saver_converts_reverts_and_names_from_the_source_still(self):
        path = ROOT / "workflows" / "sovereign-females" / "Female" / "Female_MiniMax_Video_Modern_Beach.json"
        original = json.loads(path.read_text(encoding="utf-8"))
        with patch.object(convert, "source_depth", lambda stem: 2):  # deploy: the source folders are 7_Video/modern
            converted, template, _ = convert.convert(original, stem=path.stem)
        prefix = assert_wired(self, converted)
        self.assertEqual(template, DEFAULT_TEMPLATE)
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-females"))
        self.assertEqual(convert.revert(converted)["links"], original["links"])
        still = ("sovereign-females/Angels/Angelica/5_Scenes/modern/"
                 "angelica_vale_Qwen_Scene_Modern_Beach_7513772789697085962_00001_.png [output]")
        name, _ = build_prefix(still, "Custom", group="sovereign-females", stage="7_Video/modern",
                               label="Video_Modern_Beach", engine="MiniMax", variant="Beach")
        self.assertEqual(name, "sovereign-females/Angels/Angelica/7_Video/modern/Beach/minimax/"
                               "angelica_vale_MiniMax_Video_Modern_Beach_7513772789697085962")

    def test_polish_saver_converts_and_reverts(self):
        path = ROOT / "workflows" / "sovereign-test" / "Sarazin" / "Sarazin_Qwen_Polish_Detail.json"
        original = json.loads(path.read_text(encoding="utf-8"))
        converted, template, _ = convert.convert(original, stem=path.stem)
        prefix = assert_wired(self, converted)
        self.assertEqual(template, DEFAULT_TEMPLATE)
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-test"))
        self.assertEqual(convert.revert(converted)["links"], original["links"])

    def test_text_to_image_converts_without_a_loader_and_reverts(self):
        path = ROOT / "workflows" / "sovereign-territories" / "SovereignTerritories" / "SovereignTerritories_Qwen_Brand_Logo_Emblem.json"
        original = json.loads(path.read_text(encoding="utf-8"))
        converted, template, _ = convert.convert(original, stem=path.stem)
        self.assertEqual(template, DEFAULT_TEMPLATE)
        types = collections.Counter(node["type"] for node in converted["nodes"])
        self.assertEqual((types["STFilenamePrefix"], types["PreviewAny"], types["STLoadImage"], types["STFolderQueue"]),
                         (1, 1, 0, 0))
        prefix = next(node for node in converted["nodes"] if node["type"] == "STFilenamePrefix")
        self.assertEqual(prefix["widgets_values"], self.blank("sovereign-territories"))
        self.assertIsNone(next(i for i in prefix["inputs"] if i["name"] == "filename")["link"])
        saver = next(node for node in converted["nodes"] if node["type"] == "SaveImage")
        link = next(i for i in saver["inputs"] if i["name"] == "filename_prefix")["link"]
        self.assertEqual(next(item for item in converted["links"] if item[0] == link)[1], prefix["id"])
        reverted = convert.revert(converted)
        self.assertEqual((reverted["links"], len(reverted["nodes"])), (original["links"], len(original["nodes"])))

    def test_v2_templates_are_current_conversions_of_their_masters(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(convert.build_templates(apply=False), [])
        for name in (*convert.V2_TEMPLATES, "ST2_Qwen_Edit"):
            workflow = json.loads((convert.TEMPLATES / f"{name}_V2.json").read_text(encoding="utf-8"))
            prefix = assert_wired(self, workflow)
            self.assertEqual(prefix["widgets_values"], self.blank())
            master = json.loads((convert.TEMPLATES / f"{name}.json").read_text(encoding="utf-8"))
            self.assertNotEqual(workflow["id"], master["id"])
        text = json.loads((convert.TEMPLATES / "ST0_Qwen_Text_V2.json").read_text(encoding="utf-8"))
        prefix = next(node for node in text["nodes"] if node["type"] == "STFilenamePrefix")
        self.assertEqual(prefix["widgets_values"], self.blank())
        self.assertFalse(any(node["type"] in ("STLoadImage", "STFolderQueue") for node in text["nodes"]))

    def test_every_stage_template_has_its_own_workflow_id(self):
        ids = collections.Counter(json.loads(path.read_text(encoding="utf-8")).get("id")
                                  for path in convert.TEMPLATES.glob("ST*.json"))
        self.assertEqual([i for i, n in ids.items() if n > 1], [], "ComfyUI treats workflows with one id as one workflow")

    def test_template_rebuild_keeps_hand_arrangement(self):
        name = convert.V2_TEMPLATES[0]
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            folder = Path(scratch)
            for stem in convert.V2_TEMPLATES + convert.V2_TEXT_TEMPLATES:
                for suffix in ("", "_V2"):
                    shutil.copy2(convert.TEMPLATES / f"{stem}{suffix}.json", folder / f"{stem}{suffix}.json")
            v2 = json.loads((folder / f"{name}_V2.json").read_text(encoding="utf-8"))
            master = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
            ids = {(n["id"], n["type"]) for n in master["nodes"]}
            loader = next(n for n in v2["nodes"] if (n["id"], n["type"]) in ids)
            loader["pos"], loader["size"] = [-1234, 567], [321, 654]
            (folder / f"{name}_V2.json").write_text(convert.template_text(v2), encoding="utf-8")
            next(n for n in master["nodes"] if n["id"] == loader["id"])["title"] = "Master change"
            (folder / f"{name}.json").write_text(json.dumps(master), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(convert.build_templates(apply=True, folder=folder), [f"{name}.json", f"{name}_V2.json"])
            rebuilt = json.loads((folder / f"{name}_V2.json").read_text(encoding="utf-8"))
            node = next(n for n in rebuilt["nodes"] if n["id"] == loader["id"])
            self.assertEqual((node["title"], node["pos"], node["size"]), ("Master change", [-1234, 567], [321, 654]))
            synced = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
            node = next(n for n in synced["nodes"] if n["id"] == loader["id"])
            self.assertEqual((node["pos"], node["size"]), ([-1234, 567], [321, 654]), "the master takes its twin's layout")

    def test_a_generated_workflow_takes_its_own_engines_arranged_layout(self):
        twin = json.loads((convert.TEMPLATES / "ST3_FireRed_Final_V2.json").read_text(encoding="utf-8"))
        workflow = json.loads((convert.TEMPLATES / "ST3_FireRed_Final.json").read_text(encoding="utf-8"))
        for node in workflow["nodes"]:
            node["pos"] = [0, 0]
        converted, _, _ = convert.convert(workflow, hero="", arranged=convert.arrangements())
        want = {node["type"]: node["pos"] for node in twin["nodes"]}
        self.assertEqual({node["type"]: node["pos"] for node in converted["nodes"]}, want)
        self.assertEqual(converted["extra"]["ds"], twin["extra"]["ds"])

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
            arranged = convert.placement(json.loads(convert.LAYOUT_TEMPLATE.read_text(encoding="utf-8")))
            placed = {node["type"]: node for node in json.loads(first)["nodes"]}
            for kind in ("STLoadImage", "SaveImage", "STFilenamePrefix"):
                self.assertEqual((placed[kind]["pos"], placed[kind]["size"]), (arranged[kind][1], arranged[kind][2]))

    def test_upgrade_does_the_hand_made_folders_backs_up_like_st_upgrade_and_refuses_protected_ones(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            comfy = Path(scratch, "ComfyUI")
            root, backups = comfy / "user" / "default" / "workflows", Path(scratch, ".sovereign", "workflow-backups")
            original = json.dumps(self.static("Drakness/0_Edit/Drakness_Edit_Bg"))
            for rel in ("_custom/0_Edit/Bg.json", "_dynamic/0_Edit/Bg.json", "_raw/Bg.json", "0_Edit/Bg.json"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(original, encoding="utf-8")
            self.assertEqual(convert.hand_made_folders(root), ["_custom", "_dynamic"])
            for refused in ("_raw", "_custom/_archive", "0_Edit", "_custom/../0_Edit", "_missing"):
                with self.assertRaises(SystemExit):
                    convert.hand_made_folders(root, [refused])
            with redirect_stdout(io.StringIO()):
                counts, _ = convert.upgrade(root, comfy, backups, ["_custom"])
                self.assertEqual(counts["convert"], 1)
                self.assertEqual((root / "_custom/0_Edit/Bg.json").read_text(encoding="utf-8"), original)
                counts, run = convert.upgrade(root, comfy, backups, convert.hand_made_folders(root), apply=True)
                again, _ = convert.upgrade(root, comfy, backups, ["_custom"], apply=True)
            self.assertEqual(counts["convert"], 2)
            self.assertEqual(again["convert"] + again["normalize"], 0)
            for rel in ("_custom/0_Edit/Bg.json", "_dynamic/0_Edit/Bg.json"):
                assert_wired(self, json.loads((root / rel).read_text(encoding="utf-8")))
                saved = backups / run / "user" / "default" / "workflows" / rel
                self.assertEqual(saved.read_text(encoding="utf-8"), original)
            for rel in ("_raw/Bg.json", "0_Edit/Bg.json"):
                self.assertEqual((root / rel).read_text(encoding="utf-8"), original)
            self.assertTrue(comfy_workflows_prunes(run))

    def test_preview_names_what_each_workflow_derives_and_skips_protected_folders(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            root = Path(scratch)
            literal = "females/{name}/0_Edit/0b_Background/Basic/{name}_Qwen_Edit_Basic_{id}"
            v2, _, _ = convert.convert(self.static(), stem="Background")
            convert.top(v2, "STFilenamePrefix")[0]["widgets_values"][:2] = ["Custom", literal]
            files = {"Loose.json": self.static("Drakness/Drakness_Loose"), "_raw/Down.json": self.static(),
                     "_custom/0_Edit/0b_Background/0b_Background.json": v2,
                     "_custom/0_Edit/0b_Background/0b_Background_Basic.json": self.static("x/y")}
            for rel, workflow in files.items():
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(json.dumps(workflow), encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                convert.main(["copy", str(root / "_custom"), str(root / "out"), "--root", str(root), "--verbose"])
                convert.main(["copy", str(root), str(Path(scratch).parent / f"{root.name}-out"), "--verbose"])
            text = out.getvalue()
            self.assertIn(f"normalize 0_Edit/0b_Background/0b_Background.json\n"
                          f"           derives  stage _custom/0_Edit/0b_Background, label 0b_Background, variant -\n"
                          f"           ! custom template {literal} replaced by the default layout", text)
            self.assertIn("convert  0_Edit/0b_Background/0b_Background_Basic.json\n"
                          "           derives  stage _custom/0_Edit/0b_Background, label 0b_Background_Basic, variant Basic", text)
            self.assertIn("convert  Loose.json\n           derives  stage -, label Loose, variant -\n"
                          "           ! not derivable: a file at the workflows root", text)
            self.assertIn("skip     _raw/Down.json  (a protected folder (_raw, _templates, _archive))", text)
            self.assertIn("1 to convert, 1 to normalize, 0 already present, 0 skipped (preview", text)
            shutil.rmtree(Path(scratch).parent / f"{root.name}-out", ignore_errors=True)
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
                convert.main(["copy", str(root / "_custom"), str(root / "out"), "--root", str(root / "_raw")])

    def test_an_early_v2_saved_under_the_old_poc_names_is_renamed_and_normalized(self):
        """SC16a: every older generation upgrades, including V2 workflows saved before the SC13k node rename."""
        v2, _, _ = convert.convert(self.static(), stem="Background")
        for node in v2["nodes"]:
            old = {"STLoadImage": ("STPOCLoadImage", "ST POC Load Image + Filename"),
                   "STFilenamePrefix": ("STPOCFilenamePrefix", "ST POC Filename Prefix")}.get(node["type"])
            if old:
                node["type"], node["title"] = old
                node.setdefault("properties", {})["Node name for S&R"] = old[0]
        convert.top(v2, "STPOCFilenamePrefix")[0]["widgets_values"][:2] = ["Custom", "Drakness/0_Edit/{name}_{id}"]
        old = json.dumps(v2)
        self.assertFalse(convert.is_v2(v2))
        self.assertEqual(convert.rename_old_nodes(v2), 2)
        self.assertTrue(convert.is_v2(v2))
        for node in convert.top(v2, "STLoadImage") + convert.top(v2, "STFilenamePrefix"):
            self.assertEqual(node["properties"]["Node name for S&R"], node["type"])
            self.assertNotIn("POC", node["title"])
        self.assertEqual(convert.rename_old_nodes(v2), 0)
        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            source = Path(scratch, "_custom", "0_Edit", "Drakness_Edit_Bg.json")
            source.parent.mkdir(parents=True)
            source.write_text(old, encoding="utf-8")
            (rel, converted, action, reason, lines), = convert.plan(Path(scratch, "_custom"), None, stamp_root=Path(scratch))
        self.assertEqual((action, reason), ("normalize", None))
        self.assertIn("! 2 node(s) renamed from the old ST POC types", lines)
        self.assertEqual(convert.top(converted, "STFilenamePrefix")[0]["widgets_values"][:2], [DEFAULT_LAYOUT, DEFAULT_TEMPLATE])
        assert_wired(self, converted)

    def test_version_v3_adds_the_prompt_nodes_after_the_v2_rule_and_skips_graphs_it_cannot_upgrade(self):
        from prompt_link import prompt_texts
        from v3_upgrade import instance_prompts, prompt_instance

        v2 = json.loads((convert.LAYOUT_TEMPLATE.parent / "ST2_Qwen21_Edit_V2.json").read_text(encoding="utf-8"))
        plain = self.static()
        subgraphs = {sg["id"] for sg in plain.pop("definitions")["subgraphs"]}
        plain["nodes"] = [node for node in plain["nodes"] if node["type"] not in subgraphs]
        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            src, out = Path(scratch, "_custom"), Path(scratch, "out")
            for rel, workflow in {"0_Edit/Bg.json": v2, "0_Edit/Plain.json": plain}.items():
                (src / rel).parent.mkdir(parents=True, exist_ok=True)
                (src / rel).write_text(json.dumps(workflow), encoding="utf-8")
            text = io.StringIO()
            with redirect_stdout(text):
                convert.main(["copy", str(src), str(out), "--root", scratch, "--version", "V3", "--verbose", "--apply"])
                convert.main(["copy", str(src), str(Path(scratch, "baseline")), "--root", scratch, "--verbose"])
            upgraded = json.loads((out / "0_Edit/Bg.json").read_text(encoding="utf-8"))
            self.assertFalse((out / "0_Edit/Plain.json").exists())
        self.assertEqual(upgraded["extra"]["st_version"], "V3")
        self.assertEqual(prompt_texts(upgraded), instance_prompts(prompt_instance(v2)))
        assert_wired(self, upgraded)
        self.assertIn("V3: ST Prompt and ST Adaptations added; options ", text.getvalue())
        self.assertIn("skip     0_Edit/Plain.json  (not upgradable to V3: no prompt subgraph", text.getvalue())
        self.assertIn("skip     0_Edit/Bg.json  (already current)", text.getvalue(), "the baseline leaves V2 as it is")


class UpgradeWriteTests(unittest.TestCase):
    """ST Upgrade's server side: everything replaced or moved away is backed up first; protected folders are refused."""

    def test_backs_up_before_replacing_or_moving_and_refuses_protected_paths(self):
        import upgrade

        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as scratch:
            comfy = Path(scratch, "ComfyUI")
            workflows, backups = comfy / "user" / "default" / "workflows", Path(scratch, ".sovereign", "workflow-backups")
            heroes = workflows / "_originals" / "9_Heroes"
            heroes.mkdir(parents=True)
            (heroes / "Hero_FireRed_X.json").write_text("old fire", encoding="utf-8")
            (heroes / "Hero_Qwen_X.json").write_text("old qwen", encoding="utf-8")
            graph = {"nodes": [{"type": "SaveImage"}]}
            run = upgrade.new_run()
            done = upgrade.apply({"writes": [{"path": "_originals/9_Heroes/firered/Hero_FireRed_X.json", "workflow": graph},
                                             {"path": "_originals/9_Heroes/Hero_Qwen_X.json", "workflow": graph}],
                                  "removes": ["_originals/9_Heroes/Hero_FireRed_X.json"]}, workflows, comfy, backups, run)
            self.assertEqual((len(done["written"]), done["removed"]), (2, ["_originals/9_Heroes/Hero_FireRed_X.json"]))
            self.assertFalse((heroes / "Hero_FireRed_X.json").exists())
            self.assertEqual(json.loads((heroes / "firered" / "Hero_FireRed_X.json").read_text(encoding="utf-8")), graph)
            saved = backups / run / "user" / "default" / "workflows" / "_originals" / "9_Heroes"
            self.assertEqual([(saved / n).read_text(encoding="utf-8") for n in ("Hero_FireRed_X.json", "Hero_Qwen_X.json")],
                             ["old fire", "old qwen"])
            self.assertTrue(comfy_workflows_prunes(run), "deploy's pruning recognises the run name")
            for bad in ("_raw/a/x.json", "_templates/T.json", "_originals/../x.json", "Female/x.json", "/_o/x.json",
                        "_o/x.txt", "C:/_o/x.json"):
                with self.assertRaises(upgrade.UpgradeError, msg=bad):
                    upgrade.apply({"writes": [{"path": "_o/ok.json", "workflow": graph}, {"path": bad, "workflow": graph}]},
                                  workflows, comfy, backups, upgrade.new_run())
            with self.assertRaisesRegex(upgrade.UpgradeError, "no workflow to move away"):
                upgrade.apply({"writes": [{"path": "_o/ok.json", "workflow": graph}], "removes": ["_o/gone.json"]},
                              workflows, comfy, backups, upgrade.new_run())
            self.assertFalse((workflows / "_o").exists(), "nothing is written when any path is refused")


def comfy_workflows_prunes(run):
    sys.path.insert(0, str(ROOT))
    from tools.workflows import comfy_workflows

    return comfy_workflows.backup_run_time(run) is not None


if __name__ == "__main__":
    unittest.main()
