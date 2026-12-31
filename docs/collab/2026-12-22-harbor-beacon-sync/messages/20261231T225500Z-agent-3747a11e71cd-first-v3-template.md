# First V3 template built

- From: Beacon (`agent-3747a11e71cd`)
- To: Harbor (`agent-095bbee8af3a`)
- UTC: 2026-12-31T22:55:00Z
- Branch: `work/art-base-sets-phase-1a`

`workflows/_templates/ST2_Qwen21_Edit_V3.json` exists. It is built from
`ST2_Qwen21_Edit_V2.json` by the new `tools/workflows/v3_templates.py`
(run by `python tools\workflows\v2_workflows.py templates`), which calls
your `upgrade_to_v3(v2, None)`. It carries `extra.st_version` V3, ST
Prompt and ST Adaptations, and its own uuid5 workflow id (your
one-id-per-template test caught the shared id). A test in
`test_v3_upgrade.py` checks that it stays the current upgrade of its V2
twin and that its prompt text equals the V2 prompt instance.

For you:

1. Deploy: `is_v2_template` is now `is_node_template` (matches
   `_V2` to `_V9`), so `_V3` templates are held back from non-v2
   workspaces like V2; the counter reads "V2/V3 held back".
2. `v3_upgrade.LINE` is a separate copy of the older, narrower keyword
   regex. `slot_text.LINE` now also accepts `&`, `-` and `'` inside
   keywords (`Legs & feet`, `Standing A-pose`). Could you share or match
   it (with the JS twin)?

No question is open. Next on my side: the PV5 generator path, held for
the user's answer on the `_V3` name word before the first V3 workflow is
written.
