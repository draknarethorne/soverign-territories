#!/usr/bin/env python3
"""Tests for the homes, the accepts rule and the guards of comfy_workflows.py, run against throwaway workspaces (nothing real is touched).

They pin down what must never regress: a set with no home workspace stops a deploy instead of landing somewhere else, a workspace that neither homes nor accepts a set
is refused, planned or missing workspaces are skipped, custom workflows (every zz_ folder) are never replaced, moved or removed, cleanup only
removes what a workspace is not home for and only when the home workspace has an identical copy, and empty folders are pruned (never the zz_ ones).

Run: python tools/workflows/test_comfy_workflows.py
"""
import contextlib
import copy
import datetime
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comfy_workflows as cw  # noqa: E402
import gen_prompt as gp  # noqa: E402
import prune_backups  # noqa: E402
import sync_inputs  # noqa: E402
import workflow_images  # noqa: E402

SUBPATH = "ComfyUI/user/default/workflows"
MASTER = {"nodes": [], "id": "master"}
PROMPT_TEXT = "=== x ===\n\nprompt:\n\nhello\n\n----------\nnegative prompt:\n\nbad\n"


def source_world(case, sources, prompts=True):
    """A throwaway repository for the source-driven index: each source (relative to data/art/_sets unless it starts with data/) gets
    an empty JSON file and, unless prompts is False, its flat generated prompt. cw.SOURCES and cw.PROMPTS point at it."""
    tmp = pathlib.Path(tempfile.mkdtemp(dir=cw.ROOT / "tmp"))
    case.addCleanup(shutil.rmtree, tmp, True)
    for rel in sources:
        source = tmp / (rel if rel.startswith("data/") else f"data/art/_sets/{rel}")
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("{}", encoding="utf-8")
        if prompts:
            prompt = tmp / cw.source_naming.parse(source).prompt_path
            prompt.parent.mkdir(parents=True, exist_ok=True)
            prompt.write_text(PROMPT_TEXT, encoding="utf-8")
    for name, value in (("SOURCES", tmp), ("PROMPTS", tmp / "prompts")):
        patch = mock.patch.object(cw, name, value)
        patch.start()
        case.addCleanup(patch.stop)
    return tmp


def setUpModule():
    environment = mock.patch.dict(os.environ)
    environment.start()
    unittest.addModuleCleanup(environment.stop)
    for name in cw.CONFIG_ROOT_OVERRIDES:
        os.environ.pop(name, None)
    machine = mock.patch.object(cw.machine_tuning, "LOCAL", cw.ROOT / "tmp" / "no-machine-tuning.local.json")
    machine.start()
    unittest.addModuleCleanup(machine.stop)


class CustomPolicyWorkflowTests(unittest.TestCase):
    def test_populated_policies_reach_qwen_widgets(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        source = root / "data/art/_sets/sovereign-females/female/0_Edit/background/female-edit-background-custom.json"
        card = json.loads(source.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=root / "tmp") as tmp:
            for slot in ("result", "lighting"):
                policy = json.loads((root / card["components"]["custom_" + slot]).read_text(encoding="utf-8"))
                policy["description"] = f"Custom {slot} instruction."
                policy["negatives"] = [f"unwanted {slot}"]
                path = pathlib.Path(tmp) / (slot + ".json")
                path.write_text(json.dumps(policy), encoding="utf-8")
                card["components"]["custom_" + slot] = str(path)
            path = pathlib.Path(tmp, "data/art/_sets/sovereign-females/female/0_Edit/background", source.name)
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(card), encoding="utf-8")
            with mock.patch.object(gp, "ROOT", root), \
                 mock.patch.object(pathlib.Path, "mkdir"), \
                 mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                 mock.patch("builtins.print"):
                gp.generate(path)
            positive, negative = cw.split_prompt(write.call_args.args[1])
        wf = cw.read_wf(root / "workflows/sovereign-females/Female/Female_Qwen_Edit_Background_Custom.json")
        prefix = cw.get_values(wf)[2]
        cw.patch_wf(wf, positive, negative, prefix)
        actual_positive, actual_negative, actual_prefix = cw.get_values(wf)
        self.assertEqual((actual_positive, actual_negative, actual_prefix), (positive, negative, prefix))
        for slot in ("result", "lighting"):
            self.assertIn(f"Custom {slot} instruction.", actual_positive)
            self.assertIn(f"unwanted {slot}", actual_negative)


