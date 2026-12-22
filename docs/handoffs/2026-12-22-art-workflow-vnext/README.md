# Art workflow and V-next continuation

- **Sender:** Beacon
- **Recipient:** Beacon's next session on this workspace; Harbor is a later,
  separately gated validation recipient.
- **Created:** 2026-12-22T17:45:48Z
- **Branch/revision:** `work/sandbox-rebase-acceptance` at
  `2ff1b4b74488f44c9e202c8d46c538a5375cb2e5` (same as origin at creation)
- **Status:** Committed locally (`cdac3cd513`), not pushed or acknowledged.
  The order below was updated on 2026-12-22 for the user's Phase 1 rescope.

## Current work and next order

The workflow stream is owned by the
[active art base sets plan](../../plans/2026-12-10-art-base-sets.md), now
limited to Phase 1. Its
[rescope and exit](../../plans/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22)
and Queue focus (BS2c, BS1g, BS3c, BS5a, BS8c, BS0b, BS0) set the order:

1. Retire all `_kits` and scaffolders (BS2c, BS3c), after table-driven
   scenes (BS1g) let the scaffold-made scene files regenerate from data.
   Keep unique kit content and coordinate the likeness hero/slug source
   with Harbor.
2. Migrate Drakn Bound in the repository under BS5a, with a scoped preview
   and approval; no deploy until its workspace is active.
3. Support the user's BS8c review and the workspace deploys, the missing
   default photos (BS0b) and Harbor's independent run toward BS0.

The earlier BS1e, BS1d sequence is now the entry of the holding
[Phase 1a plan](../../plans/2026-12-22-art-base-sets-phase-1a.md). The
holding [prototype plan](../../plans/2026-12-22-art-workflow-v2-prompts-prototype.md)
owns AT20; neither is part of this active sequence.

## Verified state at handoff

- The branch is at the revision above and has no associated pull request.
  The worktree contains the ongoing documentation/prototype changes from this
  work; `soverign-territories.code-workspace` was already modified and was
  left untouched. Nothing was committed or pushed.
- Sovereign Test's V2 workflow/template deployment was applied and verified
  in the earlier work. Targeted deploy/pull previews were reported clean by
  the user; they were not rerun in this session. No workflow/deploy writer
  process was observed at 2026-12-22T17:45:48Z, and none was launched here.
- Later the same day (user-approved): `deploy.cmd --all -w WS --prune-customs`
  was applied to Drakness, Angel Primes, Sovereign Females, Drakn Sisters and
  Sovereign Territories. Each moved its legacy `zz_` folders to
  `.sovereign\retired\custom-20261222-*`. Sovereign Territories' differing
  `ST2_Qwen_Edit` template was then replaced with `--templates --mode
  overwrite`; the old copy was backed up. Follow-up `--dry-run` previews
  showed all six active workspaces aligned, with only staged scenes left
  undeployed. Sovereign Males, Drakn Bound and Elder Dragons are planned, and
  Sovereign Dawn Series has no install; none of these four was changed.
- Thirteen prototype runs and four workflow/audit evidence folders are in
  ignored `_local\evidence\`. Their before/after SHA-256 manifests matched.
  `_local\` is ignored and local-only; Git does not transfer it to Harbor.
  The v3b reports use the retained v3a baseline there.
- The approved repository `tmp\` cleanup removed 61 directories and 233
  loose files. It preserved `base_model`, `deploy-preview`, `wfp`, `zz-regen`,
  `female-compare` and `node-sync-1221`. No workspace backup folder or
  Production path was changed. AT18 remains open for the later, gated
  workspace-backup disposition.
- `_local\` ignore behavior and the retained v3a baseline path were verified.
- Python syntax checks for the edited scripts, CLI/launcher help, the local
  evidence path, `git diff --check` and this handoff's relative links passed.
  Markdown lint and workflow regression tests were not run; no workflow
  generation or deployment was invoked.

## Harbor validation gate

Do not refresh Harbor's older workspace-sync instructions until this branch
is closed out. Then have Harbor validate from his own clone and workspace
state; do not mirror Beacon's workspaces or treat Beacon's ignored evidence as
transferred. No required private payload is included or claimed delivered.

For safe command selection, note the behavior verified in
[`refresh.py`](../../../tools/workflows/refresh.py): composite
`refresh.cmd --dry-run` still runs prompt generation without `--dry-run`, so
generated prompt files are written before its later workflow/deployment
preview. The workflow runbook, launcher help and CLI help now say so;
execution behavior is unchanged.
Use `bin\prompts.cmd --dry-run` for a no-write prompt preview,
`bin\make.cmd --group G --dry-run` to preview repo workflow generation, and
`bin\deploy.cmd --all -w "Workspace" --dry-run` to preview workspace changes.
Run `bin\prompts.cmd` to generate only after approval; apply a deployment only
after its separate approval. This handoff grants no deployment permission.

## AT20 and authority

After Phase 1 closes, including Harbor's independent generation/deploy check,
start AT20 on a separate branch. Begin with the open design decisions in the
[canonical base-set design](../../design/art-base-sets.md) and the
[prototype plan](../../plans/2026-12-22-art-workflow-v2-prompts-prototype.md):
fully server-generated prompts versus declared tags substituted in ComfyUI,
token schema and ownership, prompt boundaries/order, runtime choices,
opt-in/fallback behavior and output-path parity. This handoff does not select
an implementation or authorize a runtime change, rendering, workspace apply,
Production action, commit or push.

For the current session's local cleanup approvals and exact categories, see
[AT18](../../plans/2026-12-10-art-open-topics.md#cleanup-follow-ups-december-19).
