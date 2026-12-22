# Likeness legacy rules: reference for retirement

This is a reference record, not a rule. It lists the gates and thresholds
inherited from the old whole-library engine and the older cast caution, what
each appears to have guarded against, and whether the current rules cover the
same risk. Use it when retiring the old engine
([C16, milestone L2](../plans/_archive/completed/2026-12-02-likeness-delivery.md#milestones))
and when writing the Sisters/Angels and daily-intake rules. The current rules
are in the [processing contract](../art/likeness-processing-contract.md) and
the [current state](likeness-processing.md).

Source: a read-only code and document inventory on Dec 9 at `0a9292e42`.
"Inference" marks a conclusion that was reasoned from evidence but not traced
fully. Policy keys are in
[`likeness-engine-policy.json`](../../data/art/likeness-engine-policy.json).
Line numbers drift; search for the name.

## Working view (user, Dec 9)

A Sister or Angel is a Model with a character slot. The extra caution on
cast admission and voting came from older logic, and the problems it
answered came from daily intake of untrusted Various/Gallery photos. The
Dec 9 rules handle misplaced trusted photos well. An untrusted image may
need slightly different handling from a misplaced trusted image; that is
tested when daily intake (L4) gets the same treatment.

## Main findings

- **Cast caution retired in L3 (Dec 17).** `normal_admission.cast_route`,
  its cast-only first pass and the `castAdmission` policy block are gone
  (user option B). On rebase admission Sisters and Angels receive photos
  under the Models lower rule: orange floor, a decisive lead, otherwise
  nonvoting Review. Cast Gallery members stay fixed except by red release
  or an explicit action. Publication allows entry into a cast Gallery only
  for a recorded normal admission. The values below are kept as L4 input
  for untrusted intake gates.
- **The Dec 9 rival rule does not cover cast yet.** Cast sources and
  destinations keep the Dec 7 rival Review. Whether A15/B2 replaces the old
  cast caution is a Sisters/Angels decision, not a fact today.
- **Silent dependencies** (removing these changes behaviour without an
  error):
  - `groupCastReviewEnabled` defaults to on when the key is missing
    (`policy.classify_category`). It must stay `false`, or the default must
    change, before the key is deleted.
  - `identityActions.settlePassMaximum` switched the nonmoving audit on.
    Replaced in L2 by the boolean `finalAuditEnabled`.
  - `lookalikeGroups.automaticAssociationEnabled` previously ran during
    finalization; C8 removed this writer and policy.
  - `categoryPolicies.*.identityCoreMinimumSimilarity` decides which photos
    vote in every reference core, trusted ones included.
  - `identityProtectedByDefault` is what `planner` uses to decide "cast".
- **Hidden import chains:** `actions.py` lazily imports
  `quality_disposition`, which imports `clean_rebase`; `normal_rebase`
  (released-cohort mode) and `movement_history` import
  `sandbox_red_release`. Cut these before deleting the modules.
- `tools\art\likeness.py` is the current path's API module. Only its legacy
  subcommands retire.
- Bands are already in one place (`scoreBands`). Gates are not: see the
  tables.

## Cast (Sisters/Angels) caution

| Rule | Value | What it guarded against | Current path reads it? | Covered by current rules? |
| --- | --- | --- | --- | --- |
| `categoryPolicies.{Sisters,Angels}.galleryAdmissionEnabled` | true | Lets a qualified photo enter a protected cast Gallery automatically; without it cast Galleries cannot grow. Initially off; Angels turned on Oct 22, Sisters by Nov 18 | No: retired Dec 16 | Replaced by the Models lower rule (Dec 17) |
| `castAdmission.reviewMinimum` | 0.35 | Weak resemblance filling cast Review | No: retired Dec 17 | Models orange floor and decisive lead. L4 input for untrusted intake |
| `castAdmission.minimumIndependentReferences` | 2 | One look-alike photo carrying a cast placement (Dec 6) | No: retired Dec 17 | Not replaced; L4 input for untrusted intake |
| `castAdmission.approvedClosePairs` | Drakness / Nyxene | Real-life sisters scoring as each other (0.54 vs 0.32); allows an unconfirmed, nonvoting, unprotected Gallery entry instead of blocking (Nov 18) | No: retired Dec 17 with the optimistic, supported, ambiguous and named admission modes | A close pair now goes to nonvoting Review under the Models lead rule |
| Cast seed/core release | Seed: false / 9 / 0.60; core release: below the category core minimum | Oct 28 cast-seed experiment: top cast photos kept as an untouchable core during a rebase | No | Retired in L3: initial source selection uses the shared red/orange/unscored band rules |
| `highCastSimilarityMinimum` | 0.55 | Near-miss look-alikes flooding cast; a group must be green before cast Review | Partly: inert in group classification; live in the nonvoting-hold cast lock | Equals green; could read `scoreBands.green` (inference) |
| `castReviewMinimum` | 0.30 | Lower floor for group-to-cast Review | Inert (group cast Review off) | Equals yellow. Untrusted only, if group cast Review returns |
| `smallGroupMaximumUsablePhotos` / `smallGroupCastReviewMinimum` | 4 / 0.40 | Small groups needing a stricter cast floor | Read but gated off | Untrusted only |
| `groupCastReviewEnabled` | false | Whole-group cast Review, replaced Nov 8 by per-photo association | Yes, as the off switch | Silent dependency (default on) |
| `runtimeSettings.rematch` / `rematchCast` / `castMerge` | 0.48 / 0.50 / 0.55 | Legacy `rematch`, `sort` and clean-rebase merge thresholds | No | Retire with the legacy commands |
| `runtimeSettings.different` | Brielle Carter / Draknara | Two people who must never merge or cross-admit | Yes | Not by Dec 9. Dropped Dec 9 by user decision: source curation handles it |
| `categoryPolicies.*.identityProtectedByDefault` | cast true | Cast identities are not stripped; new cast folders are created protected | Yes; trusted candidates are overridden to unprotected in `normal_named_import` | Trusted non-cast: protection on bind. Cast: rebase admission receives under the Models rule (Dec 17); other Gallery entry still relies on it |

## Per-category gates

| Rule | Value (Sisters/Angels; Models; Prospects; Potentials) | What it guarded against | Current path reads it? | Covered by current rules? |
| --- | --- | --- | --- | --- |
| `photoRouteMinimum` / `photoRouteMargin` | 0.50/0.10; 0.40/0.10; 0.35; 0.30 (Artists 0.50/0.15) | Weak matches promoted into higher categories | Yes: margin in `trusted_vote_continuity`; minimum in the planner, identity maintenance, `evaluate_photo_route` and the diagnostic fragment floor in `reconciliation`. `named_intake` no longer reads them (Dec 17). The optional `galleryAdmissionMinimumSimilarity` override was removed Dec 17 | Trusted placement uses bands and A15/B2; still the cast floor and daily-intake routing |
| `reviewRouteMinimum` / `reviewRouteMargin` | Models 0.30 / 0.05 | Floor for proposing a Models Review | Yes: planner | Untrusted only |
| `mergeMinimum` | 0.65; 0.55; 0.48; 0.48 | Two people fusing into one identity | Yes: group attachment and fragment proposals | Not by Dec 9 (per photo); identity formation and daily intake |
| `identityCoreMinimumSimilarity` | 0.38; 0.38; 0.20; 0.20 (Artists 0.15) | Weak photos voting and drifting the reference | Yes: every reference core | Silent dependency; the per-category values are the fragmentation the user wants removed |
| `reviewSuggestionBelowSimilarity` / `splitCandidateBelowSimilarity` | 0.15/0.15; 0.30/0.15 | Outliers marked for Review or split | Partly: `normal_finish.check_batch` recommendations | Overlaps the orange/red bands; consolidation candidate |
| `automaticMerge/Split/PhotoRoutingEnabled`, `reviewAdmissionEnabled`, `unmatchedOutlierSplitEnabled` | Cast and Artists off; others on | Automatic removal from or entry into cast and Artists Galleries | Yes: publication permission gate. Daily intake (`normal_import`) holds a move into a cast Gallery; rebase admission is exempt as cast receiving (Dec 17) | Not replaced; kept as the cast safeguard until L4 untrusted gates. A missing key errors rather than loosening (inference) |
| `minimumUsablePhotosForOutlierActions` | 4; 5; 4; 4 | Outlier actions on tiny folders | Yes | Shared; keep |
| `categoryAssignmentRules` | Potentials 3-4, Prospects 5-9, Models 10+ | Category of a newly formed identity (Nov 30) | Yes | Current rule |

## Routing, protection, audit and families

| Rule | Value | What it guarded against | Current path reads it? | Covered by current rules? |
| --- | --- | --- | --- | --- |
| `photoRouting.lowerCategory` | orange floor; lead > 0.01 | Dec 1 routing down a category; never lowers cast gates | Yes | Current rule |
| `photoRouting.reviewMinimum` / `automaticRouteMinimum` / `minimumMargin` / `minimumOwnCoreLead` / `namedReviewMinimum` | 0.30 / 0.40 / 0.10 / 0.10 / 0.25 | Ambiguous rivals | Yes, including the A15 next-rival margin | Current; overlaps bands |
| `lookalikeGroups` | 0.30; 0.40 to <0.55; 5 photos; automatic on | Look-alikes recorded as families instead of merged | No | Retired by C8 |
| `familyNaming` | on; 0.40; >0.35 | Cast-surname inheritance for Model look-alikes | No | Retired by C8 |
| `protection.automatic` | `independent-gallery-loo-v1` | Nov 3 automatic core protection during a rebase | No (only caller is `clean_rebase`) | Replaced by `initial_photo_protection`, which skips cast: decide for cast |
| `protection.identityBlocksAutomaticMoves` and the photo-protection keys | all true | D15 protection meaning | Yes: `maintenance` | Current rule |
| `rebaseProtection` (injected, not a policy key) | Nov 3 trial values | Core-only rebase protection | No | Retire with its validator |
| `identityActions.settlePassMaximum` | 1 | Former settlement loop; then the audit switch | Yes | Replaced in L2 by `finalAuditEnabled` (true) |
| `identityActions.autoMerge*`, `split*`, `matchReviewMinimum`, `intakeReleasePotentialMaxPhotos` | 0.55/0.10/2; 0.15; 0.30; 1 | Merge/split automation in daily intake | Partly; `independentEvidenceMaximumSimilarity` (0.95) is live for cast witnesses | Untrusted only |
| `runtimeSettings.minFace` / `multiFace` / `dominantFaceSecondaryMaximum` / `odd` / `alike` / `singles` | 60 / 0.30 / 0.50 / 0.15 / 0.30 / 0.35 | Face quality; legacy command thresholds | Partly: face quality live; `odd` in viewers | Cannot delete `runtimeSettings` wholesale |

## Hard-coded values

| Where | Value | Note |
| --- | --- | --- |
| `named_intake.TRUSTED_RIVAL_MOVE_LEAD` / `TRUSTED_RIVAL_FLAG_BANDS` | 0.15 / 2 | Current Dec 9 rule, in code; move into the policy |
| `likeness.py` text verdict | 0.55 "the same person" | Legacy; retire or read the green band |
| `reconciliation.py` fallbacks | core 0.30; orange 0.15; yellow 0.30; `cast_merge=0.55` | Used only when no policy is passed (inference); remove with `plan_legacy` |

## Retirement candidates

**Status Dec 9 (L2, C16):** retired, with the code in git history. That
covers every old-engine module, the subcommands and launchers listed below,
`quality_disposition`, `sandbox_red_release`, `movement_history`,
`red_release_diagnostic`, `rebase-replay` and `storage-experiment`, plus the
removed policy keys (group cast Review, `highCastSimilarityMinimum`,
`castReviewMinimum`, `familyNaming`, `protection.automatic`,
`rebaseProtection`, runtime `singles`/`rematch`/`rematchCast`/`castMerge`/
`different`). Still present:
- `likeness seed`, used by `library-legacy` (both removed Dec 15, L2
  old-engine cleanup);
- the runtime key `alike`, read by calibrate/compare/crosscheck (and `group`
  until Dec 15);
- cast seed/core release in `normal_admission` (retired in the Dec 16 L3
  shared-band slice);
- `rebase_manifest`, `sandbox_baseline` and `rebase_recap`, which live code
  uses (I6); `rebase_manifest` was removed Dec 15.

Dropping `different` removed the Brielle Carter / Draknara block; source
curation now owns that pair.

**Old engine only** (no importer outside the old engine, its tests or its
launchers):

- Modules: `clean_rebase.py`, `refinement.py`, `family_tree.py`,
  `legacy_reconciliation.py`, `lean_continue.py`, `tools\art\rebase_flow.py`
  (internals not read).
- Legacy `likeness.py` subcommands: `clean-rebase`, `rematch`, `singles`,
  `merge`, `alike`, `sort`, `seed`, `sisters`, `pairs`, `lookalikes`,
  `family-preview`, `rebaseline`, `sandbox-reset`.
- Functions and keys: `policy.evaluate_cast_admission`,
  `normal_admission._apply_cast_seed`, the seed keys, the `rebaseProtection`
  validator, `familyNaming`, `protection.automatic`, and the runtime keys
  `rematch`, `rematchCast`, `castMerge`, `singles`, `alike`.
- Launchers (inference: they wrap old flows): `sandbox-rebase`,
  `lean-continue`, `rebase-flow`, `sandbox-red-release`,
  `red-release-diagnostic`, `rebase-manifest`, `sandbox-baseline`
  (`rebase-manifest` was removed Dec 15).
- Tests: `test_cast_admission`, `test_clean_rebase`, `test_lean_continue`,
  `test_rebase_flow`, `test_saved_membership_evidence`, and the old-engine
  parts of `test_cast_workflow`, `test_rejections`, `test_clean_preparation`.

**Detach first:** `quality_disposition.py` (imported lazily by
`actions.py`), `sandbox_red_release.py` (released-cohort mode in
`normal_rebase`, and `movement_history`), the red-release and seed parts of
`normal_admission.py`, and `protection.plan_protection` (`context()` and
`_independent` stay).

**Shared, keep:** `likeness.py` (API), `normal_admission`, `planner`,
`reconciliation`, `policy`, `named_intake`, `normal_rebase`,
`normal_named_import`, `normal_finish`, `normal_import`, `maintenance`,
`identity_families`, `identity_maintenance`, `clean_preparation`,
`sandbox_baseline`, `rebase_recap`, `audit`.

## Open questions

For the Sisters/Angels rules (Dec 9 decision, see the
[cast design](../plans/_archive/superseded-library/likeness-cast-and-rebuild.md#decisions-dec-9): trusted cast
works like trusted Models; untrusted gates get a new simpler rule in L4):

1. Decided: trusted cast follows the trusted Model rules; no automatic cast
   admission caution for trusted intake.
2. Decided in principle: A15/B2 applies to trusted cast. Still to settle in
   implementation: whether cast identity protection blocks an A15 move out
   of a cast folder.
3. The Drakness/Nyxene close-pair exception: not used by trusted intake;
   revisit only if the untrusted redesign needs it.
4. Decided in principle: trusted cast photos get photo protection like
   trusted Models.
5. The cast seed/core release: retired in the Dec 16 L3 shared-band slice;
   initial source selection follows the same bands as Models.

For retirement (L2), all decided Dec 9 by the user:

1. Decided Dec 9: remove the group cast Review path and its keys
   (`groupCastReviewEnabled`, `castReviewMinimum`, `smallGroup*`); the
   nonvoting-hold cast lock reads the green band instead of
   `highCastSimilarityMinimum`. Implemented Dec 9.
2. Decided Dec 9: replace `settlePassMaximum` with an explicit final-audit
   switch and rename the `settle-pass-1` timing/receipt step to the final
   audit. Implemented Dec 9: `identityActions.finalAuditEnabled` and the
   `final-audit` phase; the recap still reads old `settle-pass-1` receipts.
3. Decided Dec 9: retire released-cohort mode with the red-release flow in
   C16, including `movement_history.py` and `red_release_diagnostic.py`
   (both serve only red-release Sandbox runs) and their launchers.
   Implemented Dec 9.
4. Decided Dec 9: drop the `different` list; source curation handles it.
   Implemented Dec 9.
5. Decided Dec 9: retire automatic look-alike association together with C8
   in L2. Removed Dec 15; per-photo rival/conflict evidence remains.
6. Decided Dec 9: trusted placement uses only the score bands and A15/B2.
   Remove from the trusted path the reduced placement core
   (`identityCoreMinimumSimilarity` filtering in
   `reconciliation.frozen_identity_cores`), the Potentials
   `photoRouteMinimum` self-support floor, the per-category
   `photoRouteMargin` and the `two_round_plan` routing result. The reduced
   core answered untrusted photos polluting Production; a library built
   from scratch out of trusted folders does not have that problem. The
   placement reference (decided Dec 9) is built in two passes using only
   the bands: pass 1 scores each photo against every other photo in its
   folder (face-quality holds excluded, the photo itself always left out);
   pass 2 rebuilds the reference from the photos pass 1 would make voters
   (orange or better and not moved by A15) and places against that. This
   matches the final voting reference, so placement and Review page scores
   agree. Purple decided Dec 10: it stays home as nonvoting, like red.
   Implemented Dec 9 (L2), fresh rebase only: `assess_trusted_sources`
   gains `band_only`, used by `normal_rebase` in two passes
   (`band_reference_sources` selects the pass-2 reference). Models,
   Prospects and Potentials photos skip `two_round_plan`, the route floor and
   margins: orange or better votes, red stays nonvoting at home, A15 moves
   and B2 flags as before. Since Dec 10, purple also stays home as a
   nonvoting member (the reruns released only 2 combined photos, both with
   no match above 0.15 anywhere). The
   `intakeCoreProtectionConflict` "close rival" evidence is no longer
   produced on this path; B2 is the review flag. Correction: the trusted
   pass-1 core already kept every anchor (`anchors_only` skips the
   core-minimum filter), so the missing piece was pass 2, not a reduced
   core. Sisters/Angels kept the earlier route until L3; since Dec 17 they
   use the band route too, and the earlier route (`band_only=False`,
   orange rival margins, rival Review, `trustedCoreConflict`) is deleted.
   Since Dec 10 `normal_named_import` uses the same two-pass band placement
   (shared `named_intake.two_pass_band_assessment`); its trusted-red
   candidates, red routing preview and red-release staging are retired,
   and on both paths only single-face supported photos join the voting
   core (a match-only orange photo stays home nonvoting).
7. Decided Dec 9: replace per-run centering (the mean of every usable photo
   in the run, `engine.Space`) with one fixed, versioned reference mean
   (`general-v1`). The per-run mean came from the old whole-library engine,
   where the population was always the large Production library; in small
   runs one identity dominated it and collapsed that identity's scores
   (Molly: median 0.156 in `duvals-20261209-01`, 0.605 in
   `combined-20261209-01`, same files). Built once from the kept Universes'
   measurements with named identities weighted equally and unassigned usable
   faces as one capped group; tracked data, rebuilt only deliberately as a
   new version, with a drift warning in the run report.
   Refined Dec 9 after measurement: one reference per population, not one
   for everything. Adding People to the women's reference raised green
   rivals in the combined run from 4 to 48; People's own reference sits 0.51
   from the women's (Duvals' broken run mean sat 0.43). The repository keeps
   a registry of named, versioned references (`females-v1` first, from the
   kept non-People Universes). Each Universe pins one at creation (required
   choice): a registry name, or `self`, where the first run builds the
   reference from its own population (at least 20 named identities with 5+
   usable photos each; measured within about 0.10 of the full reference)
   and adds it to the registry. Narrower runs must pin a registry entry; no
   blending (for Duvals, more fallback weight was always better). The pin
   stays as a library grows: freezing at 29 identities and adding the
   Females moved the reference 0.097 and changed 12 of 3,466 photos at the
   voting edge. Each run reports drift and identity growth and notes when
   drift passes 0.10 or identities double; rebuilding is a previewed,
   approved new version. Test Universes normally pin `females-v1` so
   comparisons isolate rule and input changes. The user approved this as
   the way forward while remaining unsure about the long term; revisit at
   L5 with the library-organization decisions.
   Implemented Dec 9 (L2): `females-v1` written from
   angels, combined, both duvals, female, both mw and sisters (83 named
   identities with 5+ photos, 123 unassigned). `universe-sandbox` requires
   `--centering-reference NAME|self` and pins it; `normal-rebase` in a
   Universe stops without a pin, checks the reference's face model and
   records `centeringReference` (version, hash, drift, identity growth,
   notices) in its receipt. A `self` reference is stored with its library
   (`_likeness\centering-reference.json`) after the first successful apply;
   copying one into the registry is a deliberate manual step for now, not
   automatic. Rebuilds use `bin\centering-reference.cmd` (preview first).

For daily intake (L4): replace `mergeMinimum`, `reviewRouteMinimum`, the
automatic merge/split flags, `autoMerge*` and the cast gates with a simpler
untrusted rule built on the current bands (Dec 9 decision); bring a legacy
gate back only when a run shows it is needed.

Not verified: `rebase_flow.py` internals, every threshold inside
`clean_rebase.py`, and exact policy JSON line numbers.
