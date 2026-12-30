# Art workflow and V-next continuation

- **Sender:** Beacon
- **Recipient:** Beacon's next session on this workspace; Harbor is a later,
  separately gated validation recipient.
- **Created:** 2026-12-22T17:45:48Z
- **Branch/revision:** `work/sandbox-rebase-acceptance` at
  `2ff1b4b74488f44c9e202c8d46c538a5375cb2e5` (same as origin at creation)
- **Status:** Refreshed 2026-12-30 at the branch close (draft PR #3); the
  December 30 section below is current and the rest is the December 22
  record.

## December 30 refresh (current)

| Field | Content |
| --- | --- |
| Work | Base-set Phase 1 closed and its plan is archived with its [Result](../../plans/_archive/completed/2026-12-10-art-base-sets.md#result). The active plan is the [Phase 1a and Phase 2 plan](../../plans/2026-12-22-art-base-sets-phase-1a.md), Queue focus BS1e (v3f audit, 41-piece variety, `fill`, entry checklists) then BS1d. Then migrate the remaining sets (Sovereign Dawn, Elder Dragons, brand set) one at a time under BS6. |
| Holding | V3 prompts and poses (PV1-PV6) in the [V2 prompts prototype](../../plans/2026-12-22-art-workflow-v2-prompts-prototype.md), on a new branch when the user chooses. Harbor's [ST ComfyUI tools](../../plans/2026-12-30-st-comfyui-tools.md) (SC1-SC12, Harbor leads). |
| Authority | No renders, no Production. Preview every deploy before applying. User-only: the BS1e review decisions, which PV and SC tasks start, and any shared size change (SC5). |
| Evidence | Every workspace on Beacon's machine was rebuilt December 30 from Harbor's final templates (`deploy --all --mode rebuild`), with 944x1104 from the git-ignored `machine-tuning.local.json`; the [STATUS](../../STATUS.md) checkpoint has the state. |
| Processes | None left running after the branch close. |
| Exceptions | Older collab threads still have open questions; Harbor closes them out next branch (see the [Q-9ef732fda074-6 answer](../../collab/2026-12-22-harbor-beacon-sync/messages/20261230T061609Z-agent-9ef732fda074-v3-transfers.md)). |
| Resume | Read this table, the [STATUS](../../STATUS.md) checkpoint and the active plan. No reset or intake is needed. |

## December 22 record

### Current work and next order (December 22)

The workflow stream is owned by the
[active art base sets plan](../../plans/_archive/completed/2026-12-10-art-base-sets.md), now
limited to Phase 1. Its
[rescope and exit](../../plans/_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22)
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

### Verified state at handoff (December 22)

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

### Harbor validation gate (December 22)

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

### AT20 and authority (December 22)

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
