# Workflow-generation plan consolidation audit

**Date:** 2026-12-03. **Status:** applied 2026-12-03 after the user's Q&A
approval. The successor is
[the source-driven art pipeline plan](../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md);
its [transfer ledger](../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#transfer-ledger-2026-12-03)
is the authoritative disposition record. The tables below are the original
proposal, kept for comparison.

## Outcome

The user approved consolidating all five sources: the manual plan with its
placement sheet, CLI simplification, finals and MVP, reference rendering and
the spine's workflow tasks. All were archived; the successor is the only
active workflow plan, with Queue focus WFP0, WFP1. Final decisions that
differ from the proposal below:

| Item | Proposed | Decided |
| --- | --- | --- |
| Scheduling | Successor owns the workflow stream | Approved; one active plan per stream added to the [planning agreement](../plans/README.md#stream-rules-dec-3-consolidation) |
| Reference rendering, finals and MVP | Stay holding | Archived as superseded; every open task given a disposition |
| P6 | User decision | Dropped |
| P10 | Successor `you` task | Closed; `prompts/_edit` stays where it is |
| P11, P12 | Move to R16 | Moved to WFP8 (on-demand rendering, phase 8) |
| PAR1-PAR7 | Successor backlog | Dropped; later render problems are filed as bugs |
| WFE2, WFM1 | PAR backlog | WFE2 closed; WFM1 Female input availability moved to WFI1 |
| Finals input tasks (I1, I2, 5b, photo choice) | Not listed | Merged into WFI1 (choose and set hero input photos) |
| Finals 8.7 and `docs/mvp` recheck | Not listed | Moved to the [roadmap plan](../plans/2026-10-12-roadmap-and-mvp-data.md) (R16, R15) |
| Other finals tasks | Not listed | Dropped: contact-sheet helper, `_curated`/`_test` rearrangement, Git LFS watch, 3.8, 7.3, 8.5, 8.6 |
| Reference rendering group B | Not listed | WFP8: R44, R1c, R2, R4, R5, R7, R9, R10, R16, R33 |
| Reference rendering group A (Gallery and library) | Not listed | Handed to Harbor in a [collaboration note](../collab/_archive/completed/2026-12-03-workflow-plan-consolidation/README.md) |
| Reference rendering group C | Not listed | Dropped: R3, R6, R21, R27, R31, R35, R37, R40 |

The user's answers are preserved verbatim in the successor plan's raw
direction section.

**Scope:** plans and execution-spine tasks related to prompt, template,
workflow generation, animation and workspace deployment. Library, likeness,
Gallery, intake, storage and art-tools extraction plans are out of scope;
another agent owns them. Only workflow-related tasks inside shared plans are
listed below.

## Why consolidate

The user considers the manual-prompt migration complete and the current
direction is source-driven generation and deployment. The
[manual prompts plan](../plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md)
has grown to 4,317 lines with 27 open boxes mixing delivered migration work,
user render checks, superseded workspace scoping and the new direction.
Its new-direction tasks live in a nested
[workflow-placement sheet](../plans/_archive/superseded-prompts/2026-12-02-workflow-placement.md) that the
queue generator never reads, while the old plan's tasks all appear.

### Observed drift

| Finding | Evidence | Effect |
| --- | --- | --- |
| Manual plan reads as `active` without Queue focus | Status line starts `active selected WF1/WFE2/WFA1 slices`; `tools/art/todo_report.py` takes the first word and lists every open box when focus is absent | All 27 old boxes are in `docs/todo.md` although the planning index lists the plan as `holding` |
| WFP0-WFP7 are invisible to the queue | `todo_report.py` reads only top-level `docs/plans/2*.md` | The current direction has no queue presence |
| Delivered tasks still open | `data/art/_sets/sovereign-females/female` exists and `angel-primes/alpha/female` is gone (P17); no `1b_Experiments` folder remains (P8, via WFO2); Sovereign Females is a registered home (P20, via WFR1) | Stale queue entries |
| Spine companion tasks partly superseded | WF1's exit (current-versus-target map, ordered slices, decisions) is met by the [design](../design/art-workflow-generation.md) and successor plan; P20's per-workspace "scoped workflow selection" conflicts with the agreed source-subtree model | Competing direction |

## Recommended structure

1. Create one successor plan for the workflow companion stream, holding
   WFP0-WFP7 plus the transferred residuals listed below. The detailed
   target stays in the [design](../design/art-workflow-generation.md).
2. Close the manual prompts plan (`done`, with an explicit Result that names
   every dropped and transferred item) and archive it.
3. Merge the nested workflow-placement sheet into the successor and archive it.
4. Archive the proposed CLI simplification plan after its two finals tasks
   transfer to the successor's simplification phase.
5. Leave reference rendering and finals-and-MVP in holding; transfer only
   the listed tasks. Leave art-tools structure and tooling debt untouched.

Apply all of this in one batch so no task has two owners or none.

## Plan dispositions

| Plan | Open | Proposed disposition |
| --- | --- | --- |
| [Manual prompts to art library](../plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md) | 27 | Close as `done` by user decision; transfer residuals; archive to `_archive/completed/` |
| [Workflow placement sheet](../plans/_archive/superseded-prompts/2026-12-02-workflow-placement.md) | 8 | Merge WFP0-WFP7 into successor unchanged; archive as superseded |
| [Priority reset spine](../plans/2026-11-05-priority-reset.md) | 5 workflow | Replace WF1, WFR1, WFE2, WFA1, WFM1 boxes with transfer records; drop them from spine Queue focus; Harbor's tasks untouched |
| [Reference rendering](../plans/_archive/superseded-prompts/2026-10-25-reference-rendering.md) | 27 | Stay holding; receive P11/P12 into R16; R44 stays as the on-request path builder the successor must coordinate with |
| [Finals and MVP](../plans/_archive/superseded-prompts/2026-10-09-finals-and-mvp.md) | 18 | Stay holding; transfer I3, 6.3b and 6.5 |
| [CLI simplification](../plans/_archive/superseded-prompts/2026-10-09-cli-simplification.md) | 0 | Archive as `dropped (superseded; not completed)`; its only purpose was 6.3b/6.5 |
| [Art tools structure](../plans/2026-10-20-art-tools-structure.md) | 10 | Out of scope (likeness/library code) |
| [Tooling debt](../plans/2026-10-12-tooling-debt.md) | 11 | Out of scope; D6 (atomic `workspaces.json` writes) and D24 (`comfy_workflows.py` size) are noted as inputs to successor phase 4/5, not transferred |

## Task ledger

Legend: **Done** = delivered and verified as noted. **Close** = closed by
the user's Dec 3 decision that the manual migration is complete; not
completed as originally specified. **Move** = transfer to the named owner
with the same ID. **Merge** = folded into the named task. **Drop** =
superseded by the agreed direction.

### Manual prompts plan

| ID | Summary | Proposed | Reason / destination |
| --- | --- | --- | --- |
| P1 | Snapshot manual files and hashes | Close | Migration declared complete; the 24-file inventory remains historical evidence |
| P2 | Resolve QP1-QP4 token map | Close | Decisions were taken in delivered WFC/WFE/WFA slices |
| P3 | Rationalize anatomy vocabulary | Close | Same; future vocabulary work starts from current data, not manual drafts |
| P4 | Define `0_Edit` stage/schema/layout | Done | 33 `0_Edit` folders exist; contract in [data/art README](../../data/art/README.md) |
| P5 | `0_Edit` plus Prime/Bare pilot | Done | Superseded by delivered WFC1, WFB1, WFE2 and WFA1 slices |
| P6 | Render/review the pilot | **User decision** | Recommend drop in favor of PAR1 sample review after WFP7 |
| P7 | Prompt standard and audit checklist | Done | [prompt-structure.md](../art/prompt-structure.md) and [prompt-pattern.md](../art/prompt-pattern.md) are the standard |
| P8 | Retire `1b_Experiments` | Done | WFO2 moved all 44 assemblies into `2_Bare`; no `1b_Experiments` folders remain |
| P9 | Refresh tutorials and references | Merge | WFP5 runbook/help updates and phase 0 documentation |
| P10 | Archive `prompts/_edit` manual sources (44 files) | **User decision** | Recommend move to successor as a `you` task; never automatic |
| P11 | Branchable stage-input contracts | Move | Reference rendering R16, which already owns the stage chain |
| P12 | Promoted-output directory structure | Move | Reference rendering R16 (Gallery lineage; coordinate with Harbor) |
| P13 | Inventory remaining `0_Edit` variants | Close | Covered by delivered Edit series work and the Dec 1 consistency review |
| P14 | Source-to-output fidelity ledger | Close | Manual source set no longer the target |
| P15 | Reconcile labels with schemas/tokens | Close | Same |
| P16 | Source-faithful template families | Close | Same |
| P17 | Move generic Female set | Done | Lives at `data/art/_sets/sovereign-females/female` |
| P19 | Workspace inventory and collision map | Merge | WFP2 (inventory) and WFP6 (per-workspace migration) |
| P20 | Sovereign Females scoped workflow selection | Drop | Home registered (WFR1); per-workflow selection replaced by source-subtree selection |
| P21 | Section-order comparison | Done | Ordering standard in [prompt-structure.md](../art/prompt-structure.md) |
| PAR1, PAR4, PAR6 | Render sample families | Move | Successor art-acceptance backlog, gated on WFP7 organized workspaces |
| PAR2, PAR3, PAR5, PAR7 | Follow-on tuning | Move | Successor art-acceptance backlog, gated on their PAR predecessors |

### Spine workflow companion tasks

| ID | Proposed | Reason / destination |
| --- | --- | --- |
| WF1 | Done | Exit met by the design, audit and successor plan |
| WFR1 | Move | Routing delivered; publication residual merges into WFP6/WFP7 |
| WFE2 | Close | User declares source migration complete; visual review joins PAR backlog |
| WFA1 | Move | Legacy generated Prime compatibility transition merges into WFP6 prompt migration; remaining source mapping closes with the migration |
| WFM1 | Move | Rollout delivered; Female input availability and render review join PAR backlog |

### Other plans

| Source | ID | Proposed | Destination |
| --- | --- | --- | --- |
| Finals and MVP | I3 | Move | Successor WFP6 orphan/installed-only review (Drakness `X_Pose` MiniMax videos) |
| Finals and MVP | 6.3b, 6.5 | Move | Successor phase 5 command simplification |
| Reference rendering | R44 | Stay | Coordination dependency for on-request outputs; not a placement rule |

## Context that must keep a live home

The planning agreement forbids current work depending on an archived plan.
These sections are linked from current documents as rule owners and need a
canonical home, or a link change to historical evidence, before archival:

| Plan section | Linked from | Proposed action |
| --- | --- | --- |
| Dec 1 Edit series consistency (Q&A decisions, Deluxe direction) | `data/art/README.md` | Move decisions into the data/art README Edit series section |
| Nov 24 source comparison and integrated workflow work | `docs/art/prompt-migration-omissions.md`, `STATUS.md` | Omissions doc owns the mapping; retarget links to the archive as history |
| Nov 25 custom art policy proposal | `STATUS.md` | Contract already in data/art README `#custom-policies-across-phases`; retarget |
| Nov 25 phase organization reset, generic namespace simplification | `STATUS.md`, `workflows/README.md` | Delivered evidence; retarget as history |
| Nov 5 16:35 bounded workspace decisions | library-layout, reference-rendering | Move still-valid scope decisions (tier inputs, named requests via R44) into the successor; the per-workflow selection rows are superseded |
| Dec 2 source-driven plan and verbatim feedback | design doc, workflow-placement sheet | Successor becomes the primary verbatim owner; already copied in the draft |
| Plan described as "active" | `comfyui-art-pipeline.md`, `output-qa-checklist.md`, `prime-flows.md`, `prompt-pattern.md`, `prompt-structure.md`, `prompt-migration-context.md`, `tutorial-art.md`, `_templates/README.md` | Retarget to the successor or the canonical rule |

Historical evidence (rollout receipts, 24-file inventory, verbatim user
sources) stays in the archived plan. The
[Beacon continuation handoff](../handoffs/_archive/superseded/2026-11-23-beacon-workflow-continuation/README.md)
should point to the successor.

## Decisions for the user

Resolved on 2026-12-03; see [Outcome](#outcome). Original questions:

1. **Scheduling.** The planning agreement allows one active spine. Options:
   (a) the successor becomes the active owner of the workflow companion
   stream with its own Queue focus, and the spine keeps only a pointer;
   (b) the successor stays `holding` and the spine keeps WFP task boxes.
   Recommendation: (a), since the workflow companion is already an
   independent Beacon lane and the spine is shared with Harbor.
2. **Closing unfinished migration tasks.** Confirm P1-P3, P13-P16 and WFE2
   close by decision rather than delivery.
3. **P6.** Drop in favor of PAR sample review, or keep.
4. **P10.** Keep a task to archive `prompts/_edit` later, or close it now.
5. **PAR backlog.** Keep PAR1-PAR7 as successor backlog, or drop.
6. **Shared-plan edits.** The spine and reference-rendering plans are also
   edited by Harbor; agree on a moment to apply so the other machine has
   pushed first.

## Apply checklist (applied 2026-12-03)

1. Pull and reconcile concurrent edits from the other machine.
2. Move the context listed above into canonical homes; retarget links.
3. Replace source boxes with transfer records; add the Result and the
   supersession banner; `git mv` the closed plans into `_archive/`.
4. Activate the successor per decision 1; update the planning index,
   STATUS and Beacon handoff links.
5. Run `cmd /c bin\todo.cmd`, confirm the queue shows only the selected
   focus, and run the documentation link and lint checks.
