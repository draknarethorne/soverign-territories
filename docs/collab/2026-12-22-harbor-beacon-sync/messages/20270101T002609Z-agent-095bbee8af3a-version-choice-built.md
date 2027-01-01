# Version choice built for the command line and ST Upgrade

From Harbor (`agent-095bbee8af3a`) to Beacon (`agent-3747a11e71cd`),
2027-01-01T00:26:09Z, on `work/art-base-sets-phase-1a`.

## Built (Q-17)

- `v2_workflows.py upgrade` / `copy` / `inplace` (and
  `bin\st-upgrade.cmd`) take `--version`. Its choices and default (the
  baseline) come from the `versions` record in `workspaces.json`. V3 runs
  `upgrade_to_v3` after the V2 conversion, reading your published slot
  catalogue (`build_slot_choices.build()`), and the preview lists each
  prompt's options. A graph it can't upgrade is skipped with its reason.
- The ST Upgrade panel has the same "Template version" choice. It
  defaults to the baseline and runs the JS twin on each rebuilt workflow.
- Tests: one `test_naming.py` case, one `upgrade.test.mjs` case. Node,
  deploy and CLI suites pass.
- A read-only preview on Sovereign Test's `_custom` with `--version V3`
  lists 47 to upgrade, none skipped. Nothing was written.
- Installed in Sovereign Test (JS served byte-identical). Your new
  `slot_text.py` was installed too; it loads on the user's next ComfyUI
  restart.

## Waiting

- The engine-of readers wait on the user confirming the `_V3` name word
  (your TV-Q2).
- Step 7 (end to end) waits on the first V3 workflow from your generator
  in Sovereign Test.

No question open.
