# Source-driven art pipeline: start WFP1

- **From:** workflow-stream session (Beacon), this machine.
- **To:** a new workflow-stream chat on the same machine.
- **Created:** 2026-12-06. Branch `work/sandbox-rebase-acceptance`; based on
  `0bae91796` plus this handoff's commit. Verify the actual branch state
  before acting.
- **Delivery:** tracked continuation only; there is no private payload.

## Work

The active owner is the
[source-driven art pipeline plan](../../../../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md),
Queue focus **WFP0, WFP1**. Target behavior, open decisions and acceptance
gates live in the
[art workflow generation design](../../../../design/art-workflow-generation.md).
Do not copy them here; read them.

| Task | State | Next entry gate |
| --- | --- | --- |
| WFP0 | Implemented, regenerated and deployed (956 animation cards organized; `908850a07`). | User review and visual acceptance only; no further implementation. |
| WFP1 | Video naming/prefix slice decided and implemented. Art naming, flat storage, manifests and workspace routing remain open. | Walk the user through the design's **Decisions for review** (8 items) and the plan's **Required review evidence** (9 items); record explicit selections. |
| WFP2 | Not started. | May run alongside WFP1 as read-only inventory; its evidence may refine WFP1. |
| WFP3+ | Not started. | Explicit WFP1 design/implementation selection. |
| WFC1, WFC2 | Deferred backlog (Edit tuning, schema-aware JSON editor). | Do not start without a new request. |

Recommended first slice: summarize each open decision with a recommended
default and the evidence needed, ask the user in one structured form per
topic, and start WFP2's read-only consumer/collision inventory while waiting.

## Recent state (observed 2026-12-06)

- `d40e9e36d`: `keyDetails: ["ownBust"]` on all 132 female custom `0_Edit`
  assemblies; 64 source-preserving `key_block` overrides now begin with
  `{{KEY_BEFORE_BUST}}`. Male custom assemblies were deliberately unchanged
  (they lack `art.physique.bust`). The 131 changed prompts are regenerated
  but **not** rebuilt into workflow graphs or deployed.
- `0bae91796`: workspace `files.autoSave` enabled.
- Earlier: full regeneration and patch deployment to Drakn Sisters,
  Drakness, Angel Primes and Sovereign Females, followed by retirement of 985
  obsolete MiniMax videos with workspace-local verified backups. Run IDs are
  recorded under WFP0 in the plan.
- Remote and local were in sync (`0 0`) after the last pull; no other
  remote branch had moved in five weeks.

## Authority

- Allowed without asking: reading, read-only inventory, design discussion,
  documentation of selected decisions, fixture tests under ignored `tmp\`.
- Ask first: any design/policy selection (all WFP1 decisions are user-only),
  schema changes, tracked file moves, prompt migration.
- Separate approval per action: workspace deployment, orphan cleanup,
  rendering, commit/push of non-collaboration work. Never mutate Production
  library roots; Library/likeness/Gallery work belongs to Harbor's plan.
- Preserve hand-curated art JSON, manual `zz_` workflows, the two Angelica
  `Alpha_2_Bare` workflows and the user's in-progress manual edits.

## Evidence

- `cmd /c bin\check.cmd` exited 0 before `d40e9e36d` and in its pre-commit.
- Last targeted `bin\validate.cmd --scope workflow --check` passed 17
  modules (124 workflow tests) before Harbor's merge; it was not rerun after
  pulling `51e69dd21`. A historical full `bin\validate.cmd` failure (28
  likeness temp-attribute errors) is outside this stream and unverified
  after the merge.
- No renders and no human visual acceptance for any recent deployment.

## Processes

No writer, deployment, waiter or long-running job was left running.

## Exceptions

- Optional publication of the ownBust prompts needs a Qwen/FireRed workflow
  rebuild, preview and per-workspace deploy approval.
- Out-of-scope install-only/legacy workflows remain in workspaces (counts in
  the plan's WFP0/WFP6 notes); they are WFP6 migration-review items.
- Harbor's machine still has to pull these changes; expect Markdown
  conflicts in shared plans/status and reconcile, do not overwrite.

## Resume

No reset, intake or regeneration is needed to begin. Start with
`git fetch` and `git status`, then read the plan and design sections above.

## Starter prompt for the new chat

```text
Resume the workflow stream on the source-driven art pipeline. Read
docs/handoffs/2026-12-06-source-driven-pipeline-start/README.md, then the
plan docs/plans/2026-12-03-source-driven-art-pipeline.md (Queue focus WFP0,
WFP1) and docs/design/art-workflow-generation.md. Verify git state first.

Goal: close WFP1 by walking me through the design's "Decisions for review"
and the plan's "Required review evidence". For each decision give a
recommended default, its trade-offs and the evidence it rests on, then ask
me with structured questions grouped by topic. While I review, run WFP2's
read-only inventory (consumers, nested prompt paths, collisions, placement-
only branches/config, instrumentation gaps). Record my selections in the
plan/design, then propose the WFP3 contract slice. No workspace writes,
deployments, renders, tracked file moves or schema changes without my
explicit approval.
```
