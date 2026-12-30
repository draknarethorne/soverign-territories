# Likeness delivery: milestones

**Status:** done (fresh Universe rebase approved Dec 21; archived Dec 21). Rewritten Dec 8 from the withdrawn
Dec 2 five-step new-tool plan (preserved in Git history at `0cafba38d`).
The work incrementally simplifies the existing SIMPLE path, following the
[future state](../../../design/likeness-processing-future-state.md#direction-simplify-the-existing-path).
The [execution spine](../../2026-11-05-priority-reset.md) remains the only active
queue and owns the task IDs. This plan sets their order and the exit for
each milestone. The [current state](../../../design/likeness-processing.md#areas-of-concern)
owns the concern list (C1-C20; these are separate from the spine's
older C-numbered tasks), and the
[processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership)
owns the selected rules. Nothing here authorizes Production writes.

## Dec 21 closeout

The user approved the Dec 19 fresh Universe rebase. The accepted library
and Beacon's shared photo baseline are `sovfem-1209-l3-20261219-01`
(Sovereign Females). The 3,641-source LEAN run passed all six runner steps,
including the receipt and Gallery checks, at the recorded run revision;
see the [run evidence](../../../analysis/likeness-runs/README.md#dec-19-storage-and-performance-comparison).
On this baseline, the three Katia Duvanti photos are under Potentials;
the catalogue and generated Overview and Review show two of three usable,
nonvoting. The missing entries in the Dec 18 Review snapshot remain
historical evidence, not a defect observed on the approved baseline.
This is approval of the fresh rebase, not a new browser sweep, verification
on the current branch tip, or acceptance of every GUI or recovery path.

| Scope | Disposition |
| --- | --- |
| L1-L3 fresh rebase | Closed. Keep the approved Universe and its evidence; no repeat run is needed for closeout. |
| L4 daily intake (C13, IU19 and the intake portion of IU12) | [Held for a later branch](../../2026-12-11-likeness-open-topics.md#intake), including the equivalence and 200+ photo checks. |
| Performance and storage (C11, T29/T30) | [Held separately](../../2026-12-11-likeness-open-topics.md#rebase-performance-and-storage). The storage improvement is measured; a new speed target or new benchmark is not a closeout gate. |
| GUI, manual actions and ranked photo selection | [GUI follow-ups](../../2026-12-11-likeness-open-topics.md#gallery-and-review) and [workflow coordination](../../2026-12-11-likeness-open-topics.md#workflow-coordination) remain open, not prerequisites for rebase acceptance. |
| L5 first official library at a new root | IU23 and its recovery and integration gates stay in the [spine](../../2026-11-05-priority-reset.md#dec-21-harbor-fresh-rebase-closeout), on hold. The accepted Universe is not a Production cutover. |

No intake, rerun, cleanup, deployment or Git publication follows from
this approval. See the [spine decision and verbatim source](../../2026-11-05-priority-reset.md#dec-21-harbor-fresh-rebase-closeout).

## Result

Archived Dec 21 by user selection. No open checkboxes remain. Dispositions:

- **Reading rules:** the [current sources and retired concepts](#current-sources-and-retired-concepts)
  list moved to the
  [current-state design](../../../design/likeness-processing.md#current-sources-and-retired-concepts),
  which now also summarizes where likeness work stands.
- **Spine tasks:** IU12, IU14, IU16 and IU22 done for the fresh rebase;
  spine C7 closed; IU15 moved to LT3; IU19 moved to the open topics;
  IU23 and RA2j remain holding in the spine.
- **Parking list:** items still open moved as follows. L5 items (named
  library roots and "sandbox" wording, the centering reference revisit,
  `Various`/`Intake` rename) to IU23; oversized-photo handling to LT10;
  old-engine naming to LT11; C19/C20 option and policy-key cleanup to LT12;
  Dec 8 reference-build and worker-memory timing plus the Dec 20
  preparation and measurement details to T29; C10, publication cost, report
  size, head/chest versions and LEAN `_processing` trimming to
  T30; remaining cast `categoryPolicies` safeguards to LT1; the identity
  transfer Review button and Gallery UX to LT9; ranked image selection to
  LT3. Every other row is done, decided or superseded as recorded in it.

## Finish line

The original Dec 8 finish line is preserved below; the Dec 21 closeout
narrows this plan to the fresh rebase.

A from-scratch Universe rebase of Most Wanted, Angels and Sisters puts every
photo and generated file in the right place, protects trusted named folders
and cast characters, and runs in a practical time. Daily intake of a trusted
folder into a finished library gives the same result as a single rebase of
the combined sources. Then the user decides how to rebuild the library at
its new root; see the [future state](../../../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction).
Older likeness plans and design drafts are retired as their concepts are
retired (see [retire documents with the code](#how-we-work)); the final
acceptance step only rationalizes what is left: the
[likeness open topics](../../2026-12-11-likeness-open-topics.md) and any
remaining older likeness plan are closed, updated with their remaining
work, or archived as no longer needed.

## How we work

- **One milestone at a time.** Each milestone ends with a fresh Universe run
  on its stated inputs, a short run report under
  [likeness runs](../../../analysis/likeness-runs/README.md), and a step-back
  review of the current state against the future state before the next
  milestone starts.
- **No mid-milestone goal changes.** New ideas and findings go to the
  [parking list](#parking-list) with the user's words preserved in the spine.
  The user and assistant review the parking list at each step-back. Items
  no L1-L5 exit depends on move to the
  [likeness open topics](../../2026-12-11-likeness-open-topics.md).
- **Small slices.** Every code change is a bounded slice with focused
  tests and `bin\check.cmd`; nothing big-bang. Retire excess loops and
  features rather than adding exceptions around them.
- **No orphans.** Every open concern, task and decision has a milestone,
  a parking entry or a recorded closure in the tables below.
- **Re-assess older decisions.** Before acting on an earlier decision or
  deferred direction, check it against what has been learned since. Mark a
  stale or conflicting one superseded where it is stated (keeping the
  user's original words), rather than following it. Raise any doubt for
  discussion.
- **Retire documents with the code.** When a milestone retires a concept,
  its step-back also archives the older plans, phase sheets and design
  drafts that exist mainly for that concept (RA2o, following the
  [archive guide](../../../guidelines/ARCHIVE-GUIDE.md)). Each open task in them is
  dropped as retired, moved to its current owner or parked in the
  [likeness open topics](../../2026-12-11-likeness-open-topics.md), with a
  transfer record. Fewer live documents is part of the simplification.

## Current sources and retired concepts

Older documents contain ideas that were tried and dropped. Reading them as
instructions has repeatedly pulled retired concepts back into new work.
Use only these sources, in this order:

1. The user's latest words, preserved verbatim at the end of the
   [spine](../../2026-11-05-priority-reset.md) from Dec 6 onward.
2. This plan.
3. The [current state](../../../design/likeness-processing.md): what the code
   does today and what is implemented.
4. The [processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership)'s
   precedence bullets from Dec 1 onward, read with its Dec 8 reading guide.
5. The [future state](../../../design/likeness-processing-future-state.md) and
   the current state's [cast identities](../../../design/likeness-processing.md#cast-identities), for
   direction.

Everything else, including older spine sections, holding plans, phase
sheets, run reports and archives, is historical evidence. Read it only to
answer a specific question; on any conflict the sources above win.

Do not reintroduce these retired or replaced concepts:

| Concept | Status |
| --- | --- |
| A new `likeness-pipeline` tool with a big-bang cutover (Dec 2 five steps) | Withdrawn Dec 4 |
| Withdraw-and-reassess, joint restoration, final rejected recheck | Removed Dec 7 (C1) |
| Post-settle trusted reassessment, settled-core recovery re-plan, cast recovery recheck, red check | Removed Dec 7 (C2) |
| Re-scoring a trusted photo after its first-pass score | Removed Dec 7 (C2) |
| Deep joint regrouping diagnostic, `--skip-joint-diagnostic` | Removed Dec 7 (C3) |
| Close-rival Review path | Removed Dec 7 (C5) |
| Experiments package: shadow, trial, reformation, realignment, packets, clean-rebase `--regroup`/`--directed` | Removed Dec 7 (C17) |
| Family surnames, automatic look-alike association, appearance subgroups | Removed from the active code and reports Dec 15 (C8, L2); fresh-run acceptance remains |
| Category re-plan loop | Reduced Dec 10 (C4) to at most one relabel pass; a remaining mismatch is a warning |
| Old whole-library clean-rebase engine, cast-only seeding, reset from a source snapshot, `rebase-flow`/`lean-continue` recipes | Retire in L2 (C16); not used for new work |
| Automatic settlement moves as the target | Replaced Dec 2 by a nonmoving audit; movement code removed Dec 8 (L1). Git history keeps it for any separately chosen future maintenance tool |
| Automatic cast-name correction during intake/rebase | Removed in L3: incoming folder names do not rewrite a cast person's recorded names or `z_` history. Explicit identity-transfer actions remain separate L3 work |
| Daily intake re-processing existing members' outliers | Replaced Dec 2: daily intake does not sweep existing members |
| Scoped red/orange release overrides, Nov 21 cleanup runs | Historical evidence only |
| Migrating or renaming Production's character-named photos | Dropped Dec 8: Production is reference only and will be rebuilt |

## Milestones

This table preserves the original L1-L5 sequence within spine milestone
M1. The [Dec 21 closeout](#dec-21-closeout) is authoritative for disposition.

| Milestone | Scope | Owners | Exit |
| --- | --- | --- | --- |
| **L1 Trusted rebase correct** | C6 durable protection (fixture-tested; installed acceptance remains); C7 per the [contract](../../../art/likeness-processing-contract.md): references once, score/place once, no movement-capable settlement, one affected-identity refresh, nonmoving audit; candidate issues warn when a safe per-photo outcome exists (rejection/cast/core/protection and transaction-integrity safeguards remain); unformed-folder photos join another Gallery only by recorded ordinary admission (Katia; superseded Dec 11: unformed photos no longer go through any matcher, see the parking list); remove only affected empty `Various\<Name>` folders after publication; conflict notices show the top five scores plus a lower-ranked supplied identity | IU16, IU19, IU12, IU14 | Fresh Most Wanted Universe from `B:\Sovereign Territories Intake\Most Wanted 2026-12-08`: protection survives in the catalogue, every cross-identity Gallery placement has a recorded rule, candidate issues appear in the final audit without blocking safe publication, no empty leftovers, checks pass |
| **L2 Clean-out** | C16 retire the old whole-library engine and everything that depends only on it, so it cannot conflict with the current process (old rules kept as a [reference](../../../design/likeness-legacy-rules.md)); C4 category re-plan loop to one relabel; C8 remove appearance subgroups, automatic look-alike association, family surnames and their report/UI surfaces while retaining per-photo rival and conflict evidence; C18 keep `fast`, `lean` and `full` selectable with `lean` as the routine CLI default; C19 routine defaults and the release options moved out; C20 unused policy keys; leftovers from C17; reconcile the [processing contract](../../../art/likeness-processing-contract.md) to current rules, marking retired sections | RA2j, RA2o | Same L1 inputs give the same placements with a shorter command and less code; the run report compares them |
| **L3 Cast** | Reconcile cast slices 1-3 against the current future state and contract before implementing (done Dec 17; current rules in [cast identities](../../../design/likeness-processing.md#cast-identities)). Specify fresh-build `x_` handling to form new cast identities separately from clone-rebase handling when Sisters/Angels already exist; then implement approved marker, placement and naming slices and test cast in Universes (C14). **Dec 16 partial implementation:** Universe marker carry-through, kit-validated preview binding, journalled marker/person-file staging and catalogue cast assignment are fixture-tested. Dec 17: legacy cast-only rules retired and the identity-transfer CLI added. The combined Universe apply/check completed Dec 18 (see [run report](../../../analysis/likeness-runs/2026-12-18-mw-cast-l3-applied.md)); browser checks are sampled, not identity/crop approval. The user accepted the Sister/Angel assignments and image moves Dec 18. The cleaned full-size timing series and storage comparison completed Dec 19 (see [report](../../../analysis/likeness-runs/2026-12-19-storage-performance.md)); storage changes are measured, but a general speedup is not established. The three held Katia entries absent from the Review snapshot remain open. **Documentation retirement (added Dec 16):** archive the older plans, phase sheets and drafts whose concepts L2 and L3 retired: [family naming](../superseded-library/2026-10-22-identity-family-naming.md), [cast-seeded rebase](../superseded-library/2026-10-23-cast-seeded-library-rebase.md), [engine acceptance](../superseded-library/2026-10-22-likeness-engine-acceptance.md), the [earlier reassessment](../superseded-library/2026-11-09-likeness-process-reassessment.md) and its [phase sheets](../superseded-library/likeness_process/README.md), and the [cast markers and rebuild](../superseded-library/likeness-cast-and-rebuild.md) draft (archived Dec 17). Every open task in them gets a recorded disposition first. | IU22, RA2o | From-scratch Universe of Most Wanted, Angels and Sisters with correct cast folders and names; full-size timing recorded; the listed superseded documents archived with transfer records and no live link pointing to them as current |
| **L4 Daily intake** | C13 trace daily intake and converge on one shared engine, up-front reference build and affected-identity final refresh; the Angels equivalence test in the [future state](../../../design/likeness-processing-future-state.md#order-of-work-trusted-named-folders-first) | IU19, IU12 | Daily intake into the finished L3-style library equals the single-rebase result; report full wall time, worker count, timestamped phase durations and long-loop totals for preparation, reference build, scoring/placement, moves, affected refresh, final audit, publication and receipts; no iterative placement loop or whole-library rescore; also, from the archived engine plan (Dec 16), an ordinary 200+ photo intake batch into the finished library without reset (E8) and the user's acceptance of the guarded incoming path before ordinary ingest resumes (P6); and, from the archived intake-performance plan (Dec 16), timestamped phase durations in the run receipt (T15) and run statistics (T17) |
| **L5 Rebuild root** | Confirm the exact root and acceptance transition for the fresh Universe intended to become the first official Production library; define safeguards and future clone/rebase lifecycle | IU23, RA2j, T29, T30 | Accepted first library has the chosen root and operating integrations; future candidate promotion/replacement remains isolated and reversible |

Holding for separate selection: the untrusted-photo flow
(`Various/gallery` arrivals and unprotected photos, settlement, nonmoving
audit, grouping thresholds C9) becomes its own plan and handoff
([open topics](../../2026-12-11-likeness-open-topics.md) LT1). Selecting
workflow photos by image id (cast slice 4, IU15) waits for coordination with
Beacon (LT3).

## Concern and task map

| Item | Disposition |
| --- | --- |
| C1, C2, C3, C5, C17 | Done (Dec 7); C17 leftovers in L2 |
| C6, C7 | L1 |
| C4, C8, C16, C18, C19, C20 | L2 |
| C14 | L3 |
| C13 | L4 |
| C10 | L5 |
| C9 | Untrusted-photo plan, with IU10 ([open topics](../../2026-12-11-likeness-open-topics.md) LT1) |
| C11 | Ongoing: add timers when a slice touches a phase |
| C12 | Split into C16-C20 |
| C15 | Ongoing: extract when a slice touches `_plan_once` or `normal_rebase.py` |
| IU16, IU19, IU12, IU14 | L1 (IU19 and IU12 continue in L4) |
| RA2j | L2 and L5 |
| RA2o | Each step-back: keep plans, design and indexes aligned |
| IU22 (new) | L3 cast markers |
| IU23 (new) | L5 rebuild root |
| T29, T30 | L5, only if the full-size timing needs them |
| RA2d, IU10 | Untrusted-photo plan (open topics LT1) |
| IU15 | After cast, coordinated with Beacon (open topics LT3) |
| IU3, IU4, IU5, IU11, IU18, IU20, IU21 | Closed Dec 16: IU3-IU5 and IU11 dropped in the spine, IU18 and IU20 dropped and IU21 moved to the [ideas folder](../../ideas/README.md) in the archived [Universe plan](../superseded-library/2026-11-22-identity-universe-sandbox.md) |
| RA2b, RA2c, RA2l, RA2m | Dropped Dec 16 by user decision: earlier release and installation path |
| Spine task C7 (user acceptance of Sister/Angel Gallery and Review; not concern C7) | Spine milestone M2, after L3 |

## Parking list

Ideas and findings raised during a milestone. Each is reviewed at the next
step-back and then assigned, dropped or kept here.

| Raised | Item | Note |
| --- | --- | --- |
| Dec 8 | Skip generating many head/chest versions for low-scoring photos | Review photos are already full-only (Dec 8 layout A); Gallery photos still get all three |
| Dec 8 | Evidence storage about 8.5 GB per Universe run | Matters for promotion and disk space. Dec 8 L1 series: MW 4.74 GB (243 photos), Duvals 1.06 (134), Angels 9.30 (742), Sisters 10.98 (1058); `_reports` is 65-70% of each |
| Dec 8 | Trusted reference build and assessment grows faster than the photo count: 3.3 s (134 photos), 77.5 s (742), 259 s (1058) | From the four Dec 8 L1 runs. Measure before the L3 combined Universe; candidate C11/C15 timing work |
| Dec 8 | Publication staging is 70-74% of apply publication (Sisters 1278 of 1719 s) | From the four Dec 8 L1 runs; relates to the head/chest-versions row above and to C10 |
| Dec 8 | The machine default of 4 preparation workers needs 11 GiB; every Dec 8 L1 run used 2 because less memory was free | Per-run exception; the machine configuration was not changed. Decide before L3 full-size timing |
| Dec 8 | Move C16 (remove the old whole-library engine) from L5 into L2 | Adopted Dec 8 by user direction: L2 now owns C16 |
| Dec 8 | When a milestone touches a field or viewer shared with the old engine, switch it to the current meaning then, rather than leaving it for C16 | Process lesson from C6: the old engine's protection meaning lingered in shared readers |
| Dec 8 | Two tests also failed at clean `17102a608`: `NormalRebaseTests.test_selected_recovery_preview_reads_library_without_publishing` and `FreshRebaseIntegrationTests.test_scored_protected_conflict_is_published_as_bound_gallery_evidence` | Resolved Dec 8 in L1 (C6 fallout). Trusted auto-protection no longer protects a same-content non-voting copy. The second test's repeated move no longer carries first-run protection provenance |
| Dec 8 | Selected named import (`normal_named_import`) still blocks publication on trusted holds/rivals and staged unformed photos | L1 warning gates changed only the fresh rebase path the acceptance run uses. Decide at the L2 step-back whether selected import is part of C16 retirement or adopts the same warnings. Dec 11: staged unformed photos now warn on selected import too (`unformedNamedSourceWarnings`; retired Dec 18, step 2 forms them as an identity instead) |
| Dec 8 | L1 single-pass admission applies only to trusted fresh rebase; selected import and daily intake still run two rounds, so an unformed pair can reach an identity in selected import while only its individually qualifying photo does in rebase (`test_new_named_pair_routes_individually_to_clear_existing_identity`) | Parity owned by C13/L4; decide with the selected-import question above. Unformed-pair part superseded Dec 11: neither path matches unformed photos any more (`test_unformed_named_pair_stays_in_place_without_the_photo_matcher_in_both_paths`, renamed Dec 18 to `test_unformed_named_pair_forms_a_flagged_nonvoting_identity_in_both_paths`) |
| Dec 8 | `normal-rebase --apply` without `--cache` resolves the cache outside the domain scope (shared model cache) and stops safely; runs must pass `--cache <Working>\_likeness\general\cache.json` | Run-verified on `mw-20261208-02`. L2 shorter command: default the cache inside Working under the general domain |
| Dec 8 | The catalogue membership of an unformed-folder photo admitted elsewhere records the rule but not its source folder. (The other half of this row is done: nonmoving-audit rows now say "core reference member; audit flag only" instead of the settlement wording "core member retained regardless of score".) | Seen in [MW L1 single pass](../../../analysis/likeness-runs/2026-12-08-mw-l1-single-pass.md). Small L1 fix, kept out of the Dec 8 run series for comparability |
| Dec 8 | Photos the preparation recipe refuses (over 20 megapixels, transparent, animated, unprofiled CMYK) are now held in place with a warning instead of stopping the run; `bin\intake-preflight.cmd` reports them and cross-person shared bytes/IDs in seconds | Female (8) and People (9) have over-20-megapixel camera photos (Sarah Kellner, Laura Tobin and others) that are held, not placed. Decide whether the recipe should downscale large sources rather than hold them. Probe `holdprobe-20261208-02`: preview, apply and check pass, but the people-gallery check fails because held files stay in `Various\<Name>\gallery` as pending renames/crops. User decision (option B): set the 18 aside before the overnight runs to `B:\Sovereign Territories Intake\_unprocessable\2026-12-08` (`moves.json`); follow-up (option A) moves held files recoverably to `_unprocessable\<run>\` inside the publication transaction |
| Dec 8 | Cross-person identical photos in staged intake are set aside before a run, both copies, to `B:\Sovereign Territories Intake\_duplicates\cross-person-2026-12-08` with a `moves.json` journal | User decision: de-dupe ahead of time. The rebase still stops on them rather than choosing an owner. Female had 32 pairs (29 Coralie Quinn/Nova Lane); People 3, of which the two Kelly Oconnel/Oconnell copies were returned after the misspelled folder was removed. User sorts the rest by hand |
| Dec 8 | Trusted photos fall through to the ordinary Review floor: many of Molly Duval's own close-up photos were held in Various with "Best eligible match at placement was 0.119, below the 0.150 Review floor. This trusted-source reassessment was non-voting" (`duvals-20261208-01`), although many are her and show red/orange rather than purple | User: likely a hidden or inherited gate. Cause: the orange floor in `named_intake._named_review_eligible` sent red trusted photos (0.05-0.15) to the ordinary gate (Molly: 26 red, 24 purple; Mauve: 3 red). Decided Dec 8 per the Dec 6 red rule: red with no close or higher rival stays in its named Gallery, nonvoting and unprotected; purple is still released. Done: fixed and verified in [`duvals-20261208-02`](../../../analysis/likeness-runs/2026-12-08-duvals-red-gallery.md) |
| Dec 9 | Trusted rival rule: A15 green-lead move and B2 two-band flag (contract Dec 9) | Implemented and fixture-tested Dec 9; needs a fresh Universe run to verify. Other decisive rivals keep the Dec 7 rival Review. Open edges: cast sources and destinations keep the Dec 7 rival Review until the Sisters/Angels rules are set; a rival that is only an existing library folder is flagged rather than moved; if every photo of a supplied folder moves away, the run still stops as an unsupported folder |
| Dec 9 | One home for colour bands and gates; retire category-specific bands and the legacy Sisters/Angels automatic Gallery admission | User direction, after the Dec 9 rival rule. Read-only inventory Dec 9: `scoreBands` in `data/art/likeness-engine-policy.json` is the only band definition, and the viewers read it. Still fragmented: per-category route/merge/core/Review thresholds in `categoryPolicies`; Sisters/Angels `galleryAdmissionEnabled` and `castAdmission`; `cast*` runtime settings; the new `TRUSTED_RIVAL_MOVE_LEAD`/`TRUSTED_RIVAL_FLAG_BANDS` constants in `named_intake.py`; a `0.15` fallback in `reconciliation.py`; and `0.55` in legacy `likeness.py`. Review at the L2 step-back with C16; keep legacy rules only as reference for the Sisters/Angels rules. The Dec 9 rival rule excludes cast, so cast coverage is a Sisters/Angels decision; see the [legacy rules reference](../../../design/likeness-legacy-rules.md) |
| Dec 9 | Delete Universes no longer needed and rerun all intakes under the Dec 9 rules to verify the final output | User direction. Done Dec 9: 7 superseded and probe Universes deleted (about 26 GB; receipts kept, see the [runs index](../../../analysis/likeness-runs/README.md)). Kept for comparison: `mw-20261208-02`, `duvals-20261208-02`, `angels-20261208-01`, `sisters-20261208-01`, `female-20261208-01`, `people-20261208-01`. Rerun all after the `mw-20261209-01` verification |
| Dec 9 | Phase placement of the next pieces (user direction) | Retire the old engine: L2 (C16). Sisters/Angels rules, then `x_` markers that categorize cast on intake: L3, after L2. Combined Most Wanted + Sisters + Angels Universe: L3 acceptance, once the cast rules are in place. Performance and cache items from the runs (reference-build growth, publication staging, worker memory, preview timing, oversized-image downscaling): collected for L4 timing work, not before the rules and processing settle. Report size (`_reports` is 65-70% of a run; Female 21.5 GB): L5, before choosing rebuild in place or promote |
| Dec 9 | Trusted Sisters/Angels work like trusted Models; untrusted admission and gates get a new simpler rule rather than the legacy ones | Adopted Dec 9 by user decision ([cast design](../superseded-library/likeness-cast-and-rebuild.md#decisions-dec-9)). Trusted cast: same bands, A15/B2 and photo protection, applied in L3 with the character slot. Untrusted: redesign in L4 from the current rules; a legacy gate returns only if a run needs it ([legacy rules reference](../../../design/likeness-legacy-rules.md)) |
| Dec 9 | C16 retirement choices | Decided Dec 9 by the user ([legacy rules reference](../../../design/likeness-legacy-rules.md#open-questions)): remove the group cast Review path and keys (the hold lock reads the green band); replace `settlePassMaximum` with an explicit final-audit switch; retire released-cohort mode with the red-release flow, `movement_history` and `red_release_diagnostic`; drop `runtimeSettings.different`; retire automatic look-alike association with C8. Implement in L2 |
| Dec 9 | C16 implemented, except C8 look-alike association | Done Dec 9 in local commits I1-I5, I2 and I7: old engine, red-release flow, lean-continue/rebase-flow, quality disposition, rebase-replay, storage-experiment, legacy `likeness` subcommands and their policy keys removed; tests and `bin\check.cmd` pass. Kept: cast seeding (L3 replaces it with the Model rules), `likeness seed` (`library-legacy`; removed Dec 15 with the rest of the old engine), `alike`. Order chosen by the user: rerun Duvals and combined now, then selected named import, C4, C8, C18-C20 and a second rerun at L2 exit. Debt: `clean_preparation` tests fell from 51 to 4 (they drove `clean_rebase`); historical runbook sections still describe retired commands |
| Dec 9 | Remove legacy gates from trusted placement | Decided Dec 9 by the user ([legacy rules reference](../../../design/likeness-legacy-rules.md#open-questions), retirement item 6): trusted placement uses only the bands and A15/B2, not the reduced `identityCoreMinimumSimilarity` core, the `photoRouteMinimum` floor, `photoRouteMargin` or `two_round_plan`. Implement in L2 with C16, after the `combined-20261209-01` baseline. Placement reference decided Dec 9: two passes using only the bands, with pass 2 built from the photos pass 1 would make voters, matching the final voting reference. Purple handling settled Dec 10 (stays home, nonvoting). Verify by rerunning Duvals and the combined intake against the Dec 9 baselines |
| Dec 9 | Scores depend on who else is in the run (centering) | Found Dec 9: the same 104 Molly files had median own score 0.156 in `duvals-20261209-01` and 0.605 in `combined-20261209-01`, because each run subtracts its own population mean (`engine.Space`) and Molly was 77% of the Duvals mean. This, not a hidden gate, explains the Duvals Molly holds. Decided Dec 9, refined after measurement: one fixed reference per population in a repository registry (`females-v1` first, from the kept non-People Universes); each Universe pins a registry name or `self` (first run builds it from 20+ identities and registers it) at creation; narrower runs must pin; no blending; runs record the version and report drift and identity growth; rebuilds are previewed new versions on approval. Revisit at L5 ([legacy rules](../../../design/likeness-legacy-rules.md#open-questions) item 7). Implement in L2 first |
| Dec 9 | Universes as the path to production: each library (combined trusted, People, later Artists) lives in its own clearly named Universe-style root, and a test copy can be made from an existing one | User direction, thinking ahead; not to distract from L2-L4; fits L5's "promote a Universe" option. Read-only check Dec 9: the engine already takes `--root`; the `Sovereign Territories Sandbox\Working` nesting comes only from `universe-sandbox`; sandbox-only parts are `--sandbox-apply-draft`, `--disposable-no-backup` and disposable-run assumptions. L2-L4 guardrail: no new Sandbox- or path-specific assumptions; library data (centering reference, policy) stays root-independent. L5 decides: named library roots, independent (People) versus merged (Female into combined) libraries, copy-for-test, non-disposable needs. Decided Dec 9: flatten new Universes to `Sovereign Territories Universes\<name>` in L2, before the comparison reruns (old layout readable). After L2: retire "sandbox" wording |
| Dec 10 | Purple trusted photos on the rebase path: release to `Various` or stay home | Decided Dec 10 by the user after the reruns [`duvals-20261210-01` and `combined-20261210-01`](../../../analysis/likeness-runs/2026-12-10-l2-reruns.md): only 2 of 1,964 combined photos were released, both to `Various/review` with no match above 0.15 anywhere, so release gave them no better home and risked new fragment groups. Purple now stays nonvoting in its named identity, like red; only A15 moves a trusted photo and B2 flags it. Done Dec 10 in `named_intake._band_placement`, fixture-tested. Kept-home purples count toward the identity's category size, like red. Selected named import adopted the same rule Dec 10 (next row) |
| Dec 10 | Selected named import: retire or move onto band placement | Decided Dec 10 by the user: move it onto the rebase's band placement (two-pass band reference, A15/B2, red and purple stay home), so one trusted folder can join an existing Universe without a full rebuild; then retire the old release, red-routing and category re-plan code it alone used. Done Dec 10 (fixture-tested, full likeness suite passes): shared `named_intake.two_pass_band_assessment`; red candidates, red routing preview and red-release staging retired; only single-face supported photos vote on both paths. Category re-plan left for C4. L2 order after it: C4, C18-C20, contract reconciliation, C8, second rerun |
| Dec 10 | Optimize performance before or after the L3 Sisters/Angels rules | User direction: finish L2, rerun several intakes, then debate the order at the L2 step-back. Question: can performance be optimized well before the Sisters/Angels logic is done, or does the remaining cast code make optimizing now wasteful? If treating them as Models proves low risk, L3 may go first. Inputs: the Dec 8 timing rows above and the [Dec 10 reruns](../../../analysis/likeness-runs/2026-12-10-l2-reruns.md) |
| Dec 10 | C4 category re-plan: one relabel, then warn | Decided Dec 10 by the user: plan at most once more with the category the final count requires; if it still differs, flag it with feedback and publish rather than block, since a later run corrects drift like a defragmentation. Warnings over blocks unless an issue is critical. Done Dec 10 on both trusted paths, fixture-tested ([C4](../../../design/likeness-processing.md)) |
| Dec 10 | Rename steps, keys and GUI wording tied to the old engine | User direction: names chosen now in code, steps, processes and especially the GUI should fit the current rules; rename terms inherited from the old engine. C4 renamed its keys (`categoryRelabel`, `finalNamedFormationMismatches`, `categoryMismatchWarnings`). The rest belongs with the contract reconciliation and the after-L2 "sandbox" wording retirement: inventory GUI labels, phase names and receipt keys, then rename in one pass with old-receipt reading kept |
| Dec 11 | Unformed named folders: no old matcher | Decided Dec 11 by the user after the superset run: a folder too small to use the bands never goes through the old "qualified photo match" or "close identity rivals" paths; that flow is being removed. Destination decided Dec 11: carry the folder forward as its own identity in Potentials through a policy rule that can later be re-pointed to the L5 bottom category, marked with a red Gallery border; if that is too complex now, fall back to holding in place until L5. Step 1 done Dec 11 on both paths, fixture-tested: excluded from every matcher, each photo staged in `Various/<Name>` with `unformedNamedFolder` and a reason, a non-blocking `unformedNamedSourceWarnings` entry ([contract](../../../art/likeness-processing-contract.md)). Step 2 (the Potentials rule, nonvoting with no core and no A15 either way, and the border) is next; it must also let the core build, C4 relabel and Gallery check accept an identity below the formation minimum |
| Dec 18 | Unformed named folders: step 2 | Dec 18: step 2 implemented, fixture-tested on both trusted paths (row above). Rules: trusted `Various/<Name>` only (loose photos never); placement by the repointable policy rule `unformedNamedIdentity.category` (Potentials now); moves as one identity to `<category>/<Name>` through the trusted-name publication, person flagged `unformedNamed` with usable/minimum evidence; nonvoting (no core, reference, rival, admission target or A15) in this and later runs; outside the category checks; red border and "Below the formation minimum" title in Gallery, Overview and Review; upgrade clears the flag when a later trusted run reaches the minimum ([contract](../../../art/likeness-processing-contract.md)) |
| Dec 11 | Rename `Various` to `Intake`; `Various` becomes the bottom category | User direction (L5, before the first Production build): `Intake` stages incoming images and keeps only the unprocessable ones; `Various` becomes the lowest category for identities that cannot meet the formation or band rules, including tiny named folders and future loose clusters, never promoted without a rule. Potentials stays for low-count formed identities. Today `Various` is a hard-wired folder and pool name (about 175 code references), not a `categoryOrder` entry, so this is a real migration. The older layout plans that propose an `Intake` folder are holding plans and are not activated by this row |
| Dec 11 | A15 move when the photo's own score is also green | Superset: Gylain Welmont to Nova Lane moved 2 photos scoring 0.41-0.58 own and 0.58-0.79 rival. Image inspection Dec 11: both are from the same shoots as Gylain's own core (wrong moves); Paola Salozar to Daniela Miranda (own 0.42-0.55) also doubtful; every good move had an own score under 0.30. Decided Dec 11 by the user: A15 also needs the own band two or more below green (orange or lower), mirroring B2; otherwise the photo stays home. Done Dec 11 in `named_intake._trusted_rival_move` and the apply check, fixture-tested; on the superset it would keep 8 of 14 home. Angelica Vale to Fia Hadley (1, own 0.04) is a sister look-alike, like the Duvals, and still moves |
| Dec 11 | Performance before L3 Sisters/Angels | Decided Dec 11 by the user: speed work comes before L3, so large Universe tests are optimized before more complexity is added. Answers the Dec 10 ordering row above |
| Dec 11 | How Sisters/Angels come into being | User direction: they stay Models until the Model rules are accepted. A character is then made either by `x_` markers during a rebase or by the promote, demote and swap-to-character features. Those features must be re-checked and rebuilt wherever old engine or rules remain (L3 scope) |
| Dec 15 | Older-engine remnants in image preparation | Reviewed as part of the [L2 old-engine follow-through](#l2-old-engine-follow-through), not intake performance tuning. Distinguish obsolete write paths from current cleanup, FULL diagnostics and historical readers before removing anything. |
| Dec 10 | Processing scenario boundary before C19-C20 | Reconcile fresh build, cloned-library rebase and daily intake; C19/C20 remain paused. The new-process first official library is a fresh trusted-named Universe; clone-rebase and fresh-build marker handling differ. See the scenario review below. |
| Dec 17 | Source-side cast handling left after option B | Resolved for `named_intake` (Dec 17): the legacy trusted route that applied `lower_photo_route` to trusted cast sources is deleted, so every trusted folder uses the band route. Traced Dec 17: the remaining cast `categoryPolicies` values are live safeguards, not trusted routing. `identityProtectedByDefault` blocks automatic merge, split and transition of cast identities; `automaticPhotoRoutingEnabled: false` holds daily-intake moves into a cast Gallery (rebase admission is exempt as cast receiving); the route and merge minimums feed the planner, identity maintenance and diagnostics. Kept until L4 untrusted gates. The unused `galleryAdmissionMinimumSimilarity` option was removed. Review in the combined Most Wanted + Sisters + Angels Universe |
| Dec 17 | Review button for identity transfers | User decision (L3 item a): the CLI comes first. A Review/People Gallery control that stages `likeness.cmd transfer` previews is parked until the cast GUI pass (L5). |
| Dec 17 | Universe disk inventory (`mw-l3-20261217-03`, 4.87 GiB, 11,047 files) | Library: originals 0.34, 944x1104 0.66, `_processing` 0.64 GiB. Viewer pages are small and reuse library images (Gallery links originals, Overview inline, Review 19 MiB, recap 9 MiB). Run evidence is the bulk: `publication` 1.65 GiB mirrors published library files; preview `preparation` 1.52 GiB equals `_processing` bytes. 2.69 GiB are byte-identical extra image copies. Recap has 329 broken links (270 source, 59 prepared) to pre-apply `Various` paths. | L5 report-size work, with the Dec 8 storage row: whether disposable runs keep the publication mirror and preparation after a passing check; recap links to final paths. Unknown: which check/recovery steps read those copies after apply. Dec 18 follow-up: next row. |
| Dec 18 | Storage reuse decisions and implementation | Moved into L3 by user priority, ahead of the full-size People/Females run. Traced: the installed check and recovery read only the receipt, journal and backup; Gallery/Review provenance indexes only the library-level `_reports\preparation`. The L3 Universe holds 8.6 GB staging and 6.9 GB preview preparation beside about 6 GB of live images. User decisions: publish by move instead of a second copy, remove emptied staging, and retire preparation automatically after a verified apply (keeping its `index.html` and `manifest.json`). Current-state Universe snapshots copy the latest applied run's preparation, so the user chose keep-latest: a successful apply retires only earlier applied runs' preparation of the same kind. | Implementation: next row. |
| Dec 18 | Storage reuse implementation | Implemented and fixture-tested: hard-linked natives and retained image artifacts, move-based publication for SIMPLE rebase and normal intake, emptied staging removal, `preparation_retention`. Overview now writes missing shared thumbnails before rendering (no Review-order dependency), its Markdown reuses them instead of the 258 duplicate JPEGs, and a missing asset gets its own diagnostic. | Measured in the Dec 18-19 series and documented in the [comparison report](../../../analysis/likeness-runs/2026-12-19-storage-performance.md). Logical totals fell, but earlier Universes lack inode-aware measurements; no general speedup is established. Follow-up findings are parked below. |
| Dec 18 | Trim LEAN `_processing` history (2.4 GB in the L3 Universe; `recommended-padded.png` is 1.3 GB) | User: keep for now and review later. It backs the current detail/history links. |
| Dec 20 | Preparation timing detail | The Dec 19 Sovereign Females preview spent 3499 s in the coarse preparation phase. Receipt timings now separate source freezing, preparation generation details (source/config binding, ordered checkpoint/image pipeline, report build/verification, and output publication/cleanup), output verification, native-path mapping and origin-seal verification. Apply staging details split dispositions, moved natives/preparation/derivatives, and identity/catalogue work. Focused fixtures verify timing and receipt propagation. | Not yet exercised in a new Universe; the checkpoint/image pipeline remains a combined render/materialization measure. Inspect these timings in a separately authorized run before considering optimization; preserve publication, rejection, cast, core and photo-protection safeguards. No new Universe run is authorized by this finding. |
| Dec 20 | Repeated source measurement | The same 3641-row Sovereign Females input spent 273.5 s in preview and 281.8 s in apply measurement. Apply reruns planning, validates preview source hashes/catalogue and compares a full-population source/model/vector proof. `_infer` always rehashes the input before cache lookup; valid cached embeddings avoid model inference, but hit/miss counts are not recorded. | Do not reuse preview measurements yet. Instrument cache outcomes and separate file-hash, model-inference and surrounding assessment costs; preserve fresh-source proof equality and current-tree validation. |
| Dec 20 | Gallery-check viewer work | The 260 s check is `people-gallery.cmd --check`: it does not regenerate reports. It performs read-only source/name/derivative maintenance checks plus report-state validation. Derivative maintain/prune are called in both preflight and diagnostics passes, while operation-local reads may reuse hashes/manifests; duplicate calls do not prove duplicate I/O. | Dec 21 one-photo fixture: three clean checks exited 0 in 0.124-0.126 s each; the tree was unchanged. Each recorded 9 initial content reads and 9 seal reads of those same 129,623 bytes, 6 reused hashes and one JSON load. Profiling confirms two derivative-maintenance passes and repeated storage-root/path resolution, but this fixture cannot explain the installed 260 s. Do not change the contract on this evidence. |
| Dec 20 | Nonlinear publication and retained storage | Filesystem publication/retirement took 715 s in Sovereign Females and 310 s in MWSA; latest preview preparation and LEAN `_processing` occupy 6.94 and 4.29 GiB unique in Sovereign Females. | The [comparison report](../../../analysis/likeness-runs/2026-12-19-storage-performance.md#performance-and-storage-follow-up) separates the Dec 18 and 19 logs and traces the storage consumers. Per-file cost and any further retention proposal stay with [T29/T30](../../2026-12-11-likeness-open-topics.md#rebase-performance-and-storage). No retirement or deletion is approved. |
| Dec 20 | Ranked image selection and workspace handoff | Explore a top-30 `944x1104\full` with lower-ranked candidates kept in `944x1104\full_extra`, preserving the full set and its order. Long-term, the GUI should select images and invoke the supported CLI instead of requiring a hand-authored JSON file and manual CLI command. | Concept exploration only; settle the user workflow, data contract and UI scope before implementation. This is separate from L3 acceptance. |
| Dec 20 | Gallery/report UX follow-up | Investigate long filenames, stale preview links and banner behavior noted during the UI workflow. | First capture the affected page/run and expected behavior; no specific fix or UI change selected. |
### Dec 10 processing scenario review

- **Fresh build:** No clone; start the new Universe from trusted named
  folders. This is intended to become the first official Production library
  after acceptance. The legacy/current Production library is not its source
  or a compatibility requirement; its eventual abandonment is intent, not
  authorization for physical changes. Confirm the new root and transition
  under L5.
- **Clone-based rebase:** Copy a verified existing library, including its
  Sisters/Angels identities and state, to an isolated candidate. Keep the
  source unchanged during processing. After acceptance, explicitly replace
  the source, retain the candidate independently, or discard it as a test.
  This clone-to-candidate lifecycle is not implemented.
- **Daily intake:** `normal_import` processes selected arrivals into an
  existing target; it is distinct from a whole-library rebase.
- **Cast markers:** Fresh-build `x_` handling forms new cast identities.
  Clone-based rebase starts with existing Sisters/Angels; how new `x_`
  markers apply to those identities requires separate rules. Shared trusted
  scoring does not establish identical processing or marker behavior.
- **Current implementation:** `normal_rebase` publishes into its selected
  `--root`; the snapshot builder accepts `production` or legacy `working`,
  not an arbitrary named Universe. The cast/rebuild draft is stale and must
  be reconciled, not followed, before L3.
- **Active cast intersection:** `castAdmission`, `normal_admission.cast_route`
  and the cast conflict check are retired (Dec 17); rebase admission places
  cast photos under the Models lower rule (option B, see the step-back log).
  Automatic pre-binding name-to-slot scoring and its measurement/evidence
  path were removed Dec 16; explicit `x_` markers form new identities and
  verified name matches bind existing identities. The marker reader and
  fresh-build publication path are fixture-tested, not yet accepted in a
  combined Universe run.
- **Non-regression boundary:** Explain the purpose and callers of
  `castAdmission` before discussion; do not alter the already-built fresh
  Universe, trusted named-folder, band, protection or publication behavior
  while the L3 replacement is still under discussion.
- **Purpose review (agreed direction, Dec 10):** One color-banded rule set
  for every identity and scenario; A15-admitted photos vote and are
  protected; provenance is recorded. See the
  [one admission rule set](../../../design/likeness-processing-future-state.md#one-admission-rule-set-selected-dec-10)
  and its legacy purpose review. A15 moves were already protected (Dec 9);
  the GUI text now names the A15 reason. Selected: retire old
  `castAdmission` rules for Sisters/Angels and process them as Models
  (proven by Universe runs); record entry provenance for the GUI.
- **Cast-as-Models trusted path and entry provenance (implemented Dec 10,
  fixture-tested, committed `78c7d8cab7`; Universe gate passed, see below):** trusted Sisters/Angels
  photos now follow the Models band, A15/B2, voting and protection rules;
  slot protection stays identity-level; `assignmentEvidence.entry` records
  every membership's origin and the Review/People pages show it. Updated
  legacy expectations: the native cast profile tests and the close cast
  rival test (now evidence, not a block). Next gate: a fresh Universe run
  including Sisters/Angels to verify. Still staged: non-trusted
  `cast_route` and the pre-binding cast
  conflict (untrusted intake), and manually
  protected Models identities refusing A15 arrivals. See the
  [code-gap table](../../../design/likeness-processing-future-state.md#one-admission-rule-set-selected-dec-10).
- **Fresh-source cast release simplification (Dec 16; fixture-tested):**
  removed cast seed/core-release settings and their assessment, receipt and
  recap paths. Sisters, Angels and Models now select fresh-release candidates
  by the same score bands; trusted-source retention and identity-slot
  safeguards are unchanged. This does not complete cast routing or Universe
  acceptance.
- **Dec 10 user answers on the unsettled points** (verbatim at the end):
  - *Gate first:* rerun a fresh Universe and confirm it behaves as before
    commit `78c7d8cab7`; on any regression, stop and reassess before
    further change.
  - *Non-trusted intake (L4):* existing non-trusted routing is not the
    future design; design it incrementally, as for trusted folders.
  - *New identities from non-trusted clusters (L4):* discuss before
    building; past clustering without auto-protection caused the
    Production fragmentation.
  - *Cast seed/core release:* selected for removal (retire the old
    releasing).
  - *Manually protected Models refusing A15 arrivals:* likely legacy; fix
    under the band rules.
  - *Older merge, split, Review and per-category paths:* retire or move
    onto the band rules; they were patches for what bands now solve.
  - *GUI wording:* fix obvious issues as testing finds them; a final GUI
    pass comes when the rules settle (L5).
- **Gate result (Dec 10,
  [verification reruns](../../../analysis/likeness-runs/2026-12-10-verification-reruns.md)):**
  passed. Duvals is identical to its baseline. Combined differs only by
  the two expected purples kept home. Female (against its Dec 8 baseline)
  changes only by band rules: 13 green A15 moves, the old rival Review
  route kept home, and 4 red or B2 photos now nonvoting. Every catalogued
  photo has an entry record. All checks pass.
- **Open decision: unformed folders still use the old matcher.** Folders
  too small to form an identity (Katia Duvanti, 3 photos; Alex Mira, 2)
  still spread into other identities through "qualified photo match
  against frozen identity core" or "close identity rivals need review".
  This is unchanged from earlier runs, but it is a path outside the band
  rule. Decided Dec 11: no old matcher. Step 1 (hold in place with a
  reason, both paths) is done; step 2 puts them in Potentials, marked
  (see the parking list).
- **Dec 12 verification gate
  ([six-run report](../../../analysis/likeness-runs/2026-12-12-verification-series.md)):**
  fresh superset, People, Most Wanted, Duvals, Female and Combined all
  passed preview, apply, receipt and Gallery checks at `3dfbc2e6ff`.
  Superset A15 moves fell from 14 to 6; unformed folders stayed staged.
  Duvals catalogue parity holds; Combined differs only by Katia's 3
  staged photos. Publication remains about 91-93% of apply wall time.
  Browser/human acceptance and unformed step 2 remain open; review the
  evidence with the user before selecting the next slice. This series
  does not activate cast work or tooling open topics.
- **Performance slice 1, Dec 12: config and storage-root reuse
  ([report](../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md)):**
  publication no longer reloads the config and re-resolves storage roots
  about 127 times per photo. Observed apply time is 24-28% lower on Duvals,
  Most Wanted, People, Female and Combined, and 34% lower on the superset
  (6,220 to 4,109 seconds). All six image/placement comparisons match
  after normalizing run-ID-derived evidence names. All run checks,
  186 focused tests and `bin\check.cmd` pass; the broader selected suite
  has one documented pre-existing import failure. Preview is essentially
  unchanged on the five
  timed baselines; preparation overlay cleanup remains the main preview
  cost in shared image-preparation code. Committed with the user's Dec 13
  approval; Beacon's post-commit review of the shared caching remains open.
- **Performance slice 2, Dec 13: derivative-manifest batching and one
  source hash per photo (code, tests and initial two-input measurement):**
  `normal_products.stage` now reuses each derivative manifest in memory and
  flushes it once per staging operation, including on an exception, while
  preserving cache-aware existence checks. Each staged photo's source hash
  and prepared state are computed once (`derivatives.SourceFacts`) and
  shared by `maintain` and the three framing checks, instead of up to six
  times. Both parts were timed together by user choice. Duvals and Most
  Wanted fresh-Universe runs and image-parity checks passed; observed apply
  times were 16% and 8% lower than their Dec 12 baselines, respectively.
  These single observations, with different available-memory conditions,
  do not prove causality or a series-wide speedup. People, Female, Combined,
  the superset and a repeat remain. Evidence and the run protocol are in the
  [performance report](../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md#dec-14-initial-measurement-manifest-batching-and-source-facts).
  The broader staging read-session proposal remains deferred because its
  cache must track intentional directory mutations safely.
- **Dec 14 close-out decisions (user):** finish slice 2's full timing
  series (Most Wanted repeat, People, Female, Combined, superset; running
  Dec 14); retire superseded Universes with the new tested
  `bin\universe-retire.cmd` (17 retired, about 194 GiB; receipts kept and
  verified, see the [runs index](../../../analysis/likeness-runs/README.md)); and
  start the preparation overlay-cleanup design review with Beacon before L3
  ([findings](../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md#preparation-overlay-cleanup-design-review-dec-14-in-progress)).
  Profiling comes first; no preparation code has changed. After slice 2 is
  measured and browser acceptance is done, the duplicate Dec 12 series and
  baseline Universes become Tier 2 retirement candidates (about 200 GiB),
  keeping the newest set.
- **Dec 14 slice 2 series done; follow-up decisions (user):**
  - **Committed and measured.** Slice 2 is committed as `4a870b74bc` and
    measured on all five inputs with exact parity everywhere.
  - **Gains.** Staging was 9-22% faster, growing with library size. Apply
    was 10-14% faster on Female, Combined and the superset. Most Wanted and
    People are within the roughly 6% noise seen between the two Most Wanted
    runs
    ([series](../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md#dec-14-full-series-manifest-batching-and-source-facts)).
  - **Beacon's answers.** No in-flight preparation changes on his side.
    Byte identity is the default; pixel identity is possible only as
    named, user-approved exceptions for diagnostic masks and thumbnails.
    LaMa output across thread counts must be tested before any thread
    change. `test_overlays` is fixed.
  - **Remaining acceptance.** L1/L2 browser and human acceptance is still
    open. Keep the Tier 2 Universes until acceptance; retirement is approved
    but has not been applied.
  - **Future-state alignment.** The identity record for the generator
    (`st_identity`) is LT7 in the
    [likeness open topics](../../2026-12-11-likeness-open-topics.md). It is
    written at derivative publication and never into originals, so
    preparation speed work must keep the padded 944x1104 prepared image.
- **Preparation performance pass closed (user decision).** Keep current
  FAST, LEAN and FULL behavior and machine settings. The byte-preserving
  changes improved single-worker time on the sample but did not improve
  four-worker wall time. Further intake tuning is separate and not
  required before L3; the old-engine review stays in this close-out. See the
  [preparation measurements](../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md#preparation-and-overlay-cleanup-dec-14-15).
- **Done: the `Sovereign Females 2026-12-09` superset run.** The first
  attempt stopped at preflight on 44 cross-identity duplicates. The user
  merged the fragmented identities in the superset input. Then
  `sovereign-females-20261210-02` completed with every step at exit 0:
  81 identities, 3,686 photos, 14 green A15 moves, and 5 `nonTrusted`
  photos from unformed folders (the open decision above). Results are in
  the [verification reruns](../../../analysis/likeness-runs/2026-12-10-verification-reruns.md).
  Browser acceptance is the user's step.

### L2 old-engine follow-through

The Dec 15 clarification keeps this review in L2, separate from intake
performance tuning. Resolve the remaining L2 dependencies before moving
on to cast; keep replacements that need cast or daily-intake rules under
their existing L3 or L4 owners. Browser acceptance is a separate gate.

Read-only review at `7762c70777`: traced SIMPLE rebase and selected named
publication, the ordinary intake hold/release boundary, preparation
rendering and verification, Gallery/Review consumers, and the remaining
legacy launchers. No runtime, policy or library changes in this review.

| What remains | Disposition |
| --- | --- |
| **C8: automatic family association and appearance subgroups.** No subgroup records or group assignments were found in the five retained performance catalogues; four of those catalogues did contain generated family associations. | Dec 15: the user selected complete removal of both features. Rebase, named/ordinary intake, action/undo snapshots, schemas, Gallery, Review, and recap no longer model or publish the retired fields. The [processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership) defines the cutover. |
| **C16/C17: old entry points and surviving tools.** The whole-library `clean-rebase`, `rebase-flow`, `lean-continue` and red-release entry points are gone. The explicit `library-legacy` wrapper (`library_sync.py`) could still call whole-folder `likeness seed`, crop and Junk. `reference_report.py` had no callers. | **Dec 15, user decision: retire the old engine completely, including the readers of its history.** The old Production library will be deleted and rebuilt by the current engine; original source photos remain inputs and are never pruned. Removed (tests and `bin\check.cmd` pass): the 15 group (c) `likeness` movers below; `likeness-artists` and `likeness_artists.py`; `library-legacy` and `library_sync.py`; the rebase manifest (`rebase_manifest.py`, `bin\rebase-manifest.cmd`); `reference_report.py`; the `with_configured_anchors` migration, so `likeness.anchors` and `likeness.keepPhoto` in `workspaces.json` are now unread; the old-receipt fallbacks in `normal_recap`; and `rebase-recap.cmd`'s `RUN-DIR` mode (SIMPLE receipts only). The old `identity` helper now takes no `st` anchors. Kept: group (a) read-only tools, group (b) `promote`/`rename` and Angel pairing for L3, `preparation_history_bundle.py`, and the current final-audit code. Follow-up Dec 15: the always-empty `configuredAnchorPeople` receipt field is removed; photo names now follow the `z_` person, not the character folder ([cast slice 3](../superseded-library/likeness-cast-and-rebuild.md#proposed-fresh-build-slices-not-clone-rebase-instructions), pulled forward by user decision and inert for the `z_`-less Most Wanted runs), and publication now writes a missing `z_` file from the folder name once. Proof (Dec 15, `mw-l2-20261215-02` against `mw-l2-20261215-01`, same command): all six perf steps passed (preview 472 s, apply 272 s); the 1,207 library and 4,656 report images match in placement and bytes; with person IDs mapped by folder, the catalogues differ only in recorded times; each of the 10 identity folders gained exactly one `z_` file. Retired debt (Dec 15): `rebase_recap._file_verification` (the recap tests now fail on any image read instead), the test-only `named_intake.mark`, `likeness.py`'s unused `SETTINGS`/`kind_of` re-exports, the final-audit sentence about the retired settlement rule, and the stale reconciliation paragraph in `original-photos.md`. Debt still open: none from this slice (the items below are retired). Saved SIMPLE recaps from earlier runs report stale on `--check` because the recap code changed; unreachable artist branches remain in `likeness diagnostics`/`index` (retired below). Retired Dec 15 (user decisions on debt Q5/Q6): the `likeness.py` Artists-only branches that only the removed `likeness-artists` launcher reached (artist centring and mean fallback, `artists-diagnostics`/`artists_index` names, the move "kept apart" guard and the `new_home` re-export; the Artists category, its gallery and preparation stay); the `crosscheck`, `loosen`, `rename` (Review's rename action is the supported path) and `names` subcommands; the old move executor (`execute`, `Move`, `record_history`, the `likeness_moves.json` reader and the `require_legacy_moves`/`require_moves` guards); and the no-op `workspaces.json` `likeness` reads (`likeness.different` in `person_rename`, `cfg["likeness"]` overrides in `policy.effective_settings`). Kept for L3: `index`, `profile`, `who`, `promote` and Overview's Angel pairing; kept as current read-only reports: `scan`, `audit-core`, `calibrate`, `diagnostics`, `policy`, `compare`, `like`. Retired Dec 15 (user decision "remove_and_rename"): the final audit's always-zero/empty settlement leftovers (per pass `releasedCount`, `released`, `movedCount`, `movedPhotoIds`, `newIdentities`, `singlePhotoReductions`, `releasedPhotoIds`, `converged`, `releasedInPasses`; report `settleReleasedCount`/`settleMovedCount`; the recap's released/moved/new-identity columns), and the step is renamed from `settle` to `finalAudit` in receipts, reports, schema, code and current docs (`didNotSettle` is now `flaggedMembers`, `settleDidNotSettleCount` is now `finalAuditFlaggedCount`, the person `settleWarning` is now `finalAuditWarning`), with no reader for old `settle` receipts. Gallery-maintenance action settlement (`--settle-actions`) is a different concept and keeps its name. Retired Dec 15 (user decision "kill those anchors"): the catalogue's `identityAnchors` field, removed from the schema so a person record that still carries it is rejected (no compatibility shim, as old catalogues are sunset); the Review pin/unpin button and its `anchor-added`/`anchor-removed` actions and undo; anchor seeding of cores; anchor ownership in rebase exact-alias, same-ID and collision decisions; anchor protection in junk, maintenance, merges and reclaims; and anchor evidence in import, recaps, Overview, Review and Sandbox copying. The rebase-to-admission row key `identityAnchor` is now `trustedSource`, and admission refuses a row whose value disagrees with the trusted source inventory. Trusted folders, `x_` cast markers, workflow-selected photos, per-photo and per-person `protected` flags and rejections still protect as before; the likeness suite (1,013 tests, 1 expected failure), the affected art modules, `validate_data.py` and `bin\check.cmd` pass. Proof for the anchor, final-audit and old-tool retirements (Dec 15, `mw-l2-20261215-03` against `mw-l2-20261215-02`, same input and options except 3 preparation workers because only 10.5 GiB was free for the 4-worker preflight, so timings are not comparable): all six perf steps passed (preview 495 s, apply 268 s); the 1,207 library and 4,656 report images and the 11 retained-set groups match in placement and bytes; with person IDs mapped by folder, the catalogues differ only by the 10 removed empty `identityAnchors` lists; the run's receipts carry `finalAudit*` and `trustedSource` keys and no `settle*` or `identityAnchor` keys; and each of the 10 identity folders has one `z_` file. Saved SIMPLE recaps of earlier runs that report stale on `--check` are sunset with those runs and are not refreshed (user decision Dec 15). Proof (Dec 15, `mw-l2-20261215-01` against `mw-c8-20261215-01`, same input, `females-v1`, 4 workers, lean): all six perf steps passed (preview 461 s, apply 253 s); the 1,207 library and 4,656 report images match in placement and bytes; with person IDs mapped one-to-one, the catalogues differ only in run IDs and recorded times. The three configured Angelica photos belong to the Model Angelica Vale, who has no identity anchors in any of the six retained Combined/Superset catalogues built with the migration in place, so the migration never applied there. Dec 15 trace: `likeness.keepPhoto` is read only by the old [`likeness photos`](../../../../tools/art/likeness.py#L1939) Prime picker, whose `--apply` rewrites Angel picks (and Sister picks with `--sisters`) in `workspaces.json`, and by the standalone manifest. The three `likeness.anchors` Angelica IDs are [migrated as legacy anchors](../../../../tools/art/likeness_library/metadata.py#L227), but every photo in a trusted cast folder is already an anchor, so they add nothing there. Neither is read by placement; workflow-selected photos are protected on their own. Dec 15 inventory of the 30 `likeness.py` subcommands: (a) read-only or `z_` profile tools: `scan`, `audit-core`, `calibrate`, `diagnostics`, `policy`, `compare`, `like`, `crosscheck`, `crops`, `loosen`, `names`, `index`, `profile`, `who`; (b) cast features L3 must rebuild: `promote`, `rename` and Overview's Angel pairing suggestions (the only live user of the old render-blended `identity` helper); (c) old-engine movers that predate the shared rebase/intake engine: `folder`, `clean`, `retire`, `pullback`, `review`, `seed`, `undo`, `junk`, `crop`, `artists`, `group`, `retire-empty`, `archive-list`, `photos`, which `library-legacy` chains. |
| **Preparation writers versus readers.** [Current rendering](../../../../tools/art/image_preparation.py#L471) has pre-v23 folder-key and padding branches even though the writer selects v23. The [validator](../../../../tools/art/image_preparation.py#L894) still verifies saved older manifests, including for the [history bundle](../../../../tools/art/preparation_history_bundle.py#L204). [The experimental-named sequence](../../../../tools/art/intake_library/pipeline.py#L325) is active v23 cleanup and is also used by the benchmark; FULL denoise/tone are current, non-selected diagnostic comparisons. | L2 cleanup candidate: narrow the writer to v23 without removing history readers. Treat the sequence name as misleading, not evidence that the code can be deleted. Keep icon/text/overlay removal, the selected 944x1104 output, verification, and FAST/LEAN/FULL behavior. Keep the FULL comparisons unless separately approved for retirement. **Dec 15 attempt reverted:** 32 of the 203 preparation tests patch `CURRENT` to older recipes so the old writer branches generate the older manifests that the reader tests verify. Narrowing the writer first needs those manifests frozen as recorded fixtures. That is test-infrastructure work with no runtime or speed benefit (the branches are constant-false at v23), so it is kept as tooling debt rather than an L2 exit item. **Superseded Dec 15 by the full-retirement decision:** recipes v1-v22 are removed (`intake_library/legacy.py`, the pre-sequence validation branch, legacy folder naming and padding, the unused v16 `pipeline.processing_candidates`, and the missing-`sourceScope` fallbacks in preparation provenance). Reports from older recipes are now refused with "rebuild this run with the current recipe". Tests run against the real v23 instead of patching `CURRENT`. A model-free capture of FULL, LEAN and FAST runs (113 output images, manifests and report pages, including icon, overlay and border cases) hashes identically before and after. |
| **Live replacements, not dead code.** `castAdmission` still governs Sisters/Angels paths even though legacy seed release is off by default. [Ordinary intake](../../../../tools/art/likeness_library/normal_import.py#L789) can still rescore existing tiny Potentials with arrivals (`intakeReleasePotentialMaxPhotos: 1`), contrary to the no-sweep target. This is separate from selected named intake. | L3/C14 replaces cast gates only with the approved Model-like rules and marker/clone safeguards. L4/C13 resolves the ordinary-intake sweep and proves rebuild/intake equivalence. Neither is a deletion-only L2 change. |

Do not treat this inventory as removal or acceptance. Each approved
removal needs a caller check and tests for preserved evidence and guards.
Keep the Workflow V2 metadata draft separate:
[LT7](../../2026-12-11-likeness-open-topics.md#workflow-coordination) proposes
metadata on published derivatives later, not on originals or the
preparation artifacts reviewed here.

**C8 acceptance order (Dec 15):** A one-photo browser fixture confirmed that
Review still displays and searches saved protected-core rival scores, the
photo loads, and Review and Overview have no retired links. The manual
fictional relationship editor remains linked. This is not a real-library
placement check. Use a small isolated comparison first; do not start a full
Universe series until C8 is ready for acceptance. Compare photo IDs, owner
and location, voter/protection state, rejections, and rival/conflict values.
Expect no generated family surnames, subgroup fields, or retired pages in
new output. Leave existing Universes and receipts untouched.

**C8 small comparison (Dec 15, `mw-c8-20261215-01` against
`mw-perf-20261214-02`):** The run used the same Most Wanted 2026-12-08 input,
`females-v1` centering, 4 workers and the lean profile. All six perf steps
passed (preview 460 s, apply 254 s). The 1,207 library images matched in
placement and bytes, and all 4,656 report image paths matched. The 243-photo
and 10-person catalogues matched field by field: membership, voter evidence,
protection, anchors and actions. The only change was the removed
`groupId: null`. The rival, core-diagnostic and unrelated-people sections of
`finalComparison` matched, and only the retired family evidence was gone.
New output has no subgroup or family pages. One report thumbnail
(`models_zara_lane_9.jpg`) shows a different photo. That slot shows the pinned
workflow photo, and it now shows the user's updated Draknoxa pick
(`…935791` instead of `…908784`), so this is not a C8 regression. The
retained Combined and Superset Universes already place all 21 Sister/Angel
picks in their `x_`-marked person's Gallery. The larger acceptance run is
still pending.

**L2 large acceptance run (Dec 15, `sovereign-females-l2-20261215-01`
against `sovereign-females-perf-20261214-02`, revision `2d7ba71363`):**
Same `Sovereign Females 2026-12-09` superset input (81 identities), the
`females-v1` centering reference, 4 workers and the lean profile. All six
perf steps passed:

| Step | Baseline | New run |
| --- | ---: | ---: |
| Preview | 3,835 s | 3,672 s |
| Apply | 3,539 s | 3,398 s |
| Receipt check | | 75 s |
| Gallery check | | 228 s |

- **Library images:** 17,845 of 17,845 match in placement and bytes.
- **Retained-set groups:** 75 of 75 are equal.
- **Report images:** 48,604 match by path. 11 differ in bytes, all `_9.jpg`
  thumbnails on the Gallery page of `x_`-marked Sisters and Angels. The
  Gallery page shows the workflow pick first, so the user's updated
  `workspaces.json` picks shift slot 9. This is not a placement change.
- **Receipts:** they carry `finalAudit*` and `trustedSource` keys, with no
  `settle*`, `didNotSettle` or `identityAnchor` keys.
- **`z_` files:** 81, one per identity folder.
- **Picks:** all 21 Sister and Angel workflow picks are in the Models
  Gallery of the person whose `x_` marker names that character.
- **Catalogue:** with person IDs mapped by folder and recorded times
  ignored, the 81 people and 3,641 photos differ only by the retired
  features: 3,636 photo memberships lost `groupId` (C8 subgroups), 81 people
  lost `identityAnchors` (anchors), and 4 people lost `family` (C8 family
  naming). The two people who had a generated family surname now keep their
  folder names (Rosalie Nextra, not Rosalie Volt; Nazanin Kavari, not
  Nazanin Milan).

**Not checked:** browser or human acceptance. Browser acceptance is the
user's step.

## Step-back log

| Date | Milestone | Result | Decision |
| --- | --- | --- | --- |
| Dec 8 | Before L1 | Protection, C1-C3, C5, C17, rival-review placement and layout A done and run-verified (`mw-20261208-01`); cast and rebuild designed only | Likeness milestones L1-L5 in this order (inside spine milestone M1); consolidate here, then hand off L1 |
| Dec 15 | L2 clean-out | `sovereign-females-l2-20261215-01` passed all six acceptance steps; 17,845 library images match placement and bytes, 75 retained-set groups match, and all 21 Sister/Angel picks land in their marked persons' Model Galleries. Full comparison is recorded above. | Close L2 and enter L3. Keep the 11 thumbnail-byte differences and unchanged user picks explained; browser/human acceptance remains with the user. L3 has no full cast apply yet; finish cast-rule retirement and identity-transfer work before the combined Universe acceptance. |
| Dec 16 | L3 cast marker publication | Fixture CLI preview, apply, check and recovery passed for a new marked cast identity. Changing a marker or the resolving kit after preview blocks apply; recovery restores the photos, source markers and catalogue. | Keep IU22 open for remaining cast-rule retirement, identity transfers and combined Universe acceptance. This fixture is not a Universe or browser acceptance run. |
| Dec 16 | L3 cast receiving lock | Removed the run-wide lock from CLI, planning and new receipts. Fixture coverage retains cast receiving and rival visibility, with quality, rejection and non-voting guards unchanged. | Remaining cast-only routing and admission rules still need retirement under IU22. |
| Dec 16 | L3 cast Gallery policy switch | Removed `galleryAdmissionEnabled` from the default policy, schema and runtime. The current score, independent support and publication safeguards still apply. | Remaining `castAdmission` behavior is separate IU22 work; automatic slot inference retired below. |
| Dec 16 | L3 automatic slot inference | Removed visual-evidence-based name-to-slot selection from selected named intake and normal rebase, including its pre-binding assessment helpers and receipt/checkpoint evidence. Unmarked names are no longer visually rebound; ordinary bindings and the remaining conflict gates apply. Explicit marker targets and selected-recovery `--cast-slot` remain. Fixture tests cover explicit slot routing and preserve duplicate-copy holds. | Next: retire remaining `cast_route` and cast-specific admission behavior; keep identity, rejection, protection and publication safeguards. |
| Dec 17 | L3 rebase slot override retired | Removed `--cast-slot` and its bound choice receipt field from SIMPLE rebase. Existing cast folders bind only through a verified person-name match; the rebase does not let the operator directly assign a named source to a slot. The `x_` marker forms a new identity and still refuses an occupied character. The separately scoped selected named-recovery `--cast-slot` remains. Focused integration tests assert the rebase boundary and selected-recovery behavior. | No direct-slot rebase path remains; continue to the combined Universe acceptance. |
| Dec 16 | L3 normal admission always on | Removed the older intake/rebase fallback selected by omitting `castAdmission`. Existing collision, face-quality, frozen-core and audit behavior remains in place. The residual cast thresholds are required while those gates still consume them; missing settings fail validation. Library validation ran 1,462 tests with one expected failure and one skip; routine checks and 26 isolated validator mutations passed. | IU22 owns shared photo routing and the replacement fragmentation gate below. No Universe run. |
| Dec 16 | L3 shared rival screen | Replaced the cast-only check in both named paths. Fixtures distinguish one independent rival vote from missing or aliased evidence, leave unformed sources staged, bind `NAME=NEW` to replay, and distinguish exact complete reclaim from partial or resemblance-only moves. | IU22 still owns shared photo routing and identity transfers. No Universe run. |
| Dec 17 | L3 [Most Wanted control](../../../analysis/likeness-runs/README.md#dec-17-most-wanted-control) | Fresh ordinary trusted rebase matched L2 decisions and image bytes. This did not exercise existing rivals or cast markers. | IU22: review the broader new-name stop separately from shared photo placement before further retirement. Combined acceptance remains open. |
| Dec 17 | L3 identity conflict stops retired | User decision: retire, do not keep, legacy-shaped gates; untrusted gates are rebuilt in L4 from the new process. Removed the Dec 16 all-category rival screen and the old cast-only check it replaced, with the coupled exact-reclaim exemption, empty-scaffold `NEW` exception and the `NEW` acknowledgments added to eight older fixtures, which now pass unchanged from L2. The four affected test modules (468 tests) pass. | L3 sorting agreed: retire `cast_route` and its cast-only ordering, priority, witness, close-pair and nonvoting-Gallery behavior, then `castAdmission`, recording old thresholds in the [legacy rules reference](../../../design/likeness-legacy-rules.md) as L4 input; fence ordinary untrusted Model intake for L4; no automatic untrusted route into a fixed slot. No Universe run. |
| Dec 17 | L3 [Most Wanted after rival-stop retirement](../../../analysis/likeness-runs/README.md#dec-17-most-wanted-after-rival-stop-retirement) | Fresh `mw-l3-20261217-02` passed all six checks and matched L2 on placement, image bytes, and trusted decisions. | Checkpoint before further cast-rule retirement. This proves ordinary trusted rebase parity, not a cast or existing-rival exercise. Combined acceptance remains open. |
| Dec 17 | L3 cast admission retired (option B) | User decision B: Sisters and Angels route like Models; thresholds tuned later; low scorers stay in their Sister folder; untrusted look-alikes can reach cast until L4; Model Gallery members can move up. Supersedes the "no automatic untrusted route into a fixed slot" note above. Removed `cast_route`, its first pass and modes, the `castAdmission` policy, schema and catalogue evidence and viewer panels. Cast receives under the Models lower rule; a red-released cast photo routes like a Model; publication needs a recorded normal admission. Stale rejection metadata stays a terminal hold. Removal (3a) and routing (3b) were merged: shared fixtures use a cast identity. | [`mw-l3-20261217-03`](../../../analysis/likeness-runs/README.md#dec-17-most-wanted-after-cast-admission-retirement) matched L2 (non-cast parity only); the combined Most Wanted + Sisters + Angels Universe remains cast acceptance. |
| Dec 17 | L3 legacy trusted route retired | The pre-Dec 9 trusted assessment route (`band_only=False`) was unreachable: fresh rebase and selected named intake both use `two_pass_band_assessment`, and `mw-l3-20261217-03` receipts hold only band statuses. Deleted it with its orange rival margin, rival Review route, same-source singleton and lower-category release helpers, and the `trustedCoreConflict` evidence (catalogue key, schema, recap, native Gallery and Review notice). Rival evidence is B2 `trustedRivalFlag` and A15 `trustedRivalMove`; lost voters and disconnected cores still block. Ten legacy-only tests were deleted and the rest converted; 979 likeness tests pass. Sunset Dec 8 Universe catalogues no longer validate (`trustedCoreConflict`). | No rerun: removed code was not executed by the current path. Remaining L3: unused cast `categoryPolicies` keys, whole-identity actions, RA2o archiving, combined Universe. |
| Dec 17 | L3 identity transfer | User decisions: demotion uses the policy usable-photo ranges, CLI first, workflow photos re-point with undo, and `likeness promote` is retired in the same slice. Added `likeness.cmd transfer` (`--promote --to`, `--demote`, `--swap`, `--undo`). One `person-transferred` batch moves whole trees with a backup and exact undo. `x_` markers stay with their slot, `z_` histories travel and gain a dated line, and retained preparation sets follow their photos through a journal, because every rebased person has them; owners with historical or unowned files are held. Shared roots re-point the workflow photo, eligible Sandboxes rewrite local selections, and other roots only report. Ten fixture tests plus the affected suites pass (140 tests), and a read-only preview on `mw-l3-20261217-03` planned 23 retained-set moves. | No apply on a real library; the shared re-point is mock-tested only. Remaining L3: RA2o archiving and the combined Universe. |
| Dec 17 | L3 cast draft archived (RA2o) | Moved the draft's current rules into the current state's [cast identities](../../../design/likeness-processing.md#cast-identities) section, checked against `cast_markers.validate` (which also stops on a marker without incoming photos and on more than one `z_`), `originals.person_prefix` and the transfer CLI. Corrected the future state's stale "not implemented" and "open marker contract" text, resolved concern C14 in code, and archived the draft with a record. Slice 4 stays open topic LT3. The cast `categoryPolicies` keys were already traced as live safeguards, so no unused keys remain. | L3 now needs only the combined Universe acceptance. |
| Dec 17 | L3 combined cast preview | Created reset-only Universe `mw-cast-l3-20261217-01` from `Combined 2026-12-10`; check verified 1,964 photos/42 markers; source untouched. LEAN/`females-v1` with matching local models; defaults 4 workers/8 threads; measured 1,999.1s (prep 1,830.0s; measurement 141.8s). 21 `x_` markers kit-bound (11 Angels, 10 Sisters); 29 identities (7 Models, 1 Prospect). | 1,964 rows; zero blocking collisions, archives or junk. 1,841 supported; 60 named-Gallery nonvoting; 59 Review; one green-rival move Angelica Vale -> Models/Fia Hadley; three Katia Duvanti files held (2 usable <3, normalization only). Audit: 113 orange report-only flags; 1,841 protected IDs, zero lost/core diagnostics; one pass. Apply-only viewer duration unavailable as expected. Preview only; no placements/catalogue/cache/source changes; awaiting review. | The combined cast acceptance remains open pending review and, if approved, exact-preview apply/check and installed acceptance. |
| Dec 18 | L3 combined cast apply and installed check | Applied the exact approved preview to reset-only `mw-cast-l3-20261217-01`; 1,964 source rows/destinations and the installed check passed. Timing, audit and browser evidence are in the [run report](../../../analysis/likeness-runs/2026-12-18-mw-cast-l3-applied.md). | Step-back and human identity/crop acceptance remain open. Three held Katia photos remain physically in `Various`/Gallery but are absent from the Review snapshot; 532 report-asset mismatch warnings remain preserved and unexplained. |
| Dec 18 | L3 step-back review | Read-only trace of the 532 warnings: Overview runs before Review writes the shared thumbnails, and one message covers both missing and differing targets. All 532 now exist, match the final manifest and Overview's embedded bytes. Found 258 Overview Markdown JPEGs duplicating cached chest thumbnails. User accepted the Sister/Angel assignments and image moves. | Warnings explained; no asset loss. Katia Review-snapshot gap open. User priority: reduce report duplication, file copying and disk use before the full-size People/Females run and before L4. |
| Dec 20 | L3 performance/storage step-back | Eight cleaned-input LEAN runs completed with all checks passing. The Dec 19 report records timing and storage; the copy reduction is measured, but the historical comparison is not inode-aware and does not establish exact physical savings or a general speedup. | The full-size timing gate is complete. Keep the Katia Review-snapshot gap open. Park finer timing, repeated measurement, Gallery-check work, nonlinear publication and retained-storage questions; do not rerun or retire a Universe without separate authorization. |
| Dec 21 | L3 performance diagnostics | Added optional receipt timings for selected-source hashing, cache hits/misses, inference, model loading, current measurement-proof hashing, Gallery assessment and release binding. Focused fixture tests pass; no Universe was run and no new full-run timing is claimed. The isolated Gallery check passed three times with an unchanged fixture tree. The existing Sovereign Females apply log attributes about 711 s to publishing 32,466 staged files, not folder retirement. | Instrumentation preserves freshness and preview/apply parity and does not change processing behavior. The Gallery fixture is too small to explain installed timing; staged-file per-type costs and actual new receipt timings remain open. A Universe run requires separate authorization. Katia Review-snapshot gap and comprehensive browser/human acceptance remain open. |

## Staying on track

- One canonical rule and one shared implementation for each decision. A
  new case first gets a failing example and an explicit disposition; do not
  add a new gate, numeric threshold, retry or parallel engine just to make
  a preview pass. Use the user's delegated recommendations within the
  agreed flow; escalate choices outside that authority or changes to
  protected data and human acceptance.
- Review current other-machine work and dirty changes before editing shared
  files; preserve existing receipts, source photos and concurrent edits.
  A stopped preview is not an accepted result.
- Do not create another active queue. The spine holds the task IDs and
  Queue focus; this plan supplies their order and exits; the design explains
  the system; the processing contract owns selected rules.
- No Production writes, source pruning, or weakening of the publication
  block or the rejection, cast, core and photo-protection safeguards.

## Older documents and retirement

| Document | Role now | Why it remains |
| --- | --- | --- |
| [Art tools structure](../../2026-10-20-art-tools-structure.md) | E4 and broader tooling backlog | E4 and other extraction tasks remain open beyond this likeness slice. |

The former [scope-test](../superseded-library/2026-11-12-member-refinement-scope-test.md)
and [SIMPLE-review](../superseded-library/2026-11-16-simple-review-and-tuning.md)
documents are historical records, not parallel current plans. Their surviving
work remains in existing owners:
RA2j for profile integration, transaction/recovery, safe experimental
isolation and later utility/dormant-code classification; RA2d for independent
evaluation and human acceptance (both moved to open topics LT1 on Dec 16,
with the OST items; RA2b/RA2c were dropped); T29/T30 for comparable performance; and RA2o
for documentation reconciliation. Scoped red/orange override runs and
old release/settlement instructions are not current normal-flow rules.
Preserve their raw requests, receipts and links; moving the records does not
complete their surviving work.

RA2o continues to inventory each remaining candidate, transfer every live
request and owner, retain source/evidence, fix incoming links and generated
readers, and follow the [archive guide](../../../guidelines/ARCHIVE-GUIDE.md)
before an individual move. An archive is history, not deletion or
completion.

**Dec 16 retirement schedule (user direction: archive superseded documents
along the way, not only at the end).** Open-task counts are from a Dec 16
checkbox count; each task gets its own disposition in the archived plan's
Dec 16 archive record before the move.

| Milestone | Documents | Open tasks | Why |
| --- | --- | ---: | --- |
| L3 | [Family naming](../superseded-library/2026-10-22-identity-family-naming.md) | 7 | **Archived Dec 16.** Family surnames and look-alike links retired in L2 (C8); name history now follows `z_` and the explicit L3 identity-transfer actions |
| L3 | [Cast-seeded rebase](../superseded-library/2026-10-23-cast-seeded-library-rebase.md) | 8 | **Archived Dec 16.** Cast-only seeding and the old clean-rebase engine retired in L2 (C16); trusted cast now follows the Model rules and `x_` markers |
| L3 | [Engine acceptance](../superseded-library/2026-10-22-likeness-engine-acceptance.md) | 23 | **Archived Dec 16.** Its Production clean-rebase manifest, released-cast and refinement scenarios belong to the retired engine; Production is rebuilt from scratch (L5) |
| L3 | [Earlier reassessment](../superseded-library/2026-11-09-likeness-process-reassessment.md) and [phase sheets](../superseded-library/likeness_process/README.md) | 6 | **Archived Dec 16.** Superseded by the future state and L1-L5; OST series experiments go to open topics or are dropped |
| L3 | [Cast markers and rebuild](../superseded-library/likeness-cast-and-rebuild.md) (design draft) | 0 | **Archived Dec 17.** Current rules moved to the current state's [cast identities](../../../design/likeness-processing.md#cast-identities); workflow photos by id is open topic LT3 |
| L4 | [Intake performance](../superseded-library/2026-10-28-intake-performance.md) | 14 | **Archived Dec 16.** T15 and T17 moved to the L4 exit; optional speed-ups moved to the [ideas folder](../../ideas/README.md) |
| L5 | [Universe plan](../superseded-library/2026-11-22-identity-universe-sandbox.md), [library layout](../superseded-library/2026-11-02-library-layout.md), [storage](../superseded-library/2026-10-28-storage-operations-and-retention.md), [image intake preparation](../superseded-library/2026-10-23-image-intake-preparation.md), [Gallery/Review layout](../superseded-library/2026-10-22-gallery-review-layout.md), [Review actions](../superseded-library/2026-10-22-review-actions.md), [library upkeep](../superseded-library/2026-10-22-library-upkeep.md) | 117 | **Archived Dec 16** (brought forward from L5). Live tasks moved to spine IU22 (L3) and IU23 (L5); improvements moved to the [ideas folder](../../ideas/README.md); the rest dropped |

The [legacy rules reference](../../../design/likeness-legacy-rules.md) stays as a
deliberate reference until the untrusted-photo plan (open topics LT1)
replaces it. Outside likeness, the Artists-reset and face-analysis plans were
also archived Dec 16 (their tasks moved to the [ideas folder](../../ideas/README.md));
the roadmap, tooling, art tools, spelling, ComfyUI and art base sets plans are
not in this schedule.

### New tool and cutover coverage

Withdrawn Dec 4. The earlier coverage of the user's new-tool requests is in
Git history at `0cafba38d`; its owners are now mapped in the
[concern and task map](#concern-and-task-map).

### Dec 2 cleanup progress and remaining scope

- Archived the obsolete CLI proposal and the scope-test and SIMPLE-review
  sequences. Their owners are recorded above and in the
  [archive index](../README.md).
- Archived the older tidy/classification plan after transferring its two
  remaining tasks to spine TC1 and TC2. The former still needs user-led
  classification; the latter remains conditional on a demonstrated Prime
  fidelity need. Neither is in Queue focus.
- Retained the Artist plan for its separate crosscheck and crop acceptance,
  the face-analysis plan for labelled evidence and separately gated model
  evaluation, and the broader tooling/structure plans for independent debt.
  Their presence does not activate that work.
- Full-read reconciliation also retained the intake-preparation and earlier
  reassessment plans for their separate preparation work, source records and
  evidence; neither is a competing execution sequence. The family/naming and
  likeness-engine plans retain their independent acceptance and correction
  work, with old automatic-refinement and singleton-release instructions
  marked historical where they conflict with the current design.
- The 23 remaining top-level plans have now been read, including the manual
  and rendering source sections, and indexed. The Gallery, cast, storage,
  performance, layout, universe and execution-spine audits retain their
  independent open owners and mark conflicting historical sequences. This
  is not a claim that every external source and cross-owner dependency has
  been independently reverified or every remaining task accepted as a
  current feature. RA2o owns further reconciliation; do not archive files
  from counts alone.
  The supporting likeness phase sheets were also read; their old execution
  and appearance-layout proposals remain historical where they conflict
  with this delivery path.
  The earlier 30 feedback notes are on the other machine; this machine's
  three filed notes and the legacy universe-comparison note are retained.
  The trusted-grouping source is preserved verbatim below and also in its
  [discussion draft](../../../art/trusted-identity-grouping-reassessment.md#feedback-log-original-text);
  both match this machine's archived source after newline normalization.
  Its requests map as follows, without implying implementation or acceptance:
  - Trusted-folder assertion, variations, errors, protection across intake
    and rebase, protected cast and loose-gallery processing: design step 1,
    delivery steps 1-3 and IU19/IU12/RA2j. Exact reference reliability,
    mistaken-photo handling and category limits remain design decisions.
  - Low-scoring photos, avoiding excess Review and possible orange appearance
    groups under one identity: design step 1 and delivery steps 1 and 3;
    group representation, naming, viewer treatment and category boundaries
    remain unresolved with N12/N13 and the gallery owner. No new physical
    folder convention or threshold is approved by the source.
  - Identify fragmentation steps, compare existing capabilities and
    challenges, and reconsider counterproductive gates: IU10/RA2d and the
    likeness slice of E4, feeding delivery steps 1-2 and RA2o's legacy
    classification. Existing experiments are evidence, not proof of the new
    flow; no automatic removal is authorized by this filing.
  - Unnamed clustering, generated names and resemblance-based surnames:
    IU12/RA2j for the shared engine, N12/N13 and family-naming owners for
    name continuity and surname interaction. Naming must not weaken trusted
    protection or turn resemblance into identity evidence.
- The historical directed-reformation-05 viewer is unavailable at its
  recorded repository report path on this machine. Its reference is retained
  as historical evidence, not proof the report is currently accessible.

## Primary user source

<!-- markdownlint-disable MD013 -->
```text
I want to make sure those 5 steps are clearly documented in a way where we can work on them and if that's a brand new docs/plan and we sunset and archive older plans - that'll be the best way to stay on track.  Having the plans spread across many documents may or may not be working well.

As you can see we've been going in circles for a few weeks and that's why we are where we are - the plans diverged, we got off track, added complexity, did learn a lot, but now the work is fragmented in plans all over the place and it's not a concise and easy to follow step-by-step plan and the design document should have more details that ended up in plans.  I think that's a big miss in all our work - needing docs/design for specific and key pieces.

I do think we need to update other documents and ensure that the older path work is closed out and we don't confuse things when skip-scanning documents and finding older plans or design or requirements that no longer should be followed.  Moving larger plans to _archive and pulling out active tasks for other work is better than leaving stuff to confuse us later.  That's why there are so many open plans that are unfinished over the last 3 weeks or more!  I am really concerned about how many open tasks are invalid now!  As long as the design is set and clear - we should take a few minutes to come through the existing docs/plans and decide to remove items and close them out or _archive the plan and pull active tasks to a new plan that is more concise if it's not related to this work.  plans that are co-mingled work on different things is an issue.  But there are good items in docs/plans we do need to do.  So, I really need your best and iterative help on fixing them.  I give you full authority to go through them, read the approach to archiving and maintaining docs/plans and feedback docs - as those are also not _archived properly as well.  Major documentation clean-up task for you.
```

<!-- markdownlint-enable MD013 -->

### Trusted-folder and grouping source

Source: `feedback\_archive\identity-and-matching\protected_and_groupings.md`.
Preserved exactly below; the original remains in the machine-local archive.
The decisions and unresolved coverage are recorded above, not inferred from
this historical request alone.

<!-- markdownlint-disable MD013 MD009 -->
````text
I want to know what we have learned through all the experiments and observations we did regarding the last set of changes.  I am thinking that we have a few options on how to achieve what I am wanting, but want to know first what you have observed.

## Various/"named folder" processing

Ultimately, what I am thinking is as follows:

- When sending in a trusted and named folder, I am asserting that the folder properly represents the identity of that person.
- There may be images in there of different views of that same person, but they are all still representations of that person's identity.
- There is a slight possiblity that I may have an erroneous image in the folder, but the majority should still correctly represent the person's identity.
- Therefore, when processing the images I would want them to be treated as representations of the same person's identity, even if there are slight variations or occasional errors among the images.
- If they score lower I'd still like them to be associated to the identity.
- If there are groups of them that want to form as orange scored clusters, maybe we need to consider keeping them in a Groups/named group folder unstead of a new identity.  But only after we consider that we cannot keep them as either green or yellow.
- Grouped folders would behave like a standard identity and we could name them something like "Group 1", "Group 2", and figure out a convention that makes sense - those details can come later on.
- I do not want refinement/release processing to break up trusted and named folders that represent a person's identity - only release the truly erroneous images.
- I don't want a lot of things to end up in Review - so the rules should lean on keeping things in the gallery that are green/yellow and forming groups of orange anything truly red can be in Review or released based on release rules.
- I'd also want this to apply to daily intake processing or any future rebase for a protected/trusted named folder.  
- We need to protect the images and protect the identity so that they withstand a rebase and intake and are not returned to the general pool when processing either occur.
- This would be same as how we treat Sisters and Angels as protected and only release any unprotected images based on scoring and how the rebase works.
- I may be missing some details - because this is more general requirements and not "rules", so we need to translate them into rules as we figure things out and make sure we don't have gaps.

We need to take a few minutes and analyze all the steps in the existing process and determine the following.

- Based on all the testing, what step or steps are breaking up the core of the identity and causing the fragmentation.  I want to understand that step and how it'll be impacted based on the current rules above.
- How close is the existing process to being able to support this, protected images, protected identities and named group folders - including where we store them under the main identity folder and not put into Prospects, Potentials, Models, etc...
- What challenges might we face in implementing these based on what we have learned.
- Are there steps in the process and or gates we need to re-consider in the process to achieve the outcome of the trusted identity and potential for groups for form within that identity?

## Various/gallery processing.

Given these are unidentified images, we would process them according to the normal rules for gallery intake, scoring, and grouping, ensuring that any protected or trusted identities are maintained and not fragmented during the process.

- Basically, we allow these to cluster and form according to the rules, while ensuring that any protected or trusted identities are not broken up during the process.
- If any images or identities later become protected or trusted, we need to ensure they are appropriately handled and not fragmented during subsequent processing.
- We can assign random names based on the clustering and grouping rules, ensuring that any protected or trusted identities are not disrupted during this process.
- Naming can follow the established naming rules and where a close enough rival exists we adopt the surname of that rival in the process.
- We need to ensure that any naming conventions do not conflict with the protected or trusted status of identities, maintaining consistency and avoiding fragmentation.

I think we have been building towards this the entire time and not things seem more clear, but things might be a mess considering all we have changed so far.

## Summary

I feel like we need to continue to do the end-to-end analysis and ensure that we're starting to remove and reconsider steps in the process that have the opposite effect on what I want to achieve.  Many were put in place to force "errant" images to be automatically removed and new identities for form - but now that I am focused on reclaiming trusted names those rules prove counter productive and are actually the source of fragmentation.  So that's why I am back and wanting to remove those rules.
````
<!-- markdownlint-enable MD013 MD009 -->

### New-tool clarification: original user words

<!-- markdownlint-disable MD013 -->
```text
One question I have is whether we trying to start a brand new tool or whether we're adapting the existing.  I don't care about trying to save the existing pieces or have any legacy aspects - and most importantly I don't want accidentally to pull existing things into the design.  So, what is the recommendation - that part I might have missed.

We need to update the plan so it's clear - and what the tool name will be and how we eliminate all the old pieces or move them away if we choose a new tool with the same name.  So I need a better understanding of that detail called out in the design before we start.  That part needs to be crystal clear from a code level aspect.  Not just cursory.
```
<!-- markdownlint-enable MD013 -->

### Dec 8 core-set follow-up: original user words

Source: Harbor conversation, in response to the C7 reference-set question.
The operation-snapshot direction is selected in the contract and assigned to
C7/L1 and C13/L4; shared-engine implementation and parity remain open.

<!-- markdownlint-disable MD013 -->
`````text
I don't know if I know the delta between then and what the implications are when it comes to ongoing daily intake or other incremental adds of images and how the cores should be working.  Ideally, we would get to a single engine and single set of cores that makes the most send for all scenarios so we don't have things shifting places unexpcetedly or the scores changing incorrectly because we reduced the core along the way.
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 clean-start boundary: original user words

Source: Harbor conversation, clarification of the future-state target.
This keeps Production and retired-run compatibility out of C7/L4 decisions.

<!-- markdownlint-disable MD013 -->
`````text
So - we are in the middle of rebuilding the new approach and we will sunset existing runs and production does not matter as we will rebuild the library from scratch - as noted in our plans.  So, I would not compromise the new approach due to existing production.  We've retired and move things out of the way on purpose, so that approach should be consistent in how we're building the new and sunsetting anything that is not going to be part of the future state appraoch.  That should have been clear in the way we're working things out towards future state.
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 underformed trusted-folder routing: original user selection

Source: Harbor decision form for the L1 routing question.

<!-- markdownlint-disable MD013 -->
`````text
allow_with_recorded_rule
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 core refresh and observability: original user words

Source: Harbor conversation, selecting the one-time affected-identity refresh
and clarifying the final audit and timing evidence.

<!-- markdownlint-disable MD013 -->
`````text
I like the simple "My recommendation is to refresh scores for all members of those affected identities, since their core vectors may have changed, while leaving unrelated identities untouched" approach.  We'll need to ensure all our observability requirements are in place to check timings - but this lines up with my original thought and what I would like to see and addresses both a fresh run with potential rival moves (that may impact cores) and daily intake.  The key is we have just a few places instead of the excessive looping.  And if at the end some other photos drop to red after - the final audit after all moves can flag or identify those but we don't need to take action.  I mentioned this earlier that we're moving away from all the iterative auto-reconcilliation to a point where each run could "defrag" any loose items that exist - but we don't get stuck into the old rules we were using.  That again is trying to find the balance of simple approach, reusing the results of previous steps and not rebuilding things over and over again in a single run.
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 empty source-folder cleanup: original user selection

Source: Harbor decision form for the L1 cleanup question.

<!-- markdownlint-disable MD013 -->
`````text
true
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 settlement and warning-only candidate issues: original user words

Source: Harbor conversation, clarifying settlement retirement and publication.

<!-- markdownlint-disable MD013 -->
`````text
We can retire it - but I would not block publication on any potential issues.  I want to see the runs all the way through to publication along with the audit.  The blocks we had put in place also need to be loosened or just informational or warnings - I thought I clarified that earlier as well in previous dicusion
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 protected-core-conflict review: original user words

Source: Harbor conversation, clarifying final Gallery review and source correction.

<!-- markdownlint-disable MD013 -->
`````text
Yes, I agree and To add to that - what I am doing is reviewing the final gallery and when I see "**Protected core conflict · saved intake evidence; not an identity decision**" I am going looking at the source and manually adjusting the source for the next run in a universe to get my sources clean.
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 protected-core-conflict score display: original user words

Source: Harbor conversation. The user then selected `include_extra`: show
the supplied identity as an extra row when it ranks below fifth.

<!-- markdownlint-disable MD013 -->
`````text
It is somewhat of a repeat of the rivals shown, but what it shows is where my "assigned" score fits into the list.  So, it's fine to have it as the top 5 scores based on what I am seeing.
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 source curation instead of settlement: original user words

Source: Harbor conversation.

<!-- markdownlint-disable MD013 -->
`````text
In short, what I am doing is using the universe to hand-curate the incoming trusted folders where I have some things mixed up so the runs are cleaner and I don't need to automated settlement - that was causing all the issues.  One key reason for this is that the process for me to use the GUI to move things after the fact was not really usable and it's just easier for me to move the source and re-run the entire intake fresh and see if that works better.  Which is what I have done with B:\Sovereign Territories Intake\Most Wanted 2026-12-08 ... I made some changes to that even after the last run again.  Those 11 identities have cross-over and I am manually sorting that out.  The same may be true with the Duvals, Angels and Sisters - but I need to solve the Most Wanted first and then work on the others.
`````
<!-- markdownlint-enable MD013 -->

### Dec 8 overall direction: original user words

Source: Harbor conversation. Adopted: C16 moves from L5 into L2.

<!-- markdownlint-disable MD013 -->
`````text
You can work on the remaining pieces we just discussed in increments.  So let's keep going.  I just want you to be 100% clear on the direction we're taking.  Use the universe work to clean up source directories.  Get the process simplified.  Retire the older engine and all things related to that so it doesn't conflict with our process.  Then we'll work on the plans for how we rebuild production from scratch.  We've made a lot of improvements to get a much more streamlined process and retained the useful aspects of the the "legacy" process while keeping focus on the future-state goals.  So keep on working.
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 trusted rival move and flag: original user words

Source: Harbor conversation, after the Dec 9 run review simulation. Adopted
as the Dec 9 rule in the
[processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership).

<!-- markdownlint-disable MD013 -->
`````text
In looking at the output, I feel like the A15 rule is best for moving as those photos are fine to move.  So a green rival with 0.15+ margin is the safest rule.  So, then what rule to use to flag for reviews afterwards.  Maybe the B2 rule instead of just a "higher rival" - basically, trying to find where there is strong, but not strong enough evidence for me to spend time on a review.  If the move doesn't result in a voting change on either side, then the photo is likely something I won't use either way - but I still want the gui to show the rival conflict area in the gui - so it sticks out that there is potential for it to be another person.  
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 single band configuration: original user words

Source: Harbor conversation, while `mw-20261209-01` verified the Dec 9
rival rule. Parked for the L2 step-back (see the parking list).

<!-- markdownlint-disable MD013 -->
`````text
Yes start that now and we'll eventually want to clean-up the universes we no longer need and free up some space so we can re-run them all again with the new rules to verify the final output against what we just decided.  While those are running - As we've done this work - are we making sure that we are also focused on a consistent use of the colors bands and configuration in a single place and not fragmenting our code and decisions as well.  What I am trying to do here is make the color bands consistent across all categories and not having category specific color bands in the code - which was something that was legacy as well.  Simplifying things so if we change a color band rule, it's a single change.  When it comes to automatic admission to a gallery that existed for Angels and Sisters - we may need to clean that up as well.  So after this set of rule changes - let's step back and review where the configuration is for all the colors and gates.  I feel like we're close to a point where we should retire the legacy engine, bands, rules and only use some of them as a reference when we start to work on Angels and Sisters - that way we don't bleed legacy fragmentation rules into the new path.  The rules we just put in place might address the issues I was trying to prevent in the older approach for Angels and Sisters.  So we might just have solved that complexity right here and now.
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 cleanup and phase placement: original user words

Source: Harbor conversation. Recorded in the parking list rows for Dec 9
Universe cleanup and phase placement.

<!-- markdownlint-disable MD013 -->
`````text
We can do the clean-up of universes now as we prep to re-run ... if we want to keep some for reference that are necessary to compare that's fine.  Just clean-up what we don't need.  In parallel, I think retiring the legacy engine and then moving ahead on Sisters/Angels work we discussed with the x_ file to automatically categorize them on intake is a next piece as well as combining the Most Wanted, Sisters and Angels into a single universe run together to see how that works - once we get Sisters/Angels rules in place.  I'm also concerned about any other performance, cache, and other improvements we might have identified in the all the runs as well, but don't want to get too distracted on optimization until we get the rules and processing concrete and settled.  Space consumption of the reports is also a concern - so that's yet another optimization we will eventually get to.  Just making sure these are captured in some phase of the work.
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 trusted cast and untrusted gates: original user words

Source: Harbor conversation, answering the first cast-rules question from
the [legacy rules reference](../../../design/likeness-legacy-rules.md). Adopted
(see the parking list).

<!-- markdownlint-disable MD013 -->
`````text
I would treat them as trusted Models and with untrusted, I'd want to review and revise the rules so they are simpler based on what we have in place now.  The older admission rules might not even make sense for non-trusted images and we'd want to revise that as we do the work.  In my mind we come up with a simpler rule with respect to the admission and gates for non-trusted as well and not bring the legacy items into play until we know that something special is needed.  Make sense in how I want to keep things simple and we should flesh that out.  But from a trusted intake run like we are doing now - they should work like I am seeing with Models (since the sisters and angels are coming in as Models right now and the rules are solid so far).
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 legacy gates in trusted placement: original user words

Source: Harbor conversation, after the placement-versus-final-reference
recap. Adopted (see the parking list and the
[legacy rules reference](../../../design/likeness-legacy-rules.md), retirement
item 6).

<!-- markdownlint-disable MD013 -->
`````text
I think the legacy pieces in the path are skewing the results of the new path using the bands as you suggest.  Those are older attempts to solve the problems we are trying to solve now and the "reduced frozen core" was a byproduct of non-trusted folders polluting the production libraries - since we're starting from scratch, we need to ensure that we do not have legacy rules causing issues with the new flow.
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 fixed centering reference: original user words

Source: Harbor decision forms after the `combined-20261209-01` comparison.
Placement reference selection: `B`. Centering answers in order; adopted
(see the parking list and the
[legacy rules reference](../../../design/likeness-legacy-rules.md), item 7).

<!-- markdownlint-disable MD013 -->
`````text
I am unclear what exactly this means in the long run - is this a one-time build that we store and cache or does it need more maintenance over time?  I'm glad we found this, but I guess I want to get the "right" solution in place for both short term and long term.  We could use the full population of identities from the combined Sovereign Territories and the People and Females which is man more identities if this is truly a 1-time run.  Also, I want to know if this is also a legacy issue that crept in or if this is a standard approach for how the process should work.

This is not the full set of identities - over time I will bring in more identities in daily intake or want to build different universes or libraries for other purposes.  So, each time I run a smaller universe - what does this mean to those runs?

Again, so if we build it from what we have - we'd store it where?  So if I wanted to work on another machine and do the runs - is it something we'd store as a config item and over time we could rebuild it again?  Just need complete clarity on how we plan to solve so this doesn't end up being an issue for us later on.

How does including those help or hurt?  I don't want to make a recommendation that is counter to what I want, but the unassigned images in the runs (as long as they are a face) are still useful

I say Yes, but also want to make sure this aligns to our simplification process and also understand how this would impact the runs and timings of the runs in the long term and how do I know if I need to rebuild it later one or we just keep what we have even if I add in another 100 cards and want more identities processed so I can choose art
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 centering per population: original user words

Source: Harbor decision forms after the per-population centering
measurements. Adopted as the refinement in the parking-list centering row
and [legacy rules reference](../../../design/likeness-legacy-rules.md) item 7.

<!-- markdownlint-disable MD013 -->
`````text
Well, the next step was going to be adding People into the universe along with what I had combined already - as those are others that I intend to look at additional cards - but I hate that it breaks the bands and this highlights why I think the world kept changing and fragmentation kept happening in what is the Production library today as I brought in new identities.  I'm just trying to step back and think about how it should all work beyond this testing and how the libraries should be organized.  I guess I need more help with some Q&A to discuss the pros/cons of each approach.

I meant bringing in Females - People will be separate

Just to be clear - what I'll actually be doing is merging all the "non-people" ones into a universe that will be "Females" or something like that to represent the female population in the universe.  When I run the "People" as a more general one - will that automatically build a new model based on the large amount of inputs or how will that work.  Why I am asking is whether it's a two-step approach which would force me to build a new reference model for People ahead of time or if things auto-build and whether that auto-build could be something we do if I just combine all the identities into a single intake B:\Sovereign Territories Intake\Sovereign Females 2026-12-09 and we then can use the outcome of that run as the model?  Now that I know how things are scoring better, just trying to make sure we don't make another short-term decision that falls short later on when I bring in males and forget to "pre-build" the reference.  So, one last gut-check

Yes, I like the concepts of having a general reference for when the intake runs are too small and wondering if we can actually combine using that general reference along with a pre-built one based on the new images (or is that already happening based on your plans) or maybe that causes issues since my general references are 100% females and don't have any males yet.  But I like that idea of still having a fall-back so if I run smaller tests on identities that we don't run into the Duval problem.

I don't know how many - you have to help figure that out - based on my previous answer as well.

What do you think?

How does that work in a library when I add more identities over time.  Say I chose to make a library with just Most Wanted, Sisters and Angels - then later brought in the large number of Females ... how does that work then?  I don't want to lock on an older reference library if it should be expanded, but I also don't want to be changing the scores and dropping images all the time due to expanded identities influencing the scoring.  So, just thinking through how it should and should not work.

So, how do we link a reference to a library - as you can see in the runs we have the universe names are changing based on the intakes and sometimes there's 20+ identities and sometimes not - in some cases with 20+ and we auto-build, we'll get different outcomes for different runs ... but maybe that's expected since the population changes and it's just a matter of we figured out that we need to have a general one as the catch-all for smaller tests I do run.  Sorry to belaber this - but jumping ahead with a conclusion and not fully understanding how things work and a universe is a place where we have many libraries we're testing with and combining and trying things out.

I approve, but I am still hesitant for long term - but this will get us moving ahead and not blocking and going in circles and solves the problems with the larger set of Females (all combined) that I do care about and it allows for People to automatically build and store it's reference as well.
`````
<!-- markdownlint-enable MD013 -->

### Dec 9 Universes as the path to production: original user words

Source: Harbor conversation, after the centering decision. Recorded on the
parking list for L5.

<!-- markdownlint-disable MD013 -->
`````text
I agree on that order and I'm actually considering whether the universes as we're building them would become the production libraries over time because we're putting so much work into the universes that I am concerned about how it all translates into a production run - specifically what I mean is ... eventually I wanted to take the Females and bring all those into the current combined universe and process them all together, but People is an independent universe and would not want combined.  I don't want to distract from all this work - but we tend to get fixated on a problem, like this and solve it for a sandbox, but then when I want to have it as a production library there's a ton of more work.  So, as we are making huge progress here and uncovering hidden issues like this - I also want to make sure we understand that with a small structural change and removing the "Sovereign Territories Sandbox/Working" directory and making the universe names more clear that they "could" becomes separate libraries - then if I wanted one for Artists, I just build it as a separate universe alongside the others.  I know this is yet another distraction - but I am thinking 2 steps ahead of where we are, but I see a "path to production" where the libraries/galleries live in their own universe and if I want to create a new one based on existing to test, I can do that easily - where today to get to "production" seems like it's going to be a challenge.
`````
<!-- markdownlint-enable MD013 -->

### Dec 10 performance before or after Sisters/Angels: original user words

Source: Harbor conversation, after the Dec 10 push. Recorded on the parking
list for the L2 step-back.

<!-- markdownlint-disable MD013 -->
`````text
I think we can do them all in sequence and run a few intakes again and then discuss the performance optimizations before Sisters/Angels - why, because I want to make sure we get things solid and performance is good before we start on Sisters/Angels (unless after the simplification of what they should be treated as Models - we see it as lower risk to do next).  So, I'd like to have that debate and discussion about the right path to take - get all the logic done, knowing things are slow or speed it up and then work on remaining logic.  It all hinges on whether or not we can optimize performance without the sisters/angels logic being done or if that existing code still makes it less optimal to optimize performance - but we can discuss that later, let's just get L2 done first.
`````
<!-- markdownlint-enable MD013 -->

### Dec 10 processing profiles: original user words

Source: Harbor conversation, during L2 C18 discussion. The decision keeps all
three profiles available and uses `lean` as the routine default.

<!-- markdownlint-disable MD013 -->
``````text
Let's discuss the pros/cons of each - some of them were done while proofing image processing and the fast allows for pre-cleaned images without the extra and full was mainly for more diagnostics. I might want them available still - but want to default to lean as a proven middle path.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 processing scenarios: original user words

Source: Harbor conversation, while reviewing the scope of C19. Captured for
the scenario review above; no new runtime behavior is selected by this note.

<!-- markdownlint-disable MD013 -->
``````text
This is where the work on trusted-named needs to be for production and not just sandbox work and we've essentially now eliminated a "sandbox" concept in the work we're doing here, so we need to understand how things work if we are building a new library from scratch (like we have been doing in these runs) or a rebase taking an existing library and pulling it back for reprocessing along with new inputs in various as well. So we may need to take a step back here to make sure older documentation and existing processing and plans for how things will work in the future are properly handled. As I discussed yesterday - the Universe is forming into what could end up being a production run from scratch, but in the future we may need to pull a Production library back for reprocessing as well as normal daily intake of incremental various shots. So whether we "clone" an existing library (where we need to discuss the rules of trusted identities more broadly - not just sisters/angels and the "hacks" that were in place - we need to ensure we don't get confused on how the scenarios will work.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 existing-library rebase lifecycle: original user words

Source: Harbor conversation, clarifying that a rebase candidate must not
change its source library during processing. Promotion, independent-library
retention, and test discard still need a lifecycle decision.

<!-- markdownlint-disable MD013 -->
``````text
So, if I think about it logically in a future state - if I have a library and I want to rebase it for any reason - the intent is that once a rebase is done and I would accept it - that the results of the rebase run would "replace" the library that I was rebasing.  But in another scenario, I might rebase into a new library and it could be an independent library after there results OR I was rebasing into a library just to "test" things and then dicard it.  But during the rebase processing the existing library would remain unchanged.  I don't know how that translates into an answer here specifically, but that's what we need to iron out.  Because what we're doing today is a rebase without a source library and just a source intake of trusted named folders (which is the most simple rebase case).
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 first official library: original user words

Source: Harbor conversation, clarifying the intended first production outcome
and the separation from future clone-based rebase support.

<!-- markdownlint-disable MD013 -->
``````text
Yes, that's the working prinicple with one clarification.  The intent of our work now is a current fresh universe build without a clone and only trusted named folders IS intended to become the "first official production" library from the new process we're building.  The existing production will library will be abandoned/discarded for many reasons.  So, we are building the production library from the ground up, but these processes we're building need to support those future rebase needs - especially if I wanted to test out things without impacting production.  That's where cleaning up the old "mess" of how things worked needs to constantly be re-evaluated against the new goals and the future-state docs did not cover all the future usages.  It was focused just on getting a new and solid single engine and new ruleset process.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 cast/rebuild documentation warning: original user words

Source: Harbor conversation, warning not to treat stale cast/rebuild material
as current direction.

<!-- markdownlint-disable MD013 -->
``````text
Much of the older likeness cast and rebuild docs are probably out of date - so make sure we don't get confused with older documentation we need to fix instead of follow.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 fresh-build versus clone-rebase cast handling: original user words

Source: Harbor conversation, clarifying that cast markers and processing
must be reviewed separately for fresh creation and cloned existing cast.

<!-- markdownlint-disable MD013 -->
``````text
Much of it is in alignment - but as we have worked on all these pieces - it may or may not be right, so constant re-review and discussion will help ensure that we remain focused and don't make assumptions that are mistaken as we go.  The way we handle the x_ files and other processing for a fresh rebuild will be different than when the sisters and angels actually exist and we do want clone them into a universe for a rebase.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 unfinished cast behavior: original user words

Source: Harbor conversation, noting that the new Sisters/Angels logic is
future work and its intersections with existing paths need discussion.

<!-- markdownlint-disable MD013 -->
``````text
We haven't implemented the "new" logic for sisters and angels - that is still coming, so as we're doing this work now - we're stumbling on things in the flow that "intersect" or were put in place in the past based on trying to fix the corrupted production library.  So it's not always easy to say how it "should" work without stepping back and discussing work we have yet to complete while trying to clean things up.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 castAdmission purpose and non-regression request: original user words

Source: Harbor conversation, request to explain the current cast path without
changing the fresh trusted-named behavior.

<!-- markdownlint-disable MD013 -->
``````text
Ok - so, let's step back and define the purpose of castAdmission and where it's used and most importantly - I want to make sure we're not changing how the fresh universe, trusted named folders, banded ranges, protection and anything else we just got done building correctly is working.  Once you answer this - then we can discuss.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 one admission rule set and legacy purpose review: original user words

Source: Harbor conversation following the castAdmission explanation.

<!-- markdownlint-disable MD013 -->
``````text
This is where I think the older scenarios are conflicting and driving confusion with the newer vision and that when it comes to allowing images to enter a trusted identity (not just a sister or angel) that if it's coming in from it's own trusted named folder the current rules we have set apply and the rules we set with rival and color bands would apply.   In the future, if it comes in from a non-trusted folder (which is essentially the same as a rival coming from another trusted folders in the runs we're doing) then the same rules apply for whether we allow it in and whether it becomes trusted or not.  So, I think all the older castadmission is going to get totally re-worked as part of the work we need to continue to do here.   Does that make sense?  We need to ask - why existing pieces are there, what purpose did they serve and do we need them anymore given the new approach OR is there a scenario where the "reason" still exists but the solution is totally different than the previous engine approach.  I hope this make sense.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 A15 admission, provenance and single rule set: original user words

Source: Harbor conversation, answer on whether A15-admitted photos vote.

<!-- markdownlint-disable MD013 -->
``````text
Yes, if something is addmitted under the A15 rule it's part of core and should be protected, just like another.  The key is that meta-data should be retaining if it was from trusted folder or a trusted rival or a non-trusted identity.  But the band rule is what governs the admission, protection, etc... and right now - that is the only rule that we allow entry from "outside" it's own trusted folder (at least to my knowledge).  There used to be other rules, gates and complex checks -- which is what we're trying to eliminate with a single color banded set of rules across all identities consistently.  I agree with all your assertions - with the exception that it's possible in the future that an assigned character does get additional scope on it A15 rule different than a Model does - but that's something we will need to determine as we go.  But the point is we're trying to FIX all those old reasons logic existed and get to a single and consistent way to process images - regardless of rebase, intake and whether it's fresh or a cloned universe.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 A15 protection, Sisters/Angels as Models and provenance: original user words

Source: Harbor conversation, answers on the three traced code gaps.

<!-- markdownlint-disable MD013 -->
``````text
1.  We should have protected them based on A15, that was a miss.  We also need to ensure the sub-meta-data is there so we understand protection reason.  2.  That's because we haven't refactored Sisters/Angels yet and all my existing sisters and angels are just processed as Models to prove the admission rules work - that's why I keep asserting we can treat them as we treat models because it's working!  Hence the reason we can kill the old castadmission rules for them.  3. We did discuss that as the "provinence" or however we were supposed to keep track of that.  Basically, we need to store enough information about an image and how it enters a gallery and why it is the way it is - so that the GUI can display that.  But from a protection flag, it's the same as others in terms of the rules and it's allowed into the core the same as other images.  In the future, if we do re-adjust the rules for photos that came from trusted rivals or non-trusted locations - we'd have enough data about the image to support those rules.  That would only happen if for some reason, I start to see massive fragmentation and pollution happen --- but this time, with the new approach to using the universe to clone, run, approve, etc... that allows me to run either a rebase or intake in a "safe place" and avoid the results of the past.
``````
<!-- markdownlint-enable MD013 -->

### Dec 10 confidence gaps and legacy retirement direction: original user words

Source: Harbor conversation, answers to the six unsettled points after commit `78c7d8cab7`.

<!-- markdownlint-disable MD013 -->
``````text
I'll respond to your points - just so we can capture my responses.  If any change your immediate next step, that's fine - but I agree that we need to continue to make sure the fresh universe still works the same way it was prior to last round of updates.  If we find issues, we need to stop and re-asses what we broke.  Otherwise, keep moving forward and as we uncover things - the discussion helps make sure we make right decisions as we rebuild this system entirely.  So here's my repsonses to your "not yet settled" 1.  This was supposed to be fleshed out in detail at a later phase, but if we need to discuss and design that more we can do that - but just like how we build the trusted folders, it's likely to change as we work on it incrementally.  I just want you to make sure we understand some of what exists is not the way it should be in the future.  2.  That's something that will happen when we get to running non-trusted images, but that is something I do want to discuss how it should work - althought that clustering and the poor rules in the past without auto-protection is what caused the previous corruption and fragmentation of the production system.  3.  We should remove this and retire the old releasing.  4.  Probably legacy thing to fix as well with new rules.  5.  Those old paths and merging, reviews, etc... those are likely things that we also need to retire or put onto the new banded rules as it was all patch-work to try to fix issues that we're now solving with the banded rules.  6.  We need to fix things we see that make sense when we see them in testing but also need a later final pass on the GUI as there are all sorts of GUI changes likely to be made when we finalize things.
``````
<!-- markdownlint-enable MD013 -->

### Dec 11 superset follow-up: original user words

Source: Harbor conversation, answers after the `sovereign-females-20261210-02` review.

<!-- markdownlint-disable MD013 -->
``````text
1.  I agree on the tiny folders at this point that if we can't use the bands they hold back to various and do not use the old matcher - since we will be removing that flow and we'll be re-thinking about how that works long term - the other option is that if it's a named folder, we just move them forward as Potentials or an even lower category so that we do generate the 944x1104 versions of the full images and I can still use them - just having either all purple scores against each other and somehow outline that main image in the gallery in a thick red border.  2.  For Gylain - I can take a look and that's where maybe our rule is tightened up on that one.  Might be same for Angelica, but I am less concerned about her as Angelica and Fia are sisters - like the Duvals, so the are very much look alikes in certain poses.  3.  I will be looking things over and I think you can also do your own image inspection and come to a conclusion youself.  4.  We need to address the speed and we do have some of that and maybe it's important to do that ahead of Sisters/Angels so when we're testing a large universe we get it optimize before adding more complexity.  5. That's fine - we will get to that once we're happy with how things work as Models - because the typical approach would be that I "promoted" a Model to a character using the promotion process (once we ensure it's rebuilt as well) ... so for sisters and angels it can be either during a rebase with the x_ files to automatically do it -- or I could use the features for promoting, demoting, swapping identities to characters (but all that has to be re-looked at and rebuilt if old engine or rules are in place).
``````
<!-- markdownlint-enable MD013 -->

### Dec 11 A15 two-band tightening: original user selection

Source: Harbor conversation, choice after the Dec 11 image inspection of the superset A15 moves.

<!-- markdownlint-disable MD013 -->
``````text
a15=two-band (Move only when the rival is green AND own score is orange or lower (<0.30), mirroring B2; otherwise stay home)
notes=I like that tightening of the rule as it's what I expected we'd do when we found true use cases that would warrant that type of change and addition.  It's well scoped change and should only impact the ones that are questionable.
``````
<!-- markdownlint-enable MD013 -->

### Dec 11 tiny-folder destination and Various/Intake direction: original user words

Source: Harbor conversation, two answers after the A15 commit.

<!-- markdownlint-disable MD013 -->
``````text
destination=I'm thinking with this knowledge we'd put them into Potentials or actually make a lower category to hold these and when the daily intake is working and I might add images that fall into that identity and it then builds a decent core it moves up.  That way Potentials won't get cluttered and we'd keep them from staying in Various ... now with that brought up.  One other major thing I would like to discuss as it was in the folder structure plan as well ... switching to using Intake instead of Various for the place where incoming images are staged for processing and that what we'd actually do then is have Various as that "lowest" category where images like these tiny folders would land with their identity.  In the future - we will get back to a scenario where loose images cluster into identities and I think that Various is also the place where those will land and not be promoted unless we come up with a rule to allow that as well.  Basically, I'm thinking ahead to the later phases and that doesn't mean we have to fix things now - but as you understand that's where we'll be heading with the folder re-naming of Various to Intake and then leaving Various to serve the "newly" defined purpose.  So, we'd only leave images in Intake that were not processable and Various would hold the "bottom of the barrel" in terms of what cannot meet all the rules for formation, bands, etc...  Potentials still serve a purpose for identities who do cluster in low numbers (I think that still works) and are not Prospects.  So we'd expand our categories based on experience and our runs and continue to fine tune things.  So given that long winded explanation - what do you recommend for where they land?  I hate to continue to conflate what Various was intended to do in the long run - which we did in a hasty rush in the old engine and we're still mistakes.
notes=Sorry for the long winded answer.

plan=Let's put them in potentials now based on a rule that allows them there, mark them with a red border (which will carry forward into the future with L5)  So we're building the logic now and the rule just points to Potentials category and we later just re-point to Various when we fix it.  On that note - is Various already a category or a "hard-wired" folder we just assume it's purpose?
notes=Let's fine the balance of how to build just a small step ahead, but not over-complicate it.  If the work is too complex now - fall back to Various until L5
``````
<!-- markdownlint-enable MD013 -->

### Dec 11 re-assessing older decisions: original user words

Source: Harbor conversation, during the tiny-folder step 1 change.

<!-- markdownlint-disable MD013 -->
``````text
As we do this, let's make sure we always re-assess older decisions we might have made prior to all the new knowledge we have gained and if those decisions still are solid or conflict with things we know now we did not konw at the time.  Sometimes put think in a future phase with a decision or direction, but with what we know now - each time we should stop and re-assess older decisions, espceially ones we document and are now stale and don't use them if they are not aligned any more.  Make sense?
``````
<!-- markdownlint-enable MD013 -->

### Dec 12 performance-first authorization: original user words

Source: Harbor conversation after the six-Universe verification series.
Disposition: bounded performance work without changing the rules; prepare
Beacon's review of shared code. Remaining L2 and human gates stay open.
Commit and push still require confirmation.

<!-- markdownlint-disable MD013 -->
``````text
So what does all this say about next steps and what we shoudl do after we commit and push these changes? I am ok with starting on performance as a next step if we think we're good for rules for now and all the legacy engines pieces are not in play now.

I have to step away so if the next step is to make performance improvements so that when I come back we can see the changes and also now we can compare to a larger set of runs, that's perfect.  Please make the right choices to work on the performance if we need to ask Beacon to review anything, we can do that as handoff when ready.
``````
<!-- markdownlint-enable MD013 -->

### Dec 14 performance close-out and Universe clean-up: original user words

Source: Harbor conversation after the first slice 2 measurements. User
selections in the same exchange: run the full slice 2 timing series, retire
the Tier 1 Universes now, and review overlay cleanup with Beacon before L3.
Disposition: the Dec 14 close-out decisions entry above.

<!-- markdownlint-disable MD013 -->
``````text
What remains with respect to performance and are there universes that we could free up that we do not need for comparisons or do we still have more work we need to do and then clean-up?  I do have plenty of free space for time being - just noticed we have a lot of clutter from past runs and testing.  Keep what we need.   Help me figure out what to run, change or do next.  We're close to being able to start on the next section of work - but I want to close this all out entirely before we move onto sisters/angels work.
``````
<!-- markdownlint-enable MD013 -->

### Dec 14 next steps and image-preparation direction: original user words

Source: Harbor conversation after the slice 2 series. Selections in the
same exchange: retire Tier 2 after the slice 2 commit; browser acceptance
next session; the identity record goes to likeness open topics, written at
publication; the rules are no metadata in originals, a deterministic
record, identity only and keeping the padded image; and add the metadata
questions to the Beacon thread. Disposition: the Dec 14 slice 2 series
entry above and LT7 in the likeness open topics.

<!-- markdownlint-disable MD013 -->
``````text
What's the Q&A we need to move forward with our next steps  and where it makes sense incorporate the long term vision of meta-data stored on the .png files for what the generator will need
``````

``````text
Ideally we can start to address the remaining performance bottleneck in the image prep and overlay issues and make sure we can optimize and align with our future state vision that Beaon is building for end-to-end image processing and workflow execution.
``````
<!-- markdownlint-enable MD013 -->

### Dec 15 preparation optimization boundaries: original user words

Source: Harbor conversation during the preparation profiling. Disposition:
the Dec 15 older-engine remnants parking row and the
[preparation and overlay cleanup](../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md#preparation-and-overlay-cleanup-dec-14-15)
results (byte-identical changes only; pixel-changing options await a
decision).

<!-- markdownlint-disable MD013 -->
``````text
If you find things added due to the older engine we should discuss and not carry them forward if they don't support the new approach.
``````

``````text
I do want to make sure that whatever we're doing isn't a major change to intake and the work we did to clean-up necessary files and incoming icons, text, overlays doesn't get lost - but if we can omtimize based on FAST, LEAN and FULL approaches and we have new and faster apporaches we do that to speed things up and balance the quality of clean-up
``````
<!-- markdownlint-enable MD013 -->

### Dec 15 old-engine review and intake tuning: original user words

Source: Harbor conversation after the preparation performance close-out.
Disposition: [L2 old-engine follow-through](#l2-old-engine-follow-through);
further intake tuning stays separate.

<!-- markdownlint-disable MD013 -->
``````text
So we do need to look at anything related to the old engine as part of this work - if I wasn't clear in my response.  Performance tuning of the intake can be looked at separately from things for the old engine.  If that makes sense and you have enough context to do that.
``````
<!-- markdownlint-enable MD013 -->
