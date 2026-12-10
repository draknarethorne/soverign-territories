#!/usr/bin/env python3
"""Tests for reusable piece resolution and the shared edit prompt's token contract.

Most tests use throwaway pieces; the edit-pilot integration test reads the real
assembly card and template without writing generated output.

Run: python -m unittest tools.generators.test_gen_prompt_extends
"""
import copy
import contextlib
import io
import json
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from jsonschema import Draft7Validator

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_prompt as gp  # noqa: E402
import gen_animation as ga  # noqa: E402
import scaffold_angel_set as angel_scaffold  # noqa: E402
import scaffold_generic_set as generic_scaffold  # noqa: E402
import scaffold_alpha_poses as alpha_poses  # noqa: E402
import scaffold_edit as edit_scaffold  # noqa: E402
import source_naming  # noqa: E402

def source_file(base, word="card"):
    """A throwaway card path shaped like a source, so generate() can name its prompt: <base>/data/art/_sets/test-set/tester/tester-<word>.json."""
    path = pathlib.Path(base, "data/art/_sets/test-set/tester", f"tester-{word}.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


FEMALE_ALPHA = pathlib.Path("data/art/_sets/sovereign-females/female/1_Alpha")


def female_alpha_card(filename):
    """Repo-relative path of a real Female 1_Alpha card, found by name so pose-group folders can move."""
    repo = pathlib.Path(__file__).resolve().parents[2]
    hits = sorted((repo / FEMALE_ALPHA).rglob(filename))
    if len(hits) != 1:
        raise FileNotFoundError(f"expected one {filename} under {FEMALE_ALPHA}, found {len(hits)}")
    return hits[0].relative_to(repo)


def female_outfit_card(name):
    return female_alpha_card(f"female-alpha-outfit-{name}.json")


class ExtendsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.patch = mock.patch.object(gp, "ROOT", self.tmp)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, rel, **fields):
        p = self.tmp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"id": rel, "kind": "jewelry", "name": rel, "compatibleStages": ["scene"], **fields}), encoding="utf-8")
        return p

    BASE = "a plain {{METAL}} necklace."

    def test_a_piece_without_extends_is_unchanged(self):
        p = self.put("a.json", description=self.BASE)
        self.assertEqual(gp.load_piece(p)["description"], self.BASE)

    def test_a_set_joins_the_descriptions_of_the_pieces_it_includes(self):
        self.put("ring.json", description="a slim {{METAL}} band.")
        self.put("ear.json", description="small {{METAL}} studs")
        p = self.put("set.json", includes=["ring.json", "ear.json"])
        out = gp.load_piece(p)
        self.assertEqual(out["description"], "a slim {{METAL}} band; small {{METAL}} studs")
        self.assertNotIn("includes", out)

    def test_a_set_can_include_a_piece_that_extends_a_frame(self):
        self.put("base.json", description="a pendant of [[SHAPE]]")
        self.put("hero.json", extends="base.json", vars={"SHAPE": "a curved feather"})
        self.put("ring.json", description="a slim band")
        p = self.put("set.json", includes=["hero.json", "ring.json"])
        self.assertEqual(gp.load_piece(p)["description"], "a pendant of a curved feather; a slim band")

    def test_base_placeholder_splices_the_base_text(self):
        self.put("base.json", description=self.BASE)
        p = self.put("hero.json", extends="base.json", description="{{BASE}} A tiny {{GEM}} sun hangs from it.")
        self.assertEqual(gp.load_piece(p)["description"], "a plain {{METAL}} necklace. A tiny {{GEM}} sun hangs from it.")

    def test_leading_plus_appends_to_the_base(self):
        self.put("base.json", description=self.BASE)
        p = self.put("hero.json", extends="base.json", description="+ A tiny sun hangs from it.")
        self.assertEqual(gp.load_piece(p)["description"], "a plain {{METAL}} necklace. A tiny sun hangs from it.")

    def test_plus_before_punctuation_continues_the_base_sentence(self):
        self.put("base.json", description="a plain {{METAL}} necklace")
        p = self.put("hero.json", extends="base.json", description="+, with a tiny sun hanging from it")
        self.assertEqual(gp.load_piece(p)["description"], "a plain {{METAL}} necklace, with a tiny sun hanging from it")

    def test_a_plain_description_replaces_the_base(self):
        self.put("base.json", description=self.BASE)
        p = self.put("hero.json", extends="base.json", description="a different thing")
        self.assertEqual(gp.load_piece(p)["description"], "a different thing")

    def test_negatives_merge_and_other_fields_are_inherited(self):
        self.put("base.json", description=self.BASE, negatives=["chains", "straps"], compatibleStages=["armor"])
        p = self.put("hero.json", extends="base.json", description="+ more", negatives=["straps", "cups"])
        out = gp.load_piece(p)
        self.assertEqual(out["negatives"], ["chains", "straps", "cups"])
        self.assertNotIn("extends", out)

    def test_selected_negative_slots_deduplicate_whole_phrases_in_template_order(self):
        self.put("a.json", description="first", negatives=["Hands, fingers", "blur"])
        self.put("b.json", description="second", negatives=["hands, FINGERS", "noise"])
        card = {"components": {"a": "a.json", "b": "b.json"}}
        original = gp.resolve_components_tokens(card)
        deduped = gp.resolve_components_tokens(card, ("B", "A"))
        self.assertEqual(original["A_NEG"], "Hands, fingers, blur")
        self.assertEqual(original["B_NEG"], "hands, FINGERS, noise")
        self.assertEqual(deduped["B_NEG"], "hands, FINGERS, noise")
        self.assertEqual(deduped["A_NEG"], "blur")

    def test_chains_resolve_through_several_bases(self):
        self.put("a.json", description="one")
        self.put("b.json", extends="a.json", description="{{BASE}} two")
        p = self.put("c.json", extends="b.json", description="{{BASE}} three")
        self.assertEqual(gp.load_piece(p)["description"], "one two three")

    def test_a_cycle_stops_with_an_error(self):
        self.put("a.json", extends="b.json", description="{{BASE}} x")
        p = self.put("b.json", extends="a.json", description="{{BASE}} y")
        with self.assertRaises(SystemExit) as cm:
            gp.load_piece(p)
        self.assertIn("extends itself", str(cm.exception))

    def test_a_missing_base_stops_with_an_error(self):
        p = self.put("a.json", extends="nope.json", description="x")
        with self.assertRaises(SystemExit) as cm:
            gp.load_piece(p)
        self.assertIn("does not exist", str(cm.exception))

    FRAME = "armor of {{METAL}}: plates shaped like [[SHAPE]], set with [[GEM]]."

    def test_slots_in_a_frame_are_filled_by_vars(self):
        self.put("frame.json", description=self.FRAME)
        p = self.put("hero.json", extends="frame.json", vars={"SHAPE": "feathers", "GEM": "a jade gem"})
        out = gp.load_piece(p)
        self.assertEqual(out["description"], "armor of {{METAL}}: plates shaped like feathers, set with a jade gem.")
        self.assertNotIn("vars", out)

    def test_vars_chain_and_the_nearest_value_wins(self):
        self.put("frame.json", description=self.FRAME, vars={"GEM": "a plain gem"})
        self.put("mid.json", extends="frame.json", vars={"SHAPE": "moons"})
        p = self.put("hero.json", extends="mid.json", vars={"GEM": "a moonstone"})
        self.assertEqual(gp.load_piece(p)["description"], "armor of {{METAL}}: plates shaped like moons, set with a moonstone.")

    def test_an_unfilled_slot_is_an_error(self):
        self.put("frame.json", description=self.FRAME)
        p = self.put("hero.json", extends="frame.json", vars={"SHAPE": "feathers"})
        with self.assertRaises(SystemExit) as cm:
            gp.load_piece(p)
        self.assertIn("GEM", str(cm.exception))

    def test_vars_from_a_design_file_are_shared_and_own_vars_win(self):
        self.put("frame.json", description=self.FRAME)
        design = self.put("design.json", kind="design", vars={"SHAPE": "feathers", "GEM": "a jade gem"})
        design.write_text(json.dumps({"id": "design", "kind": "design", "name": "d", "compatibleStages": ["armor"], "vars": {"SHAPE": "feathers", "GEM": "a jade gem"}}), encoding="utf-8")
        p = self.put("hero.json", extends="frame.json", varsFrom="design.json")
        self.assertEqual(gp.load_piece(p)["description"], "armor of {{METAL}}: plates shaped like feathers, set with a jade gem.")
        q = self.put("other.json", extends="frame.json", varsFrom="design.json", vars={"GEM": "a ruby"})
        self.assertTrue(gp.load_piece(q)["description"].endswith("set with a ruby."))

    def test_slots_also_fill_inside_a_plus_extension_and_negatives(self):
        self.put("frame.json", description=self.FRAME, negatives=["no [[SHAPE]] cups"])
        p = self.put("hero.json", extends="frame.json", description="+ Extra [[SHAPE]].", vars={"SHAPE": "wings", "GEM": "a ruby"})
        out = gp.load_piece(p)
        self.assertTrue(out["description"].endswith("a ruby. Extra wings."))
        self.assertEqual(out["negatives"], ["no wings cups"])


class MasculineTests(unittest.TestCase):
    def test_possessive_and_object_pronouns(self):
        self.assertEqual(gp.masculine("She leaps with her weapon swept behind her and her free hand flung forward."),
                         "He leaps with his weapon swept behind him and his free hand flung forward.")

    def test_her_before_a_noun_is_his_and_at_the_end_is_him(self):
        self.assertEqual(gp.masculine("Her hair lifts around her. She smiles to her left."), "His hair lifts around him. He smiles to his left.")

    def test_himself_and_hers(self):
        self.assertEqual(gp.masculine("the choice is hers; she steadies herself"), "the choice is his; he steadies himself")


