"""Change selection must fail closed at dependency and process boundaries."""
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.validators import quality_selection as quality


class QualitySelectionTests(unittest.TestCase):
    def test_docs_only_runs_no_unit_or_mutation_suites(self):
        plan = quality.select(["docs/STATUS.md", "CONTRIBUTING.md"])
        self.assertFalse(plan["full"])
        self.assertEqual(quality.commands_for(plan), [])

    def test_known_customization_prose_selects_quality_guards_only(self):
        paths = [
            ".github/copilot-instructions.md",
            ".github/agents/AGENT-SELECTION-GUIDE.md",
            ".github/skills/ai-collaboration/SKILL.md",
            ".github/skills/decision-guidance/SKILL.md",
            ".github/skills/milestone-handoff/SKILL.md",
            ".github/skills/feedback-filing/SKILL.md",
            ".github/skills/long-run-acceptance/SKILL.md",
            ".github/skills/photo-library/SKILL.md",
            ".github/skills/likeness-rebase/SKILL.md",
            ".github/skills/workflow-generation/SKILL.md",
            ".github/skills/comfyui-rendering/SKILL.md",
            ".github/skills/gui-validation/SKILL.md",
            ".github/skills/diagnostics-tuning/SKILL.md",
            ".github/skills/code-review/SKILL.md",
            ".github/skills/code-refactoring/SKILL.md",
            ".github/skills/documentation-maintenance/SKILL.md",
            ".github/skills/test-engineering/SKILL.md",
            ".github/skills/domain-analysis/SKILL.md",
            ".github/skills/implementation-workflows/SKILL.md",
            ".github/skills/data-batch/SKILL.md",
            ".github/skills/visual-review/SKILL.md",
        ]
        for path in paths:
            with self.subTest(path=path):
                plan = quality.select([path.replace("/", "\\")])
                self.assertFalse(plan["full"])
                self.assertFalse(plan["mutations"])
                self.assertEqual(plan["scopes"], ["quality"])
                commands = quality.commands_for(plan)
                self.assertTrue(any(c[-1] == "tools.validators.test_quality_gates" for c in commands))
                self.assertTrue(all(c[1:3] == ["-m", "unittest"] for c in commands))

    def test_customization_neighbors_and_mixed_infrastructure_still_fail_closed(self):
        for path in (
            ".github/skills/milestone-handoff/scripts/check.py",
            ".github/skills/milestone-handoff/hooks.json",
            ".github/skills/unknown/SKILL.md",
            ".github/skills/milestone-handoff/extra.md",
            ".github/skills/domain-analysis/references/design-review.md",
            ".github/skills/milestone-handoff/../other/SKILL.md",
            ".github/hooks/check.json",
            ".github/workflows/quality.yml",
            ".github/agents/Sovereign-Code-Mode.agent.md",
            ".github/new-instructions.md",
        ):
            with self.subTest(path=path):
                plan = quality.select([".github/copilot-instructions.md", path])
                self.assertTrue(plan["full"])
                self.assertTrue(plan["mutations"])

    def test_reference_workflow_skips_intake_library_and_mutations(self):
        plan = quality.select(["tools/workflows/reference_rendering.py"])
        self.assertEqual(plan["scopes"], ["workflow"])
        self.assertFalse(plan["mutations"])
        commands = quality.commands_for(plan)
        self.assertTrue(any("tools.workflows.test_reference_rendering" in c for c in commands))
        self.assertFalse(any("tools.art.test_image_preparation" in c for c in commands))
        self.assertFalse(any("--isolated" in c for c in commands))

    def test_shared_workflow_config_selects_consumers(self):
        plan = quality.select(["tools\\workflows\\comfy_workflows.py"])
        self.assertEqual(set(plan["scopes"]), {"workflow", "intake", "library", "data"})

    def test_data_scope_reports_negation_patterns_without_a_blocking_flag(self):
        commands = quality.commands_for({"full": False, "scopes": ["data"], "mutations": False})
        audit = [
            command for command in commands
            if any("negation_audit.py" in argument for argument in command)
        ]
        self.assertEqual(len(audit), 1)
        self.assertIn("--no-sources", audit[0])
        self.assertNotIn("--check", audit[0])

    def test_intake_selects_rebase_and_retention_consumers(self):
        plan = quality.select(["tools/art/intake_library/overlays.py"])
        commands = quality.commands_for(plan)
        for module in ("tools.art.test_overlays", "tools.art.test_retained_preparation",
                       "tools.art.likeness_library.tests.test_sandbox_reset"):
            self.assertTrue(any(module in c for c in commands), module)
        self.assertFalse(plan["mutations"])

    def test_schema_or_unknown_change_is_full_with_mutations(self):
        for path in ("data/art/_schema/image-preparation-pilot.schema.json",
                     "tools/validators/quality_selection.py", "requirements.txt",
                     "bin/validate.cmd", ".github/workflows/quality.yml", "new-area/source.py"):
            with self.subTest(path=path):
                plan = quality.select([path])
                self.assertTrue(plan["full"])
                self.assertTrue(plan["mutations"])

    def test_scoped_union_accounts_for_every_active_non_mutation_test(self):
        plan = {"full": False, "scopes": list(quality.SCOPES), "mutations": False}
        commands = quality.commands_for(plan)
        actual = {c[-1] for c in commands if "-m" in c and "unittest" in c}
        expected = {
            ".".join(p.relative_to(quality.ROOT).with_suffix("").parts)
            for p in (quality.ROOT / "tools").rglob("test_*.py")
            if "_archive" not in p.parts and p.name != "test_validate_data.py"
        }
        self.assertEqual(actual, expected)

    def test_bad_base_fails_instead_of_reporting_no_tests(self):
        with mock.patch.object(quality.subprocess, "run",
                               side_effect=quality.subprocess.CalledProcessError(128, ["git"])):
            with self.assertRaises(quality.subprocess.CalledProcessError):
                quality.changed_paths("missing-base")

    def test_ci_pull_request_uses_merge_base_and_not_synthetic_merge_commit(self):
        scratch = quality.ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            event = pathlib.Path(directory) / "event.json"
            event.write_text(json.dumps({"pull_request": {
                "base": {"sha": "base-tip"}, "head": {"sha": "pr-head"},
            }}), encoding="utf-8")
            with mock.patch.object(quality.subprocess, "run",
                                   return_value=mock.Mock(stdout="common-ancestor\n")) as git:
                with mock.patch.object(quality, "changed_paths", return_value=[]) as changed:
                    quality.ci_selection({
                        "GITHUB_EVENT_PATH": str(event), "GITHUB_EVENT_NAME": "pull_request",
                    })
            self.assertEqual(git.call_args.args[0], ["git", "merge-base", "base-tip", "pr-head"])
            changed.assert_called_once_with("common-ancestor", "pr-head")

    def test_new_branch_uses_fast_guards_not_full_regressions(self):
        scratch = quality.ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            event = pathlib.Path(directory) / "event.json"
            event.write_text(json.dumps({"before": "0" * 40}), encoding="utf-8")
            plan = quality.ci_selection({
                "GITHUB_EVENT_PATH": str(event), "GITHUB_EVENT_NAME": "push",
            })
            self.assertFalse(plan["full"])
            self.assertEqual(plan["scopes"], ["quality"])

    def test_full_selection_uses_one_mutation_and_one_regression_launcher(self):
        commands = quality.commands_for(quality.select(["requirements.txt"]))
        self.assertEqual(len(commands), 2)
        self.assertIn("--isolated", commands[0])
        self.assertEqual(commands[1][-1], "bin\\validate.cmd")

    def test_data_edits_do_not_test_validator_mutations(self):
        self.assertFalse(quality.select(["data/art/heroes/example.json"])["mutations"])

    def test_ci_dispatch_is_full_but_main_uses_changed_work_without_mutations(self):
        scratch = quality.ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            event = pathlib.Path(directory) / "event.json"
            event.write_text('{"before": "previous"}', encoding="utf-8")
            plan = quality.ci_selection({
                "GITHUB_EVENT_PATH": str(event), "GITHUB_EVENT_NAME": "workflow_dispatch",
            })
            self.assertTrue(plan["full"])
            self.assertTrue(plan["mutations"])
            with mock.patch.object(quality, "changed_paths", return_value=["docs/STATUS.md"]):
                plan = quality.ci_selection({
                    "GITHUB_EVENT_PATH": str(event), "GITHUB_EVENT_NAME": "push",
                    "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": "head",
                })
            self.assertFalse(plan["full"])
            self.assertFalse(plan["mutations"])

    def test_routine_ci_never_expands_into_slow_regressions(self):
        expected = {
            "tools.validators.test_quality_gates",
            "tools.validators.test_quality_selection",
            "tools.validators.test_validation_isolation",
        }
        for paths in ([], ["docs/STATUS.md"], ["data/schemas/codex-schema.json"],
                      ["tools/art/image_preparation.py"], ["unknown/source.py"]):
            with self.subTest(paths=paths):
                plan = quality.routine_ci_plan(quality.select(paths))
                self.assertFalse(plan["full"])
                self.assertFalse(plan["mutations"])
                commands = quality.commands_for(plan)
                self.assertEqual({command[-1] for command in commands}, expected)
                self.assertTrue(all(command[1:3] == ["-m", "unittest"] for command in commands))

    def test_ci_push_uses_exact_before_and_after(self):
        scratch = quality.ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            event = pathlib.Path(directory) / "event.json"
            event.write_text(json.dumps({"before": "abc123"}), encoding="utf-8")
            with mock.patch.object(quality, "changed_paths", return_value=["docs/STATUS.md"]) as changed:
                plan = quality.ci_selection({
                    "GITHUB_EVENT_PATH": str(event), "GITHUB_EVENT_NAME": "push",
                    "GITHUB_REF": "refs/heads/work", "GITHUB_SHA": "def456",
                })
            changed.assert_called_once_with("abc123", "def456")
            self.assertEqual(plan["scopes"], ["quality"])

    def test_process_failure_stops_and_children_use_ignored_scratch(self):
        with mock.patch.object(quality.subprocess, "run", return_value=mock.Mock(returncode=7)) as child:
            self.assertEqual(quality.run([["first"], ["must-not-run"]]), 7)
        child.assert_called_once()
        env = child.call_args.kwargs["env"]
        self.assertEqual(env["TEMP"], str((quality.ROOT / "tmp").resolve()))
        self.assertEqual(env["TMP"], env["TEMP"])
        self.assertEqual(env["TMPDIR"], env["TEMP"])

    def test_real_child_tempfile_is_below_repository_tmp(self):
        code = (
            "import pathlib,tempfile; "
            f"expected=pathlib.Path({str(quality.ROOT / 'tmp')!r}).resolve(); "
            "assert pathlib.Path(tempfile.gettempdir()).resolve()==expected; "
            "fixture=tempfile.TemporaryDirectory(); "
            "assert pathlib.Path(fixture.name).parent.resolve()==expected; "
            "fixture.cleanup()"
        )
        self.assertEqual(quality.run([[quality.sys.executable, "-c", code]]), 0)

    def test_local_changes_include_untracked_files_but_do_not_disable_ignore_rules(self):
        with mock.patch.object(quality.subprocess, "run", side_effect=[
            mock.Mock(stdout=b"docs/STATUS.md\0"),
            mock.Mock(stdout=b"tools/new_module.py\0"),
        ]) as child:
            self.assertEqual(quality.changed_paths("HEAD"), ["docs/STATUS.md", "tools/new_module.py"])
        self.assertIn("--exclude-standard", child.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
