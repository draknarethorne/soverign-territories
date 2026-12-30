# Plans of action

One active plan per independent stream, ordered phases or milestones, and
domain references/backlog.
Where to look: **what needs you, by priority, is [../todo.md](../todo.md)** (generated from the plans); what is decided is [../STATUS.md](../STATUS.md); how each day went is [../recap/](../recap).

## The pattern

1. Start with the active plan for your stream, not the newest dated paragraph
   or every domain's old checklist. The two streams have separate owners: the library
   stream's [execution spine](2026-11-05-priority-reset.md#execution-spine)
   (on hold after the fresh-rebase closeout) and the workflow stream's
   [Phase 1a and Phase 2 plan](2026-12-22-art-base-sets-phase-1a.md).
2. Work one milestone or phase to an explicit finish line. Each active plan
   declares its own **Queue focus**; later tasks are not current work.
3. Keep technical rules and detailed contracts in their established homes.
   Active plans own selected executable tasks, ordering and closeout; domain
   plans retain deferred tasks and preserved sources, not competing queues.
4. Transfer a task before activating it: same stable ID where possible,
   source/destination ledger, source checkbox replaced by a transfer record,
   complete contract/evidence link retained. Merges name every source ID.
   Never tick transferred work as implemented.
5. Advance by verified closeout: inputs/run IDs, test/runtime/human evidence,
   unresolved exceptions and live owners, then next entry gate and Queue
   focus. Reuse shared run evidence; do not re-run a pipeline per owner.

### Stream rules (Dec 3 consolidation)

- **One active plan per stream.** A stream is an independent body of work
  with its own machine/agent lead and Queue focus. Do not open a second
  active plan inside a stream; close or merge first.
- **A task lives in exactly one plan.** Other plans hold plain-text transfer
  records, never a second open box.
- **A reset is a one-time event.** A priority reset re-aligns plans and
  then closes; it does not become a long-lived home for new work.
- **New ideas join their stream's plan** as tasks or later phases, not as a
  new plan. A genuinely new stream needs an explicit user decision.
- **Review holding plans at each phase close.** Close, merge or drop tasks
  whose direction has changed, and archive a plan once nothing remains.
- **Park non-essential items in an open-topics plan.** When work in a
  delivery plan uncovers an item that no exit criterion depends on, record
  it in the stream's holding `YYYY-MM-DD-<stream>-open-topics.md` instead of
  widening the delivery plan. Open topics never feed the queue. Closing the
  delivery plan includes a final pass that closes, carries forward or
  archives each open topic and related older plan. Examples:
  [art open topics](2026-12-10-art-open-topics.md),
  [likeness open topics](2026-12-11-likeness-open-topics.md).
## Now, next and holding