class SlugFilterTests(unittest.TestCase):
    def test_video_accepts_the_same_slug_and_display_name_filters_as_art(self):
        paths = ga.iter_card_paths(group="drakn-sisters", slug="drakness")
        self.assertTrue(paths)
        self.assertEqual(paths, ga.iter_card_paths(group="drakn-sisters", slug="Drakness"))
        self.assertTrue(all("/drakness/" in path for path in paths))

    def test_a_slug_named_like_a_division_matches_only_that_hero(self):
        """The generic Female hero must not pick the named female Angel division."""
        paths = gp.iter_card_paths(group="sovereign-females", slug="female")
        self.assertTrue(paths)
        self.assertTrue(all("/sovereign-females/female/" in p.as_posix() for p in paths))
        self.assertTrue(all("/female/azaline/" not in p.as_posix() for p in paths))
        self.assertFalse(gp.iter_card_paths(group="angel-primes", slug="female"))
        self.assertTrue(any("/female/azaline/" in p.as_posix() for p in gp.iter_card_paths(group="angel-primes", slug="azaline")), "a normal angel is still found by her slug")

    def test_generic_group_move_preserves_generated_tokens(self):
        for group, slug in (("sovereign-females", "female"), ("sovereign-males", "male")):
            cards = gp.iter_card_paths(group=group, slug=slug)
            self.assertTrue(cards)
            self.assertFalse(gp.iter_card_paths(group="angel-primes", slug=slug))
            for card in cards:
                with self.subTest(card=card):
                    current = gp.generate(card, tokens_only=True)
                    with mock.patch.object(gp, "group_of", return_value="angel-primes"):
                        previous = gp.generate(card, tokens_only=True)
                    self.assertEqual(current, previous)

    def test_generic_scaffolding_previews_and_preserves_existing_cards(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            art = pathlib.Path(tmp) / "data/art"
            with mock.patch.object(generic_scaffold, "ART", art), \
                    mock.patch.object(generic_scaffold.library.subprocess, "run",
                                      side_effect=AssertionError("unexpected Angel scaffold")):
                for slug in ("female", "male"):
                    group = f"sovereign-{slug}s"
                    before = {p: p.read_bytes() for p in art.rglob("*") if p.is_file()}
                    preview = generic_scaffold.build_generic(slug)
                    self.assertGreater(preview.made, 0)
                    self.assertEqual(before, {p: p.read_bytes() for p in art.rglob("*") if p.is_file()})
                    built = generic_scaffold.build_generic(slug, dry_run=False)
                    self.assertEqual(built.made, preview.made)
                    cards = sorted((art / "_sets" / group / slug).rglob("*.json"))
                    self.assertTrue(cards)
                    for path in cards:
                        card = json.loads(path.read_text(encoding="utf-8"))
                        self.assertTrue(source_naming.parse(path).prompt_path.startswith(f"prompts/{group}/{slug.capitalize()}/"))
                        self.assertEqual(card["heroArt"], f"data/art/heroes/{group}/{slug}.json")
                    protected = next(p for p in cards if p.name == f"{slug}-view-back.json")
                    edited = json.loads(protected.read_text(encoding="utf-8"))
                    edited["notes"] = "Retain the user's change"
                    protected.write_text(json.dumps(edited), encoding="utf-8")
                    original = protected.read_bytes()
                    repeat = generic_scaffold.build_generic(slug, dry_run=False)
                    self.assertEqual(repeat.made, 0)
                    self.assertEqual(protected.read_bytes(), original)
                self.assertFalse((art / "_sets" / "angel-primes").exists())

    def test_angel_scaffolder_does_not_run_generic_sets(self):
        with mock.patch.object(sys, "argv", ["scaffold_angel_set.py", "--all"]), \
                mock.patch.object(angel_scaffold, "build") as build, \
                mock.patch.object(angel_scaffold, "build_older"), \
                mock.patch.object(generic_scaffold, "build_generic") as generic:
            angel_scaffold.main()
            self.assertTrue(build.called)
            generic.assert_not_called()
        with mock.patch.object(sys, "argv", ["scaffold_angel_set.py", "--alpha"]), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            angel_scaffold.main()
        with mock.patch.object(sys, "argv", ["scaffold_angel_set.py", "--slug", "female"]), \
                self.assertRaisesRegex(SystemExit, "scaffold-generic"):
            angel_scaffold.main()


class ArtPromptIntegrationTests(unittest.TestCase):
    def test_card_selection_accepts_source_slug_or_canonical_hero_name(self):
        source_slug = gp.iter_card_paths("drakn-sisters", "drakness", "*")
        hero_name = gp.iter_card_paths("drakn-sisters", "Drakness", "*")
        self.assertTrue(source_slug)
        self.assertEqual(hero_name, source_slug)

    def test_cleanup_keeps_video_prompts_in_shared_hero_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            output_dir = root / "prompts/test-set/Tester"
            output_dir.mkdir(parents=True)
            expected = output_dir / "Tester_Alpha_1_Prime.txt"
            stale = output_dir / "Tester_Alpha_1_Prime_Audition.txt"
            video = output_dir / "Tester_Video_Scene.txt"
            for path in (expected, stale, video):
                path.write_text("prompt\n", encoding="utf-8")
            expected_outputs = {"prompts/test-set/Tester/Tester_Alpha_1_Prime.txt"}

            with mock.patch.object(gp, "ROOT", root):
                self.assertEqual(
                    gp.cleanup_orphans(expected_outputs),
                    ["prompts/test-set/Tester/Tester_Alpha_1_Prime_Audition.txt"],
                )
                self.assertTrue(video.exists())
                gp.cleanup_orphans(expected_outputs, apply=True)
            self.assertFalse(stale.exists())
            self.assertTrue(video.exists())

    def test_dry_run_reports_prompt_changes_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            same = root / "prompts/test-set/Tester/Tester_Same.txt"
            changed = root / "prompts/test-set/Tester/Tester_Changed.txt"
            same.parent.mkdir(parents=True)
            same.write_text("same\n", encoding="utf-8")
            changed.write_text("old\n", encoding="utf-8")
            out = io.StringIO()
            with mock.patch.object(gp, "ROOT", root), mock.patch.object(gp, "PROMPT_CHANGES", gp.collections.Counter()), \
                    contextlib.redirect_stdout(out):
                results = [gp.write_prompt("prompts/test-set/Tester/" + name, text, dry_run=True)
                           for name, text in (("Tester_Same.txt", "same\n"), ("Tester_Changed.txt", "new\n"),
                                              ("Tester_New.txt", "new\n"))]
                summary = gp.change_summary()
            self.assertEqual(results, ["unchanged", "updated", "created"])
            self.assertEqual(summary, "1 created, 1 updated, 1 unchanged")
            self.assertEqual(changed.read_text(encoding="utf-8"), "old\n")
            self.assertFalse((root / "prompts/test-set/Tester/Tester_New.txt").exists())
            self.assertNotIn("Tester_Same", out.getvalue())
            self.assertIn("would update prompts/test-set/Tester/Tester_Changed.txt", out.getvalue())

    def assert_sections_include_selected_tokens(self, positive, tokens, sections):
        for label, token in sections:
            with self.subTest(section=label):
                self.assertIn(f"{label}:".lower(), positive.lower())
                value = tokens[token].strip().rstrip(".")
                self.assertTrue(value)
                self.assertIn(value.lower(), positive.lower())

    def test_batch_generation_fails_and_skips_cleanup_after_a_prompt_error(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = root / edit_scaffold.GENERIC / "background/female-edit-background.json"
        with mock.patch.object(sys, "argv", ["gen_prompt.py", "--group", "sovereign-females", "--cleanup"]), \
             mock.patch.object(gp, "iter_card_paths", return_value=[card]), \
             mock.patch.object(gp, "generate", side_effect=SystemExit("fixture failure")), \
             mock.patch.object(gp, "cleanup_orphans") as cleanup, \
             mock.patch("builtins.print"), \
             self.assertRaisesRegex(SystemExit, "1 prompt generation.*failed"):
            gp.main()
        cleanup.assert_not_called()

    def test_edit_scaffold_previews_creates_and_preserves_existing_files(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            fixture = pathlib.Path(tmp)
            generic = root / edit_scaffold.GENERIC
            for name in (
                "background/female-edit-background.json", "cleanup/female-edit-cleanup.json",
                "full/female-edit-full.json", "deluxe/female-edit-deluxe-seated.json",
                "pose/female-edit-pose-grounded-three-quarter.json",
                "background/female-edit-background-basic.json", "cleanup/female-edit-cleanup-basic.json",
                "enhance/female-edit-enhance-basic.json",
                *(f"pose/female-edit-pose-{pose}.json" for pose in edit_scaffold.POSES),
            ):
                target = fixture / edit_scaffold.GENERIC / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(generic / name, target)
            identity = fixture / "data/art/heroes/sovereign-females/female.json"
            identity.parent.mkdir(parents=True, exist_ok=True)
            identity.write_text(json.dumps({"art": {"palette": {}, "physique": {"bust": "test"}}}), encoding="utf-8")
            for path, family in (
                ("data/art/edits/background/clean-seamless.json", "background"),
                ("data/art/edits/cleanup/basic.json", "cleanup"),
                ("data/art/edits/enhance/source-outfit.json", "enhance"),
                ("data/art/edits/full/source-extension.json", "full"),
                ("data/art/edits/full/source-extension-selected-outfit.json", "full"),
                ("data/art/edits/deluxe/bedroom-pose.json", "deluxe"),
                ("data/art/edits/deluxe/task-seated.json", "deluxe"),
                ("data/art/edits/pose/pose-task.json", "pose"),
                ("data/art/edits/pose/source-pose.json", "pose"),
            ):
                task = fixture / path
                task.parent.mkdir(parents=True, exist_ok=True)
                task.write_text(json.dumps({"tags": [family]}), encoding="utf-8")
            anchor = fixture / edit_scaffold.GENERIC / "background/female-edit-background.json"
            original_anchor, original_identity = anchor.read_bytes(), identity.read_bytes()
            policies, cards = edit_scaffold.plan(fixture, ["sovereign-females"])
            self.assertEqual(len(policies), 24)
            self.assertTrue(cards)
            self.assertEqual(anchor.read_bytes(), original_anchor)
            self.assertEqual(identity.read_bytes(), original_identity)
            target = cards[0][0]
            self.assertFalse(target.exists())
            # another source under the same hero whose path derives the same prompt name
            clash = fixture / edit_scaffold.GENERIC / "clash" / target.name
            clash.parent.mkdir(parents=True, exist_ok=True)
            clash.write_text("{}", encoding="utf-8")
            self.assertEqual(source_naming.parse(clash).prompt, source_naming.parse(target).prompt)
            with self.assertRaisesRegex(ValueError, "Prompt name already exists"):
                edit_scaffold.plan(fixture, ["sovereign-females"])
            self.assertEqual(clash.read_text(encoding="utf-8"), "{}")
            self.assertFalse(target.exists())
            clash.unlink()
            clash.parent.rmdir()
            with mock.patch.object(edit_scaffold, "ROOT", fixture), mock.patch("builtins.print"):
                with self.assertRaisesRegex(SystemExit, "incomplete"):
                    edit_scaffold.main(["--group", "sovereign-females", "--check", "--summary"])
                edit_scaffold.main(["--group", "sovereign-females", "--apply", "--summary"])
                edit_scaffold.main(["--group", "sovereign-females", "--check", "--summary"])
            self.assertEqual(anchor.read_bytes(), original_anchor)
            self.assertEqual(identity.read_bytes(), original_identity)
            custom = fixture / edit_scaffold.policy_path("background", "wearing")
            edited = json.loads(custom.read_text(encoding="utf-8"))
            edited["description"] = "User-authored customization"
            custom.write_text(json.dumps(edited), encoding="utf-8")
            with mock.patch.object(edit_scaffold, "ROOT", fixture), mock.patch("builtins.print"):
                edit_scaffold.main(["--group", "sovereign-females", "--apply", "--summary"])
            self.assertEqual(json.loads(custom.read_text(encoding="utf-8"))["description"], edited["description"])
            pose = fixture / edit_scaffold.GENERIC / "pose/female-edit-pose-grounded-three-quarter.json"
            original_pose = json.loads(pose.read_text(encoding="utf-8"))
            original_pose["components"]["edit_task"] = "data/art/edits/pose/pose-task.json"
            pose.write_text(json.dumps(original_pose), encoding="utf-8")
            before = pose.read_bytes()
            with mock.patch.object(edit_scaffold, "ROOT", fixture), mock.patch("builtins.print"):
                with self.assertRaisesRegex(SystemExit, "alignment is incomplete"):
                    edit_scaffold.main(["--group", "sovereign-females", "--align", "--check", "--summary"])
                self.assertEqual(pose.read_bytes(), before)
                edit_scaffold.main(["--group", "sovereign-females", "--align", "--apply", "--summary"])
                edit_scaffold.main(["--group", "sovereign-females", "--align", "--check", "--summary"])
            aligned_pose = json.loads(pose.read_text(encoding="utf-8"))
            self.assertNotIn("output", aligned_pose)
            self.assertEqual(aligned_pose["heroArt"], original_pose["heroArt"])
            self.assertEqual(identity.read_bytes(), original_identity)
            self.assertEqual(json.loads(custom.read_text(encoding="utf-8"))["description"], edited["description"])

    def test_scaffolded_edit_variants_resolve_their_own_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        anchors = (
            ("sovereign-females", "female/0_Edit/background/female-edit-background.json", "female"),
            ("angel-primes", "female/angelica/0_Edit/background/angelica-edit-background.json", "female"),
            ("angel-primes", "male/angelo/0_Edit/background/angelo-edit-background.json", "male"),
            ("drakn-sisters", "drakness/0_Edit/background/drakness-edit-background.json", "female"),
        )
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for group, rel, sex in anchors:
                anchor_path = root / "data/art/_sets" / group / rel
                anchor = json.loads(anchor_path.read_text(encoding="utf-8"))
                for family in edit_scaffold.FAMILIES[:4]:
                    for level in ("bust", "basic", "enhance", "plus"):
                        card = edit_scaffold.make_card(root, group, anchor_path, anchor, sex, family, level)
                        identity = gp.load_identity(card["heroArt"])
                        identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
                        identity["art"]["physique"]["bust" if sex == "female" else "chest"] = "IDENTITY_DETAIL_MARKER"
                        identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
                        path.write_text(json.dumps(card), encoding="utf-8")
                        with self.subTest(group=group, sex=sex, family=family, level=level), \
                             mock.patch.object(gp, "load_identity", return_value=identity), \
                             mock.patch.object(pathlib.Path, "mkdir"), \
                             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                             mock.patch("builtins.print"):
                            gp.generate(path)
                            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                            self.assertIn("identity_detail_marker", positive)
                            self.assertEqual("identity_frame_marker" in positive, level in ("enhance", "plus"))
                            self.assertEqual("identity_hair_marker" in positive, level != "bust")
                            self.assertIn("likeness:", positive)
                            self.assertNotIn("{{", positive)
                            if level == "plus":
                                self.assertEqual(card["components"]["wearing"], edit_scaffold.PLUS[sex])

    def test_edit_alignment_preserves_identity_outputs_and_custom_examples(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = root / "data/art/_sets/angel-primes/female/angelica/0_Edit"
        for family, variant in (("background", "basic"), ("cleanup", "enhance"),
                                ("enhance", "plus"), ("full", "plus"),
                                ("pose", "grounded-three-quarter"),
                                ("deluxe", "seated")):
            path = base / family / f"angelica-edit-{family}-{variant}.json"
            original = json.loads(path.read_text(encoding="utf-8"))
            aligned = edit_scaffold.aligned_card(original, "female", family, variant)
            self.assertEqual(aligned["heroArt"], original["heroArt"])
            self.assertNotIn("output", aligned)
            self.assertEqual(edit_scaffold.aligned_card(aligned, "female", family, variant), aligned)
            self.assertEqual(aligned["components"]["likeness"], edit_scaffold.FACE)
            if family in ("pose", "deluxe"):
                self.assertEqual(aligned["components"]["view"], original["components"]["view"])
                self.assertEqual(aligned["components"]["body"], "{{FIGURE}}")
            if family == "pose":
                self.assertEqual(aligned["components"]["edit_task"], "data/art/edits/pose/source-pose.json")
                self.assertEqual(aligned["components"]["background"], "data/art/reference/background/preserve-scenery.json")
            if family == "deluxe":
                self.assertEqual(aligned["components"]["wearing"], "data/art/edits/deluxe/outfit-seated.json")
            if variant == "plus":
                self.assertEqual(aligned["components"]["wearing"], edit_scaffold.PLUS["female"])
        custom = json.loads((root / edit_scaffold.GENERIC / "pose/female-edit-pose-custom.json").read_text(encoding="utf-8"))
        self.assertEqual(edit_scaffold.aligned_card(custom, "female", "pose", "custom"), custom)

    def test_existing_edit_ladder_renders_selected_identity_fields(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        characters = (
            ("sovereign-females/female", "female", "female"),
            ("angel-primes/female/angelica", "angelica", "female"),
            ("angel-primes/male/angelo", "angelo", "male"),
            ("drakn-sisters/drakness", "drakness", "female"),
        )
        for folder, slug, sex in characters:
            for family in edit_scaffold.FAMILIES[:4]:
                for level in ("bust", "basic", "enhance", "plus"):
                    path = root / "data/art/_sets" / folder / "0_Edit" / family / f"{slug}-edit-{family}-{level}.json"
                    card = json.loads(path.read_text(encoding="utf-8"))
                    identity = gp.load_identity(card["heroArt"])
                    identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
                    identity["art"]["physique"]["bust" if sex == "female" else "chest"] = "IDENTITY_DETAIL_MARKER"
                    identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
                    with self.subTest(character=slug, family=family, level=level), \
                         mock.patch.object(gp, "load_identity", return_value=identity), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                        self.assertIn("identity_detail_marker", positive)
                        self.assertEqual("identity_frame_marker" in positive, level in ("enhance", "plus"))
                        self.assertEqual("identity_hair_marker" in positive, level != "bust")
                        self.assertIn("likeness:", positive)
                        self.assertNotIn("{{", positive)

    def test_deluxe_alignment_uses_each_pose_and_removes_male_heels(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = root / "data/art/_sets/angel-primes/male/angelo/0_Edit/deluxe"
        selections = {slot: set() for slot in ("edit_task", "result", "wearing")}
        for path in base.glob("*.json"):
            card = json.loads(path.read_text(encoding="utf-8"))
            if "-custom" in path.stem:
                continue
            aligned = edit_scaffold.aligned_card(card, "male", "deluxe", path.stem)
            components = aligned["components"]
            self.assertNotIn("legs_feet", components)
            self.assertEqual(components["view"], card["components"]["view"])
            for slot in selections:
                selections[slot].add(components[slot])
                gp.load_piece(root / components[slot])
        for choices in selections.values():
            self.assertEqual(len(choices), 8)

    def test_alignment_preserves_legacy_male_frame_while_fixing_clothing_policy(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / "data/art/_sets/angel-primes/male/angelo/0_Edit/background/angelo-edit-background-frame.json"
        card = json.loads(path.read_text(encoding="utf-8"))
        card["components"]["wearing"] = "data/art/edits/policies/clothing-only-preserve-if-present.json"
        updated = edit_scaffold.aligned_card(card, "male", "background", "frame")
        self.assertEqual(updated["components"]["body"], card["components"]["body"])
        self.assertEqual(updated["components"]["wearing"], edit_scaffold.OUTFIT)
        self.assertEqual(updated["heroArt"], card["heroArt"])
        self.assertNotIn("output", updated)

    def test_alignment_keeps_legacy_pose_selections_and_uses_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for folder, slug, sex in (("angel-primes/female/angelica", "angelica", "female"),
                                  ("angel-primes/male/angelo", "angelo", "male")):
            path = root / "data/art/_sets" / folder / "0_Edit/enhance" / f"{slug}-edit-enhance-pose.json"
            original = json.loads(path.read_text(encoding="utf-8"))
            updated = edit_scaffold.aligned_card(original, sex, "enhance", "pose")
            for slot in ("view", "camera", "expression", "eye_detail"):
                self.assertEqual(updated["components"][slot], original["components"][slot])
            self.assertEqual(updated["components"]["body"], "{{FIGURE}}")
            self.assertEqual(updated["components"]["wearing"], edit_scaffold.ADAPTED)
            self.assertEqual(updated["heroArt"], original["heroArt"])
            self.assertNotIn("output", updated)
            self.assertEqual(edit_scaffold.aligned_card(updated, sex, "enhance", "pose"), updated)

    def test_scaffolded_custom_controls_replace_independently(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        anchor_path = root / "data/art/_sets/angel-primes/female/angelica/0_Edit/background/angelica-edit-background.json"
        anchor = json.loads(anchor_path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            directory = pathlib.Path(tmp)
            path = source_file(directory)
            for family in edit_scaffold.FAMILIES:
                card = edit_scaffold.make_card(root, "angel-primes", anchor_path, anchor, "female", family, "custom")
                baseline = copy.deepcopy(card)
                for target in edit_scaffold.TARGETS:
                    baseline["components"].pop("custom_" + target)
                path.write_text(json.dumps(baseline), encoding="utf-8")
                original_tokens = gp.generate(path, tokens_only=True)
                for target in edit_scaffold.TARGETS:
                    custom = directory / f"{family}-{target}.json"
                    data = edit_scaffold.policy(family, target)
                    data.update(mode="replace", description=f"custom_{target}_marker",
                                negatives=[f"custom_{target}_negative"])
                    custom.write_text(json.dumps(data), encoding="utf-8")
                    selected = copy.deepcopy(card)
                    for other in edit_scaffold.TARGETS:
                        if other != target:
                            selected["components"].pop("custom_" + other)
                    selected["components"]["custom_" + target] = custom.as_posix()
                    path.write_text(json.dumps(selected), encoding="utf-8")
                    replaced = gp.generate(path, tokens_only=True)
                    self.assertEqual(replaced[target.upper()], f"custom_{target}_marker")
                    self.assertEqual(replaced[target.upper() + "_NEG"], f"custom_{target}_negative")
                    for other in edit_scaffold.TARGETS:
                        if other != target:
                            self.assertEqual(replaced[other.upper()], original_tokens[other.upper()])
                    with self.subTest(family=family, target=target), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                        positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                        self.assertIn(f"custom_{target}_marker", positive)
                        self.assertNotIn(original_tokens[target.upper()].lower(), positive.lower())
                        self.assertNotIn("{{", positive)

    def test_scaffolded_custom_explicit_task_and_result_allow_held_item(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        anchor_path = root / "data/art/_sets/angel-primes/female/angelica/0_Edit/background/angelica-edit-background.json"
        anchor = json.loads(anchor_path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            directory = pathlib.Path(tmp)
            path = source_file(directory)
            for family in edit_scaffold.FAMILIES[:4]:
                card = edit_scaffold.make_card(root, "angel-primes", anchor_path, anchor, "female", family, "custom")
                baseline = copy.deepcopy(card)
                for target in edit_scaffold.TARGETS:
                    baseline["components"].pop("custom_" + target)
                path.write_text(json.dumps(baseline), encoding="utf-8")
                original = gp.generate(path, tokens_only=True)
                # Fresh scaffolded policies keep the shared, editable repo examples out of the test.
                for target in edit_scaffold.TARGETS:
                    policy_path = directory / f"{family}-{target}.json"
                    selected = edit_scaffold.policy(family, target)
                    if target in ("edit_task", "result"):
                        selected.update(mode="replace", description=f"held_item_{target}_marker")
                    policy_path.write_text(json.dumps(selected), encoding="utf-8")
                    card["components"]["custom_" + target] = policy_path.as_posix()
                path.write_text(json.dumps(card), encoding="utf-8")
                with self.subTest(family=family), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                self.assertIn("held_item_edit_task_marker", positive)
                self.assertIn("held_item_result_marker", positive)
                for target in ("EDIT_TASK", "RESULT"):
                    self.assertNotIn(original[target].lower(), positive)
                for target in ("BACKGROUND", "WEARING"):
                    self.assertEqual(selected[target], original[target])
                self.assertNotIn("remove held objects", selected["VIEW"].lower())
                self.assertNotIn("{{", positive)

    def test_generic_pose_custom_keeps_overrides_and_uses_identity_figure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / edit_scaffold.GENERIC / "pose/female-edit-pose-custom.json"
        card = json.loads(path.read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
        identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
        with mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("identity_frame_marker", positive)
        self.assertNotIn("identity_hair_marker", positive)
        for token in ("VIEW", "BACKGROUND", "HAIR_POLICY", "WEARING", "LIKENESS"):
            self.assertIn(selected[token].rstrip(".").lower(), positive)
        self.assertNotIn("{{", positive)

    def test_generic_enhance_custom_keeps_overrides_and_identity_default(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / edit_scaffold.GENERIC / "enhance/female-edit-enhance-custom.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        for target in edit_scaffold.TARGETS:
            self.assertIn("custom_" + target, card["components"])
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            card["components"].pop("custom_body")
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("identity_frame_marker", positive)
        for token in ("BACKGROUND", "EDIT_TASK", "RESULT", "WEARING"):
            self.assertIn(selected[token].rstrip(".").lower(), positive)
        self.assertNotIn("{{", positive)

    def test_scaffolded_edit_batch_resolves_every_assembly(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = []
        for group in edit_scaffold.GROUPS:
            for path in (root / "data/art/_sets" / group).rglob("*.json"):
                if "0_Edit" not in path.parts or "_archive" in path.parts:
                    continue
                card = json.loads(path.read_text(encoding="utf-8"))
                if card.get("notes") == "Scaffolded Edit recipe; visual acceptance remains open.":
                    cards.append(path)
        self.assertTrue(cards)
        with mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            for path in cards:
                with self.subTest(card=path.relative_to(root)):
                    gp.generate(path)
                    self.assertFalse("{{" in write.call_args.args[1], str(path))

    def test_edit_character_details_use_selected_identity_without_full_figure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/angel-primes/female/angelica/0_Edit/background/angelica-edit-background-basic.json"
        for sex, attribute, detail in (("female", "bust", "ownBust"),
                                       ("male", "chest", "chest")):
            identity = gp.load_identity(f"data/art/heroes/angel-primes/{sex}/" +
                                        ("angelica.json" if sex == "female" else "angelo.json"))
            identity["art"]["physique"][attribute] = "SELECTED_CHEST_MARKER"
            identity["art"]["physique"]["build"] = "UNSELECTED_BUILD_MARKER"
            card = json.loads(source.read_text(encoding="utf-8"))
            card["keyDetails"] = ["hair", detail, "eyes", "skin"]
            card["components"].pop("bust", None)
            card["components"].pop("body", None)
            schema = json.loads((root / "data/art/_schema/art-card.schema.json").read_text(encoding="utf-8"))
            Draft7Validator(schema).validate(card)
            tokens = gp.tokens_for(identity, card["keyDetails"])
            self.assertNotIn("selected_chest_marker", tokens["FIGURE"].lower())
            with self.subTest(sex=sex), tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
                path = source_file(tmp)
                path.write_text(json.dumps(card), encoding="utf-8")
                with mock.patch.object(gp, "load_identity", return_value=identity), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                self.assertIn("selected_chest_marker", positive)
                self.assertNotIn("unselected_build_marker", positive)
                self.assertIn("hair:", positive)
                self.assertIn("eyes:", positive)

    def test_background_basic_uses_identity_detail_without_character_frame(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = (
            ("sovereign-females/female", "female", "bust"),
            ("angel-primes/female/angelica", "angelica", "bust"),
            ("angel-primes/male/angelo", "angelo", "chest"),
            ("drakn-sisters/drakness", "drakness", "bust"),
        )
        for folder, slug, field in cards:
            path = root / "data/art/_sets" / folder / "0_Edit/background" / f"{slug}-edit-background-basic.json"
            card = json.loads(path.read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["physique"][field] = "SELECTED_DETAIL_MARKER"
            identity["art"]["physique"]["build"] = "UNSELECTED_FRAME_MARKER"
            with self.subTest(slug=slug), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                self.assertEqual(card["components"]["wearing"], "data/art/reference/wardrobe/existing-outfit.json")
                gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                self.assertIn("selected_detail_marker", positive)
                self.assertNotIn("unselected_frame_marker", positive)
                self.assertIn("likeness:", positive)

    def test_selected_identity_chest_detail_requires_matching_field(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/angel-primes/female/angelica/0_Edit/background/angelica-edit-background-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for key, field in (("ownBust", "bust"), ("chest", "chest")):
                identity = gp.load_identity(card["heroArt"])
                identity["art"]["physique"].pop(field, None)
                card["keyDetails"] = [key]
                path.write_text(json.dumps(card), encoding="utf-8")
                with self.subTest(key=key), \
                     mock.patch.object(gp, "load_identity", return_value=identity), \
                     self.assertRaisesRegex(SystemExit, f"keyDetails {key} requires identity physique.{field}"):
                    gp.generate(path)

    def test_edit_custom_families_emit_four_independent_controls(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit"
        for family in ("background", "cleanup", "enhance", "full", "deluxe", "pose"):
            path = folder / family / f"female-edit-{family}-custom.json"
            card = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(family=family), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            for target in ("background", "edit_task", "result", "wearing"):
                policy = gp.load_piece(root / card["components"]["custom_" + target])
                self.assertEqual(policy["target"], target)
                self.assertIn(policy["description"].rstrip("."), positive)

    def test_plain_cleanup_preserves_source_characteristics(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup.json"
        card = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(card["components"]["wearing"], "data/art/reference/wardrobe/existing-outfit.json")
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["palette"]["hairColor"] = "CHARACTER_HAIR_MARKER"
        identity["art"]["palette"]["eyeColorGlamour"] = "CHARACTER_EYE_MARKER"
        identity["art"]["palette"]["skinTone"] = "CHARACTER_SKIN_MARKER"
        identity["art"]["physique"]["build"] = "CHARACTER_FIGURE_MARKER"
        with mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("original scenery", positive)
        self.assertIn("preserve visible body proportions", positive)
        for marker in ("character_hair_marker", "character_eye_marker",
                       "character_skin_marker", "character_figure_marker"):
            self.assertNotIn(marker, positive)
        self.assertNotIn("bust:", positive)
        self.assertEqual(gp.art_layout.family(card, "sovereign-females", root), ["cleanup"])

    def test_selected_reference_components_replace_independently(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        sections = (("camera", "Camera"), ("hair_policy", "Hair"),
                    ("makeup", "Makeup"), ("gaze", "Gaze"), ("eye_detail", "Eyes"),
                    ("expression", "Expression"), ("body", "Body"), ("skin_edit", "Skin"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            directory = pathlib.Path(tmp)
            path = source_file(directory)
            for version in ("first", "second"):
                for slot, _ in sections:
                    piece = directory / f"{slot}.json"
                    piece.write_text(json.dumps({
                        "id": f"test-{slot}", "kind": "test", "name": f"Test {slot}",
                        "compatibleStages": ["alpha"],
                        "description": f"{version}_{slot}_marker",
                    }), encoding="utf-8")
                    card["components"][slot] = str(piece)
                path.write_text(json.dumps(card), encoding="utf-8")
                with self.subTest(version=version), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                for slot, label in sections:
                    self.assertIn(f"{label.lower()}: {version}_{slot}_marker", positive)
                    if version == "second":
                        self.assertNotIn(f"first_{slot}_marker", positive)

    def test_selected_study_components_use_current_hair_and_motion_values(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cases = (
            ("data/art/_sets/sovereign-females/female/2_Studies/hair/down/female-hair-beach-waves-preserve.json",
             ("hair_change",)),
            ("data/art/_sets/sovereign-females/female/2_Studies/motions/walking/female-motion-catwalk-confident-preserve.json",
             ("body", "pose", "defaultExpression")),
        )
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            directory = pathlib.Path(tmp)
            path = source_file(directory)
            piece_path = directory / "component.json"
            for source, fields in cases:
                card = json.loads((root / source).read_text(encoding="utf-8"))
                piece = gp.load_piece(root / card["component"])
                card["component"] = str(piece_path)
                path.write_text(json.dumps(card), encoding="utf-8")
                for version in ("first", "second"):
                    for field in fields:
                        piece[field] = f"{version}_{field}_marker"
                    piece_path.write_text(json.dumps(piece), encoding="utf-8")
                    with self.subTest(source=source, version=version), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    for field in fields:
                        self.assertIn(f"{version}_{field}_marker".lower(), positive)
                        if version == "second":
                            self.assertNotIn(f"first_{field}_marker".lower(), positive)

    def test_relaxed_prime_retains_a_pose_and_adds_subtle_weight_shift(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime-ar.json"
        with mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(card)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("a-pose", positive)
        self.assertIn("weight", positive)
        self.assertIn("face", positive)

    def test_ordered_alpha_hair_defaults_to_identity_style_or_preserves_source(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/custom/female-alpha-prime-custom.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["components"].pop("hair_policy")
        card["components"].pop("custom_hair_policy")
        identity = gp.load_identity(card["heroArt"])
        palette = identity["art"]["palette"]
        palette.pop("hairStyleComponent", None)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp, "variant")
            path.write_text(json.dumps(card), encoding="utf-8")
            for hairstyle, expected in (("distinctive swept bob", "distinctive swept bob"),
                                        ("", "keep the incoming hairstyle")):
                palette["hairStyle"] = hairstyle
                with self.subTest(hairstyle=hairstyle), \
                     mock.patch.object(gp, "load_identity", return_value=identity), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                self.assertIn(expected, write.call_args.args[1].split("negative prompt:", 1)[0])

    def test_alpha_pose_variants_select_pose_and_preserve_incoming_hair_when_unspecified(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-males/male/1_Alpha/1_Prime/male-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        _, variant = alpha_poses.variant(root, "sovereign-males", source, card, "3qg")
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["palette"].pop("hairStyleComponent", None)
        identity["art"]["palette"].pop("hairStyle", None)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp, "variant")
            path.write_text(json.dumps(variant), encoding="utf-8")
            with mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0]
        self.assertIn("three-quarter", positive)
        self.assertIn("keep the incoming hairstyle", positive)
        self.assertNotIn("override the source hairstyle", positive)
        self.assertIn("Likeness:", positive)
        self.assertNotIn("Standing A-pose:", positive)

    def test_explicit_hair_preservation_does_not_ban_identity_hairstyle_alternatives(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/drakn-sisters/draknoxa/1_Alpha/1_Prime/draknoxa-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card.setdefault("components", {})["hair_policy"] = "data/art/edits/policies/hair-preserve.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp, "variant")
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("incoming hairstyle", positive)
        self.assertNotIn("ponytail", negative)

    def test_shared_face_likeness_is_selectable_in_later_pose_templates(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/drakn-sisters/draknoxa/3_Layers/base/draknoxa-layer-base-layer.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        self.assertEqual(card["stage"], "pose")
        card.setdefault("components", {})["likeness"] = "data/art/reference/appearance/preserve-face-shape.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp, "layer")
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0]
        self.assertIn("Likeness:", positive)
        self.assertIn(gp.load_piece(root / card["components"]["likeness"])["description"], positive)

    def test_alpha_pose_scaffold_is_additive_and_rejects_prompt_name_collisions(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        original = root / "data/art/_sets/sovereign-females/female/1_Alpha/3_Footwear/barefoot/female-alpha-barefoot.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            fixture = pathlib.Path(tmp)
            source = fixture / original.relative_to(root)
            source.parent.mkdir(parents=True)
            source.write_bytes(original.read_bytes())
            source_bytes = source.read_bytes()
            with mock.patch.object(alpha_poses, "ROOT", fixture), contextlib.redirect_stdout(io.StringIO()):
                proposed = alpha_poses.plan(fixture, ("sovereign-females",))
                self.assertEqual(len(proposed), 3)
                target = proposed[0][1]
                self.assertTrue(all(planned.parent == source.parent for _, planned, _ in proposed))
                self.assertFalse(target.exists())
                alpha_poses.main(["--group", "sovereign-females", "--apply"])
                self.assertEqual(source.read_bytes(), source_bytes)
                edited = json.loads(target.read_text(encoding="utf-8"))
                edited["notes"] = "Keep the user's note."
                target.write_text(json.dumps(edited), encoding="utf-8")
                saved = target.read_bytes()
                alpha_poses.main(["--group", "sovereign-females", "--apply"])
                alpha_poses.main(["--group", "sovereign-females", "--check"])
                self.assertEqual(target.read_bytes(), saved)
                edited["poseSource"] = "female-alpha-missing"
                target.write_text(json.dumps(edited), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "poseSource: art source stem .* does not exist"):
                    alpha_poses.plan(fixture, ("sovereign-females",))
                edited = json.loads(saved)
                edited["components"]["view"] = "incorrect"
                target.write_text(json.dumps(edited), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "different view"):
                    alpha_poses.plan(fixture, ("sovereign-females",))
                # another source whose path derives the planned variant's prompt name
                target.unlink()
                conflict = source.parent.parent / target.name
                conflict.write_bytes(saved)
                self.assertEqual(source_naming.parse(conflict).prompt, source_naming.parse(target).prompt)
                with self.assertRaisesRegex(ValueError, "Prompt name already belongs"):
                    alpha_poses.plan(fixture, ("sovereign-females",))
                target.write_bytes(saved)
                with self.assertRaisesRegex(ValueError, "both name"):
                    alpha_poses.plan(fixture, ("sovereign-females",))

    def test_alpha_bare_variant_drives_view_and_keeps_family(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/2_Bare/female-alpha-bare-figure.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        target, variant = alpha_poses.variant(root, "sovereign-females", source, card, "3qg")
        self.assertEqual(target.stem, variant["artId"])
        self.assertEqual(variant["poseSource"], source.stem)
        self.assertTrue(target.name.endswith("-3qg.json"))
        self.assertNotIn("output", variant)
        self.assertTrue(source_naming.parse(target).prompt.endswith("_3QG"))
        self.assertEqual(list(variant)[:2], ["artId", "notes"])
        self.assertEqual(gp.art_layout.family(variant, "sovereign-females", root), ["bare"])
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp, "variant")
            path.write_text(json.dumps(variant), encoding="utf-8")
            with mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("grounded", positive.lower())
        self.assertIn("three-quarter", positive.lower())
        self.assertIn("face, hairstyle", positive)
        self.assertIn("Likeness:", positive)
        self.assertNotIn("changed pose", negative)
        for slot in ("background", "camera"):
            for term in gp.load_piece(root / variant["components"][slot]).get("negatives", []):
                self.assertIn(term, negative)

    def test_alpha_can_repeat_a_selected_face_anchor(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp, "variant")
            for selected in (False, True):
                if selected:
                    card["components"]["face_policy"] = card["components"]["likeness"]
                path.write_text(json.dumps(card), encoding="utf-8")
                with self.subTest(selected=selected), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                piece = gp.load_piece(root / card["components"]["likeness"])
                anchor = piece["description"]
                self.assertEqual(positive.count(anchor), 2 if selected else 1)
                for term in piece.get("negatives", []):
                    self.assertEqual(negative.count(term), 1)

    def test_alpha_pose_choices_and_crouch_do_not_force_standing_or_flat_feet(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        sources = (
            "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json",
            "data/art/_sets/sovereign-females/female/1_Alpha/3_Footwear/barefoot/female-alpha-barefoot.json",
            "data/art/_sets/sovereign-females/female/1_Alpha/2_Bare/neutral/female-alpha-bare-neutral.json",
        )
        for source_name in sources:
            source = root / source_name
            card = json.loads(source.read_text(encoding="utf-8"))
            for pose, cue in (("3qr", "relaxed three-quarter"),
                              ("3qg", "grounded three-quarter"),
                              ("crouch", "crouch")):
                with self.subTest(source=source_name, pose=pose), \
                     tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
                    _, variant = alpha_poses.variant(root, "sovereign-females", source, card, pose)
                    path = source_file(tmp, "variant")
                    path.write_text(json.dumps(variant), encoding="utf-8")
                    with mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                    self.assertIn(cue, positive.lower())
                    if pose == "crouch":
                        self.assertNotIn("bare feet planted flat", positive)
                        self.assertNotIn("feet in the picture, standing", positive)

    def test_alpha_bare_crouch_selects_reusable_view(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/2_Bare/female-alpha-bare-figure.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        target, variant = alpha_poses.variant(root, "sovereign-females", source, card, "crouch")
        self.assertTrue(target.name.endswith("-crouch.json"))
        self.assertEqual(variant["components"]["view"], alpha_poses.POSES["crouch"][2])
        self.assertNotIn("source_pose", variant["components"])
        self.assertEqual(gp.art_layout.family(variant, "sovereign-females", root), ["bare"])

    def test_alpha_bare_figure_defaults_to_source_selected_relaxed_full_length_pose(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source_root = root / "data/art/_sets"
        sources = []
        for path in source_root.rglob("*.json"):
            if "1_Alpha" not in path.parts or "2_Bare" not in path.parts:
                continue
            card = json.loads(path.read_text(encoding="utf-8"))
            if card.get("artId", "").endswith("-alpha-bare-figure") and not card.get("poseSource"):
                sources.append((path, card))

        self.assertTrue(sources)
        expected_components = {
            "view": "data/art/studio/views/body/relaxed-standing-studio.json",
            "background": "data/art/backgrounds/studio/light-grey-seamless.json",
            "lighting": "data/art/studio/lighting/neutral-frontal.json",
            "camera": "data/art/edits/policies/framing-full-length.json",
            "photo_style": "data/art/studio/photography/beauty-85mm.json",
        }
        for source, card in sources:
            with self.subTest(source=source):
                for slot, path in expected_components.items():
                    self.assertEqual(card["components"][slot], path)
                with mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(source)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assertIn("Pose:", positive)
                view = gp.load_piece(root / expected_components["view"])
                self.assertIn(view["description"], positive)
                self.assertIn("Camera: Show the complete person from head to both feet", positive)
                self.assertNotIn("Standing A-pose", positive)

    def test_alpha_bare_first_shots_select_their_a_pose_in_source_data(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source_root = root / "data/art/_sets"
        sources = []
        for path in source_root.rglob("*.json"):
            if "1_Alpha" not in path.parts or "2_Bare" not in path.parts:
                continue
            card = json.loads(path.read_text(encoding="utf-8"))
            template = pathlib.PurePosixPath(card.get("template", "")).name
            if template in ("bare-base-human.txt", "bare-neutral-human.txt") and not card.get("poseSource"):
                sources.append((path, card))

        self.assertTrue(sources)
        representative_templates = set()
        for path, card in sources:
            with self.subTest(art_id=card["artId"]):
                self.assertTrue(card["components"]["view"].endswith(
                    "/standing-a-pose-legacy-female.json"))
                template = pathlib.PurePosixPath(card["template"]).name
                if template not in representative_templates:
                    representative_templates.add(template)
                    with mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                    self.assertIn("Standing A-pose: upright, feet apart", positive)
                    self.assertIn("Show the complete person from head to both feet", positive)

    def test_alpha_edit_views_drive_pose_without_changing_no_view_baselines(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        sources = (
            ("sovereign-females", "data/art/_sets/sovereign-females/female/1_Alpha/2_Bare/female-alpha-bare-figure.json"),
            ("sovereign-males", "data/art/_sets/sovereign-males/male/1_Alpha/2_Bare/male-alpha-bare-figure.json"),
            ("angel-primes", "data/art/_sets/angel-primes/female/angelica/1_Alpha/2_Bare/preserve/angelica-alpha-bare-preserve.json"),
            ("sovereign-females", "data/art/_sets/sovereign-females/female/1_Alpha/3_Footwear/barefoot/prime/female-alpha-barefoot-prime.json"),
            ("angel-primes", "data/art/_sets/angel-primes/female/angelica/1_Alpha/4_Outfits/celestial/suit/angelica-alpha-outfit-celestial-suit.json"),
        )
        for group, source_name in sources:
            source = root / source_name
            card = json.loads(source.read_text(encoding="utf-8"))
            for pose, cue in (("a", "a-pose"),
                              ("3qr", "relaxed three-quarter"),
                              ("3qg", "grounded three-quarter"),
                              ("crouch", "crouch")):
                with self.subTest(source=source_name, pose=pose), \
                     tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
                    _, variant = alpha_poses.variant(root, group, source, card, pose)
                    path = source_file(tmp, "variant")
                    path.write_text(json.dumps(variant), encoding="utf-8")
                    with mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                    positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                    self.assertIn(cue, positive.lower())
                    self.assertIn("Background:", positive)
                    self.assertIn("Lighting:", positive)
                    self.assertIn("Camera:", positive)
                    self.assertIn("Show the complete person from head to both feet", positive)
                    for tag in ("Pose:", "Background:", "Lighting:", "Camera:", "Likeness:"):
                        self.assertIn(tag, positive)
                    self.assertNotIn("changed pose", negative)
                    view_negative = set(gp.load_piece(root / variant["components"]["view"]).get("negatives", []))
                    camera_negative = set(gp.load_piece(root / variant["components"]["camera"]).get("negatives", []))
                    for term in view_negative & camera_negative:
                        self.assertEqual(negative.count(term), 1)
                    self.assertNotIn("head and pose:", positive)
                    self.assertNotIn("makeup, the pose", positive)
                    self.assertNotIn("same setting and pose", positive)
                    self.assertNotIn("Preserve the incoming setting and lighting", positive)
                    if "3_Footwear" not in source.parts:
                        self.assertIn("height and facial identity:", positive)
                    if pose == "crouch":
                        self.assertNotIn("bare feet planted flat", positive)
            with self.subTest(source=source_name, pose="original"), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(source)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            if source.name.endswith("-alpha-bare-figure.json") and "preserve" not in source.parts:
                 self.assertIn("Pose:", positive)
                 self.assertIn(gp.load_piece(root / card["components"]["view"])["description"], positive)
                 self.assertIn("Camera: Show the complete person from head to both feet", positive)
            else:
                 self.assertNotIn("Pose: Show", positive)
                 self.assertIn("pose", positive.lower())

    def test_alpha_routing_strips_only_the_final_pose_suffix(self):
        card = {"stage": "alpha", "artId": "female-alpha-bare-base-a-3qg",
                "poseSource": "source"}
        self.assertEqual(gp.art_layout.family(card, "sovereign-females"), ["bare"])

    def test_angel_scaffold_clones_celestial_cards_from_organized_folders(self):
        writer = mock.Mock()
        angel = generic_scaffold.library.Angel.older(
            "angelica", "Angelica", "data/art/heroes/angel-primes/female/angelica.json",
            "female", "female", writer, None)
        writer.made = 0
        with mock.patch.object(angel, "weapon", return_value=""):
            angel.alpha_experiments()
        cards = [call.args[2] for call in writer.write.call_args_list]
        self.assertEqual(len(cards), 4)
        self.assertEqual(
            {tuple(gp.art_layout.family(card, "angel-primes")) for card in cards},
            {("outfits", "celestial", "core"), ("outfits", "celestial", "plate"),
             ("outfits", "celestial", "platefitted"), ("outfits", "celestial", "suit")})
        fitted = next(card for card in cards if card["artId"].endswith("plate-fitted"))
        self.assertEqual(gp.art_layout.card_dirs(fitted, "angel-primes"),
                         ["1_Alpha", "4_Outfits", "celestial", "platefitted"])
        self.assertTrue(all("output" not in card for card in cards))

    def test_alpha_scaffold_reuses_an_equivalent_existing_crouch(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/1_Alpha/4_Outfits/sets/silk")
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            fixture = pathlib.Path(tmp)
            for name in ("female-alpha-outfit-silk.json", "female-alpha-outfit-silk-crouch.json"):
                source = root / folder / name
                target = fixture / folder / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
            existing = fixture / folder / "female-alpha-outfit-silk-crouch.json"
            original = existing.read_bytes()
            with mock.patch.object(alpha_poses, "ROOT", fixture), \
                 mock.patch.object(alpha_poses.art_layout, "card_dirs", return_value=["1_Alpha", "4_Outfits", "sets", "silk"]), \
                 contextlib.redirect_stdout(io.StringIO()):
                alpha_poses.main(["--group", "sovereign-females", "--apply"])
                alpha_poses.main(["--group", "sovereign-females", "--check"])
            self.assertEqual(existing.read_bytes(), original)
            self.assertFalse(existing.with_name("female-alpha-outfit-silk-crouch-crouch.json").exists())

    def assert_only_duplicate_negatives_removed(self, current, previous):
        current_positive, current_negative = current.split("negative prompt:", 1)
        previous_positive, previous_negative = previous.split("negative prompt:", 1)
        self.assertEqual(current_positive, previous_positive)

        def terms(text):
            return [term.strip().lower().rstrip(".") for term in text.replace("\n", " ").split(",") if term.strip()]

        self.assertEqual(terms(current_negative), list(dict.fromkeys(terms(previous_negative))))

    def test_background_enhance_continues_existing_clothing_when_extending(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-enhance.json"
        with mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(card)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("Continue the existing outfit into every newly revealed area", positive)
        self.assertIn("do not add, remove or substitute garments", positive)
        self.assertIn("changed clothing", negative)

    def test_named_enhance_basic_uses_identity_detail_without_full_figure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / "data/art/_sets/angel-primes/female/angelica/0_Edit/enhance/angelica-edit-enhance-basic.json"
        card = json.loads(path.read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
        identity["art"]["physique"]["bust"] = "IDENTITY_DETAIL_MARKER"
        identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
        with mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("identity_detail_marker", positive)
        self.assertIn("identity_hair_marker", positive)
        self.assertNotIn("identity_frame_marker", positive)
        for token in ("VIEW", "BACKGROUND", "EDIT_TASK", "RESULT", "WEARING", "LIKENESS"):
            self.assertIn(selected[token].rstrip(".").lower(), positive)
        self.assertNotIn("{{", positive)

    def test_named_pose_variant_renders_identity_and_selected_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / "data/art/_sets/angel-primes/female/angelica/0_Edit/pose/angelica-edit-pose-grounded-three-quarter.json"
        card = json.loads(path.read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
        with mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("identity_frame_marker", positive)
        for token in ("VIEW", "BACKGROUND", "EDIT_TASK", "WEARING", "LIKENESS"):
            self.assertIn(selected[token].rstrip(".").lower(), positive)
        self.assertNotIn("{{", positive)

    def test_generic_pose_variants_render_selected_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/pose")
        for variant in ("grounded-three-quarter", "relaxed-three-quarter"):
            path = folder / f"female-edit-pose-{variant}.json"
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
            for token in ("VIEW", "BACKGROUND", "EDIT_TASK", "WEARING", "LIKENESS", "BODY"):
                self.assertIn(selected[token].rstrip(".").lower(), positive)
            self.assertNotIn("{{", positive)

    def test_named_background_preserves_clothing_but_removes_accessories(self):
        path = pathlib.Path("data/art/_sets/angel-primes/female/angelica/0_Edit/background/angelica-edit-background-basic.json")
        card = json.loads(path.read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        tokens = gp.tokens_for(identity, card["keyDetails"])
        with mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        for token in ("HAIR", "EYE", "SKIN"):
            self.assertIn(tokens[token], positive)
        self.assertIn(gp.decap(identity["art"]["physique"]["bust"]), positive)
        self.assertNotIn(tokens["FIGURE_FRAME"], positive)
        self.assertIn("free of purses, accessories and jewelry", positive)
        self.assertIn("changed clothing", negative)

    def test_adaptive_character_background_basic_uses_selected_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/angel-primes/female/azaline/0_Edit/background/azaline-edit-background-basic.json")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
        identity["art"]["physique"]["bust"] = "IDENTITY_DETAIL_MARKER"
        identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
        with mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertNotIn("identity_frame_marker", positive)
        self.assertIn("identity_detail_marker", positive)
        self.assertIn("identity_hair_marker", positive)
        for token in ("BACKGROUND", "EDIT_TASK", "RESULT", "WEARING", "LIKENESS"):
            self.assertIn(selected[token].rstrip(".").lower(), positive)
        self.assertNotIn("{{", positive)

    def test_adaptive_angel_background_basic_batch_uses_selected_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes/female")
        for slug in ("azaline", "camaris", "gavrielle", "haniya", "nyxene",
                     "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
            path = base / slug / "0_Edit/background" / f"{slug}-edit-background-basic.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
            identity["art"]["physique"]["bust"] = "IDENTITY_DETAIL_MARKER"
            identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
            with self.subTest(hero=slug), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
            self.assertNotIn("identity_frame_marker", positive)
            self.assertIn("identity_detail_marker", positive)
            self.assertIn("identity_hair_marker", positive)
            self.assertNotIn("{{", positive)

    def test_character_grounded_pose_uses_each_angel_identity_and_selected_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes/female")
        for slug in ("angelica", "azaline", "camaris", "gavrielle", "haniya",
                     "nyxene", "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
            path = base / slug / "0_Edit/pose" / f"{slug}-edit-pose-grounded-three-quarter.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            self.assertEqual(pathlib.Path(card["heroArt"]).stem, slug)
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
            with self.subTest(hero=slug), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
            self.assertIn("identity_frame_marker", positive)
            for token in ("VIEW", "BACKGROUND", "WEARING", "LIKENESS"):
                self.assertIn(selected[token].rstrip(".").lower(), positive)
            self.assertNotIn("{{", positive)

    def test_adaptive_angel_enhance_basic_uses_selected_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes/female")
        for slug in ("azaline", "camaris", "gavrielle", "haniya", "nyxene",
                     "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
            path = base / slug / "0_Edit/enhance" / f"{slug}-edit-enhance-basic.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
            identity["art"]["physique"]["bust"] = "IDENTITY_DETAIL_MARKER"
            identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
            with self.subTest(hero=slug), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
            self.assertNotIn("identity_frame_marker", positive)
            self.assertIn("identity_detail_marker", positive)
            self.assertIn("identity_hair_marker", positive)
            self.assertNotIn("{{", positive)

    def test_character_preservation_edits_render_their_selected_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes")
        for folder, suffix in (("background", "edit-background"),
                               ("background", "edit-background-bust"),
                               ("pose", "edit-pose-relaxed-three-quarter")):
            generic = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit") / folder / f"female-{suffix}.json"
            heroes = ("angelica", "azaline", "camaris", "gavrielle", "haniya",
                      "nyxene", "ravaelle", "remiah", "sammara", "sandalyn", "seraphine")
            for slug in ("generic", *heroes):
                path = generic if slug == "generic" else base / "female" / slug / "0_Edit" / folder / f"{slug}-{suffix}.json"
                if slug != "generic":
                    card = json.loads((root / path).read_text(encoding="utf-8"))
                    self.assertEqual(pathlib.Path(card["heroArt"]).stem, slug)
                with mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                with self.subTest(family=suffix, hero=slug):
                    for token in ("VIEW", "BACKGROUND", "LIGHTING", "LIKENESS"):
                        self.assertIn(selected[token].rstrip(".").lower(), positive)
                    self.assertNotIn("{{", positive)

    def test_character_cleanup_uses_selected_detail_and_family_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes")
        for suffix in ("edit-cleanup-basic", "edit-cleanup-enhance"):
            for slug in ("angelica", "azaline", "camaris", "gavrielle", "haniya",
                         "nyxene", "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
                path = base / "female" / slug / "0_Edit/cleanup" / f"{slug}-{suffix}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                self.assertEqual(pathlib.Path(card["heroArt"]).stem, slug)
                identity = gp.load_identity(card["heroArt"])
                frame = gp.tokens_for(identity, [])["FIGURE_FRAME"]
                with self.subTest(family=suffix, hero=slug), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assert_sections_include_selected_tokens(positive, selected, (("Background", "BACKGROUND"),))
                if suffix.endswith("enhance"):
                    self.assert_sections_include_selected_tokens(positive, selected, (("Body", "BODY"),))
                else:
                    self.assertNotIn(frame, positive)
                self.assertNotIn("{{", positive)

    def test_character_background_renders_selected_frame_and_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes")
        for variant in ("enhance", "plus"):
            suffix = f"edit-background-{variant}"
            for slug in ("angelica", "azaline", "camaris", "gavrielle", "haniya",
                         "nyxene", "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
                path = base / "female" / slug / "0_Edit/background" / f"{slug}-{suffix}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                self.assertEqual(pathlib.Path(card["heroArt"]).stem, slug)
                frame = gp.tokens_for(gp.load_identity(card["heroArt"]), [])["FIGURE_FRAME"]
                with self.subTest(variant=variant, hero=slug), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assert_sections_include_selected_tokens(positive, selected, (
                    ("Body", "BODY"), ("Background", "BACKGROUND"),
                ))
                if card["components"].get("body") == "{{FIGURE_FRAME}}":
                    self.assertIn(frame, positive)
                self.assertNotIn("{{", positive)

    def test_character_deluxe_and_full_use_identity_frame(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes")
        for folder, suffix in (("deluxe", "edit-deluxe-reclining"),
                               ("deluxe", "edit-deluxe-resting"),
                               ("deluxe", "edit-deluxe-seated"),
                               ("deluxe", "edit-deluxe-side-resting"),
                               ("full", "edit-full")):
            for slug in ("angelica", "azaline", "camaris", "gavrielle", "haniya",
                         "nyxene", "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
                path = base / "female" / slug / "0_Edit" / folder / f"{slug}-{suffix}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                self.assertEqual(pathlib.Path(card["heroArt"]).stem, slug)
                frame = gp.tokens_for(gp.load_identity(card["heroArt"]), [])["FIGURE_FRAME"]
                with self.subTest(family=suffix, hero=slug), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assert_sections_include_selected_tokens(positive, selected, (("Body", "BODY"),))
                if card["components"].get("body") == "{{FIGURE_FRAME}}":
                    self.assertIn(frame, positive)
                self.assertNotIn("{{", positive)
                if selected.get("WEARING"):
                    self.assert_sections_include_selected_tokens(positive, selected, (("Wearing", "WEARING"),))

    def test_character_enhance_variants_follow_appearance_and_expression_policy(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes/female")
        for variant in ("plus", "pose"):
            for slug in ("angelica", "azaline", "camaris", "gavrielle", "haniya",
                         "nyxene", "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
                path = base / slug / "0_Edit/enhance" / f"{slug}-edit-enhance-{variant}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                identity = gp.load_identity(card["heroArt"])
                tokens = gp.tokens_for(identity, card.get("keyDetails", []))
                with self.subTest(variant=variant, hero=slug), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assert_sections_include_selected_tokens(positive, selected, (
                    ("Body", "BODY"), ("Wearing", "WEARING"), ("Likeness", "LIKENESS"),
                ))
                if variant == "pose":
                    self.assert_sections_include_selected_tokens(positive, selected, (
                        ("Pose", "VIEW"), ("Expression", "EXPRESSION"),
                    ))
                else:
                    self.assertEqual(selected["BODY"], tokens["FIGURE"])
                self.assertNotIn("{{", positive)

    def test_sister_edit_pilots_resolve_identity_and_preservation_independently(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/drakn-sisters/drakness/0_Edit")
        for folder, filename in (("background", "drakness-edit-background-basic.json"),
                                 ("pose", "drakness-edit-pose-grounded-three-quarter.json")):
            path = base / folder / filename
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            tokens = gp.tokens_for(identity, card.get("keyDetails", []))
            with self.subTest(family=folder), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            self.assertNotIn("{{", positive)
            if folder == "background":
                for token in ("HAIR", "EYE", "SKIN"):
                    self.assertIn(tokens[token], positive)
                self.assertIn(gp.decap(identity["art"]["physique"]["bust"]), positive)
                self.assertNotIn(tokens["FIGURE_FRAME"], positive)
            else:
                self.assertEqual(selected["BODY"], tokens["FIGURE"])
                self.assert_sections_include_selected_tokens(positive, selected, (("Body", "BODY"),))

    def test_male_edit_pilots_distinguish_source_and_identity_chest(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for slug in ("angelo", "auriel", "baracel", "elarion", "judiel",
                     "luzariel", "metrael", "urael", "verael", "vexiel", "zadriel"):
            base = pathlib.Path("data/art/_sets/angel-primes/male") / slug / "0_Edit"
            for folder, suffix in (("background", "background"),
                                   ("enhance", "enhance-basic")):
                path = base / folder / f"{slug}-edit-{suffix}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                identity = gp.load_identity(card["heroArt"])
                identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
                identity["art"]["physique"]["chest"] = "IDENTITY_CHEST_MARKER"
                identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR_MARKER"
                with self.subTest(hero=slug, family=folder), \
                     mock.patch.object(gp, "load_identity", return_value=identity), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                self.assertNotIn("bust:", positive)
                self.assertNotIn("{{", positive)
                self.assertNotIn("identity_frame_marker", positive)
                if folder == "background":
                    self.assertNotIn("identity_chest_marker", positive)
                    self.assertNotIn("identity_hair_marker", positive)
                else:
                    self.assertIn("identity_chest_marker", positive)
                    self.assertIn("identity_hair_marker", positive)

    def test_male_pose_variants_render_selected_identity_and_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for slug in ("angelo", "auriel", "baracel", "elarion", "judiel",
                     "luzariel", "metrael", "urael", "verael", "vexiel", "zadriel"):
            base = pathlib.Path("data/art/_sets/angel-primes/male") / slug / "0_Edit/pose"
            for variant in ("grounded", "relaxed"):
                path = base / f"{slug}-edit-pose-{variant}-three-quarter.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                identity = gp.load_identity(card["heroArt"])
                identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
                with self.subTest(hero=slug, variant=variant), \
                     mock.patch.object(gp, "load_identity", return_value=identity), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                self.assertIn("identity_frame_marker", positive)
                for token in ("VIEW", "BACKGROUND", "WEARING", "LIKENESS"):
                    self.assertIn(selected[token].rstrip(".").lower(), positive)
                self.assertNotIn("bust:", positive)
                self.assertNotIn("{{", positive)

    def test_male_character_edit_variants_resolve_their_frame(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        variants = (("background", "background-basic"), ("background", "background-enhance"),
                    ("cleanup", "cleanup-basic"),
                    ("cleanup", "cleanup-enhance"), ("enhance", "enhance-pose"),
                    ("full", "full"))
        for slug in ("angelo", "auriel", "baracel", "elarion", "judiel",
                     "luzariel", "metrael", "urael", "verael", "vexiel", "zadriel"):
            base = pathlib.Path("data/art/_sets/angel-primes/male") / slug / "0_Edit"
            for family, suffix in variants:
                path = base / family / f"{slug}-edit-{suffix}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                identity = gp.load_identity(card["heroArt"])
                identity["art"]["physique"]["build"] = "IDENTITY_FRAME_MARKER"
                identity["art"]["physique"]["chest"] = "IDENTITY_CHEST_MARKER"
                with self.subTest(hero=slug, variant=suffix), \
                     mock.patch.object(gp, "load_identity", return_value=identity), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                if suffix.endswith("-basic"):
                    self.assertIn("identity_chest_marker", positive)
                    self.assertNotIn("identity_frame_marker", positive)
                elif family == "full":
                    self.assertNotIn("identity_frame_marker", positive)
                    self.assertNotIn("identity_chest_marker", positive)
                else:
                    self.assertIn("identity_frame_marker", positive)
                self.assertNotIn("bust:", positive)
                self.assertNotIn("{{", positive)

    def test_male_deluxe_and_outfit_variants_keep_explicit_selections(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        variants = (("background", "background-plus"), ("enhance", "enhance-plus"),
                    ("deluxe", "deluxe-reclining"), ("deluxe", "deluxe-resting"),
                    ("deluxe", "deluxe-seated"), ("deluxe", "deluxe-side-resting"),
                    ("background", "background-frame"))
        for slug in ("angelo", "auriel", "baracel", "elarion", "judiel",
                     "luzariel", "metrael", "urael", "verael", "vexiel", "zadriel"):
            base = pathlib.Path("data/art/_sets/angel-primes/male") / slug / "0_Edit"
            for family, suffix in variants:
                path = base / family / f"{slug}-edit-{suffix}.json"
                card = json.loads((root / path).read_text(encoding="utf-8"))
                with self.subTest(hero=slug, variant=suffix), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assert_sections_include_selected_tokens(positive, selected, (("Body", "BODY"),))
                self.assertNotIn("Bust:", positive)
                self.assertNotIn("{{", positive)
                if suffix.endswith("plus"):
                    outfit = gp.load_piece(root / card["components"]["wearing"])
                    self.assertIn("male", outfit["tags"])
                    self.assert_sections_include_selected_tokens(positive, selected, (("Wearing", "WEARING"),))
                if family == "deluxe":
                    self.assert_sections_include_selected_tokens(positive, selected, (("Wearing", "WEARING"),))
                    self.assertNotIn("Footwear:", positive)

    def test_card_denoise_overrides_only_the_template_default(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies")
        for path, default in (
            (base / "body/female-view-back.json", "~0.8-0.9"),
            (base / "hair/down/female-hair-beach-waves.json", "~0.7-0.8"),
            (pathlib.Path("data/art/_sets/sovereign-females/female/5_Scenes/glamour/female-scene-glamour.json"), "~0.8-0.9"),
            (pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/motions/dynamic/female-motion-twirl-spin.json"), "~0.85-0.95"),
        ):
            card = json.loads((root / path).read_text(encoding="utf-8"))
            self.assertNotIn("denoise", card, "a card without its own value takes the template's")
            original_load = gp.load_json
            with self.subTest(path=path):
                rendered = []
                for value in (None, "~0.95-1.0"):
                    modified = dict(card) if value is None else dict(card, denoise=value)

                    def load(source):
                        return modified if source == root / path else original_load(source)

                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(gp, "load_json", side_effect=load), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                    rendered.append(write.call_args.args[1])
                self.assertIn(f"Denoise {default}.", rendered[0])
                self.assertEqual(rendered[0].replace(f"Denoise {default}.", "Denoise ~0.95-1.0."), rendered[1])

    def test_studies_variants_preserve_source_prompt_except_denoise(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies")
        variants = sorted((root / base).rglob("*-denoise.json"))
        self.assertEqual(len(variants), 12)
        for absolute in variants:
            path = absolute.relative_to(root)
            source = path.with_name(path.name.replace("-denoise.json", ".json"))
            card = json.loads(absolute.read_text(encoding="utf-8"))
            rendered = []
            with self.subTest(path=path), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                for candidate in (source, path):
                    gp.generate(candidate)
                    rendered.append(write.call_args.args[1])
            legacy = {"pose": "~0.8-0.9", "motion": "~0.85-0.95"}.get(card["stage"], "~0.7-0.8")
            self.assertEqual(rendered[0].replace(f"Denoise {legacy}.",
                                                f"Denoise {card['denoise']}."), rendered[1])

    def test_card_denoise_rejects_invalid_or_ineffective_values(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/body/female-view-back.json")
        original = json.loads((root / path).read_text(encoding="utf-8"))
        original_load = gp.load_json
        for change, message in (({"denoise": "not-a-range"}, "denoise must be a range"),
                                ({"denoise": "~0.8-0.4"}, "denoise must be a range"),
                                ({"denoise": "~0.8-1.2"}, "denoise must be a range"),
                                ({"denoise_hint": "{{DENOISE}}"}, "denoise_hint is retired"),
                                ({"denoise": "~0.5-0.7", "template": "data/art/_templates/heroes/1_Alpha/firered-prime-face-lock.txt"},
                                 "denoise has no effect")):
            card = dict(original, **change)

            def load(source):
                return card if source == root / path else original_load(source)

            with self.subTest(change=change), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "load_json", side_effect=load), \
                 self.assertRaisesRegex(SystemExit, message):
                gp.generate(path)

    def test_later_phase_denoise_variants_only_change_the_header(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/sovereign-females/female")
        for folder, source, variant in (
            ("4_Wardrobe/armor/wardrobe", "female-armor-half-plate-routing", "female-armor-half-plate-denoise"),
            ("4_Wardrobe/clothing/gowns", "female-clothing-long-evening-gown-routing", "female-clothing-long-evening-gown-denoise"),
            ("5_Scenes/glamour", "female-routing-scene-glamour", "female-denoise-scene-glamour"),
            ("5_Scenes/signature", "female-routing-scene-signature", "female-denoise-scene-signature"),
            ("2_Studies/motions/dynamic", "female-motion-twirl-spin-routing", "female-motion-twirl-spin-denoise"),
            ("2_Studies/motions/standing", "female-motion-hand-on-hip-power-routing", "female-motion-hand-on-hip-power-denoise"),
            ("2_Studies/motions/walking", "female-motion-catwalk-confident-routing", "female-motion-catwalk-confident-denoise"),
        ):
            source_path = base / folder / f"{source}.json"
            variant_path = base / folder / f"{variant}.json"
            card = json.loads((root / variant_path).read_text(encoding="utf-8"))
            rendered = []
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                for path in (source_path, variant_path):
                    gp.generate(path)
                    rendered.append(write.call_args.args[1])
            legacy = "~0.85-0.95" if card["stage"] == "motion" else "~0.8-0.9"
            self.assertEqual(rendered[0].replace(f"Denoise {legacy}.",
                                                f"Denoise {card['denoise']}."), rendered[1])

    def test_directional_studies_preserve_identity_without_forcing_front_gaze(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/body")
        for variant in ("back", "profile-left"):
            path = folder / f"female-view-{variant}-visibility.json"
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive, negative = prompt.split("negative prompt:", 1)
            self.assertIn(selected["VIEW"].rstrip("."), positive)
            self.assertIn("Keep the exact outfit from the incoming image", positive)
            self.assertIn("strict fidelity to the incoming image", positive)
            self.assertNotIn("Eyes:", positive)
            self.assertNotIn("Expression:", positive)
            self.assertNotIn("eyes warm and engaged with the camera", positive)
            self.assertNotIn("{{", prompt)
            self.assertIn("changed outfit", negative)

    def test_hair_preservation_variants_do_not_require_an_a_pose(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/hair")
        for variant in ("down/female-hair-beach-waves", "updo/female-hair-high-bun"):
            path = folder / f"{variant}-preserve.json"
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            prompt = write.call_args.args[1]
            self.assertIn("Incoming image: a selected reference image", prompt)
            self.assertNotIn("A-pose", prompt)
            self.assertIn("Preserve the incoming pose and framing.", prompt)
            self.assertIn("Preserve the incoming setting and lighting.", prompt)
            self.assertNotIn("{{", prompt)

    def test_named_prime_variant_selects_character_identity_and_sections(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/angel-primes/female/angelica/1_Alpha/1_Prime/ordered/angelica-alpha-prime-ordered.json")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        tokens = gp.tokens_for(gp.load_identity(card["heroArt"]), ["hair", "eyes", "skin"])
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0]
        labels = ("Pose:", "Background:", "Lighting:", "Camera:", "Edit the incoming image:",
                  "Result:", "Hair:", "Bust:", "Eyes:", "Skin:", "Body:", "Likeness:", "Wearing:")
        for label in labels:
            self.assertIn(label, positive)
        for token in ("HAIR", "EYE", "SKIN", "FIGURE_FRAME"):
            self.assertIn(tokens[token], positive)
        self.assert_sections_include_selected_tokens(positive, selected, (
            ("Wearing", "WEARING"), ("Gaze", "GAZE"),
            ("Camera", "CAMERA"), ("Eyes", "EYE_DETAIL"),
        ))
        self.assertNotIn("{{", positive)

    def test_adaptive_prime_variant_uses_frame_without_forcing_palette(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes/female")
        for slug in ("azaline", "camaris", "gavrielle", "haniya", "nyxene",
                     "ravaelle", "remiah", "sammara", "sandalyn", "seraphine"):
            path = base / slug / "1_Alpha/1_Prime/ordered" / f"{slug}-alpha-prime-ordered.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            tokens = gp.tokens_for(identity, ["hair", "eyes", "skin"])
            with self.subTest(hero=slug), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive = prompt.split("negative prompt:", 1)[0]
            self.assertIn(tokens["FIGURE_FRAME"], positive)
            self.assertIn("Keep the incoming hair color unchanged", positive)
            self.assertIn("incoming skin tone", positive)
            self.assertIn("eye color", positive)
            self.assert_sections_include_selected_tokens(positive, selected, (
                ("Hair", "HAIR_POLICY"), ("Camera", "CAMERA"), ("Eyes", "EYE_DETAIL"),
            ))
            self.assertNotIn("Keep the incoming hairstyle", positive)
            for token in ("HAIR", "EYE", "SKIN"):
                self.assertNotIn(tokens[token], positive)
            negative = prompt.split("negative prompt:", 1)[1]
            self.assertIn("changed eye color", negative)
            self.assertIn("changed skin tone", negative)
            for key in ("eyeColorNegatives", "skinColorNegatives"):
                for excluded in identity["art"]["palette"].get(key, []):
                    self.assertNotIn(excluded.lower(), negative.lower())
            self.assertNotIn("{{", prompt)

    def test_sister_ordered_prime_selects_identity_appearance_and_frame(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/drakn-sisters")
        for slug in ("draknara", "draknava", "drakness", "drakneta", "draknira",
                     "draknisa", "drakniss", "drakniya", "draknora", "draknoxa"):
            path = base / slug / "1_Alpha/1_Prime/ordered" / f"{slug}-alpha-prime-ordered.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            tokens = gp.tokens_for(gp.load_identity(card["heroArt"]), ["hair", "eyes", "skin"])
            with self.subTest(hero=slug), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            for token in ("HAIR", "EYE", "SKIN", "FIGURE_FRAME"):
                self.assertIn(tokens[token], positive)
            self.assert_sections_include_selected_tokens(positive, selected, (
                ("Wearing", "WEARING"), ("Gaze", "GAZE"),
                ("Camera", "CAMERA"), ("Eyes", "EYE_DETAIL"),
            ))
            self.assertNotIn("{{", positive)

    def test_male_ordered_prime_selects_identity_frame_and_source_policy(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/angel-primes/male")
        for slug in ("angelo", "auriel", "baracel", "elarion", "judiel",
                     "luzariel", "metrael", "urael", "verael", "vexiel", "zadriel"):
            path = base / slug / "1_Alpha/1_Prime/ordered" / f"{slug}-alpha-prime-ordered.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            tokens = gp.tokens_for(identity, ["hair", "eyes", "skin"])
            with self.subTest(hero=slug), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive, negative = prompt.split("negative prompt:", 1)
            self.assertIn(tokens["FIGURE_FRAME"], positive)
            self.assertIn(tokens["HAIRSTYLE"], positive)
            self.assert_sections_include_selected_tokens(positive, selected, (
                ("Camera", "CAMERA"), ("Eyes", "EYE_DETAIL"),
            ))
            self.assertNotIn("Bust:", positive)
            self.assertNotIn("{{", prompt)
            self.assertNotIn("feet Replace", positive)
            self.assertNotIn("unchanged.;", positive)
            if slug == "angelo":
                for token in ("HAIR", "EYE", "SKIN"):
                    self.assertIn(tokens[token], positive)
                self.assertIn("pastel colour-blocked side panels", positive)
            else:
                self.assertIn("Keep the incoming hair color unchanged", positive)
                self.assertIn("changed eye color", negative)
                self.assertIn("changed skin tone", negative)
                for token in ("HAIR", "EYE", "SKIN"):
                    self.assertNotIn(tokens[token], positive)
                for key in ("eyeColorNegatives", "skinColorNegatives"):
                    for excluded in identity["art"]["palette"].get(key, []):
                        self.assertNotIn(excluded.lower(), negative.lower())

    def test_later_phase_routing_variants_preserve_original_prompts(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/sovereign-females/female")
        paths = []
        for phase in ("3_Layers", "4_Wardrobe", "5_Scenes", "2_Studies/motions"):
            paths.extend((root / base / phase).rglob("*.json"))
        cards = {p.stem: p.relative_to(root) for p in paths}
        variants = [p for stem, p in cards.items() if "-routing" in stem]
        self.assertEqual(len(variants), 9)
        for path in variants:
            source = cards[path.stem.replace("-routing", "")]
            with self.subTest(path=path), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(source)
                expected = write.call_args.args[1]
                gp.generate(path)
                self.assertEqual(expected, write.call_args.args[1])

    def test_sister_edit_suites_use_character_identity_only_when_selected(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        identities = sorted((root / "data/art/heroes/drakn-sisters").glob("*-thorne.json"))
        self.assertEqual(len(identities), 10)
        required = (
            "background", "background-basic", "background-bust", "background-enhance", "background-plus",
            "cleanup-basic", "cleanup-enhance", "deluxe-reclining", "deluxe-resting",
            "deluxe-seated", "deluxe-side-resting", "enhance-basic", "enhance-plus", "enhance-pose",
            "full", "pose-grounded-three-quarter", "pose-relaxed-three-quarter",
        )
        for identity_path in identities:
            slug = identity_path.stem.removesuffix("-thorne")
            hero_art = f"data/art/heroes/drakn-sisters/{slug}-thorne.json"
            cards = sorted((root / f"data/art/_sets/drakn-sisters/{slug}/0_Edit").glob("*/*.json"))
            self.assertTrue({f"{slug}-edit-{name}.json" for name in required}
                            .issubset({path.name for path in cards}), slug)
            tokens = gp.tokens_for(gp.load_identity(hero_art), ["hair", "eyes", "skin"])
            for path in cards:
                card = json.loads(path.read_text(encoding="utf-8"))
                components = card["components"]
                with self.subTest(hero=slug, card=path.name), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path.relative_to(root))
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assertNotIn("{{", positive)
                self.assertEqual(card["heroArt"], hero_art)
                if components.get("body") == "{{FIGURE_FRAME}}":
                    self.assertIn(tokens["FIGURE_FRAME"], positive)
                if card.get("keyDetails") == ["hair", "eyes", "skin"]:
                    for token in ("HAIR", "EYE", "SKIN"):
                        self.assertIn(tokens[token], positive)
                if components.get("body") == "data/art/edits/policies/body-preserve.json":
                    self.assertIn("Preserve visible body proportions", positive)
                    self.assertNotIn(tokens["FIGURE_FRAME"], positive)
                if card["artId"].endswith("-edit-enhance-pose"):
                    self.assertIn("Both eyes matched and symmetrical", positive)

    def test_enhance_basic_renders_selected_source_adaptation(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = (
            pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/enhance/female-edit-enhance-basic.json"),
            pathlib.Path("data/art/_sets/angel-primes/female/angelica/0_Edit/enhance/angelica-edit-enhance-basic.json"),
        )
        for path in cards:
            with self.subTest(card=path), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
            for token in ("VIEW", "BACKGROUND", "EDIT_TASK", "RESULT", "WEARING"):
                self.assertIn(selected[token].rstrip(".").lower(), positive)
            self.assertNotIn("{{", positive)

    def test_generic_backgrounds_preserve_clothing_while_clearing_accessories(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/background")
        for variant in ("", "-basic", "-bust"):
            path = folder / f"female-edit-background{variant}.json"
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assertIn("free of purses, accessories and jewelry", positive)
            self.assertIn("changed clothing", negative)

    def test_reference_prompts_keep_positive_anchors_without_duplicate_negatives(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit"
        cards = sorted((folder / "pose").glob("*.json")) + sorted((folder / "deluxe").glob("*.json"))
        for card in cards:
            with self.subTest(card=card.name), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(card, tokens_only=True)
                gp.generate(card)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                self.assertEqual(positive.lower().count(selected["LIKENESS"].rstrip(".").lower()), 1)
                terms = [term.strip().lower().strip(".") for term in negative.replace("\n", " ").split(",") if term.strip()]
                self.assertEqual(len(terms), len(set(terms)))
                for term in selected["LIKENESS_NEG"].split(","):
                    if term.strip():
                        self.assertIn(term.strip().lower().strip("."), terms)

    def test_alpha_reference_prompts_do_not_repeat_component_negatives(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/1_Alpha"
        cards = [path for path in folder.rglob("*.json")
                 if json.loads(path.read_text(encoding="utf-8"))["template"].endswith("/alpha-reference-human.txt")]
        self.assertIn(folder / "1_Prime/female-alpha-prime.json", cards)
        self.assertIn(folder / "2_Bare/covered-figure/female-alpha-bare-covered-figure.json", cards)
        for card in cards:
            with self.subTest(card=card.name), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(card)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                terms = [term.strip().lower().strip(".") for term in negative.replace("\n", " ").split(",") if term.strip()]
                self.assertEqual(len(terms), len(set(terms)))
                self.assertIn("Likeness:", positive)

    def test_source_inspired_outfits_render_selected_appearance_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/1_Alpha/4_Outfits"
        cards = []
        for path in folder.rglob("*.json"):
            card = json.loads(path.read_text(encoding="utf-8"))
            if not card.get("poseSource") and {"makeup", "hair_policy", "gaze"} <= card.get("components", {}).keys():
                cards.append(path)
        self.assertTrue(cards)
        for card in cards:
            with self.subTest(card=card.name), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(card, tokens_only=True)
                gp.generate(card)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0]
                self.assert_sections_include_selected_tokens(positive, selected, (
                    ("Makeup", "MAKEUP"), ("Hair", "HAIR_POLICY"), ("Gaze", "GAZE"),
                ))

    def test_source_preserving_outfits_do_not_replace_expression(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for name in ("female-alpha-outfit-grounded.json", "female-alpha-outfit-relaxed.json"):
            with self.subTest(card=name), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(root / female_alpha_card(name))
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                self.assertIn("Expression: preserve the incoming facial expression.", positive)
                self.assertNotIn("Gaze:", positive)
                self.assertNotIn("replace the source photo's expression", positive)
                self.assertNotIn("wide smile", negative)

    def test_edit_can_select_background_and_lighting_independently(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for slot in ("background", "lighting"):
                piece = pathlib.Path(tmp) / f"{slot}.json"
                piece.write_text(json.dumps({
                    "id": f"test-{slot}", "kind": "test", "name": f"Test {slot}",
                    "compatibleStages": ["edit"], "description": f"selected_{slot}",
                    "negatives": [f"rejected_{slot}"],
                }), encoding="utf-8")
                card["components"][slot] = str(piece)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        for slot in ("background", "lighting"):
            self.assertIn(f"{slot}: selected_{slot}", positive.lower())
            self.assertIn(f"rejected_{slot}", negative)

    def test_prime_can_resolve_shared_photography_and_reference_components(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/4_Outfits/source/relaxed/female-alpha-outfit-relaxed.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            template = pathlib.Path(tmp) / "template.txt"
            template.write_text("{{BACKGROUND}}\n{{LIGHTING}}\n{{PHOTO_STYLE}}\n{{CAMERA}}\n", encoding="utf-8")
            for slot in ("background", "lighting", "photo_style", "camera"):
                piece = pathlib.Path(tmp) / f"{slot}.json"
                piece.write_text(json.dumps({
                    "id": f"test-{slot}", "kind": "test", "name": f"Test {slot}",
                    "compatibleStages": ["alpha"], "description": f"selected_{slot}",
                }), encoding="utf-8")
                card["components"][slot] = str(piece)
            card["template"] = str(template)
            card.pop("denoise", None)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            prompt = write.call_args.args[1]
        for slot in ("background", "lighting", "photo_style", "camera"):
            self.assertIn(f"selected_{slot}", prompt)

    def test_female_prime_renders_required_sections_and_configured_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR"
        identity["art"]["palette"]["eyeColorGlamour"] = "IDENTITY_EYES"
        identity["art"]["palette"]["skinTone"] = "IDENTITY_SKIN"
        identity["art"]["palette"]["primaryColor"] = "IDENTITY_WHITE"
        identity["art"]["palette"]["accentColors"] = ["IDENTITY_GOLD"]
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        prompt = write.call_args.args[1]
        positive, negative = prompt.split("negative prompt:", 1)
        labels = ("Pose:", "Background:", "Lighting:", "Camera:",
                  "Edit the incoming image:", "Result:", "Critical details",
                  "Bust:", "Body:", "Likeness:", "Wearing:", "Footwear:", "Hair:",
                  "Makeup:", "Eyes:", "Expression:")
        for label in labels:
            self.assertIn(label, positive)
        for marker in ("IDENTITY_HAIR", "IDENTITY_EYES", "IDENTITY_SKIN",
                       "IDENTITY_WHITE", "IDENTITY_GOLD"):
            self.assertIn(marker.lower(), positive.lower())
        self.assert_sections_include_selected_tokens(positive, selected, (
            ("Pose", "VIEW"), ("Wearing", "WEARING"), ("Footwear", "LEGS_FEET"),
            ("Gaze", "GAZE"), ("Makeup", "MAKEUP"),
        ))
        self.assertNotIn("{{", prompt)

    def test_cleanup_variants_render_supported_source_instructions(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/cleanup")
        for variant in ("basic", "enhance"):
            card = folder / f"female-edit-cleanup-{variant}.json"
            with self.subTest(variant=variant):
                with mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(card, tokens_only=True)
                    gp.generate(card)
                prompt = write.call_args.args[1]
                positive, _ = prompt.split("negative prompt:", 1)
                for token in ("VIEW", "BACKGROUND", "LIGHTING", "EDIT_TASK", "RESULT", "LIKENESS", "WEARING"):
                    self.assertIn(selected[token].rstrip(".").lower(), positive.lower())
                self.assertNotIn("{{", prompt)
                if variant == "enhance":
                    self.assertIn("Camera:", positive)
                else:
                    self.assertNotIn("Camera:", positive)

    def test_background_basic_uses_selected_identity_and_clears_jewelry(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-basic.json")
        assembly = json.loads((root / card).read_text(encoding="utf-8"))
        self.assertEqual(gp.art_layout.family(assembly, "angel-primes", root), ["background"])
        hero = gp.load_identity("data/art/heroes/sovereign-females/female.json")
        hero["art"]["physique"]["bust"] = "IDENTITY_DETAIL_MARKER"
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(gp, "load_identity", return_value=hero), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(card)
        prompt = write.call_args.args[1]
        positive, negative = prompt.split("negative prompt:", 1)
        labels = ("Pose:", "Background:", "Lighting:", "Professional",
                  "Edit the incoming image:", "Result:", "Critical details",
                  "Bust:", "Eyes:", "Skin:", "Likeness:")
        for label in labels:
            self.assertIn(label, positive)
        self.assertIn("Denoise ~0.9.", positive)
        self.assertIn("light-grey seamless studio backdrop", positive)
        self.assertEqual(positive.lower().count("neutral frontal studio lighting"), 1)
        self.assertRegex(positive.lower(), r"adapt (the|any visible) hands")
        self.assertIn("remove jewelry", positive.lower())
        self.assertIn("extend the selected background", positive.lower())
        self.assertIn("face, expression and makeup", positive.lower())
        self.assertNotIn("retain existing jewelry", positive.lower())
        self.assertIn("identity_detail_marker", positive.lower())
        self.assertNotIn("Body:", positive)
        self.assertNotIn("changed background", negative)
        self.assertNotIn("changed pose", negative)
        self.assertNotIn("{{", prompt)

    def test_background_custom_empty_policies_preserve_basic_prompt(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit/background"
        basic = folder / "female-edit-background-basic.json"
        card = json.loads(basic.read_text(encoding="utf-8"))
        pilot = json.loads((folder / "female-edit-background-custom.json").read_text(encoding="utf-8"))
        card["components"].update({key: value for key, value in pilot["components"].items()
                                   if key.startswith("custom_")})
        load_piece = gp.load_piece

        def empty_policy(path):
            piece = load_piece(path)
            return {**piece, "mode": "append", "description": "", "negatives": []} if piece.get("kind") == "custom-policy" else piece

        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            prompts = []
            for source in (basic, path):
                with mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(gp, "load_piece", side_effect=empty_policy), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(source)
                prompts.append(write.call_args.args[1])
        self.assertEqual(*prompts)

    def test_custom_anchors_extend_other_phase_shells_without_changing_their_source(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        templates = root / "data/art/_templates"
        count = 0
        for path in templates.rglob("*.txt"):
            if "_archive" in path.parts or path.name == "firered-prime-face-lock.txt":
                continue
            template = path.read_text(encoding="utf-8")
            positive = template.split("prompt:", 1)[1].split("negative prompt:", 1)[0]
            candidates = [token.lower() for token in re.findall(r"{{([A-Z][A-Z0-9_]*)}}", positive)
                          if not token.startswith("CUSTOM_")
                          and len(re.findall(r"{{" + token + r"}}", positive)) == 1]
            self.assertTrue(candidates, path)
            anchor = candidates[0]
            card = {"components": {"custom_example": "Example refinement."},
                    "customAnchors": {"example": anchor}}
            attached = gp.attach_custom_policy_lines(template, card, path)
            with self.subTest(template=str(path.relative_to(root))):
                self.assertEqual(gp.attach_custom_policy_lines(template, {}, path), template)
                self.assertIn("{{CUSTOM_EXAMPLE}}", attached.split("negative prompt:", 1)[0])
                self.assertIn("{{CUSTOM_EXAMPLE_NEG}}", attached.split("negative prompt:", 1)[1])
            count += 1
        self.assertGreater(count, 0)

    def test_custom_anchor_requires_one_positive_occurrence_and_selected_policy(self):
        template = "prompt:\n\n{{FIGURE}}\n\n----------\nnegative prompt:\n\nnoise.\n"
        card = {"components": {"custom_body": "Example."}, "customAnchors": {"body": "figure"}}
        attached = gp.attach_custom_policy_lines(template, card, "fixture")
        rendered = gp.apply_optional_lines(attached, {"FIGURE": "base", "CUSTOM_BODY": "Example.",
                                                      "CUSTOM_BODY_NEG": "blur"})
        self.assertIn("{{FIGURE}}\nExample.", rendered.replace("{{CUSTOM_BODY}}", "Example."))
        self.assertIn("negative prompt:\n\n{{CUSTOM_BODY_NEG}},", rendered)
        with self.assertRaisesRegex(SystemExit, "occurs 2 times"):
            gp.attach_custom_policy_lines(template.replace("{{FIGURE}}", "{{FIGURE}} {{FIGURE}}"), card, "fixture")
        with self.assertRaisesRegex(SystemExit, "no selected policy"):
            gp.attach_custom_policy_lines(template, {"customAnchors": {"body": "figure"}}, "fixture")
        duplicate_native = template.replace("{{FIGURE}}", "{{CUSTOM_BODY}} {{CUSTOM_BODY}}")
        with self.assertRaisesRegex(SystemExit, "multiple template positions"):
            gp.attach_custom_policy_lines(duplicate_native, {"components": {"custom_body": "Example."}}, "fixture")

    def test_custom_anchors_generate_for_later_real_phase_cards(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cases = (
            ("data/art/_sets/sovereign-females/female/2_Studies/head/female-head.json", "view"),
            ("data/art/_sets/sovereign-females/female/3_Layers/bikini/female-layer-two-piece-preserve.json", "underlayer"),
            ("data/art/_sets/sovereign-females/female/4_Wardrobe/clothing/gowns/female-clothing-long-evening-gown.json", "wearing"),
            ("data/art/_sets/sovereign-females/female/5_Scenes/glamour/female-scene-glamour.json", "wearing"),
            ("data/art/_sets/angel-primes/female/angelica/6_Finish/polish/angelica-polish-detail.json", "keep_line"),
        )
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            for source, anchor in cases:
                card = json.loads((root / source).read_text(encoding="utf-8"))
                card.setdefault("components", {})["custom_example"] = "Example refinement."
                card["customAnchors"] = {"example": anchor}
                path = source_file(tmp)
                path.write_text(json.dumps(card), encoding="utf-8")
                with self.subTest(source=source), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                    positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                    self.assertEqual(positive.count("Example refinement."), 1)
                    self.assertNotIn("Example refinement.", negative)

    def test_custom_replacement_overrides_only_the_selected_anchor_and_negative(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        template = "prompt:\n\nFigure: {{FIGURE}}.\n\n----------\nnegative prompt:\n\n{{FIGURE_NEG}}, noise.\n"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = pathlib.Path(tmp) / "policy.json"
            policy = {"id": "test-policy", "name": "test", "kind": "custom-policy",
                      "target": "body", "mode": "replace", "compatibleStages": ["pose"],
                      "description": "Replacement figure", "negatives": ["replacement negative"]}
            path.write_text(json.dumps(policy), encoding="utf-8")
            card = {"stage": "pose", "components": {"custom_body": str(path)},
                    "customAnchors": {"body": "figure"}}
            attached = gp.attach_custom_policy_lines(template, card, "fixture")
            tokens = {"FIGURE": "Original figure", "FIGURE_NEG": "original negative",
                      **gp.resolve_components_tokens(card)}
            gp.apply_custom_replacements(tokens, attached, card)
            self.assertEqual(tokens["FIGURE"], "Replacement figure")
            self.assertEqual(tokens["FIGURE_NEG"], "replacement negative")
            self.assertEqual(tokens["CUSTOM_BODY"], "")
            self.assertEqual(tokens["CUSTOM_BODY_NEG"], "")

            policy["description"] = ""
            path.write_text(json.dumps(policy), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "needs a nonempty description"):
                gp.attach_custom_policy_lines(template, card, "fixture")

            policy["description"] = "Second replacement"
            policy["target"] = "figure"
            second = pathlib.Path(tmp) / "second.json"
            second.write_text(json.dumps(policy), encoding="utf-8")
            policy["target"] = "body"
            path.write_text(json.dumps(policy), encoding="utf-8")
            card["components"]["custom_figure"] = str(second)
            with self.assertRaisesRegex(SystemExit, "multiple replacement policies"):
                gp.attach_custom_policy_lines(template, card, "fixture")

    def test_custom_policy_reuses_an_existing_piece_through_extends(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        template = "prompt:\n\nWearing: {{WEARING}}.\n\n----------\nnegative prompt:\n\n{{WEARING_NEG}}, noise.\n"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            base = pathlib.Path(tmp) / "base.json"
            base.write_text(json.dumps({"id": "test-base", "kind": "wearing", "name": "base",
                                        "compatibleStages": ["showcase"], "description": "Shared outfit.",
                                        "negatives": ["base negative"]}), encoding="utf-8")
            path = pathlib.Path(tmp) / "policy.json"
            policy = {"id": "test-policy", "name": "test", "kind": "custom-policy", "target": "wearing",
                      "mode": "replace", "compatibleStages": ["edit"], "extends": str(base),
                      "negatives": ["own negative"]}
            path.write_text(json.dumps(policy), encoding="utf-8")
            card = {"stage": "edit", "components": {"custom_wearing": str(path)}}
            attached = gp.attach_custom_policy_lines(template, card, "fixture")
            tokens = {"WEARING": "Original outfit", "WEARING_NEG": "original negative",
                      **gp.resolve_components_tokens(card)}
            gp.apply_custom_replacements(tokens, attached, card)
            self.assertEqual(tokens["WEARING"], "Shared outfit.")
            self.assertEqual(tokens["WEARING_NEG"], "base negative, own negative")

            base.write_text(json.dumps({"id": "test-base", "kind": "motion", "name": "base",
                                        "compatibleStages": ["motion"], "pose": "Arms raised."}), encoding="utf-8")
            policy["mode"] = "append"
            path.write_text(json.dumps(policy), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "can only use description and negatives, but it has pose"):
                gp.attach_custom_policy_lines(template, card, "fixture")

    def test_replacement_retains_negative_duplicated_by_replaced_piece(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            base = pathlib.Path(tmp) / "base.json"
            base.write_text(json.dumps({"id": "test-base", "kind": "figure", "name": "base",
                                        "compatibleStages": ["edit"], "description": "Original body.",
                                        "negatives": ["unique shared exclusion"]}), encoding="utf-8")
            replacement = pathlib.Path(tmp) / "replacement.json"
            replacement.write_text(json.dumps({"id": "test-custom", "kind": "custom-policy", "name": "custom",
                                               "target": "body", "mode": "replace", "compatibleStages": ["edit"],
                                               "description": "New body.",
                                               "negatives": ["unique shared exclusion"]}), encoding="utf-8")
            card["components"]["body"] = str(base)
            card["components"]["custom_body"] = str(replacement)
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assertIn("New body.", positive)
            self.assertNotIn("Original body.", positive)
            self.assertEqual(negative.count("unique shared exclusion"), 1)

    def test_edit_and_prime_examples_share_actual_transformations_without_preserve_conflicts(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = (
            "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-custom.json",
            "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/custom/female-alpha-prime-custom.json",
        )
        for source in cards:
            with self.subTest(source=source), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(source)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                for phrase in ("softly athletic silhouette", "warm-olive skin tone",
                               "warm chestnut brown", "fine black eyeliner"):
                    self.assertIn(phrase, positive)
                for phrase in ("changed hair", "dyed hair", "added highlights", "changed clothing"):
                    self.assertNotIn(phrase, negative)
                self.assertNotIn("angular shoulders and long, slender limbs", positive)
                self.assertNotIn("{{", positive + negative)

    def test_video_custom_policies_reach_positive_prompt(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = "data/animation/_sets/sovereign-females/female/7_Video/poses/female-video-prime-custom.json"
        with mock.patch.object(ga, "ROOT", root), \
             mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            ga.generate(card)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("Slowly dolly forward", positive)
        self.assertIn("Keep the studio light steady", positive)
        self.assertNotIn("camera shake", negative)
        self.assertNotIn("flickering light", negative)
        self.assertNotIn("{{", positive + negative)

    def test_video_rejects_custom_negatives_without_a_minimax_negative_widget(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/animation/_sets/sovereign-females/female/7_Video/poses/female-video-prime-custom.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            policy = json.loads((root / card["customPolicies"]["camera"]).read_text(encoding="utf-8"))
            policy["negatives"] = ["camera shake"]
            path = pathlib.Path(tmp) / "policy.json"
            path.write_text(json.dumps(policy), encoding="utf-8")
            card["customPolicies"]["camera"] = str(path)
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(ga, "ROOT", root), mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(ga, "output_path", return_value="tmp/video.txt"), \
                 self.assertRaisesRegex(SystemExit, "no negative prompt widget"):
                ga.generate(path)

    def test_video_prompt_path_follows_the_card_folder_and_file_name(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = "data/animation/_sets/sovereign-females/female/7_Video/poses/female-video-prime-custom.json"
        with mock.patch.object(ga, "ROOT", root), mock.patch.object(gp, "ROOT", root):
            self.assertEqual(ga.output_path(root / card),
                             "prompts/sovereign-females/Female/Female_Video_Prime_Custom.txt")
            with self.assertRaisesRegex(SystemExit, "7_Video"):
                ga.output_path(root / "data/animation/_sets/sovereign-females/female/6_Finish/female-video-prime-custom.json")

    def test_male_video_defaults_camera_motion_and_audio_use_male_pronouns(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/animation/_sets/angel-primes/male/angelo/7_Video/signature/angelo-video-signature.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card.pop("world", None)
        card.pop("constraints", None)
        card["camera"] = "data/animation/cameras/follow-pan.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(ga, "ROOT", root), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(ga, "output_path", return_value="tmp/video.txt"), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                ga.generate(path)
        text = write.call_args.args[1]
        self.assertIn("not only him", text)
        self.assertIn("Keep his face", text)
        self.assertIn("call of his bonded companion", text)
        self.assertNotRegex(text, r"\b(she|her|herself)\b")
        self.assertNotIn("{{", text)

    def test_unselected_animation_output_is_unchanged(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = "data/animation/_sets/drakn-sisters/drakness/7_Video/poses/drakness-video-prime-laugh.json"
        outputs = []
        for bypass in (False, True):
            attach = (lambda template, card, path: template) if bypass else gp.attach_custom_policy_lines
            optional = (lambda template, tokens: template) if bypass else gp.apply_optional_lines
            with mock.patch.object(ga, "ROOT", root), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "attach_custom_policy_lines", side_effect=attach), \
                 mock.patch.object(gp, "apply_optional_lines", side_effect=optional), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                ga.generate(card)
            outputs.append(write.call_args.args[1])
        self.assertEqual(*outputs)

    def test_custom_optional_lines_preserve_existing_edit_assemblies(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        template_path = "data/art/_templates/heroes/0_Edit/edit-cleanup-human.txt"
        template = (root / template_path).read_text(encoding="utf-8")
        previous = "".join(line for line in template.splitlines(keepends=True)
                           if not line.startswith("?{{CUSTOM_"))
        count = 0
        for path in (root / "data/art/_sets").rglob("*.json"):
            if "_archive" in path.parts:
                continue
            card = json.loads(path.read_text(encoding="utf-8"))
            if card.get("template") != template_path or any(
                    slot.startswith("custom_") for slot in card.get("components", {})):
                continue
            with mock.patch.object(gp, "ROOT", root):
                tokens = gp.generate(path, tokens_only=True)
            with self.subTest(card=str(path.relative_to(root))):
                self.assertEqual(gp.apply_optional_lines(previous, tokens),
                                 gp.apply_optional_lines(template, tokens))
            count += 1
        self.assertGreater(count, 0)

    def test_background_custom_policies_render_selected_slots_and_deduplicate_negatives(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-custom.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        slots = ("view", "background", "lighting", "camera", "result", "body", "wearing", "eye_detail")
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            for slot in slots:
                policy = json.loads((root / card["components"]["custom_" + slot]).read_text(encoding="utf-8"))
                policy["description"] = f"CUSTOM {slot}."
                policy["negatives"] = [f"avoid {slot}", "repeated custom negative"]
                path = pathlib.Path(tmp) / (slot + ".json")
                path.write_text(json.dumps(policy), encoding="utf-8")
                card["components"]["custom_" + slot] = str(path)
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            labels = ("Pose:", "CUSTOM view.", "Background:", "CUSTOM background.",
                      "Lighting:", "CUSTOM lighting.", "CUSTOM camera.",
                      "Result:", "CUSTOM result.", "Body:", "CUSTOM body.",
                      "Wearing:", "CUSTOM wearing.", "CUSTOM eye_detail.")
            for label in labels:
                self.assertIn(label, positive)
            for slot in slots:
                self.assertIn(f"avoid {slot}", negative)
                self.assertNotIn(f"avoid {slot}", positive)
            self.assertEqual(negative.count("repeated custom negative"), 1)
            self.assertNotIn("{{", positive + negative)

    def test_custom_policy_rejects_missing_wrong_target_stage_and_template(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-custom.json"
        original = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            folder = pathlib.Path(tmp)
            policy = json.loads((root / original["components"]["custom_body"]).read_text(encoding="utf-8"))
            for case in ("missing", "target", "stage", "template", "ordinary_slot"):
                with self.subTest(case=case):
                    card = copy.deepcopy(original)
                    edited = copy.deepcopy(policy)
                    if case == "target":
                        edited["target"] = "result"
                    if case == "stage":
                        edited["compatibleStages"] = ["alpha"]
                    policy_path = folder / ("missing.json" if case == "missing" else "policy.json")
                    if case != "missing":
                        policy_path.write_text(json.dumps(edited), encoding="utf-8")
                    card["components"]["custom_body"] = str(policy_path)
                    if case == "template":
                        template = folder / "template.txt"
                        template.write_text("prompt:\n\n{{CUSTOM_RESULT}}\n\n----------\nnegative prompt:\n\nnoise.\n",
                                            encoding="utf-8")
                        card["template"] = str(template)
                    if case == "ordinary_slot":
                        del card["components"]["custom_body"]
                        card["components"]["body"] = str(policy_path)
                    card_path = source_file(folder)
                    card_path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), self.assertRaises(SystemExit) as error:
                        gp.generate(card_path)
                    self.assertIn({"missing": "does not exist", "target": "does not target",
                                   "stage": "does not support stage", "template": "template does not support",
                                   "ordinary_slot": "does not target"}[case], str(error.exception))

    def test_optional_background_sections_preserve_cleanup_prompts(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup"
        template = root / "data/art/_templates/heroes/0_Edit/edit-cleanup-human.txt"
        previous = template.read_text(encoding="utf-8").replace(
            "?Skin: {{SKIN_EDIT}}", "Skin: {{SKIN_EDIT}}"
        ).replace("?Body: {{BODY}}", "Body: {{BODY}}"
        ).replace("?Hair: {{HAIR_POLICY}}", "Hair: {{HAIR_POLICY}}").replace(
            "?{{FACE_POLICY}}\n", ""
        ).replace("?{{FACE_POLICY_NEG}},\n", "").replace(
            "?Eyes: {{EYE_DETAIL}}\n", ""
        ).replace("?Gaze: {{GAZE}}\n", "").replace(
            "?Expression: {{EXPRESSION}}\n", "").replace(
            "?{{EYE_DETAIL_NEG}},\n", ""
        ).replace("?{{GAZE_NEG}},\n", "").replace("?{{EXPRESSION_NEG}},\n", "")
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            old_template = pathlib.Path(tmp) / "previous-template.txt"
            old_template.write_text(previous, encoding="utf-8")
            compared = 0
            for path in sorted(folder.glob("*.json")):
                card = json.loads(path.read_text(encoding="utf-8"))
                components = card["components"]
                if not {"body", "skin_edit", "hair_policy"} <= components.keys() or \
                        {"eye_detail", "gaze", "expression", "face_policy"} & components.keys():
                    continue
                compared += 1
                card["template"] = str(old_template)
                old_card = source_file(tmp, path.stem)
                old_card.write_text(json.dumps(card), encoding="utf-8")
                rendered = []
                for source in (path, old_card):
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(source)
                    rendered.append(write.call_args.args[1])
                with self.subTest(card=path.name):
                    self.assertEqual(rendered[0], rendered[1])
            self.assertGreater(compared, 0)

    def test_optional_footwear_does_not_change_other_edit_prompts(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit"
        template = root / "data/art/_templates/heroes/0_Edit/edit-cleanup-human.txt"
        previous = template.read_text(encoding="utf-8").replace(
            "?Footwear: {{LEGS_FEET}}\n", ""
        ).replace("?{{LEGS_FEET_NEG}},\n", "")
        cards = [path for path in folder.rglob("*.json")
                 if path.parent.name not in ("deluxe", "pose")
                 and "legs_feet" not in json.loads(path.read_text(encoding="utf-8")).get("components", {})]
        self.assertTrue(cards)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            old_template = pathlib.Path(tmp) / "previous-template.txt"
            old_template.write_text(previous, encoding="utf-8")
            for path in cards:
                card = json.loads(path.read_text(encoding="utf-8"))
                card["template"] = str(old_template)
                old_card = source_file(tmp, path.stem)
                old_card.write_text(json.dumps(card), encoding="utf-8")
                rendered = []
                for source in (path, old_card):
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(source)
                    rendered.append(write.call_args.args[1])
                with self.subTest(card=path.name):
                    self.assert_only_duplicate_negatives_removed(rendered[0], rendered[1])

    def test_background_variants_have_independent_source_intent(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/background")
        for variant in ("standard", "basic", "enhance", "plus"):
            name = "female-edit-background.json" if variant == "standard" else f"female-edit-background-{variant}.json"
            path = folder / name
            with self.subTest(variant=variant):
                assembly = json.loads((root / path).read_text(encoding="utf-8"))
                self.assertEqual(gp.art_layout.family(assembly, "angel-primes", root), ["background"])
                with mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                prompt = write.call_args.args[1]
                positive, negative = prompt.split("negative prompt:", 1)
                self.assertNotIn("{{", prompt)
                self.assertEqual("Critical details" in positive, variant != "standard")
                self.assertEqual("Bust:" in positive, variant == "basic")
                self.assertEqual("Body:" in positive, variant in ("enhance", "plus"))
                self.assertEqual("Camera:" in positive, variant == "enhance")
                self.assertIn("Wearing:", positive)
                if variant == "plus":
                    outfit = gp.load_piece(root / assembly["components"]["wearing"])
                    self.assertIn(outfit["description"], positive)

    def test_background_bust_selects_figure_detail_without_changing_other_edits(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/background")
        for variant in ("bust", "basic", "standard"):
            name = "female-edit-background.json" if variant == "standard" else f"female-edit-background-{variant}.json"
            path = folder / name
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["physique"]["bust"] = "IDENTITY_DETAIL_MARKER"
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
                prompt = write.call_args.args[1]
                positive, negative = prompt.split("negative prompt:", 1)
                self.assertEqual(gp.art_layout.family(card, "angel-primes", root), ["background"])
                self.assertEqual("Bust:" in positive, variant != "standard")
                self.assertEqual("identity_detail_marker" in positive.lower(), variant != "standard")
                self.assertNotIn("{{", prompt)
                if variant == "bust":
                    for label in ("Critical details", "Bust:", "Likeness:"):
                        self.assertIn(label, positive)
                    self.assertNotIn("Body:", positive)
                    self.assertIn("remove jewelry", positive.lower())
                    self.assertNotIn("changed background", negative)

    def test_edit_can_select_reusable_figure_profiles_independently(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for name in ("athletic-balanced", "soft-curved", "pear-balanced",
                         "straight-athletic", "runner-lean", "natural-soft"):
                with self.subTest(profile=name):
                    card["components"]["body"] = f"data/art/studio/figure/{name}.json"
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        selected = gp.generate(path, tokens_only=True)
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    self.assert_sections_include_selected_tokens(positive, selected, (("Body", "BODY"),))

    def test_alpha_can_select_bust_detail_without_replacing_body_or_outfit(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            names = ("small-bust-natural", "moderate-bust-natural")
            descriptions = {
                name: gp.load_piece(root / f"data/art/studio/figure/{name}.json")["description"].lower()
                for name in names
            }
            for name, other in zip(names, reversed(names)):
                with self.subTest(detail=name):
                    card["components"]["bust"] = f"data/art/studio/figure/{name}.json"
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    self.assertIn(descriptions[name], positive)
                    self.assertNotIn(descriptions[other], positive)
                    self.assertIn("body:", positive)
                    self.assertIn("wearing:", positive)

    def test_selected_bust_detail_negatives_follow_the_component(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            piece = pathlib.Path(tmp) / "figure.json"
            piece.write_text(json.dumps({
                "id": "test-figure", "kind": "figure", "name": "Test figure",
                "compatibleStages": ["alpha"], "description": "A selected figure detail.",
                "negatives": ["incompatible figure detail"],
            }), encoding="utf-8")
            card["components"]["bust"] = str(piece)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assertIn("A selected figure detail", positive)
            self.assertIn("incompatible figure detail", negative)

    def test_covered_alpha_figure_variant_does_not_replace_bare_chain(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/1_Alpha/2_Bare/covered-figure/female-alpha-bare-covered-figure.json")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        family = gp.art_layout.family(card, "angel-primes", root)
        self.assertEqual(gp.art_layout.phase_path("alpha", family), ["1_Alpha", "2_Bare"])
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("one-piece swimsuit", positive)
        self.assertIn("Standing A-pose", positive)
        self.assertIn("strict fidelity to the reference person's facial features", positive.lower())
        self.assertNotIn("remove all clothing", positive.lower())
        self.assertNotIn("{{", positive + negative)

    def test_scene_can_select_new_textile_garments(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/5_Scenes/signature/female-scene-signature.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for name in ("structured-wool-blazer", "chunky-mohair-sweater",
                         "oversized-poplin-shirt", "distressed-denim-jacket"):
                with self.subTest(garment=name):
                    card["components"]["wearing"] = f"data/art/wardrobe/clothing/tops/{name}.json"
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        selected = gp.generate(path, tokens_only=True)
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    self.assertIn(selected["WEARING"].rstrip(".").lower(), positive)
                    self.assertNotIn("{{", positive)

    def test_scene_template_keeps_core_slots_and_renders_selected_values(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / "data/art/_sets/sovereign-females/female/5_Scenes/world/female-scene-world-taj-mahal.json"
        card = json.loads(path.read_text(encoding="utf-8"))
        template = (root / card["template"]).read_text(encoding="utf-8")
        core_tokens = ("KEEP_LINE", "BACKGROUND", "REALM", "WEARING", "POSE", "EFFECTS", "EYE_EFFECT")
        for token in core_tokens:
            self.assertIn(f"{{{{{token}}}}}", template)

        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        prompt = write.call_args.args[1]
        positive, negative = prompt.split("negative prompt:", 1)
        for token in core_tokens:
            value = selected[token].strip().rstrip(".")
            self.assertTrue(value)
            self.assertIn(value.lower(), positive.lower())
        self.assertNotIn("{{", positive + negative)

    def test_edit_and_alpha_can_select_skin_finish_without_recoloring(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        sources = (
            root / "data/art/_sets/sovereign-females/female/0_Edit/full/female-edit-full.json",
            root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json",
        )
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for source in sources:
                card = json.loads(source.read_text(encoding="utf-8"))
                for name in ("natural-texture", "soft-matte", "subtle-dew"):
                    with self.subTest(source=source.name, finish=name):
                        card["components"]["skin_edit"] = f"data/art/reference/appearance/skin-finish-{name}.json"
                        path.write_text(json.dumps(card), encoding="utf-8")
                        with mock.patch.object(gp, "ROOT", root), \
                             mock.patch.object(pathlib.Path, "mkdir"), \
                             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                             mock.patch("builtins.print"):
                            selected = gp.generate(path, tokens_only=True)
                            gp.generate(path)
                        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                        self.assert_sections_include_selected_tokens(positive, selected, (
                            ("Skin", "SKIN_EDIT"),
                        ))
                        self.assertNotIn("{{", positive)

    def test_scene_can_select_environmental_effects_independently(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/5_Scenes/signature/female-scene-signature.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for name in ("gentle-breeze", "dust-in-sunbeams", "fine-water-droplets",
                         "window-blind-shadows"):
                with self.subTest(effect=name):
                    card["components"]["effects"] = f"data/art/wardrobe/effects/ambient/{name}.json"
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        selected = gp.generate(path, tokens_only=True)
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    self.assertIn(selected["EFFECTS"].rstrip(".").lower(), positive)
                    self.assertNotIn("{{", positive)

    def test_scene_effect_selection_replaces_previous_component(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/5_Scenes/signature/female-scene-signature.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            piece = pathlib.Path(tmp) / "effect.json"
            card["components"]["effects"] = str(piece)
            path.write_text(json.dumps(card), encoding="utf-8")
            for version in ("first", "second"):
                piece.write_text(json.dumps({
                    "id": "test-effect", "kind": "effect", "name": "Test effect",
                    "compatibleStages": ["scene"], "description": f"{version}_effect_marker",
                }), encoding="utf-8")
                with self.subTest(version=version), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                self.assertIn(f"{version}_effect_marker", positive)
                if version == "second":
                    self.assertNotIn("first_effect_marker", positive)

    def test_alpha_can_select_expression_independently_of_gaze(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for name in ("thoughtful-composed", "soft-melancholy"):
                with self.subTest(expression=name):
                    card["components"]["expression"] = f"data/art/motion/expressions/composed/{name}.json"
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        selected = gp.generate(path, tokens_only=True)
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    self.assert_sections_include_selected_tokens(positive, selected, (
                        ("Expression", "EXPRESSION"), ("Gaze", "GAZE"),
                    ))

    def test_head_names_keep_root_and_other_studies_keep_families(self):
        for art_id in ("female-head", "female-x-head", "female-head-denoise", "female-denoise-x-head"):
            with self.subTest(art_id=art_id):
                self.assertEqual(gp.art_layout.family({"stage": "head", "artId": art_id}, "sovereign-females"), [])
        self.assertEqual(gp.art_layout.family({"stage": "head", "artId": "female-head-face-closeup"}, "sovereign-females"), ["closeups"])
        self.assertEqual(gp.art_layout.family({"stage": "head", "artId": "female-head-profile-left",
                                               "components": {"view": "profile"}}, "sovereign-females"), ["views"])

    def test_layer_preservation_variants_replace_only_selected_outfit(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/sovereign-females/female/3_Layers")
        for folder, slug, selected in (
            ("bikini", "two-piece", "two-piece swimsuit"),
            ("one-piece", "one-piece", "one-piece swimsuit"),
        ):
            path = base / folder / f"female-layer-{slug}-preserve.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            family = gp.art_layout.family(card, "angel-primes", root)
            self.assertEqual(gp.art_layout.phase_path("poses", family), ["3_Layers", folder])
            with self.subTest(slug=slug), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assertIn(selected, positive)
            self.assertIn("Preserve the incoming pose", positive)
            self.assertIn("Preserve the incoming setting and lighting", positive)
            self.assertIn("recognizable face, body proportions, hair, eye and skin colors", positive)
            self.assertIn("source outfit remnants", negative)
            self.assertNotIn("replace the source photo's hairstyle", positive)
            self.assertNotIn("{{", positive + negative)

    def test_hair_study_can_select_natural_afro_without_changing_color(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/2_Studies/hair/down/female-hair-beach-waves.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["component"] = "data/art/races/human/cosmetics/hair/down/natural-afro.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn(selected["HAIR_CHANGE"].rstrip(".").lower(), positive)
        self.assertIn("keep the hair colour and highlights", positive)
        self.assertIn("maintain existing outfit", positive)

    def test_profile_head_variant_does_not_require_frontal_eyes(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/head/views/female-head-profile-left-visibility.json")
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            selected = gp.generate(path, tokens_only=True)
            gp.generate(path)
        prompt = write.call_args.args[1]
        positive = prompt.split("negative prompt:", 1)[0].lower()
        self.assertIn(selected["VIEW"].rstrip(".").lower(), positive)
        self.assertIn("preserve the incoming expression and outfit", positive)
        self.assertNotIn("both eyes matched", positive)
        self.assertNotIn("engaged with the camera", positive)
        self.assertNotIn("{{", prompt)
        self.assertIn(f"denoise {selected['DENOISE']}".lower(), positive)

    def test_remaining_directional_studies_select_views_and_preserve_expression(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies")
        for card in ("body/female-view-three-quarter-left-visibility.json",
                     "head/views/female-head-three-quarter-left-visibility.json",
                     "head/closeups/female-head-face-closeup-visibility.json",
                     "head/closeups/female-head-standard-visibility.json"):
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(folder / card, tokens_only=True)
                gp.generate(folder / card)
            prompt = write.call_args.args[1].lower()
            positive = prompt.split("negative prompt:", 1)[0]
            self.assertIn(selected["VIEW"].rstrip(".").lower(), positive)
            self.assertNotIn("replace the source photo's expression", positive)
            self.assertNotIn("{{", prompt)
            if card.startswith("head/"):
                self.assertIn("preserve the incoming expression and outfit", positive)
            else:
                self.assertIn("keep the exact outfit from the incoming image", positive)
            self.assertIn(f"denoise {selected['DENOISE']}".lower(), positive)

    def test_hair_preservation_variants_keep_environment_and_select_style(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/hair")
        for card in ("updo/female-hair-high-bun-preserve.json",
                     "down/female-hair-beach-waves-preserve.json"):
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(folder / card, tokens_only=True)
                gp.generate(folder / card)
            prompt = write.call_args.args[1].lower()
            positive, negative = prompt.split("negative prompt:", 1)
            self.assertIn(selected["HAIR_CHANGE"].rstrip(".").lower(), positive)
            self.assertIn("preserve the incoming setting and lighting", positive)
            self.assertIn("keeping the incoming hair color and highlights", positive)
            self.assertIn("expression and outfit", positive)
            self.assertNotIn("flat chest", negative)
            self.assertNotIn("{{", prompt)
            self.assertIn(f"denoise {selected['DENOISE']}".lower(), positive)

    def test_wardrobe_replacement_variants_do_not_assume_an_underlayer(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/4_Wardrobe")
        for card in ("armor/wardrobe/female-armor-half-plate-replace.json",
                     "clothing/gowns/female-clothing-long-evening-gown-replace.json"):
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(folder / card, tokens_only=True)
                gp.generate(folder / card)
            prompt = write.call_args.args[1].lower()
            positive, negative = prompt.split("negative prompt:", 1)
            for token in ("VIEW", "WEARING", "BACKGROUND", "LIGHTING"):
                self.assertIn(selected[token].rstrip(".").lower(), positive)
            self.assertIn("replace the previous outfit, accessories and background", positive)
            self.assertIn("without remnants of the previous outfit or background", positive)
            self.assertIn("keep the hands empty", positive)
            self.assertIn("background: replace the incoming background", positive)
            self.assertNotIn("bikini underlayer", positive)
            self.assertNotIn("flat chest", negative)
            self.assertNotIn("{{", prompt)
            self.assertIn(f"denoise {selected['DENOISE']}".lower(), positive)

    def test_wardrobe_replacement_uses_selected_view_background_and_light(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/4_Wardrobe/armor/wardrobe/female-armor-half-plate-replace.json")
        card = gp.load_json(root / path)
        card["components"].update({
            "view": "A relaxed standing pose.",
            "background": "a plain blue studio backdrop",
            "lighting": "data/art/studio/lighting/soft-neutral-fill.json",
        })
        load_json = gp.load_json

        def load_selected(filename):
            return copy.deepcopy(card) if filename == root / path else load_json(filename)

        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(gp, "load_json", side_effect=load_selected), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive, negative = write.call_args.args[1].lower().split("negative prompt:", 1)
        self.assertIn("pose: a relaxed standing pose.", positive)
        self.assertIn("background: replace the incoming background with a plain blue studio backdrop.", positive)
        self.assertIn("lighting: soft neutral frontal light with gentle natural fill", positive)
        self.assertNotIn("standing a-pose", positive)
        self.assertNotIn("neutral light-grey seamless", positive)
        self.assertNotIn("seated pose", negative)
        self.assertNotIn("colored studio backdrop", negative)
        self.assertIn("dramatic lighting", negative)
        self.assertNotIn("{{", positive + negative)

    def test_scene_replacement_light_is_optional_and_independently_selectable(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/5_Scenes/signature/female-replace-scene-signature.json")
        card = gp.load_json(root / path)
        load_json = gp.load_json
        card["components"].pop("lighting", None)

        def render():
            def load_selected(filename):
                return copy.deepcopy(card) if filename == root / path else load_json(filename)

            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "load_json", side_effect=load_selected), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            return write.call_args.args[1]

        baseline, _ = render().split("negative prompt:", 1)
        self.assertNotIn("Lighting:", baseline)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            piece = pathlib.Path(tmp) / "lighting.json"
            for name in ("first", "second"):
                piece.write_text(json.dumps({
                    "id": "test-lighting", "kind": "lighting", "name": "Test lighting",
                    "compatibleStages": ["scene"], "description": f"{name}_light",
                    "negatives": [f"{name}_light_failure"],
                }), encoding="utf-8")
                card["components"]["lighting"] = str(piece)
                positive, negative = render().split("negative prompt:", 1)
                with self.subTest(lighting=name):
                    self.assertIn(f"Lighting: {name}_light", positive)
                    self.assertIn(f"{name}_light_failure", negative)
                    self.assertEqual(
                        [line for line in positive.splitlines() if not line.startswith("Lighting:")],
                        baseline.splitlines(),
                    )
                    self.assertNotIn("{{", positive + negative)

    def test_scene_replacement_variants_resolve_source_color_and_selected_scene(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/5_Scenes")
        for card in ("glamour/female-replace-scene-glamour.json",
                     "signature/female-replace-scene-signature.json"):
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(folder / card, tokens_only=True)
                gp.generate(folder / card)
            prompt = write.call_args.args[1].lower()
            positive, negative = prompt.split("negative prompt:", 1)
            self.assertIn(selected["BACKGROUND"].rstrip(".").lower(), positive)
            self.assertIn("replace the previous outfit, accessories and setting", positive)
            self.assertIn("incoming natural iris color", positive)
            self.assertNotIn("the natural the reference", positive)
            self.assertNotIn("flat chest", negative)
            self.assertNotIn("{{", prompt)
            self.assertIn(f"denoise {selected['DENOISE']}".lower(), positive)

    def test_motion_preservation_variants_apply_selected_pose_and_expression(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/2_Studies/motions")
        for card in ("walking/female-motion-catwalk-confident-preserve.json",
                     "standing/female-motion-hand-on-hip-power-preserve.json",
                     "dynamic/female-motion-twirl-spin-preserve.json"):
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(folder / card, tokens_only=True)
                gp.generate(folder / card)
            prompt = write.call_args.args[1].lower()
            positive, negative = prompt.split("negative prompt:", 1)
            for token in ("BODY", "POSE", "EXPRESSION"):
                self.assertIn(selected[token].rstrip(".").lower(), positive)
            self.assertIn("preserve the incoming setting and lighting", positive)
            self.assertIn("apply the selected motion and expression", positive)
            self.assertIn("keeping the existing outfit and hairstyle", positive)
            self.assertNotIn("flat chest", negative)
            self.assertNotIn("{{", prompt)
            self.assertIn(f"denoise {selected['DENOISE']}".lower(), positive)
            if card.startswith("dynamic/"):
                self.assertIn("any loose fabric moves naturally", positive)
                self.assertNotIn("skirt or drape", positive)

    def test_reference_templates_can_select_independent_gestures(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        sources = (
            "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-basic.json",
            "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json",
        )
        gestures = (
            ("jaw-framing", "framing it without obscuring the face"),
            ("editorial-hand-tension", "tension visible at the knuckles"),
            ("relaxed-fingers", "softly curled fingers"),
            ("loosely-clasped-hands", "hands loosely clasped together"),
            ("cheek-touch", "lightly brush the cheekbone"),
            ("blowing-kiss", "blowing-kiss gesture"),
        )
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for source in sources:
                card = json.loads((root / source).read_text(encoding="utf-8"))
                for name, cue in gestures:
                    with self.subTest(source=source, gesture=name):
                        card["components"]["gesture"] = f"data/art/studio/gesture/{name}.json"
                        path.write_text(json.dumps(card), encoding="utf-8")
                        with mock.patch.object(gp, "ROOT", root), \
                             mock.patch.object(pathlib.Path, "mkdir"), \
                             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                             mock.patch("builtins.print"):
                            gp.generate(path)
                        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                        self.assertIn(cue, positive)
                        for label in ("Pose:", "Gesture:", "Background:"):
                            self.assertIn(label, positive)
                        self.assertNotIn("{{", positive + negative)

    def test_footwear_edits_change_only_footwear_from_either_slot_name(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for variant in ("barefoot", "heels"):
            for name in (f"female-alpha-{variant}", f"female-alpha-{variant}-prime"):
                path = female_alpha_card(f"{name}.json")
                with self.subTest(source=name), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                footwear = positive.index("Footwear: " + selected["FOOTWEAR"].rstrip("."))
                self.assertLess(positive.index("Replace only the footwear"), footwear)
                self.assertLess(footwear, positive.index("Critical details"))
                self.assertIn("Eyes:", positive)
                self.assertIn("clothing and accessories", positive)
                self.assertIn("changed outfit", negative)
                self.assertNotIn("{{", positive + negative)
                if variant == "barefoot":
                    self.assertIn("shoes", negative)
                else:
                    self.assertNotIn("high heels", negative)

    def test_ordered_reference_templates_can_select_neck_and_shoulder_details(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        sources = (
            "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-basic.json",
            "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json",
        )
        details = ("neck-long-elegant", "collarbones-defined",
                   "shoulders-gently-sloped", "collarbones-angular")
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for source in sources:
                card = json.loads((root / source).read_text(encoding="utf-8"))
                for name in details:
                    with self.subTest(source=source, detail=name):
                        card["components"]["neck_shoulders"] = f"data/art/studio/figure/{name}.json"
                        path.write_text(json.dumps(card), encoding="utf-8")
                        with mock.patch.object(gp, "ROOT", root), \
                             mock.patch.object(pathlib.Path, "mkdir"), \
                             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                             mock.patch("builtins.print"):
                            selected = gp.generate(path, tokens_only=True)
                            gp.generate(path)
                        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                        self.assert_sections_include_selected_tokens(positive, selected, (
                            ("Neck and shoulders", "NECK_SHOULDERS"),
                        ))
                        self.assertNotIn("{{", positive + negative)

    def test_selected_neck_detail_can_supply_negative_terms(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            detail = pathlib.Path(tmp) / "detail.json"
            detail.write_text(json.dumps({
                "id": "test-neck-detail", "kind": "figure", "name": "Test neck detail",
                "compatibleStages": ["alpha"], "description": "A selected neck detail.",
                "negatives": ["distorted neck"],
            }), encoding="utf-8")
            card["components"]["neck_shoulders"] = str(detail)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("A selected neck detail", positive)
        self.assertIn("distorted neck", negative)

    def test_source_inspired_edit_pullbacks_include_environmental_film_still(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit")
        cards = (
            "background/female-edit-background-enhance.json",
            "cleanup/female-edit-cleanup-enhance.json",
            "enhance/female-edit-enhance-basic.json",
            "enhance/female-edit-enhance-plus.json",
            "enhance/female-edit-enhance-pose.json",
        )
        for card in cards:
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(folder / card)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            camera = next(line for line in positive.splitlines() if line.startswith("Camera:"))
            self.assertIn("wide environmental film still", camera)
            self.assertIn("legs", camera)
            self.assertIn("feet", camera)
            if card.endswith("enhance-pose.json"):
                self.assertNotIn("retaining the same pose", camera)
            else:
                self.assertIn("retaining the same pose", camera)
            self.assertNotIn("{{", positive + negative)

    def test_named_edit_pullbacks_keep_character_policies_and_camera_modes(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for folder, hero in (
            ("angel-primes/female/angelica", "angelica"),
            ("angel-primes/male/angelo", "angelo"),
            ("drakn-sisters/drakness", "drakness"),
        ):
            for family, variant in (("background", "background-enhance"), ("enhance", "enhance-pose")):
                card = root / f"data/art/_sets/{folder}/0_Edit/{family}/{hero}-edit-{variant}.json"
                with self.subTest(card=card), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(card)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                camera = next(line for line in positive.splitlines() if line.startswith("Camera:"))
                self.assertIn("wide environmental film still", camera)
                self.assertEqual("retaining the same pose" in camera, variant == "background-enhance")
                self.assertIn("Likeness:", positive)
                self.assertNotIn("{{", positive + negative)

    def test_edit_identity_eyes_do_not_force_extra_eye_detail_or_gaze(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = (
            "sovereign-females/female/0_Edit/enhance/female-edit-enhance-basic.json",
            "angel-primes/female/azaline/0_Edit/enhance/azaline-edit-enhance-plus.json",
        )
        for card in cards:
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(root / "data/art/_sets" / card, tokens_only=True)
                gp.generate(root / "data/art/_sets" / card)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assertIn(selected["EYE"].rstrip(".").lower(), positive.lower())
            self.assertNotIn("EYE_DETAIL", selected)
            self.assertNotIn("GAZE", selected)
            self.assertNotIn("{{", positive + negative)

    def test_selected_gesture_can_supply_negative_terms(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            gesture = pathlib.Path(tmp) / "gesture.json"
            gesture.write_text(json.dumps({
                "id": "test-gesture", "kind": "view", "name": "Test gesture",
                "compatibleStages": ["alpha"], "description": "A selected hand position.",
                "negatives": ["obscured gesture"],
            }), encoding="utf-8")
            card["components"]["gesture"] = str(gesture)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("A selected hand position", positive)
        self.assertIn("obscured gesture", negative)

    def test_gown_replacement_variant_retains_source_material_conditionally(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = female_outfit_card("gown-replace")
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(card)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("Replace the incoming outfit with a gown.", positive)
        self.assertIn("If an outfit is present, reuse its colors and fabric", positive)
        self.assertIn("without retaining its original garment design", positive)
        self.assertIn("extra clothing", negative)
        self.assertNotIn("{{", positive + negative)

    def test_silk_kiss_variant_selects_matching_gesture_and_expression(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = female_outfit_card("silk-kiss")
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(card)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("one hand near the lips in a blowing-kiss gesture", positive)
        self.assertIn("Gently purse the lips as if blowing a kiss", positive)
        self.assertNotIn("smile", positive.lower())
        self.assertIn("silk two-piece", positive.lower())
        self.assertIn("extra clothing", negative.lower())
        self.assertNotIn("{{", positive + negative)

    def test_edit_can_select_lighting_and_gaze_without_adding_a_pose_change(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/full/female-edit-full.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for lighting, gaze in (
                ("dramatic-single-source", "soft-downcast"),
                ("warm-late-day", "upward"),
                ("direct-flash", "past-camera"),
                ("soft-neutral-fill", "sidelong"),
                ("soft-overcast", "past-camera"),
                ("colored-neon", "past-camera"),
                ("water-caustics", "past-camera"),
                ("vanity-bulbs", "past-camera"),
                ("high-key", "past-camera"),
            ):
                with self.subTest(lighting=lighting, gaze=gaze):
                    card["components"]["lighting"] = f"data/art/studio/lighting/{lighting}.json"
                    card["components"]["gaze"] = f"data/art/motion/gaze/{gaze}.json"
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        selected = gp.generate(path, tokens_only=True)
                        gp.generate(path)
                    positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
                    self.assert_sections_include_selected_tokens(positive, selected, (
                        ("Lighting", "LIGHTING"), ("Gaze", "GAZE"), ("Background", "BACKGROUND"),
                    ))

    def test_edit_can_expand_canvas_without_changing_camera_angle(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/full/female-edit-full.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["components"]["camera"] = "data/art/studio/framing/canvas-expand-preserve-angle.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("preserve the incoming camera angle", positive)
        self.assertIn("newly visible areas are synthesized", positive)
        self.assertIn("keep the original scenery", positive)

    def test_edit_can_select_high_angle_framing_without_changing_pose(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/full/female-edit-full.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            card["components"]["camera"] = "data/art/studio/framing/pullback-full-environment-high-angle.json"
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
        self.assertIn("above the subject and angle it downward", positive)
        self.assertIn("surrounding scene", positive)
        self.assertIn("keep the original scenery", positive)

    def test_optional_alpha_bust_preserves_existing_reference_prompts(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/1_Alpha"
        template = root / "data/art/_templates/heroes/1_Alpha/alpha-reference-human.txt"
        previous = template.read_text(encoding="utf-8").replace(
            "?Bust: {{BUST}}\n", ""
        ).replace("?{{KEY_AFTER_BUST}}\n", "").replace(
            "?{{ORDERED_KEY_BLOCK}}", "?{{KEY_BLOCK}}"
        ).replace("?{{BUST_NEG}},\n", "")
        cards = [path for path in folder.rglob("*.json")
                 if json.loads(path.read_text(encoding="utf-8"))["template"].endswith("alpha-reference-human.txt")
                 and "bust" not in json.loads(path.read_text(encoding="utf-8")).get("components", {})]
        self.assertTrue(cards)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            old_template = pathlib.Path(tmp) / "previous-template.txt"
            old_template.write_text(previous, encoding="utf-8")
            for path in cards:
                card = json.loads(path.read_text(encoding="utf-8"))
                card["template"] = str(old_template)
                old_card = source_file(tmp, path.stem)
                old_card.write_text(json.dumps(card), encoding="utf-8")
                rendered = []
                for source in (path, old_card):
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(source)
                    rendered.append(write.call_args.args[1])
                with self.subTest(card=path.name):
                    self.assert_only_duplicate_negatives_removed(rendered[0], rendered[1])

    def test_optional_bust_does_not_change_existing_edit_prompts(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit"
        template = root / "data/art/_templates/heroes/0_Edit/edit-cleanup-human.txt"
        previous = template.read_text(encoding="utf-8").replace(
            "?Bust: {{BUST}}\n", ""
        ).replace("?{{BUST_NEG}},\n", "")
        cards = [path for path in folder.rglob("*.json")
                 if "bust" not in json.loads(path.read_text(encoding="utf-8")).get("components", {})]
        self.assertTrue(cards)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            old_template = pathlib.Path(tmp) / "previous-template.txt"
            old_template.write_text(previous, encoding="utf-8")
            for path in cards:
                card = json.loads(path.read_text(encoding="utf-8"))
                card["template"] = str(old_template)
                old_card = source_file(tmp, path.stem)
                old_card.write_text(json.dumps(card), encoding="utf-8")
                rendered = []
                for source in (path, old_card):
                    with mock.patch.object(gp, "ROOT", root), \
                         mock.patch.object(pathlib.Path, "mkdir"), \
                         mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                         mock.patch("builtins.print"):
                        gp.generate(source)
                    rendered.append(write.call_args.args[1])
                with self.subTest(card=path.name):
                    self.assert_only_duplicate_negatives_removed(rendered[0], rendered[1])

    def test_enhance_variants_select_identity_and_supported_changes(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/enhance")
        for variant in ("basic", "plus", "pose"):
            path = folder / f"female-edit-enhance-{variant}.json"
            card = json.loads((root / path).read_text(encoding="utf-8"))
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR"
            identity["art"]["palette"]["eyeColorGlamour"] = "IDENTITY_EYES"
            identity["art"]["palette"]["skinTone"] = "IDENTITY_SKIN"
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive, _ = prompt.split("negative prompt:", 1)
            self.assertEqual(gp.art_layout.family(card, "angel-primes", root), ["enhance"])
            for value in ("IDENTITY_HAIR", "IDENTITY_EYES", "IDENTITY_SKIN"):
                self.assertIn(value.lower(), positive.lower())
            labels = (
                "Pose:", "Background:", "Lighting:", "Camera:",
                "Edit the incoming image:", "Result:", "Critical details",
                "Hair:", "Bust:", "Eyes:", "Skin:", "Body:", "Likeness:",
            )
            for token in ("VIEW", "BACKGROUND", "EDIT_TASK", "RESULT", "WEARING", "LIKENESS"):
                self.assertIn(selected[token].rstrip(".").lower(), positive.lower())
            self.assertNotIn("{{", prompt)
            self.assertEqual("Expression:" in positive, variant == "pose")
            if variant == "pose":
                self.assert_sections_include_selected_tokens(positive, selected, (("Expression", "EXPRESSION"),))

    def test_full_extends_source_without_applying_character_figure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/full/female-edit-full.json")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        identity = gp.load_identity(card["heroArt"])
        identity["art"]["palette"]["hairColor"] = "IDENTITY_HAIR"
        identity["art"]["palette"]["eyeColorGlamour"] = "IDENTITY_EYES"
        identity["art"]["palette"]["skinTone"] = "IDENTITY_SKIN"
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(gp, "load_identity", return_value=identity), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        prompt = write.call_args.args[1]
        positive, negative = prompt.split("negative prompt:", 1)
        self.assertEqual(gp.art_layout.family(card, "angel-primes", root), ["full"])
        self.assertIn("Denoise ~1.0", positive)
        self.assertNotIn("Bust:", positive)
        self.assertIn("Preserve visible body proportions", positive)
        self.assertIn("Keep the original scenery", positive)
        self.assertNotIn("Remove jewelry", positive)
        self.assertIn("If only the head is visible", positive)
        self.assertIn("Preserve the incoming camera angle", positive)
        self.assertIn("Keep the incoming hairstyle", positive)
        self.assertIn("Keep the incoming eye color", positive)
        self.assertIn("Keep the incoming skin tone and tan", positive)
        self.assertIn("Continue the existing outfit into every newly revealed area", positive)
        self.assertNotIn("Gaze:", positive)
        self.assertNotIn("preserve the fabric, colors, coverage and accessories", positive.lower())
        self.assertNotIn("identity_hair", positive.lower())
        self.assertNotIn("identity_eyes", positive.lower())
        self.assertNotIn("identity_skin", positive.lower())
        self.assertIn("changed background", negative)
        self.assertNotIn("{{", prompt)

    def test_named_full_extends_without_applying_character_figure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = (
            "angel-primes/female/angelica/0_Edit/full/angelica-edit-full.json",
            "drakn-sisters/drakness/0_Edit/full/drakness-edit-full.json",
        )
        for card in cards:
            path = root / "data/art/_sets" / card
            assembly = json.loads(path.read_text(encoding="utf-8"))
            identity = gp.load_identity(assembly["heroArt"])
            frame = gp.tokens_for(identity)["FIGURE_FRAME"]
            with self.subTest(card=card), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            self.assertNotIn(frame, positive)
            self.assertNotIn("Bust:", positive)
            self.assertNotIn("Gaze:", positive)
            self.assertIn("Preserve visible body proportions", positive)

    def test_cleanup_can_omit_outfit_instructions(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["components"].pop("wearing")
        card["components"].pop("result_outfit", None)
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive = write.call_args.args[1].split("negative prompt:", 1)[0]
        self.assertNotIn("Wearing:", positive)
        self.assertNotIn("existing outfit", positive)
        self.assertNotIn("{{", positive)

    def test_pose_edits_render_selected_wearing_section(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit")
        cards = (
            folder / "pose/female-edit-pose-relaxed-three-quarter.json",
            folder / "pose/female-edit-pose-grounded-three-quarter.json",
        )
        for card in cards:
            with self.subTest(card=card), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(card, tokens_only=True)
                gp.generate(card)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            self.assertNotIn("Clothing:", positive)
            self.assert_sections_include_selected_tokens(positive, selected, (("Wearing", "WEARING"),))
            self.assertNotIn("{{", positive)

    def test_cleanup_keeps_source_appearance_instead_of_fixed_hero_colors(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json")
        hero = gp.load_identity("data/art/heroes/sovereign-females/female.json")
        for marker in ("FIRSTIDENTITY", "SECONDIDENTITY"):
            identity = copy.deepcopy(hero)
            identity["art"]["palette"]["hairColor"] = marker + "HAIR"
            identity["art"]["palette"]["eyeColorGlamour"] = marker + "EYES"
            identity["art"]["palette"]["skinTone"] = marker + "SKIN"
            with self.subTest(identity=marker), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(card)
            self.assertNotIn(marker, write.call_args.args[1])

    def test_character_edit_can_select_identity_palette_and_figure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/enhance/female-edit-enhance-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["components"]["body"] = "{{FIGURE}}"
        card["components"].pop("bust", None)
        identity = gp.load_identity(card["heroArt"])
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            for marker in ("FIRST", "SECOND"):
                selected = copy.deepcopy(identity)
                selected["art"]["palette"]["hairColor"] = marker + "_HAIR"
                selected["art"]["palette"]["eyeColorGlamour"] = marker + "_EYES"
                selected["art"]["palette"]["skinTone"] = marker + "_SKIN"
                selected["art"]["physique"] = {
                    "build": marker + "_BUILD", "legs": marker + "_LEGS",
                    "bust": marker + "_FIGURE_DETAIL",
                }
                with self.subTest(identity=marker), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(gp, "load_identity", return_value=selected), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(path)
                positive = write.call_args.args[1].split("negative prompt:", 1)[0].upper()
                for detail in ("HAIR", "EYES", "SKIN", "BUILD", "LEGS", "FIGURE_DETAIL"):
                    self.assertIn(marker + "_" + detail, positive)
                self.assertNotIn(("SECOND" if marker == "FIRST" else "FIRST") + "_", positive)
                self.assertNotIn("RUNWAY MODEL PROPORTIONS", positive)
                self.assertNotIn("{{", positive)

    def test_cleanup_renders_selected_negatives_without_duplicates(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = pathlib.Path("data/art/_sets/sovereign-females/female/0_Edit/cleanup")
        for name in ("cleanup-basic", "cleanup-enhance"):
            card = folder / f"female-edit-{name}.json"
            with self.subTest(variant=name), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(card, tokens_only=True)
                gp.generate(card)
            _, negative = write.call_args.args[1].split("negative prompt:", 1)
            terms = [term.strip().lower().rstrip(".") for term in negative.replace("\n", " ").split(",") if term.strip()]
            self.assertEqual(len(terms), len(set(terms)))
            for name in ("EDIT_TASK_NEG", "RESULT_NEG", "LIKENESS_NEG", "WEARING_NEG"):
                for term in selected.get(name, "").split(","):
                    if term.strip():
                        self.assertIn(term.strip().lower().rstrip("."), terms)

    def test_cleanup_can_select_independent_lighting_and_skin_pieces(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            fixture = pathlib.Path(tmp)
            for slot, description in (("lighting", "A different lighting selection."),
                                      ("skin_edit", "Preserve the source skin tone."),
                                      ("likeness", "Keep the original facial likeness.")):
                piece = fixture / f"{slot}.json"
                piece.write_text(json.dumps({"id": slot, "kind": "edit", "name": slot,
                                             "compatibleStages": ["edit"], "description": description}), encoding="utf-8")
                card["components"][slot] = str(piece)
            card_path = source_file(fixture)
            card_path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(card_path)
            prompt = write.call_args.args[1]
        self.assertIn("Lighting: A different lighting selection.", prompt)
        self.assertIn("Skin: Preserve the source skin tone.", prompt)
        self.assertIn("Background: Keep the original scenery", prompt)
        self.assertNotIn("slightly increase the tan", prompt)

    def test_subtle_rim_lighting_keeps_selected_scenery(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["components"]["lighting"] = "data/art/studio/lighting/subtle-rim.json"
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertIn("Lighting: Subtle rim lighting outlines the subject's silhouette.", positive)
        self.assertIn("Background: Keep the original scenery", positive)
        self.assertIn("changed background", negative)

    def test_cleanup_background_selection_replaces_its_negative(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        card["components"]["background"] = "data/art/backgrounds/studio/grey-even.json"
        with tempfile.TemporaryDirectory() as tmp:
            card_path = source_file(tmp)
            card_path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(card_path)
            prompt = write.call_args.args[1]
        positive, negative = prompt.split("negative prompt:", 1)
        self.assertIn("plain neutral light-grey seamless studio backdrop", positive)
        self.assertNotIn("changed background", negative)
        self.assertIn("busy background", negative)

    def test_edit_and_prime_wearing_selection_controls_outfit_and_negatives(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = (
            root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-basic.json",
            root / "data/art/_sets/sovereign-females/female/1_Alpha/4_Outfits/source/relaxed/female-alpha-outfit-relaxed.json",
        )
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            fixture = pathlib.Path(tmp)
            for source in cards:
                card = json.loads(source.read_text(encoding="utf-8"))
                for piece, expected, negative in (
                    ("data/art/edits/policies/clothing-preserve.json", "same outfit", True),
                    ("data/art/reference/wardrobe/existing-fitted.json", "fitted silhouette", False),
                ):
                    with self.subTest(stage=card["stage"], piece=piece):
                        card["components"]["wearing"] = piece
                        path = source_file(fixture)
                        path.write_text(json.dumps(card), encoding="utf-8")
                        with mock.patch.object(gp, "ROOT", root), \
                             mock.patch.object(pathlib.Path, "mkdir"), \
                             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                             mock.patch("builtins.print"):
                            gp.generate(path)
                        positive, negatives = write.call_args.args[1].split("negative prompt:", 1)
                        self.assertIn(expected, positive)
                        self.assertEqual("changed clothing" in negatives, negative)

    def test_legacy_outfit_slots_remain_usable_with_wearing_templates(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/1_Alpha/4_Outfits/source/relaxed/female-alpha-outfit-relaxed.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        wearing = card["components"].pop("wearing")
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            path = source_file(tmp)
            for slot in ("clothing_policy", "clothing"):
                with self.subTest(slot=slot):
                    card["components"][slot] = wearing
                    path.write_text(json.dumps(card), encoding="utf-8")
                    with mock.patch.object(gp, "ROOT", root):
                        tokens = gp.generate(path, tokens_only=True)
                    self.assertIn("same outfit", tokens["WEARING"])
                    self.assertIn("changed clothing", tokens["WEARING_NEG"])
                    del card["components"][slot]
            card["components"].update({"clothing": wearing, "clothing_policy": wearing})
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 self.assertRaisesRegex(SystemExit, "multiple legacy outfit slots"):
                gp.generate(path, tokens_only=True)
            card["components"].pop("clothing")
            card["components"]["wearing"] = "data/art/reference/wardrobe/existing-fitted.json"
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root):
                tokens = gp.generate(path, tokens_only=True)
            self.assertIn("fitted silhouette", tokens["WEARING"])
            self.assertNotIn("changed clothing", tokens["WEARING_NEG"])

    def test_outfit_variants_reuse_preservation_controls_in_the_correct_stage(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = [root / female_outfit_card(name) for name in ("grounded", "relaxed")]
        for path in cards:
            card = json.loads(path.read_text(encoding="utf-8"))
            tokens = gp.generate(path.relative_to(root).as_posix(), tokens_only=True)
            self.assertEqual(card["stage"], "alpha")
            self.assertEqual(gp.art_layout.card_dirs(card, "sovereign-females", root)[:2], ["1_Alpha", "4_Outfits"])
            self.assertIn("same outfit", tokens["WEARING"])
            self.assertIn("recognizable face", tokens["LIKENESS"])
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path.relative_to(root).as_posix())
            prompt = write.call_args.args[1]
            positive, negative = prompt.split("negative prompt:", 1)
            labels = ("Pose:", "Background:", "Lighting:", "Camera:",
                      "Edit the incoming image:", "Result:", "Body:",
                      "Likeness:", "Wearing:", "Hair:")
            for label in labels:
                self.assertIn(label, positive)
            self.assertIn("same outfit", positive)
            self.assertIn("recognizable face", positive)
            self.assertNotIn("Bust:", positive)
            self.assertIn("changed clothing", negative)
            self.assertIn("changed eye color", negative)
            self.assertIn("changed hair", negative)
            self.assertNotIn("{{", prompt)

    def test_source_inspired_outfits_render_selected_footwear_without_forcing_leg_exposure(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        variants = (
            "celestial-covered", "celestial-covered-hair-touch",
            "gown", "gown-source-fabric-and-colors", "gown-replace",
            "halter", "halter-source-fabric-and-colors", "silk", "silk-kiss",
            "silk-crouch", "two-piece-source-fabric-and-colors", "source-three-quarter",
        )
        for variant in variants:
            path = female_outfit_card(variant)
            with self.subTest(variant=variant), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive, negative = write.call_args.args[1].split("negative prompt:", 1)
            self.assert_sections_include_selected_tokens(positive, selected, (("Footwear", "LEGS_FEET"),))
            self.assertNotIn("bare legs", positive.lower())
            self.assertNotIn("no footwear", negative.lower())
            self.assertNotIn("{{", positive + negative)

    def test_outfit_source_variants_render_distinct_views_and_garments(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for name in ("source-three-quarter", "gown", "halter", "silk"):
            path = female_outfit_card(name)
            card = json.loads((root / path).read_text(encoding="utf-8"))
            with self.subTest(variant=name), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive = prompt.split("negative prompt:", 1)[0]
            expected_family = {"gown": ["outfits", "gowns"], "halter": ["outfits", "dresses"],
                               "silk": ["outfits", "sets"]}.get(name, ["outfits"])
            self.assertEqual(gp.art_layout.family(card, "angel-primes", root), expected_family)
            self.assert_sections_include_selected_tokens(positive, selected, (
                ("Pose", "VIEW"), ("Wearing", "WEARING"),
            ))
            self.assertIn("Bust:", positive)
            self.assertNotIn("{{", prompt)
            if name != "source-three-quarter":
                self.assertIn("existing colors", positive)
                self.assertNotIn("changed clothing", prompt.lower())
                self.assertIn("extra clothing", prompt.split("negative prompt:", 1)[1].lower())
            if name in ("halter", "silk"):
                self.assertNotIn("standing a-pose", positive.lower())

    def test_new_studio_outfits_select_reusable_garments_and_replacement(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for folder, name in (("costumes", "cowgirl"), ("robes", "robe"), ("sets", "yoga")):
            for suffix in ("", "-3qr", "-3qg", "-crouch"):
                path = root / female_outfit_card(f"{name}{suffix}")
                self.assertEqual(path.parent.parent.name, folder)
                card = json.loads(path.read_text(encoding="utf-8"))
                with self.subTest(path=path), \
                     mock.patch.object(gp, "ROOT", root), \
                     mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    selected = gp.generate(path, tokens_only=True)
                    gp.generate(path)
                positive, negative = write.call_args.args[1].split("negative prompt:", 1)
                self.assertEqual(gp.art_layout.family(card, "sovereign-females", root), ["outfits", folder])
                self.assert_sections_include_selected_tokens(positive, selected, (
                    ("Pose", "VIEW"), ("Wearing", "WEARING"), ("Likeness", "LIKENESS"),
                ))
                self.assertIn(selected["EDIT_TASK"].rstrip("."), positive)
                self.assertNotIn("{{", positive + negative)

    def test_source_inspired_alpha_variants_render_hair_camera_and_eyes(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        base = pathlib.Path("data/art/_sets/sovereign-females/female/1_Alpha")
        paths = [base / "1_Prime/female-alpha-prime.json"]
        paths.extend(female_outfit_card(name) for name in (
            "source-apose", "source-three-quarter", "gown", "gown-source-fabric-and-colors",
            "halter", "halter-source-fabric-and-colors", "silk", "two-piece-source-fabric-and-colors",
            "silk-crouch", "celestial-covered", "celestial-covered-hair-touch",
            "silk-kiss", "gown-replace",
        ))
        for path in paths:
            with self.subTest(path=path), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                selected = gp.generate(path, tokens_only=True)
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            self.assert_sections_include_selected_tokens(positive, selected, (
                ("Hair", "HAIR_POLICY"), ("Camera", "CAMERA"), ("Eyes", "EYE_DETAIL"),
            ))

    def test_outfit_pose_variants_preserve_source_pose_distinctions(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for name, details in (
            ("source-three-quarter", ("three-quarter", "upper torso toward the camera", "toes", "heel slightly raised")),
            ("gown", ("hip to the side", "one hand on the hip", "gesture toward the camera")),
            ("gown-source-fabric-and-colors", ("hip to the side", "gesture toward the camera")),
            ("halter", ("relaxed stride", "step the other forward", "fingers apart")),
            ("halter-source-fabric-and-colors", ("relaxed stride", "fingers apart")),
            ("silk", ("one hand on the lower thigh", "raise the other near the face")),
            ("two-piece-source-fabric-and-colors", ("one hand on the lower thigh", "raise the other near the face")),
        ):
            path = female_outfit_card(name)
            with self.subTest(variant=name), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0].lower()
            for detail in details:
                self.assertIn(detail, positive)

    def test_covered_celestial_adaptation_preserves_supported_source_cues(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = female_outfit_card("celestial-covered")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        self.assertEqual(gp.art_layout.family(card, "angel-primes", root), ["outfits", "celestial", "covered"])
        for cue in ("both hands on the hips", "foot lifted", "Replace the incoming outfit completely",
                    "Do not retain details of the previous garments", "covered celestial-inspired ensemble",
                    "existing colors", "polished metallic fabric", "high-heeled shoes"):
            self.assertIn(cue, positive)
        self.assertIn("extra clothing", negative)
        self.assertNotIn("changed clothing", negative)
        self.assertNotIn("{{", positive)

    def test_silk_crouch_adapts_pose_and_source_color_outfit(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = female_outfit_card("silk-crouch")
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        for cue in ("relaxed crouch", "one heel raised", "one hand on the knee",
                    "other on the hip", "silk two-piece outfit", "existing colors", "high-heeled shoes"):
            self.assertIn(cue, positive)
        self.assertIn("extra clothing", negative)
        self.assertNotIn("changed clothing", negative)
        self.assertNotIn("{{", positive)

    def test_covered_celestial_hair_touch_keeps_distinct_pose(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = female_outfit_card("celestial-covered-hair-touch")
        with mock.patch.object(gp, "ROOT", root), \
             mock.patch.object(pathlib.Path, "mkdir"), \
             mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
             mock.patch("builtins.print"):
            gp.generate(path)
        positive, negative = write.call_args.args[1].split("negative prompt:", 1)
        for cue in ("toes on the floor", "heel slightly raised", "one hand on the hip",
                    "touch the hair", "Replace the incoming outfit completely",
                    "Do not retain details of the previous garments", "covered celestial-inspired ensemble", "existing colors"):
            self.assertIn(cue, positive)
        self.assertNotIn("foot lifted", positive)
        self.assertIn("extra clothing", negative)

    def test_source_inspired_outfits_include_selected_identity_details(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for name in (
            "gown", "gown-source-fabric-and-colors", "halter",
            "halter-source-fabric-and-colors", "silk", "source-apose",
            "source-three-quarter", "two-piece-source-fabric-and-colors",
        ):
            path = female_outfit_card(name)
            with self.subTest(variant=name), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive = write.call_args.args[1].split("negative prompt:", 1)[0]
            for label in ("Critical details", "Hair:", "Bust:", "Eyes:", "Skin:", "Body:", "Wearing:"):
                self.assertIn(label, positive)
            self.assertNotIn("{{", positive)

    def test_outfit_fabric_variants_preserve_source_material_without_forcing_silk(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        for name, garment in (
            ("gown", "gown"),
            ("halter", "halter dress"),
            ("two-piece", "two-piece outfit"),
        ):
            path = female_outfit_card(f"{name}-source-fabric-and-colors")
            with self.subTest(variant=name), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive = prompt.split("negative prompt:", 1)[0].lower()
            self.assertIn(garment, positive)
            self.assertIn("fabric or material", positive)
            self.assertIn("colors", positive)
            self.assertNotIn("silk", positive)
            self.assertNotIn("changed clothing", prompt.lower())
            self.assertIn("extra clothing", prompt.split("negative prompt:", 1)[1].lower())
            self.assertNotIn("{{", prompt)

    def test_outfit_source_apose_selects_appearance_and_preserves_outfit(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = pathlib.Path("data/art/_sets/sovereign-females/female/1_Alpha/4_Outfits/source/apose/female-alpha-outfit-source-apose.json")
        card = json.loads((root / path).read_text(encoding="utf-8"))
        with mock.patch.object(gp, "ROOT", root):
            generic = gp.generate(path, tokens_only=True)
        for label in ("Hair:", "Eyes:", "Skin:"):
            self.assertIn(label, generic["KEY_BLOCK"])
        self.assertGreaterEqual(generic["KEY_BLOCK"].lower().count("reference image"), 3)
        for marker in ("FIRST", "SECOND"):
            identity = gp.load_identity(card["heroArt"])
            identity["art"]["palette"]["hairColor"] = f"{marker}_HAIR"
            identity["art"]["palette"]["eyeColorGlamour"] = f"{marker}_EYES"
            identity["art"]["palette"]["skinTone"] = f"{marker}_SKIN"
            with self.subTest(identity=marker), \
                 mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(gp, "load_identity", return_value=identity), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            prompt = write.call_args.args[1]
            positive, negative = prompt.split("negative prompt:", 1)
            labels = (
                "Pose:", "Background:", "Lighting:", "Camera:",
                "Edit the incoming image:", "Result:", "Critical details",
                "Body:", "Likeness:", "Wearing:", "Footwear:",
            )
            for label in labels:
                self.assertIn(label, positive)
            for value in (f"{marker}_HAIR", f"{marker}_EYES", f"{marker}_SKIN"):
                self.assertIn(value.lower(), positive.lower())
            self.assertIn("replace the incoming pose", positive)
            self.assertIn("head facing the camera squarely", positive.lower())
            self.assertNotIn("same overall pose", positive)
            self.assertIn("Remove jewelry", positive)
            self.assertIn("Keep the existing outfit", positive)
            self.assertIn("high-heeled shoes", positive)
            self.assertIn("changed clothing", negative)
            self.assertNotIn("{{", prompt)

    def test_reference_edit_cards_resolve_policies_without_fixed_identity(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = sorted((root / "data/art/_sets/sovereign-females/female/0_Edit").rglob("*.json"))
        self.assertGreaterEqual(len(cards), 6)
        for path in cards:
            card = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(card=card["artId"]):
                tokens = gp.generate(path.relative_to(root).as_posix(), tokens_only=True)
                template = (root / card["template"]).read_text(encoding="utf-8")
                required = set(re.findall(r"{{(\w+)}}", gp.apply_optional_lines(template, tokens)))
                self.assertEqual(required - tokens.keys(), set())
                self.assertEqual(tokens["DENOISE"], card.get("denoise", gp.DENOISE_LINE.search(template).group(1)))
                self.assertEqual(card["heroArt"], "data/art/heroes/sovereign-females/female.json")
                if path.parent.name in ("deluxe", "pose"):
                    self.assertTrue(tokens["LIKENESS"])
                    self.assertTrue(tokens["VIEW"])
                    if not card["artId"].endswith("-custom"):
                        self.assertTrue(tokens["BODY"])
                        self.assertTrue(tokens["WEARING"])

    def test_three_quarter_poses_are_distinct_and_not_locked_to_a_pose(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        folder = root / "data/art/_sets/sovereign-females/female/0_Edit/pose"
        resolved = {}
        for path in folder.glob("*.json"):
            card = json.loads(path.read_text(encoding="utf-8"))
            tokens = gp.generate(path.relative_to(root).as_posix(), tokens_only=True)
            resolved[card["artId"]] = tokens["VIEW"]
            self.assertNotIn("same A-pose", tokens["VIEW"])
        self.assertNotEqual(resolved["female-edit-pose-relaxed-three-quarter"],
                            resolved["female-edit-pose-grounded-three-quarter"])

    def test_generic_edit_pilot_fills_every_template_token(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        card_path = "data/art/_sets/sovereign-females/female/0_Edit/cleanup/female-edit-cleanup-basic.json"
        with mock.patch.object(gp, "ROOT", root):
            card = json.loads((root / card_path).read_text(encoding="utf-8"))
            tokens = gp.generate(card_path, tokens_only=True)
            template = (root / card["template"]).read_text(encoding="utf-8")

        required = set(re.findall(r"{{(\w+)}}", gp.apply_optional_lines(template, tokens)))
        self.assertEqual(required - tokens.keys(), set())
        self.assertTrue(tokens["EDIT_TASK_NEG"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
