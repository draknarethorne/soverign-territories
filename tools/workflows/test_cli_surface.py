#!/usr/bin/env python3
"""Tests for the command-line surface of comfy_workflows.py: every command that changes files previews unless --apply, the readable options (--include, --mode, --only, inputs actions) map onto what the commands read, the old switches are gone
and all customs share one _custom lifecycle. Run: python tools/workflows/test_cli_surface.py"""
import contextlib
import io
import os
import pathlib
import re
import subprocess
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comfy_workflows as cw  # noqa: E402
from test_comfy_workflows import SUBPATH, World, setUpModule  # noqa: E402,F401
import refresh as refresh_workflows  # noqa: E402
import generate_prompts  # noqa: E402

PRIME = {"nodes": [{"type": "SaveImage", "widgets_values": ["set-a/Alice/1_Alpha/1_Prime/Alice_Qwen_Alpha_1_Prime"]}], "id": "master"}


def deploy_args(**kw):
    base = dict(cmd="deploy", include=None, mode=None, custom=False, staged=False, existing=False, new_only=False,
                overwrite=False, apply=False, dry_run=False)
    base.update(kw)
    return types.SimpleNamespace(**base)


class PreviewByDefaultTests(unittest.TestCase):
    def test_status_includes_workspace_and_set_overview(self):
        with World() as w:
            w.master("Alice_Qwen_Alpha_1_Prime.json")
            out, code = w.run("status", "--workspace", "A-Home")
            self.assertIsNone(code)
            self.assertIn("workspaces:", out)
            self.assertIn("A-Home", out)
            self.assertIn("accepts:", out)
            self.assertIn("sets (repo):", out)
            self.assertIn("set-a/Alice", out)

    def test_deploy_launcher_to_another_workspace_previews_workspace_backup_option(self):
        with World() as w:
            target = w.tmp / "installs" / "Sovereign Females" / "ComfyUI" / "user" / "default" / "workflows"
            target.mkdir(parents=True)
            env = os.environ.copy()
            env["SOVEREIGN_TERRITORIES_INSTALLS_ROOT"] = str(w.tmp / "installs")
            for stage, options in (([], ["--workspace-backups", "--dry-run"]),
                                   (["alpha"], ["--workspace-backups", "--dry-run"]),
                                   (["motion"], ["--mode", "existing", "--workspace-backups", "--dry-run"])):
                with self.subTest(stage=stage, options=options):
                    result = subprocess.run(
                        ["cmd", "/c", "bin\\deploy.cmd", "Female", *stage, "-w", "Sovereign Females", *options],
                        cwd=cw.ROOT, env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn("workspace backups:", result.stdout)
                    self.assertIn("(dry run)", result.stdout)
            self.assertFalse((w.tmp / "installs" / "Sovereign Females" / ".sovereign").exists())

    def test_status_backup_option_verifies_fixture(self):
        with World() as w:
            ws = "Sovereign Females"
            w.cfg["workspaces"][ws] = {"status": "active", "role": "x"}
            target = w.put(ws, "scene/Alice_Qwen_Scene_One.json")
            root = cw.workspace_backup_root(w.cfg, ws)
            run = "20261124-123456-000001"
            cw.workspace_backup(w.cfg, run, root, w.dir(ws), target)
            env = os.environ.copy()
            env["SOVEREIGN_TERRITORIES_INSTALLS_ROOT"] = str(w.tmp / "installs")
            result = subprocess.run(
                ["cmd", "/c", "bin\\status.cmd", "--workspace", ws, "--backup", run],
                cwd=cw.ROOT, env=env, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("verified 1 workspace backup", result.stdout)

    def test_deploy_launcher_group_previews_scoped_backed_up_update(self):
        with World() as w:
            target = w.tmp / "installs" / "Sovereign Females" / "ComfyUI" / "user" / "default" / "workflows"
            target.mkdir(parents=True)
            env = os.environ.copy()
            env["SOVEREIGN_TERRITORIES_INSTALLS_ROOT"] = str(w.tmp / "installs")
            result = subprocess.run(
                ["cmd", "/c", "bin\\deploy.cmd", "--group", "sovereign-females",
                 "--stage", "motion", "--mode", "existing", "--match", "Motion",
                 "--workspace-backups", "--dry-run"],
                cwd=cw.ROOT, env=env, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("workspace backups:", result.stdout)
            self.assertIn("(dry run)", result.stdout)
            self.assertFalse((w.tmp / "installs" / "Sovereign Females" / ".sovereign").exists())

    def test_deploy_launcher_moves_a_misplaced_workflow(self):
        with World() as w:
            ws = w.tmp / "installs" / "Sovereign Females" / SUBPATH
            name = "Female_Qwen_Motion_Hand_On_Hip_Power.json"
            source = ws / "Female" / "Bench" / "motion" / "standing" / name
            source.parent.mkdir(parents=True)
            source.write_bytes((cw.ROOT / "workflows" / "sovereign-females" / "Female" / name).read_bytes())
            expected = source.read_bytes()
            node = w.tmp / "installs" / "Sovereign Females" / "ComfyUI" / "custom_nodes" / cw.NODE_PACKAGE
            for rel in (*cw.NODE_FILES, *cw.NODE_SHARED):  # the workspace is "v2": deploy needs its filename node current
                (node / rel).parent.mkdir(parents=True, exist_ok=True)
                (node / rel).write_bytes(cw.node_file_source(rel).read_bytes())
            env = os.environ.copy()
            env["SOVEREIGN_TERRITORIES_INSTALLS_ROOT"] = str(w.tmp / "installs")
            # -w keeps it in the temporary install: other homes (Viper UI, Viper VUI) have their own installsRoot
            result = subprocess.run(
                ["cmd", "/c", "bin\\deploy.cmd", "-w", "Sovereign Females", "--group", "sovereign-females", "--stage", "motion",
                 "--match", "Hand_On_Hip_Power", "--mode", "new"],
                cwd=cw.ROOT, env=env, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse(source.exists())
            self.assertEqual((ws / "Female" / "2_Studies" / "motions" / "standing" / name).read_bytes(),
                             expected)

    def test_pull_and_deploy_preview_unless_apply(self):
        with World() as w:
            w.master("Alice_Qwen_Alpha_1_Prime.json", PRIME)
            w.put("A-Home", "_custom/Shots/Alice_Qwen_Alpha_2_Bare_Skin.json", {"nodes": [], "id": "shot"})
            out, _ = w.run("pull", "-w", "A-Home", "--preview")
            self.assertFalse((w.repo / "_custom").exists(), "a preview writes nothing")
            self.assertFalse(cw.workspace_backup_root(w.cfg, "A-Home").exists())
            self.assertIn("Preview only: add --apply", out)
            w.run("pull", "-w", "A-Home", "--apply")
            self.assertTrue(list((w.repo / "_custom" / "A-Home").rglob("*.json")))
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--preview")
            self.assertIn("Preview only", out)

    def test_dry_run_still_works_and_needs_no_footer(self):
        with World() as w:
            out, _ = w.run("deploy", "--hero", "Alice", "-w", "A-Home", "--dry-run")
            self.assertNotIn("Preview only", out)

    def test_read_only_calls_never_say_preview(self):
        with World() as w, mock.patch.object(cw, "cmd_status") as shown:
            out, _ = w.run("status", "-w", "A-Home")
            self.assertNotIn("Preview only", out)
            shown.assert_called_once()


class SimplerOptionsTests(unittest.TestCase):
    def test_deploy_include_and_mode_set_the_switches_the_command_reads(self):
        a = deploy_args(include="custom", mode="new")
        cw.normalise(a)
        self.assertTrue(a.custom and a.new_only)
        self.assertFalse(a.staged)

    def test_unknown_include_is_refused(self):
        with self.assertRaises(SystemExit):
            cw.normalise(deploy_args(include="custom,nonsense"))

    def test_the_old_switches_are_gone(self):
        with World() as w:
            for argv in (("deploy", "--hero", "Alice", "--curated"), ("deploy", "--hero", "Alice", "--overwrite"),
                         ("fork", "anything", "--as", "Hand"), ("pull", "--shots"), ("pull", "--only", "shots"),
                         ("pull", "--prune"), ("pull", "--hero", "Alice"),
                         ("inputs", "--reset"), ("inputs", "pull"), ("inputs", "status"), ("denoise", "--reset"),
                         ("make", "--class", "studio")):
                out, code = w.run(*argv)
                self.assertEqual(code, 2, argv)

    def test_inputs_actions_map_to_the_switches(self):
        for action in ("reset", "photos"):
            a = types.SimpleNamespace(cmd="inputs", action=action, target=None, reset=False, photos=False, set=None, apply=True, dry_run=False)
            cw.normalise(a)
            self.assertTrue(getattr(a, action), action)
        a = types.SimpleNamespace(cmd="inputs", action="set", target="Remiah", reset=False, photos=False, set=None, apply=True, dry_run=False)
        cw.normalise(a)
        self.assertEqual(a.set, "Remiah")
        with self.assertRaises(SystemExit):
            cw.normalise(types.SimpleNamespace(cmd="inputs", action="set", target=None, reset=False, photos=False, set=None, apply=True, dry_run=False))

    def test_pull_only_maps_to_the_kinds(self):
        for only, attr in (("templates", "templates"),):
            a = types.SimpleNamespace(cmd="pull", only=only, apply=True, dry_run=False)
            cw.normalise(a)
            self.assertTrue(getattr(a, attr), only)
        a = types.SimpleNamespace(cmd="pull", only=None, apply=True, dry_run=False)
        cw.normalise(a)
        self.assertFalse(a.templates)

    def test_zz_folders_are_never_generated_or_pulled(self):
        with World() as w:
            w.master("Alice_Qwen_Alpha_1_Prime.json", PRIME)
            w.put("A-Home", "zz_Shots/Alice/1_Alpha/Alice_Qwen_Alpha_1_Prime.json", {"nodes": [], "id": "shot"})
            w.put("A-Home", "zz_Candidates/set-a/Alice/Alice_Qwen_Alpha_1_Prime.json", {"nodes": [], "id": "candidate"})
            w.put("A-Home", "_custom/Final/Alice_Qwen_Alpha_1_Prime.json", {"nodes": [], "id": "final"})
            self.assertEqual(cw.install_files(w.cfg, "A-Home"), {})
            out, _ = w.run("pull", "-w", "A-Home", "--apply")
            self.assertIn("A-Home custom: 1 captured", out)
            pulled = {p.relative_to(w.repo / "_custom").as_posix() for p in (w.repo / "_custom").rglob("*.json")}
            self.assertEqual(pulled, {"A-Home/Final/Alice_Qwen_Alpha_1_Prime.json"})

    def test_pull_force_cannot_replace_generated_repository_files(self):
        with World() as w:
            w.master("Alice_Qwen_Alpha_1_Prime.json", PRIME)
            w.put("A-Home", "Alice_Qwen_Alpha_1_Prime.json", {"nodes": [], "id": "edited"})
            out, code = w.run("pull", "-w", "A-Home", "--force")
            self.assertIn("never overwrites generated", code)
            self.assertEqual(cw.read_wf(w.masters["Alice_Qwen_Alpha_1_Prime.json"][2]), PRIME)


class CoordinatedWorkflowTests(unittest.TestCase):
    def test_refresh_skips_uninstalled_home_unless_explicitly_requested(self):
        with World() as world, mock.patch.object(cw, "hero_groups", return_value={"Alice": "set-a", "Eve": "set-ghost"}):
            scopes, groups = refresh_workflows.target_workspaces(world.cfg, refresh_workflows.parse_args([]))
            self.assertEqual(scopes, {"A-Home": {"set-a"}, "Alice-Own": {"set-a"}})
            self.assertEqual(groups, ["set-a", "set-ghost"])
            args = refresh_workflows.parse_args(["Eve", "--workspace", "Ghost"])
            with self.assertRaisesRegex(ValueError, "Ghost is unavailable"):
                refresh_workflows.target_workspaces(world.cfg, args)

    def test_refresh_finds_heroes_of_a_new_set_from_sources_before_its_first_prompt(self):
        names = {"a.json": types.SimpleNamespace(hero="Alice", group="set-a"),
                 "b.json": types.SimpleNamespace(hero="Bob", group="set-b")}
        with World() as world, mock.patch.object(cw, "hero_groups", return_value={}), \
                mock.patch.object(cw.source_naming, "scan", return_value=names):
            args = refresh_workflows.parse_args([])
            args.group = "set-a"
            scopes, groups = refresh_workflows.target_workspaces(world.cfg, args)
            self.assertEqual(groups, ["set-a"])
            self.assertIn("A-Home", scopes)

    def test_workflow_scope_uses_make_cli_arguments_not_prompt_arguments(self):
        args = types.SimpleNamespace(stage="studio", dry_run=True)
        self.assertEqual(refresh_workflows.prompt_args(args, "set-a", "Alice"),
                         ["--slug", "Alice", "--group", "set-a", "--stage", "studio", "--dry-run"])
        self.assertEqual(refresh_workflows.workflow_args(args, "set-a", "Alice"),
                         ["--hero", "Alice", "--group", "set-a", "--stage", "studio"])

    def test_refresh_stops_after_prompt_failure(self):
        with mock.patch.object(refresh_workflows.cw, "load_cfg", return_value={}), \
                mock.patch.object(refresh_workflows, "target_workspaces", return_value=({"A-Home": {"set-a"}}, ["set-a"])), \
                mock.patch.object(refresh_workflows, "preflight_duplicates"), \
                mock.patch.object(refresh_workflows, "run_phase", return_value=1) as run_phase:
            self.assertEqual(refresh_workflows.main([]), 1)
        self.assertEqual(run_phase.call_count, 1)
        self.assertIn("prompts all", run_phase.call_args.args[1])

    def test_refresh_deploys_a_hero_only_home_hero_by_hero(self):
        with World() as w, mock.patch.object(cw, "hero_groups", lambda: {**World.HEROES, "Zed": "set-a"}):
            args = refresh_workflows.parse_args(["--group", "set-a"])
            by_workspace, _groups = refresh_workflows.target_workspaces(w.cfg, args)
            scopes = refresh_workflows.deploy_scopes(w.cfg, args, by_workspace)
            self.assertIn(("A-Home", "set-a", None), scopes)
            self.assertIn(("Alice-Own", "set-a", "Alice"), scopes)
            self.assertNotIn(("Alice-Own", "set-a", None), scopes)
            self.assertNotIn(("Alice-Own", "set-a", "Zed"), scopes)
            for ws, group, hero in scopes:
                out, code = w.run("deploy", "--workspace", ws, "--group", group, "--preview",
                                  *(("--hero", hero) if hero else ()))
                self.assertIsNone(code, f"{ws}/{group}/{hero}: {out}")

    def test_refresh_reports_each_phase_and_the_whole_run_with_elapsed_time(self):
        out = io.StringIO()
        with mock.patch.object(refresh_workflows.cw, "load_cfg", return_value={}), \
                mock.patch.object(refresh_workflows, "target_workspaces", return_value=({"A-Home": {"set-a"}}, ["set-a"])), \
                mock.patch.object(refresh_workflows, "preflight_duplicates"), \
                mock.patch.object(refresh_workflows.subprocess, "run", return_value=types.SimpleNamespace(returncode=0)), \
                contextlib.redirect_stdout(out):
            self.assertEqual(refresh_workflows.main(["--engine", "qwen"]), 0)
        text = out.getvalue()
        phases = re.findall(r"^phase (\w+) .*: exit=0, elapsed=\d+\.\d{3}s$", text, re.M)
        self.assertEqual(phases, ["prompts", "make", "deploy", "check"])
        self.assertIn("deploy A-Home/set-a qwen", text)
        self.assertRegex(text, r"(?m)^refresh complete: 1 workspace/group scope\(s\), elapsed=\d+\.\d{3}s$")

    def test_refresh_checks_only_scopes_whose_deploy_changed_something(self):
        def fake_run(command, **_kwargs):
            report = {"A-Home": b"deploy changes: 2\n", "B-Home": b"deploy changes: 0\n"}
            ws = command[command.index("--workspace") + 1] if "deploy" in command else None
            return types.SimpleNamespace(returncode=0, stdout=report.get(ws))

        out = io.StringIO()
        with mock.patch.object(refresh_workflows.cw, "load_cfg", return_value={}), \
                mock.patch.object(refresh_workflows, "target_workspaces",
                                  return_value=({"A-Home": {"set-a"}, "B-Home": {"set-b"}}, ["set-a", "set-b"])), \
                mock.patch.object(refresh_workflows, "deploy_scopes",
                                  return_value=[("A-Home", "set-a", None), ("B-Home", "set-b", None)]), \
                mock.patch.object(refresh_workflows, "preflight_duplicates"), \
                mock.patch.object(refresh_workflows.subprocess, "run", side_effect=fake_run), \
                contextlib.redirect_stdout(out):
            self.assertEqual(refresh_workflows.main(["--engine", "qwen"]), 0)
        checked = re.findall(r"^phase check (\S+) ", out.getvalue(), re.M)
        self.assertEqual(checked, ["A-Home/set-a"])
        self.assertIn("check B-Home/set-b qwen: skipped (deploy changed nothing)", out.getvalue())

    def test_refresh_all_also_makes_and_deploys_configured_opt_in_engines_where_they_exist(self):
        out = io.StringIO()
        with mock.patch.object(refresh_workflows.cw, "load_cfg", return_value={"engines": {"ideogram": {}}}), \
                mock.patch.object(refresh_workflows, "target_workspaces",
                                  return_value=({"A-Home": {"set-a"}, "B-Home": {"set-b"}}, ["set-a", "set-b"])), \
                mock.patch.object(refresh_workflows, "deploy_scopes",
                                  return_value=[("A-Home", "set-a", None), ("B-Home", "set-b", None)]), \
                mock.patch.object(refresh_workflows.cw, "repo_files", return_value={
                    "Eve_Ideogram_Alpha.json": ("set-a", "Eve", None), "Bob_Qwen_Alpha.json": ("set-b", "Bob", None)}), \
                mock.patch.object(refresh_workflows, "preflight_duplicates"), \
                mock.patch.object(refresh_workflows.subprocess, "run", return_value=types.SimpleNamespace(returncode=0)), \
                contextlib.redirect_stdout(out):
            self.assertEqual(refresh_workflows.main([]), 0)
        text = out.getvalue()
        self.assertEqual(re.findall(r"^phase make (\S+) ", text, re.M), ["both", "ideogram", "minimax"])
        deployed = re.findall(r"^phase deploy (\S+ \S+):", text, re.M)
        self.assertIn("A-Home/set-a ideogram", deployed)
        self.assertNotIn("B-Home/set-b ideogram", deployed)
        self.assertIn("B-Home/set-b qwen", deployed)

    def test_combined_prompt_command_runs_both_generators_in_preview_mode(self):
        with mock.patch.object(generate_prompts.gen_prompt, "iter_card_paths",
                          return_value=[generate_prompts.ROOT / "art-card"]) as art_paths, \
                mock.patch.object(generate_prompts.gen_animation, "iter_card_paths", return_value=["video-card"]) as video_paths, \
                mock.patch.object(generate_prompts.gen_animation, "art_source_paths", return_value={"art": "art-card"}), \
                mock.patch.object(generate_prompts.gen_prompt, "generate", return_value="art-output") as art_generate, \
                mock.patch.object(generate_prompts.gen_animation, "generate", return_value="video-output") as video_generate:
            generate_prompts.main(["--group", "set-a", "--slug", "Alice", "--stage", "studio", "--dry-run"])
        art_paths.assert_called_once_with("set-a", "Alice", "studio", None)
        video_paths.assert_called_once_with("set-a", "Alice", "studio", None)
        art_generate.assert_called_once_with("art-card", dry_run=True)
        video_generate.assert_called_once_with("video-card", dry_run=True, art_sources={"art": "art-card"})


if __name__ == "__main__":
    unittest.main()
