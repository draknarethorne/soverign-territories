# 2026-12-03: source-driven art and animation pipeline

**Status:** active (sole plan for workflow, template, prompt generation,
deployment and on-demand rendering work)

**Queue focus:** WFP0, WFP1

**Stream:** the workflow stream. Library, likeness, Gallery and intake work
belong to the library stream's own active plan. This plan replaced the
manual prompts, workflow-placement, CLI simplification, finals and
reference rendering plans on 2026-12-03; every unfinished task from them
has a disposition in the
[transfer ledger](#transfer-ledger-2026-12-03) and the
[consolidation audit](../audits/2026-12-03-workflow-plan-consolidation.md).
New workflow-area ideas join this plan as backlog; they do not start a
parallel plan.

**Design:** the [art workflow generation design](../design/art-workflow-generation.md)
owns target behavior, exceptions, failure cases and acceptance scenarios.
The [Angel Primes audit](../audits/2026-12-02-deployed-workflow-structure.md)
owns observed placement evidence and the user's stated preference.

## Outcome

Dropping a valid art or animation JSON file into a `_sets` folder produces
its prompt and workflow and deploys it to every workspace whose selected
source subtree contains it, at the same source-relative folder, with no
per-file or per-workflow configuration. Moves and renames follow the source.
Generated repository prompts and workflows stay flat and stable where
practical. Art and animation follow identical discovery, placement and
output-prefix rules; there is no video exception.

Priorities, in the user's order:

1. Dynamic support for new, moved and renamed source files, with workspace
   placement following the source location.
2. Flat generated repository files, accepting history loss on renames that
   cannot be detected automatically.
3. Simplification: remove workspace- and workflow-specific placement logic
   and its configuration, and consolidate or retire steps proven unnecessary.

Known managed files are replaced or moved automatically with recoverable
backups. Unknown or hand-placed files (for example the two retained Angelica
`Alpha_2_Bare` workflows) are reported, never removed. Logging, console
progress and phase timings are part of each phase, not a later add-on.

## Boundaries

- Preserve curated art and animation JSON wording, IDs and hand-maintained
  data; reorganize only through reviewed move maps.
- Preserve manual `zz_` work, existing rendered images and videos, frozen
  receipts and selected inputs.
- Each workspace migration and publication needs its own preview and
  approval. Tests and previews are not human acceptance.
- On-demand rendering (phase 8) adopts this plan's naming and prefix rules
  with its own top-level rendering folder; there is one output convention,
  not a competing R44 policy.
- Library, likeness, Gallery and intake work belong to Harbor's owners.

## Implementation phases and gates

These phases organize the WFP tasks below. Each phase ends with an inspectable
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
| 8. On-demand rendering and inputs | WFP8, WFI1 | Start by agreeing the rendering naming/folder contract with the user; then rebuild Gallery-selected render jobs on the shared naming, prefix and manifest rules. Hero input photo selection (WFI1) follows organized workspaces. |

WFP4 and WFP5 span phases because each owns a coherent existing task; the
phase gates separate their generation, reconciliation and automation slices.
Capture comparable timing evidence only with authorized bounded work; an
implementation decision or documentation review does not authorize a live
benchmark, unattended writer or workspace migration.

## Ordered work

- [ ] **P1 either** WFP0 Organize animation source assemblies before the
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
  - Progress, 2026-12-04: the user approved the layout and naming in Q&A.
    All 956 cards were moved and renamed, prompts regenerated and repo
    MiniMax workflows renamed; only their prefixes changed. The source and
    policy change was committed and pushed in `908850a07`; the orphan-backup
    support and regenerated custom Edit prompts/workflows followed in
    `64fada494` and `7a77ef668`. Art and video prompts and workflow types
    were regenerated, then patch-deployed to the four active workspaces.
    Deployment backup runs: Drakn Sisters `20261204-162910-316401`
    (260 verified), Drakness `20261204-163038-475514` (26 verified), Angel
    Primes `20261204-163051-417837` (574 verified), Sovereign Females
    `20261204-163337-647375` (27 verified). The rule is in the
    [design](../design/art-workflow-generation.md#selected-layout-and-naming-implemented-locally-2026-12-04).
    Open: user review and visual acceptance; no renders were run.
- [ ] **P1 either** WFP1 Review the proposed design with the user. Work out
  how to deliver the selected source-folder authority and flat generated
  storage, including prompt migration and stable names, source-reference
  and rename handling, manifest ownership/adoption, manual edits, unattended
  trigger and allowed workspace scope. Review source-subtree selections,
  identical relative paths across homes and selected-root move handling.
  Specify the shared image/video output-prefix and subsection behavior and
  review expected differences. **Gate:**
  explicit design/implementation selection; this documentation is not
  implementation approval.
  - Progress, 2026-12-04: the video slice is decided and implemented
    alongside WFP0. The card folder and file name now decide the video
    prompt and workflow name, and the SaveVideo prefix uses the image
    subsection rule. Art naming, flat storage, manifests and workspace
    routing remain open.
- [ ] **P1 ai** WFP2 Inventory the actual source/output and consumer graph,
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
  Absorbs manual P19's workspace inventory and old-to-new collision map.
- [ ] **P1 ai** WFP3 After design approval, specify the source/path and
  identity contract and update schema/validation before code. Preserve
  existing names, reference checks and semantic stage/input rules; remove
  duplicated path inference only after dependent behavior is accounted for.
  Define stable-ID and legacy path-reference handling, namespace collisions,
  animation identity, shared output-prefix rules, subtree selection and
  source-folder move semantics before asserting automatic reference
  resolution. Test new families and aliases without per-file mapping changes.
- [ ] **P1 ai** WFP4 Implement and fixture-test source-derived placement and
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
- [ ] **P1 ai** WFP5 Implement the approved coordinated preview/apply/check
  and enabled automatic trigger selected at WFP1, with restart catch-up, visible
  failures, incomplete-write handling, dependency catch-up, locking and
  safe recovery. No additional per-file setup for ordinary valid supported
  assemblies after the scope is enabled. Remove verified obsolete placement
  branches, entries and files without deleting unrelated live settings; close
  the removal ledger and update supported launcher help and runbooks. Test
  visible progress, partial failure, timing and read-only preview behavior.
  Absorbs manual P9 (tutorials, template references, help and downstream
  input roles; confirm old alternate Prime-B work is obsolete without
  silently replacing input picks) and finals 6.3b/6.5: propose folding
  `tidy`, `finals sort` and `finals reclassify` into one `tidy`, `list`
  into `status`, `--class` into `--stage scene|studio`, and removing
  forwarders that are no longer typed. Command removals need user approval.
- [ ] **P1 either** WFP6 Review the one-time prompt-storage migration and
  exact workspace reconciliation, bootstrap adoption evidence, collisions,
  source references, backup receipts and rollback. Inventory Angel Primes
  first, then each additional affected workspace. Preview the 80 Angel Primes
  `NeutralBase` orphans and stale repo copies separately; retain both
  Angelica exceptions. Absorbs manual P19's per-workspace conflicts,
  WFR1's Sovereign Females publication residual, WFA1's legacy generated
  Prime prompt compatibility transition, and finals I3: the two old
  installed-only Drakness `X_Pose` MiniMax videos (retired recoverably with
  user approval; see progress below) and Sovereign Dawn sample workflows with
  missing inputs. **Gate:** explicit scope and apply approval; no
  unreviewed orphan deletion or workspace writes.
  - Progress, 2026-12-04: the approved old MiniMax video cleanup retired 985
    workflows from the four active workspaces with workspace-local backups.
    Verified runs: Drakn Sisters `20261204-165008-706849` (325), Drakness
    `20261204-165114-134491` (37), Angel Primes `20261204-165122-691189`
    (550), Sovereign Females `20261204-165317-739376` (73). A post-cleanup
    preview found no remaining managed video orphans in the selected scope.
    The install-only `Female_MiniMax_Video_Prime_Custom_Example.json` was
    deliberately preserved; top-level, `zz_` and Angelica `Alpha_2_Bare`
    files were not selected. Video status is zero stale/zero missing in all
    four workspaces. Other install-only workflows remain outside this cleanup:
    40 in Drakn Sisters, 92 in Angel Primes, and five in Sovereign Females
    (four `NeutralBase` Qwen workflows plus the preserved custom video
    example); Drakness retains four legacy `NeutralBase` Qwen workflows.
    These are reported by status as keep/pull-as-curated or old hand-made
    legacy items. This does not complete the other WFP6 migration items or
    user visual acceptance; no renders were run.
- [ ] **P1 either** WFP7 After separately authorized migration/publication,
  verify actual physical paths, graph inputs, image prefixes, backups and
  idempotent rerun in each selected workspace. The user then inspects and
  tests the organized workspaces. Record actual acceptance and unresolved
  exceptions; tests or previews alone are not human acceptance.
- [ ] **P2 either** WFP8 On-demand rendering on the shared rules. Begin with
  a user review of the rendering naming and folder contract: workflows and
  outputs follow this plan's naming structure under a separate top-level
  rendering folder, instead of photo IDs embedded in names. Then rebuild
  Gallery-selected render jobs on the shared prefix rule and deployment
  manifest, so there is one naming system and one ownership record. Existing
  pilot outputs, receipts and legacy `reference/<person>/...` and
  `person-first-v2` paths stay readable and are never renamed. **Gate:**
  WFP7 and the user's phase 8 contract decision. Consolidated requirements
  from reference rendering (recorded so nothing depends on the archive):
  - R44: route by verified category/person from request context, never by
    parsing display names; define loose Various placement and a stable
    label for unassigned sources; freeze context and source lineage in the
    receipt; handle same-name identities, slug collisions, path length,
    repeated runs and versioned policy.
  - R2/R4: request, resolved and receipt schemas with validator tests;
    offline preview/prepare/check through one thin launcher; job-owned
    workflow clones and explicit input staging, registered in the shared
    manifest so cleanup, pull, reset and deploy cannot touch them.
  - R5: API binding with endpoint/model/node preflight, explicit
    submit/status/collect and durable uncertain-submission recovery.
  - R7/R10/R33: recipe catalogue with unsupported entries listed with a
    reason; pose-choosing Edit recipe; male/animal profiles only after
    suitable sources.
  - R16 with manual P11/P12: branchable stage-to-stage inputs (original or
    generated) without creative warnings or blocks, and deterministic
    promoted-output folders that keep Gallery lineage clear.
  - R9/R1c: agreed storage, backup and retention limits before broader
    batches (no automatic pruning or remote exposure); correct the workspace
    input-directory spelling in a stopped maintenance window.
- [ ] **P2 you** WFI1 Choose and set hero input photos from the Gallery
  selections once workspaces are organized: Angel Primes inputs, replacement
  of male placeholder photos, an original for each top-tier card (angels,
  sisters, bound heroes, dragons), resolving `inputs-changed` workflows and
  recording settled Primes. Use the supported `inputs` commands and the
  [original photos runbook](../art/original-photos.md); settle identity JSON
  before re-running Prime/Bare. Replaces finals I1, I2, 5b and the
  per-card photo steps. **Gate:** WFP7 and the library stream's selections.
- [ ] **P3 either** WFC1 Tune the Edit series, standard and Custom, after
  the source-driven work. Background and Cleanup should keep as much of the
  original person as possible (including expression, which some outputs
  currently lose), changing only the selected character attributes such as
  hair, eyes, bust and body. Review the Edit-series template
  inconsistencies. Add a shared face custom policy to the
  `edit-custom-<family>-<target>` suite with a reusable base, similar to
  the current face-preserve piece, that keeps the incoming face, expression
  and hairstyle more reliably. Decide which base piece it extends
  (`preserve-face-expression-makeup.json` is selected, the user edited
  `preserve-face-makeup.json` as a trial patch) and whether hairstyle
  belongs in `hair_policy`. Align the existing hero `*-custom` assemblies
  through `scaffold_edit.py`, and decide how Background, Deluxe and Pose,
  which select no face policy, render it. Review which other targets belong
  in the shared suite. Source: Dec 4 Edit-series tuning chat. **Gate:** the
  user's tuning session and base-piece decision; not Queue focus.
- [ ] **P3 either** WFC2 Later backlog: a schema-aware editor for art and
  animation JSON (`extends`, custom policies, assemblies) so other
  contributors can edit data without hand-checking the schema. **Gate:** the
  source-driven pipeline is settled; not Queue focus.

**Dependencies:** WFP0 -> WFP1 -> WFP2 -> WFP3 -> WFP4 -> WFP5 -> WFP6 -> WFP7
-> WFP8 and WFI1.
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

## Transfer ledger (2026-12-03)

User decisions from the Dec 3 consolidation Q&A (verbatim answers below).
"Closed" means closed by the user's decision, not implemented. Source plans
keep a one-line record per task pointing here; only this plan holds open
boxes for transferred work.

| Source | IDs | Disposition |
| --- | --- | --- |
| Manual prompts | P4, P5, P7, P8, P17, P21 | Done: `0_Edit` stage, pilot superseded by delivered slices, prompt standard, `1b_Experiments` retired, Female set relocated, ordering standard |
| Manual prompts | P1, P2, P3, P13, P14, P15, P16 | Closed: the manual draft migration is complete; drafts are no longer the target |
| Manual prompts | P6, PAR1-PAR7 | Dropped: render reviews of superseded pilots and content batches |
| Manual prompts | P22 (manual-source retirement; formerly P10) | Closed: `prompts/_edit` stays where it is; no archive task |
| Manual prompts | P9 | Merged into WFP5 |
| Manual prompts | P19 | Merged into WFP2 and WFP6 |
| Manual prompts | P20 | Dropped: per-workflow workspace selection is replaced by source-subtree selection; Sovereign Females is registered |
| Manual prompts | P11, P12 | Merged into WFP8 |
| Workflow-placement sheet | WFP0-WFP7 | Moved unchanged into this plan |
| Priority reset spine | WF1 | Done: design, audit and this plan |
| Priority reset spine | WFE2 | Closed with the manual migration |
| Priority reset spine | WFR1, WFA1 | Merged into WFP6 |
| Priority reset spine | WFM1 | Delivered move; visual review dropped with PAR; Female input availability is part of WFI1 |
| Finals and MVP | I1, I2, 5b, per-card photo selection, `inputs pull`, identity-then-Prime/Bare | Merged into WFI1 |
| Finals and MVP | I3 | Merged into WFP6 |
| Finals and MVP | 6.3b, 6.5 | Merged into WFP5 |
| Finals and MVP | contact-sheet helper, `_curated`/`_test` rearrangement, Git LFS watch, 3.8, 8.6, 7.3, 8.5 | Dropped: optional ideas or one-off render checks; size or crop problems found later are bugs |
| Finals and MVP | 8.7, `docs/mvp` recheck | Moved to the [roadmap and MVP data plan](2026-10-12-roadmap-and-mvp-data.md) |
| CLI simplification | none open | Archived; its only residual was finals 6.3b/6.5 |
| Reference rendering | R44, R2, R4, R5, R7, R9, R10, R16, R33, R1c | Merged into WFP8 |
| Reference rendering | R3, R6, R21, R27, R31, R35, R37, R40 | Dropped: reviews of October pilot runs under superseded rules |
| Reference rendering | R8, R11, R22, R23, R24, R28, R34, R36, R39 | Handed to the library stream through the [collaboration note](../collab/2026-12-03-workflow-plan-consolidation/README.md) |

Context with a live home: Edit series decisions are in the
[art-data reference](../../data/art/README.md#edit-series-decisions-dec-1);
custom policies in the
[art-data reference](../../data/art/README.md#custom-policies-across-phases);
prompt structure in [prompt-structure.md](../art/prompt-structure.md);
source mapping in [prompt-migration-omissions.md](../art/prompt-migration-omissions.md);
target pipeline behavior in the [design](../design/art-workflow-generation.md).
Still-valid Nov 5 workspace scope: Female-first and generic-first homes,
named jobs on demand (WFP8), Sovereign Males deferred until selected, and no
blind reset of manual or curated files. Dated rollout receipts and raw
sources remain in the archived plans as history.

## Raw user direction

### Dec 3 plan consolidation request - verbatim chat

```text
Does it make sense to start up a new plan for this work instead of holding it in the larger and older plan for the art?  We've really completed moving all the manual art files in - from my perspective and moved onto a better approach to managing the art structure and deployment aspects.  I feel like closing out the other plan and making a new plan would be better in the long run.  I'd want to review all the older plans related to the templates, art, workflow generation and such - audit them, _archive them where we are done or know that their tasks or direction is not in alignment with this work.  Sorry for distraction, but cleaning up the docs/plans related to this work is important.  Let me know if that makes sense or what you recommend doing.
```

Follow-up scope answer: "only things related to the workflow generation are
what we need - the other agent is working on all library related plans and
hopefully those will get the same treatment as what we're doing."

### Dec 3 consolidation Q&A - verbatim chat and form answers

```text
I agree with the decisions - but let's go through Q&A to make sure we're on same page, when asking a question make sure the context is solid and why you recommend an option so I don't have to ask a qualifying question back.
```

Workflow queue arrangement (form answer):

```text
Yes, one shared execution spine and it should be new one and not an old one.  If we pull in work that is related to this work from another, that's fine.  But the goal is to archive all old plans and only have 1 active plan for this work.  But we should ask if unfinished work is part of this plan or part of another plan.  We may need to update guidance docs as what I have found is having so many active plans that cross-the-same boundaries is causing major issue in actually closing out work.  Does that make sense or did I mis-understand the question.
```

```text
Ok - so I think part of the issue is having a single TODO list?  Is that the spine we're talking about?
```

```text
Ok - so that was supposed to be a one-time priority reset to re-align how things worked and not a long living document and what happened was things spurred off into many unclosable plans, where ideas formed new plans without closing old plans and our process has gotten messed up.  So - what I was hoping here was to focus on the creation of so many workflow, template, etc... plans and start to consolidate on the vision forward and close out plans and tasks we are no longer needing or have been done and if we need a new plan for work not part of the scope of our specific plan for the workflow structure efforts, we might consolidate old plans to reduce the number of workflow/template/generation commands.
```

Form answers to Questions 1-7, as recorded (field: value):

```text
Q1 plans: manual, cli, finals, reference, spine-wf
Q2 close: P1, P2, P3, P13, P14, P15, P16, WFE2
Q3 approve: true; changes: (blank)
Q4 par: drop-all; p10: close-leave-folder
Q5 a_inputs: merge-one; rest: true; changes: (blank)
Q6 direction: We'll keep the on-demand rendering as part of phase 8.  There's also some changes I want to align on names of workflows, output, etc... it should align to how we're forming up the naming structure in this work, but would have a separate top-level folder for it's "rendering" instead of image id's in names.  But we can flesh those things out in at the beginning of phase 8 .
Q6 group_a: Yes, via a collab note - but we may need a new plan for that so the collab note isn't the plan.  Or if it's short enough in a collab note that's fine.
Q6 group_c: true
Q7 focus: WFP0-WFP1; guidance: true; timing: pull-then-apply
```

### Dec 4 Edit-series tuning - verbatim chat

Coverage: WFC1 and WFC2 above.

```text
I do think the face-policy is one I definitely would want to put in place and I'd want a re-usable base one that is similar to preserve that is currently used - which I did edit because the hairstyle wasn't always coming through as well.  But that can be for another day - unless you feel like that's a quick addition before we get to the source-driven workflow portion?  You can help me decide on what makes the most sense.  Both are important to me equally.
```

```text
Yeah - that face policy was one thing I was going to circle back on in the edits as some are not keeping the expression for edit-background and edit-cleanup, so I just updated the other one to include more information as a "patch" to see if it actually worked - knowing I probably messed up other places.  Thanks for catching that as I probably would have forgotten to figure out how to fix it up in those edits.  Basically with edit-background and cleanup - we're trying to keep as much of the original person in place, except where we apply specific character attributes, like hair, eyes, bust, body, etc... and I know there are some inconsistencies in the templates for the edit-series in terms of what they do -- and that's what I was going to spend time on after we get all this other work done.  Fine tuning edit series for the standard workflows in edit as well as the custom versions.  Does that make sense?
```

```text
One thing this is showing me is that at some point the work to edit the .json files might require an editor that handles most of these things for someone to ensure the underlying schema is correct for any type of .json art editing.  That's down the road after we get this going as I always have your support - but if someone else joins - managing the .json data is quite an effort.
```

### Dec 2 deployed workflow structure - verbatim feedback and chat

Coverage: WFP0-WFP7 above. Copied from the archived manual prompts plan;
this plan is now the primary copy.

#### Source: `feedback/deployed_workflow_structure.md`

```text
# Deployed Workflow Structure

We need to audit the deployed workflow structure to ensure it aligns with our intended design and operational requirements.  We spent time to fix up the location of the .json files in the data/art for the sets, but the mapping for a few things being deployed aren't in alignment with the work we did to deploy and some older/residual files are in place. This audit will help us identify discrepancies, remove outdated files, and ensure that the deployed structure accurately reflects our intended organization and workflow.

## Audit Steps

1. **Review Deployed Files**: Examine the current deployed files and their locations to identify any discrepancies with the intended structure.
2. **Compare with Intended Structure**: Cross-check the deployed structure against the intended organization and workflow to spot misalignments.
3. **Identify Outdated Files**: Look for older or residual files that are no longer relevant and should be removed.
4. **Update Mappings**: Correct any mappings that are not in alignment with the deployed structure.
5. **Document Changes**: Keep a record of the changes made during the audit for future reference and accountability.
6. **Verify Deployment**: After making adjustments, verify that the deployed structure now accurately reflects the intended organization and workflow.

## Specific Issues

- 2_Bare/base is still deployed to 2_Bare/bare-base
- I manually deleted 2_Bare/neutral-base for Angelica - but it exists in Azaline and others alongside 2_Bare/neutral
- 2_Bare/neutral has some files for FireRed in 3G, 3R, and Crouch subdirectories
- 3_Footwear has some files directly there and other files in 3_Footwear/barefoot and 3_Footwear/heels and based on the .json files all should be in either barefoot or heels
- 4_Outfits has several issues that do not align to the data/art ... I'll let you sort them out.
- There could be more examples, but these are the ones I was checking in 1_Alpha and it's indicative of the types of discrepancies we might encounter in other phases as well.

## Notes

- You can start by auditing the Angel Primes workspace for where the workflow .json files are in contrast to the original intended structure and re-organization we did in the data/art for the angel primes set.  Pay close attention to any discrepancies and make note of any outdated or misaligned files that need to be addressed.

I understand that the data/art structure doesn't directly imply where the final generated workflow will land, but that's something we need to figure out if we can simplify and reduce mapping and ensure a more streamlined deployment process.  That would mean, that by default we align to the structure of a new .json file and it's intended directory structure and only have some sort of mapping as an exception.  It seems like it's more the rule to map things than an exception.

Basically the audit should review both the output that was delivered along with the actual code and how it determines the structure for where the workflow lands.

I want that audit, analysis done - no changes, just the audit and you can recommend simplifications or adaptations.  Just don't change anything.  Maybe we put more structure into where the generated workflow files land and reduce the need for extensive mapping.  Today they land in a flat directory structure during generation, but preserving the original structure of the data/art might reduce any mapping required and simplify the process.

- Focus on understanding the current mapping logic and how it affects the final deployment structure.
- Identify areas where the mapping can be simplified or eliminated by preserving the original directory structure.
- Pay attention to any inconsistencies between the intended structure and the deployed structure, and document them thoroughly.
- Consider the impact of any proposed changes on the overall workflow and deployment process, ensuring that simplifications do not introduce new issues.

Essentially, then if I drop in a new .json file into the data/art for any _set, it will automatically follow the intended directory structure and reduce the need for additional mapping, assuming the deployment process respects the original structure.  The names of the files can change during the process, but the structure would remain in tact and not require additional steps.

That's one approach - another is a more dynamic approach that would still support a flatter generated structure, but then rely on the data/art structure for the placement during deployment or a pre-generated manifest for the deployment from generation which indicates more dynamically where things should go.

Maybe there is a third that simpler and still is much more dynamic in terms of the structure.

## Orphans

Given we have also moved things around, sometimes there are orphans that are existing in the workspace and we also would need to start to clean-up those files as part of the process.  Sometimes, I might have one dropped there by hand, so we'd need to carefully distinguish between intentional and unintentional orphans and handle them accordingly.  

I don't have a specific approach in mind, but as part of the audit we'll need to address that and then think about orphan clean-up while not disrupting intentional files that might co-exist in the same workflow directory.  I don't know what this truly means at this point - but knowing just how many orphans there are will help me with an approach.  I don't want it to be overcomplicated process.
```

#### Subsequent user clarifications

```text
The two angelica Alpha_2_Bare are fine - but the neutral base are true orphans for clean-up.  Also note - we're only looking at the Angel workspace - this problem exists in other workspaces.  ... now, in terms of the solution, do any of them offer an ability to simplify steps in the process and potentially eliminate translation or mappings and allow some code or steps to be removed?  Or do the all still require the same steps in the flow?  I want that included as a way to look at potential benefits of code maintenance based on the solution as well as consequence for long term adjustment or re-adjustment of the source .json files - but in my ideal world ... adding a new .json file into data/art (if valid) should produce a prompt, workflow and be able for automatic deployment and not require additional work or steps to run.  It seems like this is a complication in todays generation pipeline.

Could we use the source folder for the data/art as the authority, but still support a dynamic new file that automatcally flows all the way through without anything else done - ultimately, the simplicity of not keeping things flat for generated files is fine as long as it's all automatic and dynamically handled when new files are dopped into place and doesn't require an in-direction that isn't based on the source location.

What I was asking is if we can keep the flat structures for prompts and workflows. The reasion is that since they are stored in git and shfiting them around just because I am changing the source .json in a data/set to help the final destination would likely cause deletes and re-adds in git (which I think is why things ended up the way they are in the first place) and we'd lose history on generated files since we would add new and delete old instead of keeping them flat.  But the problem was the choice of what was used for the deployment location.  In the early, early days - those were aligned by hand, in terms of the logic - but with growth of the data/set, we need to evolve and adapt.

Please update the document and include that as my preference from the audit.  Then we need a docs/plan and potentially updating docs/design or any other documentation that aligns with how the internals of the generation process work.  The priority is on a) dynamic support for data/art for new files, moved files, renamed files and the placement in the workspace aligns to those principles.  b) maintaining the flattened generated files for simplicity of structural changes that might happen, although renames will be an issue - but I can deal with any loss of history if automatic detection is not possible.  c) simplifying anything in the process as we do the work, if we find steps to reduce or consolidate or obsolete.  Once you have the documentation ready, I can review and we can think about next steps to get this done so the workspaces can get organized properly for me to actually test things.

How confident are you in the plans and have you done enough discovery of the code to know what you need to do to stay aligned to the approach?  I would want some level of automatic replacement for files we know we're processing - but in the case of finding something like the 2 examples I do want to keep, we would report that.  I hope that makes sense in trying to handle when I do move or renamed files and not leaving behind so many orphans.  If that's complicated and I must refrain from saving or dropping files into the location where we deploy files - I could accept that and focus on using my zz_ locations - it's just much less convenient.  So I guess it depends on whether or not we are tracking what we are deploying each time in manifests to detect for those types of moves and even understanding when a new data/art .json file is added that didn't exist before.  A master mainfest of what is currently deployed vs. tracing historical could prove useful.

Please work on the next steps to flesh out the design to a point where we are very confident in starting the coding process.  I'll return tomorrow and we can then decide on any open questions or agree to move forward.

What I'd like to see is that with a workspace we just assign higher level sets of workflows to publish - like the one for Drakness should just worry about the higher level folder that is deployed and it takes all the workflows in that area of the _set instead of listing out all the workflows in that workspace.  Would that also be a simplification we could do as part of this work?  Basically it just allows me to have a unique workspace for a single character if I choose, but I don't need ability to specific different workflows for that character in that workspace.  That was an over-engieering body of work.

That's exactly what I want to get into the design - simplification of all the pieces that organically grew and make it difficult to just drop in a new .json files into a _set and have it automatically deploy to which ever workspaces that hero is tied to.

Yes, that's exactly what I want - whatever the structure of the source .json files is - that's how things are deployed and we never need this workspace and workflow specific logic and it can be removed entirely and clean-up the files that are storing it as part of the work.  I'm also thinking the plan and design need to break into phases for implementation and we'd also want to ensure that proper logging, console output and even some performance metrics and timings are in place around any key areas that may take time.

I see the data/animation needs the same approach and that means we need to re-organize the data/animation _sets appropriately as part of the work.  Don't make an exception to the rule - force me to organize the source animation .json files the same way we do with the data/art it should be 100% consistent in how they are processed and deployed.  Same with the saveimage prefix and everything - same rules for data/art and data/animation.  So we'll need a phase 0 to stop and organize the video's into the proper structure of the .json files in data/animation ... that's what I want 100% consistency between the two.
```
