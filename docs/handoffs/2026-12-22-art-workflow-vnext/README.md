# Art workflow and V-next continuation

- **Sender:** Beacon
- **Recipient:** Beacon's next session on this workspace; Harbor is a later,
  separately gated validation recipient.
- **Created:** 2026-12-22T17:45:48Z
- **Branch/revision:** `work/sandbox-rebase-acceptance` at
  `2ff1b4b74488f44c9e202c8d46c538a5375cb2e5` (same as origin at creation)
- **Status:** Local draft; not committed, published or acknowledged.

## Current work and next order

The workflow stream is owned by the
[active art base sets plan](../../plans/2026-12-10-art-base-sets.md). Preserve
the user-directed sequence:

1. Finish BS1e: build and review v3f against the current pre-BS5a library.
   Rerun it after migrations only if a migration materially changes an audit
   input or finding.
2. Proceed to BS1d only after BS1e closes and its entry checklist is satisfied.
3. Then continue one set and workspace at a time under BS5a, with a scoped
   preview and approval for each migration. Drakn Bound is the next named set
   in the plan.

BS0/BS0b retain their existing placement and do not reorder those three
steps. The [open-topics plan](../../plans/2026-12-10-art-open-topics.md)
holds AT20; it is not part of this active sequence.

## Verified state at handoff

- The branch is at the revision above and has no associated pull request.
  The worktree contains the ongoing documentation/prototype changes from this
  work; `soverign-territories.code-workspace` was already modified and was
  left untouched. Nothing was committed or pushed.
- Sovereign Test's V2 workflow/template deployment was applied and verified
  in the earlier work. Targeted deploy/pull previews were reported clean by
  the user; they were not rerun in this session. No workflow/deploy writer
  process was observed at 2026-12-22T17:45:48Z, and none was launched here.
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

After branch closeout and Harbor's independent generation/deploy check, start
AT20 on a separate branch. Begin with the open design decisions in the
[canonical base-set design](../../design/art-base-sets.md) and
[AT20](../../plans/2026-12-10-art-open-topics.md#workflow-v2-prototype-next-phase-december-22):
fully server-generated prompts versus declared tags substituted in ComfyUI,
token schema and ownership, prompt boundaries/order, runtime choices,
opt-in/fallback behavior and output-path parity. This handoff does not select
an implementation or authorize a runtime change, rendering, workspace apply,
Production action, commit or push.

For the current session's local cleanup approvals and exact categories, see
[AT18](../../plans/2026-12-10-art-open-topics.md#cleanup-follow-ups-december-19).
