# Likeness processing: current state

**Status:** describes how the flow works today, as of `51e69dd21` plus the
uncommitted slice-1 trusted auto-protection. It is updated as each
increment toward the [future state](likeness-processing-future-state.md)
lands. It is a description, not an approval of current behavior. Rules are
owned by the
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership);
runnable syntax by the [likeness guide](../art/likeness.md). Run evidence,
timings and comparisons are in [likeness runs](../analysis/likeness-runs/README.md);
[areas of concern](#areas-of-concern) lists what needs work and links to
that evidence.

## Entry points

| Command | Python entry | Role today |
| --- | --- | --- |
| `bin\library.cmd` (+ `library-preview`, `library-check`) | `likeness_library\normal_import.py` | Routine daily intake of selected arrivals; named-folder recovery modes |
| `bin\normal-rebase.cmd` | `likeness_library\normal_rebase.py` | Routine SIMPLE whole-library rebase; used for the Most Wanted baseline |
| `bin\people-gallery.cmd --check` | `gallery_maintenance.py` | Separate Gallery maintenance check; no matching |
| `bin\people-gallery-review.cmd` | `likeness_library\review_gallery.py` | Read-only Gallery/Review viewer |
| `bin\universe-sandbox.cmd` | `likeness_library\universe_sandbox.py` | Builds disposable Sandbox Universes |
| `bin\rebase-flow.cmd`, `bin\lean-continue.cmd`, `bin\rebase-replay.cmd` | `rebase_flow.py`, `lean_continue.py`, `library_rebase_replay.py` | Composed/continued/replayed rebases; `lean-continue` reaches clean-rebase core mode |
| `bin\likeness.cmd` | `tools\art\likeness.py` | Manual actions and maintenance; `reconcile` is a legacy alias |
| `bin\likeness-experiments.cmd`, `bin\likeness-reconcile-trial.cmd`, `bin\library-legacy.cmd` | experiments, trial, `library_sync.py` | Experimental or legacy |

There are 103 `bin\*.cmd` launchers in total. Two decision paths coexist:
the SIMPLE path (`normal_rebase` / `normal_import`, which reaches
`normal_admission`, `named_intake` and `reconciliation`/`planner`) and
clean-rebase core mode (`clean_rebase.py`), the only path that runs
automatic protection.

## SIMPLE rebase flow

```mermaid
flowchart TD
  A[Source inventory and SHA-256] --> B[Classify sources: IDs, versions, aliases, holds]
  B --> C[Prepare natives: detect, crop, quality]
  C --> D[Measure embeddings]
  D --> E[Trusted assessment: first-pass protection, withdraw and reassess loop, joint restoration]
  E --> F[Fresh release selection and frozen cores]
  F --> G[Bounded two-round admission]
  G --> H[Settle: audit flags, may move strict red/purple]
  H --> I[Post-settle trusted reassessment]
  I --> J[Bind moves, retained-member check]
  J --> K{Preview or apply}
  K -- preview --> L[Preview receipt]
  K -- apply --> M[Recompute steps A-J, then validate, stage, transaction]
  M --> N[Publish derivatives and viewers, seal viewer inputs]
  N --> O[Applied receipt and recap]
  O --> P[Installed check and separate Gallery check]
```

| # | Step | Main code | What it decides or produces |
| --- | --- | --- | --- |
| 1 | Inventory | `normal_rebase._hash_sources` | Bound source rows and hashes |
| 2 | Classify | `_classify_sources` | Stable IDs, versions, aliases, duplicates, holds |
| 3 | Prepare | `_prepare_with_origin` -> `normal_products.prepare` | Prepared natives and quality evidence (parallel workers) |
| 4 | Measure | `normal_rebase._plan_once` | Embeddings for every selected source |
| 5 | Trusted assessment | `named_intake.assess_trusted_sources` | Supported/rival/hold per trusted photo; in-run protection of green, yellow and orange first-pass photos |
| 6 | Release and cores | `_fresh_gallery_assessment` | Released membership; frozen identity cores |
| 7 | Admission | `normal_admission.two_round_plan` | Gallery, Review or Various placement per candidate; a blocked trusted assessment also invokes deep joint diagnostics unless explicitly deferred |
| 8 | Settle | `_settle_plan` | Audit flags; may move unprotected non-core purple photos to a proven non-cast rival |
| 9 | Final reassessment | `assess_trusted_sources` again | Post-settle trusted decisions, without progress output; only when the initial assessment is not blocked and settlement is enabled |
| 10 | Bind and check | `_check_frozen_consistency` | Bound moves; retained members checked against frozen cores |
| 11 | Publish (apply) | transaction, viewers | Moves, derivatives, Gallery/Overview/Review, receipt and recap |
| 12 | Verify | `--check`, `people-gallery --check` | Installed receipt and Gallery maintenance state |

`_plan_once` is about 2,240 lines (`normal_rebase.py` is 5,723). Daily
intake (`normal_import`) routes through `reconciliation.plan_reconciliation`
and `planner`, not `two_round_plan`; its named recovery path uses
`two_round_plan`. Intake's step order has not been traced in the same detail.

## Long-running reconciliation

The long-running part is the trusted-source assessment (step 5) and, when
triggered, the deep joint regrouping diagnostic.

| Mechanism | What it does | Benefit | Concern |
| --- | --- | --- | --- |
| Withdraw and reassess | Reassesses remaining trusted photos, retains some initially supported core voters, and withdraws the other non-supported IDs and duplicate content from all references before repeating | Removes clear outliers before they shape a core | References can cascade into fragmentation; no configured round cap, although each rejecting round removes at least one remaining candidate |
| Joint restoration | Retries each rejected photo against all voters jointly; restarts after every success | Recovers photos wrongly withdrawn by the cascade | Roughly quadratic; no fixed total. 245 sources took about 2,300 comparisons |
| Deep joint diagnostic | Joint regrouping triggered by an assessment blocker | Explains blockers | Ran without finishing or an ETA in the Dec 2 expanded preview, which was stopped |
| Post-settle reassessment | Repeats step 5 after settle | Keeps decisions consistent after settle moves | Silent; duplicates work |

## Protection and color bands

| Safeguard | Where it applies today |
| --- | --- |
| Automatic photo protection (`protection.plan_protection`) | Only in clean-rebase core mode. Not called by SIMPLE rebase or daily intake. The turn-112 and timing catalogues have 0 protected photos. |
| Trusted-arrival protection (green/yellow/orange) | Slice 1: decided in the first pass of step 5 and kept through every later step of **the same run**. Not written to the catalogue, so the next run starts unprotected. See [trusted auto-protection](#trusted-auto-protection-slice-1). |
| Protection on landing in a Gallery | Not implemented. |
| Cast (Sisters/Angels) | Category policy protects identities by default, disables automatic routing, merging and splitting; manual assignments and `z_<name>.txt` records are preserved. |
| Rejections, workflow selections, cores | Honored by classification, admission and settlement. |

| Band | Score | Used for |
| --- | --- | --- |
| Green | >= 0.55 | Display, decisions |
| Yellow | >= 0.30 | Display, decisions |
| Orange | >= 0.15 | Display, decisions |
| Red | < 0.15 | Display, decisions |
| Purple | < 0.05 (strict subset of red) | Display, settlement release check |

Category policy retains **separate** legacy numeric gates:

| Category | Gallery route | Review route | Merge |
| --- | --- | --- | --- |
| Sisters, Angels | 0.50 + 0.10 margin; automatic routing off | — | 0.65 |
| Models | 0.40 + 0.10 | 0.30 + 0.05 | 0.55 |
| Prospects | 0.35 + 0.10 | 0.30 + 0.05 | 0.48 |
| Potentials | 0.30 + 0.10 | 0.30 + 0.05 | 0.48 |

However, the Dec 1 lower-category override is active: Models, Prospects and
Potentials use the orange floor (0.15) and a decisive lead greater than
0.01; a close lead uses nonvoting Review. The table is not their effective
individual route today. See
[`lower_photo_route`](../../tools/art/likeness_library/policy.py#L933) and
[`lower_decisive_lead`](../../tools/art/likeness_library/policy.py#L941).
Trusted assessment also has its own orange-retention exception. Display
bands, legacy gates and these exceptions are not yet one unified rule.
Trusted purple release without a rival is not implemented.

## Trusted assessment in code

Step 5 is `named_intake.assess_trusted_sources`. Line links are to the
current working tree. The worked examples are in the
[MW Angels runs](../analysis/likeness-runs/README.md).

| Stage | Exact code entry | Behavior |
| --- | --- | --- |
| Build the initial reference | [`normal_rebase.py:3176`](../../tools/art/likeness_library/normal_rebase.py#L3176), [`reconciliation.py:102`](../../tools/art/likeness_library/reconciliation.py#L102) | Caller binds trusted folder IDs, original SHA-256 and prepared measurement SHA-256. Strict trusted IDs become anchors after quality, stale/ambiguous, membership and duplicate checks. |
| Select voters | [`reconciliation.py:151`](../../tools/art/likeness_library/reconciliation.py#L151), [`audit.py:136`](../../tools/art/likeness_library/audit.py#L136) | Strict references use `anchors_only=True`. Eligible trusted anchors seed the normalized mean; this is not a new robust majority/representative selector. Anchors are exempt from the later leave-one-out core filter. |
| Bind candidates | [`named_intake.py:739`](../../tools/art/likeness_library/named_intake.py#L739), [`normal_rebase.py:3204`](../../tools/art/likeness_library/normal_rebase.py#L3204) | Carries quality, explicit Review, rejection, workflow and photo-lock state. Caller records manual identity protection separately and clears candidate `identityProtected` for assessment, not the stored identity lock. |
| First assessment | [`normal_rebase.py:3223`](../../tools/art/likeness_library/normal_rebase.py#L3223), [`named_intake.py:2083`](../../tools/art/likeness_library/named_intake.py#L2083) | Calls with `protect_initial_core=True`; requires unique stable IDs and bound original/measurement hashes. |
| Independent comparison | [`named_intake.py:2151`](../../tools/art/likeness_library/named_intake.py#L2151), [`normal_admission.py:544`](../../tools/art/likeness_library/normal_admission.py#L544) | Each call already excludes the candidate ID, original bytes and prepared measurement bytes from **every** reference, then rebuilds each normalized mean. No self-vote or duplicate vote. |
| Missing/quality evidence | [`named_intake.py:2156`](../../tools/art/likeness_library/named_intake.py#L2156) | Missing home reference or unsafe missing rivals yields hold. Missing trusted non-cast rivals can use independent span upper bounds; these are not identity scores or votes. Single-face quality is required. |
| Score and classify | [`named_intake.py:2194`](../../tools/art/likeness_library/named_intake.py#L2194) | Routes one synthetic pool candidate through `two_round_plan`, separately computes cosine scores, then selects supported/rival/hold. The inner two-round cap does not cap the outer assessment loops. |
| First-pass protection (slice 1) | [`named_intake.py:2206`](../../tools/art/likeness_library/named_intake.py#L2206), [`named_intake.py:2502`](../../tools/art/likeness_library/named_intake.py#L2502) | In iteration 1, a non-cast trusted photo with reference quality, no bounded or lost references and no existing lock, workflow, explicit Review or stale-rejection flag is `supported` and protected when its own score is green, yellow or orange. A close or higher rival adds conflict evidence only. |
| Orange exception | [`named_intake.py:2242`](../../tools/art/likeness_library/named_intake.py#L2242), [`scoring.py:10`](../../tools/art/likeness_library/scoring.py#L10) | An independent orange home can remain supported even when another orange rival scores higher: each rival must be below yellow, or trail home by the required margin. This can produce a conflict flag. |
| Other supported/rival results | [`named_intake.py:2273`](../../tools/art/likeness_library/named_intake.py#L2273) | Home support otherwise needs the route/vote floor and margins. A routed rival must pass independent decisiveness; a higher number alone is not the complete condition. |
| Withdraw and repeat | [`named_intake.py:2321`](../../tools/art/likeness_library/named_intake.py#L2321) | Assess IDs in sorted order against the same current references within a round. Collect non-supported IDs, withdraw their IDs and both kinds of content globally, then repeat with smaller references. Protected photos are never withdrawn but are still re-scored in every round. The trace records the raw decision **before** the protection override. |
| In-run continuity | [`named_intake.py:2338`](../../tools/art/likeness_library/named_intake.py#L2338), [`named_intake.py:2549`](../../tools/art/likeness_library/named_intake.py#L2549) | A protected photo keeps its first-pass decision when a later round fails; the later result is kept as `intakeCoreProtectionReassessment`. The clear lower-category rival release applies only to unprotected photos. Protection lasts for this run only; it is not written to the catalogue. |
| Joint restoration | [`named_intake.py:2387`](../../tools/art/likeness_library/named_intake.py#L2387) | A withdrawn candidate first needs a surviving home and independent support. Rebuild trial references from the original inventory, withholding other rejected candidates. Reassess every remaining voter, protected ones included, plus the candidate. Accept only if all support their homes; restart after each success. |
| Final rejected disposition | [`named_intake.py:2425`](../../tools/art/likeness_library/named_intake.py#L2425), [`named_intake.py:2485`](../../tools/art/likeness_library/named_intake.py#L2485) | Recheck rejected candidates against the surviving references. Revalidate some former rivals with lost home references. If now supported but not jointly restored, return **hold**, preserve the prior decision, and explain that restoring its vote requires a new joint assessment. |
| Continuity and publication | [`named_intake.py:2973`](../../tools/art/likeness_library/named_intake.py#L2973), [`normal_rebase.py:3245`](../../tools/art/likeness_library/normal_rebase.py#L3245) | Initial supported core IDs minus validated rival/Review releases must still be supported. Lost IDs block. Unsafe conflict evidence also blocks; a scored, bound conflict need not block. |
| Post-settle reassessment | [`normal_rebase.py:3956`](../../tools/art/likeness_library/normal_rebase.py#L3956), [`normal_rebase.py:3992`](../../tools/art/likeness_library/normal_rebase.py#L3992) | Runs `assess_trusted_sources` again against settled cores when the plan is not blocked. A protected photo that now fails keeps its first-pass row with the new result attached; unusable rival evidence still blocks. |
| Apply gate | [`normal_rebase.py:5208`](../../tools/art/likeness_library/normal_rebase.py#L5208) | Reject a blocked preview before preparation, matching or publication. This guard stays. |

The initial core seed scores in `audit_person` and the later independent
trusted scores are different observations. The selected future reference
direction must not simply assume the current all-eligible-anchor mean is a
validated outlier-resistant representative.

### What depends on the loop

| Dependency | What must remain or deliberately change |
| --- | --- |
| [`test_reconciliation.py:1288`](../../tools/art/likeness_library/tests/test_reconciliation.py#L1288), [`test_reconciliation.py:1453`](../../tools/art/likeness_library/tests/test_reconciliation.py#L1453) | Trace across shrinking references, and protection holding through later rounds (slice 1 changed the second test from release to retention). A single assessment would change the first. |
| [`test_reconciliation.py:2568`](../../tools/art/likeness_library/tests/test_reconciliation.py#L2568), [`test_reconciliation.py:2604`](../../tools/art/likeness_library/tests/test_reconciliation.py#L2604), [`test_reconciliation.py:2646`](../../tools/art/likeness_library/tests/test_reconciliation.py#L2646) | `priorAssessment`, joint voter IDs and the "restoring its vote" hold characterize today's restoration mechanism. Preserve historical receipt interpretation; don't make the new normal path manufacture these histories. |
| [`test_reconciliation.py:236`](../../tools/art/likeness_library/tests/test_reconciliation.py#L236), [`test_reconciliation.py:1988`](../../tools/art/likeness_library/tests/test_reconciliation.py#L1988) | Separate deep-diagnostic restoration/regrouping tests. Moving diagnostics out of routine processing is not permission to delete their evidence/maintenance capability. |
| [`test_reconciliation.py:2775`](../../tools/art/likeness_library/tests/test_reconciliation.py#L2775), [`test_reconciliation.py:1191`](../../tools/art/likeness_library/tests/test_reconciliation.py#L1191) | Prepared-content exclusion and missing independent home hold are invariants, not loop behavior to remove. |
| [`test_fresh_rebase_integration.py:2539`](../../tools/art/likeness_library/tests/test_fresh_rebase_integration.py#L2539), [`test_fresh_rebase_integration.py:2616`](../../tools/art/likeness_library/tests/test_fresh_rebase_integration.py#L2616), [`test_fresh_rebase_integration.py:2648`](../../tools/art/likeness_library/tests/test_fresh_rebase_integration.py#L2648) | Both selected intake/rebase publish scored conflict evidence; final-conflict fixtures assume a second assessment call. Invalid/missing/bounded rival evidence must still block. |
| [`normal_named_import.py:500`](../../tools/art/likeness_library/normal_named_import.py#L500) | Selected named intake shares this function, initial protection and continuity block. Ordinary loose intake's reconciliation path is not this trusted loop; full intake sequencing remains A4. |
| [`normal_rebase.py:3254`](../../tools/art/likeness_library/normal_rebase.py#L3254), [`normal_rebase.py:4059`](../../tools/art/likeness_library/normal_rebase.py#L4059) | Apply compares initial continuity/assessments and final assessments/reference versions with preview. Any changed producer needs explicit binding compatibility; old blocked previews must not become publishable through changed code. |
| [`normal_recap.py:1128`](../../tools/art/likeness_library/normal_recap.py#L1128), [`test_normal_recap.py:325`](../../tools/art/likeness_library/tests/test_normal_recap.py#L325) | Recap consumes protected/lost/released/conflicted IDs and saved pre-regrouping assessments. It distinguishes provisional flows from installed placements and displays historical withdrawn assessments. |
| [`named_intake.py:3057`](../../tools/art/likeness_library/named_intake.py#L3057), [`maintenance.py:386`](../../tools/art/likeness_library/maintenance.py#L386) | Trusted moves publish `trustedSourceVote` and `trustedCoreConflict` only with voting/source/measurement/reference bindings. Existing conflict storage is tied to a Gallery voter, so protected **nonvoter** audit evidence needs an explicit compatible representation, not a fake vote. |
| [`metadata.py:134`](../../tools/art/likeness_library/metadata.py#L134), [catalogue schema](../../data/art/_schema/likeness-library.schema.json#L71), [`normal_finish.py:238`](../../tools/art/likeness_library/normal_finish.py#L238), [`review_gallery.py:397`](../../tools/art/likeness_library/review_gallery.py#L397) | Catalogue validation, native Gallery and Review display consume those durable vote/conflict fields. Photo protection/provenance is a separate schema concept. Preserve readers and installed safeguards when adding initial protection/nonvoting audit evidence. |

## Where scores are produced

Every score is the same calculation: the cosine similarity between a
photo's centered face vector and a normalized mean of reference vectors.
What differs is **which references** form the mean, and so the number.
There is one formula but several reference sets, so a photo can carry
several different scores at once.

| Producer | References used | Where the number goes |
| --- | --- | --- |
| Trusted first pass, [`assess_trusted_sources`](../../tools/art/likeness_library/named_intake.py#L2083) | Strict trusted anchors only ([`frozen_identity_cores`](../../tools/art/likeness_library/reconciliation.py#L172), `anchors_only=True`), excluding the photo's own ID, bytes and measurement ([`refresh_references`](../../tools/art/likeness_library/normal_admission.py#L544)) | `trustedSourceAssessment`; protection/continuity decisions |
| Withdrawal and joint-restoration rounds (same function) | The first-pass set minus withdrawn photos, which changes every round | Saved `trustedCoreConflict` scores for some photos |
| Post-settle final reassessment ([`normal_rebase.py`](../../tools/art/likeness_library/normal_rebase.py#L3956)) | Settled cores after admission and settlement | `trustedFinalSourceAssessment`; **placement** when not blocked ([`normal_rebase.py`](../../tools/art/likeness_library/normal_rebase.py#L4551)) |
| Ordinary and cast admission ([`home_score`](../../tools/art/likeness_library/normal_admission.py#L409), [`cast_route`](../../tools/art/likeness_library/normal_admission.py#L435), `two_round_plan`) | Admission references; home excludes own ID and bytes | Admission decisions |
| Overview and Review pages ([`people_gallery.py`](../../tools/art/people_gallery.py#L294), [`review_gallery.py`](../../tools/art/likeness_library/review_gallery.py#L1603)) | Recomputed from the published Gallery folder with [`audit_person`](../../tools/art/likeness_library/audit.py#L109): stored anchors and valid trusted voters seed it, then members at or above the category core threshold join; leave-one-out removes only the photo's own vector | The displayed score and closest matches |
| Automatic protection ([`plan_protection`](../../tools/art/likeness_library/protection.py#L44)) | An independent (near-duplicate-filtered) subset of the core, with a 0.55 own-score and 0.10 rival-margin gate | Durable `protected`; **called only by clean rebase**, never by SIMPLE |

Daily loose intake ranks against cores with its own `_rank` helpers in
[`planner.py`](../../tools/art/likeness_library/planner.py#L44) and
[`reconciliation.py`](../../tools/art/likeness_library/reconciliation.py#L439);
A4 still owes that trace.

Measured on the applied Angels Universe, the displayed score matched the
first pass for 685 of 700 home photos, while the final reassessment that
drove placement differed on 548 of 714. Details are in the
[Universe series](../analysis/likeness-runs/2026-12-05-universe-series.md#scores-on-the-applied-angels-universe).

## Trusted auto-protection (slice 1)

Status: implemented and not committed. 568 related tests pass, with the 2
expected failures in [C4](#areas-of-concern). The first Universe run is the
[MW Angels Dec 6 run](../analysis/likeness-runs/2026-12-06-mw-angels-auto-protection.md).

Rule as implemented in `named_intake.assess_trusted_sources`:

- At the first pass, a trusted named-folder photo whose own score is
  green, yellow or orange is `supported` and carries
  `trustedInitialProtection` (`homeFolder`, `ownScore`, `band`). It votes
  in its identity. A close or higher rival is recorded only as
  `intakeCoreProtectionConflict` evidence; it no longer routes the photo.
- Excluded, keeping existing handling: cast folders; photos already
  protected, workflow-selected or with explicit Review placement; stale
  rejection metadata; rejected identities; no reference quality;
  unavailable rival evidence.
- Later withdrawal rounds, joint restoration, the final rejected loop and
  the post-settle reassessment in `normal_rebase` never release, withdraw
  or move a protected photo. Their scores are kept as
  `intakeCoreProtectionReassessment`. Unverifiable rival evidence still
  blocks publication; it is never hidden by protection.
- The clear-rival release (`_clear_lower_category_rival`) now applies only
  to unprotected photos.

Not yet done: durable catalogue protection (slice 1b), the 2-reference
minimum, and a rival audit view for protected imports.

## Areas of concern

Each row is a concern to re-align with the future state. Evidence lives in
the linked run documents; decisions and task status live in the
[priority-reset plan](../plans/2026-11-05-priority-reset.md). "Next" is a
proposal until the user selects it.

| # | Concern | Evidence | Next | Status |
| --- | --- | --- | --- | --- |
| C1 | **Repeated reassessment of trusted folders.** The withdraw-and-reassess loop, joint restoration and the final rejected recheck re-score every voter round after round, protected photos included. | Dec 5: about 11,000 assessment calls and 3 lost cores. Dec 6: about 1,800 calls; 159 protected photos re-scored and kept. [Blocked](../analysis/likeness-runs/2026-12-05-mw-angels-blocked.md), [Dec 6](../analysis/likeness-runs/2026-12-06-mw-angels-auto-protection.md) | Skip protected photos in later rounds; give each unprotected photo one leave-one-out assessment; move the loop to `_archive` | Selected Dec 7; in progress |
| C2 | **Second, post-settle trusted reassessment.** Repeats C1 against settled cores and drives placement. | Dec 6: re-scored all 907 photos after settle moved nothing; changed one final status. Angels: differed from the first pass on 548 of 714 photos. [Dec 6](../analysis/likeness-runs/2026-12-06-mw-angels-auto-protection.md), [series](../analysis/likeness-runs/2026-12-05-universe-series.md#scores-on-the-applied-angels-universe) | Discuss re-scoring as a whole first: reassessment may still be needed for untrusted photos (`Various/gallery`, photos the user unprotects) | Needs discussion; not removed |
| C3 | **Deep joint regrouping diagnostic inside the routine path.** Runs when the trusted assessment blocks. | Part of Dec 5's 8,646 s admission; never finished on Dec 2. [Blocked](../analysis/likeness-runs/2026-12-05-mw-angels-blocked.md#counts-diagnostic-loops-and-the-8646-seconds) | Move to a separate diagnostic command | Proposed |
| C4 | **Category re-plan loop.** Crossing a category threshold re-runs the whole plan up to 8 times, re-scoring everything. | Two fixtures fail since protection raises counts (expected failures) | One relabel at the end of the plan; loop to `_archive` | Call-out, after protection is observed |
| C5 | **Dead close-rival Review path** (`_initial_core_close_rival_review`, `initialTrustedCoreReviewRelease`, `releasedToRivalReviewPhotoIds`). | Unreachable for new runs; still read by continuity, post-settle, `trusted_source_moves` and recap | Archive after a reader inventory | Proposed |
| C6 | **Protection is not durable.** | The applied Angels catalogue has 0 protected people and photos | Slice 1b: persist protection and provenance without blocking trusted growth | Needs a user decision |
| C7 | **Several scores per photo.** One formula, several reference sets; saved conflict scores can come from intermediate rounds. | [Where scores are produced](#where-scores-are-produced); Dec 6: 112 continuity conflicts, 174 after the post-settle pass | Resolved mostly by C1 and C2: one first-pass score of record | Follows C1, C2 |
| C8 | **Automatic group merging and family/surname inference.** | Not traced; the future state has not selected its removal | Trace what merges and when, then decide | Needs a trace |
| C9 | **Stacked thresholds.** Display bands, legacy category gates, the lower-category override and the orange exception are separate rules. | [Protection and color bands](#protection-and-color-bands) | Future-state open decisions 1 and 3 | Open |
| C10 | **Duplicated work.** Apply recomputes measurement and admission; viewer inputs are sealed in apply and again by the Gallery check. | Dec 6 apply ran admission again for hours. [Timing baseline](../analysis/likeness-runs/2026-12-04-timing-most-wanted.md) | Reuse the reviewed preview plan (A7) | Open |
| C11 | **Observability.** Phases run silent for hours; admission has no sub-timers; console lines have no timestamps. | Dec 6 admission 18,485 s cannot be split between admission and the post-settle pass | Timestamps, phase totals and progress, paired with C1 | Proposed with C1 |
| C12 | **Flow variants and command surface.** SIMPLE, LEAN, FULL and clean-rebase core mode carry different rules; 103 launchers; `normal-rebase` has 32 options and a standard run needs 11. | [Entry points](#entry-points) | Inventory toward one flow; keep one-time utilities outside it (A9) | Open |
| C13 | **Daily intake not traced.** | `normal_import` routes through `reconciliation` and `planner`, not this loop | Trace (A4) | Open |
| C14 | **Universes do not test cast behavior.** | Every destination in the series is Models or `Various/review` | Decide whether Universes seed cast categories (A8) | Open |
| C15 | **Module size.** `_plan_once` is about 2,240 lines; `normal_rebase.py` about 5,730. | — | Extract as each increment touches it | Ongoing |