class SceneBackgroundOrderTests(unittest.TestCase):
    def test_legacy_scene_and_showcase_templates_put_background_before_details(self):
        root = pathlib.Path(__file__).resolve().parents[2] / "data/art/_templates/heroes"
        templates = {
            "4_Wardrobe/showcase-human.txt": False,
            "4_Wardrobe/showcase-photo-human.txt": True,
            "5_Scenes/scene-minimal-human.txt": True,
            "5_Scenes/scene-staged-human.txt": True,
            "5_Scenes/scene-complete-human.txt": True,
        }
        for name, has_realm in templates.items():
            with self.subTest(template=name):
                positive = (root / name).read_text(encoding="utf-8").split("negative prompt:", 1)[0]
                background = positive.index("{{BACKGROUND}}")
                self.assertEqual(positive.count("{{BACKGROUND}}"), 1)
                self.assertLess(background, positive.index("{{KEY_BLOCK}}"))
                if "{{KEEP_LINE}}" in positive:
                    self.assertLess(positive.index("{{KEEP_LINE}}"), background)
                if has_realm:
                    self.assertEqual(positive.count("{{REALM}}"), 1)
                    self.assertLess(background, positive.index("{{REALM}}"))
                    self.assertLess(positive.index("{{REALM}}"), positive.index("{{KEY_BLOCK}}"))

    def test_generated_scenes_keep_background_and_realm_early_for_both_engines(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        cards = {
            "Signature": root / "data/art/_sets/drakn-sisters/drakness/5_Scenes/signature/drakness-scene-signature.json",
            "Modern_Rooftop": root / "data/art/_sets/drakn-sisters/drakness/5_Scenes/modern/drakness-scene-modern-rooftop.json",
        }
        for name, card in cards.items():
            with self.subTest(scene=name):
                tokens = gp.generate(card, tokens_only=True)
                with mock.patch.object(pathlib.Path, "mkdir"), \
                     mock.patch.object(pathlib.Path, "write_text", autospec=True) as write, \
                     mock.patch("builtins.print"):
                    gp.generate(card)
                positive, _ = cw.split_prompt(write.call_args.args[1])
                for engine in ("qwen", "firered"):
                    item = {"engine": engine, "stage": "scene", "stem": f"Drakness_Scene_{name}"}
                    result = cw.engine_prompt(cw.load_cfg(), item, positive)
                    with self.subTest(engine=engine):
                        self.assertEqual(result.count(tokens["BACKGROUND"]), 1)
                        self.assertEqual(result.count(tokens["REALM"]), 1)
                        self.assertLess(result.index(tokens["KEEP_LINE"]), result.index(tokens["BACKGROUND"]))
                        self.assertLess(result.index(tokens["BACKGROUND"]), result.index(tokens["REALM"]))
                        self.assertLess(result.index(tokens["REALM"]), result.index(tokens["WEARING"]))


class World:
    """Heroes Alice (set-a: homes A-Home and Alice-Own), Bob (set-b: B-Home), Cleo (set-orphan: no home), Dana (set-planned: Planned workspace, status planned)
    and Eve (set-ghost: Ghost, active but not installed). Series accepts set-a on request, Brand accepts any set, Guest accepts nothing."""

    HEROES = {"Alice": "set-a", "Bob": "set-b", "Cleo": "set-orphan", "Dana": "set-planned", "Eve": "set-ghost"}

    def __enter__(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.cfg = copy.deepcopy(cw.load_cfg())
        self.cfg.update({
            "installsRoot": str(self.tmp / "installs"),
            "workflowsSubpath": SUBPATH,
            "stageTemplates": "ST?_*.json",
            "workspaces": {
                "A-Home": {"status": "active", "role": "x"},
                "Alice-Own": {"status": "active", "role": "x"},
                "B-Home": {"status": "active", "role": "x"},
                "Series": {"status": "active", "role": "x", "accepts": ["set-a"]},
                "Brand": {"status": "active", "role": "x", "templates": True, "accepts": ["*"]},
                "Guest": {"status": "active", "role": "x"},
                "Planned": {"status": "planned", "role": "x"},
                "Ghost": {"status": "active", "role": "x"},
            },
            "homes": [
                {"groups": ["set-a"], "workspace": "A-Home"},
                {"groups": ["set-a"], "heroes": ["Alice"], "workspace": "Alice-Own"},
                {"groups": ["set-b"], "workspace": "B-Home"},
                {"groups": ["set-planned"], "workspace": "Planned"},
                {"groups": ["set-ghost"], "workspace": "Ghost"},
            ],
        })
        self.cfg["paths"].update({
            "productionRoot": str(self.tmp / "production"),
            "sandboxWorkingRoot": str(self.tmp / "sandbox" / "Working"),
            "modelCacheRoot": str(self.tmp / "models"),
            "inputsRoot": str(self.tmp / "inputs"),
            "outputRoot": str(self.tmp / "outputs"),
        })
        self.cfg["sharedInput"] = str(self.tmp / "shared-input")
        self.cfg["sharedOutput"] = str(self.tmp / "shared-output")
        for ws in self.cfg["workspaces"]:
            if ws != "Ghost":
                self.dir(ws).mkdir(parents=True)
        self.masters = {}
        self.sources = {}
        self.real_source_of = cw.source_of
        self.cfg["storageRoots"]["backup"] = "_backup"
        self.patches = [
            mock.patch.object(cw, "load_cfg", lambda: self.cfg),
            mock.patch.object(cw, "hero_groups", lambda: dict(self.HEROES)),
            mock.patch.object(cw, "repo_files", lambda cfg: dict(self.masters)),
            mock.patch.object(cw, "WF", self.repo),
            mock.patch.object(cw, "source_of", self.source_of),
        ]
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def dir(self, ws):
        return self.tmp / "installs" / ws / SUBPATH

    def master(self, name, content=None):
        hero = name.split("_", 1)[0]
        path = self.repo / self.HEROES[hero] / hero / name
        cw.write_wf(path, content or MASTER)
        self.masters[name] = (self.HEROES[hero], hero, path)
        # A fixture master stands in for a source JSON: its source folders are the folders its Save prefix names (fixtures use no subsection).
        prefix = next((n["widgets_values"][0] for n in (content or MASTER)["nodes"] if n.get("type") == "SaveImage"), "")
        dirs = tuple(prefix.split("/")[2:-1])
        self.sources[name[:-5]] = cw.source_naming.SourceName("art", self.HEROES[hero], None, hero, dirs, hero.lower())

    def source_of(self, name):
        stem = name
        stem = stem[:-5] if stem.endswith(".json") else stem
        return self.sources.get(stem) or self.real_source_of(name)

    def put(self, ws, rel, content=None):
        path = self.dir(ws) / rel
        cw.write_wf(path, content or MASTER)
        return path

    def run(self, *argv):
        out = io.StringIO()
        code = None
        argv = list(argv)
        if argv and argv[0] in cw.WRITES and "--dry-run" not in argv and "--apply" not in argv and "--preview" not in argv:
            argv.append("--apply")  # the commands preview unless --apply; these tests are about what they do when applying
        argv = [a for a in argv if a != "--preview"]
        with contextlib.redirect_stdout(out):
            try:
                cw.main(list(argv))
            except SystemExit as e:
                code = e.code
        return out.getvalue(), code

    def names(self, ws):
        return sorted(p.name for p in self.dir(ws).rglob("*.json"))

    def folders(self, ws):
        return sorted(p.relative_to(self.dir(ws)).as_posix() for p in self.dir(ws).rglob("*") if p.is_dir())


class StorageRootTests(unittest.TestCase):
    def test_workflow_fixtures_ignore_machine_root_overrides(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            installs = root / "machine-installs"
            for name in ("A-Home", "Alice-Own"):
                (installs / name / SUBPATH).mkdir(parents=True)
            env = os.environ.copy()
            env.update({name: str(root / name) for name in cw.CONFIG_ROOT_OVERRIDES})
            env["SOVEREIGN_TERRITORIES_INSTALLS_ROOT"] = str(installs)
            scripts = (
                (__file__, "RoutingTests.test_default_deploy_goes_to_every_home_only"),
                (str(pathlib.Path(__file__).with_name("test_cli_surface.py")),
                 "PreviewByDefaultTests.test_pull_and_deploy_preview_unless_apply"),
            )
            for script, test in scripts:
                with self.subTest(script=script):
                    result = subprocess.run(
                        [sys.executable, script, test], env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(list(installs.rglob("*.json")), [])

    def test_storage_output_paths_are_relative_to_configured_root_and_refuse_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            cfg = {"storageRoots": {"reports": "operations/reports"}}
            reports = root / "operations" / "reports"
            for output in ("library", reports / "custom" / "page.html"):
                expected = reports / output if not pathlib.Path(output).is_absolute() else output
                self.assertEqual(cw.storage_output_path(cfg, "reports", output, root), expected)
            for output in ("../outside", root / "Various" / "gallery",
                           reports / ".." / "reports" / "page.html", root / "operations" / "reports-other"):
                with self.subTest(output=output), self.assertRaises(ValueError):
                    cw.storage_output_path(cfg, "reports", output, root)
            self.assertFalse(reports.exists())

    def test_storage_output_paths_refuse_reparse_points_even_inside_reports(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            output = root / "_reports" / "linked" / "page.html"
            real = cw.is_reparse_point
            with mock.patch.object(cw, "is_reparse_point",
                                   side_effect=lambda path: path == output.parent or real(path)):
                with self.assertRaisesRegex(ValueError, "reparse point"):
                    cw.storage_output_path({}, "reports", output, root)

    def test_workspace_config_matches_versioned_schema(self):
        config = cw.load_cfg()
        self.assertEqual(config["schemaVersion"], 1)
        invalid = dict(config)
        invalid["storageRoots"] = {
            key: value for key, value in config["storageRoots"].items() if key != "backup"
        }
        with self.assertRaisesRegex(ValueError, "storageRoots"):
            cw.validate_config(invalid)
        invalid = dict(config)
        invalid["workflowsSubpath"] = "../outside"
        with self.assertRaisesRegex(ValueError, "contained relative path"):
            cw.validate_config(invalid)
        invalid["workflowsSubpath"] = "C:outside"
        with self.assertRaisesRegex(ValueError, "contained relative path"):
            cw.validate_config(invalid)
        invalid = copy.deepcopy(config)
        invalid["paths"]["outputRoot"] = invalid["paths"]["inputsRoot"]
        with self.assertRaisesRegex(ValueError, "inputsRoot and outputRoot must not overlap"):
            cw.validate_config(invalid)
        invalid = copy.deepcopy(config)
        invalid["sharedOutput"] = invalid["paths"]["productionRoot"]
        with self.assertRaisesRegex(ValueError, "sharedOutput must not overlap productionRoot"):
            cw.validate_config(invalid)

    def test_environment_root_overrides_and_model_cache_expansion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            cfg = {"paths": {
                "productionRoot": "B:/production",
                "sandboxWorkingRoot": "B:/sandbox/Working",
                "modelCacheRoot": "%LOCALAPPDATA%/sovereign-territories",
            }}
            with mock.patch.dict(os.environ, {
                "SOVEREIGN_TERRITORIES_PRODUCTION_ROOT": str(root / "production"),
                "SOVEREIGN_TERRITORIES_SANDBOX_WORKING_ROOT": str(root / "sandbox" / "Working"),
                "SOVEREIGN_TERRITORIES_MODEL_CACHE_ROOT": str(root / "models"),
            }):
                self.assertEqual(cw.production_root(cfg), root / "production")
                self.assertEqual(cw.sandbox_work_root(cfg), root / "sandbox" / "Working")
                self.assertEqual(cw.model_cache_root(cfg), root / "models")
            with mock.patch.dict(os.environ, {
                "LOCALAPPDATA": str(root / "local"),
                "SOVEREIGN_TERRITORIES_MODEL_CACHE_ROOT": "",
            }, clear=False):
                self.assertEqual(
                    cw.model_cache_root({"paths": {"modelCacheRoot": "%LOCALAPPDATA%/sovereign-territories"}}),
                    root / "local" / "sovereign-territories",
                )
            config = cw.load_cfg()
            overrides = {
                "SOVEREIGN_TERRITORIES_INSTALLS_ROOT": str(root / "installs"),
                "SOVEREIGN_TERRITORIES_INPUTS_ROOT": str(root / "inputs"),
                "SOVEREIGN_TERRITORIES_OUTPUT_ROOT": str(root / "outputs"),
                "SOVEREIGN_TERRITORIES_SHARED_INPUT_ROOT": str(root / "shared-input"),
                "SOVEREIGN_TERRITORIES_SHARED_OUTPUT_ROOT": str(root / "shared-output"),
            }
            with mock.patch.dict(os.environ, overrides):
                self.assertEqual(cw.installs_root(config), root / "installs")
                self.assertEqual(cw.comfy_input_root(config), root / "inputs")
                self.assertEqual(cw.comfy_output_root(config), root / "outputs")
                self.assertEqual(cw.shared_input_root(config), root / "shared-input")
                self.assertEqual(cw.shared_output_root(config), root / "shared-output")
            with self.assertRaisesRegex(ValueError, "must be absolute"):
                cw.install_dir(config, "Sovereign Females", root="relative/installs")

    def test_configured_environment_roots_must_be_absolute(self):
        with self.assertRaisesRegex(ValueError, "must be absolute"):
            cw.production_root({"paths": {"productionRoot": "relative/production"}})
        with self.assertRaisesRegex(ValueError, "unset environment variable"):
            cw.model_cache_root({"paths": {"modelCacheRoot": "%MISSING_MODEL_ROOT%/models"}})

    def test_current_library_names_the_active_library_beneath_production_root(self):
        universes = pathlib.Path(tempfile.gettempdir()) / "Sovereign Territories Universes"
        config = {"paths": {"productionRoot": str(universes), "currentLibrary": "lib-01"}}
        with mock.patch.dict(os.environ, {"SOVEREIGN_TERRITORIES_PRODUCTION_ROOT": ""}):
            self.assertEqual(cw.production_root(config), universes / "lib-01")
            for bad in ("", "a/b", "a\\b", "..", "_retired-receipts", ".hidden", "x.universe-source", "C:x"):
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "currentLibrary"):
                    cw.production_root({"paths": {"productionRoot": str(universes), "currentLibrary": bad}})
        with mock.patch.dict(os.environ, {"SOVEREIGN_TERRITORIES_PRODUCTION_ROOT": str(universes / "other")}):
            self.assertEqual(cw.production_root(config), universes / "other")

    def test_configuration_receipt_fingerprints_effective_roots(self):
        config = cw.load_cfg()
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            overrides = {name: "" for name in cw.CONFIG_ROOT_OVERRIDES}
            with mock.patch.dict(os.environ, overrides, clear=False):
                first_paths = {
                    "productionRoot": cw.production_root(config),
                    "sandboxWorkingRoot": cw.sandbox_work_root(config),
                    "inputsRoot": root / "inputs-a",
                }
                first = cw.configuration_receipt(config, first_paths)
                reordered = cw.configuration_receipt(
                    config, dict(reversed(list(first_paths.items())))
                )
                self.assertEqual(
                    first["effectiveConfigurationSha256"],
                    reordered["effectiveConfigurationSha256"],
                )
                self.assertEqual(
                    first["sourceConfigurationSha256"],
                    reordered["sourceConfigurationSha256"],
                )
                self.assertEqual(len(first["effectiveConfigurationSha256"]), 64)
                self.assertEqual(
                    first["resolvedPaths"]["inputsRoot"],
                    str((root / "inputs-a").resolve()),
                )
                storage = cw.storage_configuration_receipt(
                    config,
                    root / "sandbox" / "Working",
                    {"runOutput": root / "sandbox" / "Working" / "_reports" / "run"},
                )
                self.assertEqual(
                    storage["resolvedPaths"]["libraryRoot"],
                    str((root / "sandbox" / "Working").resolve()),
                )
                self.assertEqual(
                    {
                        name.removeprefix("storageRoots.")
                        for name in storage["resolvedPaths"]
                        if name.startswith("storageRoots.")
                    },
                    set(cw.STORAGE_ROOT_DEFAULTS),
                )

                with mock.patch.dict(os.environ, {
                    "SOVEREIGN_TERRITORIES_INPUTS_ROOT": str(root / "inputs-b"),
                }):
                    second_paths = dict(first_paths)
                    second_paths["inputsRoot"] = cw.comfy_input_root(config)
                    second = cw.configuration_receipt(config, second_paths)

                self.assertEqual(
                    first["sourceConfigurationSha256"],
                    second["sourceConfigurationSha256"],
                )
                self.assertNotEqual(
                    first["effectiveConfigurationSha256"],
                    second["effectiveConfigurationSha256"],
                )
                self.assertEqual(
                    second["environmentOverrides"][
                        "SOVEREIGN_TERRITORIES_INPUTS_ROOT"
                    ],
                    str(root / "inputs-b"),
                )

    def test_config_writes_validate_and_publish_atomically(self):
        config = cw.load_cfg()
        with tempfile.TemporaryDirectory() as directory:
            target = pathlib.Path(directory) / "workspaces.json"
            target.write_text("previous configuration\n", encoding="utf-8")
            original_storage_root = cw.storage_root
            with mock.patch.object(cw, "CFG_PATH", target), mock.patch.object(
                cw,
                "storage_root",
                side_effect=lambda cfg, name, root=None: (
                    pathlib.Path(directory) / "staging"
                    if name == "temporary"
                    else original_storage_root(cfg, name, root)
                ),
            ):
                cw.write_cfg_text(json.dumps(config) + "\n")
                saved = target.read_text(encoding="utf-8")
                self.assertEqual(json.loads(saved), config)
                invalid = dict(config)
                invalid["storageRoots"] = {}
                with self.assertRaisesRegex(ValueError, "storageRoots"):
                    cw.write_cfg_text(json.dumps(invalid) + "\n")
                self.assertEqual(target.read_text(encoding="utf-8"), saved)
                with mock.patch.object(cw.os, "replace", side_effect=PermissionError("locked")):
                    with self.assertRaisesRegex(PermissionError, "locked"):
                        cw.write_cfg_text(saved)
                self.assertEqual(target.read_text(encoding="utf-8"), saved)
            self.assertEqual(
                list((pathlib.Path(directory) / "staging" / "config-staging").iterdir()),
                [],
            )

    def test_defaults_and_relative_overrides_resolve_beneath_working_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            cfg = {"paths": {"workRoot": str(root)}}
            self.assertEqual(cw.storage_root(cfg, "reports"), root / "_reports")
            cfg["storageRoots"] = {"reports": "operations/reports"}
            self.assertEqual(cw.storage_root(cfg, "reports"), root / "operations" / "reports")
            self.assertEqual(cw.storage_root(cfg, "backup", root=root / "sandbox"),
                             root / "sandbox" / "_backup")

    def test_absolute_override_must_stay_beneath_working_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            cfg = {"storageRoots": {"reports": str(root / "custom-reports")}}
            self.assertEqual(cw.storage_root(cfg, "reports", root=root),
                             root / "custom-reports")
            cfg["storageRoots"]["reports"] = str(root.parent / "outside")
            with self.assertRaisesRegex(ValueError, "must remain under"):
                cw.storage_root(cfg, "reports", root=root)

    def test_invalid_names_and_configuration_fail_explicitly(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            with self.assertRaisesRegex(ValueError, "unknown storage root"):
                cw.storage_root({}, "unknown", root=root)
            with self.assertRaisesRegex(ValueError, "must be an object"):
                cw.storage_root({"storageRoots": []}, "reports", root=root)
            with self.assertRaisesRegex(ValueError, "non-empty path"):
                cw.storage_root({"storageRoots": {"reports": ""}}, "reports", root=root)
            with self.assertRaisesRegex(ValueError, "must remain under"):
                cw.storage_root({"storageRoots": {"reports": "../outside"}}, "reports", root=root)
            with self.assertRaisesRegex(ValueError, "cannot be the working root"):
                cw.storage_root({"storageRoots": {"reports": "."}}, "reports", root=root)

    def test_storage_roots_must_not_overlap(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            cfg = {"storageRoots": {
                "reports": "operations",
                "backup": "operations/backups",
            }}
            with self.assertRaisesRegex(ValueError, "overlap"):
                cw.storage_root(cfg, "reports", root=root)

    def test_storage_roots_cannot_overlap_active_photo_categories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            for value in ("Prospects", "Prospects/Seed"):
                cfg = {"storageRoots": {"reports": value}}
                with self.subTest(value=value):
                    with self.assertRaisesRegex(ValueError, "overlap active photo category"):
                        cw.storage_root(cfg, "reports", root=root)

    def test_storage_roots_cannot_overlap_reserved_photo_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            for value in ("_archive", "_archive/junk"):
                cfg = {"storageRoots": {"junk": value}}
                with self.subTest(value=value):
                    with self.assertRaisesRegex(ValueError, "reserved photo archive"):
                        cw.storage_root(cfg, "junk", root=root)

    def test_storage_roots_reject_unknown_configuration_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            cfg = {"storageRoots": {"report": "reports"}}
            with self.assertRaisesRegex(ValueError, "unknown storageRoots entries"):
                cw.storage_root(cfg, "reports", root=root)

    def test_storage_roots_reject_reparse_points(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            target = root / "target"
            target.mkdir()
            junction = root / "alias"
            if os.name == "nt":
                result = subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(junction), str(target)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if result.returncode:
                    self.skipTest(f"directory junctions are unavailable: {result.stderr}")
            else:
                try:
                    os.symlink(target, junction, target_is_directory=True)
                except (OSError, NotImplementedError) as exc:
                    self.skipTest(f"directory symlinks are unavailable: {exc}")
            # The direct path shares the junction's resolved geometry; that cached pass must not skip link checks.
            cw.storage_root({"storageRoots": {"reports": "target/reports"}}, "reports", root=root)
            cfg = {"storageRoots": {"reports": "alias/reports"}}
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, "junction or reparse point"):
                    cw.storage_root(cfg, "reports", root=root)


class EnginePhaseTests(unittest.TestCase):
    def test_engine_phases_keep_polish_qwen_only_and_final_firered_only(self):
        cfg = cw.load_cfg()
        self.assertTrue(cw.engine_phase_ok(cfg, "qwen", "polish"))
        self.assertFalse(cw.engine_phase_ok(cfg, "qwen", "final"))
        self.assertTrue(cw.engine_phase_ok(cfg, "firered", "final"))
        self.assertFalse(cw.engine_phase_ok(cfg, "firered", "polish"))
        self.assertTrue(cw.engine_phase_ok(cfg, "minimax", "video"))

    def test_firered_pregenerates_edit_only_and_stays_composable_elsewhere(self):
        cfg = cw.load_cfg()
        self.assertTrue(cw.engine_phase_ok(cfg, "firered", "edit"))
        self.assertFalse(cw.engine_phase_ok(cfg, "firered", "alpha"))
        self.assertFalse(cw.engine_phase_ok(cfg, "firered", "scene"))
        self.assertIn("firered", cw.composable_engines(cfg, "Drakn Sisters"))

    def test_engines_limited_to_one_workspace_still_compose_in_every_install(self):
        cfg = {"engines": {"qwen21": {"template": "_templates/ST2_Qwen21_Edit.json", "workspaces": ["Sovereign Test"]}},
               "workspaces": {"Viper UI": {}}}
        self.assertFalse(cw.engine_workspace_ok(cfg, "qwen21", "Viper UI"))
        self.assertIn("qwen21", cw.composable_engines(cfg, "Viper UI"))

    def test_prune_finds_only_unbuilt_names_of_the_made_engines_in_scope(self):
        repo = {name: (group, hero, pathlib.Path(group, hero, name)) for name, group, hero in (
            ("Alice_FireRed_Alpha_1_Prime.json", "set-a", "Alice"),
            ("Alice_FireRed_Edit_Cleanup.json", "set-a", "Alice"),
            ("Alice_Qwen_Alpha_1_Prime.json", "set-a", "Alice"),
            ("Alice_Qwen21_Edit_Cleanup.json", "set-a", "Alice"),
            ("Alice_Title.json", "set-a", "Alice"),
            ("Bob_FireRed_Scene_Dusk.json", "set-b", "Bob"))}
        built = {"Alice_FireRed_Edit_Cleanup.json", "Alice_Qwen_Alpha_1_Prime.json"}
        args = types.SimpleNamespace(hero=None, group="set-a", stage=None, match=None, engine="both")
        self.assertEqual(cw.stale_made(args, ["qwen", "firered"], built, repo),
                         [pathlib.Path("set-a", "Alice", "Alice_FireRed_Alpha_1_Prime.json")])
        args.group = None
        self.assertEqual(len(cw.stale_made(args, ["qwen", "firered"], built, repo)), 2)
        self.assertEqual(cw.stale_made(args, ["qwen"], built, repo), [], "another engine's copies are never pruned")

    def test_candidate_engines_stay_in_sovereign_test(self):
        cfg = cw.load_cfg()
        self.assertFalse(cw.engine_phase_ok({}, "ideogram", "edit"), "an unconfigured candidate engine builds nothing")
        self.assertFalse(cw.engine_phase_ok(cfg, "sensenova", "edit", "Male"))
        self.assertTrue(cw.engine_phase_ok(cfg, "sensenova", "edit", "Female"))
        repo = {"Female_Ideogram_Edit_Cleanup.json": ("sovereign-females", "Female", None),
                "Female_Qwen_Edit_Cleanup.json": ("sovereign-females", "Female", None)}
        args = types.SimpleNamespace(hero=None, group=None, stage=None, match=None, engine=None)
        self.assertEqual(set(cw.selected(cfg, "Sovereign Females", args, repo)), {"Female_Qwen_Edit_Cleanup.json"})
        self.assertEqual(set(cw.selected(cfg, "Sovereign Test", args, repo)), set(repo))

    def test_engine_choices_inherit_by_stage_and_gate_deploy(self):
        cfg = copy.deepcopy(cw.load_cfg())
        cfg.pop("engineChoices", None)
        for info in cfg["workspaces"].values():
            info.pop("engineChoices", None)
        self.assertEqual(cw.engine_choices(cfg, "Sovereign Test", "edit")["preselect"], list(cw.ENGINES), "unset: everything, as before")
        cfg["engineChoices"] = {"preselect": ["qwen"], "byStage": {"scene": {"offer": ["qwen", "firered"]}}}
        self.assertEqual(cw.engine_choices(cfg, "Viper UI", "scene"),
                         {"pregenerate": list(cw.ENGINES), "offer": ["qwen", "firered"], "preselect": ["qwen"]}, "the top level applies everywhere")
        cfg["workspaces"]["Sovereign Test"]["engineChoices"] = {
            "pregenerate": ["qwen", "firered", "minimax"], "preselect": ["qwen"],
            "byStage": {"edit": {"pregenerate": ["qwen", "ideogram"], "offer": ["qwen", "ideogram"]}}}
        cw.validate_engine_choices(cfg)
        self.assertEqual(cw.engine_choices(cfg, "Sovereign Test", "edit"),
                         {"pregenerate": ["qwen", "ideogram"], "offer": ["qwen", "ideogram"], "preselect": ["qwen"]})
        self.assertEqual(cw.engine_choices(cfg, "Sovereign Test", "scene")["offer"], ["qwen", "firered"])
        repo = {name: ("sovereign-females", "Female", None) for name in (
            "Female_Ideogram_Edit_Cleanup.json", "Female_Qwen21_Edit_Cleanup.json", "Female_Qwen_Edit_Cleanup.json")}
        args = types.SimpleNamespace(hero=None, group=None, stage=None, match=None, engine=None)
        self.assertEqual(set(cw.selected(cfg, "Sovereign Test", args, repo)),
                         {"Female_Ideogram_Edit_Cleanup.json", "Female_Qwen_Edit_Cleanup.json"})
        doc = cw.engine_choices_doc(cfg, "Sovereign Test")
        self.assertEqual((doc["default"]["offer"], list(doc["stages"])), (["qwen", "firered", "minimax"], ["edit", "scene"]))
        self.assertEqual(sorted(doc["compose"]), ["firered", "ideogram", "qwen21", "sensenova"])
        self.assertTrue(doc["compose"]["firered"]["turbo"])
        self.assertEqual(doc["megapixels"], cw.standard_megapixels(cw.workspace_cfg(cfg, "Sovereign Test")))
        self.assertEqual(doc["engines"]["qwen21"]["label"], "Qwen21", "how the ST tabs tell a workflow's engine from its model")
        self.assertEqual(set(doc["engines"]), {e for e, conf in cfg["engines"].items() if conf.get("models")})
        self.assertEqual((doc["qwenTemplates"]["default"], doc["qwenTemplates"]["byStage"]["polish"], doc["qwenTemplates"]["text"]),
                         ("ST2_Qwen_Edit", "ST4_Qwen_Polish", "ST0_Qwen_Text"), "the Qwen stage templates ST Upgrade rebuilds on")
        v2_master = pathlib.Path(__file__).resolve().parents[2] / "workflows" / "_templates" / "ST2_Qwen_Edit_V2.json"
        early = cw.as_format(json.loads(v2_master.read_text(encoding="utf-8").replace(
            '"STFilenamePrefix"', '"STPOCFilenamePrefix"')), True, "")
        self.assertEqual((early[1], [n["type"] for n in early[0]["nodes"] if "Prefix" in n["type"]]), (True, ["STFilenamePrefix"]),
                         "an early V2 saved under the old POC names is renamed when deployed (SC16a)")
        bad = copy.deepcopy(cfg)
        bad["engines"]["qwen"]["models"] = []
        with self.assertRaisesRegex(ValueError, r"engines\.qwen\.models"):
            cw.validate_engine_choices(bad)
        self.assertEqual(sorted(cw.engine_choices_doc(cfg, "Viper UI")["compose"]), sorted(doc["compose"]),
                         "pre-generated candidates stay in Sovereign Test; composing them works in every install")
        composed = copy.deepcopy(cfg)
        composed["workspaces"]["Sovereign Test"]["engineChoices"]["offer"] = ["qwen", "qwen21"]
        cw.validate_engine_choices(composed)  # offered without pre-generating: composed at queue time
        for change, message in [({"pregenerate": ["firered"]}, "must include qwen"),
                                ({"offer": ["qwen", "minimax"], "pregenerate": ["qwen"]}, "cannot compose it"),
                                ({"preselect": ["firered"]}, "does not offer"),
                                ({"offer": ["qwen", "nope"], "pregenerate": ["qwen", "nope"]}, "unknown engine"),
                                ({"byStage": {"nowhere": {}}}, "unknown stage")]:
            bad = copy.deepcopy(cfg)
            bad["workspaces"]["Sovereign Test"]["engineChoices"].update(change)
            with self.assertRaisesRegex(ValueError, message):
                cw.validate_config(bad)

    def test_deploy_publishes_engine_choices_once(self):
        cfg = {"workspaces": {"W": {"engineChoices": {"preselect": ["qwen"]}}}, "installsRoot": "unused"}
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(cw, "comfy_dir", return_value=pathlib.Path(directory) / "ComfyUI"):
                self.assertTrue(cw.publish_engine_choices(cfg, "W", dry_run=True))
                self.assertFalse((pathlib.Path(directory) / "ComfyUI/user/default" / cw.ENGINE_CHOICES_FILE).exists())
                self.assertTrue(cw.publish_engine_choices(cfg, "W"))
                self.assertFalse(cw.publish_engine_choices(cfg, "W"))
                written = json.loads((pathlib.Path(directory) / "ComfyUI/user/default" / cw.ENGINE_CHOICES_FILE).read_text())
                self.assertEqual(written["default"]["preselect"], ["qwen"])

    def test_nodes_and_deploy_publish_the_workspace_name_for_the_prefix_node(self):
        cfg = {"workspaces": {"Viper UI": {}}, "installsRoot": "unused"}
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "ComfyUI/user/default" / cw.WORKSPACE_FILE
            with mock.patch.object(cw, "comfy_dir", return_value=pathlib.Path(directory) / "ComfyUI"):
                self.assertTrue(cw.publish_workspace_name(cfg, "Viper UI", dry_run=True))
                self.assertFalse(path.exists())
                self.assertTrue(cw.publish_workspace_name(cfg, "Viper UI"))
                self.assertFalse(cw.publish_workspace_name(cfg, "Viper UI"))
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["workspace"], "Viper UI")


class FlowTests(unittest.TestCase):
    """A flow is a second way to run the Prime: the same prompt, another incoming image, its own workflows beside the normal ones."""

    def world(self):
        return source_world(self, ["set-a/alice/1_Alpha/1_Prime/alice-alpha-prime.json", "set-a/alice/1_Alpha/2_Bare/alice-alpha-bare.json"])

    def test_planned_groups_are_included_in_the_source_index(self):
        source_world(self, ["drakn-bound/corin-tidewalker/1_Alpha/1_Prime/corin-tidewalker-alpha-prime.json"])
        items = cw.prompt_index(cw.load_cfg())
        self.assertEqual([(item["group"], item["hero"]) for item in items], [("drakn-bound", "CorinTidewalker")])

    def test_flow_workflows_sit_beside_the_normal_ones_and_only_for_heroes_with_a_flow_image(self):
        self.world()
        self.assertEqual(cw.flow_suffix("alternate"), "Alternate")
        self.assertEqual(cw.flow_suffix("tight-crop"), "TightCrop")
        cfg = {"photos": {"Alice": "alice_image_1_944x1104.png"}}
        self.assertEqual([i["name"] for i in cw.prompt_index(cfg)], ["Alice_Qwen_Alpha_1_Prime", "Alice_Qwen_Alpha_2_Bare"], "no flows, no variants")
        cfg["flows"] = {"alternate": {"photos": {"Alice": "alice_image_1_alt_944x1104.png"}}, "other": {"photos": {}}}
        names = {i["name"]: i for i in cw.prompt_index(cfg)}
        self.assertEqual(sorted(names), ["Alice_Qwen_Alpha_1_Prime", "Alice_Qwen_Alpha_1_Prime_Alternate", "Alice_Qwen_Alpha_2_Bare"], "only the Prime has flows")
        v = names["Alice_Qwen_Alpha_1_Prime_Alternate"]
        self.assertEqual((v["flow"], v["path"], v["prefix"].rsplit("/", 1)[-1]), ("alternate", names["Alice_Qwen_Alpha_1_Prime"]["path"], "Alice_Qwen_Alpha_1_Prime_Alternate"), "the same prompt, its own output prefix")
        self.assertEqual(v["prefix"].rsplit("/", 2)[-2], "Alternate")
        self.assertNotIn("flow", names["Alice_Qwen_Alpha_1_Prime"])
        self.assertEqual(cw.flow_index(cfg), {"Alice_Qwen_Alpha_1_Prime_Alternate": "alternate", "Alice_FireRed_Alpha_1_Prime_Alternate": "alternate"})
        self.assertEqual(cw.flow_photo(cfg, "alternate", "Alice"), "alice_image_1_alt_944x1104.png")
        self.assertIsNone(cw.flow_photo(cfg, "alternate", "Bob"))

    def test_firered_prime_prompt_is_passed_through_unchanged(self):
        cfg = cw.load_cfg()
        item = {"engine": "firered", "stage": "alpha", "family": None, "dirs": ["1_Alpha", "1_Prime"],
                "stem": "Female_Alpha_1_Prime"}
        self.assertEqual(cw.engine_prompt(cfg, item, "Pose: A-pose."), "Pose: A-pose.")

    def test_first_shots_are_decided_by_folder(self):
        for dirs in (["1_Alpha", "1_Prime"], ["1_Alpha", "1_Prime", "ordered"],
                     ["1_Alpha", "2_Bare", "base"], ["1_Alpha", "2_Bare", "neutral"]):
            with self.subTest(dirs=dirs):
                self.assertTrue(cw.takes_photo({"stage": "alpha", "dirs": dirs}))
        for stage, dirs in (("alpha", ["1_Alpha", "2_Bare"]), ("alpha", ["1_Alpha", "2_Bare", "preserve"]),
                            ("alpha", ["1_Alpha", "4_Outfits"]), ("poses", ["1_Alpha", "1_Prime"])):
            with self.subTest(dirs=dirs, stage=stage):
                self.assertFalse(cw.takes_photo({"stage": stage, "dirs": dirs}))

    def test_footwear_follows_its_folder_role(self):
        cfg = cw.load_cfg()
        for kind in ("barefoot", "heels"):
            self.assertEqual(cw.input_role(cfg, "Female", "alpha", ["footwear", kind]), "placeholder")

    def test_set_inputs_with_an_alternate_flow_keeps_the_normal_photo(self):
        cfg = {"photos": {"Alice": "alice_image_1_944x1104.png"}, "inputs": {}}
        args = types.SimpleNamespace(set="alice", flow="alternate", photo="alice_image_1_alt_944x1104.png", dry_run=True, prime=None, bare=None, apose=None, heels=None, scene=None, polish=None)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cw.set_inputs(cfg, args)
        self.assertEqual(cfg["flows"]["alternate"]["photos"], {"Alice": "alice_image_1_alt_944x1104.png"})
        self.assertEqual(cfg["photos"]["Alice"], "alice_image_1_944x1104.png", "the normal flow is untouched")
        self.assertIn("flow alternate", out.getvalue())
        args.photo = None
        with self.assertRaises(SystemExit):
            cw.set_inputs(cfg, args)

    def test_inputs_set_rejects_per_stage_image_flags(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            cw.main(["inputs", "set", "Alice", "--prime", "alice_prime.png"])


class FirstShotTests(unittest.TestCase):
    """First-shot experiments in 2_Bare still start from the photo like the Prime."""

    def test_generic_male_home_is_not_ready_while_planned(self):
        cfg = copy.deepcopy(cw.load_cfg())
        self.assertEqual(cw.home_workspaces(cfg, "sovereign-males", "Male"), ["Sovereign Males"])
        cfg["workspaces"]["Sovereign Males"]["status"] = "planned"
        ready, reason = cw.workspace_ready(cfg, "Sovereign Males")
        self.assertFalse(ready)
        self.assertIn("planned", reason)

    def test_generic_namespace_routes_without_an_alpha_division(self):
        cfg = cw.load_cfg()
        source_world(self, [
            "sovereign-females/female/0_Edit/cleanup/female-edit-cleanup.json",
            "sovereign-males/male/0_Edit/cleanup/male-edit-cleanup.json",
            "angel-primes/female/angelica/0_Edit/cleanup/angelica-edit-cleanup.json",
        ])
        items = cw.prompt_index(cfg)
        indexed = {item["hero"]: item for item in items}
        self.assertEqual(len(items), 3)
        self.assertEqual(cw.hero_homes()["Female"], ("sovereign-females", None))
        female = indexed["Female"]
        self.assertEqual(female["group"], "sovereign-females")
        self.assertEqual(female["prefix"], "sovereign-females/female/0_Edit/cleanup/Female_Qwen_Edit_Cleanup")
        self.assertEqual(indexed["Male"]["prefix"], "sovereign-males/male/0_Edit/cleanup/Male_Qwen_Edit_Cleanup")
        self.assertEqual(indexed["Angelica"]["prefix"], "angel-primes/female/angelica/0_Edit/cleanup/Angelica_Qwen_Edit_Cleanup")
        with mock.patch.object(cw, "load_cfg", return_value=cfg):
            self.assertEqual(cw.workspace_subdir("Sovereign Females", female["name"]),
                             pathlib.Path("female", "0_Edit", "cleanup"))
            fire = {item["hero"]: item for item in cw.prompt_index(cfg, "firered")}["Female"]
            self.assertEqual(fire["prefix"], "sovereign-females/female/0_Edit/cleanup/firered/Female_FireRed_Edit_Cleanup")
            self.assertEqual(cw.workspace_subdir("Sovereign Females", fire["name"] + ".json"),
                             pathlib.Path("female", "0_Edit", "cleanup", "firered"), "FireRed sits in its own folder beside Qwen")
            ideo = {item["hero"]: item for item in cw.engine_items(cfg, "ideogram")}
            self.assertEqual(sorted(ideo), ["Female"], "a candidate engine builds only its listed heroes")
            self.assertEqual(ideo["Female"]["prefix"], "sovereign-females/female/0_Edit/cleanup/ideogram/Female_Ideogram_Edit_Cleanup")
            self.assertEqual(cw.engine_of("Female_Qwen21_Edit_Cleanup.json"), "qwen21")
            self.assertEqual(cw.stage_of("Female_SenseNova_Edit_Cleanup.json"), "edit")
            self.assertEqual(cw.workspace_subdir("Sovereign Females", "Female_Qwen21_Edit_Cleanup.json"),
                             pathlib.Path("female", "0_Edit", "cleanup", "qwen21"))
        self.assertEqual(cfg["paths"]["outputFolders"]["sovereign-females"], "Sovereign Females")

    def test_the_experiment_folders_and_the_family_round_trip(self):
        lay = cw.art_layout
        card = {"stage": "alpha", "artId": "angelica-alpha-bare-base", "components": {}}
        self.assertEqual(lay.family(card, "angel-primes"), ["base", "bare-base"])
        card["artId"] = "angelica-alpha-bare-neutral"
        self.assertEqual(lay.family(card, "angel-primes"), ["base", "bare-neutral"])
        card["artId"] = "angelica-alpha-1b-bare-base"
        self.assertEqual(lay.family(card, "angel-primes"), ["base", "bare-base"])
        dirs = lay.dirs_for("alpha", ["base", "bare-base"])
        self.assertEqual(dirs, ["1_Alpha", "2_Bare", "base"])
        self.assertEqual(lay.parse_dirs(dirs), ("alpha", ["base", "bare-base"]))
        neutral_dirs = lay.dirs_for("alpha", ["base", "bare-neutral"])
        self.assertEqual(neutral_dirs, ["1_Alpha", "2_Bare", "neutral"], "Bare Base and Bare Neutral never share a folder")
        self.assertEqual(lay.parse_dirs(neutral_dirs), ("alpha", ["base", "bare-neutral"]))
        self.assertEqual(lay.parse_dirs(["1_Alpha", "1b_Experiments", "bare-base"]), ("alpha", ["base", "bare-base"]))
        self.assertEqual(lay.parse_dirs(["1_Alpha", "2_Bare"]), ("alpha", ["bare"]))
        self.assertEqual(lay.parse_dirs(["1_Alpha", "2_Bare", "other"]), ("alpha", ["bare", "other"]))
        self.assertEqual(lay.parse_dirs(["1_Alpha", "1_Prime"]), ("alpha", []), "the Prime is untouched")

    def test_alpha_subfamilies_round_trip_and_use_the_simplified_input_rule(self):
        lay, cfg = cw.art_layout, cw.load_cfg()
        for art_id, family, role in (
            ("angelica-alpha-prime-ordered-3qg", ["prime", "ordered"], "photo"),
            ("angelica-alpha-bare-preserve-a", ["bare", "preserve"], "placeholder"),
            ("female-alpha-barefoot-3qr", ["footwear", "barefoot"], "placeholder"),
            ("female-alpha-heels-crouch", ["footwear", "heels"], "placeholder"),
            ("female-alpha-boots-3qg", ["footwear", "boots"], "placeholder"),
            ("drakness-alpha-flats", ["footwear", "flats"], "placeholder"),
            ("angelica-alpha-sandals-crouch", ["footwear", "sandals"], "placeholder"),
            ("angelica-alpha-outfit-celestial-plate-fitted-a", ["outfits", "celestial", "platefitted"], "placeholder"),
        ):
            card = {"stage": "alpha", "artId": art_id, "poseSource": "source"}
            with self.subTest(art_id=art_id):
                self.assertEqual(lay.family(card, "angel-primes"), family)
                self.assertEqual(lay.parse_dirs(lay.dirs_for("alpha", family)), ("alpha", family))
                self.assertEqual(cw.input_role(cfg, "Angelica", "alpha", family), role)

    def test_motion_studies_round_trip_and_keep_legacy_paths_readable(self):
        lay = cw.art_layout
        self.assertEqual(lay.dirs_for("motion", ["standing"]), ["2_Studies", "motions", "standing"])
        self.assertEqual(lay.parse_dirs(["2_Studies", "motions", "standing"]), ("motion", ["standing"]))
        self.assertEqual(lay.parse_dirs(["Bench", "motion", "standing"]), ("motion", ["standing"]))

    def test_modern_and_backstage_families_apply_to_every_set_including_sisters(self):
        lay = cw.art_layout
        for group in ("drakn-sisters", "angel-primes", "sovereign-males"):
            self.assertEqual(lay.family({"stage": "scene", "artId": "x-scene-modern-street"}, group), ["modern"])
            self.assertEqual(lay.family({"stage": "scene", "artId": "x-scene-backstage-fitting"}, group), ["backstage"])
        self.assertEqual(lay.family({"stage": "showcase", "artId": "x-showcase-backstage-off-duty"}, "drakn-sisters"), ["backstage"])

    def test_model_portfolio_scene_families_and_photo_moods(self):
        lay = cw.art_layout
        for fam in ("life", "genre", "world", "nightlife", "work"):
            self.assertEqual(lay.family({"stage": "scene", "artId": f"female-scene-{fam}-sample"}, "sovereign-females"), [fam])
        self.assertEqual(lay.family({"stage": "showcase", "artId": "female-showcase-photo-parlor-maid"}, "sovereign-females"), ["photo", "work"])
        self.assertEqual(lay.family({"stage": "showcase", "artId": "female-showcase-photo-casino-night"}, "sovereign-females"), ["photo", "evening"])

    def test_fitted_celestial_assemblies_use_platefitted_for_sources_and_outputs(self):
        lay = cw.art_layout
        card = {
            "stage": "alpha",
            "artId": "angelica-alpha-outfit-celestial-plate-fitted",
        }
        fitted_dirs = ["1_Alpha", "4_Outfits", "celestial", "platefitted"]
        self.assertEqual(lay.card_dirs(card, "angel-primes"), fitted_dirs)

    def test_outfit_family_routes_prompt_workflow_output_and_uses_placeholder_input(self):
        lay = cw.art_layout
        cfg = cw.load_cfg()
        for group, hero in (
            ("sovereign-females", "Female"),
            ("drakn-sisters", "Drakness"),
        ):
            with self.subTest(hero=hero):
                card = {"stage": "alpha", "artId": f"{hero.lower()}-alpha-outfit-source-apose"}
                family = lay.family(card, group)
                self.assertEqual(family, ["outfits"])
                dirs = lay.dirs_for("alpha", family)
                self.assertEqual(dirs, ["1_Alpha", "4_Outfits"])
                self.assertEqual(lay.parse_dirs(dirs), ("alpha", family))
                self.assertEqual(lay.card_dirs(card, group, cw.ROOT), dirs)
                self.assertEqual(cw.input_role(cfg, hero, "alpha", family), "placeholder")
                self.assertEqual(cw.default_input(cfg, hero, "alpha", family, {hero}),
                                 f"{hero}_Qwen_Alpha_2_Bare_00001_.png")

        source_world(self, [
            "sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime-crouch.json",
            "sovereign-females/female/1_Alpha/4_Outfits/female-alpha-outfits-source-apose.json",
            "drakn-sisters/drakness/1_Alpha/4_Outfits/drakness-alpha-outfits-source-apose.json",
        ])
        indexed = cw.prompt_index(cfg)
        items = {item["name"]: item for item in indexed}
        prime = items["Female_Qwen_Alpha_1_Prime_Crouch"]
        outfit = items["Female_Qwen_Alpha_4_Outfits_Source_Apose"]
        self.assertEqual(prime["family"], [])
        self.assertTrue(cw.takes_photo(prime))
        self.assertEqual(outfit["family"], ["outfits"])
        self.assertEqual(outfit["prefix"], "sovereign-females/female/1_Alpha/4_Outfits/Female_Qwen_Alpha_4_Outfits_Source_Apose")
        self.assertFalse(cw.takes_photo(outfit))
        self.assertEqual(len(items), len(indexed))
        with mock.patch.object(cw, "load_cfg", return_value=cfg):
            subdir = cw.workspace_subdir("Sovereign Females", outfit["name"])
        self.assertEqual(subdir, pathlib.Path("female", "1_Alpha", "4_Outfits"))
        with mock.patch.object(cw, "load_cfg", return_value=cfg):
            subdir = cw.workspace_subdir("Drakness", "Drakness_Qwen_Alpha_4_Outfits_Source_Apose.json")
        self.assertEqual(subdir, pathlib.Path("1_Alpha", "4_Outfits"))

    def test_a_render_subsection_appears_only_in_the_prefix_never_in_a_placement(self):
        cfg = cw.load_cfg()
        source_world(self, [
            "drakn-sisters/drakness/5_Scenes/glamour/drakness-scene-glamour.json",
            "drakn-sisters/drakness/5_Scenes/glamour/drakness-scene-glamour-kiss.json",
        ])
        items = {item["name"]: item for item in cw.prompt_index(cfg)}
        self.assertEqual(items["Drakness_Qwen_Scene_Glamour_Kiss"]["prefix"],
                         "drakn-sisters/drakness/5_Scenes/glamour/Kiss/Drakness_Qwen_Scene_Glamour_Kiss")
        family = pathlib.Path("5_Scenes", "glamour")
        with mock.patch.object(cw, "load_cfg", return_value=cfg):
            self.assertEqual(cw.workspace_subdir("Drakn Sisters", "Drakness_Qwen_Scene_Glamour_Kiss.json"), "drakness" / family)
            self.assertEqual(cw.workspace_subdir("Drakness", "Drakness_Qwen_Scene_Glamour_Kiss.json"), family)
        self.assertEqual(cw.source_sub("Drakness_Qwen_Scene_Glamour_Kiss"), family)

    def test_a_new_hero_and_outfit_family_need_no_config_and_a_move_changes_only_placement(self):
        cfg = cw.load_cfg()
        outfits = "drakn-sisters/drakova/1_Alpha/4_Outfits"
        sarong = f"{outfits}/bikini/drakova-alpha-outfit-sarong-bikini.json"
        root = source_world(self, [sarong, f"{outfits}/bikini/drakova-alpha-outfit-triangle-bikini.json",
                                   "drakn-sisters/drakova/1_Alpha/2_Bare/drakova-alpha-bare-figure.json"])
        name = "Drakova_Qwen_Alpha_4_Outfit_Sarong_Bikini"

        def indexed():
            cw._SOURCE_INDEX.clear()  # each CLI run is a fresh process; the fixture moves a file mid-process
            item = {i["name"]: i for i in cw.prompt_index(cfg)}[name]
            with mock.patch.object(cw, "load_cfg", return_value=cfg):
                return item, cw.workspace_subdir("Drakn Sisters", f"{name}.json")

        item, placement = indexed()
        self.assertNotIn("Drakova", json.dumps(cfg))
        self.assertEqual(item["family"], ["outfits", "bikini"])
        self.assertEqual(item["prefix"], f"{outfits}/bikini/Sarong-Bikini/{name}")
        self.assertEqual(placement, pathlib.Path("drakova", "1_Alpha", "4_Outfits", "bikini"))
        self.assertEqual(cw.input_role(cfg, "Drakova", "alpha", item["family"]), "placeholder")
        self.assertEqual(cw.default_input(cfg, "Drakova", "alpha", item["family"], {"Drakova"}),
                         "Drakova_Qwen_Alpha_2_Bare_00001_.png")
        prompt = item["path"]

        source = root / "data/art/_sets" / sarong
        moved = source.parent.parent / "one-piece" / source.name
        moved.parent.mkdir()
        source.rename(moved)
        item, placement = indexed()
        self.assertEqual(item["path"], prompt)
        self.assertEqual(item["prefix"], f"{outfits}/one-piece/{name}")
        self.assertEqual(placement, pathlib.Path("drakova", "1_Alpha", "4_Outfits", "one-piece"))

    def test_0_edit_card_routes_to_studio_edit_workflow_and_uses_placeholder_input(self):
        lay = cw.art_layout
        card = {
            "stage": "edit",
            "artId": "female-edit-cleanup-basic",
            "components": {"edit_task": "data/art/edits/cleanup/basic.json"},
        }
        family = lay.family(card, "angel-primes", cw.ROOT)
        dirs = lay.dirs_for(lay.stage_folder("edit"), family)
        self.assertEqual(family, ["cleanup"])
        self.assertEqual(dirs, ["0_Edit", "cleanup"])
        self.assertEqual(lay.parse_dirs(dirs), ("edit", ["cleanup"]))
        self.assertEqual(cw.stage_of("Female_Qwen_Edit_Cleanup_Basic.json"), "edit")
        self.assertEqual(cw.class_of("edit"), "studio")
        self.assertEqual(cw.input_role(
            {"inputs": {}}, "Female", "edit", family), "placeholder")

    def test_an_alternate_flow_gives_first_shot_bases_own_variants(self):
        source_world(self, [
            "set-a/alice/1_Alpha/1_Prime/alice-alpha-prime.json",
            "set-a/alice/1_Alpha/2_Bare/base/alice-alpha-bare-base.json",
            "set-a/alice/1_Alpha/2_Bare/neutral/alice-alpha-bare-neutral.json",
        ])
        cfg = {"photos": {"Alice": "a.png"}, "flows": {"alternate": {"photos": {"Alice": "a_alt.png"}}}}
        names = {i["name"]: i for i in cw.prompt_index(cfg)}
        self.assertEqual(sorted(names), ["Alice_Qwen_Alpha_1_Prime", "Alice_Qwen_Alpha_1_Prime_Alternate", "Alice_Qwen_Alpha_2_Bare_Base", "Alice_Qwen_Alpha_2_Bare_Base_Alternate",
                                         "Alice_Qwen_Alpha_2_Bare_Neutral", "Alice_Qwen_Alpha_2_Bare_Neutral_Alternate"])
        self.assertIn("1_Alpha/2_Bare/base/", names["Alice_Qwen_Alpha_2_Bare_Base_Alternate"]["prefix"], "output folders keep P2 and P3 apart")
        self.assertIn("1_Alpha/2_Bare/neutral/", names["Alice_Qwen_Alpha_2_Bare_Neutral"]["prefix"])
        self.assertEqual(names["Alice_Qwen_Alpha_2_Bare_Base"]["family"], ["base", "bare-base"])
        self.assertTrue(cw.takes_photo(names["Alice_Qwen_Alpha_2_Bare_Base"]))
        self.assertEqual(names["Alice_Qwen_Alpha_2_Bare_Neutral"]["family"], ["base", "bare-neutral"])
        self.assertTrue(cw.takes_photo(names["Alice_Qwen_Alpha_2_Bare_Neutral"]))
        self.assertEqual(cw.input_role({"inputs": {}}, "Alice", "alpha", ["base", "bare-base"]), "photo")

    def test_default_input_uses_photo_for_first_shots_and_bare_then_prime_placeholders(self):
        cfg = {"photos": {"Alice": "alice_photo.png"}, "inputs": {}}
        self.assertEqual(cw.default_input(cfg, "Alice", "alpha", [], set()), "alice_photo.png")
        self.assertEqual(cw.default_input(cfg, "Alice", "alpha", ["base", "bare-base"], set()), "alice_photo.png")
        self.assertEqual(cw.default_input(cfg, "Alice", "alpha", ["bare"], {"Alice"}),
                         "Alice_Qwen_Alpha_2_Bare_00001_.png")
        self.assertEqual(cw.default_input(cfg, "Alice", "head", ["hair"], set()),
                         "Alice_Qwen_Alpha_1_Prime_00001_.png")

    def test_workflow_denoise_is_the_header_high_end_or_the_configured_default(self):
        cfg = {"denoise": {"default": 0.9, "pick": "high"}}
        self.assertEqual(cw.denoise_for(cfg, "Denoise ~1.0.\n\nprompt:"), 1.0)
        self.assertEqual(cw.denoise_for(cfg, "Denoise ~0.7-0.8.\n\nprompt:\nDenoise ~0.2."), 0.8)
        self.assertEqual(cw.denoise_for(cfg, "No range.\n\nprompt:"), 0.9)
        self.assertIsNone(cw.denoise_for({}, "Denoise ~0.7-0.8.\n\nprompt:"))

    def test_denoise_lands_in_its_own_slot_when_saved_names_are_sorted(self):
        # A workspace copy saved with alphabetical widgets_values_named must not get denoise in the negative-prompt slot.
        node = {"type": "subgraph", "widgets_values": ["pos", "neg", 7, 0.8],
                "widgets_values_named": {"denoise": 0.8, "prompt": "pos", "prompt_1": "neg", "seed": 7}}
        wf = {"nodes": [node]}
        with mock.patch.object(cw, "prompt_node", return_value=node):
            self.assertTrue(cw.set_denoise(wf, 0.9))
        self.assertEqual(node["widgets_values"], ["pos", "neg", 7, 0.9])
        self.assertEqual(node["widgets_values_named"]["denoise"], 0.9)
        node["widgets_values"][2] = 0.9  # ambiguous: two numeric slots hold the denoise value
        with mock.patch.object(cw, "prompt_node", return_value=node):
            self.assertFalse(cw.set_denoise(wf, 0.7))
        self.assertEqual(node["widgets_values"][1], "neg")

    def test_blank_latent_templates_always_take_full_denoise(self):
        # Qwen Image 2.1 samples from an empty latent; 0.9 there leaves noise on a blank canvas (odd backgrounds).
        for name, expected in (("ST2_Qwen21_Edit.json", 1), ("ST2_Qwen21_Edit_V2.json", 1), ("ST2_Qwen_Edit.json", 0.9)):
            wf = cw.read_wf(cw.ROOT / "workflows" / "_templates" / name)
            cw.set_denoise(wf, 0.9)
            self.assertEqual(cw.get_denoise(wf), expected, name)

    def test_make_uses_one_bare_placeholder_for_new_downstream_workflows(self):
        cfg = {"photos": {"Alice": "alice_photo.png"}, "inputs": {},
               "templates": {"default": ""}, "denoise": {}}
        with tempfile.TemporaryDirectory(dir=cw.ROOT / "tmp") as tmp:
            root = pathlib.Path(tmp)
            template = root / "template.json"
            template.write_text(json.dumps({
                "nodes": [{"type": "LoadImage", "widgets_values": ["initial.png", "image"]}]
            }), encoding="utf-8")
            cfg["templates"]["default"] = str(template)
            items = [
                {"path": root / "bare.txt", "group": "set-a", "hero": "Alice",
                 "stage": "alpha", "family": ["bare"], "dirs": ["1_Alpha", "2_Bare"],
                 "stem": "Alice_Alpha_2_Bare_Figure", "name": "Alice_Qwen_Alpha_2_Bare_Figure",
                 "prefix": "set-a/alice/1_Alpha/2_Bare/Alice_Qwen_Alpha_2_Bare_Figure"},
                {"path": root / "scene.txt", "group": "set-a", "hero": "Alice",
                 "stage": "scene", "family": ["modern"], "dirs": ["5_Scenes", "modern"],
                 "stem": "Alice_Scene_Modern", "name": "Alice_Qwen_Scene_Modern",
                 "prefix": "set-a/alice/5_Scenes/modern/Alice_Qwen_Scene_Modern"},
            ]
            for item in items:
                item["path"].write_text(PROMPT_TEXT, encoding="utf-8")
                item["source"] = item["path"].with_suffix(".json")
                item["source"].write_text("{}", encoding="utf-8")
            output = root / "workflows"
            args = types.SimpleNamespace(engine="qwen", group=None, hero=None, stage=None,
                                         match=None, create=True, dry_run=False, verbose=False, input=None)
            with mock.patch.object(cw, "load_cfg", return_value=cfg), \
                    mock.patch.object(cw, "prompt_index", return_value=items), \
                    mock.patch.object(cw, "WF", output), \
                    mock.patch.object(cw, "engine_phase_ok", return_value=True), \
                    mock.patch.object(cw, "engine_prompt", side_effect=lambda _cfg, _item, text: text), \
                    mock.patch.object(cw, "patch_wf"), \
                    mock.patch.object(cw, "align_size"), \
                    mock.patch.object(cw, "randomize_seed"):
                with contextlib.redirect_stdout(io.StringIO()):
                    cw.cmd_make(args)
            for item in items:
                created = cw.read_wf(output / item["group"] / item["hero"] / f"{item['name']}.json")
                self.assertEqual(cw.input_image(created), "Alice_Qwen_Alpha_2_Bare_00001_.png")

    def test_make_starts_another_engine_from_its_qwen_twins_input(self):
        with tempfile.TemporaryDirectory(dir=cw.ROOT / "tmp") as tmp:
            root = pathlib.Path(tmp)
            template = root / "template.json"
            template.write_text(json.dumps({"nodes": [{"type": "LoadImage", "widgets_values": ["initial.png", "image"]}]}), encoding="utf-8")
            cfg = {"photos": {}, "inputs": {}, "templates": {"default": str(template)}, "denoise": {},
                   "engines": {"ideogram": {"template": str(template)}}}
            prompt = root / "edit.txt"
            prompt.write_text(PROMPT_TEXT, encoding="utf-8")

            def index(_cfg, engine="qwen"):
                label = cw.ENGINES[engine]
                return [{"path": prompt, "group": "set-a", "hero": "Alice", "stage": "edit", "family": ["cleanup"],
                         "dirs": ["0_Edit", "cleanup"], "stem": "Alice_Edit_Cleanup", "name": f"Alice_{label}_Edit_Cleanup",
                         "prefix": f"set-a/alice/0_Edit/cleanup/Alice_{label}_Edit_Cleanup", "source": prompt.with_suffix(".json")}]

            output = root / "workflows"
            twin = output / "set-a" / "Alice" / "Alice_Qwen_Edit_Cleanup.json"
            twin.parent.mkdir(parents=True)
            twin.write_text(json.dumps({"nodes": [{"type": "LoadImage", "widgets_values": ["alice_photo.png", "image"]}]}), encoding="utf-8")
            args = types.SimpleNamespace(engine="ideogram", group=None, hero=None, stage=None,
                                         match=None, create=True, dry_run=False, verbose=False, input=None)
            with mock.patch.object(cw, "load_cfg", return_value=cfg), \
                    mock.patch.object(cw, "prompt_index", side_effect=index), \
                    mock.patch.object(cw, "WF", output), \
                    mock.patch.object(cw, "engine_prompt", side_effect=lambda _cfg, _item, text: text), \
                    mock.patch.object(cw, "patch_wf"), \
                    mock.patch.object(cw, "align_size"), \
                    mock.patch.object(cw, "randomize_seed"):
                with contextlib.redirect_stdout(io.StringIO()):
                    cw.cmd_make(args)
            created = cw.read_wf(twin.with_name("Alice_Ideogram_Edit_Cleanup.json"))
            self.assertEqual(cw.input_image(created), "alice_photo.png")

    def test_explicit_collage_default_is_preserved(self):
        collage = "SovereignTerritories_Collage_00001_.png"
        cfg = {"inputs": {"SovereignTerritories": collage}}
        self.assertEqual(cw.default_input(cfg, "SovereignTerritories", "brand", [], set()), collage)
        self.assertIsNone(cw.input_role(cfg, "SovereignTerritories", "brand", []))
        self.assertFalse(cw.PLACEHOLDER_WORKFLOW_INPUT.search(collage))

    def test_make_uses_source_text_mode_without_rebuilding_existing_graphs(self):
        base = "sovereign-territories/brand/"
        slug = "brand/"
        icon = f"{base}{slug}icon/brand-brand-icon-example.json"
        edit = f"{base}{slug}edit/brand-brand-harmonize.json"
        root = source_world(self, [icon, edit])
        source = root / "data/art/_sets" / icon
        source.write_text('{"workflowMode": "text-to-image"}', encoding="utf-8")
        templates = {}
        image_nodes = [{"type": "LoadImage", "widgets_values": ["template.png", "image"]}]
        for key, nodes in (("text", []), ("default", image_nodes), ("brand", image_nodes)):
            master = root / f"{key}.json"
            graph = {
                "extra": {"fixtureMaster": key},
                "definitions": {"subgraphs": [{"id": "prompt"}]},
                "nodes": [*nodes, {"type": "prompt", "widgets_values": ["", ""]},
                          {"type": "SaveImage", "widgets_values": [""]}],
            }
            master.write_text(json.dumps(graph), encoding="utf-8")
            templates[key] = str(master)
        templates["byStage"] = {"brand": templates.pop("brand")}
        cfg = {"templates": templates, "inputs": {"Brand": "collage.png"}}
        output = root / "workflows"
        args = types.SimpleNamespace(engine="qwen", group=None, hero=None, stage=None,
                                     match=None, create=True, dry_run=False, verbose=False, input=None)
        with mock.patch.object(cw, "load_cfg", return_value=cfg), \
                mock.patch.object(cw, "WF", output), contextlib.redirect_stdout(io.StringIO()):
            cw.cmd_make(args)
            targets = output / "sovereign-territories" / "Brand"
            self.assertIsNone(cw.input_image(cw.read_wf(targets / "Brand_Qwen_Brand_Icon_Example.json")))
            edit_path = targets / "Brand_Qwen_Brand_Harmonize.json"
            graph = cw.read_wf(edit_path)
            self.assertEqual(graph["extra"]["fixtureMaster"], "brand")
            self.assertEqual(cw.input_image(graph), "collage.png")
            graph["nodes"][0]["widgets_values"][0] = "my-selection.png"
            cw.write_wf(edit_path, graph)
            cw.cmd_make(args)
            self.assertEqual(cw.input_image(cw.read_wf(edit_path)), "my-selection.png")
            source.write_text('{"workflowMode": "invalid"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported workflowMode"):
                cw.cmd_make(args)

    def test_make_moves_existing_workflow_denoise_with_the_template_and_keeps_the_input(self):
        rel = "set-a/alice/5_Scenes/glamour/alice-scene-glamour.json"
        root = source_world(self, [rel])
        prompt = root / cw.source_naming.parse(root / "data/art/_sets" / rel).prompt_path
        master = root / "master.json"
        master.write_text(json.dumps({
            "definitions": {"subgraphs": [{"id": "prompt"}]},
            "nodes": [{"type": "LoadImage", "widgets_values": ["template.png", "image"]},
                      {"type": "prompt", "widgets_values": ["", "", 1.0],
                       "widgets_values_named": {"positive": "", "negative": "", "denoise": 1.0}},
                      {"type": "SaveImage", "widgets_values": [""]}]}), encoding="utf-8")
        cfg = {"templates": {"default": str(master)}, "denoise": {"pick": "high", "default": 0.9}}
        output = root / "workflows"
        args = types.SimpleNamespace(engine="qwen", group=None, hero=None, stage=None,
                                     match=None, create=True, dry_run=False, verbose=False, input=None)
        with mock.patch.object(cw, "load_cfg", return_value=cfg), \
                mock.patch.object(cw, "WF", output), contextlib.redirect_stdout(io.StringIO()):
            prompt.write_text("=== x ===\nDenoise ~0.7-0.8.\n\nprompt:\n\nhello\n\n----------\nnegative prompt:\n\nbad\n", encoding="utf-8")
            cw.cmd_make(args)
            path = next(output.rglob("*.json"))
            graph = cw.read_wf(path)
            self.assertEqual(cw.get_denoise(graph), 0.8)
            graph["nodes"][0]["widgets_values"][0] = "my-selection.png"
            identity = graph.get("id")
            cw.write_wf(path, graph)
            # A shared piece edit or template change reaches the graph only as new prompt text and header.
            prompt.write_text("=== x ===\nDenoise ~0.85-0.95.\n\nprompt:\n\nhello again\n\n----------\nnegative prompt:\n\nbad\n", encoding="utf-8")
            cw.cmd_make(args)
        graph = cw.read_wf(path)
        self.assertEqual(cw.get_denoise(graph), 0.95)
        self.assertEqual(graph["nodes"][1]["widgets_values"][2], 0.95)
        self.assertIn("hello again", graph["nodes"][1]["widgets_values"][0])
        self.assertEqual(cw.input_image(graph), "my-selection.png")
        self.assertEqual(graph.get("id"), identity)
        self.assertEqual(list(output.rglob("*.json")), [path], "a text change never renames or relocates the graph")

    def test_make_rebuild_takes_the_master_layout_and_keeps_the_input(self):
        rel = "set-a/alice/5_Scenes/glamour/alice-scene-glamour.json"
        root = source_world(self, [rel])
        master = root / "master.json"
        graph = {"definitions": {"subgraphs": [{"id": "prompt"}]},
                 "nodes": [{"id": 1, "type": "LoadImage", "pos": [0, 0], "widgets_values": ["template.png", "image"]},
                           {"id": 3, "type": "prompt", "widgets_values": ["", "", 1.0],
                            "widgets_values_named": {"positive": "", "negative": "", "denoise": 1.0}},
                           {"id": 2, "type": "SaveImage", "pos": [0, 0], "widgets_values": [""]}]}
        master.write_text(json.dumps(graph), encoding="utf-8")
        cfg = {"templates": {"default": str(master)}, "denoise": {"pick": "high", "default": 0.9}}
        output = root / "workflows"
        args = types.SimpleNamespace(engine="qwen", group=None, hero=None, stage=None, match=None, create=True,
                                     rebuild=False, dry_run=False, verbose=False, input=None)
        with mock.patch.object(cw, "load_cfg", return_value=cfg), \
                mock.patch.object(cw, "WF", output), contextlib.redirect_stdout(io.StringIO()):
            cw.cmd_make(args)
            path = next(output.rglob("*.json"))
            built = cw.read_wf(path)
            built["nodes"][0]["widgets_values"][0] = "my-selection.png"
            cw.write_wf(path, built)
            graph["nodes"][0]["pos"] = [-500, 120]
            master.write_text(json.dumps(graph), encoding="utf-8")
            cw.cmd_make(args)
            self.assertEqual(cw.read_wf(path)["nodes"][0]["pos"], [0, 0], "make alone never changes a layout")
            args.rebuild = True
            cw.cmd_make(args)
        rebuilt = cw.read_wf(path)
        self.assertEqual(rebuilt["nodes"][0]["pos"], [-500, 120])
        self.assertEqual(cw.input_image(rebuilt), "my-selection.png")
        self.assertEqual(rebuilt["id"], built["id"])

    def test_input_sync_recognizes_workflow_placeholders_but_not_the_collage(self):
        self.assertTrue(sync_inputs.is_placeholder("Alice_Qwen_Alpha_2_Bare_00000.png"))
        self.assertTrue(sync_inputs.is_placeholder("Alice_Qwen_Alpha_2_Bare_00001_.png"))
        self.assertFalse(sync_inputs.is_placeholder("SovereignTerritories_Collage_00001_.png"))
        self.assertTrue(sync_inputs.is_placeholder("CHOOSE_PRIME_CUSTOM_IMAGE.png"))
        self.assertTrue(sync_inputs.is_placeholder("Female_Qwen_Scene_Modern_Beach_00001_.png"))
        self.assertFalse(sync_inputs.is_placeholder("Female_Qwen_Scene_Modern_Beach_00002_.png"))
        self.assertFalse(sync_inputs.is_placeholder("Female_Qwen_Alpha_1_Prime_00020_.png"))
        self.assertTrue(sync_inputs.is_placeholder("alpha_male_photo_944x1104.png"))
        self.assertFalse(sync_inputs.is_placeholder("molly_duval_image_7500527121164427158_944x1104.png"))


class WorkflowImageSetTests(unittest.TestCase):
    """Identity image sets: size-free IDs resolve per workspace size and library; unwanted items are only listed until pruned."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(dir=cw.ROOT / "tmp"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        env = mock.patch.dict(os.environ, {}, clear=False)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(cw.STANDARD_SIZE_ENV, None)
        os.environ.pop("SOVEREIGN_TERRITORIES_PRODUCTION_ROOT", None)
        self.universes = self.tmp / "Universes"
        self.dest = self.tmp / "inputs" / "Test"
        self.cfg = {
            "paths": {"productionRoot": str(self.universes), "currentLibrary": "main"},
            "standardSize": [944, 1104],
            "workflowImages": {"libraries": ["main", "people"],
                               "sets": {"Angels/Angelica": ["image_1", "image_2"], "Models/catalina_moreno": ["pic_9"]}},
            "workspaces": {"Test": {"imageSets": ["Angels", "Models"], "standardSize": [1248, 1664]},
                           "Plain": {}},
        }

    def photo(self, library, person, stem, size):
        path = self.universes / library / person / size / "gallery" / "full" / f"{stem}_{size}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x")
        return path

    def test_image_id_drops_person_crop_and_size(self):
        self.assertEqual(workflow_images.image_id("angelica_vale_image_7508203306632658676_head_944x1104.png"),
                         "image_7508203306632658676")
        self.assertEqual(workflow_images.image_id("catalina_moreno_pic_06e8ddb4_1248x1664.png"), "pic_06e8ddb4")

    def test_workspace_size_prefers_env_then_workspace_then_global(self):
        self.assertEqual(cw.workspace_size(self.cfg, "Test"), (1248, 1664))
        self.assertEqual(cw.workspace_size(self.cfg, "Plain"), (944, 1104))
        self.assertIs(cw.workspace_cfg(self.cfg, "Plain"), self.cfg)
        self.assertEqual(cw.workspace_cfg(self.cfg, "Test")["standardSize"], [1248, 1664])
        os.environ[cw.STANDARD_SIZE_ENV] = "1024x1024"
        self.assertEqual(cw.workspace_size(self.cfg, "Test"), (1024, 1024))

    def test_machine_size_and_libraries_replace_the_tracked_ones_on_this_machine_only(self):
        local = self.tmp / "machine-tuning.local.json"
        local.write_text(json.dumps({"workflows": {"standardSize": [944, 1104], "imageLibraries": ["people"]}}), encoding="utf-8")
        self.cfg["workspaces"]["Test"]["imageLibraries"] = ["main"]
        with mock.patch.object(cw.machine_tuning, "LOCAL", local):
            self.assertEqual(cw.workspace_size(self.cfg, "Test"), (944, 1104))
            self.assertIs(cw.workspace_cfg(self.cfg, "Test"), self.cfg)
            self.assertEqual([u.name for u in workflow_images.libraries(self.cfg, "Test")], ["people"])
            wanted = self.photo("people", "Models/Catalina Moreno", "catalina_moreno_pic_9", "944x1104")
            self.assertEqual(workflow_images.resolve(self.cfg, "Test", "Models/catalina_moreno", ["pic_9"]), {"pic_9": wanted})
            os.environ[cw.STANDARD_SIZE_ENV] = "1024x1024"
            self.assertEqual(cw.workspace_size(self.cfg, "Test"), (1024, 1024))
        self.assertEqual(cw.workspace_size(self.cfg, "Test"), (1024, 1024))
        del os.environ[cw.STANDARD_SIZE_ENV]
        self.assertEqual(cw.workspace_size(self.cfg, "Test"), (1248, 1664))
        self.assertEqual([u.name for u in workflow_images.libraries(self.cfg, "Test")], ["main"])

    def test_plan_copies_at_workspace_size_and_lists_unwanted_items(self):
        wanted = self.photo("main", "Angels/Angelica", "angelica_vale_image_1", "1248x1664")
        self.photo("main", "Angels/Angelica", "angelica_vale_image_2", "944x1104")  # wrong size only
        self.photo("people", "Models/Catalina Moreno", "catalina_moreno_pic_9", "1248x1664")  # second library
        (self.dest / "Angels" / "Angelica").mkdir(parents=True)
        (self.dest / "Angels" / "Angelica" / "old_image_7_944x1104.png").write_bytes(b"x")
        (self.dest / "Angels" / "Angelica" / "angelica_vale_image_2_1248x1664.png").write_bytes(b"x")  # missing upstream: kept
        (self.dest / "Angels" / "Angelica" / "angelica_vale_image_2_944x1104.png").write_bytes(b"x")  # other size: unlisted
        (self.dest / "Angels" / "Nobody").mkdir()
        (self.dest / "3d").mkdir()
        (self.dest / "loaded.png").write_bytes(b"x")
        (self.dest / "stale.png").write_bytes(b"x")
        p = workflow_images.plan(self.cfg, "Test", self.dest, {"loaded.png"})
        self.assertEqual(sorted(s.name for s, _ in p["copy"]), ["angelica_vale_image_1_1248x1664.png", "catalina_moreno_pic_9_1248x1664.png"])
        self.assertIn((wanted, self.dest / "Angels" / "Angelica" / wanted.name), p["copy"])
        self.assertEqual(p["missing"], [("Angels/Angelica", "image_2")])
        self.assertEqual([x.name for x in p["unlisted"]], ["angelica_vale_image_2_944x1104.png", "old_image_7_944x1104.png"])
        self.assertEqual(sorted(x.name for x in p["unassigned"]), ["3d", "Nobody"])
        self.assertEqual([x.name for x in p["unloaded"]], ["stale.png"])

    def test_workspace_without_sets_keeps_its_subfolders(self):
        dest = self.tmp / "inputs" / "Plain"
        (dest / "3d").mkdir(parents=True)
        p = workflow_images.plan(self.cfg, "Plain", dest, set())
        self.assertEqual(p["unassigned"], [])

    def test_sync_lists_without_prune_and_backs_up_with_prune(self):
        self.photo("main", "Angels/Angelica", "angelica_vale_image_1", "1248x1664")
        (self.dest / "3d").mkdir(parents=True)
        (self.dest / "stale.png").write_bytes(b"x")
        backup = self.tmp / "backups"
        with mock.patch.object(cw, "workspace_backup_root", return_value=backup), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sync_inputs.sync_sets(self.cfg, "Test", self.dest, set(), True, False, "run1"), 2)
            self.assertTrue((self.dest / "3d").is_dir() and (self.dest / "stale.png").is_file())
            self.assertTrue((self.dest / "Angels" / "Angelica" / "angelica_vale_image_1_1248x1664.png").is_file())
            sync_inputs.sync_sets(self.cfg, "Test", self.dest, set(), True, True, "run1")
        self.assertFalse((self.dest / "3d").exists() or (self.dest / "stale.png").exists())
        self.assertTrue((backup / "run1" / "inputs" / "3d").is_dir())
        self.assertTrue((backup / "run1" / "inputs" / "stale.png").is_file())

    def test_workspace_refuses_universes_of_another_size(self):
        self.cfg["workflowImages"]["libraries"] = ["main", "people", "absent"]
        for name in ("main", "people"):
            (self.universes / name).mkdir(parents=True)
        (self.universes / "main" / cw.STANDARD_SIZE_MARKER).write_text('{"standardSize": [1248, 1664]}', encoding="utf-8")
        self.assertEqual([(u.name, s) for u, s in workflow_images.size_mismatches(self.cfg, "Test")], [("people", (944, 1104))])
        self.assertEqual([u.name for u, _ in workflow_images.size_mismatches(self.cfg, "Plain")], ["main"])
        with self.assertRaises(SystemExit) as refused:
            workflow_images.require_matching_sizes(self.cfg, ["Test"])
        self.assertIn("Test is 1248x1664 but Universe people is 944x1104", str(refused.exception.code))
        (self.universes / "people" / cw.STANDARD_SIZE_MARKER).write_text('{"standardSize": [1248, 1664]}', encoding="utf-8")
        workflow_images.require_matching_sizes(self.cfg, ["Test"])

    def test_likeness_size_follows_global_config_then_trial_override(self):
        config = self.tmp / "workspaces.json"
        config.write_text('{"standardSize": [1248, 1664]}', encoding="utf-8")
        with mock.patch.object(cw, "CFG_PATH", config):
            self.assertEqual(cw.likeness_size(), (1248, 1664))
            os.environ[cw.STANDARD_SIZE_ENV] = "944x1104"
            self.assertEqual(cw.likeness_size(), (944, 1104))
            del os.environ[cw.STANDARD_SIZE_ENV]
            config.write_text("{}", encoding="utf-8")
            self.assertEqual(cw.likeness_size(), cw.DEFAULT_STANDARD_SIZE)


class WorkflowSubsectionTests(unittest.TestCase):
    """Siblings sharing an output folder each get a subsection folder; only the SaveImage path changes."""

    ROOT = "sovereign-females/female/"

    def items(self, sources):
        source_world(self, [self.ROOT + source for source in sources])
        return {item["stem"]: item["prefix"] for item in cw.prompt_index(cw.load_cfg())}

    def test_exact_primary_and_suffix_variants_change_only_the_saveimage_path(self):
        prefixes = self.items([
            "0_Edit/background/female-edit-background-fixture.json",
            "0_Edit/background/female-edit-background-fixture-basic.json",
            "1_Alpha/1_Prime/ordered/female-alpha-prime-ordered-3qg.json",
            "1_Alpha/1_Prime/ordered/female-alpha-prime-ordered-3qr.json",
            "1_Alpha/1_Prime/ordered/female-alpha-prime-ordered-3ql.json",
            "1_Alpha/1_Prime/ordered/female-alpha-prime-ordered-variant.json",
        ])
        self.assertEqual(prefixes, {
            "Female_Edit_Background_Fixture": self.ROOT + "0_Edit/background/Female_Qwen_Edit_Background_Fixture",
            "Female_Edit_Background_Fixture_Basic": self.ROOT + "0_Edit/background/Basic/Female_Qwen_Edit_Background_Fixture_Basic",
            "Female_Alpha_1_Prime_Ordered_3QG": self.ROOT + "1_Alpha/1_Prime/ordered/3G/Female_Qwen_Alpha_1_Prime_Ordered_3QG",
            "Female_Alpha_1_Prime_Ordered_3QR": self.ROOT + "1_Alpha/1_Prime/ordered/3R/Female_Qwen_Alpha_1_Prime_Ordered_3QR",
            "Female_Alpha_1_Prime_Ordered_3QL": self.ROOT + "1_Alpha/1_Prime/ordered/3L/Female_Qwen_Alpha_1_Prime_Ordered_3QL",
            "Female_Alpha_1_Prime_Ordered_Variant": self.ROOT + "1_Alpha/1_Prime/ordered/Variant/Female_Qwen_Alpha_1_Prime_Ordered_Variant",
        })

    def test_full_remaining_words_and_a_folder_named_base(self):
        prefixes = self.items([
            "3_Layers/bikini/female-layer-angelic-pastel-bikini.json",
            "3_Layers/bikini/female-layer-armor-bikini.json",
            "3_Layers/one-piece/female-layer-cutout-monokini.json",
            "3_Layers/one-piece/female-layer-one-piece.json",
            "3_Layers/custom-silhouette/female-layer-custom-silhouette-one.json",
            "3_Layers/custom-silhouette/female-layer-alternative.json",
        ])
        self.assertEqual(prefixes, {
            "Female_Layer_Angelic_Pastel_Bikini": self.ROOT + "3_Layers/bikini/Angelic-Pastel-Bikini/Female_Qwen_Layer_Angelic_Pastel_Bikini",
            "Female_Layer_Armor_Bikini": self.ROOT + "3_Layers/bikini/Armor-Bikini/Female_Qwen_Layer_Armor_Bikini",
            "Female_Layer_Cutout_Monokini": self.ROOT + "3_Layers/one-piece/Cutout-Monokini/Female_Qwen_Layer_Cutout_Monokini",
            "Female_Layer_One_Piece": self.ROOT + "3_Layers/one-piece/Female_Qwen_Layer_One_Piece",
            "Female_Layer_Custom_Silhouette_One": self.ROOT + "3_Layers/custom-silhouette/Custom-Silhouette-One/Female_Qwen_Layer_Custom_Silhouette_One",
            "Female_Layer_Alternative": self.ROOT + "3_Layers/custom-silhouette/Alternative/Female_Qwen_Layer_Alternative",
        })


class SeedTests(unittest.TestCase):
    """A generated workflow draws a new seed each run."""

    @staticmethod
    def wf(control):
        return {"nodes": [], "definitions": {"subgraphs": [{"nodes": [
            {"type": "KSampler", "widgets_values": [43, control, 8, 1, "euler", "simple", 1], "widgets_values_named": {"seed": 43, "control_after_generate": control}},
            {"type": "RandomNoise", "widgets_values": [1, control], "widgets_values_named": {"noise_seed": 1, "control_after_generate": control}},
            {"type": "CLIPTextEncode", "widgets_values": ["fixed", "fixed"]}]}]}}

    def test_fixed_controls_become_randomize_and_a_random_one_is_left_alone(self):
        wf = self.wf("fixed")
        self.assertTrue(cw.randomize_seed(wf))
        nodes = wf["definitions"]["subgraphs"][0]["nodes"]
        self.assertEqual([nodes[0]["widgets_values"][1], nodes[1]["widgets_values"][1]], ["randomize", "randomize"])
        self.assertEqual((nodes[0]["widgets_values_named"]["control_after_generate"], nodes[0]["widgets_values"][0]), ("randomize", 43), "the seed value is kept")
        self.assertEqual(nodes[2]["widgets_values"], ["fixed", "fixed"], "other nodes are not touched")
        self.assertFalse(cw.randomize_seed(wf))

    def test_every_template_draws_a_new_seed(self):
        for p in sorted(cw.ROOT.glob("workflows/_templates/ST*.json")):
            self.assertFalse(cw.randomize_seed(cw.read_wf(p)), f"{p.name} has a fixed seed control")


class DuplicateStatusTests(unittest.TestCase):
    def test_status_reports_generated_duplicates_and_keeps_custom_role_distinct(self):
        with World() as w:
            name = "Alice_Qwen_Alpha_1_Prime.json"
            w.master(name, MASTER)
            w.put("A-Home", name, MASTER)
            w.put("A-Home", f"legacy/copy/{name}", MASTER)
            w.put("A-Home", f"_custom/Shots/{name}", {"nodes": [], "id": "custom"})
            duplicate_repo = w.repo / "another-set" / "Alice" / name
            cw.write_wf(duplicate_repo, MASTER)

            out, code = w.run("status", "-w", "A-Home")

            self.assertIsNone(code)
            self.assertIn("repository generated-name duplicates:", out)
            self.assertIn(f"another-set/Alice/{name}", out)
            self.assertIn(f"duplicate-generated ({name})", out)
            self.assertIn(f"legacy/copy/{name}", out)
            self.assertIn(f"same basename, distinct roles ({name})", out)
            self.assertIn(f"custom [Shots/{name}]", out)
            checked, code = w.run("status", "--workspace", "A-Home", "--check")
            self.assertIn(f"duplicate-generated ({name})", checked)
            self.assertIn("status check failed", code)

    def test_check_fails_on_a_missing_install_only_when_the_workspace_is_active(self):
        with World() as w:
            shutil.rmtree(w.tmp / "installs" / "Planned")
            out, code = w.run("status", "--workspace", "Planned", "--check")
            self.assertIn("Planned: workspace not found", out)
            self.assertIn("not checked until active", out)
            self.assertIsNone(code)
            _, code = w.run("status", "--workspace", "Ghost", "--check")
            self.assertIn("status check failed", code)


class V3DeployTests(unittest.TestCase):
    """deploy --version V3: path-keyed short names beside their V2 twins, conservative with differing files."""

    @staticmethod
    def placement(w, short, stage_dir="scene", stage="scene"):
        repo = w.tmp / "v3" / "set-a" / "Alice" / stage_dir / short
        cw.write_wf(repo, {"nodes": [{"id": 1, "type": "LoadImage", "widgets_values": ["template.png", "image"]}],
                           "extra": {"st_version": "V3", "st_set": "set-a"}})
        item = {"group": "set-a", "hero": "Alice", "stage": stage, "engine": "qwen21", "name": f"Alice_Qwen21_{short}"}
        return {"item": item, "repo": repo, "key": f"set-a/Alice/{stage_dir}/{short}",
                "shared": pathlib.Path("alice", stage_dir, short), "own": pathlib.Path(stage_dir, short)}

    def run_deploy(self, w, placements, *extra):
        import v3_deploy
        w.cfg["workspaces"]["A-Home"]["v2"] = True
        (w.tmp / "installs" / "A-Home" / "ComfyUI" / "custom_nodes").mkdir(parents=True, exist_ok=True)
        w.run("nodes", "-w", "A-Home")
        with mock.patch.object(v3_deploy, "placements", lambda cfg: placements):
            out, code = w.run("deploy", "--version", "V3", "--hero", "Alice", "-w", "A-Home", *extra)
        self.assertIsNone(code, out)
        return out

    def test_short_names_go_beside_their_twins_and_a_differing_file_is_kept_unless_rebuilt(self):
        with World() as w:
            one, other = self.placement(w, "Glamour.json"), self.placement(w, "Glamour.json", "other_scene")
            self.assertIn("2 new (dry run)", self.run_deploy(w, [one, other], "--preview"))
            self.assertFalse(list(w.dir("A-Home").rglob("Glamour.json")), "a preview writes nothing")
            self.assertIn("2 new", self.run_deploy(w, [one, other], "--apply"))
            target = w.dir("A-Home") / "alice" / "scene" / "Glamour.json"
            self.assertEqual(cw.read_wf(target)["extra"]["st_version"], "V3")
            edited = cw.read_wf(target)
            edited["nodes"][0]["widgets_values"][0] = "mine.png"
            edited["nodes"].append({"id": 2, "type": "Note"})
            cw.write_wf(target, edited)
            out = self.run_deploy(w, [one, other], "--apply")
            self.assertIn("DIFFERS", out)
            self.assertEqual(cw.read_wf(target), edited, "kept without --mode rebuild")
            self.assertIn("1 updated", self.run_deploy(w, [one, other], "--apply", "--mode", "rebuild"))
            rebuilt = cw.read_wf(target)
            self.assertEqual((len(rebuilt["nodes"]), cw.input_image(rebuilt)), (1, "mine.png"), "rebuilt, keeping the input")
            status, _ = w.run("status", "-w", "A-Home")
            self.assertNotIn("duplicate-generated (Glamour.json)", status, "V3 short names may repeat by path")

    def test_a_workflow_make_no_longer_generates_is_removed_after_a_backup_and_hand_made_ones_stay(self):
        with World() as w:
            kept, retired = self.placement(w, "Pose.json"), self.placement(w, "Pose_Relaxed_Front.json")
            self.run_deploy(w, [kept, retired], "--apply")
            folder = w.dir("A-Home") / "alice" / "scene"
            custom = w.dir("A-Home") / "alice" / "_custom" / "scene"
            cw.write_wf(folder / "Mine.json", {"nodes": [], "extra": {"st_version": "V3"}})  # no set: not generated
            cw.write_wf(custom / "Pose_Relaxed_Front.json", cw.read_wf(retired["repo"]))
            self.assertIn("1 removed (dry run)", self.run_deploy(w, [kept], "--preview"))
            self.assertTrue((folder / "Pose_Relaxed_Front.json").exists(), "a preview removes nothing")
            out = self.run_deploy(w, [kept], "--apply")
            self.assertIn("remove   A-Home/alice/scene/Pose_Relaxed_Front.json", out)
            self.assertEqual(sorted(p.name for p in folder.glob("*.json")), ["Mine.json", "Pose.json"])
            self.assertTrue((custom / "Pose_Relaxed_Front.json").exists(), "_custom is never touched")
            self.assertTrue(list((w.tmp).rglob("Pose_Relaxed_Front.json")), "backed up first")

    def test_placements_cover_a_collapsed_file_and_an_engine_copy_from_their_folders_source(self):
        import types
        import v3_deploy
        import v3_workflows
        item = {"group": "set-a", "hero": "Alice", "stage": "pose", "engine": "qwen21", "name": "Alice_Qwen21_Pose_Front"}
        src = types.SimpleNamespace(dirs=("0_Edit", "pose"), install_dir="alice/0_Edit/pose")
        files = {k: pathlib.Path(k) for k in ("set-a/Alice/0_Edit/pose/Pose.json", "set-a/Alice/0_Edit/pose/qwen/Pose.json",
                                                "set-a/Alice/0_Edit/gone/Gone.json")}
        with mock.patch.object(v3_workflows, "items", lambda cfg: [item]), \
                mock.patch.object(v3_workflows, "relative_path", lambda i: pathlib.Path("0_Edit/pose/Pose_Front.json")), \
                mock.patch.object(v3_workflows, "repo_workflows", lambda: files), \
                mock.patch.object(cw, "source_of", lambda name: src):
            got = {p["key"]: p["shared"].as_posix() for p in v3_deploy.placements({})}
        self.assertEqual(got, {"set-a/Alice/0_Edit/pose/Pose.json": "alice/0_Edit/pose/Pose.json",
                               "set-a/Alice/0_Edit/pose/qwen/Pose.json": "alice/0_Edit/pose/qwen/Pose.json"})

    def test_only_v3_is_known_and_it_takes_no_templates(self):
        with World() as w:
            _, code = w.run("deploy", "--version", "V9", "--hero", "Alice")
            self.assertIn("knows the baseline", str(code))
            _, code = w.run("deploy", "--version", "V3", "--templates")
            self.assertIn("takes only the generated workflows", str(code))


class StageClassTests(unittest.TestCase):
    def test_stage_classes_filter_folder_and_video_as_scene(self):
        studio = types.SimpleNamespace(stage="studio", engine=None)
        scene = types.SimpleNamespace(stage="scene", engine=None)
        self.assertTrue(cw.stage_ok(studio, "Alice_Qwen_Alpha_1_Prime.json"))
        self.assertFalse(cw.stage_ok(studio, "Alice_Qwen_Scene_Glamour.json"))
        self.assertTrue(cw.stage_ok(scene, "Alice_MiniMax_Video_Staged.json"))
        self.assertEqual(cw.route_stage(studio), "poses")
        self.assertEqual(cw.route_stage(scene), "scene")


class RoutingTests(unittest.TestCase):
    def test_generic_heroes_are_not_angel_primes_sources(self):
        angel_heroes = {name.hero for name in cw.source_prompts() if name.group == "angel-primes"}
        self.assertNotIn("Female", angel_heroes)
        self.assertNotIn("Male", angel_heroes)

    def test_generic_homes_are_separate_from_angel_characters(self):
        cfg = cw.load_cfg()
        for stage in ("edit", "alpha", "scene"):
            with self.subTest(stage=stage):
                self.assertEqual(cw.home_workspaces(cfg, "sovereign-females", "Female", stage),
                                 # Sovereign Test keeps a permanent second copy; Viper and the general ComfyUI install are full copies too
                                 ["Sovereign Females", "Sovereign Test", "Viper UI", "Viper VUI", "ComfyUI"])
                self.assertEqual(cw.home_workspaces(cfg, "angel-primes", "Angelica", stage),
                                 ["Angel Primes"])
                self.assertEqual(cw.home_workspaces(cfg, "sovereign-males", "Male", stage),
                                 ["Sovereign Males"])

    def test_home_and_accepts(self):
        with World() as w:
            self.assertTrue(cw.is_home(w.cfg, "A-Home", "set-a", "Alice"))
            self.assertFalse(cw.is_home(w.cfg, "Brand", "set-a", "Alice"), "accepting a set is not being its home")
            self.assertTrue(cw.holds(w.cfg, "Brand", "set-a", "Alice"), "Brand accepts any set")
            self.assertTrue(cw.holds(w.cfg, "Series", "set-a", "Alice"))
            self.assertFalse(cw.holds(w.cfg, "Series", "set-b", "Bob"), "Series accepts only set-a")
            self.assertFalse(cw.holds(w.cfg, "Guest", "set-a", "Alice"), "nothing is held by default")
            self.assertFalse(cw.holds(w.cfg, "Alice-Own", "set-a", "Bob"))

    def test_default_deploy_goes_to_every_home_only(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.run("deploy", "--hero", "Alice")
            self.assertEqual(w.names("A-Home"), ["Alice_Qwen_Scene_One.json"])
            self.assertEqual(w.names("Alice-Own"), ["Alice_Qwen_Scene_One.json"])
            for other in ("Series", "Brand", "Guest"):
                self.assertEqual(w.names(other), [], other)

    def test_a_source_move_then_rename_reaches_every_home_at_the_same_relative_path(self):
        def graph(folder, stem):
            return {"nodes": [{"type": "LoadImage", "widgets_values": ["placeholder.png", "image"]},
                              {"type": "SaveImage", "widgets_values": [f"set-a/Alice/1_Alpha/4_Outfits/{folder}/{stem}"]}]}

        def copies(name):
            return {ws: [p.relative_to(w.dir(ws)) for p in w.dir(ws).rglob(name)] for ws in homes}

        homes = ("A-Home", "Alice-Own")
        old, new = "Alice_Qwen_Alpha_4_Outfit_Halter.json", "Alice_Qwen_Alpha_4_Outfit_Halter_Dress.json"
        with World() as w:
            w.master(old, graph("dresses", old[:-5]))
            w.run("deploy", "--hero", "Alice")
            for ws, paths in copies(old).items():
                self.assertEqual(paths, [cw.workspace_subdir(ws, old) / old], ws)
                self.assertEqual(paths[0].parent.parts[-3:], ("1_Alpha", "4_Outfits", "dresses"), ws)
                installed = cw.read_wf(w.dir(ws) / paths[0])
                installed["nodes"][0]["widgets_values"][0] = f"pick-{ws}.png"
                cw.write_wf(w.dir(ws) / paths[0], installed)

            w.master(old, graph("dresses/halter", old[:-5]))
            out, _ = w.run("deploy", "--hero", "Alice", "--preview")
            self.assertEqual(out.count("move "), len(homes))
            self.assertNotIn("remove ", out)
            w.run("deploy", "--hero", "Alice")
            for ws, paths in copies(old).items():
                self.assertEqual(len(paths), 1, ws)
                self.assertEqual(paths[0].parent.parts[-2:], ("dresses", "halter"), ws)
                self.assertEqual(cw.input_image(cw.read_wf(w.dir(ws) / paths[0])), f"pick-{ws}.png")

            del w.masters[old], w.sources[old[:-5]]
            w.master(new, graph("dresses/halter", new[:-5]))
            w.run("deploy", "--hero", "Alice")
            self.assertEqual(copies(old), {ws: [] for ws in homes}, "a rename retires the old name in every home")
            for ws, paths in copies(new).items():
                self.assertEqual(paths, [cw.workspace_subdir(ws, new) / new], ws)
            self.assertEqual(len(workspace_backups(w, old, *homes)), len(homes))
            self.assertFalse(cw.storage_root(w.cfg, "backup").exists(), "workflow backups never go to the photo library")

            out, _ = w.run("deploy", "--hero", "Alice", "--preview")
            for action in ("new ", "move ", "remove ", "prompt "):
                self.assertNotIn(action, out, "a rerun has nothing left to do")

    def test_explicit_workspace_that_accepts_the_set(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.run("deploy", "--hero", "Alice", "-w", "Series")
            self.assertEqual(w.names("Series"), ["Alice_Qwen_Scene_One.json"])
            self.assertEqual(w.names("A-Home"), [], "an explicit target gets the copy and nothing else does")

    def test_workspace_that_accepts_any_set(self):
        with World() as w:
            w.master("Bob_Qwen_Scene_One.json")
            w.run("deploy", "--hero", "Bob", "-w", "Brand")
            self.assertEqual(w.names("Brand"), ["Bob_Qwen_Scene_One.json"])

    def test_a_workspace_that_neither_homes_nor_accepts_is_refused(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            _out, code = w.run("deploy", "--hero", "Alice", "-w", "Guest")
            self.assertIn("neither home for nor accepts: set-a", str(code))
            self.assertEqual(w.names("Guest"), [])
            w.master("Bob_Qwen_Scene_One.json")
            _out, code = w.run("deploy", "--hero", "Bob", "-w", "Series")
            self.assertIn("neither home for nor accepts: set-b", str(code))
            self.assertEqual(w.names("Series"), [])

    def test_a_filterless_deploy_to_one_workspace_brings_only_its_home_sets(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.master("Bob_Qwen_Scene_One.json")
            w.run("deploy", "--all", "-w", "Series")
            self.assertEqual(w.names("Series"), [], "an accepted set is never published by --all")
            w.run("deploy", "--all", "-w", "B-Home")
            self.assertEqual(w.names("B-Home"), ["Bob_Qwen_Scene_One.json"])

    def test_a_set_without_a_home_stops_the_command(self):
        with World() as w:
            w.master("Cleo_Qwen_Scene_One.json")
            _out, code = w.run("deploy", "--group", "set-orphan")
            self.assertIn("No workspace is home for: set-orphan", str(code))
            for ws in w.cfg["workspaces"]:
                if ws != "Ghost":
                    self.assertEqual(w.names(ws), [], f"{ws} must stay empty")

    def test_deploy_all_fails_loudly_when_any_set_has_no_home(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.master("Cleo_Qwen_Scene_One.json")
            _out, code = w.run("deploy", "--all")
            self.assertIn("set-orphan", str(code))
            self.assertEqual(w.names("A-Home"), [])

    def test_the_old_tier_flag_is_gone(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                cw.main(["deploy", "--hero", "Alice", "--to", "prod"])
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                cw.main(["promote", "--to", "prod", "--hero", "Alice"])

    def test_planned_workspace_is_skipped(self):
        with World() as w:
            w.master("Dana_Qwen_Scene_One.json")
            out, _ = w.run("deploy", "--hero", "Dana")
            self.assertIn("status is 'planned', not active", out)
            self.assertEqual(w.names("Planned"), [])

    def test_missing_install_is_skipped(self):
        with World() as w:
            w.master("Eve_Qwen_Scene_One.json")
            out, _ = w.run("deploy", "--hero", "Eve")
            self.assertIn("workspace not created yet", out)
            self.assertFalse(w.dir("Ghost").exists())

    def test_workspace_ready(self):
        with World() as w:
            self.assertEqual(cw.workspace_ready(w.cfg, "A-Home"), (True, ""))
            self.assertFalse(cw.workspace_ready(w.cfg, "Planned")[0])
            self.assertFalse(cw.workspace_ready(w.cfg, "Ghost")[0])
            self.assertFalse(cw.workspace_ready(w.cfg, "Nope")[0])

    def test_templates_go_to_the_templates_workspace(self):
        with World() as w:
            tpl = w.repo / "_templates"
            cw.write_wf(tpl / "ST1_Test.json", MASTER)
            cw.write_wf(tpl / "ST1_Test_V2.json", MASTER)
            cw.write_wf(tpl / "ST1_Test_V3.json", MASTER)
            cw.write_wf(w.dir("Brand") / "ST2_Old.json", MASTER)  # an older deploy left this one in the root
            cw.write_wf(w.dir("Brand") / "ST3_Gone.json", MASTER)
            repo = {"ST1_Test.json": tpl / "ST1_Test.json", "ST1_Test_V2.json": tpl / "ST1_Test_V2.json",
                    "ST1_Test_V3.json": tpl / "ST1_Test_V3.json"}
            with mock.patch.object(cw, "template_files", lambda cfg: repo), \
                    mock.patch.object(cw, "archived_templates", lambda cfg: {"ST3_Gone.json"}):
                out, _ = w.run("deploy", "--templates")
                self.assertEqual(w.names("Brand"), ["ST1_Test.json", "ST2_Old.json"])
                self.assertTrue((w.dir("Brand") / "_templates" / "ST1_Test.json").is_file())
                self.assertTrue((w.dir("Brand") / "_templates" / "ST2_Old.json").is_file())
                self.assertIn("2 V2/V3 held back", out)
                self.assertEqual(w.names("A-Home"), [])
                out, _ = w.run("deploy", "--templates")
            self.assertIn("1 aligned", out)
            self.assertNotIn("move", out)

    def test_deploy_carries_the_generated_denoise_and_keeps_the_chosen_input(self):
        def graph(text, denoise, image="template.png"):
            return {"id": "g", "definitions": {"subgraphs": [{"id": "sg"}]}, "nodes": [
                {"type": "LoadImage", "widgets_values": [image, "image"]},
                {"type": "sg", "widgets_values": [text, "bad", denoise],
                 "widgets_values_named": {"positive": text, "negative": "bad", "denoise": denoise}},
                {"type": "SaveImage", "widgets_values": [""]}]}

        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name, graph("hello", 0.9))
            w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            copy = next(w.dir("A-Home").rglob(name))
            cw.write_wf(copy, graph("hello", 0.6, "my-selection.png"))
            out, code = w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            self.assertIsNone(code)
            self.assertIn("denoise set to the generated value", out)
            self.assertEqual(cw.get_denoise(cw.read_wf(copy)), 0.9)
            w.master(name, graph("changed", 0.95))
            w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            deployed = cw.read_wf(copy)
            self.assertEqual((cw.get_values(deployed)[0], cw.get_denoise(deployed)), ("changed", 0.95))
            self.assertEqual(cw.input_image(deployed), "my-selection.png")


class V2WorkspaceTests(unittest.TestCase):
    NAME = "Alice_Qwen_Scene_One.json"

    @staticmethod
    def graph(text, image="template.png", prefix="set-a/Alice/scene/Alice_Scene_One"):
        return {"id": "g", "last_node_id": 3, "last_link_id": 0, "links": [], "definitions": {"subgraphs": [{"id": "sg"}]}, "nodes": [
            {"id": 1, "type": "LoadImage", "widgets_values": [image, "image"],
             "outputs": [{"name": "IMAGE", "links": None}, {"name": "MASK", "links": None}]},
            {"id": 2, "type": "sg", "widgets_values": [text, "bad"], "widgets_values_named": {"positive": text, "negative": "bad"}},
            {"id": 3, "type": "SaveImage", "widgets_values": [prefix]}]}

    @staticmethod
    def state(wf):
        return cw.get_values(wf)[0], cw.input_image(wf), cw.node_of(wf, "SaveImage")["widgets_values"][0], cw.v2_workflows.is_v2(wf)

    def world(self, w, **flags):
        w.cfg["workspaces"]["A-Home"].update(flags)
        (w.tmp / "installs" / "A-Home" / "ComfyUI" / "custom_nodes").mkdir(parents=True, exist_ok=True)

    def deploy(self, w):
        out, code = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--workspace-backups")  # unique backup stamps for quick reruns
        self.assertIsNone(code, out)
        return out

    def static_copy(self, w):
        return w.dir("A-Home") / cw.STATIC_DIR / "Alice" / "scene" / self.NAME

    def test_node_install_lists_every_shipped_node_file(self):
        shipped = {p.relative_to(cw.NODE_SOURCE).as_posix() for p in cw.NODE_SOURCE.rglob("*")
                   if p.is_file() and p.suffix in (".py", ".js") and "tests" not in p.parts and "__pycache__" not in p.parts}
        self.assertEqual(shipped, set(cw.NODE_FILES))

    def test_the_shipped_engine_module_is_generated_from_the_engines_config(self):
        cfg = cw.load_cfg()
        self.assertEqual(cw.ENGINES_MODULE.read_text(encoding="utf-8"), cw.engines_module_text(cfg),
                         "run bin\\comfy-nodes.cmd --apply after changing workflows/workspaces.json engines")
        added = copy.deepcopy(cfg["engines"])
        added["magicflow"] = {"label": "MagicFlow", "models": ["magic_flow"]}
        registry = cw.source_naming.engine_registry(added, cfg["versions"])
        self.assertEqual(registry["engines"]["magicflow"]["folder"], "magicflow", "a new engine needs only its entry")
        self.assertEqual(registry["engines"][registry["standard"]]["folder"], "")
        self.assertEqual(registry["standard"], registry["standardByVersion"][registry["baseline"]])
        for versions, message in [({**cfg["versions"], "active": ["V2", "V3", "V4"]}, "one or two"),
                                  ({**cfg["versions"], "baseline": "V4"}, "baseline"),
                                  ({**cfg["versions"], "V3": {"standard": "minimax"}}, "standard image engine"),
                                  ({**cfg["versions"], "V3": {}}, "standard image engine")]:
            with self.assertRaisesRegex(ValueError, message):
                cw.source_naming.engine_registry(added, versions)

    def test_engine_folders_follow_each_versions_standard_engine(self):
        dirs = cw.source_naming.engine_dirs
        self.assertEqual([dirs(e) for e in ("qwen", "qwen21", "firered", "minimax")], [(), ("qwen21",), ("firered",), ()])
        self.assertEqual([dirs(e, "V3") for e in ("qwen", "qwen21", "firered", "minimax")],
                         [("qwen",), (), ("firered",), ()], "in V3 Qwen21 is standard and Qwen an ordinary engine")
        with self.assertRaisesRegex(ValueError, "not an active template version"):
            dirs("qwen", "V7")

    def test_v2_root_and_static_twin_follow_the_repo_and_keep_inputs(self):
        with World() as w:
            self.world(w, v2=True, static=True)
            w.master(self.NAME, self.graph("hello"))
            out, code = w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            self.assertIn("nodes", str(code))
            self.assertFalse(list(w.dir("A-Home").rglob("*.json")))
            w.run("nodes", "-w", "A-Home")
            self.assertEqual(cw.node_changes(w.cfg, "A-Home"), [])
            node_dir = cw.comfy_dir(w.cfg, "A-Home") / "custom_nodes" / cw.NODE_PACKAGE
            retired = node_dir / cw.RETIRED_NODE_FILES[0]
            retired.write_text("// old panel", encoding="utf-8")
            self.assertEqual(cw.node_changes(w.cfg, "A-Home"), [(cw.RETIRED_NODE_FILES[0], "remove")])
            w.run("nodes", "-w", "A-Home")
            self.assertFalse(retired.exists(), "a retired node file is removed so ComfyUI stops loading it")
            self.assertEqual(cw.node_changes(w.cfg, "A-Home"), [])
            installed = cw.comfy_dir(w.cfg, "A-Home") / "custom_nodes" / cw.NODE_PACKAGE / "prefix_naming.py"
            self.assertEqual(installed.read_bytes(), (cw.ROOT / "tools" / "naming" / "prefix_naming.py").read_bytes(),
                             "the shared naming rules ship inside the node package")
            self.deploy(w)
            root = w.dir("A-Home") / "Alice" / "scene" / self.NAME
            static = self.static_copy(w)
            self.assertTrue(cw.v2_workflows.is_v2(cw.read_wf(root)))
            self.assertEqual(self.state(cw.read_wf(static)), ("hello", "template.png", "set-a/Alice/scene/Alice_Scene_One", False))
            self.assertEqual(w.names("A-Home"), [self.NAME, self.NAME])

            mine = cw.read_wf(root)
            cw.v2_workflows.loader_node(mine)["widgets_values"][0] = "root-pick.png"
            cw.write_wf(root, mine)
            cw.write_wf(static, self.graph("hello", "static-pick.png"))
            w.master(self.NAME, self.graph("changed", prefix="set-a/Alice/scene/Alice_Scene_Two"))
            self.deploy(w)
            root_wf, static_wf = cw.read_wf(root), cw.read_wf(static)
            self.assertEqual((cw.get_values(root_wf)[0], cw.input_image(root_wf)), ("changed", "root-pick.png"))
            named = cw.v2_workflows.top(root_wf, cw.v2_workflows.PREFIX)[0]["widgets_values_named"]
            self.assertEqual((named["group"], named["stage"], named["label"]), ("set-a", "", ""),
                             "only the set's group is saved; the path stamp names the rest at run time")
            self.assertEqual(self.state(static_wf), ("changed", "static-pick.png", "set-a/Alice/scene/Alice_Scene_Two", False))
            self.assertIn("1 static aligned", self.deploy(w))
            status, _ = w.run("status", "-w", "A-Home")
            self.assertIn("v2 root; _static mirror: 1 file(s), 0 root workflow(s) without a twin", status)

    def test_switching_off_reverts_the_root_and_removes_the_mirror_with_backups(self):
        with World() as w:
            self.world(w)
            w.master(self.NAME, self.graph("hello"))
            self.deploy(w)
            root = w.dir("A-Home") / "Alice" / "scene" / self.NAME
            cw.write_wf(root, self.graph("hello", "my-pick.png"))
            self.world(w, v2=True, static=True)
            w.run("nodes", "-w", "A-Home")
            out = self.deploy(w)
            self.assertIn("1 converted to V2", out)
            self.assertEqual(cw.input_image(cw.read_wf(root)), "my-pick.png")
            self.assertEqual(self.state(cw.read_wf(self.static_copy(w))), ("hello", "my-pick.png", "set-a/Alice/scene/Alice_Scene_One", False))

            self.world(w, v2=False)
            self.assertIn("1 restored to standard", self.deploy(w))
            self.assertEqual(self.state(cw.read_wf(root)), ("hello", "my-pick.png", "set-a/Alice/scene/Alice_Scene_One", False))
            self.assertEqual([n["type"] for n in cw.read_wf(root)["nodes"]], ["LoadImage", "sg", "SaveImage"])

            self.world(w, static=False)
            self.assertIn("1 static removed", self.deploy(w))
            self.assertFalse((w.dir("A-Home") / cw.STATIC_DIR).exists())
            backups = [p for p in w.tmp.rglob(self.NAME) if cw.STATIC_DIR in p.parts]
            self.assertTrue(backups)

    def test_a_retired_source_removes_root_and_static_copies(self):
        with World() as w:
            self.world(w, v2=True, static=True)
            w.run("nodes", "-w", "A-Home")
            w.master(self.NAME, self.graph("hello"))
            self.deploy(w)
            del w.masters[self.NAME]
            out = self.deploy(w)
            self.assertIn("1 removed", out)
            self.assertIn("1 static removed", out)
            self.assertEqual(w.names("A-Home"), [])


class HandMadeGuardTests(unittest.TestCase):
    def test_reference_jobs_do_not_shadow_or_get_patched_by_deployment(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            hand = {"nodes": [], "id": "reference job"}
            reference = w.put("A-Home", "Reference/job/Alice_Qwen_Scene_One.json", hand)
            self.assertNotIn(reference.name, cw.install_files(w.cfg, "A-Home"))
            _out, code = w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            self.assertIsNone(code)
            self.assertEqual(json.loads(reference.read_text()), hand)
            self.assertTrue((w.dir("A-Home") / "Alice" / reference.name).is_file())

    def test_is_hand_made(self):
        with World() as w:
            d = w.dir("A-Home")
            self.assertTrue(cw.is_hand_made(w.cfg, "A-Home", d / "_custom" / "Curated" / "Alice" / "x.json"))
            self.assertTrue(cw.is_hand_made(w.cfg, "A-Home", d / "_custom" / "x.json"))
            self.assertTrue(cw.is_hand_made(w.cfg, "A-Home", d / "zz_Shots" / "x.json"), "legacy until retired")
            self.assertTrue(cw.is_hand_made(w.cfg, "A-Home", d / "armor" / "zz_lower" / "x.json"))
            self.assertFalse(cw.is_hand_made(w.cfg, "A-Home", d / "armor" / "zz_Curated_Alice_x.json"))
            self.assertFalse(cw.is_hand_made(w.cfg, "A-Home", d / "armor" / "Curated_Alice_x.json"))
            self.assertFalse(cw.is_hand_made(w.cfg, "A-Home", d / "armor" / "test_Alice_x.json"))
            self.assertFalse(cw.is_hand_made(w.cfg, "A-Home", d / "armor" / "Alice_Qwen_Armor_x.json"))

    def test_deploy_never_changes_a_hand_made_copy_even_with_overwrite(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            hand = {"nodes": [], "id": "mine"}
            path = w.put("A-Home", "_custom/Curated/Alice/Alice_Qwen_Scene_One.json", hand)
            out, _ = w.run("deploy", "--hero", "Alice", "--mode", "overwrite")
            self.assertEqual(json.loads(path.read_text()), hand)
            self.assertTrue((w.dir("A-Home") / "Alice" / "Alice_Qwen_Scene_One.json").exists(),
                            "a custom's basename must not suppress the generated workflow")

    def test_deploy_rebuild_replaces_the_layout_and_keeps_the_workspace_input(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            repo = {"id": "master", "nodes": [
                {"id": 1, "type": "LoadImage", "pos": [-500, 120], "widgets_values": ["default.png", "image"]},
                {"id": 2, "type": "SaveImage", "pos": [300, 0], "widgets_values": ["set-a/Alice/scene/Alice_One"]}]}
            w.master(name, repo)
            old = copy.deepcopy(repo)
            old["nodes"][0].update(pos=[0, 0], widgets_values=["chosen.png", "image"])
            path = w.put("A-Home", "scene/" + name, old)
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--mode", "rebuild")
            self.assertIn("rebuild", out)
            path = next(w.dir("A-Home").rglob(name))
            placed = cw.read_wf(path)
            self.assertEqual(placed["nodes"][0]["pos"], [-500, 120])
            self.assertEqual(cw.input_image(placed), "chosen.png")
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--mode", "rebuild")
            self.assertNotIn("rebuild ", out, "a rebuilt workflow is aligned on the next run")

    def test_workspace_deploy_backups_are_incremental_and_separate(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name)
            originals = {}
            for ws in ("A-Home", "Alice-Own"):
                path = w.put(ws, "scene/" + name, {"nodes": [], "id": ws})
                originals[ws] = path.read_bytes()
            out, code = w.run("deploy", "--hero", "Alice", "--mode", "overwrite",
                              "--workspace-backups", "--preview")
            self.assertIsNone(code)
            self.assertIn("workspace backups", out)
            for ws in originals:
                root = w.tmp / "installs" / ws / ".sovereign" / "workflow-backups"
                self.assertFalse(root.exists())
            _out, code = w.run("deploy", "--hero", "Alice", "--mode", "overwrite",
                               "--workspace-backups")
            self.assertIsNone(code)
            for ws, before in originals.items():
                root = w.tmp / "installs" / ws / ".sovereign" / "workflow-backups"
                saved = list(root.rglob(name))
                self.assertEqual(len(saved), 1)
                self.assertEqual(saved[0].read_bytes(), before)
                receipt = json.loads(next(root.rglob("storage-configuration-receipt.json")).read_text())
                self.assertEqual(receipt["backups"][0]["backupPath"], str(saved[0].resolve()))
                out, code = w.run("status", "--workspace", ws, "--backup", next(root.iterdir()).name)
                self.assertIsNone(code)
                self.assertIn("verified 1 workspace backup", out)
            self.assertFalse((w.tmp / "production").exists())
            w.run("deploy", "--hero", "Alice", "--mode", "overwrite", "--workspace-backups")
            for ws in originals:
                root = w.tmp / "installs" / ws / ".sovereign" / "workflow-backups"
                self.assertEqual(len(list(root.rglob(name))), 1)
            root = w.tmp / "installs" / "A-Home" / ".sovereign" / "workflow-backups"
            saved = next(root.rglob(name))
            receipt_path = next(root.rglob("storage-configuration-receipt.json"))
            receipt = json.loads(receipt_path.read_text())
            original_receipt = receipt_path.read_bytes()
            receipt["backups"][0]["source"] = str(w.tmp / "wrong-source.json")
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            run = next(root.iterdir()).name
            with self.assertRaisesRegex(ValueError, "source does not match"):
                w.run("status", "--workspace", "A-Home", "--backup", run)
            receipt_path.write_bytes(original_receipt)
            saved.write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                w.run("status", "--workspace", "A-Home", "--backup", run)

    def test_receipt_replace_retries_a_briefly_locked_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = pathlib.Path(tmp) / "a", pathlib.Path(tmp) / "b"
            src.write_text("new", encoding="utf-8")
            real = os.replace
            calls = []

            def flaky(a, b):
                calls.append(a)
                if len(calls) == 1:
                    raise PermissionError("locked")
                real(a, b)

            with mock.patch.object(cw.os, "replace", side_effect=flaky), mock.patch.object(cw.time, "sleep"):
                cw.replace_with_retry(src, dst)
            self.assertEqual(dst.read_text(encoding="utf-8"), "new")
            self.assertEqual(len(calls), 2)
            with mock.patch.object(cw.os, "replace", side_effect=PermissionError("locked")), \
                    mock.patch.object(cw.time, "sleep"):
                with self.assertRaises(PermissionError):
                    cw.replace_with_retry(dst, src, attempts=3)

    def test_workspace_backup_receipt_failure_leaves_workflow_untouched(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name)
            target = w.put("A-Home", pathlib.Path(cw.workspace_subdir("A-Home", name)) / name, {"nodes": [], "id": "original"})
            before = target.read_bytes()
            with mock.patch.object(cw, "record_backup_receipt", side_effect=OSError("receipt failed")):
                with self.assertRaisesRegex(OSError, "receipt failed"):
                    w.run("deploy", "--hero", "Alice", "-w", "A-Home",
                          "--mode", "overwrite", "--workspace-backups")
            self.assertEqual(target.read_bytes(), before)

    def test_workspace_backup_copy_failure_leaves_workflow_untouched(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name)
            target = w.put("A-Home", pathlib.Path(cw.workspace_subdir("A-Home", name)) / name, {"nodes": [], "id": "original"})
            before = target.read_bytes()
            with mock.patch.object(cw.shutil, "copyfileobj", side_effect=OSError("copy failed")):
                with self.assertRaisesRegex(OSError, "copy failed"):
                    w.run("deploy", "--hero", "Alice", "-w", "A-Home",
                          "--mode", "overwrite", "--workspace-backups")
            self.assertEqual(target.read_bytes(), before)
            root = w.tmp / "installs" / "A-Home" / ".sovereign" / "workflow-backups"
            self.assertEqual(list(root.rglob(name)), [])

    def test_workspace_backup_refuses_collisions_and_reparse_points(self):
        with World() as w:
            target = w.put("A-Home", "scene/Alice_Qwen_Scene_One.json")
            root = cw.workspace_backup_root(w.cfg, "A-Home")
            cw.workspace_backup(w.cfg, "same-run", root, w.dir("A-Home"), target)
            saved = next(root.rglob(target.name))
            before = saved.read_bytes()
            target.write_text('{"nodes": [], "id": "changed"}', encoding="utf-8")
            with self.assertRaises(FileExistsError):
                cw.workspace_backup(w.cfg, "same-run", root, w.dir("A-Home"), target)
            self.assertEqual(saved.read_bytes(), before)
            actual_reparse = cw.is_reparse_point
            with mock.patch.object(cw, "is_reparse_point",
                                   side_effect=lambda path: path == root or actual_reparse(path)):
                with self.assertRaisesRegex(ValueError, "reparse point"):
                    cw.workspace_backup_root(w.cfg, "A-Home")

    @unittest.skipUnless(os.name == "nt", "MAX_PATH applies to Windows")
    def test_workspace_backup_writes_a_copy_past_windows_max_path(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            pad = 245 - len(str(w.dir("A-Home") / "scene" / name)) - 1
            target = w.put("A-Home", f"scene/{'x' * pad}/{name}")
            root = cw.workspace_backup_root(w.cfg, "A-Home")
            cw.workspace_backup(w.cfg, "20261228-155026-779810", root, w.dir("A-Home"), target)
            saved = root / "20261228-155026-779810" / target.relative_to(w.dir("A-Home"))
            self.assertGreater(len(str(saved)), 260)
            self.assertEqual(cw.extended_path(saved).read_bytes(), target.read_bytes())

    def test_deploy_keeps_generated_name_inside_zz_folder_and_prunes_left_behind_folders(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            hand = w.put("A-Home", "zz_Curated/Alice/Alice_Qwen_Scene_One.json")
            old = w.put("A-Home", "old/layout/Alice_Qwen_Scene_Two.json")
            w.master("Alice_Qwen_Scene_Two.json")
            (w.dir("A-Home") / "zz_Test" / "empty").mkdir(parents=True)
            (w.dir("A-Home") / "unrelated-empty").mkdir()
            keep = w.dir("A-Home") / "notes"
            keep.mkdir()
            (keep / "readme.txt").write_text("not a workflow")
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--preview")
            self.assertIn("move     A-Home/old/layout/Alice_Qwen_Scene_Two.json", out)
            self.assertIn("A-Home/old  (empty folder)", out)
            self.assertTrue(old.exists(), "preview moves nothing")
            w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            self.assertTrue(hand.exists())
            self.assertFalse((w.dir("A-Home") / "old").exists())
            self.assertTrue((w.dir("A-Home") / "zz_Test" / "empty").exists(), "zz_ folders are never pruned")
            self.assertTrue((w.dir("A-Home") / "unrelated-empty").exists(), "a filtered deploy prunes only what it emptied")
            self.assertTrue((keep / "readme.txt").exists())

    def test_deploy_moves_an_old_letter_case_copy_to_its_source_name_and_keeps_it(self):
        with World() as w:
            name = "Alice_Qwen_Head_Chin_Up.json"
            w.master(name)
            old = w.put("A-Home", "Alice_Qwen_Head_chin_up.json", {"nodes": [], "id": "my-pick"})
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--preview")
            self.assertIn("move     A-Home/Alice_Qwen_Head_chin_up.json", out)
            self.assertNotIn("new      A-Home/", out)
            w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            want = w.dir("A-Home") / cw.workspace_subdir("A-Home", name) / name
            self.assertEqual([p.name for p in w.dir("A-Home").rglob("*.json")], [name])
            self.assertEqual(cw.read_wf(want)["id"], "my-pick")

    def test_writing_over_an_old_letter_case_file_takes_the_new_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = pathlib.Path(tmp) / "Alice_Qwen_Head_chin_up.json"
            cw.write_wf(old, MASTER)
            cw.write_wf(old.with_name("Alice_Qwen_Head_Chin_Up.json"), MASTER)
            self.assertEqual(os.listdir(tmp), ["Alice_Qwen_Head_Chin_Up.json"])

    def test_deploy_never_moves_a_workflow_whose_source_folder_is_unknown(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name)
            del w.sources[name[:-5]]
            loose = w.put("A-Home", f"old/{name}")
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home")
            self.assertTrue(loose.exists())
            self.assertNotIn("move ", out)

    def test_deploy_never_moves_over_a_duplicate(self):
        with World() as w:
            name = "Alice_Qwen_Motion_Standing_One.json"
            prefix = "set-a/Alice/2_Studies/motions/standing/Alice_Qwen_Motion_Standing_One"
            graph = {"nodes": [{"type": "SaveImage", "widgets_values": [prefix]}]}
            w.master(name, graph)
            source = w.put("A-Home", f"0_old/{name}", graph)
            destination = w.put("A-Home", f"Alice/2_Studies/motions/standing/{name}", {"nodes": [], "id": "keep"})
            source_bytes, destination_bytes = source.read_bytes(), destination.read_bytes()
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--mode", "new")
            self.assertIn("duplicate", out)
            self.assertEqual(source.read_bytes(), source_bytes)
            self.assertEqual(destination.read_bytes(), destination_bytes)

    def test_deploy_motion_filter_moves_only_its_scope(self):
        with World() as w:
            motion = "Alice_Qwen_Motion_Standing_One.json"
            scene = "Alice_Qwen_Scene_One.json"
            motion_graph = {"nodes": [{"type": "SaveImage", "widgets_values": [
                "set-a/Alice/2_Studies/motions/standing/Alice_Qwen_Motion_Standing_One"]}]}
            scene_graph = {"nodes": [{"type": "SaveImage", "widgets_values": [
                "set-a/Alice/5_Scenes/Alice_Qwen_Scene_One"]}]}
            w.master(motion, motion_graph)
            w.master(scene, scene_graph)
            old_motion = w.put("A-Home", f"Alice/Bench/motion/standing/{motion}", motion_graph)
            old_scene = w.put("A-Home", f"old/{scene}", scene_graph)
            w.run("deploy", "-w", "A-Home", "--stage", "motion", "--group", "set-a")
            self.assertFalse(old_motion.exists())
            self.assertTrue((w.dir("A-Home") / "Alice/2_Studies/motions/standing" / motion).exists())
            self.assertTrue(old_scene.exists())

    def test_deploy_retires_stale_generated_names_in_scope_only(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            stale = w.put("A-Home", "scene/gone/Alice_Qwen_Scene_Old.json")
            before = stale.read_bytes()
            top_level = w.put("A-Home", "Alice_Qwen_Scene_TopLevel.json")
            hand = w.put("A-Home", "_custom/Curated/Alice/Alice_Qwen_Scene_Mine.json")
            other_stage = w.put("A-Home", "alpha/Alice_Qwen_Alpha_1_Prime.json")
            out, _ = w.run("deploy", "--hero", "Alice", "--stage", "scene", "-w", "A-Home", "--preview")
            self.assertIn("remove   A-Home/scene/gone/Alice_Qwen_Scene_Old.json  (no source defines it any more", out)
            self.assertTrue(stale.exists())
            w.run("deploy", "--hero", "Alice", "--stage", "scene", "-w", "A-Home")
            self.assertFalse(stale.exists())
            self.assertFalse((w.dir("A-Home") / "scene" / "gone").exists(), "the emptied folders are pruned")
            for kept in (top_level, hand, other_stage):
                self.assertTrue(kept.exists(), kept)
            moved = workspace_backups(w, "Alice_Qwen_Scene_Old.json", "A-Home")
            self.assertEqual([m.read_bytes() for m in moved], [before])

    def test_stale_removal_with_workspace_backups_is_verified(self):
        with World() as w:
            w.master("Alice_MiniMax_Video_New.json")
            video = w.put("A-Home", "Alice/7_Video/poses/Alice_MiniMax_Video_Old.json")
            before = video.read_bytes()
            w.run("deploy", "--hero", "Alice", "--stage", "video", "-w", "A-Home", "--workspace-backups")
            self.assertFalse(video.exists())
            backup_root = w.tmp / "installs" / "A-Home" / ".sovereign" / "workflow-backups"
            saved = list(backup_root.rglob(video.name))
            self.assertEqual([s.read_bytes() for s in saved], [before])
            out, code = w.run("status", "--workspace", "A-Home", "--backup", next(backup_root.iterdir()).name)
            self.assertIsNone(code)
            self.assertIn("verified", out)

    def test_stale_removal_backup_failure_leaves_source_untouched(self):
        with World() as w:
            w.master("Alice_MiniMax_Video_New.json")
            source = w.put("A-Home", "Alice/7_Video/Alice_MiniMax_Video_Old.json")
            before = source.read_bytes()
            with mock.patch.object(cw, "record_backup_receipt", side_effect=OSError("receipt failed")):
                with self.assertRaisesRegex(OSError, "receipt failed"):
                    w.run("deploy", "--hero", "Alice", "--stage", "video", "-w", "A-Home", "--workspace-backups")
            self.assertEqual(source.read_bytes(), before)


class CustomWorkflowTests(unittest.TestCase):

    def test_numbered_save_is_not_an_install_only_workflow(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.master("Alice_Qwen_Alpha_1_Prime.json")
            w.put("A-Home", "scene/Alice_Qwen_Scene_One.json")
            w.put("A-Home", "Alice_Qwen_Alpha_1_Prime_00004_.json")
            self.assertNotIn("Alice_Qwen_Alpha_1_Prime_00004_.json", cw.install_files(w.cfg, "A-Home"))
            self.assertIn("Alice_Qwen_Scene_One.json", cw.install_files(w.cfg, "A-Home"))
            out, _ = w.run("status", "-w", "A-Home")
            self.assertIn("0 install-only", out)

    def test_status_counts_custom_saves_as_hand_made_not_install_only(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.put("A-Home", "scene/Alice_Qwen_Scene_One.json")
            w.put("A-Home", "_custom/Snaps/Alice_Qwen_Old_Shot_00038_.json")
            w.put("A-Home", "zz_Old/Alice_Qwen_Old_Shot_00039_.json")
            w.put("A-Home", "scene/Alice_Qwen_Old_Name.json")
            out, _ = w.run("status", "-w", "A-Home")
            self.assertIn("1 install-only", out)
            self.assertIn("1 custom-new", out)
            self.assertNotIn("zz_Old", out)

    def test_prune_customs_retires_orphans_by_moving_them_and_leaves_zz_folders(self):
        with World() as w:
            hand = w.put("A-Home", "zz_Shots/nested/old.json", {"nodes": [], "id": "old"})
            kept = w.put("A-Home", "_custom/Shots/kept.json", {"nodes": [], "id": "kept"})
            w.put("A-Home", "zz_Shots/nested/kept-too.json")
            cw.write_wf(w.repo / "_custom" / "A-Home" / "Shots" / "kept.json", {"nodes": [], "id": "kept"})
            orphan = w.put("A-Home", "_custom/Gone/orphan.json", {"nodes": [], "id": "orphan"})
            w.run("deploy", "--all", "-w", "A-Home")
            self.assertTrue(orphan.exists(), "retiring needs --prune-customs")
            out, _ = w.run("deploy", "--all", "-w", "A-Home", "--prune-customs", "--dry-run")
            self.assertIn("retire   A-Home/_custom/Gone/orphan.json  (not in the repo mirror)", out)
            self.assertNotIn("zz_Shots", out)
            self.assertTrue(orphan.exists())
            out, _ = w.run("deploy", "--all", "-w", "A-Home", "--prune-customs")
            self.assertIn("1 customs retired", out)
            self.assertTrue(hand.exists(), "zz_ folders are hand-made and never retired")
            self.assertFalse((w.dir("A-Home") / "_custom" / "Gone").exists(), "emptied custom folders are removed")
            self.assertTrue(kept.exists())
            retired = w.tmp / "installs" / "A-Home" / ".sovereign" / "retired"
            self.assertEqual(json.loads(next(retired.rglob("orphan.json")).read_text())["id"], "orphan")
            out, _ = w.run("pull", "-w", "A-Home")
            self.assertIn("A-Home custom: 1 aligned", out)

    def test_filtered_prune_customs_follows_the_filter(self):
        with World() as w:
            hand = w.put("A-Home", "zz_Shots/old.json")
            orphan = w.put("A-Home", "_custom/Gone/orphan.json")
            other = w.put("A-Home", "_custom/Gone/other.json")
            selected = lambda rel: cw.name_matches("orphan", rel)
            with contextlib.redirect_stdout(io.StringIO()):
                counts = cw.custom_workflows.retire("A-Home", w.dir("A-Home"), w.repo / "_custom" / "A-Home",
                                                    selected, False, w.tmp / "retired")
            self.assertEqual(dict(counts), {"customs retired": 1})
            self.assertTrue(hand.exists() and other.exists())
            self.assertFalse(orphan.exists())

    def test_two_workspaces_with_different_shots_of_one_name_do_not_overwrite_each_other(self):
        with World() as w:
            w.put("A-Home", "_custom/Shots/Alice_Qwen_Alpha_2_Bare_Skin.json", {"nodes": [], "id": "seed-1"})
            w.put("Alice-Own", "_custom/Shots/Alice_Qwen_Alpha_2_Bare_Skin.json", {"nodes": [], "id": "seed-2"})
            out, code = w.run("pull")
            self.assertIsNone(code)
            kept = w.repo / "_custom" / "A-Home" / "Shots" / "Alice_Qwen_Alpha_2_Bare_Skin.json"
            self.assertEqual(json.loads(kept.read_text())["id"], "seed-1", "the first pulled copy stays")
            other = w.repo / "_custom" / "Alice-Own" / "Shots" / kept.name
            self.assertEqual(json.loads(other.read_text())["id"], "seed-2")
            self.assertNotIn("CONFLICT", out)

    def test_push_only_workspace_with_its_own_roots_receives_but_is_never_pulled(self):
        with World() as w:
            own = w.tmp / "private-installs"
            w.cfg["workspaces"]["Private"] = {"status": "active", "role": "x", "pushOnly": True, "accepts": ["*"],
                                              "installsRoot": str(own), "inputsRoot": str(w.tmp / "private-inputs")}
            (w.tmp / "private-inputs" / "Private").mkdir(parents=True)
            cw.validate_config(w.cfg)
            self.assertEqual(cw.install_dir(w.cfg, "Private"), own / "Private" / SUBPATH)
            self.assertEqual(cw.input_dir(w.cfg, "Private"), w.tmp / "private-inputs" / "Private")
            self.assertIn(w.tmp / "private-inputs" / "Private", cw.input_dirs(w.cfg))
            self.assertEqual(cw.install_dir(w.cfg, "A-Home"), w.dir("A-Home"), "shared installs are unchanged")
            private = own / "Private" / SUBPATH
            custom = private / "_custom" / "Shots" / "secret.json"
            cw.write_wf(custom, {"nodes": [], "id": "private"})
            cw.write_wf(private / "_templates" / "ST1_Private.json", MASTER)
            w.master("Alice_Qwen_Alpha_1.json")
            out, code = w.run("deploy", "-w", "Private", "--hero", "Alice")
            self.assertIsNone(code, out)
            self.assertIn("Alice_Qwen_Alpha_1.json", [p.name for p in private.rglob("*.json")], "push-only still receives deploys")
            out, code = w.run("deploy", "--all", "-w", "Private", "--prune-customs")
            self.assertIn("never retired", out)
            self.assertTrue(custom.exists())
            out, code = w.run("pull")
            self.assertIsNone(code, out)
            self.assertIn("Private: push-only, never pulled", out)
            for argv in (("pull", "-w", "Private"), ("pull", "-w", "A-Home", "-w", "Private"),
                         ("pull", "-w", "Private", "--only", "templates", "--force")):
                out, code = w.run(*argv)
                self.assertIn("push-only", str(code), argv)
            self.assertFalse((w.repo / "_custom" / "Private").exists())
            self.assertFalse((w.repo / "_templates" / "ST1_Private.json").exists())

    def test_status_names_a_missing_workspace_under_its_own_installs_root(self):
        with World() as w:
            own = w.tmp / "private-installs"
            w.cfg["workspaces"]["Private"] = {"status": "active", "role": "x", "pushOnly": True, "accepts": ["*"],
                                              "installsRoot": str(own), "inputsRoot": str(w.tmp / "private-inputs")}
            cw.validate_config(w.cfg)
            out, _ = w.run("status", "-w", "Private")
            self.assertIn(f"Private: workspace not found under {own}", out)

    def test_raw_originals_are_never_changed_or_pulled(self):
        with World() as w:
            raw = w.put("A-Home", "_raw/Market_Original.json", {"nodes": [], "id": "untouched"})
            before = raw.read_bytes()
            w.master("Alice_Qwen_Alpha_1.json")
            for argv in (("deploy", "--hero", "Alice", "--mode", "overwrite"),
                         ("deploy", "--all", "-w", "A-Home", "--prune-customs"),
                         ("pull",), ("pull", "--only", "templates", "--force")):
                out, code = w.run(*argv)
                self.assertNotIn("_raw", out, argv)
            self.assertEqual(raw.read_bytes(), before)
            self.assertEqual([p for p in w.repo.rglob("*") if "_raw" in p.parts or p.name == raw.name], [])

    def test_a_workspace_root_cannot_be_both_installs_and_inputs(self):
        with World() as w:
            shared = str(w.tmp / "private")
            w.cfg["workspaces"]["A-Home"].update({"installsRoot": shared})
            w.cfg["workspaces"]["B-Home"].update({"inputsRoot": shared})
            with self.assertRaisesRegex(ValueError, "both a workspace installsRoot and inputsRoot"):
                cw.validate_config(w.cfg)
        with World() as w:
            data = {"nodes": [
                {"type": "SaveImage", "widgets_values": ["old/keep_%date%", 13],
                 "widgets_values_named": {"filename_prefix": "old/keep_%date%", "other": 2}},
                {"type": "LoadImage", "widgets_values": ["my-input.png"]},
                {"type": "KSampler", "widgets_values": [312, "fixed"]},
            ], "definitions": {"subgraphs": [{"nodes": [
                {"type": "SaveVideo", "widgets_values": ["video\\my-film"]},
                {"type": "SaveImageAdvanced", "widgets_values": ["another/final"]},
            ]}]}}
            rel = "Shots/_Studio/nested/free name.json"
            source = w.put("A-Home", "_custom/" + rel, data)
            before = source.read_bytes()
            scratch = w.put("A-Home", "loose.json", data)
            generated = w.put("A-Home", "Alice/Studio/normal.json", data)
            w.run("pull", "-w", "A-Home", "--dry-run")
            self.assertEqual(source.read_bytes(), before)
            self.assertFalse((w.repo / "_custom").exists())
            self.assertFalse(cw.workspace_backup_root(w.cfg, "A-Home").exists())
            out, code = w.run("pull", "-w", "A-Home")
            self.assertIsNone(code, out)
            result = cw.read_wf(source)
            expected = copy.deepcopy(data)
            prefix = "_custom/A-Home/Shots/_Studio/nested/"
            expected["nodes"][0]["widgets_values"][0] = prefix + "keep_%date%"
            expected["nodes"][0]["widgets_values_named"]["filename_prefix"] = prefix + "keep_%date%"
            for node, name in zip(expected["definitions"]["subgraphs"][0]["nodes"], ("my-film", "final")):
                node["widgets_values"][0] = prefix + name
            self.assertEqual(result, expected)
            mirror = w.repo / "_custom" / "A-Home" / rel
            self.assertEqual(cw.read_wf(mirror), expected)
            self.assertEqual(cw.read_wf(scratch), data)
            self.assertEqual(cw.read_wf(generated), data)
            backup = cw.workspace_backup_root(w.cfg, "A-Home")
            self.assertEqual([p.read_bytes() for p in backup.rglob(source.name)], [before])
            run = next(backup.iterdir()).name
            checked, code = w.run("status", "--workspace", "A-Home", "--backup", run)
            self.assertIsNone(code, checked)
            self.assertIn("verified 1", checked)
            saved = sorted(p.relative_to(w.tmp) for p in w.tmp.rglob("*"))
            out, code = w.run("pull", "-w", "A-Home")
            self.assertIsNone(code, out)
            self.assertIn("1 aligned", out)
            self.assertEqual(sorted(p.relative_to(w.tmp) for p in w.tmp.rglob("*")), saved)

    def test_mirror_deletion_is_previewed_and_limited_to_selected_ready_workspace_and_path(self):
        with World() as w:
            for ws in ("A-Home", "B-Home", "Ghost", "Planned"):
                cw.write_wf(w.repo / "_custom" / ws / "Folder" / "gone.json", MASTER)
            kept = w.repo / "_custom" / "A-Home" / "Folder" / "kept.json"
            cw.write_wf(kept, MASTER)
            target = w.repo / "_custom" / "A-Home" / "Folder" / "gone.json"
            out, _ = w.run("pull", "-w", "A-Home", "--match", "gone", "--dry-run")
            self.assertIn("remove", out)
            self.assertTrue(target.exists())
            self.assertFalse(cw.workspace_backup_root(w.cfg, "A-Home").exists())
            w.run("pull", "-w", "A-Home", "--match", "gone")
            self.assertFalse(target.exists())
            self.assertTrue(kept.exists())
            w.run("pull", "-w", "Ghost", "-w", "Planned")
            for ws in ("B-Home", "Ghost", "Planned"):
                self.assertTrue((w.repo / "_custom" / ws / "Folder" / "gone.json").exists())

    def test_malformed_custom_preflights_before_any_workspace_or_repo_change(self):
        with World() as w:
            source = w.put("A-Home", "_custom/Work/first.json",
                           {"nodes": [{"type": "SaveImage", "widgets_values": ["old/first"]}]})
            before = source.read_bytes()
            bad = w.dir("A-Home") / "_custom" / "Work" / "second.json"
            bad.write_text("{", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                w.run("pull", "-w", "A-Home")
            self.assertEqual(source.read_bytes(), before)
            self.assertFalse((w.repo / "_custom").exists())
            self.assertFalse(cw.workspace_backup_root(w.cfg, "A-Home").exists())

    def test_failed_custom_backup_or_atomic_write_keeps_workspace_bytes(self):
        with World() as w:
            source = w.put("A-Home", "_custom/Work/free.json",
                           {"nodes": [{"type": "SaveImage", "widgets_values": ["old/free"]}]})
            before = source.read_bytes()
            for function in ("record_backup_receipt", "replace_with_retry"):
                with self.subTest(function=function), mock.patch.object(cw, function, side_effect=OSError("cannot save")):
                    with self.assertRaisesRegex(OSError, "cannot save"):
                        w.run("pull", "-w", "A-Home")
                self.assertEqual(source.read_bytes(), before)
                self.assertFalse((w.repo / "_custom" / "A-Home" / "Work" / source.name).exists())
            self.assertEqual(list(source.parent.glob(".custom-*")), [])

    def test_custom_deploy_restores_same_path_without_overwriting_local_edits(self):
        with World() as w:
            source = w.put("A-Home", "_custom/Work/nested/free.json", {"nodes": [], "id": "v1"})
            w.run("pull", "-w", "A-Home")
            cw.write_wf(source, {"nodes": [], "id": "local-v2"})
            out, _ = w.run("deploy", "--all", "-w", "A-Home", "--mode", "overwrite")
            self.assertIn("custom edits kept", out)
            self.assertEqual(cw.read_wf(source)["id"], "local-v2")
            source.unlink()
            out, _ = w.run("deploy", "--all", "-w", "A-Home", "--dry-run")
            self.assertIn("restore missing", out)
            self.assertFalse(source.exists())
            w.run("deploy", "--all", "-w", "A-Home")
            self.assertEqual(cw.read_wf(source)["id"], "v1")

    def test_custom_scan_refuses_unreadable_directory_before_mirror_pruning(self):
        with World() as w:
            target = w.repo / "_custom" / "A-Home" / "Work" / "saved.json"
            cw.write_wf(target, MASTER)
            def failing_walk(root, **kwargs):
                kwargs["onerror"](PermissionError("unreadable"))
                yield
            with mock.patch.object(cw.custom_workflows.os, "walk", failing_walk):
                with self.assertRaisesRegex(PermissionError, "unreadable"):
                    w.run("pull", "-w", "A-Home")
            self.assertTrue(target.exists())

    def test_case_only_mirror_collision_refuses_before_changing_custom_source(self):
        with World() as w:
            source = w.put("A-Home", "_custom/Work/free.json",
                           {"nodes": [{"type": "SaveImage", "widgets_values": ["old/free"]}]})
            saved = w.repo / "_custom" / "A-Home" / "work" / source.name
            cw.write_wf(saved, {"nodes": [], "id": "keep"})
            before, repo_before = source.read_bytes(), saved.read_bytes()
            with self.assertRaisesRegex(ValueError, "letter case"):
                w.run("pull", "-w", "A-Home")
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(saved.read_bytes(), repo_before)
            self.assertFalse(cw.workspace_backup_root(w.cfg, "A-Home").exists())

    def test_nested_case_insensitive_custom_directories_are_never_pruned(self):
        with World() as w:
            protected = w.dir("A-Home") / "Studio" / "ZZ_Mine" / "empty"
            protected.mkdir(parents=True)
            cw.prune_empty_dirs(w.dir("A-Home"), True)
            self.assertTrue(protected.is_dir())

    def test_input_sync_still_reads_customs_without_conflating_basenames(self):
        with World() as w:
            for folder, image in (("_custom/Saves", "one.png"), ("_custom/Studio/nested", "two.png")):
                w.put("A-Home", folder + "/free.json",
                      {"nodes": [{"type": "LoadImage", "widgets_values": [image]}]})
            images = {}
            for name in ("one.png", "two.png"):
                images[name] = w.tmp / name
                images[name].write_bytes(name.encode())
            with mock.patch.object(sys, "argv", ["sync_inputs", "-w", "A-Home", "--apply"]), \
                    mock.patch.object(sync_inputs, "source_index", return_value=images):
                with contextlib.redirect_stdout(io.StringIO()):
                    sync_inputs.main()
            dest = cw.comfy_input_root(w.cfg) / "A-Home"
            for name, source in images.items():
                self.assertEqual((dest / name).read_bytes(), source.read_bytes())


class WholeWorkspaceTests(unittest.TestCase):
    """deploy --all brings a workspace to what it is home for and removes copies of sets it is not home for, once every home holds them."""

    def test_customs_never_leak_to_other_home_or_accepting_workspaces(self):
        with World() as w:
            hand = w.repo / "_custom" / "A-Home" / "Mine" / "anything.json"
            cw.write_wf(hand, MASTER)
            for other in ("Brand", "Alice-Own"):
                w.run("deploy", "--all", "-w", other)
                self.assertEqual(w.names(other), [])
            w.run("deploy", "--all", "-w", "A-Home")
            self.assertTrue((w.dir("A-Home") / "_custom" / "Mine" / hand.name).exists())

    def test_workspace_backup_failure_preserves_the_copy(self):
        with World() as w:
            w.cfg["homes"] = [{"groups": ["set-a"], "workspace": "A-Home"}]
            w.master("Alice_Qwen_Scene_One.json")
            w.put("A-Home", "Alice_Qwen_Scene_One.json")
            source = w.put("Guest", "Alice_Qwen_Scene_One.json")
            with mock.patch.object(cw, "workspace_backup", side_effect=OSError("backup failed")):
                with self.assertRaisesRegex(OSError, "backup failed"):
                    w.run("deploy", "--all", "-w", "Guest", "--workspace-backups")
            self.assertTrue(source.is_file())

    def build(self, w):
        """Guest is home for nothing here; each case below is one reason to remove or keep."""
        for n in ("One", "Two", "Three", "Four", "Five"):
            w.master(f"Alice_Qwen_Scene_{n}.json")
        w.master("Bob_Qwen_Scene_One.json")
        w.master("Cleo_Qwen_Scene_One.json")
        for ws in ("A-Home", "Alice-Own"):
            w.put(ws, "scene/Alice_Qwen_Scene_One.json")
            w.put(ws, "scene/Alice_Qwen_Scene_Four.json")
        w.put("A-Home", "scene/Alice_Qwen_Scene_Two.json")
        w.put("Alice-Own", "scene/Alice_Qwen_Scene_Two.json")
        w.put("A-Home", "scene/Alice_Qwen_Scene_Five.json")  # missing from Alice-Own: only one of two homes holds it
        w.put("B-Home", "scene/Bob_Qwen_Scene_One.json")
        w.put("Guest", "old/layout/Alice_Qwen_Scene_One.json")                    # identical in both homes: removed
        w.put("Guest", "Alice_Qwen_Scene_Two.json", {"nodes": [], "id": "edited"})  # differs from the homes: kept
        w.put("Guest", "Alice_Qwen_Scene_Three.json")                             # delivered nowhere: kept
        w.put("Guest", "zz_Curated/Alice_Qwen_Scene_Four.json")                   # hand-made: kept
        w.put("Guest", "Alice_Qwen_Scene_Five.json")                              # one home lacks it: kept
        w.put("Guest", "Bob/Bob_Qwen_Scene_One.json")                             # removed
        w.put("Guest", "Cleo_Qwen_Scene_One.json")                                # no home at all: kept
        w.put("Guest", "ST1_Template.json")                                       # not a hero workflow: untouched
        (w.dir("Guest") / "zz_Curated" / "empty").mkdir()
        (w.dir("Guest") / "Bob" / "later").mkdir()
        (w.dir("Guest") / "notes").mkdir()
        (w.dir("Guest") / "notes" / "readme.txt").write_text("keep me")

    def test_preview_changes_nothing(self):
        with World() as w:
            self.build(w)
            before = (w.names("Guest"), w.folders("Guest"))
            out, _ = w.run("deploy", "--all", "-w", "Guest", "--preview")
            self.assertIn("remove   Guest/old/layout/Alice_Qwen_Scene_One.json", out)
            self.assertIn("remove   Guest/Bob/Bob_Qwen_Scene_One.json", out)
            self.assertIn("Preview only", out)
            self.assertEqual((w.names("Guest"), w.folders("Guest")), before)
            self.assertEqual(workspace_backups(w, "*", "Guest"), [])

    def test_apply_removes_only_what_is_safe(self):
        with World() as w:
            self.build(w)
            out, _ = w.run("deploy", "--all", "-w", "Guest")
            self.assertEqual(w.names("Guest"), sorted([
                "Alice_Qwen_Scene_Two.json", "Alice_Qwen_Scene_Three.json", "Alice_Qwen_Scene_Four.json",
                "Alice_Qwen_Scene_Five.json", "Cleo_Qwen_Scene_One.json", "ST1_Template.json"]))
            self.assertIn("differs from the copy in", out)
            self.assertIn("not delivered to", out)
            self.assertIn("no home workspace is configured for it", out)
            self.assertTrue((w.dir("Guest") / "zz_Curated" / "Alice_Qwen_Scene_Four.json").exists())
            backed = sorted(p.name for p in workspace_backups(w, "*.json", "Guest"))
            self.assertEqual(backed, ["Alice_Qwen_Scene_One.json", "Bob_Qwen_Scene_One.json"], "removed files are moved to backup, not deleted")
            folders = w.folders("Guest")
            self.assertNotIn("old", folders)
            self.assertNotIn("Bob", folders)
            self.assertIn("zz_Curated/empty", folders)
            self.assertIn("notes", folders)

    def test_a_home_workspace_keeps_its_sets(self):
        with World() as w:
            self.build(w)
            before = w.names("A-Home")
            w.run("deploy", "--all", "-w", "A-Home")
            self.assertTrue(set(before) <= set(w.names("A-Home")))

    def test_a_temporary_publish_is_removed_when_you_are_done(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.run("deploy", "--hero", "Alice")
            w.run("deploy", "--hero", "Alice", "-w", "Brand")
            w.run("deploy", "--hero", "Alice", "-w", "Series")
            self.assertEqual(w.names("Brand"), ["Alice_Qwen_Scene_One.json"])
            out, _ = w.run("status", "-w", "Brand")
            self.assertIn("1 published", out)
            w.run("deploy", "--all", "-w", "Series")
            self.assertEqual(w.names("Series"), [])
            w.run("deploy", "--all", "-w", "Brand")
            self.assertEqual(w.names("Brand"), [])
            self.assertEqual(w.names("A-Home"), ["Alice_Qwen_Scene_One.json"], "the home copy is never touched")
            self.assertEqual(w.names("Alice-Own"), ["Alice_Qwen_Scene_One.json"])

    def test_a_publish_is_kept_when_the_home_copy_is_missing(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.put("Brand", "Alice_Qwen_Scene_One.json")
            out, _ = w.run("deploy", "--all", "-w", "Brand")
            self.assertEqual(w.names("Brand"), ["Alice_Qwen_Scene_One.json"])
            self.assertIn("not delivered to", out)

    def test_a_planned_workspace_is_skipped(self):
        with World() as w:
            out, _ = w.run("deploy", "--all", "-w", "Planned")
            self.assertIn("not active", out)

    def test_apply_with_dry_run_changes_nothing(self):
        with World() as w:
            self.build(w)
            before = w.names("Guest")
            w.run("deploy", "--all", "-w", "Guest", "--apply", "--dry-run")
            self.assertEqual(w.names("Guest"), before)

    def test_deploys_home_sets_and_removes_a_clone_leftover(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            w.master("Bob_Qwen_Scene_One.json")
            w.put("A-Home", "old/Bob_Qwen_Scene_One.json")      # a clone's leftover: B-Home must hold it first
            w.put("B-Home", "scene/Bob_Qwen_Scene_One.json")
            w.run("deploy", "--all", "-w", "A-Home", "--preview")
            self.assertEqual(w.names("A-Home"), ["Bob_Qwen_Scene_One.json"], "a preview changes nothing")
            w.run("deploy", "--all", "-w", "A-Home")
            self.assertEqual(w.names("A-Home"), ["Alice_Qwen_Scene_One.json"], "deployed its own set, removed the leftover")
            self.assertEqual(w.names("B-Home"), ["Bob_Qwen_Scene_One.json"], "the other home is untouched")
            self.assertNotIn("old", w.folders("A-Home"))

    def test_status_reports_unrouted(self):
        with World() as w:
            self.build(w)
            out, _ = w.run("status", "-w", "Guest")
            self.assertRegex(out, r"\d+ unrouted")

    def test_status_compares_only_the_homes(self):
        with World() as w:
            w.master("Alice_Qwen_Scene_One.json")
            out, _ = w.run("status", "-w", "Series")
            self.assertIn("0 missing", out)
            out, _ = w.run("status", "-w", "Brand")
            self.assertIn("0 missing", out)
            out, _ = w.run("status", "-w", "A-Home")
            self.assertIn("1 missing", out)


class EmptyDirTests(unittest.TestCase):
    def test_empty_dirs_counts_ignored_files_as_gone(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            (tmp / "a" / "b").mkdir(parents=True)
            f = tmp / "a" / "b" / "x.json"
            f.write_text("{}")
            (tmp / "zz_Keep" / "e").mkdir(parents=True)
            (tmp / ".hidden" / "e").mkdir(parents=True)
            self.assertEqual(cw.empty_dirs(tmp), [])
            self.assertEqual([p.relative_to(tmp).as_posix() for p in cw.empty_dirs(tmp, [f])], ["a/b", "a"])
            f.unlink()
            cw.prune_empty_dirs(tmp, True)
            self.assertFalse((tmp / "a").exists())
            self.assertTrue((tmp / "zz_Keep" / "e").exists())
            self.assertTrue((tmp / ".hidden" / "e").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


def image_wf(image):
    """A workflow whose only node is a LoadImage reading `image`."""
    return {"nodes": [{"type": "LoadImage", "widgets_values": [image, "image"]}], "id": image}


class InputChoiceTests(unittest.TestCase):
    """A default image chosen inside a workspace is flagged by status and never overwritten by a reset until workspaces.json holds it (inputs set)."""

    PRIME, BARE = "Alice_Qwen_Alpha_1_Prime.json", "Alice_Qwen_Alpha_2_Bare_Figure.json"

    def world(self):
        w = World().__enter__()
        w.cfg["sharedInput"] = str(w.tmp / "shared-input")
        w.cfg["sharedOutput"] = str(w.tmp / "shared-output")
        (w.tmp / "shared-input").mkdir()
        (w.tmp / "shared-input" / "alice_photo.png").write_bytes(b"x")
        (w.tmp / "shared-input" / "my_photo.png").write_bytes(b"x")
        w.cfg["photos"] = {"Alice": "alice_photo.png"}
        w.cfg["inputs"] = {}
        w.index = {"Alice_Qwen_Alpha_1_Prime": ("Alice", "alpha", []), "Alice_Qwen_Alpha_2_Bare_Figure": ("Alice", "alpha", ["bare"])}
        patches = [mock.patch.object(cw, "input_index", lambda cfg: dict(w.index)), mock.patch.object(cw, "CFG_PATH", w.tmp / "workspaces.json")]
        for p in patches:
            p.start()
        w.patches += patches
        for name in (self.PRIME, self.BARE):
            w.master(name, image_wf("placeholder.png"))
        return w

    def test_status_flags_a_choice_that_is_not_in_the_config(self):
        w = self.world()
        try:
            w.put("A-Home", "alpha/" + self.PRIME, image_wf("my_photo.png"))
            out, _ = w.run("status", "-w", "A-Home")
            self.assertIn("inputs-changed", out)
            self.assertIn("Alice photo", out)
            w.run("inputs", "set", "Alice", "--photo", "my_photo.png")
            out, _ = w.run("status", "-w", "A-Home")
            self.assertNotIn("inputs-changed", out)
        finally:
            w.__exit__()

    def test_reset_stops_until_the_choice_is_set(self):
        w = self.world()
        try:
            w.cfg["homes"][0]["workspace"] = "A-Home"
            path = w.put("A-Home", "alpha/" + self.PRIME, image_wf("my_photo.png"))
            out, _ = w.run("inputs", "reset", "--hero", "Alice")
            self.assertIn("STOPPED", out)
            self.assertEqual(cw.input_image(cw.read_wf(path)), "my_photo.png", "your choice survives")
            w.run("inputs", "set", "Alice", "--photo", "my_photo.png")
            out, _ = w.run("inputs", "reset", "--hero", "Alice")
            self.assertNotIn("STOPPED", out)
            self.assertEqual(cw.input_image(cw.read_wf(path)), "my_photo.png", "the chosen photo is now the default, so the reset keeps it")
        finally:
            w.__exit__()

    def test_reset_uses_bare_placeholder_without_copying_a_fake_image(self):
        w = self.world()
        try:
            path = w.put("A-Home", "alpha/" + self.BARE, image_wf("manual_bare.png"))
            out, _ = w.run("inputs", "reset", "--hero", "Alice", "--force")
            placeholder = "Alice_Qwen_Alpha_2_Bare_00001_.png"
            self.assertEqual(cw.input_image(cw.read_wf(path)), placeholder)
            self.assertNotIn("MISSING", out)
            self.assertFalse((cw.input_dir(w.cfg, "A-Home") / placeholder).exists())
        finally:
            w.__exit__()

    def test_dump_cfg_round_trips(self):
        cfg = {"a": {"x": 1, "y": [1, 2]}, "inputs": {"H": {"prime": "p.png"}}, "list": ["x" * 200, "y" * 200]}
        self.assertEqual(json.loads(cw.dump_cfg(cfg)), cfg)


class PhotoRepointTests(unittest.TestCase):
    """A chosen original photo that was renamed or moved (the originals tool) is found again by its id and re-pointed in workspaces.json, the workflows and the input folders."""

    OLD, NEW = "various_image_123_944x1104.png", "alice_image_123_944x1104.png"
    PRIME = "Alice_Qwen_Alpha_1_Prime.json"

    def world(self, folder="Alice", new_name=None):
        w = World().__enter__()
        lib = w.tmp / "lib"
        (lib / "Angels" / folder / "944x1104" / "gallery" / "full").mkdir(parents=True)
        (lib / "Angels" / folder / "gallery_944x1104_org").mkdir()
        (lib / "Angels" / folder / "944x1104" / "gallery" / "full" / (new_name or self.NEW)).write_bytes(b"png")
        (lib / "Angels" / folder / "gallery_944x1104_org" / self.OLD).write_bytes(b"old")
        w.cfg.update({"standardSize": [944, 1104], "photos": {"Alice": self.OLD}, "inputs": {}, "sharedInput": str(w.tmp / "shared-input"), "sharedOutput": str(w.tmp / "shared-output")})
        (w.tmp / "shared-input").mkdir()
        patches = [mock.patch.object(cw, "work_root", lambda cfg: lib), mock.patch.object(cw, "CFG_PATH", w.tmp / "workspaces.json")]
        for p in patches:
            p.start()
        w.patches += patches
        w.master(self.PRIME, image_wf(self.OLD))
        w.path = w.put("A-Home", "alpha/" + self.PRIME, image_wf(self.OLD))
        return w

    def test_a_renamed_photo_is_repointed_everywhere(self):
        w = self.world()
        try:
            out, _ = w.run("inputs", "photos", "--dry-run")
            self.assertIn(f"{self.OLD} -> {self.NEW}", out)
            self.assertEqual(w.cfg["photos"]["Alice"], self.OLD, "a dry run changes nothing")
            self.assertEqual(cw.input_image(cw.read_wf(w.path)), self.OLD)
            out, _ = w.run("inputs", "photos")
            self.assertEqual(w.cfg["photos"]["Alice"], self.NEW)
            self.assertEqual(json.loads((w.tmp / "workspaces.json").read_text(encoding="utf-8"))["photos"]["Alice"], self.NEW)
            self.assertEqual(cw.input_image(cw.read_wf(w.path)), self.NEW)
            self.assertEqual(cw.input_image(cw.read_wf(w.masters[self.PRIME][2])), self.NEW)
            self.assertTrue((w.tmp / "shared-input" / self.NEW).exists(), "the scaled photo is copied to the input folder")
            self.assertTrue(
                workspace_backups(w, self.PRIME),
                "the changed workspace file is backed up",
            )
            out, _ = w.run("inputs", "photos")
            self.assertIn("every chosen photo is where", out)
        finally:
            w.__exit__()

    def test_a_workflow_that_loads_something_else_is_left_alone(self):
        w = self.world()
        try:
            other = w.put("A-Home", "alpha/Alice_Qwen_Alpha_2_Bare.json", image_wf("my_own_choice.png"))
            w.master("Alice_Qwen_Alpha_2_Bare.json", image_wf("placeholder.png"))
            w.run("inputs", "photos")
            self.assertEqual(cw.input_image(cw.read_wf(other)), "my_own_choice.png")
        finally:
            w.__exit__()

    def test_a_photo_in_another_heros_folder_is_reported_not_guessed(self):
        w = self.world(folder="Various")
        try:
            out, _ = w.run("inputs", "photos")
            self.assertIn("ELSEWHERE", out)
            self.assertEqual(w.cfg["photos"]["Alice"], self.OLD)
        finally:
            w.__exit__()

    def test_a_photo_whose_original_is_gone_is_reported(self):
        w = self.world(new_name="alice_image_999_944x1104.png")
        try:
            out, _ = w.run("inputs", "photos")
            self.assertIn("MISSING", out)
            self.assertEqual(w.cfg["photos"]["Alice"], self.OLD)
        finally:
            w.__exit__()

    def test_a_photo_already_in_the_heros_folder_is_left_alone(self):
        w = self.world()
        try:
            w.cfg["photos"]["Alice"] = self.NEW
            out, _ = w.run("inputs", "photos")
            self.assertIn("every chosen photo is where", out)
        finally:
            w.__exit__()

    def test_a_chosen_headshot_is_found_and_not_swapped_back_for_the_full_photo(self):
        w = self.world()
        try:
            head = "alice_image_123_head_944x1104.png"
            # still in the former headshot_944x1104 folder: found until originals.cmd moves it to 944x1104/gallery/head
            (w.tmp / "lib" / "Angels" / "Alice" / "headshot_944x1104").mkdir()
            (w.tmp / "lib" / "Angels" / "Alice" / "headshot_944x1104" / head).write_bytes(b"png")
            w.cfg["photos"]["Alice"] = head
            self.assertEqual(cw.find_image(w.cfg, head).name, head)
            out, _ = w.run("inputs", "photos")
            self.assertIn("every chosen photo is where", out)
            self.assertEqual(w.cfg["photos"]["Alice"], head)
        finally:
            w.__exit__()

    def test_a_photo_renamed_to_the_shot_convention_is_found_by_its_date_and_time(self):
        w = self.world(new_name="alice_shot_20260101120000_944x1104.png")
        try:
            w.cfg["photos"]["Alice"] = "various_screenshot_20260101_120000_facebook_944x1104.png"
            self.assertEqual(cw.photo_key("various_screenshot_20260101_120000_facebook_944x1104.png"), cw.photo_key("alice_shot_20260101120000_944x1104.png"))
            out, _ = w.run("inputs", "photos")
            self.assertEqual(w.cfg["photos"]["Alice"], "alice_shot_20260101120000_944x1104.png")
            self.assertEqual(cw.photo_key("alice_pic_1234abcd_944x1104.png"), "pic_1234abcd")
            self.assertEqual(cw.photo_key("alice_image_77_944x1104.png"), "image_77")
            self.assertIsNone(cw.photo_key("angelo_photo_944x1104.png"))
        finally:
            w.__exit__()

    def test_find_image_looks_in_the_library(self):
        w = self.world()
        try:
            self.assertEqual(cw.find_image(w.cfg, self.NEW).name, self.NEW)
            self.assertIsNone(cw.find_image(w.cfg, self.OLD), "the _org archive is not part of the library")
        finally:
            w.__exit__()

    def test_find_image_still_finds_a_nov2_copy_and_never_a_review_copy(self):
        w = self.world()
        try:
            person = w.tmp / "lib" / "Angels" / "Alice"
            (person / "gallery").mkdir()
            for relative in ("944x1104/head/alice_image_5_head_944x1104.png", "944x1104/review/full/alice_image_6_944x1104.png",
                             "944x1104/gallery/gallery/nested_944x1104.png"):
                (person / relative).parent.mkdir(parents=True, exist_ok=True)
                (person / relative).write_bytes(b"png")
            self.assertEqual(cw.find_image(w.cfg, "alice_image_5_head_944x1104.png").name, "alice_image_5_head_944x1104.png",
                             "a Nov-2 944x1104/head copy is found until originals.cmd moves it")
            self.assertIsNone(cw.find_image(w.cfg, "alice_image_6_944x1104.png"), "a Review copy is not a ComfyUI input")
            self.assertEqual([name for _, name, _ in cw.photo_folders(w.cfg)], ["Alice"], "944x1104/gallery is never an identity")
            self.assertEqual([p.name for _, p in cw.photo_library(w.cfg)], [self.NEW])
        finally:
            w.__exit__()


class SizeSwitchTests(unittest.TestCase):
    """Switching a workspace's standard size, and back, is configuration only: deploy points the loaders (generated and _custom, never zz_) at the image
    in that size when the image exists, and leaves them alone when it does not."""

    OLD, NEW = "alice_image_1_944x1104.png", "alice_image_1_1248x1664.png"
    PRIME = "Alice_Qwen_Alpha_1_Prime.json"

    def test_only_a_trailing_size_suffix_changes(self):
        self.assertEqual(cw.sized_name(self.OLD, (1248, 1664)), self.NEW)
        self.assertEqual(cw.sized_name("Sisters/x_head_944x1104.png", [1248, 1664]), "Sisters/x_head_1248x1664.png")
        for name in ("my_own_choice.png", "x_944x1104.jpg", "x_944x1104_edit.png", None):
            self.assertEqual(cw.sized_name(name, (1248, 1664)), name)

    def test_a_loader_waits_for_its_image_in_the_new_size(self):
        cfg = {"standardSize": [1248, 1664]}
        wf = image_wf(self.OLD)
        self.assertIsNone(cw.align_input(wf, cfg, lambda name: False))
        self.assertEqual(cw.input_image(wf), self.OLD)
        self.assertEqual(cw.align_input(wf, cfg, {self.NEW}.__contains__), (self.OLD, self.NEW))
        self.assertEqual(cw.input_image(wf), self.NEW)
        self.assertIsNone(cw.align_input(wf, cfg), "already in the standard size")

    def test_deploy_switches_a_workspace_size_and_back(self):
        graph = {"id": "g", "definitions": {"subgraphs": [{"id": "sg", "nodes": [
            {"type": "ImageScaleToTotalPixels", "inputs": [], "widgets_values": ["lanczos", 1.0, 1]}]}]}, "nodes": [
            {"type": "LoadImage", "widgets_values": [self.OLD, "image"]},
            {"type": "sg", "widgets_values": ["hello", "bad"]},
            {"type": "SaveImage", "widgets_values": [""]}]}
        with World() as w:
            w.master(self.PRIME, graph)
            inputs = cw.input_dir(w.cfg, "A-Home")
            inputs.mkdir(parents=True, exist_ok=True)
            (inputs / self.OLD).write_bytes(b"png")
            w.run("deploy", "--all", "-w", "A-Home")
            prime = next(w.dir("A-Home").rglob(self.PRIME))
            deployed = cw.read_wf(prime)
            mirror_root = w.repo / "_custom" / "A-Home" / "Shots"
            custom = w.put("A-Home", "_custom/Shots/shot.json", image_wf(self.OLD))
            mirror = mirror_root / "shot.json"
            cw.write_wf(mirror, image_wf(self.OLD))
            edited = w.put("A-Home", "_custom/Shots/edited.json", {**image_wf(self.OLD), "note": "mine"})
            edited_mirror = mirror_root / "edited.json"
            cw.write_wf(edited_mirror, image_wf(self.OLD))
            hand = w.put("A-Home", "zz_Old/hand.json", image_wf(self.OLD))
            loader = lambda path: cw.input_image(cw.read_wf(path))

            w.cfg["workspaces"]["A-Home"]["standardSize"] = [1248, 1664]
            w.run("deploy", "--all", "-w", "A-Home")
            self.assertEqual(loader(prime), self.OLD, "the 1248 image is not there yet")
            self.assertEqual(loader(custom), self.OLD)

            (inputs / self.NEW).write_bytes(b"png")
            out, _ = w.run("deploy", "--all", "-w", "A-Home", "--dry-run")
            self.assertIn(f"{self.OLD} -> {self.NEW}", out)
            self.assertEqual(loader(prime), self.OLD, "a dry run changes nothing")
            out, _ = w.run("deploy", "--all", "-w", "A-Home")
            for path in (prime, custom, mirror, edited):
                self.assertEqual(loader(path), self.NEW, path)
            self.assertEqual(next(cw.size_nodes(cw.read_wf(prime)))["widgets_values"][1],
                             cw.standard_megapixels({"standardSize": [1248, 1664]}))
            self.assertEqual(loader(edited_mirror), self.OLD, "a mirror that already differed waits for a pull")
            self.assertIn("repository mirror differs, pull to save", out)
            self.assertEqual(loader(hand), self.OLD, "zz_ folders are hand-made and never touched")
            self.assertEqual(loader(w.masters[self.PRIME][2]), self.OLD, "the repo stays at the global size")

            del w.cfg["workspaces"]["A-Home"]["standardSize"]
            w.run("deploy", "--all", "-w", "A-Home")
            for path in (prime, custom, mirror, edited):
                self.assertEqual(loader(path), self.OLD, path)
            self.assertEqual(cw.read_wf(prime), deployed, "the round trip restores the generated workflow")
            self.assertEqual(cw.read_wf(custom), image_wf(self.OLD), "and the custom one")


class TemplateRangeTests(unittest.TestCase):
    """The stage templates carry the denoise ranges (the high end is used) and the edit stages state the likeness (Critical details)."""

    def setUp(self):
        self.tpl = pathlib.Path(cw.__file__).resolve().parents[2] / "data/art/_templates/heroes"
        sys.path.insert(0, str(pathlib.Path(cw.__file__).resolve().parents[1] / "generators"))
        import gen_prompt
        self.gp = gen_prompt

    def high(self, name):
        import re
        path = next(self.tpl.rglob(name))
        header = path.read_text(encoding="utf-8").split("\nprompt:", 1)[0]
        m = re.search(r"Denoise ~(\d(?:\.\d+)?)(?:-(\d(?:\.\d+)?))?", header)
        return float(m.group(2) or m.group(1))

    def test_edits_that_change_a_lot_run_high(self):
        for name in ("bare-human.txt", "wardrobe-human.txt", "scene-complete-human.txt", "pose-view-human.txt", "showcase-human.txt"):
            self.assertGreaterEqual(self.high(name), 0.9, name)
        self.assertGreaterEqual(self.high("motion-human.txt"), 0.95)
        for name in ("head-human.txt", "hair-human.txt", "scene-staged-human.txt"):
            self.assertGreaterEqual(self.high(name), 0.8, name)
        self.assertLessEqual(self.high("polish-human.txt"), 0.4, "the polish pass stays light")

    def test_every_edit_template_with_a_key_block_slot_switches_it_on(self):
        for p in sorted(self.tpl.rglob("*.txt")):
            text = p.read_text(encoding="utf-8")
            if p.parent.name == "0_Edit" or p.name.endswith("-reference-human.txt"):
                continue  # Reference edits select key details per card.
            if "{{KEY_BLOCK}}" in text and self.high(p.name) >= 0.7 and p.name not in ("pose-female-human.txt", "pose-male-human.txt"):
                self.assertTrue(self.gp.TEMPLATE_KEY_DEFAULTS.get(p.name), f"{p.name} runs at a high denoise but states no Critical details")


class RepoNamingTests(unittest.TestCase):
    def test_tracked_workflows_use_the_exact_letter_case_of_their_source_name(self):
        # Windows hides a case-only rename on disk, so read the names git tracks
        cw.source_of("x")
        index = cw._SOURCE_INDEX[str(cw.SOURCES)]
        by_lower = {k.lower(): k for k in index}
        tracked = subprocess.run(["git", "ls-files", "-z", "--", "workflows"], cwd=cw.ROOT,
                                 capture_output=True, text=True, check=True).stdout.split("\0")
        wrong = []
        for path in tracked:
            parts = pathlib.PurePosixPath(path).parts
            if len(parts) < 4 or parts[1].startswith(("_", ".")):
                continue
            stem = pathlib.PurePosixPath(path).name
            stem = stem[:-5] if stem.endswith(".json") else stem
            if stem not in index and stem.lower() in by_lower:
                wrong.append(f"{path} -> {by_lower[stem.lower()]}")
        self.assertEqual(wrong[:10], [], f"{len(wrong)} workflows need: git mv OLD NEW")


def workspace_backups(w, pattern="*.json", *workspaces):
    """The files in the workspaces' own backup stores (<install>/.sovereign/workflow-backups), without run receipts."""
    roots = [w.tmp / "installs" / ws / ".sovereign" / "workflow-backups" for ws in workspaces] or list((w.tmp / "installs").glob("*/.sovereign/workflow-backups"))
    return [p for root in roots for p in root.rglob(pattern) if p.name != "storage-configuration-receipt.json"]


class PruneBackupTests(unittest.TestCase):
    def test_prune_removes_only_old_runs_keeping_the_newest_and_foreign_folders(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name)
            w.put("A-Home", "scene/" + name, {"nodes": [], "id": "mine"})
            w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--mode", "overwrite", "--workspace-backups")
            root = w.tmp / "installs" / "A-Home" / ".sovereign" / "workflow-backups"
            newest = next(root.iterdir())  # the real deploy run, dated now
            for old in ("20200101-120000", "20200102-120000-000001"):
                (root / old / "scene").mkdir(parents=True)
                (root / old / "scene" / name).write_text("{}")
            (root / "notes").mkdir()
            live = sorted(p.relative_to(w.dir("A-Home")) for p in w.dir("A-Home").rglob("*"))
            self.assertTrue(live)
            with contextlib.redirect_stdout(io.StringIO()):
                prune_backups.main(["-w", "A-Home", "--root", str(w.tmp / "installs")])
            self.assertEqual(len(list(root.iterdir())), 4, "a preview deletes nothing")
            with contextlib.redirect_stdout(io.StringIO()):
                prune_backups.main(["-w", "A-Home", "--root", str(w.tmp / "installs"), "--apply"])
            self.assertEqual(sorted(p.name for p in root.iterdir()), sorted([newest.name, "notes"]))
            self.assertEqual(sorted(p.relative_to(w.dir("A-Home")) for p in w.dir("A-Home").rglob("*")), live)
            # with every run old, the newest run still stays
            delete, keep = cw.backup_prune_plan(root, datetime.datetime(2100, 1, 1), 7)
            self.assertEqual((delete, [p.name for p in keep]), ([], [newest.name]))

    def test_a_new_backup_run_prunes_old_runs_itself(self):
        with World() as w:
            name = "Alice_Qwen_Scene_One.json"
            w.master(name)
            w.put("A-Home", "scene/" + name, {"nodes": [], "id": "mine"})
            w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--mode", "overwrite")
            root = w.tmp / "installs" / "A-Home" / ".sovereign" / "workflow-backups"
            first = next(root.iterdir())
            for old in ("20200101-120000-000001", "20200102-120000-000001"):
                (root / old).mkdir()
            (root / "notes").mkdir()
            next(w.dir("A-Home").rglob(name)).write_text('{"nodes": [], "id": "mine again"}', encoding="utf-8")
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--mode", "overwrite")
            self.assertIn("pruned   2 backup run(s) older than 7 days", out)
            names = sorted(p.name for p in root.iterdir())
            self.assertEqual(len(names), 3, "the earlier recent run, the new run and the foreign folder stay")
            self.assertIn(first.name, names)
            self.assertIn("notes", names)


if __name__ == "__main__":
    unittest.main(verbosity=1)
