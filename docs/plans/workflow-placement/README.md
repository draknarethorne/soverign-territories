# Source-driven generation and workspace placement plan

**Status:** Proposed, review pending; no implementation or workspace action is
authorized. This supporting plan belongs to the existing
[manual workflow plan](../2026-10-22-manual-prompts-to-art-library.md#dec-2-source-driven-generation-and-workspace-placement-plan);
it is not a new active plan or Queue focus. The parent owns the exact user
feedback, WF1/P9/P19 integration and the decision to select/transfer work.
The [internal design proposal](../../design/art-workflow-generation.md) owns
the target behavior and acceptance scenarios; the
[audit](../../audits/2026-12-02-deployed-workflow-structure.md) owns observed
Angel Primes evidence.

## Outcome and boundaries

New, moved and renamed valid art assemblies should automatically generate
eligible prompts and workflows and land in configured workspace folders
matching the source location. Generated repository files should stay flat
and stable where practical. Simplify or consolidate placement inference and
operator steps where their other purposes remain protected. The user accepts
possible Git history loss when an actual rename cannot be detected.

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

## Ordered work

- [ ] **P1 either** WFP1 Review the proposed design with the user. Work out
  how to deliver the selected source-folder authority and flat generated
  storage, including prompt migration and stable names, source-reference
  and rename handling, manifest ownership/adoption, manual edits, unattended
  trigger and allowed workspace scope. Clarify image-prefix behavior without
  reopening the approved subsection logic. **Gate:**
  explicit design/implementation selection; this documentation is not
  implementation approval.
- [ ] **P1 ai** WFP2 Inventory the actual source/output and consumer graph,
  current nested prompt paths, flat repo graphs, case/name collisions,
  references, manual exceptions and active engine/home routes. Identify
  placement-only branches versus stage, input, video, flow, final and
  reference consumers. Complete the remaining video/flow/retained/manual
  collision and per-workspace inventories, including exact adoption
  candidates and incomplete reference coverage. Produce a read-only
  migration/compatibility proposal; preserve character and assembly wording.
- [ ] **P1 ai** WFP3 After design approval, specify the source/path and
  identity contract and update schema/validation before code. Preserve
  existing names, reference checks and semantic stage/input rules; remove
  duplicated path inference only after dependent behavior is accounted for.
  Define stable-ID and legacy path-reference handling, namespace collisions,
  video identity and source-folder move semantics before asserting automatic
  reference resolution. Test new families and aliases without per-file
  mapping changes.
- [ ] **P1 ai** WFP4 Implement and fixture-test source-derived placement and
  flat generation, including add, move, proven and ambiguous rename, shared
  component changes, collision/refusal, stable generated paths and preservation
  of existing image-prefix and graph input behavior. Implement the approved
  inventory, collision-aware classification and recoverable per-workspace
  managed update/move transactions; hold ambiguous files and external edits.
  Cover Qwen, FireRed, MiniMax/video, alternate flows and configured
  workspace layouts. Keep manual and protected files intact. Run focused
  regressions and, for schema/validator changes, the required isolated
  validation.
- [ ] **P1 ai** WFP5 Implement the approved coordinated preview/apply/check
  and enabled automatic trigger selected at WFP1, with restart catch-up, visible
  failures, incomplete-write handling, dependency catch-up, locking and
  safe recovery. No additional per-file setup for ordinary valid supported
  assemblies after the scope is enabled. Consolidate only verified obsolete
  steps; update supported launcher help and runbooks.
- [ ] **P1 either** WFP6 Review the one-time prompt-storage migration and
  exact workspace reconciliation, bootstrap adoption evidence, collisions,
  source references, backup receipts and rollback. Inventory Angel Primes
  first, then each additional affected workspace. Preview the 80 Angel Primes
  `NeutralBase` orphans and stale repo copies separately; retain both
  Angelica exceptions. **Gate:** explicit scope and apply approval; no
  unreviewed orphan deletion or workspace writes.
- [ ] **P1 either** WFP7 After separately authorized migration/publication,
  verify actual physical paths, graph inputs, image prefixes, backups and
  idempotent rerun in each selected workspace. The user then inspects and
  tests the organized workspaces. Record actual acceptance and unresolved
  exceptions; tests or previews alone are not human acceptance.

**Dependencies:** WFP1 -> WFP2 -> WFP3 -> WFP4 -> WFP5 -> WFP6 -> WFP7.
WFP2's evidence may refine WFP1 before implementation. Apply and human
acceptance remain separate gates even if development is selected later.

## Required review evidence

Before WFP1 closes, the user should be able to inspect:

1. The source-to-workspace path model and how flat repository storage remains
   independent from the source family.
2. The proposed treatment of old nested prompt paths and existing references,
   including collisions, one-time changes, history and rollback.
3. Add, move and rename behavior, including stable source identity, referenced
   source paths, unprovable predecessor association and safe treatment of old
   files that might be hand-made.
4. How automatic processing will work after enabling a scope, including
   restart/catch-up, dependency changes and explicit failure reporting.
5. Which code branches and commands can actually be retired after tracing
   their stage, input, video and other consumers; no speculative deletion.
6. Inventory location, initial adoption, manual edits, transaction/recovery
   and concurrent-machine policy, with concrete classification and failure
   tests.
7. A staged route to workspace testing, with a separate preview and approval
   for each workspace and its recovery evidence.
