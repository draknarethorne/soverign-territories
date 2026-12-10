# Source-driven generation and workspace placement plan

> **Superseded:** 2026-12-03 14:20:00 -06:00 (local offset recorded).
> **Reason:** the supporting sheet was folded into the single source-driven
> workflow plan when the user consolidated workflow planning.
> **Successors:** [source-driven art pipeline plan](../completed/2026-12-03-source-driven-art-pipeline.md); its [transfer ledger](../completed/2026-12-03-source-driven-art-pipeline.md#transfer-ledger-2026-12-03) maps every task.
> **Unfinished work:** WFP0-WFP7 moved unchanged; WFP8 and WFI1 were added there.
> **Context:** target behavior in the [design](../../../design/art-workflow-generation.md); dispositions in the [consolidation audit](../../../audits/2026-12-03-workflow-plan-consolidation.md).
> **Completion:** archival is not implementation; WFP0-WFP7 remain open in the successor.

**Status:** dropped (superseded; not completed)

## Result

No WFP task was implemented here; the sheet's content now lives in the
successor plan. The text below is history.

## Outcome and boundaries

New, moved and renamed valid art and animation assemblies should
automatically generate eligible prompts and workflows and land in configured
workspace folders matching their respective source locations. Apply the same
discovery, routing, placement and output-prefix/subsection rules to both.
A workspace selects a set or character
subtree, not individual workflow names; the same workflow has the same
relative folder in every home. A newly added valid assembly within an
enabled selection needs no per-file routing configuration or separate
operator step. Generated repository files should stay flat and stable where
practical. Remove workspace- and workflow-specific placement logic and its
obsolete configuration as consumers migrate; preserve unrelated settings,
engine/input behavior and safeguards. The user accepts
possible Git history loss when an actual rename cannot be detected.

Phase 0 reorganizes `data/animation/_sets` into the intended phase/family
folders before unified implementation, rather than adding a video routing
exception. Exact moves and classification require a reviewed manifest.
Current prompts are nested; this requires a reviewed migration rather than a
claim that flat prompt storage already exists. The existing dynamic image
subsection is a different concern from workspace workflow placement. Preserve
manual work, source identities and existing image outputs. The two Angelica
`Alpha_2_Bare` files are retained; the user identifies 80 Angel Primes
`NeutralBase` files as orphans. Their disposition is not permission for an
unpreviewed cleanup or other-workspace changes.

## Discovery completed for review

The design now records a read-only 8,916-art-assembly identity and flat-name
scan, the 1,104 `poseSource` references, 956 animation `source.artCard`
references, actual placement and graph consumers, and the limits of existing
backup receipts. No duplicate art IDs, animation IDs or art prompt basenames
were found case-insensitively in that snapshot. This does not cover
video/flow/manual name collisions or the full physical inventory of the other
workspaces; WFP2 remains open for those and other migration preflight checks.

The proposed inventory distinguishes proven managed predecessors from
unknown files; the former can be reconciled with verified backups and recovery
after approval, while the latter remain untouched. Direct source-folder
placement can be staged before flattening nested prompts. Flattening first
would lose current stage/family, text-template, video-family and image-prefix
context; the proposed logical compatibility record must preserve it. Path
references across source moves remain a reference-contract decision, not a
solved automatic behavior.

## Implementation phases and gates

These phases organize the existing WFP tasks below; they do not activate
the work or add a competing queue. Each phase ends with an inspectable
deliverable and focused checks. Later implementation or workspace rollout
still requires the relevant user approval.

| Phase | Existing owner | Deliverable and exit gate |
| --- | --- | --- |
| 0. Organize animation sources | WFP0 | Inventory all animation assemblies, intended phase/family paths and consumers; review a reversible move map, then organize sources and update directly affected path consumers. Verify one-to-one coverage, preserved content/IDs, discovery, references, prompt/prefix comparisons and required data checks. No workspace publication. |
| 1. Review and inventory | WFP1-WFP2 | Agree on remaining decisions; map consumers, existing placement configuration, migration risks and observability gaps. Produce a removal/retain ledger with concrete evidence and a bounded baseline measurement plan. No workspace writes. |
| 2. Contracts and validation | WFP3 | Specify common subtree selection, literal source-relative art/animation paths, shared output-prefix/subsection rules, identity/references and collision handling; update approved schema/validation with isolated checks before dependent code. |
| 3. Discovery and generation | WFP4 | Build the source processing record and fixture-test art/animation prompt/workflow generation with flat stable repository paths and compatibility; instrument discovery, validation and generation. Verify new/moved/renamed sources, inputs and shared prefix rules. Existing tracked prompt migration remains gated in phase 6. |
| 4. Reconciliation and operations | WFP4-WFP5 | Implement workspace ownership, recoverable transactions and common placement; add read-only preview, apply/check, console progress, correlated diagnostics and timings. Exercise collisions, manual edits, failures, multi-home outcomes and recovery in disposable fixtures. |
| 5. Automation and removal | WFP5 | Implement the approved enabled trigger, catch-up and dependency handling; retire obsolete placement-only branches, configuration and files after consumer migration. Update help/runbooks and verify the removal ledger and focused regressions. |
| 6. Migration review | WFP6 | Preview prompt migration, adoption and exact per-workspace changes, collisions, prefix differences, recovery and known orphan candidates. Obtain separate approval for each migration/publication scope; retain protected/manual work. |
| 7. Rollout and acceptance | WFP7 | Apply only separately approved batches, verify actual paths, logs, receipts, backups and no-op reruns, then obtain the user's visual/operational review. Record unresolved exceptions and measured results without claiming unmeasured speedups. |

WFP4 and WFP5 span phases because each owns a coherent existing task; the
phase gates separate their generation, reconciliation and automation slices.
Capture comparable timing evidence only with authorized bounded work; an
implementation decision or documentation review does not authorize a live
benchmark, unattended writer or workspace migration.

## Ordered work

- **WFP0 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** Organize animation source assemblies before the
  unified pipeline implementation. Inventory every source, its intended
  phase/family, current outputs, explicit references, scaffold/test consumers
  and case-insensitive collisions. Review a one-to-one move manifest,
  ambiguous classifications, exact affected consumers and rollback; then
  move tracked source files without changing curated content or IDs and
  update directly dependent paths. Verify recursive discovery, source and
  reference coverage, prompt/graph input and prefix comparisons; run
  `cmd /c bin\check.cmd` and focused tests, including isolated validation
  if schema/validator behavior changes. Update directly related current
  documentation after the moves. **Gate:** review the exact move map before
  applying; no workspace publication or rendered-output cleanup follows.
- **WFP1 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** Review the proposed design with the user. Work out
  how to deliver the selected source-folder authority and flat generated
  storage, including prompt migration and stable names, source-reference
  and rename handling, manifest ownership/adoption, manual edits, unattended
  trigger and allowed workspace scope. Review source-subtree selections,
  identical relative paths across homes and selected-root move handling.
  Specify the shared image/video output-prefix and subsection behavior and
  review expected differences. **Gate:**
  explicit design/implementation selection; this documentation is not
  implementation approval.
- **WFP2 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** Inventory the actual source/output and consumer graph,
  current nested prompt paths, flat repo graphs, case/name collisions,
  references, manual exceptions and active engine/home routes. Identify
  placement-only branches versus stage, input, video, flow, final and
  reference consumers; identify per-file discovery or routing setup that can
  be eliminated and trace stage-specific and on-request exceptions.
  Identify placement-only configuration entries/files, their consumers and
  which shared settings must remain; establish instrumentation gaps and a
  safe comparable baseline measurement plan.
  Complete the remaining video/flow/retained/manual
  collision and per-workspace inventories, including exact adoption
  candidates and incomplete reference coverage. Produce a read-only
  migration/compatibility proposal; preserve character and assembly wording.
- **WFP3 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** After design approval, specify the source/path and
  identity contract and update schema/validation before code. Preserve
  existing names, reference checks and semantic stage/input rules; remove
  duplicated path inference only after dependent behavior is accounted for.
  Define stable-ID and legacy path-reference handling, namespace collisions,
  animation identity, shared output-prefix rules, subtree selection and
  source-folder move semantics before asserting automatic reference
  resolution. Test new families and aliases without per-file mapping changes.
- **WFP4 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** Implement and fixture-test source-derived placement and
  flat generation, including add, move, proven and ambiguous rename, shared
  component changes, collision/refusal, stable generated paths and preservation
  of graph input behavior and the common image/video prefix rules. Implement
  the approved inventory, collision-aware classification and recoverable per-workspace
  managed update/move transactions; hold ambiguous files and external edits.
  Cover Qwen, FireRed, MiniMax/video, alternate flows, overlapping selections,
  new heroes and the same relative path across multiple homes. Keep manual and
  protected files intact. Add the design's phase timings, console progress,
  correlated diagnostics and per-home outcomes as each slice is implemented.
  Run focused regressions and, for schema/validator changes, the required
  isolated validation.
- **WFP5 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** Implement the approved coordinated preview/apply/check
  and enabled automatic trigger selected at WFP1, with restart catch-up, visible
  failures, incomplete-write handling, dependency catch-up, locking and
  safe recovery. No additional per-file setup for ordinary valid supported
  assemblies after the scope is enabled. Remove verified obsolete placement
  branches, entries and files without deleting unrelated live settings; close
  the removal ledger and update supported launcher help and runbooks. Test
  visible progress, partial failure, timing and read-only preview behavior.
- **WFP6 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** Review the one-time prompt-storage migration and
  exact workspace reconciliation, bootstrap adoption evidence, collisions,
  source references, backup receipts and rollback. Inventory Angel Primes
  first, then each additional affected workspace. Preview the 80 Angel Primes
  `NeutralBase` orphans and stale repo copies separately; retain both
  Angelica exceptions. **Gate:** explicit scope and apply approval; no
  unreviewed orphan deletion or workspace writes.
- **WFP7 [moved 2026-12-03 unchanged to the source-driven art pipeline plan]** After separately authorized migration/publication,
  verify actual physical paths, graph inputs, image prefixes, backups and
  idempotent rerun in each selected workspace. The user then inspects and
  tests the organized workspaces. Record actual acceptance and unresolved
  exceptions; tests or previews alone are not human acceptance.

**Dependencies:** WFP0 -> WFP1 -> WFP2 -> WFP3 -> WFP4 -> WFP5 -> WFP6 -> WFP7.
WFP2's evidence may refine WFP1 before implementation. Apply and human
acceptance remain separate gates even if development is selected later.

## Required review evidence

Before WFP1 closes, the user should be able to inspect:

1. The source-subtree selection and common workspace path model, including
   overlapping selections and newly added heroes or assemblies without
   per-file routing, and how flat repository storage stays independent from
   the source family.
2. The proposed treatment of old nested prompt paths and existing references,
   including collisions, one-time changes, history and rollback.
3. Add, move and rename behavior, including stable source identity, referenced
   source paths, unprovable predecessor association and safe treatment of old
   files that might be hand-made.
4. How automatic processing will work after enabling a scope, including
   restart/catch-up, dependency changes and explicit failure reporting.
5. Which code branches, duplicate mappings and commands can actually be
   retired after tracing stage, input, video, on-request and other consumers;
   no speculative deletion.
6. Inventory location, initial adoption, manual edits, transaction/recovery
   and concurrent-machine policy, with concrete classification and failure
   tests.
7. A staged route to workspace testing, with a separate preview and approval
   for each workspace and its recovery evidence.
8. The implementation phases, obsolete-logic removal ledger and observable
   progress, error and timing contract, including bounded baseline/comparison
   evidence and no success-shaped partial failure.
9. The reviewed animation move manifest, phase-zero verification and the
   planned paired-source acceptance cases for common discovery, workspace
   placement and output-prefix rules. Implementation proof belongs to later
   phases.
