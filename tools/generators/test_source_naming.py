"""The source naming standard: a source path alone decides prompt, workflow, installed folder and render prefix."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import source_naming as sn  # noqa: E402

ART = "data/art/_sets/"
ANGELICA = ART + "angel-primes/female/angelica/1_Alpha/"


class NameTests(unittest.TestCase):
    def test_design_fixtures(self):
        cases = [
            (ANGELICA + "1_Prime/angelica-alpha-prime.json", "Angelica_Alpha_1_Prime", "Angelica_FireRed_Alpha_1_Prime", "firered"),
            (ANGELICA + "1_Prime/angelica-alpha-prime-3qg.json", "Angelica_Alpha_1_Prime_3QG", "Angelica_Qwen_Alpha_1_Prime_3QG", "qwen"),
            (ANGELICA + "2_Bare/base/angelica-alpha-bare-base.json", "Angelica_Alpha_2_Bare_Base", "Angelica_Qwen_Alpha_2_Bare_Base", "qwen"),
            (ANGELICA + "4_Outfits/celestial/core/angelica-alpha-outfit-celestial-core-a.json",
             "Angelica_Alpha_4_Outfit_Celestial_Core_A", "Angelica_Qwen_Alpha_4_Outfit_Celestial_Core_A", "qwen"),
            (ART + "sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime-ar.json", "Female_Alpha_1_Prime_Ar", "Female_Qwen_Alpha_1_Prime_Ar", "qwen"),
            (ART + "drakn-sisters/drakness/5_Scenes/glamour/drakness-scene-staged-enchanted-evening.json",
             "Drakness_Scene_Staged_Enchanted_Evening", "Drakness_FireRed_Scene_Staged_Enchanted_Evening", "firered"),
            ("data/animation/_sets/drakn-sisters/drakness/7_Video/glamour/drakness-video-staged-enchanted-evening.json",
             "Drakness_Video_Staged_Enchanted_Evening", "Drakness_MiniMax_Video_Staged_Enchanted_Evening", "minimax"),
            (ART + "sovereign-territories/sovereign-territories/brand/icon/sovereign-territories-brand-icon-earth.json",
             "SovereignTerritories_Brand_Icon_Earth", "SovereignTerritories_Qwen_Brand_Icon_Earth", "qwen"),
            (ART + "drakn-bound/zephyr-galeheart/1_Alpha/zephyr-galeheart-x-pose.json", "ZephyrGaleheart_X_Pose", "ZephyrGaleheart_Qwen_X_Pose", "qwen"),
            (ART + "sovereign-dawn/workers/card/workers-card-carpenter.json", "Workers_Card_Carpenter", "Workers_Qwen_Card_Carpenter", "qwen"),
        ]
        for path, prompt, workflow, engine in cases:
            with self.subTest(path=path):
                name = sn.parse(path)
                self.assertEqual(name.prompt, prompt)
                self.assertEqual(name.workflow(engine), workflow)

    def test_paths_division_and_flow(self):
        name = sn.parse(ANGELICA + "1_Prime/angelica-alpha-prime.json")
        self.assertEqual((name.kind, name.group, name.division, name.folder), ("art", "angel-primes", "female", "angelica"))
        self.assertEqual(name.prompt_path, "prompts/angel-primes/female/Angelica/Angelica_Alpha_1_Prime.txt")
        self.assertEqual(name.install_dir, "female/angelica/1_Alpha/1_Prime")
        self.assertEqual(name.workflow("qwen", "tight-crop"), "Angelica_Qwen_Alpha_1_Prime_TightCrop")
        video = sn.parse("data\\animation\\_sets\\drakn-sisters\\drakness\\7_Video\\glamour\\drakness-video-staged-enchanted-evening.json")
        self.assertEqual((video.kind, video.division, video.install_dir), ("animation", None, "drakness/7_Video/glamour"))

    def test_a_stem_must_start_with_its_hero_folder(self):
        for bad in (ART + "drakn-bound/zephyr-galeheart/1_Alpha/zephyr-x-pose.json",
                    ART + "drakn-bound/zephyr-galeheart/1_Alpha/zephyr-galeheart-.json",
                    "prompts/x/y/z.json", ART + "group/hero.json"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                sn.parse(bad)


class ScanTests(unittest.TestCase):
    def test_the_library_parses_with_unique_prompt_names(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        found = sn.scan(root)
        self.assertIn("data/art/_sets/sovereign-dawn/workers/card/workers-card-carpenter.json", found)
        self.assertTrue(any(name.kind == "animation" for name in found.values()))

    def test_a_case_insensitive_prompt_collision_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            for rel in ("data/art/_sets/g/hero/a/hero-x-pose.json", "data/art/_sets/g/he-ro/b/he-ro-x-pose.json"):
                path = pathlib.Path(tmp, rel)
                path.parent.mkdir(parents=True)
                path.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Hero_X_Pose"):
                sn.scan(tmp, kinds=("art",))

    def test_art_reference_survives_a_folder_move_but_rejects_missing_or_ambiguous_stems(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            path = root / ART / "g/hero/1_Alpha/1_Prime/hero-alpha-base.json"
            path.parent.mkdir(parents=True)
            path.write_text("{}", encoding="utf-8")
            original = sn.parse(path)
            moved = path.parent / "ordered" / path.name
            moved.parent.mkdir()
            path.rename(moved)
            sources = sn.art_source_paths(sn.scan(root))
            resolved = sn.resolve_art_source(original.stem, sources)
            self.assertEqual(root / resolved, moved)
            self.assertEqual(sn.parse(resolved).prompt_path, original.prompt_path)
            with self.assertRaisesRegex(ValueError, "does not exist"):
                sn.resolve_art_source("hero-alpha-missing", sources)
            with self.assertRaisesRegex(ValueError, "expected an art source filename stem"):
                sn.resolve_art_source(resolved, sources)
            duplicate = root / ART / "g/hero/1_Alpha/2_Bare" / path.name
            duplicate.parent.mkdir()
            duplicate.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "both use source stem hero-alpha-base"):
                sn.scan(root)

    def test_siblings_get_subsections_and_a_base_keeps_the_folder(self):
        scenes = ART + "drakn-sisters/drakness/5_Scenes/glamour/"
        names = [sn.parse(scenes + f"drakness-scene-{s}.json") for s in ("glamour", "staged-enchanted-evening")]
        self.assertEqual(sn.render_prefixes(names, "qwen"), {
            "Drakness_Qwen_Scene_Glamour": "drakn-sisters/drakness/5_Scenes/glamour/Drakness_Qwen_Scene_Glamour",
            "Drakness_Qwen_Scene_Staged_Enchanted_Evening":
                "drakn-sisters/drakness/5_Scenes/glamour/Staged-Enchanted-Evening/Drakness_Qwen_Scene_Staged_Enchanted_Evening"})

    def test_base_variants_use_the_tail_and_the_quarter_alias(self):
        prime = ANGELICA + "1_Prime/angelica-alpha-prime"
        base, quarter = (sn.parse(prime + s + ".json") for s in ("", "-3qg"))
        prefixes = sn.render_prefixes([base, quarter, (base, "alternate")], "qwen")
        self.assertEqual(prefixes["Angelica_Qwen_Alpha_1_Prime"], "angel-primes/female/angelica/1_Alpha/1_Prime/Angelica_Qwen_Alpha_1_Prime")
        self.assertEqual(prefixes["Angelica_Qwen_Alpha_1_Prime_3QG"], "angel-primes/female/angelica/1_Alpha/1_Prime/3G/Angelica_Qwen_Alpha_1_Prime_3QG")
        self.assertEqual(prefixes["Angelica_Qwen_Alpha_1_Prime_Alternate"],
                         "angel-primes/female/angelica/1_Alpha/1_Prime/Alternate/Angelica_Qwen_Alpha_1_Prime_Alternate")

    def test_every_sibling_gets_its_own_render_folder(self):
        prime = ANGELICA + "1_Prime/angelica-alpha-prime"
        names = [sn.parse(prime + s + ".json") for s in ("", "-3qg", "-variant", "-variant-3qg", "-ponytail-test")]
        prefixes = sn.render_prefixes(names, "qwen")
        folders = {name: prefix.rsplit("/", 1)[0].removeprefix("angel-primes/female/angelica/1_Alpha/1_Prime") for name, prefix in prefixes.items()}
        self.assertEqual(folders, {"Angelica_Qwen_Alpha_1_Prime": "", "Angelica_Qwen_Alpha_1_Prime_3QG": "/3G",
                                   "Angelica_Qwen_Alpha_1_Prime_Variant": "/Variant", "Angelica_Qwen_Alpha_1_Prime_Variant_3QG": "/Variant-3G",
                                   "Angelica_Qwen_Alpha_1_Prime_Ponytail_Test": "/Ponytail-Test"})

    def test_a_lone_workflow_needs_no_subsection(self):
        name = sn.parse(ART + "drakn-bound/zephyr-galeheart/1_Alpha/zephyr-galeheart-x-pose.json")
        self.assertEqual(sn.render_prefixes([name], "qwen"),
                         {"ZephyrGaleheart_Qwen_X_Pose": "drakn-bound/zephyr-galeheart/1_Alpha/ZephyrGaleheart_Qwen_X_Pose"})

    def test_firered_renders_in_its_own_folder_and_keeps_the_subsections(self):
        prime = ANGELICA + "1_Prime/angelica-alpha-prime"
        base, quarter = (sn.parse(prime + s + ".json") for s in ("", "-3qg"))
        self.assertEqual(sn.render_prefixes([base, quarter], "firered"), {
            "Angelica_FireRed_Alpha_1_Prime": "angel-primes/female/angelica/1_Alpha/1_Prime/firered/Angelica_FireRed_Alpha_1_Prime",
            "Angelica_FireRed_Alpha_1_Prime_3QG": "angel-primes/female/angelica/1_Alpha/1_Prime/firered/3G/Angelica_FireRed_Alpha_1_Prime_3QG"})


if __name__ == "__main__":
    unittest.main()