| Window | Single authoritative execution home | Boundary |
| --- | --- | --- |
| Library checkpoint | [Fresh rebase accepted](_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout) | Harbor's library queue is paused; preserve the Dec 19 baseline, run15, run13 and frozen Source. |
| Later library work | [Execution spine](2026-11-05-priority-reset.md#execution-spine) and [likeness open topics](2026-12-11-likeness-open-topics.md) | Daily intake belongs to a later branch. GUI, performance, first official library and independent acceptance/recovery gates are not activated by this closeout. |
| Workflow stream | [Phase 1a and Phase 2 plan](2026-12-22-art-base-sets-phase-1a.md) (active since Dec 30), Queue focus BS1e, BS1d; [V2 prompts prototype](2026-12-22-art-workflow-v2-prompts-prototype.md) (V3, PV1-PV6) and Harbor's [ST ComfyUI tools](2026-12-30-st-comfyui-tools.md) (SC1-SC14; SC13, the field-free prefix node, is active on Harbor since Dec 30, then SC11, SC1, SC3, SC4, SC2, SC7/SC8 in the user's order) are holding | Beacon leads. The [art base sets plan](_archive/completed/2026-12-10-art-base-sets.md) closed Phase 1 and was archived with Harbor's [candidate templates plan](_archive/completed/2026-12-22-art-candidate-templates.md) at the [Dec 30 branch close](#retired-in-the-dec-30-branch-close). Earlier history: the [source-driven art pipeline plan](_archive/completed/2026-12-03-source-driven-art-pipeline.md) handed over on Dec 10 and keeps the Dec 3 transfer ledger. Spelling/new-PC track stays with the spine. |
| Holding | Remaining open domain tasks in the [inventory](#plans) | Deferred, not completed; select/transfer only needed tasks at a milestone gate |

The spine owns the library stream, now on hold. The art base sets Phase 1a and Phase 2
plan owns the independent workflow stream. Deferred plans use `holding` and
explicit resume gates; a contract may be consulted without reactivating its
backlog. The completed likeness delivery plan stays linked as evidence.
Ideas that no milestone exit needs live in the undated
[ideas folder](ideas/README.md), which the generated queue does not list.
The historical CLI proposal, tidy/classification plan,
superseded likeness execution records, the Dec 16 likeness and holding-plan
batches and the completed source-driven art pipeline plan were archived; their remaining
decisions and obligations keep their explicit owners. Do not add another
active plan simply because a task touches another system.
An independent project priority needs an explicit scheduling decision.

For the current likeness work, the
[likeness future state](../design/likeness-processing-future-state.md) is the
target; the [current state](../design/likeness-processing.md) records what
runs today. The [likeness delivery plan](_archive/completed/2026-12-02-likeness-delivery.md#milestones)
preserves the original L1-L5 sequence and closed the approved fresh-rebase
scope; it was archived Dec 21, and its current sources and retired concepts
moved to the [current state](../design/likeness-processing.md#current-sources-and-retired-concepts).
Remaining likeness work, including daily intake (IU19) and LT10-LT12, is
held in the [likeness open topics](2026-12-11-likeness-open-topics.md). The Dec 2 new-tool approach was withdrawn on Dec 4. The processing
contract owns selected rules. None of these creates a second queue or
retires untransferred work.

The [likeness numbered phase sheets](_archive/superseded-library/likeness_process/README.md)
were archived on Dec 16 with the reassessment they supported. They are
historical records; the delivery plan and the current-state design replace
them.

`bin\todo.cmd` remains the supported generator. Its existing active/focus
mechanism now enforces this narrow queue without a runtime/tooling change:
current spine tasks appear; later spine/domain tasks remain linked backlog.
The generator's legacy fallback (all open tasks if focus is absent) remains
supported, but **active milestone plans must declare focus**. Update it
when tasks close; invalid IDs must fail rather than silently hide work.

## Parallel analysis and small improvements

The spine names any companion lane and stop condition. While an authorized
job runs, its runtime/library freeze still applies; lightweight planning is
not permission for competing heavy I/O, a new intake or deployment.
Afterward, select bounded independent analysis or one tested improvement
without expanding it into another milestone.

Nov 5 18:54: after PR5's
[efficiency assessment](../audits/2026-11-05-copilot-efficiency/README.md),
the user authorizes independent collaboration improvements. Spine PR6
delivers three repository-local on-demand skills plus tested narrow
customization quality checks; this companion stops at verified publication. See the
[adoption record](../audits/2026-11-05-copilot-efficiency/proposal.md#adopted-nov-5-under-pr6).
D23 retains remaining proposals; D4's checker is still open. No model/tool
settings, human approvals or Production boundaries change.

## Scheduling history - not current authority

<details>
<summary>Dated Nov 1-5 scheduling and earlier ownership (preserved context)</summary>

The following paragraphs and tables are historical. The execution spine
and transfer records above override their active-plan counts, queues,
monitoring restrictions and source-owner scheduling. Preserve evidence and
raw sources; do not execute an older command merely because it appears here.

**Nov 5 16:35 safe-work result:** the
[current-milestone reconciliation](2026-11-05-priority-reset.md#nov-5-1635-current-milestone-task-reconciliation)
distinguishes delivered code from installed/scenario/human acceptance.
LY4 produces shared final-run evidence; other owners consume it without
duplicate intake/replay. Storage's independent FULL recovery scope remains
separate from disposable LEAN. Under delegated planning authority, select
`C:\Sovereign-Territories\sovereign-territories` as this machine's later
target; SP1's choices are settled, migration remains holding. The
[workspace scope](_archive/completed/2026-10-22-manual-prompts-to-art-library.md#nov-5-1635-bounded-workspace-decisions-before-implementation)
is female-first/generic-first, named jobs on demand, with Males/experimental
drafts deferred and no blind reset of manual/curated files. Runtime,
configuration, installed files and library roots are untouched.

**Nov 5 15:59 core clarification:** the
[pipeline-wide repeated-work package](_archive/superseded-library/2026-10-28-intake-performance.md#nov-5-1559-pipeline-wide-repeated-work-core-and-execution-design)
extends core assessment to inventory, staging, derivatives, details,
reports and checks. T30 coordinates findings; existing phase owners keep
implementation. Remove duplicated work before adding bounded workers;
threads/processes and ownership units follow measured bottlenecks. Extra
parallel acceleration retains the earlier measured gate. The active run
remains untouched.

**Nov 5 14:59 broader review:** the
[22-plan remaining-work map](2026-11-05-priority-reset.md#remaining-work-map-nov-5-non-archive-plan-inventory)
separates cast acceptance/selections, manual fidelity, generic workspaces and
representative end-to-end art from later automation/library/game/tooling work.
All current plan status/focus/open-task headings are inventoried; this is
not yet item-level closure/transfer verification. Production comparison
follows cast review/selections, but the user decides Production cutover
does **not** block supported prompt/art work using verified sandbox inputs.
No runtime, source, workspace or Production mutation follows from the map.

**Spelling clarification from this Q&A:** correct meaningful naming in the
checked-out project, including useful older prose/links; retaining old
spelling only because a document is archived is not the selected direction.
Git history can retain it. The [spelling plan](2026-11-02-sovereign-spelling-rename.md#nov-5-clarification-correct-the-visible-project-not-git-history)
owns raw/bound evidence migration and unusable-document review; these require
specific dependency/provenance handling, not blind replacements or deletion.
The later 16:35 delegated choice settles the local target; no rename occurs
during the run.

**Nov 5 priority Q&A:** the [priority reset](2026-11-05-priority-reset.md)
owns the agreed sequence and bounded consolidation. LEAN acceptance targets
correctness and demonstrated major bottlenecks, not every optimization.
Sister/Angel Galleries and their Review queues must be resolved before
selection review; Production promotion remains undecided until afterward.
Spelling correction waits for settled processing/evidence, then precedes
the new-machine clone. Manual fidelity, generic Females and roster workflow
coverage lead back to representative end-to-end animation/video acceptance.
The user monitors the running terminal; do not monitor or interrupt it until
asked. This is planning work, not permission to change frozen runtime inputs.

**Nov 5 14:25 current lane:** the verified `postrun-lean-preview3`
continuation is authorized through sandbox installation and final checks,
then Gallery/Overview/Review verification. The existing visible task is left
alone; completion is not yet claimed. Planning-only work records approved
[performance T20-T28](_archive/superseded-library/2026-10-28-intake-performance.md#nov-5-approved-downstream-parallelism-and-bounded-speed-work)
and reconciles the five active feedback notes in the
[filing ledger](#nov-5-active-feedback-reconciliation). No runtime change,
new intake, Production mutation or live path rename follows from this pass.
Earlier no-install/matching-only scheduling below is historical.

**Nov 5 14:41 scope decision:** the
[pre-new-PC bundle](_archive/superseded-library/2026-10-28-intake-performance.md#nov-5-1441-bounded-pre-new-pc-benchmark-bundle)
is baseline T29, inventory T20, derivatives T21, details T22 and gallery L18.
Thumbnail/hash/staging/check extras must earn inclusion through the agreed
measured gate; new-machine worker tuning remains later. Basic machine setup
need not wait for all optimization work. Runtime stays frozen during the
active installation, and corrected-name cloning retains the spelling gate.

**Current scheduling (Nov 3 12:46 source-rehearsal authorization):**
the user requests another clean reset from current Production, not the output
of `fresh-20261102`. Implement and test the selected naming, core-protection,
final-membership audit and recap feedback prerequisites first; then preview
the verified full reset and run a separate source-based rehearsal. Preserve
unique sandbox photos and review metadata through the reset contract, but do
not use last run's generated identities as matching seeds. This explicitly
supersedes the no-new-intake scheduling paragraph below once the recovery and
feedback prerequisites pass. Production writes, broader calibration,
automatic convergence, spelling migration and Sovereign Females remain gated.

**Nov 4 measured checkpoint:** the fresh LEAN run is installed and its
installed-run check passes; the final gallery check is blocked by six held
name collisions and was stopped before completing its full scan.
The user's re-added Various photos expose exact-content aliases routed under
different IDs. [Layout LY14c](_archive/superseded-library/2026-11-02-library-layout.md) owns that correctness
fix before any further full intake. Performance T17/T18 and LY14 now contain
ranked proposals with cons, not authorization for detection skips, backup
waivers or a broad storage refactor. Preserve this installed diagnostic
baseline for review while deciding the next bounded implementation.
**22:02 supersession:** the user authorizes early aliasing LY14c,
operation-local derivative/detail verification LY14e and explicit disposable
sandbox recovery LY14d, then a completely fresh Production-based reset/run
`fresh-20261104-lean2`. Pre-intake derivatives/baseline backup are skipped only
in that sandbox/LEAN profile; rollback retires after verified publication.
FULL/Production protection, movement reports and core-only cast policy stay.
The [pinned recap](../recap/2026-11-04-1130-recap.md) owns updated commands.
N15/LY4 acceptance and human quality gates remain open.
**Nov 5 result:** the new disposable run is installed and its installed,
recap, reports-only and browser checks pass. Full gallery checking completes
but fails on 143 framing diagnostics, with zero held name collisions or
pending maintenance. LY4/N15 stay open; investigate those existing quality
holds without another reset/intake. The pinned recap owns final timings,
storage and exact check-only commands.
**Nov 5 09:08 review request (09:36 approvals below supersede proposals):** naming N16 owns tracing/tightening family
links; cast C12 owns revisiting direct cast Gallery admission and C13 owns
all/scoped workflow-selection reset and replacement. Read-only evidence is
recorded in those existing plans. Proposed numerical defaults are not
approved policy changes; no new intake, install or shared-workspace mutation.

**Nov 5 09:36 selected next-rebase prerequisites:** implement naming N16's
approved direct/secondary thresholds, cast C12's Sisters admission and C13's
workflow reset/manual exception; engine E18/E19 owns residual final-audit
coverage and the labelled Briar/Sammara case, gallery L23 the moved-source
warning and count explanations. Contracts/schema, focused tests and
saved-evidence previews precede layout LY4's next fresh sandbox run.
This is one milestone, not a broad calibration/Production rollout.
Raw feedback lives verbatim at the end of naming's plan; the pinned recap
owns timing estimates and resume details. Existing crop-status acceptance
must distinguish intentional exclusions from missing/edited derivatives.

**Nov 5 09:44 pause/reuse clarification:** implement/test the refinement
alignment, but start no re-run while user review continues. Engine E18 now
has the additional bounded audit-aligned membership pass and final residual
installation guard; saved-case acceptance and the rest of the approved
post-run bundle remain open. A later preview can reuse verified prepared
inputs/cache and the exact pre-run catalogue rather than repeating intake.
This is not permission to replan the installed disposable receipt or use its
generated identities as new seeds. The pinned recap owns the reuse evidence,
supported-command limitations and skip/recompute matrix. No new primary
milestone or broad plan reorganization.

**Nov 5 10:32 implementation authorization:** finish the approved post-run
bundle and the bounded [layout LY15](_archive/superseded-library/2026-11-02-library-layout.md#nov-5-1032-finish-post-run-fixes-make-disposable-lean-genuinely-reset-only)
saved-input continuation. Disposable sandbox LEAN creates no baseline
backup or transaction rollback, and does not repeat reset/intake when
reusing verified original evidence. FULL/Production safeguards stay intact.
The installed baseline stays available for review; do not start a matching
replay, install or new intake without later authorization. Priority-feedback
discussion is accounted for in LY15, not permission for a broad reorder,
workspace/prompt mutation or Production promotion.

**Earlier scheduling (Nov 3 review):**
the fresh `fresh-20261102` sandbox is installed and its ordinary post-install
check passed; human placement/quality review remains open (LY11/C7).
The additional people-gallery check found filename/report-state alignment
gaps (LY12), not a reason to restart intake. Complete that bounded prerequisite
and naming continuity/collision work (LY13/N14), then test approved rebase
core acquisition (C11/engine E13) and compare routes under LY10 using verified
prepared-source reuse where possible. Core threshold decisions are already
approved; a new apply still needs exact release/outcome preview and recovery.
The [recap feedback](_archive/superseded-library/2026-10-22-gallery-review-layout.md#nov-3-fresh-rebase-recap-feedback)
selects L21-L23 presentation/diagnostic improvements using saved evidence,
not a broad GUI rebuild. Engine E14/E15 owns final-membership audit and later
bounded recomparison; naming and engine plans retain their broader holding
gates. No competing full intake, Production mutation, spelling migration or
Sovereign Females rollout while this baseline is being reviewed.

**Current scheduling (Nov 2 pause):** preserve the installed FULL sandbox
baseline and its passed automated viewer/recovery checks. The user has now
authorized a separate optimized replay and actual sandbox/production backup
cleanup. The fresh four-thread replay passed exact preparation for all 3,072
inputs, all 2,793 matching routes, installation, installed browser checks and
ordinary recovery. Restored browsers and exact populated history now pass.
The image-only replay's 181/273 name-history failure was fixed through original
metadata inputs in a fresh isolated replay. Actual corrected 273-summary,
cast/name and recovered browser audits now pass. Final independent checking
was paused for ComfyUI memory at the user's request; resume check-only from
the [Nov 2 handoff](../recap/2026-11-02-0830-recap.md), not intake/install.
Storage S27/S30 owns the current finish line; S29/S31 retirement is verified.
Human C7/I60 remains a
separate quality decision. Exact baseline evidence is pinned in the
[recap index](../recap/README.md); older no-replay statements below are historical.

**Oct 31 parallel implementation:** while that human review continues, bounded
L18 verification reuse and an opt-in S24 backup packing/restore benchmark are
implemented and tested. This is the user's authorized speed/storage lane,
not a change to the frozen images, thresholds or backup defaults. See
[L18 results and source coverage](_archive/superseded-library/2026-10-22-gallery-review-layout.md#oct-31-l18-implementation)
and the [backup exercise](../art/original-photos.md#bounded-backup-format-benchmark-explicit-experiment).
The subsequent [duplicate-first storage increment](_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#oct-31-lean-producer-proof)
adds opt-in LEAN reports and fresh installed-native reuse S26. Two mixed
24-photo FULL/LEAN end-to-end trials, exact backup restore and independent
COMPACT/COLLAGE histories are verified; see the
[current storage proof](_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#oct-31-installed-lean-and-history-mode-proof).
S26 and composite-tooling T13 are delivered. S25 mode/default/dependency
acceptance and S24 amplification/PRUNE remain before another full rebase.
No frozen report or applied receipt was migrated.

### Prior now, next and holding

This supersedes Oct 29's choice to keep all independent plans active.
The Oct 30 scheduling recorded **5 active, 14 holding and 1 proposed plans**;
the Nov 2 layout/spelling additions and Nov 3 selection above extend that
dated window. All unfinished scopes
stay in their original files: no `_holding` directory or broad link migration.
Holding is a scheduling state, never completion, cancellation or acceptance.
The [plan table](#plans) and each held plan's **Resume gate** give its owner
and reactivation condition.

| Window | Work | Exit / boundary |
| --- | --- | --- |
| Nov 3 source-based rehearsal and bounded prerequisites | [Layout LY10-LY13](_archive/superseded-library/2026-11-02-library-layout.md), [recap L21-L23](_archive/superseded-library/2026-10-22-gallery-review-layout.md#nov-3-fresh-rebase-recap-feedback); N14/E13/E14 narrow handoffs | Test naming/recovery, core protection and final-rival diagnostics first, then full reset from current Production and separate rehearsal. Do not seed from prior generated identities. Broader holding work remains deferred |
| Now, human review of installed baseline | Cast C7, intake I60 | C6/I59/T16/S15 automated gates passed, including real history rows/detail links and rollback bytes. Human placement/quality acceptance remains open. No new full intake |
| Current end-to-end gate, paused for ComfyUI | Storage S27 final independent check/publication; S30 technical audit passed | Corrected exact image roles/routes, 273 summaries, cast/name audit and actual recovered browsers/history pass. Resume only independent `--check` after memory is available; no duplicate intake/install. S28/S29/S31 verified; Oct 19 retirement saves 611.11 MB net logical backup bytes. Newest production, damaged Oct 14 survivors and last sandbox FULL stay protected. Family preview is read-only, not accepted renaming |
| Parallel speed lane, before another expensive viewer refresh | [Gallery L18](_archive/superseded-library/2026-10-22-gallery-review-layout.md), with T15/T17 evidence | First retained-proof reuse slice and full-scale equivalent Review are verified; next bound repeated whole-history audits across pages. Preserve invalidation/hash/path guards. No broader gallery redesign or intake rerun |
| Next bounded quality round | Performance T17, intake I68/I69/I70 | Recipe-aware statistics, all 13 named cases, coordinated early crop/masks and calibrated denoise/tone selection. Use frozen comparisons before approving another full run; do not change the staged baseline |
| After those results | Intake I71-I76, performance T18/T19; reactivate upkeep/actions/naming/engine slices as needed | UX/terminology/Artist scope, processing profiles; incremental batch/calibration and action UAT are separate gates, not silently approved |
| Documentation return checkpoint | [Tooling D13/D4](2026-10-12-tooling-debt.md#steps); D22 agent refresh delivered | After installed-baseline review, explicitly select a bounded remaining documentation slice, then scope day-close automation from findings. Do not preempt storage-before-next-run or reopen a broad reorganization |
| Holding, downstream | Manual prompt P14-P17 and reference rendering R44; finals/Artist/profile/game tracks; broad refactors/model experiments | Resume only when their per-plan gate is met and the slice is selected. Preserve current inputs, rendered evidence, manual drafts and frozen receipts |

Only a **demonstrated blocker** may interrupt now. For example L19 Intake
navigation or a derivative defect can reactivate the relevant held slice if
installed UAT fails. This does not reactivate its whole redesign or authorize
Production, family renames, pending swaps or broad cleanup.

**Ownership, not dates, drives execution.** C6 owns one installation;
T16 consumes its timing/recovery evidence, S15 consumes its backup/rollback
evidence, and I59 consumes its actual viewer/face/history evidence. These are
four acceptance views of the **same run**, not four instructions to rerun it.
Likewise I68/I69 owns the old T11 mask comparison; T17 owns statistics,
S24 owns backup scope/format/retention, S25 owns retained evidence modes,
S26 owns installed-native references/conditional originals, and
intake I71-I73 owns preparation-report UX. Gallery L18/L20 and upkeep U6
reuse those contracts rather than inventing parallel policies.

The user's Oct 30 follow-up authorizes sensible merges/splits, not an immediate
new umbrella plan. Keep existing independent contracts for this blocked
milestone: wholesale date/path changes would add review cost without resolving
it. When a real duplicate is found, select one primary owner, explicitly map
every transferred task/context/source, and archive the superseded plan only
after the [reconciliation gates](#how-a-plan-moves). A split must leave a
specific live owner and links for every unfinished part. A newer date alone
is never a reason to restart work or lose earlier evidence.

An active plan may declare `**Queue focus:** C6, C7` using its **open task
IDs**. `bin\todo.cmd` lists only those tasks as the execution queue, plus a
linked count of everything deferred in active/holding plans. Without that
field, all open tasks in an active plan are listed. Unknown, closed or duplicate
focus IDs fail generation, rather than silently dropping work. When a focused
task finishes, update the focus in the same change; select the next slice
deliberately. Within the same plan/priority/owner, focus-list order is retained
(e.g. S15 before S24/S25). Priorities within later scopes remain unchanged and do not
bypass prerequisites.

### Prior parallel analysis and small improvements

### Nov 1 whole-plan completion review

Reviewed all 19 non-archived execution/proposal plans against the completion
and preservation rules below: five active, 13 holding and one proposed.
**No entire plan qualifies for archival today.** Delivered slices and saved
manual drafts are not acceptance of each plan's remaining scope. No open
task was dropped or moved just to empty a plan.

| Disposition | Remaining work / why not archived |
| --- | --- |
| Active: storage | S27/S30 finish the current replay/audit; even after those close, S24/S25 broader retention/dependency/production acceptance, S16 production runbook and configuration work remain |
| Active: gallery | L18 remaining history/preflight I/O; L19 navigation, L20 dependency-aware retention and broader layout acceptance remain |
| Active: intake | I60 quality/placement audit, I68-I70 bounded named-case/mask/enhancement tuning and remaining production/incremental integration |
| Active: performance | T17 finer executed timings/overlay detail, T18 profiles, T14 retention acceptance and T15 progress remain |
| Active: cast | C7 human review, C8/C9 family/production acceptance, broader C1-C3/C5 seed/curation/scenario contracts remain |
| Holding: game/finals, classification and Artist acceptance | Their selected-source/finals, classification/conditional face pass, game-data and Artist acceptance gates remain in their existing plans |
| Holding: tooling and structure | D13/D4 bounded documentation/day-close work and remaining debt/refactors are not delivered by updating this index |
| Holding: engine, actions, face evaluation and upkeep | Calibration/convergence/production, real action UAT, labelled face evaluation and end-to-end integration remain |
| Holding: naming, manual prompts and rendering | N7/N9/N12/N13 acceptance/corrections, source-faithful prompt migration, R44 routing and generated-result round trips remain |
| Proposed: CLI simplification | Remaining folds/forwarders are unapproved; zero open checkbox lines is not a completion decision |

The [plan table](#plans) remains the file-by-file inventory and resume gates;
the [Nov 1 recap](../recap/2026-11-01-1705-recap.md) separates next human
actions from coding priorities. Do not reactivate every held plan or
reorganize the whole directory as a side effect of this review.

The sequence above is the **mutation/acceptance order**, not a requirement
that all thinking be serial. Keep one primary milestone, with bounded
independent analysis and one small quality improvement alongside it:

| Lane | Current candidates | Required output / stop |
| --- | --- | --- |
| Main delivery | Human review of verified installed baseline | Record identity/quality feedback under C7/I60; no new intake or recipe change to the frozen run |
| Parallel analysis | S24/S25 backup/artifact alternatives; I68/I69 mask/erase case diagnosis; I70 denoise/tone criteria; T17 measurement design | One owner, bounded sources, evidence and a decision/recommendation handed back to the existing task. Reading existing evidence may proceed before install; mutation, benchmarks and default adoption keep their own gates |
| Small quality improvement | Clearer report labels/links/empty states, documentation navigation and focused regression coverage, scoped within I71-I73 or the owning tool | Preview and focused validation; no model/threshold/recipe, schema, root layout, dependency or storage-retention change disguised as a quick win |

Select one small independent slice per iteration, not every easy-looking item.
If it expands into new behavior or requires a major decision, record the
finding in its owner and return to the milestone. Analysis helpers must not
edit the main worker's files or read mutable half-published evidence; use
frozen/read-only inputs and avoid competing heavy B: I/O during installation.
Parallel analysis is permission to prepare decisions, not to apply them early.

The generated queue stays in one file for now: current tasks first, deferred
inventory and history collapsed, card state collapsed separately, and personal
notes visible. This avoids several generated priority files becoming competing
queues. Split into additional generated views only when a specific navigation
need remains; generate them from the same plan tasks, never duplicate them
by hand. Multiline task summaries and named plan links make current tasks
readable without opening every date-named file.

The complete fresh-v23 note is preserved with
[F01-F31 coverage](_archive/superseded-library/2026-10-23-image-intake-preparation.md#complete-source-to-plan-coverage-ledger).
Archiving a captured feedback file is independent of finishing its tasks.
Root migration/`_Intake` S17-S19 remains proposed, not installed behavior.

</details>

## Document roles

| Kind of document | Where | Rule |
| --- | --- | --- |
| Raw feedback and draft thinking | `feedback/<topic>.md` (git-ignored), or directly in chat | Brain-dumps, review notes and drafts, free-form. Preserve each file until its complete text is captured word for word in the owning plan and coverage is verified. Never bulk-clear this directory |
| Active stream plans | [Priority reset](2026-11-05-priority-reset.md#execution-spine) (library); [art base sets Phase 1a](2026-12-22-art-base-sets-phase-1a.md) (workflow) | Current ordered milestone or phase tasks, transfers, gates and closeouts; one active plan per stream, each with its own Queue focus |
| Domain reference/backlog | `docs/plans/YYYY-MM-DD-<slug>.md` (this folder, tracked) | Contracts, detailed evidence/source coverage and deferred tasks; select/transfer work before execution, preserve raw words at the end |
| A finished plan | `docs/plans/_archive/` | `Status: done` or `dropped`, with a `Result` section; it stays as history and is ignored when reading |
| Current state | [../STATUS.md](../STATUS.md) | Decisions and open questions only. It does not list the plans: this README does |
| Your queue | [../todo.md](../todo.md) | Generated by `bin\todo.cmd` from active-plan Queue focus (or all open boxes when absent), sorted by priority and owner, with linked deferred/holding counts, card state and your notes. Never ticked by hand |
| The day | `docs/recap/YYYY-MM-DD-HHMM-recap.md` | A reflection written at the end of a working day (see [../recap/README.md](../recap/README.md)) |

## How a plan moves

### Milestone closeout and handoff

Use one concise closeout in the execution spine:

| Field | Required content |
| --- | --- |
| Scope | Milestone and task IDs, input/config/code/run/profile identifiers; what was intentionally not attempted |
| Proof | Links to actual tests, final exit results, diagnostics, viewer checks and human decisions; distinguish unrun/pending evidence |
| Exceptions | Each unresolved/deferred item, risk, owning ID and resume gate; a transfer is not acceptance |
| Decision | Exit met, explicitly accepted scoped exception, or blocked. Never call a milestone done from a percentage or generic green test |
| Handoff | Next milestone entry conditions, selected task transfers and updated Queue focus; companion track state |

Store phase times/receipts once in their durable evidence home and reference
them here. Update the spine's current section rather than prepend another
competing schedule to every domain/index/status document. Keep older dated
decisions as context; mark the superseding decision clearly. A documentation
reorganization cannot grant runtime/publication permissions or human acceptance.

### Capture, work and retire

1. **Capture** raw feedback in `feedback/` or directly in chat. Read it before acting; do not treat a note as agreement to major design decisions. `tmp/` is for disposable tool output, not new user feedback. Existing raw notes there receive the same preservation guarantees.
2. **Agree and incorporate.** Update the existing owning plan, or create `YYYY-MM-DD-<slug>.md` (the date is the day we agreed), with a `**Status:**` line (`proposed`, `active`, `holding`, `done`, `dropped`) and a row below. Preserve the original file text or relevant chat messages word for word at the end, with their source/date. Turn every request into a step, decision or explicitly recorded disposition; raw text alone is not a plan.
3. **Work it.** Decisions are asked one at a time and recorded in the plan's decision table; steps are checkboxes ticked as they finish; code and doc changes follow the normal order (design rule, schema, validator or tooling, implementation, tests).
4. **Close.** Set `**Status:** done` (or `dropped`), add a short `Result` section, `git mv` the file into `_archive/` (fix the relative links), and update the row below. A done plan has no open boxes: each is finished, dropped, or moved to a live plan.
5. **Supersede.** Follow the preservation and reconciliation gates below.
   A newer date or shorter plan alone does not supersede an older plan.

After incorporation, re-read the raw source and verify both verbatim preservation
and actionable coverage. Only then may that specific feedback file be removed.
When the user requests archival, move that exact note into `feedback/_archive/`
instead of deleting it; do not overwrite an existing archived copy.
Choose its topic folder and update the local index and tracked coverage ledger
in the same change, following the [physical filing model](../guidelines/ARCHIVE-GUIDE.md#physical-layout-and-ongoing-filing).
The same physical-folder plus index rule applies to documentation archives.
The current intake directory is root `feedback/`, not `docs/feedback/`.
Re-read it immediately before removal so edits made during the work are not lost.
If a note spans plans, keep one complete verbatim copy in the primary plan and
link the other owning plans to it. Unresolved or not-yet-incorporated feedback
stays in place; an empty feedback directory is not a completion requirement.
Never clear `feedback/` as temporary-file cleanup.

## Keeping plans current without losing context

Plans evolve as design decisions change and work pauses or resumes. Review
the affected owners when that happens, not only at day-close. Reconcile one
plan at a time; a repository-wide inventory is not a full content audit.

**At each pivot:** before adding another continuation, identify the affected
current owner, say which old decision changed, and either update that owner
or draft a named successor. If the pivot strands work, record its destination
immediately. Keep the index and dated questions current; don't wait for a
large retrospective cleanup. Day-close checks should flag status/index drift,
unowned transfers and competing active ownership, never auto-retire plans.

1. **Inventory before changing.** Record the plan's status, independent scope,
   decisions and rationale, constraints, examples/known failures, evidence,
   dependencies, open questions, user wording, and every unfinished task.
   Do not reduce context preservation to copying unchecked boxes.
2. **Classify every part.** Keep it active, retain it as independent/deferred
   work, move it to an identified successor/reference, or explicitly supersede
   it with a dated decision and reason. A replacement decision must say which
   older rule it replaces and why. Never infer completion from age or a newer
   implementation summary.
3. **Draft without changing authority.** A proposed successor is labelled
   `proposed` and identifies the still-active source owner. It is excluded
   from the generated execution queue. Do not run competing checklists.
4. **Verify the transfer before activation.** Use a source-to-destination
   ledger covering tasks and context. Re-read the source and verify complete
   raw-text preservation, rationale, examples, decision precedence, links and
   dependencies. Put enduring rules in canonical documentation, execution
   work in focused plans, and dated evidence in a clearly labelled reference.
   Current work must not require reading an ignored archive to recover a rule.
5. **Activate coherently.** Update source dispositions, successor status,
   index rows, references, current status and generated queue together.
   Mark a checkbox as transferred/superseded with its destination and reason,
   not as implemented. Validate that no unfinished scope vanished or has two
   active owners. Preserve the source wording separately from its disposition.
6. **Archive only after the gate passes.** Add the banner below immediately
   after the title, a terminal status and a `Result`. Move with `git mv`;
   fix relative links. Every formerly open item must have an explicit
   completed, dropped-by-decision or transferred disposition. The banner
   explains incomplete-looking checklists without pretending they were done.
7. **When uncertain, leave it.** Keep the source in place, record the
   uncertainty and next review step, and ask one focused question when needed.
   Waiting for user tests does not justify a competing active queue: keep
   its executable gate in the spine and domain residuals holding. Record
   the blocker, not manufactured work or false completion. Revisit a
   paused task's assumptions before selecting/transferring it.

Use `done` only for delivered/accepted scope. For a plan retired because a
replacement makes it obsolete, use `dropped (superseded; not completed)`.
Both terminal states are excluded from the active queue; the index explains
the distinction. No new queue/parser status is needed.

Required supersession banner:

```text
Superseded: YYYY-MM-DD HH:MM:SS +/-HH:MM (local timezone/offset).
Reason: what changed and why this is no longer an execution plan.
Successors: links to the active plan(s) and enduring rules/evidence.
Unfinished work: source task IDs -> destination IDs, including deferred items.
Context: where decisions, rationale, examples, dependencies and raw words live.
Completion: archival is not implementation or acceptance of the remaining work.
```

Keep the ledger proportionate: use a table in the owning plan or a requested
audit, not a new management document for every small edit. Split genuinely
unrelated work; do not fragment tightly coupled tasks merely to meet a length
target. Source notes are never deleted as a side effect of reconciliation.

## The queue: priority and owner on every open box

Every open executable or deferred step is a checkbox starting with a tag,
`- [ ] **P1 you** T3 ...`. The active spine must declare Queue focus.
`bin\todo.cmd` reads active/focused tasks and writes one queue; holding
domain boxes remain backlog. Source transfer records are plain text with
destination links, never duplicate open or falsely completed checkboxes.

| Tag | Meaning |
| --- | --- |
| `P1` | blocks other work, or is cheap and valuable |
| `P2` | normal |
| `P3` | later, or an idea |
| `you` | needs your hands or your decision (picking photos, ComfyUI runs, approvals, art choices) |
| `ai` | the assistant can do it, when you say go |
| `either` | whoever gets to it; a decision with a recommendation |

An untagged box counts as `P2 either`. A note that is not a task is a plain bullet, not a box.

## The day's hygiene

Before we commit and push at the end of a working day, we do these, so nothing is forgotten:

1. **Feedback is accounted for.** Re-read `feedback/*.md`, relevant chat feedback and any legacy raw notes in `tmp/`. Incorporate them into owning plans with raw words preserved and coverage checked before removing any specific source. Notes awaiting decisions stay safely in place; never empty either directory just to satisfy hygiene.
2. **Plans are current.** One active spine has a current milestone/focus; domain statuses and transfer records agree; no ID has two executable owners. Finished/superseded plans archive only after complete dispositions, not a percentage-complete guess.
3. **`bin\todo.cmd`** is run, so `docs/todo.md` shows the real queue.
4. **STATUS.md** has the decisions of the day and no list of plans.
5. **A recap** is written in `docs/recap/`.
6. Validators, tests and markdownlint pass (`pre-commit`).

## What a plan contains

- A `**Status:**` line and the date; active execution requires Queue focus.
- A milestone's entry, ordered work, exit, exclusions, evidence/exception
  closeout and successor gate, or a domain's holding reason/resume gate.
- The threads or goals, in the user's words where they matter.
- A vocabulary table if the plan introduces names.
- Decisions (ID, question, recommendation, answer) and phased steps as tagged `- [ ]` checkboxes.
- A `Result` section when closed.
- The raw brain-dump, word for word, at the end of a plan that came from one.

## Rules

- Big design decisions need the user's approval before any file is edited for them (for example the MVP element set).
- A plan states what is open; `STATUS.md` states what is decided. Do not copy one into the other.
- Keep lines under 1,000 characters (markdownlint), one home per fact.

## Oct 22 feedback intake process

**Status:** adopted. The intake location and preservation rules above replace
the older requirement to empty `tmp/`. Existing feedback documents are not
implicitly implemented, approved or safe to delete because this process changed.

### Original process feedback (verbatim)

Source: `feedback/revise_docs_planning_process.md`, Oct 22, 2026.

```text
When you get some time - I want to revise our docs/plans overall process to use the feedback/ directory for my raw .md files instead of tmp/ directory.  I've written up a couple feedback documents while you have been working and want to have those feed into our docs/plans either as updates to existing plans or a new plan and then we can remove them once the docs/plan is written.  You can revise any instructions, memory or readme.md that indicate how we work together to accept raw feedback either in a feedback/ .md file or just direct feedback in this chat that needs to be captured in the plans.  In general this is working really well using tmp/ - but I just wanted to ensure an accidental clearing of tmp/ doesn't happen and removing .md files from feedback/ only happens when we ensure the information is into a plan.
```

## Current library work order (Oct 23)

The dated work order and filing records below are historical. The
[current spine](2026-11-05-priority-reset.md#execution-spine) and
[likeness open topics](2026-12-11-likeness-open-topics.md) govern current
execution; filing does not complete their surviving work.

### Oct 27 feedback disposition and intake restart

Archiving a raw note means its complete wording and actionable coverage have
been incorporated, not that every resulting task is implemented. Do not
archive active plans because their source feedback was filed.

| Raw feedback basename | Owning work / answer | Disposition |
| --- | --- | --- |
| `auto_protection_thoughts.md` | Engine E13; draft gates/overrides implemented, calibration and real acceptance open | Individually verified and archived |
| `family_naming_question.md` | Family N7/N9; draft metadata/display exist, acceptance and transitions open | Answer recorded; individually verified and archived |
| `feedback_on_acceptance_testing.md` | Layout L1-L20 and its source coverage; actions A1-A9, engine/protection and naming dependencies remain live | Individually verified and archived; not all accepted |
| `image_analysis_question.md` | Face-analysis M1-M4; learned face embeddings have no explicit hair/lipstick weight, controlled evaluation still open | Individually verified and archived; empirical evaluation open |
| `image_intake_feedback.md` | Intake I30-I37, all 26 named examples plus controls; latest recipe remains unaccepted | Individually verified and archived; implementation underway |
| `fresh-v23-20261029_feedback.md` | Intake F01-F31/I68-I76; performance T17-T19; storage S24/S25/S17-S19 | Complete current snapshot and all 13 named cases mapped; individually verified and archived; implementation/acceptance open |
| `revise_docs_planning_process.md` | This README's adopted feedback/preservation process | Answered/implemented; individually verified and archived |
| `update_recap_10_22.md` | Actions A4/A6 scenario explanations/UAT; current combined recap and queue track state | Individually verified and archived; scenarios not silently run |
| `person_names_folders.md` | Family N11 resolved: explicit correction replaces erroneous original name; N12 implements after intake, before family acceptance | Answer recorded; individually verified and archived |
| `categories_and_code.md` | Storage S17-S19; S4/S5 path authority | Exact current source captured; category/schema/global configuration and unchanged-policy tests remain open |
| `chasing_my_tail.md` | Tooling D17; this index's now/next/holding and same-run ownership | Exact current source captured; explicit deferrals adopted, storage not assumed solved |
| `cleanup_backups_reports.md` | Storage S10-S16; S24 growth/retention | Complete source preserved; active inputs protected, ST-v9 disposition remains dependency-gated |
| `edit_and_prime_templates.md` | Manual migration P14-P16; P7/P9 documentation | Exact source captured; manual nuance/token/camera/light fidelity and workflow regression review remain open |
| `gallery_directory_structure.md` | Storage S1/S4/S5/S17-S19; layout L19 | Exact source captured; current-state inventory, future categories and reversible sandbox-first migration remain open |
| `generated_images_to_gallery.md` | Rendering R8/R16/R21/R23/R24/R44 | Exact source captured; selected generated pullback, compatible chaining and real GUI round-trip acceptance remain open |
| `gui_and _thumbnails.md` | Storage S10/S11/S24/S25; upkeep U6 and layout L20 | Exact source captured; per-page thumbnail costs, reference-safe retention/trash/purge contract remain open |
| `overlay_reference.md` | Intake I77 and existing reference-bank implementation | Complete source preserved; eligible input/config inventory remains open, people photos stay out of Git |
| `pipeline_code_complexity.md` | Structure E4, consuming intake/cast/engine/naming evidence | Exact source captured; bounded maintainability audit and full named/unnamed/rebase acceptance remain open |
| `recap_10_27.md` | Storage S21/S23; tooling D4/D16 | Complete source preserved; manual recap lifecycle handled, day-close automation and human checks not inferred |
| `trigginer_cli_from_gui.md` | Actions A7; rendering R23/R8/R24 | Exact source captured; paired jobs versus trusted GUI bridge, preview/apply/progress/recovery design remains open |
| `various_people_names.md` | Naming N12/N13; intake I75, cast C10 and actions A2/A6 | Exact source captured; explicit asserted-name/mixed-face/history/filename acceptance matrix, no blind force-merge |

**Oct 30 filing batch:** the 13 current source snapshots above were reviewed
against their owners and verified complete before individual archival into
the local feedback archive. At 14:05, all 24 archived notes (this batch plus
11 earlier notes) were physically grouped into seven topic folders with a
local README; the date-only batch folder was removed. Original bytes and source
hashes are retained; missing exact copies were appended at their primary
plans' ends, rather than rewriting earlier dated feedback. Open or holding
implementation is not a reason to keep an already captured raw note active.
Future edits/new notes remain in `feedback/` until independently reconciled.
No implementation checkbox was closed merely because its source was filed.

The [current scheduling table](#now-next-and-holding) replaces the old
phase-order summary. It does not merge independent owners or mark their
unfinished work complete. Existing authorized 20-30 source-bound Prime samples
remain downstream of verified rebase, R44 routing and source-faithful prompts;
there is no parallel rendering queue during the Explorer blocker. N11 is an
answered naming decision; N12 remains implementation after intake tuning.

The Oct 22 run remains dated evidence, not validation of the new preparation
recipe or cast-release policy. The Oct 25 prepared runner now checks/migrates
one-to-one decisions and preserves recovery; it does not make the real acceptance
run implicit. Review intake first, then the saved matching preview and backup
before a deliberately approved sandbox installation. The Oct 25 overnight request
authorizes the documented sandbox run and small Sovereign Females pilot, not
production processing or broad workflow retargeting. Older uncropped-original recovery is
deferred; exact current inputs and all user decisions remain protected.

### Nov 5 active feedback reconciliation

Each of the five sources was read in full, compared to its primary plan's
preserved text, and checked for item-level coverage before individual filing.
Re-read the bytes immediately before each non-overwriting move, and verify
the destination bytes and SHA-256 afterward. Spelling and named Various
preserved prose normalize line-end whitespace only, not words; their
archived originals keep all original bytes. The local archive README records
the topic counts.

| Source basename / local archive topic | Primary preserved source and request coverage | Disposition / still open |
| --- | --- | --- |
| `priority_plans_review.md` / planning-and-recaps | [Priority reset](2026-11-05-priority-reset.md#nov-5-feedback-reconciliation-and-remaining-gates), full source and Q&A; initial requests, A-G and every later bullet mapped | Individually filed; PR1/PR2 documentation reconciliation/stream decision complete in 16:45 rollout. Underlying implementation/human gates remain; no whole-plan archive or new runtime authority inferred |
| `rebase_fresh_20261102_feedback.md` / gallery-and-actions | [Gallery recap coverage](_archive/superseded-library/2026-10-22-gallery-review-layout.md#request-coverage); full source at plan end; L21-L24, N14, E14/E15, C11/C12 and I60 own all cases | Individually filed; implemented presentation is not linked-page/placement acceptance; diagnostics and optional filename workflow still gated |
| `sovereign_territories_spelling.md` / planning-and-recaps | [Spelling SP1-SP7](2026-11-02-sovereign-spelling-rename.md), complete source and coverage at plan end | Individually filed; SP1 planning choices settled by 16:35, including assistant-selected local target; evidence-specific migration conflicts and three-machine execution remain |
| `speed_and_space_optimization.md` / storage-and-configuration | [Layout LY14](_archive/superseded-library/2026-11-02-library-layout.md), full source at plan end; cap, original visibility, generate-on-protect, remove-on-unprotect/move, Various and timing all covered | Individually filed; cap is undecided; exact-output concurrency is separately approved in performance T20-T28 |
| `various_named_person.md` / identity-and-matching | [Naming N12/N13](_archive/superseded-library/2026-10-22-identity-family-naming.md#oct-30-named-and-unnamed-various-acceptance-contract), exact note preserved; 11-photo Ela Model core, duplicate filenames/bytes, asserted name and eligible existing matches covered | Individually filed; user supplies/selects later trial, no extra intake or force-merge now |

No unowned request was found; unresolved decisions remain explicit plan gates
for one-at-a-time Q&A, not guessed answers. Filing removes an incorporated
source from the inbox, not its unfinished work from the queue. PR1's broader
plan-by-plan consolidation was not completed by feedback filing alone;
the later [milestone rollout](2026-11-05-priority-reset.md#nov-5-1645-milestone-stream-rollout)
records its actual task transfers, residual dispositions and checks.

### Nov 23 universe feedback filing

Both sources were read in full and compared with their complete preserved
text at the end of the
[identity-universe plan](_archive/superseded-library/2026-11-22-identity-universe-sandbox.md), and every
request was mapped. Each was then moved without overwriting into this
machine's local `feedback/_archive/identity-and-matching/`, with matching
SHA-256 values before and after and the source removed. A Dec 2 recheck
matched the saved text after newline normalization. This machine's local
archive index starts with these two notes; the other machine holds the
earlier 30.

| Source basename / local archive topic | Primary preserved source and request coverage | Disposition / still open |
| --- | --- | --- |
| `angelica_sandbox_testing.md` / identity-and-matching | [Identity-universe plan](_archive/superseded-library/2026-11-22-identity-universe-sandbox.md), full source; universe builder, blank, hand-picked and empty modes, GUI/recap, comparisons and findings map to IU1-IU6 | Filed (SHA-256 `15aca75652344e0c4bf3f2554cb654013156089e2ab2eb0f871992ed210feabc`); IU1/IU2/IU6 delivered, IU3-IU5 open |
| `universe_testing_feedback.md` / identity-and-matching | [Nov 23 coverage table](_archive/superseded-library/2026-11-22-identity-universe-sandbox.md#nov-23-universe-testing-feedback), full source; workflow auto-replacement decision, duplicate cleanup, named-core variation, grouping-rule review, tighter selection map to IU7-IU11 | Filed (SHA-256 `08b72c61551fffaed99afee9e1e8bd840fadb37e5721a88620a2e854031210d0`); all tasks open, IU8 was first at that checkpoint |

Dec 2: this machine also retains `protected_and_groupings.md` in its local
archive. Its complete source and request-to-owner coverage are in the
[delivery plan](_archive/completed/2026-12-02-likeness-delivery.md#trusted-folder-and-grouping-source);
filing does not complete the underlying design and implementation.

## Plans

| Plan | Status | What it is |
| --- | --- | --- |
| [2026-11-05-priority-reset.md](2026-11-05-priority-reset.md) | holding | Library stream execution spine: fresh rebase accepted, successor work waits for explicit selection |
| [2026-12-22-art-base-sets-phase-1a.md](2026-12-22-art-base-sets-phase-1a.md) | active | Workflow stream plan since the Dec 30 close of base-set Phase 1: BS1e entry review, unified generator model (BS1d, BS6d), input layout (BS0c), analysis and bindings; later BS6 arrival coverage and the remaining set migrations, and Phase 2 (BS7, BS2f); refresh speed moved to SC4 |
| [2026-12-22-art-workflow-v2-prompts-prototype.md](2026-12-22-art-workflow-v2-prompts-prototype.md) | holding | Workflow V2 runtime prompt prototype and the V3 home (AT20, BS8a, BS8b, BS8d; PV1-PV6 from the candidate templates plan, injected poses first); gate (base-set Phase 1 exit and Harbor's independent check) met Dec 30; starts on a new branch when the user chooses |
| [2026-12-30-st-comfyui-tools.md](2026-12-30-st-comfyui-tools.md) | holding | Harbor-led next series for the ST sidebars and command line (SC1-SC14: one ST Queue tab, keepers, ST Chain, persistent timings, quicker regeneration (with BS4a and AT24), sizes per machine, polish, engine trial measurements, library-driven execution (was EX1), the field-free prefix node (SC13, active; [design](../design/st-filename-prefix.md)) and realigning `docs/art` (SC14))); its gate, the candidate templates branch close, was met Dec 30 and the user chooses what starts |
| [2026-12-10-art-open-topics.md](2026-12-10-art-open-topics.md) | holding | Workflow stream backlog from the source-driven closeout: template/tag rationalization, small data decisions, review of existing output and later capabilities (AT1-AT9, including the JSON editor, was WFC2), plus base-set standardisation follow-ups (AT10-AT13) |
| [2026-12-11-likeness-open-topics.md](2026-12-11-likeness-open-topics.md) | holding | Likeness backlog: next-branch daily intake (IU19), measured performance/storage (T29/T30), GUI and other deferred topics (LT1-LT12) |
| [2026-10-12-roadmap-and-mvp-data.md](2026-10-12-roadmap-and-mvp-data.md) | holding | Explicitly select the independent Darkness/Light data or game-design track after this milestone |
| [2026-10-12-tooling-debt.md](2026-10-12-tooling-debt.md) | holding | Resume selected tooling slice or demonstrated blocker; day-close automation/non-art audit remain separate |
| [2026-10-20-art-tools-structure.md](2026-10-20-art-tools-structure.md) | holding | Resume bounded extraction needed by approved implementation; preserve current engine bindings |
| [2026-11-02-sovereign-spelling-rename.md](2026-11-02-sovereign-spelling-rename.md) | holding | SP1 records earlier choices; re-inventory actual three-machine state, evidence and path/dependency previews before selecting migration; publication and external changes remain separately gated |

The Oct 22 retained plans have review/questions blocks; affected owners now
also record the Oct 23 foundation-first scheduling pivot. The
[full reconciliation audit](../audits/2026-10-22-plan-feedback-audit.md)
records scope/task/context coverage. Revisit those questions one at a time;
historical counts are not new runtime acceptance.

### Retired in the Dec 30 branch close

The final review of the `work/sandbox-rebase-acceptance` branch (user,
Dec 30) archived three workflow plans. Each carries a Result or status
record mapping its open items; transfers are not completion.

| Plan | Status | Disposition |
| --- | --- | --- |
| [Art base sets, Phase 1](_archive/completed/2026-12-10-art-base-sets.md) | done | Phase 1 exit met and accepted by the user (BS0, BS0b, BS5a, BS8c); BS8c9 to AT28; the [Phase 1a plan](2026-12-22-art-base-sets-phase-1a.md) became active |
| [Candidate templates](_archive/completed/2026-12-22-art-candidate-templates.md) | done | NT1-NT12 and BC1-BC5 closed; V3 items to PV1-PV6 in the [prototype](2026-12-22-art-workflow-v2-prompts-prototype.md), the rest to SC1-SC11 in the [ST ComfyUI tools](2026-12-30-st-comfyui-tools.md) |
| [ComfyUI execution](_archive/superseded-prompts/2026-12-07-comfyui-execution.md) | dropped | EX1 to SC12; lessons and requirements kept for it |

The same review moved Phase 1a's BS4a and the open topics' AT24 to SC4,
so regeneration speed and ergonomics have one owner.

### Retired in the Dec 16 likeness cleanup

Retired with the code during L3, per the
[retirement schedule](_archive/completed/2026-12-02-likeness-delivery.md#older-documents-and-retirement),
then the holding-plan triage the user approved the same day. Each plan carries a Dec 16 archive record mapping every open task; none is
declared delivered.

| Plan | Status | Disposition |
| --- | --- | --- |
| [Oct 22 family naming](_archive/superseded-library/2026-10-22-identity-family-naming.md) | dropped | Family naming retired; N9/N8 to spine IU22, rest dropped |
| [Oct 23 cast-seeded rebase](_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md) | dropped | Replaced by marker-based cast; C11/C3 to IU22, C10 to open-topics LT8, rest dropped |
| [Oct 22 engine acceptance](_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md) | dropped | E1/P1-P5 to IU23, E8/P6 to L4, E3/E6/E13 to LT1, rest dropped |
| [Nov 9 process reassessment](_archive/superseded-library/2026-11-09-likeness-process-reassessment.md) and [phase sheets](_archive/superseded-library/likeness_process/README.md) | dropped | OST1/OST3/OST6 to LT1, OST4/OST5/OST7 dropped |
| [Nov 22 identity Universe](_archive/superseded-library/2026-11-22-identity-universe-sandbox.md) | dropped | Universe experiments superseded by the shared engine; IU21 to ideas, rest dropped |
| [Nov 2 library layout](_archive/superseded-library/2026-11-02-library-layout.md) | dropped | LY16/LY6 to IU23, LY18 to IU22, LY17/LY14 to ideas, rest dropped |
| [Oct 28 storage and retention](_archive/superseded-library/2026-10-28-storage-operations-and-retention.md) | dropped | S1/S4/S5/S16 to IU23, retention and configuration items to ideas, S27/S32/S20 dropped |
| [Oct 23 image intake preparation](_archive/superseded-library/2026-10-23-image-intake-preparation.md) | dropped | Recipe and UX items to image-preparation ideas; I24/I54/I61/I55 dropped |
| [Oct 22 Gallery/Review layout](_archive/superseded-library/2026-10-22-gallery-review-layout.md) | dropped | Page review L5 to IU23 acceptance, UX items to ideas |
| [Oct 22 review actions](_archive/superseded-library/2026-10-22-review-actions.md) | dropped | Identity-transfer part of A1 to IU22, other actions to ideas |
| [Oct 22 library upkeep](_archive/superseded-library/2026-10-22-library-upkeep.md) | dropped | U1/U3-U7 to ideas, U2 dropped |
| [Oct 28 intake performance](_archive/superseded-library/2026-10-28-intake-performance.md) | dropped | T15/T17 to the L4 exit, speed-ups to ideas, T10 dropped |
| [Oct 12 Artists reset](_archive/superseded-library/2026-10-12-artists-reset-and-auto-crop.md) | dropped | A3/A4 to ideas |
| [Oct 22 face analysis](_archive/superseded-library/2026-10-22-face-analysis-evaluation.md) | dropped | M1-M4 to ideas; evidence base parked in LT1 |

### Retired in the Dec 10 workflow closeout

The [source-driven art pipeline plan](_archive/completed/2026-12-03-source-driven-art-pipeline.md) is archived
as completed (WFP0-WFP6 closed). Its
[December 10 closeout](_archive/completed/2026-12-03-source-driven-art-pipeline.md#december-10-closeout)
maps every open task and follow-up: WFP7, WFI1 and WFC1 to the
[art base sets plan](_archive/completed/2026-12-10-art-base-sets.md) (BS0, BS0b, BS2d), WFC2
and the follow-ups to the [art open topics](2026-12-10-art-open-topics.md)
(AT1-AT9), and WFC3 superseded by base-set catalogs. WFP8 had already moved
to EX1 in the [ComfyUI execution plan](_archive/superseded-prompts/2026-12-07-comfyui-execution.md).

### Retired in the Dec 3 workflow consolidation

The user consolidated workflow, template, generation, deployment and
rendering planning into the
[source-driven art pipeline plan](_archive/completed/2026-12-03-source-driven-art-pipeline.md).
Its [transfer ledger](_archive/completed/2026-12-03-source-driven-art-pipeline.md#transfer-ledger-2026-12-03)
maps every open task; the
[consolidation audit](../audits/2026-12-03-workflow-plan-consolidation.md)
records the decisions.

| Plan | Status | Disposition |
| --- | --- | --- |
| [Oct 22 manual prompts to art library](_archive/completed/2026-10-22-manual-prompts-to-art-library.md) | done | Migration delivered; P9/P11/P12/P19 transferred, fidelity tasks closed and PAR reviews dropped by user decision |
| [Dec 2 workflow placement sheet](_archive/superseded-prompts/2026-12-02-workflow-placement.md) | dropped | WFP0-WFP7 moved unchanged to the successor |
| [Oct 9 CLI simplification](_archive/superseded-prompts/2026-10-09-cli-simplification.md) | dropped | Remaining folds/forwarders are part of WFP5 |
| [Oct 9 finals and MVP](_archive/superseded-prompts/2026-10-09-finals-and-mvp.md) | dropped | Input photos to WFI1, I3 to WFP6, command folds to WFP5, 8.7 and the `docs/mvp` recheck to the roadmap; optional ideas dropped |
| [Oct 25 reference rendering](_archive/superseded-prompts/2026-10-25-reference-rendering.md) | dropped | Rendering core to WFP8; Gallery/likeness follow-ups handed to the library stream; pilot reviews dropped |
### Retired in the Oct 22 reconciliation

These links are historical records, not current execution instructions.
Each superseded source has a timestamp/offset, reason, exact unfinished-task
map, live context homes and an explicit not-completed disclaimer.

| Plan | Status | Disposition |
| --- | --- | --- |
| [Oct 11 first-shot flows](_archive/superseded-prompts/2026-10-11-first-shot-flows.md) | dropped | Current manual migration replaces the old winner-selection sequence |
| [Oct 12 Prime/frames/inputs](_archive/superseded-prompts/2026-10-12-prime-prompts-frames-and-inputs.md) | dropped | Prompt work to migration; missing inputs to finals; upkeep decisions preserved separately |
| [Oct 12 prompt standards](_archive/superseded-prompts/2026-10-12-prompt-template-standards.md) | dropped | Migration owns tested standards, vocabulary mapping and incremental rollout gates |
| [Oct 15 likeness/edit prompts](_archive/superseded-prompts/2026-10-15-likeness-and-edit-prompts.md) | dropped | Manual batch can be reviewed now; report acceptance remains a separate live task |
| [Oct 19 management rebaseline](_archive/superseded-library/2026-10-19-library-management-rebaseline.md) | dropped | Quality, retirement and future intake/pairing split among engine, actions and upkeep |
| [Oct 19 frame retirement](_archive/superseded-library/2026-10-19-library-rebaseline-and-frame-retirement.md) | dropped | Completed retirement evidence retained; chest crop and user outcomes transferred to upkeep |
| [Oct 20 self-healing](_archive/superseded-library/2026-10-20-likeness-library-self-healing.md) | dropped | Foundations retained live; all nine open items transferred to focused owners |
| [Oct 21 rebaseline/family](_archive/superseded-library/2026-10-21-likeness-rebaseline-and-family-naming.md) | dropped | Full contract/evidence retained live; all 69 open items transferred, not declared delivered |
| [Oct 22 reconciliation](_archive/completed/2026-10-22-plan-reconciliation.md) | done | Full current-plan review, context/task preservation, activation, archival and validated handoff |
| [_archive/2026-10-10-names-ingest-headshots.md](_archive/completed/2026-10-10-names-ingest-headshots.md) | done | Names that follow the photos (`z_` files), `Sisters`, the new `Various` batch, headshots, the look-alike guard |
