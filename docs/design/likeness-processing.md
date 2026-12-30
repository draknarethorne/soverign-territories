# Likeness processing: current state

**Status:** describes how the flow works today. Updated Dec 21, when the
user approved the from-scratch trusted rebase on
`sovfem-1209-l3-20261219-01` (Sovereign Females, LEAN, `females-v1`). It
is updated as each increment toward the
[future state](likeness-processing-future-state.md) lands. It is a
description, not an approval of current behavior. Rules are
owned by the
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership);
runnable syntax by the [likeness guide](../art/likeness.md). Run evidence,
timings and comparisons are in [likeness runs](../analysis/likeness-runs/README.md);
[areas of concern](#areas-of-concern) lists what needs work and links to
that evidence.

## Where likeness work stands (Dec 21)

| Area | State |
| --- | --- |
| Fresh trusted rebase (Most Wanted, Sisters, Angels, Females) | Approved Dec 21. Durable photo protection, one score of record, A15/B2 rivals, nonmoving audit, cast `x_`/`z_` markers and below-minimum Potentials are in the accepted run. The [completed delivery plan](../plans/_archive/completed/2026-12-02-likeness-delivery.md) holds the milestone history and step-back log. |
| Daily intake of new arrivals into a finished library | **Not yet done.** It still uses a separate scoring path (C13) and is held for a later branch as [IU19](../plans/2026-12-11-likeness-open-topics.md#intake). Dec 22 direction: clone the current Universe and run intake into the clone. |
| Untrusted (loose) photos | Held as [LT1](../plans/2026-12-11-likeness-open-topics.md#untrusted-photos); no new matching or grouping rule is selected. |
| Performance and storage | Storage reduced and measured; no general speedup established. Held as [T29/T30](../plans/2026-12-11-likeness-open-topics.md#rebase-performance-and-storage). |
| Gallery/Review cleanup and identity-transfer apply | Held as [LT9](../plans/2026-12-11-likeness-open-topics.md#gallery-and-review). The transfer CLI is fixture-tested only. |
| Universe libraries in place of Production | **Decided Dec 22:** Universes are referenced directly by workspaces; nothing is copied to the old Production root (now `B:\Sovereign Territories Archive`, unused). IU23 is superseded; see the [spine](../plans/2026-11-05-priority-reset.md#dec-22-universes-are-the-library). |

## Current sources and retired concepts

Moved Dec 21 from the archived delivery plan. Older documents contain ideas
that were tried and dropped; reading them as instructions has repeatedly
pulled retired concepts back into new work. Use only these sources, in this
order:

1. The user's latest words, preserved verbatim at the end of the
   [spine](../plans/2026-11-05-priority-reset.md) from Dec 6 onward.
2. The [likeness open topics](../plans/2026-12-11-likeness-open-topics.md)
   item selected for the work.
3. This document: what the code does today and what is implemented.
4. The [processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership)'s
   precedence bullets from Dec 1 onward, read with its Dec 8 reading guide.
5. The [future state](likeness-processing-future-state.md) and
   [cast identities](#cast-identities), for direction.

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
| Family surnames, automatic look-alike association, appearance subgroups | Removed Dec 15 (C8) |
| Category re-plan loop | Reduced Dec 10 (C4) to at most one relabel pass; a remaining mismatch is a warning |
| Old whole-library clean-rebase engine, cast-only seeding, reset from a source snapshot, `rebase-flow`/`lean-continue` recipes | Retired Dec 9-15 (C16) |
| Automatic settlement moves as the target | Replaced Dec 2 by a nonmoving audit; movement code removed Dec 8. Git history keeps it for any separately chosen future maintenance tool |
| Cast-specific admission (`castAdmission`, `cast_route`) and automatic name-to-slot inference | Retired Dec 16-17; Sisters/Angels follow the Model rules |
| Automatic cast-name correction during intake/rebase | Removed in L3: incoming folder names do not rewrite a cast person's recorded names or `z_` history. Explicit identity transfers are separate |
| Daily intake re-processing existing members' outliers | Replaced Dec 2: daily intake does not sweep existing members |
| Scoped red/orange release overrides, Nov 21 cleanup runs | Historical evidence only |
| Migrating or renaming Production's character-named photos | Dropped Dec 8: Production is reference only and will be rebuilt |

## Entry points

| Command | Python entry | Role today |
| --- | --- | --- |
| `bin\library.cmd` (+ `library-preview`, `library-check`) | `likeness_library\normal_import.py` | Routine daily intake of selected arrivals; named-folder recovery modes |
| `bin\normal-rebase.cmd` | `likeness_library\normal_rebase.py` | Routine SIMPLE whole-library rebase; used for the Most Wanted baseline |
| `bin\people-gallery.cmd --check` | `gallery_maintenance.py` | Separate Gallery maintenance check; no matching |
| `bin\people-gallery-review.cmd` | `likeness_library\review_gallery.py` | Read-only Gallery/Review viewer |
| `bin\universe-sandbox.cmd` | `likeness_library\universe_sandbox.py` | Builds disposable Sandbox Universes |
| `bin\likeness.cmd` | `tools\art\likeness.py` | Manual inspection and maintenance (general domain only) |
| `bin\library-legacy.cmd` | `library_sync.py` | Removed Dec 15 |

The experiments package and its 14 launchers were retired Dec 7 (C17).
There were 107 `bin\*.cmd` launchers before that. The old whole-library
engine (clean-rebase core mode, `rebase-flow`, `lean-continue`,
`rebase-replay`, `sandbox-rebase` and the legacy `likeness` subcommands) was
retired Dec 9 (C16), so one decision path remains: the SIMPLE path
(`normal_rebase` / `normal_import`, which reaches `normal_admission`,
`named_intake` and `reconciliation`/`planner`). The text below records the
Dec 7 state where it mentions clean-rebase.

## SIMPLE rebase flow

```mermaid
flowchart TD
  A[Source inventory and SHA-256] --> B[Classify sources: IDs, versions, aliases, holds]
  B --> C[Prepare natives: detect, crop, quality]
  C --> D[Measure embeddings]
  D --> E[Trusted assessment: one leave-one-out pass with protection]
  E --> F[Fresh release selection and frozen cores]
  F --> G[Bounded two-round admission]
  G --> H[Final audit: flags red/orange members, moves nothing]
  H --> I[Post-audit core check: warning only]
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
| 5 | Trusted assessment | `named_intake.assess_trusted_sources` | Supported/rival/hold per trusted photo; planned durable protection for eligible green, yellow and orange first-pass photos |
| 6 | Release and cores | `_fresh_gallery_assessment` | Released membership; frozen identity cores |
| 7 | Admission | `normal_admission.two_round_plan` | Gallery, Review or Various placement per candidate; a blocked trusted assessment also invokes deep joint diagnostics unless explicitly deferred |
| 8 | Final audit | `_final_audit_plan` -> `normal_admission.final_audit_passes` | Nonmoving: flags red/orange planned Gallery members with their best rival in `finalAudit.flaggedMembers`; never changes a decision, cluster or core |
| 9 | Post-audit core check | `normal_rebase._plan_once` | Lists folders left without a qualifying core after the final audit in `finalAuditLostCoreWarnings`, as a warning that does not block publication. No photo is re-scored: trusted decisions are final from step 5 (C2) |
| 10 | Bind and check | `_check_frozen_consistency` | Bound moves; retained members checked against frozen cores |
| 11 | Publish (apply) | transaction, viewers | Moves, derivatives, Gallery/Overview/Review, receipt and recap |
| 12 | Verify | `--check`, `people-gallery --check` | Installed receipt and Gallery maintenance state |

`_plan_once` is about 2,240 lines (`normal_rebase.py` is 5,723). Daily
intake (`normal_import`) routes through `reconciliation.plan_reconciliation`
and `planner`, not `two_round_plan`; its named recovery path uses
`two_round_plan`. Intake's step order has not been traced in the same detail.

## Long-running reconciliation

The trusted-source assessment (step 5) is now one pass (C1, installed-verified
Dec 7). The remaining repeated work is below.

| Mechanism | What it does | Benefit | Concern |
| --- | --- | --- | --- |
| Two-round admission | Routes the admission candidates (existing Gallery, Review and Various photos) through `plan_reconciliation` twice. Trusted named-folder photos are not candidates; they are `trusted-source-retained`. Each trusted assessment routes its one photo through it | Second round sees first-round placements | Dec 6 routed only 3 candidates, yet the admission phase took 18,485 s; the sub-step timers (C11) will show where |
| Final audit | Re-scores every planned Gallery member once; nonmoving since Dec 8 | Flags outliers | Recorded 0.0 s on Dec 6 (then called settle); re-scores protected photos for flags only |
| Post-audit core check | Compares the final-audit cores with the first-pass cores | Shows folders left without a core | Warning only; no re-scoring since C2. The final audit exempts trusted photos, so only untrusted-formed folders can lose a core |
| Deep joint diagnostic | Joint regrouping triggered by an assessment blocker | Explains blockers | Ran without finishing or an ETA in the Dec 2 expanded preview, which was stopped (C3) |
| Category re-plan | Re-runs the whole plan, up to 8 times, when a category threshold is crossed; preparation is reused | Relabels categories | Repeats measurement, trusted assessment and admission; did not trigger on Dec 6 or in the slow runs; cost 47 s on Clean, Dec 7 (C4). Reduced Dec 10 to one relabel pass; a category that still differs is a warning |
| Apply | Recomputes measurement and admission | Detects drift since preview | Roughly doubles end-to-end time (C10) |

Removed in C1 (recoverable from commit `55da9b2ce`): the
withdraw-and-reassess loop, joint restoration and the final rejected
recheck. On Dec 5 they made about 11,000 assessment calls and lost 3
cores; on Dec 6 they changed one decision of 907.

## Protection and color bands

| Safeguard | Where it applies today |
| --- | --- |
| Trusted-arrival protection (green/yellow/orange) | Durable since C6 (Dec 8), accepted with the Dec 21 fresh rebase. The first pass labels the photo `trustedInitialProtection`; publication writes the photo `protected` flag with a rule-named `protectionProvenance`, which later runs and the viewers read. The old clean-rebase `protection.plan_protection` path was retired with C16. See [trusted auto-protection](#trusted-auto-protection-slice-1) and C6. |
| Protection on landing in a Gallery | Not implemented ([LT2](../plans/2026-12-11-likeness-open-topics.md#untrusted-photos)). |
| Cast (Sisters/Angels) | Trusted cast photos follow the Model rules; identity-level slot protection remains. See [cast identities](#cast-identities). Accepted with the Dec 21 fresh rebase. |
| Rejections, workflow selections, cores | Honored by classification, admission and the final audit's rival reporting. |

| Band | Score | Used for |
| --- | --- | --- |
| Green | >= 0.55 | Display, decisions |
| Yellow | >= 0.30 | Display, decisions |
| Orange | >= 0.15 | Display, decisions |
| Red | < 0.15 | Display, decisions |
| Purple | < 0.05 (strict subset of red) | Display, trusted-source pool release check |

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
Trusted named-folder assessment no longer uses these route gates: since
L3 (Dec 17) every trusted folder, Sisters and Angels included, is placed by
its own display band and A15/B2 only. Untrusted intake still uses the
route gates above. A trusted purple photo stays nonvoting in its named
identity, like red; only an A15 move takes it elsewhere.

## Cast identities

Sisters and Angels are Models that hold a character slot (user decisions
Dec 9 and Dec 15). Implemented in L3 and accepted with the Dec 21 fresh
rebase; installed identity-transfer apply/undo is not yet proven.

**Layout.** A cast folder is named by character, `<Angels|Sisters>\<Character>`.
It holds the slot marker `x_<character>.txt` and, in its `gallery` folder,
the person file `z_<person>.txt`. The `z_` file keeps the person's original
name and history; the catalogue person records the category, character,
marker hash and run ID.

**Forming a new cast identity.** A trusted named source folder carries
`x_<character>.txt`; Universe import keeps it, with the folder's `z_` file,
beside the images as `Various\<Name>`. The rebase preview
([`cast_markers.validate`](../../tools/art/likeness_library/cast_markers.py))
resolves the character against the cast heroes: each
`data/art/_sets/<group>/[<division>/]<slug>/_hero.json` that carries
`castCategory` (`Sisters` or `Angels`). The slug is the hero folder name and
the cast folder is the capitalized slug. The preview stops
before anything moves when:

- a marker sits in a folder with no incoming photos;
- a folder has more than one `x_` or more than one `z_` file;
- the marker name is invalid or names no known character;
- two folders mark the same character;
- the character is already cast in the catalogue or on disk.

Marker and `_hero.json` hashes join the replay binding (`castSource`,
`castSourceSHA256`; receipts before December 23 recorded `kit` and
`kitSHA256`). The apply moves the marker,
keeps the source `z_` bytes (or creates one from the folder name) and
journals both in the same publication.

**Existing cast.** A cast folder already in the library needs no marker and
is processed as trusted cast. A slot changes holder only through
`bin\likeness.cmd transfer` (promote, demote, swap, undo), never through a
marker: the `x_` marker stays with the slot, the person's tree and `z_`
history move together, the `z_` file gains a dated line and photo names do
not change. Demotion picks the category from the policy's usable-photo
ranges. See the [command table](../art/likeness.md).

**Photo rules.** Trusted cast photos use the same bands, A15/B2 rival rule
and trusted protection as Models. Cast admission, cast seed and core
release, the cast receiving lock, automatic cast binding and new-name rival
stops are retired. The remaining cast `categoryPolicies` values are
safeguards: `identityProtectedByDefault` blocks automatic merge, split and
transition of a cast identity, and `automaticPhotoRoutingEnabled: false`
holds daily-intake moves into a cast Gallery. Untrusted arrivals keep these
until the L4 untrusted-gate redesign; no legacy cast gate returns unless a
run shows it is needed.

**Photo names.** Photos carry the person, not the character:
`<person>_image_<id>`.
[`originals.person_prefix`](../../tools/art/originals.py) reads the `z_`
person and falls back to the folder name only when no `z_` file exists;
`originals.library_prefixes` lets a character-prefixed photo be renamed to
the person. When an apply places photos in an identity folder with no `z_`
file, `normal_products.stage_missing_person_files` writes one in the same
publication; afterwards the `z_` file is relied on. A `z_` file with content
still takes the person name from its file name. Generated outputs are named
by character.

**Workflow selections.** `workspaces.json` stores each character's chosen
photo by file name; `comfy_workflows.reconcile_photos` finds a renamed photo
again by the id in its name (`photo_key`). Selecting by photo id is open
topic [LT3](../plans/2026-12-11-likeness-open-topics.md), coordinated with
Beacon.

## Trusted assessment in code

Step 5 is `named_intake.assess_trusted_sources`. Line links are to the
current working tree. The worked examples are in the
[MW Angels runs](../analysis/likeness-runs/README.md).

| Stage | Exact code entry | Behavior |
| --- | --- | --- |
| Build the initial reference | [`normal_rebase.py:2772`](../../tools/art/likeness_library/normal_rebase.py#L2772), [`reconciliation.py:102`](../../tools/art/likeness_library/reconciliation.py#L102) | Caller binds trusted folder IDs, original SHA-256 and prepared measurement SHA-256. Strict trusted IDs become anchors after quality, stale/ambiguous, membership and duplicate checks. |
| Select voters | [`reconciliation.py:151`](../../tools/art/likeness_library/reconciliation.py#L151), [`audit.py:136`](../../tools/art/likeness_library/audit.py#L136) | Strict references use `anchors_only=True`. Eligible trusted anchors seed the normalized mean; this is not a new robust majority/representative selector. Anchors are exempt from the later leave-one-out core filter. |
| Bind candidates | [`normal_rebase.py:2806`](../../tools/art/likeness_library/normal_rebase.py#L2806) | Carries quality, explicit Review, rejection, workflow and photo-lock state. Caller records manual identity protection separately and clears candidate `identityProtected` for assessment, not the stored identity lock. |
| Two passes | [`normal_rebase.py:2822`](../../tools/art/likeness_library/normal_rebase.py#L2822), [`named_intake.two_pass_band_assessment`](../../tools/art/likeness_library/named_intake.py#L973) | The first pass places every photo against the initial anchors; the second rebuilds cores from the first pass's band voters and places again. Both call `assess_trusted_sources` with `protect_initial_core=True`, which requires unique stable IDs and bound original/measurement hashes. |
| Independent comparison | [`named_intake.assess_trusted_sources`](../../tools/art/likeness_library/named_intake.py#L491), [`normal_admission.py:544`](../../tools/art/likeness_library/normal_admission.py#L544) | Each assessment excludes the candidate ID, original bytes and prepared measurement bytes from **every** reference, then rebuilds each normalized mean. No self-vote or duplicate vote. |
| Missing/quality evidence | [`named_intake.assess_trusted_sources`](../../tools/art/likeness_library/named_intake.py#L491) | A missing home reference or a lost rival without trusted bindings yields a hold. A lost trusted rival uses an independent span upper bound; bounds are not identity scores or votes. Single-face quality is required. |
| Band placement | [`named_intake._band_placement`](../../tools/art/likeness_library/named_intake.py#L635) | One rule for every trusted named folder, Sisters and Angels included. A15 move first; then a recorded rejection holds; then an own score of orange or better is `supported` and votes, whatever the rivals. Red and purple stay nonvoting in their supplied identity (`namedGalleryNonvotingEligible` or `namedReviewEligible`). |
| Protection | [`named_intake._band_placement`](../../tools/art/likeness_library/named_intake.py#L635), [`named_intake.initial_photo_protection`](../../tools/art/likeness_library/named_intake.py#L623) | A supported photo with reference quality, no rival bounds or lost references, no opt-out and no existing lock, workflow, explicit Review, stale-rejection or same-content flag receives `trustedInitialProtection`. It votes because it is supported, not because it is protected. |
| Rival placement | [`named_intake.trusted_source_moves`](../../tools/art/likeness_library/named_intake.py#L1029) | A15 (`_trusted_rival_move`): a green rival that leads by 0.15 or more, is a trusted folder in the same run and faces a photo whose own band is at least two below green gets the photo in its Gallery as a protected voter (`trustedRivalMove`, provenance `movedFromFolder`; core builds include it via `trusted_rival_move_sources`). B2 (`_trusted_rival_flag`, `_trusted_rival_home`): a rival two or more display bands higher records `trustedRivalFlag`, shown as "Rival conflict"; a red or purple photo stays in its supplied identity as a nonvoter (`trustedRivalHome`). Selected intake and rebase share this function. The legacy rival Review route and cast exceptions were retired in L3 (Dec 17). |
| Unformed named folders | [`named_intake.unformed_named_evaluation`](../../tools/art/likeness_library/named_intake.py) | Dec 18 (step 2): a trusted named folder below the formation minimum still goes through no matcher on either path. It moves as one identity to the policy's `unformedNamedIdentity` category, and the catalogue person is flagged `unformedNamed` (nonvoting: no core, reference, rival or A15). It upgrades and clears the flag once a later trusted run reaches the minimum. Missing or duplicate unformed decisions (`unformedNamedSourceBlockers`) and a duplicate keeper (`require_no_unformed_duplicate_keepers`) stop the run. |
| One decision per pass (C1) | [`named_intake.assess_trusted_sources`](../../tools/art/likeness_library/named_intake.py#L491) | Within a pass, each ID is assessed once, in sorted order, against the same references, with itself left out; no photo is re-scored after another fails. C6b carries eligible protection provenance through the move plan and persists it in the catalogue; the user's opt-out remains authoritative. |
| Continuity and publication | [`named_intake.initial_trusted_core_continuity`](../../tools/art/likeness_library/named_intake.py#L894), [`normal_rebase.py:2840`](../../tools/art/likeness_library/normal_rebase.py#L2840) | Reports protected and lost initial voters and disconnected core groups. A lost voter blocks publication (`trustedSourceAssessmentPublicationBlocked`); a disconnected core also blocks except in a disposable no-backup experiment, which keeps both components for human review. |
| Post-audit core check (C2) | [`normal_rebase.py:3476`](../../tools/art/likeness_library/normal_rebase.py#L3476) | No second assessment. When the final audit ran and the first pass did not block, trusted holds and rival moves are publishable placements. Folders left without a qualifying core after the final audit go to `finalAuditLostCoreWarnings` (console, receipt and recap); they do not block. Apply marks those people with `finalAuditWarning` (folders in `finalAuditWarningFolders`), which the Overview card shows as a "Core warning" badge. An approved Review photo that became a final-audit reference still raises. Selected recovery uses the first-pass assessment and cores. |
| Apply gate | [`normal_rebase.py:4544`](../../tools/art/likeness_library/normal_rebase.py#L4544) | Reject a blocked preview before preparation, matching or publication. This guard stays. |

The initial core seed scores in `audit_person` and the later independent
trusted scores are different observations. The selected future reference
direction must not simply assume the current all-eligible-anchor mean is a
validated outlier-resistant representative.

### What depends on the loop

| Dependency | What must remain or deliberately change |
| --- | --- |
| `test_reconciliation.py` single-pass tests | C1 rewrote the trace test to one pass and the first-pass voter test to "final without reassessment", and deleted the four tests of withdrawal, joint restoration and later-round release. The unavailable-rival bound tests now pass the weak folder as unavailable directly. |
| Historical receipts | `priorAssessment`, joint voter IDs and the "restoring its vote" hold remain readable in old receipts and the recap; the new normal path no longer produces them. |
| [`test_reconciliation.py:236`](../../tools/art/likeness_library/tests/test_reconciliation.py#L236), [`test_reconciliation.py:1988`](../../tools/art/likeness_library/tests/test_reconciliation.py#L1988) | Separate deep-diagnostic restoration/regrouping tests. Moving diagnostics out of routine processing is not permission to delete their evidence/maintenance capability. |
| [`test_reconciliation.py:2775`](../../tools/art/likeness_library/tests/test_reconciliation.py#L2775), [`test_reconciliation.py:1191`](../../tools/art/likeness_library/tests/test_reconciliation.py#L1191) | Prepared-content exclusion and missing independent home hold are invariants, not loop behavior to remove. |
| [`test_fresh_rebase_integration.py:2547`](../../tools/art/likeness_library/tests/test_fresh_rebase_integration.py#L2547), [`test_fresh_rebase_integration.py:2624`](../../tools/art/likeness_library/tests/test_fresh_rebase_integration.py#L2624) | Both selected intake/rebase published first-pass conflict evidence. Retired in L3 (Dec 17) with the legacy trusted route; lost voters and disconnected cores still block. The final-conflict fixtures that assumed a second assessment call were deleted with C2. |
| [`normal_named_import.py:500`](../../tools/art/likeness_library/normal_named_import.py#L500) | Selected named intake shares this function, initial protection and continuity block. Ordinary loose intake's reconciliation path is not this trusted loop; full intake sequencing remains A4. |
| [`normal_rebase.py:3254`](../../tools/art/likeness_library/normal_rebase.py#L3254), [`normal_rebase.py:3949`](../../tools/art/likeness_library/normal_rebase.py#L3949) | Apply compares initial continuity/assessments, recovery and post-audit core warnings with preview. Any changed producer needs explicit binding compatibility; old blocked previews must not become publishable through changed code. |
| [`normal_recap.py:1128`](../../tools/art/likeness_library/normal_recap.py#L1128), [`test_normal_recap.py:325`](../../tools/art/likeness_library/tests/test_normal_recap.py#L325) | Recap consumes protected/lost IDs and disconnected core groups (released/conflicted IDs retired in L3). It distinguishes provisional flows from installed placements and displays historical withdrawn assessments. |
| [`named_intake.py:3057`](../../tools/art/likeness_library/named_intake.py#L3057), [`maintenance.py:386`](../../tools/art/likeness_library/maintenance.py#L386) | Trusted moves publish `trustedSourceVote` only with voting/source/measurement/reference bindings; rival evidence is `trustedRivalFlag`/`trustedRivalMove` (`trustedCoreConflict` retired in L3, Dec 17). Protected **nonvoter** audit evidence needs an explicit compatible representation, not a fake vote. |
| [`metadata.py:134`](../../tools/art/likeness_library/metadata.py#L134), [catalogue schema](../../data/art/_schema/likeness-library.schema.json#L71), [`normal_finish.py:238`](../../tools/art/likeness_library/normal_finish.py#L238), [`review_gallery.py:397`](../../tools/art/likeness_library/review_gallery.py#L397) | Catalogue validation, native Gallery and Review display consume those durable vote/conflict fields. Photo protection/provenance is a separate schema concept. Preserve readers and installed safeguards when adding initial protection/nonvoting audit evidence. |

## Where scores are produced

Every score is the same calculation: the cosine similarity between a
photo's centered face vector and a normalized mean of reference vectors.
What differs is **which references** form the mean, and so the number.
There is one formula but several reference sets, so a photo can carry
several different scores at once.

| Producer | References used | Where the number goes |
| --- | --- | --- |
| Trusted first pass, [`assess_trusted_sources`](../../tools/art/likeness_library/named_intake.py#L491) | Strict trusted anchors only ([`frozen_identity_cores`](../../tools/art/likeness_library/reconciliation.py#L172), `anchors_only=True`), excluding the photo's own ID, bytes and measurement ([`refresh_references`](../../tools/art/likeness_library/normal_admission.py#L544)) | `trustedSourceAssessment`; protection, continuity and, since C2, **placement** of every trusted photo |
| Ordinary and cast admission ([`home_score`](../../tools/art/likeness_library/normal_admission.py#L409), [`cast_route`](../../tools/art/likeness_library/normal_admission.py#L435), `two_round_plan`) | Admission references; home excludes own ID and bytes | Admission decisions |
| Overview and Review pages ([`people_gallery.py`](../../tools/art/people_gallery.py#L294), [`review_gallery.py`](../../tools/art/likeness_library/review_gallery.py#L1603)) | Recomputed from the published Gallery folder with [`audit_person`](../../tools/art/likeness_library/audit.py#L109): stored anchors and valid trusted voters seed it, then members at or above the category core threshold join; leave-one-out removes only the photo's own vector | The displayed score and closest matches |
| Automatic photo protection (`named_intake.assess_trusted_sources`; clean-rebase [`plan_protection`](../../tools/art/likeness_library/protection.py#L44)) | SIMPLE trusted named intake protects eligible initial green, yellow and orange photos; clean rebase retains its separate near-duplicate-filtered core rule | Durable `protected` with rule-specific provenance in the catalogue |

Daily loose intake ranks against cores with its own `_rank` helpers in
[`planner.py`](../../tools/art/likeness_library/planner.py#L44) and
[`reconciliation.py`](../../tools/art/likeness_library/reconciliation.py#L439);
A4 still owes that trace.

Measured on the applied Angels Universe, the displayed score matched the
first pass for 685 of 700 home photos, while the post-settle reassessment
that then drove placement differed on 548 of 714. C2 removed that
reassessment. Details are in the
[Universe series](../analysis/likeness-runs/2026-12-05-universe-series.md#scores-on-the-applied-angels-universe).

## Trusted auto-protection (slice 1)

Status: first-pass protection is implemented for SIMPLE trusted named intake.
The first Universe run for the earlier in-run rule is the [MW Angels Dec 6
run](../analysis/likeness-runs/2026-12-06-mw-angels-auto-protection.md).

Rule as implemented in `named_intake.assess_trusted_sources`:

- At the first pass, an eligible trusted named-folder photo whose own score
  is green, yellow or orange is `supported` and carries
  `trustedInitialProtection` (`homeFolder`, `ownScore`, `band`). It votes
  because it is supported, not because it is protected. A rival is evidence
  only: B2 flags it and only A15 moves the photo (the older
  `intakeCoreProtectionConflict` evidence was retired in L3).
- Excluded, keeping existing handling: cast folders; photos already
  protected, workflow-selected or with explicit Review placement; stale
  rejection metadata; rejected identities; no reference quality;
  unavailable rival evidence.
- No trusted photo is re-scored after the first pass: that row is the
  score of record and drives placement (C2; increment c had first exempted
  protected photos). Unverifiable rival evidence still blocks publication;
  it is never hidden by protection.
- The clear-rival release (`_clear_lower_category_rival`) now applies only
  to unprotected photos.
- A trusted photo classified as a rival waits in that identity's Review
  as a nonvoter; it never goes straight into another identity's Gallery
  (selected Dec 7; installed-verified on MW Angels Dec 8). Since Dec 9
  this applies only to cast sources and destinations; see the rival
  placement row above.

`trustedInitialProtection` is an in-run assessment marker. C6b binds its
rule, run ID and score evidence to the planned move; catalogue publication
persists `protected: true` and `protectionProvenance`. The manual opt-out
prevents the automatic rule from protecting that photo.

Still separate from C6: the 2-reference minimum and a rival audit view for
protected imports.

Shared readers that carried the old engine's protection meaning:

- Switched (C6a, Dec 8): `audit.core_excluded_protection` is removed.
  Photo protection no longer drops a photo from core construction
  (reconciliation, normal rebase reference eligibility, CLI audit, Overview
  and Review), and the Review page's "Protected only" state is gone.
  Protected photos remain locked against automatic moves.
- Switched (C6b, Dec 8): trusted named-intake provenance is bound to the
  run's planned moves and persisted during catalogue publication; validation
  preserves legacy provenance and refuses to override an explicit opt-out.
  `protection.describe` reports trusted and legacy provenance, and Overview
  and Review show photo protection.
- The trusted pass still excludes already-protected photos, preserving their
  placement. Whether a trusted hold or rival blocks publication remains the
  separate C7 decision; C6b does not weaken existing publication blockers.

## Areas of concern

Each row is a concern to re-align with the future state. Evidence lives in
the linked run documents; decisions and task status live in the
[priority-reset plan](../plans/2026-11-05-priority-reset.md) and the
[likeness open topics](../plans/2026-12-11-likeness-open-topics.md). "Next" is a
proposal until the user selects it. The archived
[likeness milestones](../plans/_archive/completed/2026-12-02-likeness-delivery.md#concern-and-task-map)
record how each concern was assigned to L1-L5.

| # | Concern | Evidence | Next | Status |
| --- | --- | --- | --- | --- |
| C1 | **Repeated reassessment of trusted folders.** The withdraw-and-reassess loop, joint restoration and the final rejected recheck re-score every voter round after round, protected photos included. | Dec 5: about 11,000 assessment calls and 3 lost cores. Dec 6: about 1,800 calls; 159 protected photos re-scored and kept. [Blocked](../analysis/likeness-runs/2026-12-05-mw-angels-blocked.md), [Dec 6](../analysis/likeness-runs/2026-12-06-mw-angels-auto-protection.md) | One leave-one-out pass; loop removed (recoverable from `55da9b2ce`; there is no code `_archive`) | Implemented and fixture-tested Dec 7. On the Duvals input, admission fell from 976 s to 17 s and the block did not recur ([Duvals](../analysis/likeness-runs/2026-12-07-mw-duvals-timers.md)). MW Angels Dec 7: admission 105 s (Dec 6: 18,485 s), not blocked, 0 lost cores; apply 1,666 s (Dec 6: 20,204 s); installed and Gallery checks pass at `b767ecffd` ([MW Angels Dec 7](../analysis/likeness-runs/2026-12-07-mw-angels-confirmation.md)) |
| C2 | **Second, post-settle trusted reassessment.** Repeated C1 against settled cores and drove placement. | Dec 6: re-scored all 907 photos after settle moved nothing; changed one final status. Angels: differed from the first pass on 548 of 714 photos. MW Angels Dec 7: 103 s of the 105 s admission, while settle moved nothing; changed one final status ([MW Angels Dec 7](../analysis/likeness-runs/2026-12-07-mw-angels-confirmation.md)). Dec 7 publication-timer receipt: own-score drift between passes up to 0.043 with nothing moved; the one changed decision was rival to hold. [Dec 6](../analysis/likeness-runs/2026-12-06-mw-angels-auto-protection.md), [series](../analysis/likeness-runs/2026-12-05-universe-series.md#scores-on-the-applied-angels-universe) | First pass final for every trusted photo; lost cores after settlement become a warning | Implemented and fixture-tested Dec 7, in two steps. Increment c (`a9fd6d43f`) stopped re-scoring protected photos. Then the post-settle pass was removed, together with the settled-core recovery re-plan, cast recovery recheck and red check; they now use the first-pass assessment. Settlement exempts trusted photos, so lost cores can come only from untrusted-formed folders: `settleLostCoreWarnings` lists them without blocking, at the user's request. One fixture fixed: a plan the old pass blocked is now publishable and its category re-plan applies. Installed-verified on MW Angels at `fc108470d`: admission 2.6 s (was 111.9 s), 0 lost cores, first pass identical to the earlier run, one placement changed ([MW Angels C2](../analysis/likeness-runs/2026-12-07-mw-angels-c2.md)). Settlement itself remains until the untrusted flow is discussed. Lost-core warnings appear in the receipt, console and recap. Apply also writes an optional `settleWarning` field (`runId`, `reason`) to each affected catalogue person; the Overview card shows it as a "Core warning" badge. Each rebase apply replaces the field for all people; library intake leaves it alone |
| C3 | **Deep joint regrouping diagnostic inside the routine path.** Runs only when the trusted assessment blocks, in normal-rebase and named import. | Part of Dec 5's 8,646 s admission; never finished on Dec 2. No run has blocked since protection and C1 (Duvals, Clean, MW Angels Dec 7), so removing it cuts complexity and the risk of an hours-long blocked run, not routine time. [Blocked](../analysis/likeness-runs/2026-12-05-mw-angels-blocked.md#counts-diagnostic-loops-and-the-8646-seconds) | Retire to git history; a blocked run stops and lists its blockers; drop `--skip-joint-diagnostic` | Implemented and fixture-tested Dec 7: about 2,800 lines removed from `named_intake`, `normal_named_import`, `normal_rebase` and both recaps; a blocked preview stays blocked and apply is refused; old previews show a "retired" note. Blocked previews no longer show the per-photo history that only that column displayed |
| C4 | **Category re-plan loop.** Crossing a category threshold re-runs the whole plan up to 8 times, repeating measurement, trusted assessment and admission (preparation is reused). The category depends only on photo count. | Two fixtures failed once protection raised counts (expected failures); C2 fixed one, and one remains. Clean, Dec 7: one extra pass, 47 s. The slow runs (MW Angels, Sisters, Duvals) did not re-plan. [Clean](../analysis/likeness-runs/2026-12-07-mw-clean-timers.md) | One relabel at the end of the plan; loop to `_archive` | Implemented and fixture-tested Dec 10 on both trusted paths (rebase and selected named import): at most one extra planning pass, reusing preparation, applies the category the final count requires (`categoryRelabel`; its first-pass timings are `categoryRelabelPhaseLog`). A category that still differs after that pass no longer blocks publication: it is listed in `categoryMismatchWarnings` (receipt, console and recap), and a later run relabels it, at the user's request. An older preview with the retired `formationReplan` history must be previewed again |
| C5 | **Dead close-rival Review path** (`_initial_core_close_rival_review`, `initialTrustedCoreReviewRelease`, `releasedToRivalReviewPhotoIds`). | Unreachable for new runs after C1: it needed a `priorAssessment` marker only the removed loop wrote | Remove; history in git | Removed Dec 7 with increment c, together with the `initialTrustedCoreClearRival` marker it read and its recap line; two tests that exercised it only through injected markers were deleted |
| C6 | **Protection is not durable.** | The applied Angels catalogue has 0 protected people and photos | Dec 8 decision: the single photo `protected` flag with rule-named `protectionProvenance` (first rule: trusted named intake, green/yellow/orange); protected photos stay put, keep any vote they have and never block publication by protection status alone; person `namedIntake` is the trusted-identity marker; viewers show both; old-engine readers switched | C6a core-eligibility change and C6b durable trusted-photo protection implemented and fixture-tested Dec 8; accepted with the Dec 21 fresh rebase |
| C7 | **Several scores per photo.** One formula, several reference sets; saved conflict scores can come from intermediate rounds. | [Where scores are produced](#where-scores-are-produced); Dec 6: 112 continuity conflicts, 174 after the post-settle pass | Resolved mostly by C1 and C2: one first-pass score of record | Trusted photos have one score of record; candidate issues warn when a safe per-photo outcome exists (L1). Accepted with the Dec 21 fresh rebase. Remaining detail: the first pass scores against `initial_cores`, while placement and recovery use the frozen `cores` (normally the same folders, built separately) |
| C8 | **Family surname naming, automatic look-alike association, and appearance subgroups within an identity.** | The prior family writer linked similar but distinct people; the subgroup model recorded subsets within one person. Neither is required for per-photo voting or rival evidence in the retained timing runs. | Removed the writers, persisted fields, policy, and Gallery/Review/recap surfaces. Per-photo membership still carries assignment, voting and rival/conflict evidence. Recorded name provenance, normal formation and explicit actions remain. | Implemented Dec 15; accepted with the Dec 21 fresh rebase |
| C9 | **Stacked thresholds.** Display bands, legacy category gates, the lower-category override and the orange exception are separate rules. | [Protection and color bands](#protection-and-color-bands) | Future-state open decisions 1 and 3 | Open |
| C10 | **Duplicated work.** Apply recomputes measurement and admission; viewer inputs are sealed in apply and again by the Gallery check. | Dec 6 apply ran admission again for hours. Dec 7 MW Angels apply recomputed it in 102 s; publication took 1,361 s of the 1,666 s apply ([MW Angels Dec 7](../analysis/likeness-runs/2026-12-07-mw-angels-confirmation.md)). [Timing baseline](../analysis/likeness-runs/2026-12-04-timing-most-wanted.md) | Reuse the reviewed preview plan (A7). Lower priority now: the recompute costs about 290 s; the Gallery check re-reads about 5 GB to hash images | Open |
| C11 | **Observability remains incomplete.** Some console output still lacks timestamps; product/workflow staging remains a broad timed step, and receipt/recap are outside the publication total. | Dec 6 admission 18,485 s could not be split; later admission timers explain the post-settle cost | Timestamps, full phase totals and progress, paired with C1 | Admission sub-step timers and superseded re-plan phase logs are implemented and fixture-tested. Publication sub-step timers were measured in the [MW Angels publication run](../analysis/likeness-runs/2026-12-07-mw-angels-publication-timers.md): publication 1,379 s, with product/workflow staging 974 s and viewer finalization/report binding 315 s. The run report holds the breakdown and limits; broader wall-time coverage remains open |
| C12 | **Flow variants and command surface.** SIMPLE, LEAN, FULL and clean-rebase core mode carry different rules. Split into C16 to C20 on Dec 7. | [Entry points](#entry-points) | Inventory toward one flow; keep one-time utilities outside it (A9) | Split |
| C13 | **Daily intake not traced; two scoring engines.** | `normal_import` and parts of admission score through `api.plan_reconciliation` (`likeness.py` engine; five calls in `normal_admission.py`), while trusted photos use `named_intake.assess_trusted_sources` | Trace (A4); converge on one shared assessment (future state) | Open. This is the next likeness branch: daily intake, [IU19](../plans/2026-12-11-likeness-open-topics.md#intake), held until selected |
| C14 | **Cast behavior differs between fresh-build and clone-rebase scenarios.** | Current `castAdmission` still gates fresh-source release in `normal_rebase`; `normal_import` and `named_intake` route candidates through cast-specific admission; policy validation retains Sisters/Angels Gallery gates. A Dec 10 source search found no `x_*.txt` reader under `tools/art`. | Inventory the active intersections, define fresh marker-based cast creation separately from cloned existing cast, and approve replacement behavior before removal. Do not equate selected Model-like trusted rules with completed L3 work. | Resolved in code Dec 15-17 (user decisions): markers form new cast and stop on an already-cast character, existing cast needs no marker, slot changes go through `likeness transfer`, and cast-specific admission is retired. See [cast identities](#cast-identities). Accepted with the Dec 21 fresh rebase |
| C15 | **Module size.** `_plan_once` is about 2,240 lines; `normal_rebase.py` about 5,730. | — | Extract as each increment touches it | Ongoing |
| C16 | **Old whole-library engine.** `clean-rebase` (via `sandbox-rebase`, `rebase-flow`, `lean-continue`) resets Working to originals and rebuilds every identity. SIMPLE does not import it. Both are Sandbox-only. | `clean_rebase.py` 4,819 lines, `rebase_flow.py` 743, `rebase_recap.py` 2,120, `rebase_manifest.py` 2,257, `refinement.py` 573. Largest SIMPLE run so far: about 1,060 photos; full Sandbox: about 3,300 | Retire after SIMPLE passes a full-library Universe run (needs separate approval). Old rules and their purpose: [legacy rules reference](likeness-legacy-rules.md) | Retired Dec 9 (L2) by user direction; see the [legacy rules reference](likeness-legacy-rules.md#retirement-candidates) |
| C17 | **Experiments package.** Shadow, trial, reformation, realignment and packet tools, plus clean-rebase's `--regroup`/`--directed` modes. | 15,196 lines; 14 launchers; 38 compatibility shims; not imported by SIMPLE | Remove; history retained in git at the parent of the removal commit | Removed Dec 7 in `d15305b06`: 118 files (about 24,900 lines) deleted, 22 edited; targeted tests pass. Saved regroup/directed runs are now refused; `library-legacy` lost its reconcile step. Leftovers: `reference_report.py` (unused; removed Dec 15), the directed-only quality-disposition action, `lean-continue --undone-quality-run` |
| C18 | **Three processing profiles.** `full`, `lean` and `fast` are distinct processing profiles; "SIMPLE" is not a profile. | All 21 Universe receipts are `lean`; `fast` skips preparation and defers framing, while `full` uses full preparation storage/evidence | Keep all three selectable; use `lean` as the routine CLI default, with `fast` for already-prepared proofing and `full` for diagnostics | Decided Dec 10 by the user. Both routine CLI parsers already default to `lean`; a focused test now locks this. |
| C19 | **normal-rebase options and root lifecycle.** | `--fresh-source-release`, `--trusted-named-intake`, and `--reconsider-holds` remain explicit; fresh release already enables hold reconsideration. Fresh/trusted modes require `is_sandbox_working_path`, which currently accepts both legacy Sandbox Working and flat Universe roots. `--release-named-category` is the remaining force-category override; historical release-chain options and `--skip-joint-diagnostic` are already retired. | Reconcile new-library build, cloned-library rebase, and incremental intake before changing defaults or relocating the force override | Paused Dec 10 at the user's request for a scenario review; held as [LT12](../plans/2026-12-11-likeness-open-topics.md#rebase-performance-and-storage) |
| C20 | **Unused and old-engine policy keys.** | `familyNaming`, `groupCastReviewEnabled`, `highCastSimilarityMinimum` and `smallGroup*` are absent from the active policy and runtime readers. C8 also removes `lookalikeGroups`. | Remove only proven-unused policy/UI surfaces; retain active cast/category policy until its approved replacement | Remaining cleanup is paused with C19 ([LT12](../plans/2026-12-11-likeness-open-topics.md#rebase-performance-and-storage)) |
