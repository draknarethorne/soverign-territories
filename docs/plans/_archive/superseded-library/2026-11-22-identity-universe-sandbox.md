# Nov 22: identity-universe sandboxes (Angelica first)

**Status:** dropped (archived Dec 16 in the holding-plan cleanup). Earlier status: holding (historical run evidence and deferred universe work;
not another active queue)

**Dec 16 archive record (user-approved dispositions):** archived because its universe experiments are superseded by the shared engine and the L1-L5 milestones. Open tasks:

| Task | Disposition |
| --- | --- |
| IU21 | Moved to [likeness ideas](../../ideas/likeness-and-library.md) |
| IU18 | Dropped: the L3 `z_` naming and explicit identity-transfer actions replace automatic name correction |
| IU20 | Dropped: the library is rebuilt from scratch, not cloned from Production |
| IU12/IU19 | Dropped: routing follows the shared engine (L1); IU12/IU19 continue in the spine (L4) |

The rest of this file is historical evidence, not instructions.

**Dec 2 precedence:** start at the
[likeness delivery plan](../../2026-12-02-likeness-delivery.md) and
[likeness design](../../../design/likeness-processing.md); the
[processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership)
owns selected rules. Earlier universe sequences, numeric gates, singleton
formation, seed instructions and automatic release/settlement movements below
are dated evidence, not normal-flow instructions. Initial matching and rebase
pooling remain distinct from the nonmoving audit. The shared engine and durable
trusted protection are not yet delivered; the expanded preview stopped without
apply. IU3–IU5 and IU11 remain holding. Preserve the open IU18, IU20 and IU21
work here and the transferred IU12/IU19, IU10, IU14–IU16 and RA2d/RA2j owners;
this notice does not complete or activate them.

**Owner:** RA2d analysis and rule decisions; RA2j tooling. Production and the
main Sandbox are read-only inputs. The user authorized overnight tooling and
experiments in a separate disposable universe sandbox. No Production or main
Sandbox mutation, no new intake from Production, and no commit or push of
private images.

## Problem

Angelica was never brought in as a named identity. Various photos were added
incrementally, grouped under the lower gates of the time, and that Prospect
was promoted to Angels/Angelica. Later Various photos landed wherever they
scored. The result is a contaminated "Angelica universe": genuine Angelica
photos are spread across other identities (for example Fia Hadley), and
lookalikes sit inside Angelica at 0.5–0.6.

The Nov 22 feedback rebase showed that releasing members and rescoring them
against a top-9 seed does not untangle this. Most released photos returned
to the Gallery or filled Angelica's and Drakniss's Review. The user reverted
that rule (`castAdmission.seedEnabled: false`); see the
[focused SIMPLE contract](2026-11-16-simple-review-and-tuning.md#nov-21-red-member-release-planning).
The face model scores facial structure similarity; it cannot separate
0.5–0.6 lookalikes reliably. Human selection or rejection is the reliable
signal there.

## Goal

Provide a repeatable, fast, bias-free way to study any named identity's
universe on a small subset. That makes it possible to try gates and seeding
strategies in minutes, compare results against the main Sandbox, and carry
proven changes back to the full rebase. Angelica is the first case study.

## Proposal

### Universe selection (generic for any identity)

1. **Seeds:** the named identity, plus user-listed related identities.
2. **Seed photos:** photos whose pre-rebase (post-intake) owner is a seed
   identity, plus photos currently placed in a seed identity's Gallery or
   Review in the latest main-Sandbox rebase. Photos are mapped by stable
   photo ID to their pre-rebase source rows.
3. **Expansion:** add identities whose centroid or any member scores at the
   configured band (default yellow, ≥0.30) or better against the seed
   centroid or members. A bounded second hop uses green only, unless
   configured otherwise. Unassigned Various photos at the band are included.
   Orange-band identities are listed as interesting but not included by
   default, because orange covers most of the library.
4. **Evidence:** every included identity and photo records its reason, hop and
   best score. The original bytes are verified by SHA-256 against the
   pre-rebase inventory before copying.

### Universe sandbox layout

- **Location:**
  `B:\Sovereign Territories Universes\<ID>\Sovereign Territories Sandbox\Working`.
  It is outside the main Sandbox, but the existing Sandbox-only tools accept
  it.
- **Contents:** pre-rebase originals; the sealed LEAN preparation, reused by
  content hash so intake does not rerun; the face cache and evidence; a
  universe manifest; and an HTML membership report with thumbnails grouped by
  original and current owner.
- **Reports:** the full SIMPLE GUI set (Gallery, Overview, Review, history),
  the rebase recap and the audit, the same as in the main Sandbox.
- **Modes:**
  - *blank:* all photos go to `Various/gallery` with no catalogue or history;
    every identity name is new.
  - *named:* the same, plus empty `Various/<Seed>/gallery` staging folders for
    the user's hand-picked core (protected named intake under the existing
    named-incoming contract).
  - *empty:* a brand-new sandbox with the valid layout, configuration and
    report roots, but no photos, catalogue, cache or history. The user drops
    originals into `Various/gallery`, or named folders, and the ordinary intake
    or SIMPLE rebase then prepares and processes them from scratch. Its first
    use is the user's own set of 345 originals, which includes Angelica photos.

### Experiments

1. **Blank slate:** no history and no bias. Which Prospects and Potentials
   form, and how do Angelica's original members distribute?
2. **Gate variations:** rerun blank with alternative formation and entry gates
   (for example green formation for Potentials, a higher cast-entry bar,
   single-photo on or off) and compare the resulting groupings.
3. **Hand-picked core:** the user places chosen Angelica photos in
   `Various/Angelica/gallery`. Everything else stays in `Various/gallery`.
   Check whether a clean core attracts the right photos and repels lookalikes.
4. **User-supplied original set:** in an *empty* universe sandbox, the user
   drops in their 345 originals; intake and rebase process them with no
   history. This gives a bias-free run on genuine source files alongside the
   automatic snapshot.
5. **Second identity:** repeat for another cast identity (for example
   Sisters/Nyxene) once the tool is proven.

### Systematic outputs

- A per-run comparison: universe photo → original owner → main-Sandbox owner
  → universe-run owner, with scores and thumbnails.
- Patterns and anomalies, such as smiles or expressions splitting one person,
  lookalike pairs at 0.5–0.6, and photos that move between runs. Each is
  compared with the main Sandbox and paired with suggested corrective rules.
- Before the next full rebase, the configuration changes the evidence
  supports. Each change remains the user's decision.

## Tasks

These are executed through spine tasks IU1–IU5 and listed here as the contract:

- **IU1 Universe builder:** `tools\art\likeness_library\universe_sandbox.py`
  and `bin\universe-sandbox.cmd`, with preview/apply/check, selection report,
  byte-verified copy, sealed-preparation reuse and help entry. Tests are
  required.
- **IU2 Blank-slate Angelica run:** build `angelica-20261122`, then run SIMPLE
  preview, apply and check. Publish the GUI reports and recap.
- **IU3 Gate variations:** at least two alternative gate sets on the same
  universe; compare the runs.
- **IU4 Hand-picked core:** prepare the named staging and a candidate sheet;
  the user selects; then run and compare.
- **IU6 Empty universe sandbox:** `--mode empty` creates a ready-to-intake
  sandbox (layout, configuration, report roots, no photos). The user supplies
  the 345-original set, and ordinary intake or rebase processes it from scratch.
- **IU5 Findings report:** patterns, anomalies against the main Sandbox,
  causes and proposed configuration or rule changes for user review before the
  next full rebase.

## Acceptance

- The universe manifest and `--check` re-verify every copied byte; Production
  and the main Sandbox are unchanged.
- Each run's GUI pages and recap load in a browser with thumbnails.
- The findings report links every claim to run evidence; recommendations are
  proposals until the user accepts them.

## Nov 22–23 results (IU1, IU2, IU6 done; IU3–IU5 open)

**IU1** `bin\universe-sandbox.cmd` (`universe_sandbox.py`) supports blank,
named and empty modes, `--source-folder`, a separate `--hop2-band`, a
membership report and `--check`. A copied sealed preparation can be reused in
another Sandbox Working at the same relative path; apply checks it against
the originally recorded path. 1,372 likeness tests and `bin\check.cmd` passed.

**IU2 automatic Angelica universe** (`angelica-20261122`): all 11 listed
names resolved. 67 identities (12 named plus 55 at hop 1) and 1,200 photos
were included, 105 near-misses listed and 35 exact copies excluded. The
blank SIMPLE run `universe-blank-01` reused the preparation (preview 65 s,
apply 28 min, mostly report publication) and formed **163 Potentials, no
Prospects**: 43 single-photo, 76 of 2–4 photos, 21 of 5–9, 11 of 10–19 and
12 of 20 or more. Angelica's 61 original members split across 28 Potentials
(largest share 14). No Angelica core formed.

**IU6 Most Wanted** (`most-wanted-20261122`): all 345 originals from
`B:\Most Wanted` were copied byte-verified (275 distinct; 69 duplicates
archived). The fresh LEAN run `most-wanted-blank-01` (preview 19 min, apply
8 min) formed 121 identities (119 Potentials, 2 Prospects; largest 10).
Angelica's 59 originals split across 35 Potentials. One photo was held out
because it is the Angelica workflow photo, which the rebase refuses to
rename; it is preserved under `Held-Out\` with a README.

**Comparison:** 273 of the 275 distinct Most Wanted photos exist in the
library. Their original owners were Various 117, Angelica 59, Draknoxa 19,
Jacinta Alden 13, and about 30 others in ones to sixes. The automatic
universe contains 199 of the 273. The 74 missing ones all score below yellow
against the Angelica seed (22 orange, 52 red); in the main Sandbox, 13 of
them sit in Draknoxa and 7 in Cleo Reyes. The automatic universe also adds
1,001 photos not in Most Wanted (Drakniss 322, Ione Brantley 160, Harlow
Chase 100, haniya 94, Ravaelle 79, ...), so yellow against any single seed
photo is far too broad. The small clusters are stable across both runs; for
example, Lena Lockwood's 6 all land together in the other run's Paige Pryce.

**Early findings for IU5:**

- With no history, the confirmed formation gates (Potential needs every
  member yellow, Prospect needs every member green) shatter one person into
  many small Potentials. Even groups of 20+ stayed Potentials because not
  every member reached green against the group. The model consistently finds
  the same small sub-clusters, such as expression, angle or lighting sets,
  but the all-members gate never joins them.
- Universe expansion needs a tighter rule, for example a green threshold
  against the seed centroid or at least N seed photos matching at yellow.
- Workflow-selected photos block blank runs; a sandbox-only exemption is a
  user decision.

## Nov 23 universe-testing feedback

The user's [universe-testing note](#universe-testing-feedback---verbatim) adds
decisions and tasks. Request coverage:

| Request | Disposition / owner |
| --- | --- |
| Workflow photo may be renamed or moved; then auto-select the identity's highest-scoring Gallery photo | **Decision recorded (user).** Supersedes the earlier "propose only, never change configuration" rule for this case. Implementation: IU7 |
| Lessons from automatic and manual universes inform grouping/scoring rules | IU5 findings, then IU10 |
| Most Wanted: clean up duplicates in `B:\Most Wanted`, the universe source and the universe Working, as **first priority** | IU8 |
| Most Wanted holds about 10–15 distinct identities (the roster lists 7–10) | Recorded as user knowledge for IU9 and IU10 evaluation |
| User builds a Most Wanted variation with hand-named "known for sure" folders as seed cores, the rest in `gallery`, and runs it under current rules | IU9 (user staging, then run) |
| Discuss new grouping rules: the earlier loose rules let rivals into Angelica, while the current strict rules fragment | IU10 (RA2d decision, one question at a time) |
| Angelica universe: tighten selection, for example traverse at yellow by group, then require a stricter per-image score against Angelica's top 9; other suggestions welcome; abandon if it cannot be made reliable | IU11 experiment |

Tasks (executed through spine tasks of the same IDs):

- **IU7 Workflow auto-replacement:** when a workflow-selected photo is
  renamed or moved by a rebase, update the workflow selection to the
  highest-scoring Gallery photo of that identity. Record it in the receipt
  and recap, keep it recoverable, and remove the blank-run refusal.
- **IU8 Most Wanted duplicate cleanup:** remove the exact byte duplicates
  (70 files, 275 distinct) from `B:\Most Wanted`, the universe
  `Universe-Source` and the universe Working. Moves must be recoverable,
  hash-verified and logged, never deleted. This is the first priority.
- **IU9 Named-core Most Wanted variation:** the user creates named folders;
  the tooling builds and runs a universe from them under the current rules,
  then compares it with `most-wanted-blank-01`.
- **IU10 Grouping-rule review:** from IU3, IU5 and IU9 evidence, propose rule
  changes that neither fragment one person nor absorb rivals; the user
  decides.
- **IU11 Tighter universe selection:** for example, group-level traversal
  at yellow plus a per-image score against the seed's top 9 at a stricter
  bar. Measure precision and recall against the Most Wanted set, or abandon
  if unreliable.
- **IU12 Native named-folder intake:** the SIMPLE rebase should take
  `Various/<Name>` photos (directly in the folder or in its `gallery`) as
  named intake without a separate `seed` step, instead of silently ignoring
  them. The historical seed workaround is not the selected delivery path.

**Nov 23 Q&A decisions (user):** IU7 scope: universes ignore workflow
protection (identical-copy swaps become unnecessary); automatic workflow
replacement applies only to real Sandbox/Production runs. The Angelica
trusted-core universe is approved (pull per photo against a trusted top-9
core, Draknoxa and Drakniss excluded, suspected-contamination list), IU4/IU11
owners. Order after the worker trial: Angelica trusted-core universe, IU12,
IU10, then RA2o documentation cleanup. Exact answers are preserved in the
[performance plan](2026-10-28-intake-performance.md#nov-23-per-machine-configuration---verbatim-chat-and-qa).

## Nov 23 IU8 cleanup and Most Wanted baseline

`B:\Most Wanted` now holds 275 distinct images. The 70 exact copies moved
recoverably to `B:\Most Wanted-duplicates\` with a hash-verified
`duplicate-cleanup-log.json`, keeping the oldest copy, or the
workflow-selected photo where present. Universe `most-wanted-20261123` was
rebuilt from it.

The first baseline preview stopped safely because the workflow-selected
Angelica photo cannot move. Inside the universe only, it was swapped for its
byte-identical duplicate, with the original kept in `Held-Out\` and a
README. Baseline `most-wanted-baseline-02` used the current rules and one
preparation worker: preview 15m42s, apply 7m00s, check passed. It formed
**121 identities (119 Potentials, 2 Prospects)** from 275 photos, with 6
left in Various and nothing in Review. Sizes were 45 singles, 42 pairs, 17
triples, 5 of 4, 8 of 5, 2 of 6, 1 of 7 and 1 of 10. The user expects 7?15
real people, so the current rules fragment heavily. This is the baseline for
IU9 and IU10.

## Nov 23 IU9 named-core Most Wanted run

The user re-organized `B:\Most Wanted` into `Originals\` (all 275) and
`Various\` with 13 hand-named folders (137 photos, files directly in each
named folder) plus `gallery\` (138 unsorted). The universe tool gained
`--mode empty --source-various DIR`: `DIR\gallery` becomes `Various/gallery`
and each `DIR\<Name>` (or `DIR\<Name>\gallery`) becomes
`Various/<Name>/gallery`, hash- and time-verified; source read-only.
Universe `most-wanted-seeded-20261123` was built from it; the workflow
photo (sorted by the user into Petra Cole) was swapped inside the universe
for its byte-identical copy, as in the baseline.

**Gap found:** the SIMPLE rebase reads only `Various/gallery` and silently
ignored the named folders (preview `most-wanted-seeded-01`: 138 rows, 0
cores, not applied). Named folders need `likeness.py --root WORKING
--no-originals seed --apply` first, which created 8 Prospects and 5
Potentials. The universe README now lists that step. IU12 owns native
handling.

Run `most-wanted-seeded-02` (1 preparation worker, current rules):
preview, apply and check exited 0.

| Measure | Baseline (`most-wanted-baseline-02`) | Named cores (`most-wanted-seeded-02`) |
| --- | ---: | ---: |
| Identities | 121 (119 Potentials, 2 Prospects) | 66 (58 Potentials, 8 Prospects) |
| Single-photo identities | 45 | 36 |
| Two-photo identities | 42 | 12 |
| Largest identities | 10, 7, 6, 6 | 47, 30, 25, 15, 13, 10 |
| Person Review | 0 | 18 |
| Left in Various (gallery/review) | 6 / 0 | 5 / 4 |

Named cores kept 133 of 137 hand-sorted photos; none were released to
Various. Four went to another seed's Review: Fia Hadley 2 to Jacinta Alden,
Freya Hadley 1 and Olivia Vale 1 to Angelica Vale (lookalike candidates for
the user). Of the 138 unsorted photos, 35 joined named Galleries, 14 went
to named Reviews, 80 formed 53 new identities and 9 stayed in Various.
Gains: Nadia Lora +14 (+5 Review), Angelica Vale +6, Cloe Reyes +4, Zara
Lane +3 (+4 Review), Katia Duvanti +3, Jacinta Alden +2 (+2 Review), Petra
Cole +1 (+3 Review), Freya Hadley +1, Amara Cross +1; Lorelei Fletcher,
Amara Berkley, Fia Hadley and Olivia Vale gained none. Unsorted photos that
match no seed still fragment under the all-member-yellow rule (36 singles),
which is IU10 evidence. Human review of the routed photos is pending.

**Main Sandbox storage (Nov 23, user-requested prune):** deleted three
obsolete Working trees set aside by earlier baseline restores
(`Working-before-post-intake-fresh-20261122-02`,
`Working-before-simple-clean-20261119-14`,
`Working-before-simple-clean-newpc-20261120-01`, about 208 GB; B: free
1,055.8 → 1,262.7 GB). Kept: `Working-before-post-intake-fresh-20261122-01`
(the universe tool's pre-rebase receipt and backup evidence), `Source`,
`_baseline-state` and both run folders in Working (the reusable preparation
and the latest applied run). `_source-recovery` (52 GB) was deleted later
the same day at the user's direction.

**Nov 23 user observations on the named-core run (for the next session):**
the 13 named folders became ordinary Potentials/Prospects through `seed`,
not protected seeds. Matching ran two existing-first rounds and reached its
pass cap; each round retired lower-category cores (round 1: Fia Hadley and
Olivia Vale; round 2: Fia Hadley and Freya Hadley), so their hand-picked
members re-matched upward against Prospect cores. Two Fia photos then went
to Jacinta Alden Review and one each from Freya and Olivia to Angelica Vale
Review, although the user observed they score higher with Fia. Settle ran 2
of 3 passes and converged, but it audits only low own-core scores; no
pass audits Review placements whose rival scores higher. IU12 and IU10 own
the fix: treat `Various/<Name>` like Angels/Sisters (a protected core that
is never retired), keep members unless they score low there and high
elsewhere, move or Review only on a clear rival margin, and re-examine
Prospect/Potential size gates.

<!-- markdownlint-disable MD013 -->
```text
I need to step away, but want to circle back on this tomorrow.  I have a few observations about the way things did group that seem odd to me.  I noticed that the more images I had added manually the better the outcome was and only having the 4 images in Fia didn't attrach some and some actually moved in the process.  In the future plans - what I had recommended was that if I provided a named folder that we'd keep those in the core unless they scored low in that identity (as a potential mistake) and high in another.  What I noticed with the ones that move for Fia, that they score lower where they are than with Fia.  Two went to the Jacinta review instead of with the higher scoring Fia.  Was this because of trying to push photos upwards, but that should only apply if it's clear it needs to move up instead of staying.  I suppose that's possible because the Various/named person wasn't treated as an identity coming in (creating a core for that) and then running all the other Various/gallery images through?  Basically, if I have a Various/named person - that's similar like keeping angels/sisters.  That happened in some other cases as well where I see photos in review that for an identity that have a higher rival score somewhere else, and some by a 0.3 margin.  What this tells me is that some existing logic or gates we need to modify - like the requirements around how many images for Prospects and how many for Potentials and such.  Did the process run the iterations to look for these items and audit them?
```
### Expanded Most Wanted trial - preparation verified, matching open

The user authorized a fresh trial through apply and comparison after adding
Sisters/Angels source photos to `B:\Most Wanted`. The inventory contains
1,898 images in 33 named folders (283.1 MiB), including all 248 previous
source hashes and paths unchanged and 1,650 added files. Two videos and one
text file are excluded without modification. These named Various arrivals
are not inherited Production cast slots.

The first empty Universe, `most-wanted-expanded-20261201-01`, stopped before
preparation because three Kylie Voss IDs each had different-byte Facebook
and character-named versions. The user requested a reusable fix. Shared
name classification now recognizes leading-dot Facebook names; trusted
named recovery/rebase prefers one original-style source over character-style
versions in the same Gallery directory. Alternate versions remain separately
hash-bound recoverable duplicate dispositions, not reference votes or
same-photo proof. Cross-owner, direct/Gallery ambiguity, selected references
and protection safeguards remain. The shared regressions passed 495 tests.

Run `most-wanted-expanded-20261201-02` prepared all 1,895 selected inputs with
four workers, then exposed a quality-filtered core-binding defect: Kylie
photo `photo:image_7517986669563913378` had a 56-pixel face, below the
60-pixel threshold. Core reconstruction now verifies that input's hash
without requiring it to appear among eligible voters. Fixture evidence
confirms nonvoting Review disposition, not a relaxed face gate; 320
reconciliation/integration tests passed after this fix.

An independent empty Universe, `most-wanted-expanded-20261201-02`, then
copied all 1,898 originals with manifest SHA-256
`1b90be337dc4a5ee9622a64660557f81efd72726a36a5c925e67c24265bc889c`.
Run `most-wanted-expanded-20261201-03` freshly prepared and sealed 1,895
selected images using four workers at Dec 1 23:40. Its execution session
disappeared before producing a matching preview receipt; no final exit
code or post-preparation error was available. Nothing was applied.
Its preparation manifest SHA-256 is
`b0afed6c9b199a60d23846cae3f5a474939fc6879f445f073e2300ad4f52bfa4`.
Both interrupted trials, console logs and preparation seals remain intact.

On Dec 2 the user explicitly selected continuation with this trial's own
verified preparation. Supported preview `most-wanted-expanded-20261202-04`
uses that seal under a new run ID in the same second Universe; no prior
Universe catalogue, assignments or identity decisions are reused. At 09:49
the matching process remained CPU-active without a progress counter or
final preview receipt. Apply, installed checks, browser acceptance and
comparison remain open. Console logs are outside Working at the Universe
root. The later stop and delivery decision below supersede the then-planned
continuation and apply; this preview is not an apply candidate. Human
identity/crop acceptance and Production remain separate gates.

**Dec 2 live diagnostic, 15:29-15:46:** Nonblocking Python stack samples
showed the existing preview in trusted joint-regrouping diagnostics, repeatedly
building admission contexts during individual voter assessments. Different
candidate keys appeared across samples; this is evidence of activity, not a
completion percentage or proof against repeated work. This diagnostic is
entered after an initial trusted-source or core-continuity publication
blocker. The final receipt is needed to identify the blocker; diagnostic
grouping does not itself authorize publication.

The earlier reformation experiment did measure an exact-output optimization
on 383 saved photos, from 2.412s to 0.177s; that was a different path, not
proof that this trusted-regrouping loop was optimized or rolled back. The
[performance carry-forward](2026-11-16-simple-review-and-tuning.md#simple-performance-carry-forward-retained-pieces-versus-missing-integration)
also distinguishes retained reuse from orchestration gaps. After this bound
run stops, investigate whether the expensive regrouping evidence needs to be
automatic for every blocked preview, while preserving explicit blockers and
the safety checks needed for any apply. Add live progress and measure
candidate-independent reuse before testing bounded parallel assessments.
Any change to diagnostic output or identity behavior requires its own
contract and parity review; do not skip safety gates or edit the live code.

**Dec 2 reassessment:** The applied 248-source receipt contains no
`trustedJointGroupingEvidence`; the blocked joint diagnostic was not needed
for that applied result. Its initial trusted assessment still recorded 156
supported, 61 rival and 28 held of 245 assessed sources. One settlement
pass moved and released zero. This does not prove that the diagnostic is
unnecessary for every blocked case.

The user also remembered optimization of this very diagnostic: preview 29
used early rival rejection to reduce the recorded admission phase from
966.41s to 601.96s versus preview 27, with all 275 diagnostic decisions
and complete evidence equal. Both remained blocked and neither applied;
the phase includes other work and machine load was not controlled. The
earlier reformation optimization above is separate.

Under existing IU19/E4 ownership, reassess purpose before performance:
identify which checks actually change permitted placements or protect sources,
voters and identities; compare a concise blocked result, optional deep
diagnostics and retirement of obsolete diagnostic branches. Preserve
meaningful conflict evidence, explicit blockers and independent safety
gates. Assess whether individual unresolved photos or identities can safely
remain nonvoting or in Review without a global block. Validate both intake
and rebase, the prior small scenario, the expanded scenario, wrong-person
and protected cases, and output/report consumers before selecting behavior
or removing code. The user's exact direction is retained at the end of this
plan; this records open analysis, not an approved policy change or result.

**Dec 2 Sandbox blocker review:** The user also challenges legacy apply
blockers and layered protective logic, not only diagnostic cost. For each
observed blocker, establish the harm it prevents, whether newer trusted
identity/core protection already addresses it, and whether a reversible
Sandbox-only experiment with visible holds is more useful than stopping the
whole apply. Do not presume every legacy assessment is necessary, rebuild the
project from scratch, or promote Sandbox results as Production/daily-intake
safety. Preserve source/transaction integrity and evaluate fragmentation,
cross-identity contamination and the previously tuned 248-photo outcome.
Use available expanded-preview evidence without assuming a missing receipt
exists before choosing a specific change.
Existing IU19/E4 and scenario-acceptance owners retain the work.

**Dec 2 end-to-end reassessment, in progress:** The user extended this review
to the entire active process, including untouched legacy stages and options,
and wants the authorized Sandbox result in Gallery, Overview and Review.
The following is a bounded code trace, not a completed audit or permission to
change Production behavior:

| Area traced | Present purpose and simplification question |
| --- | --- |
| Input and preparation | Preserve source bytes, resolve duplicate claims, prepare usable images and bind a reusable same-Universe preparation. Separate necessary input integrity from costly repeated work. |
| Trusted assessment and grouping | Build trusted cores and assess their sources, including rechecks; the expensive joint regrouping is diagnostic after an initial blocker. Assess individual holds and optional diagnostic evidence rather than assuming either must stop the entire Sandbox. |
| Matching and settlement | The shared planner makes two matching rounds, then a configurable audit-first settlement defaults to one pass. The 248-photo result recorded zero settlement moves; that alone does not establish that the pass is unnecessary for the expanded set. |
| Formation and final checks | Final named category formation can trigger up to eight whole-plan passes, and apply recomputes the bound plan. Investigate whether these repeat full work unnecessarily without compromising deterministic results. |
| Publication and viewers | The transaction stages outputs, checks content bindings and generates the viewers; disposable Sandbox publication is reset-only, not rollback-capable. Distinguish source conservation and transaction integrity from decision-policy vetoes. |

**Dec 2 shared-engine clarification:** The traced ordinary intake and the
rebase's two-round planner both call the shared reconciliation matcher, and
trusted-source assessment also invokes that planner. This is not evidence of
three independent matching engines. However, the entry paths orchestrate
matching differently, and trusted assessment computes additional scores and
can choose a different disposition around the shared result; settlement and
final validation add further decision logic. One shared low-level matcher
therefore does not prove a single consistent end-to-end decision flow. IU19/E4
should identify which differences express the intended trusted/untrusted
policy and which are overlapping legacy machinery, and test cross-path parity
before consolidating or removing any behavior. No actual cross-path outcome
difference is asserted from this trace alone.

The user's Dec 2 two-type starting-population and trusted-protection
clarification is recorded in the
[processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership).
IU19/IU12 own consistent rebase and daily intake implementation and parity;
E4 owns the overlapping code and legacy-path reassessment. This is the
selected target, not a claim that the current preview implements it.

### Dec 2 single path to delivery

**Current delivery sequence:** use the
[likeness delivery plan](../../2026-12-02-likeness-delivery.md), beginning
with the [likeness design](../../../design/likeness-processing.md). The four-point
sequence below is retained as the
earlier outline and evidence context, not a second plan or instruction to
patch the old orchestration instead of building the shared decision layer.
Its purple-retry-only wording predates the separate selected local recovery
for an unresolved trusted reference; the processing contract owns both.

The user no longer wants to rely on an expanded result that lacks the
agreed protection and consistent scoring. With explicit confirmation, stopped
only preview worker PID 52932; shell `expanded-05` exited -1, no preview
receipt exists, and the last logged comparison was 7,800. The run did not
apply. Its console log and same-Universe preparation remain in place; the
preparation manifest SHA-256 remains
`b0afed6c9b199a60d23846cae3f5a474939fc6879f445f073e2300ad4f52bfa4`.
Do not treat the interrupted preview as an accepted result.

1. **Finish the rule contract:** resolve the category-specific color
   boundaries and initial reference-reliability criteria. Preserve the selected
   purple `<0.05`, initial green/yellow/orange trusted-photo protection and
   initial release of reliably scored unprotected non-core purple photos
   without requiring a rival, plus the clarified rebase pool. Unmatched
   released trusted-purple photos wait in `Various/review` with visible
   reasons and are retried with the next intake. Do not invent remaining
   numerical or behavioral decisions.
2. **Implement one complete path:** share matching and category/color
   decisions across daily intake and rebase, differing only in starting
   populations; persist trusted identity/photo protection, including
   non-voters. Replace normal automatic settlement movement with an
   audit-only follow-up surfaced in the GUI. Reassess overlapping legacy
   retries, diagnostics and blockers for their actual purpose; retire or make
   optional only what the selected behavior and evidence support. Preserve
   source, transaction and explicit human-decision integrity.
3. **Prove the rules:** test color boundaries, protected/core and wrong-person
   cases, unscored inputs, audit flags without audit moves and
   daily-intake/rebase parity. Test that only the scoped purple holds retry on
   the next intake, remain visible with reasons if unmatched and do not loop
   within a run. Compare against the earlier small result without assuming its
   outcomes are identity truth.
4. **Deliver the actual Sandbox:** reuse verified same-Universe preparation
   only if its source and recipe bindings remain valid, bind a new plan to the
   completed implementation, apply within the authorized Sandbox and run
   installed checks. Inspect real Gallery, Overview and Review and compare
   photo IDs and original hashes; the user reviews identity and crop quality.
   Production remains separately gated. RA2o reconciles active documentation
   as this path settles, preserving prior evidence and other-machine work.

This earlier sequence is not a second execution path or a claim that the code
or Sandbox acceptance is complete. IU19/IU12 own the shared lifecycle and
installed proof; E4 owns legacy-path simplification; RA2d owns remaining rule
and human-acceptance decisions.

**Dec 2 release decision needs the whole flow:** In response to a premature
either/or rebase question, the user said that only purple should automatically
release based on what they have seen so far, but wants to understand whether
a later stronger rival could release an unprotected orange, red or purple
photo, when that would happen, and whether a settlement pass is needed.
The user subsequently selected an audit-only follow-up: flag potential issues
clearly in the GUI, without automatic settlement moves in normal intake or
rebase. An occasional separate movement-capable maintenance tool is an idea,
not approved implementation or a required monthly run. The user notes that
the movement logic addressed earlier problems and may still be useful as an
on-demand "defragmenter"; assess that value and preserve needed capability or
evidence before removing legacy code. Rebase stays available, but reliable
daily intake should make routine rebases unnecessary.

The user clarified that daily intake does not sweep existing members: a
rebase returns unprotected non-core photos, including orange, red and purple,
to the matching pool. Trusted orange photos protected on arrival stay in
place. A better match can change a pool member's initial rebase placement,
but the later audit does not move it. The user expects unprotected orange
photos usually to come from loose arrivals, and may explicitly release or
reject an orange photo. Whether to limit future reprocessing to red/purple is
an option only if observed churn warrants it, not a selected restriction.
The user selected a narrow automatic retry for a released trusted-purple
photo without a suitable placement: keep it in `Various/review` with specific
reasons, tags and explanations, and reconsider it with the next intake group.
Retain source history and user decisions; this does not select blanket Review
reintake. An unresolved retry waits for a future intake, not another loop in
the current run. The user then selected initial release of reliably scored
unprotected non-core purple photos without requiring an existing rival;
reference-reliability criteria remain open.
Design the audit scope, clear GUI presentation and measurable cost around trusted
auto-protection, unprotected non-core members, new rivals, ambiguous scores
and manual decisions. Current settlement only moves qualifying non-core,
unprotected members below 0.05 to a sufficiently supported non-cast rival;
this describes that phase, not every routing path. The earlier 248-photo
settlement made zero moves, which does not prove an audit is never useful.
IU19/E4 and RA2d retain the remaining design and acceptance work.

**Dec 2 documentation and release follow-up:** RA2o owns reconciling the
current contract, runbooks, phase sheets and live plan summaries against the
selected two-type target; preserve old evidence and user sources as historical,
and archive a plan only after all of its remaining work has an explicit owner.
The [reassessment](../../../art/trusted-identity-grouping-reassessment.md) already
lists concrete conflicting documentation; that inventory is not a completed
reconciliation. Preserve parallel-machine changes and repair links, indexes and
the generated queue when an actual move is warranted.

The user selected a **purple threshold strictly below 0.05**, a very-low red
subset considered for automatic release, and asks to avoid matching photos
that cannot move. Exactly 0.05 is not purple and an unavailable score is not
a band. The existing settlement rule uses that numeric threshold but also
requires a non-core, unprotected photo and a proven non-cast rival; it is not
an implemented purple band or a general trusted-source release rule.
RA2d/IU19 own the operational release conditions and parity, including
missing scores, explicit protection and boundary tests. Separate initial scoring and optional audit
from candidate matching, so protected/core members are not moved merely to
resolve other candidates. Initial trusted-source purple release and the
broader rebase pool are different stages; their exact integration and the
selected unmatched-purple Review retry still require implementation and tests.

The user clarified that **category score gates and color ranges must be one
and the same**, not parallel display and routing thresholds. Categories may
initially use different boundaries, with possible convergence only after
testing. Legacy category-specific gates were designed to protect against
untrusted loose `Various/gallery` arrivals, not trusted folders. Current
policy has global display bands and separate category-routing gates; it does
not yet express the selected purple or unified color-driven behavior.
IU19/E4 own tracing source-specific gate purposes and implementing parity
between displayed bands and score decisions in both entry paths; test each
selected boundary immediately below, at and above it. RA2d owns any later
tested range convergence, not an immediate threshold change. Preserve the
existing small-result and expanded-input comparisons.

**Dec 2 category-color proposal:** The user selected a category-by-category
proposal before implementation. The
[discussion draft](../../../art/trusted-identity-grouping-reassessment.md#dec-2-category-color-proposal)
shows one candidate set of ranges, existing supporting evidence, effects
across both entry paths and audit, and explicit unknowns. It is not approval
of those numbers or a runtime/policy change; RA2d/IU19 own review and tests.
The user selected refinement before deciding. A read-only count of the
applied 248-source receipt's 157 lower-category final settlement score rows
found 76 in [0.30, 0.50) and 11 in [0.50, 0.55). This is not a cast trial
or evidence of correct placements; the proposal now records concrete
protection, rival and category-change consequences.
For the concrete initial-matching example of a Model at 0.33 and a stronger
Angel at 0.49 below the proposed Angel Gallery floor, the user selected the
stronger rival's Review if eligible, otherwise `Various/review`, rather than
the weaker eligible Gallery. This does not authorize audit moves or decide
all cross-category margins and Review gates. The structured response was
`stronger_review`; implementation and parity tests remain open.

**Dec 2 trusted-orange voting:** The user selected initial voting for trusted
orange photos with usable independent evidence and no convincing conflict;
other orange photos stay protected but nonvoting. The structured response was
`qualified`. Scores need candidate-independent evidence, and an unavailable
reference is unresolved, not red or purple. Audit does not revoke protection
or votes. Initial reference-building, conflict criteria and color boundaries
remain open under IU19/IU12 and RA2d; the response does not approve their
implementation details.

**Dec 2 unresolved trusted reference:** The user selected `local_hold` when a
trusted folder has insufficient usable independent evidence or conflicting
groups that do not yield a reliable reference. Preserve the affected photos'
trusted-name association, show an unresolved reason and do not invent scores,
voting or score-based protection; existing manual protections remain. This
condition alone must not block unrelated folders. Reference formation remains
open; the later delegated decision below selects placement and recovery.
IU19/IU12 own consistent intake/rebase behavior and tests, including
no-reference and mixed-folder cases; the structured choice is not proof of
implementation.

**Dec 2 initial trusted reference:** The user selected the proposed direction:
retain a correctly bound existing valid core when available, otherwise build a
provisional representative from a curated trusted folder's usable independent
photos, resisting obvious outliers. Score each photo without itself or
duplicate content, record initial protection and eligible votes, and keep
same-folder pose variants from becoming independent rivals that repeatedly
shrink the core. Unreliable reference cases follow the local hold above.
The user accepts that a wrong majority in their curated input can produce a
wrong starting assumption; scores are not proof of identity. Exact selection,
conflict criteria, boundaries and both-path tests remain open under IU19/IU12
and RA2d. This decision does not approve an untested algorithm.

**Dec 2 initial purple release:** The user selected `release`: a trusted
photo with reliable independent home score <0.05 enters matching on initial
assessment if unprotected and non-core, without requiring an existing rival.
Protected photos and existing cores stay; missing or unreliable scores are
unresolved. If no suitable placement is found, the selected
`Various/review` retry applies. This is separate from the broader rebase pool
and from audit-only follow-up. IU19/IU12 and RA2d own the reference-reliability
criteria, both-path implementation and boundary, protection and no-rival
tests; this is not an implemented result.

**Dec 2 protected-identity growth:** The generic route blocks automatic
admission to a protected identity, whereas staged cast admission has a
separate evaluator. Using the user's delegation to take recommended decisions,
the [selected lifecycle](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership)
permits qualifying additions without unlocking existing photos and without
automatically protecting untrusted arrivals. The same delegation selects
named Review and targeted recovery for new trusted arrivals whose reference
is unresolved. IU19/IU12 retain implementation and parity, including
protected source, rival, local-hold and recovery cases. These decisions do
not implement the behavior or approve a Production run. Reference reliability,
category boundaries and cross-category comparison still require evidence and
tests; do not treat provisional numbers as calibrated.

Important protection distinction: the policy enables automatic protection,
but the documented automatic-protection producer is attached to explicit
legacy reconcile, not the traced SIMPLE rebase staging path. In the previous
248-photo installed Sandbox catalogue, 156 photos carry trusted-source vote
evidence, while zero photos have automatic-protection provenance or a
protected flag and zero identities are protected. Trusted voting, core
continuity and an automatic protection lock are not interchangeable. This is
an observed gap in the user's expected protection, not proof that no other
guards operate. IU19/E4 must determine the intended SIMPLE behavior and
assess future intake and protected/wrong-person cases before relying on
automatic locks to retire other checks.

**Dec 2 trusted-folder protection clarification, not implemented:** The user
confirms a hard requirement to automatically protect incoming trusted-folder
photos whose initial scores are green, yellow or orange from automatic
removal, regardless of whether they are core voters. Red photos do not receive
that protection merely from this rule. Trusted identity continuity is also
required; untrusted loose `Various/gallery` inputs are a separate case. The
earlier request explicitly sought automatic protection during initial trusted
formation; the user's latest clarification makes the non-core and non-red
scope explicit. Existing run-local protection of initially supported core
voters and trusted-vote evidence do not implement durable photo locks.

IU19/IU12 own implementing and testing this trusted-specific lifecycle through
rebase and named intake, later refinement/intake, catalogue persistence and
the viewers; IU9 owns comparison and human review. Keep manual decisions,
quality, duplicate and source bindings distinct from core voting. Resolve
unscored cases and conflicting protection/permission semantics without
inventing a red score or silently overwriting manual choices. The preview
then running could not satisfy this requirement; the later stop and
continuation are recorded below.

A blocked trusted assessment currently constructs provisional moves by
retaining sources at their asserted parent, and excludes those trusted moves
from the preview permission check. Simply deleting the publication refusal
would therefore not publish the independently assessed hold/rival decisions.
If the expanded preview is blocked, inspect its actual blockers and develop
and test a bounded Sandbox disposition rather than treating those provisional
moves as an already validated apply plan.

Two further gaps need follow-up after the live run: the rebase's optional
post-settlement trusted reassessment uses the same potentially large
assessment without the new progress callback; and selected named intake
still invokes the deep joint diagnostic on an initial blocker without the
rebase's preview-only deferral option. The latter is not evidence that the
current rebase used that entry path. Decide whether each reassessment is
necessary before adding progress or making the entry paths consistent.
The initial assessment itself also repeats remaining voters after
withdrawals and can trial joint restoration of voters; deferring the separate
diagnostic does not disable these loops. The live comparison counter includes
these rechecks and has no fixed total.

Still to trace: all blocker origins and downstream consumers, selected named
intake parity, recovery and report side effects, option/default interactions,
and installed Gallery/Overview/Review behavior. Actual expanded-run outcomes,
timings and false-route/fragmentation comparisons remain open.

**Dec 2 stop and continuation:** At the user's request, preview
`most-wanted-expanded-20261202-04` was stopped at 16:03 while executing
read-only joint diagnostics; it did not write a preview receipt or apply.
The existing console log is preserved and the same Universe's preparation
manifest still hashes to `b0afed6c9b199a60d23846cae3f5a474939fc6879f445f073e2300ad4f52bfa4`.
The smaller run's recorded `reconsiderHolds` was true, but fresh source
release enables that setting in both runs even without a separate flag.
The diagnostic is selected by an initial assessment blocker, not by a
dedicated option; changed inputs and implementation prevent isolating the
trigger from the interrupted run.

A trusted rebase preview can explicitly defer deep joint diagnostics with
`--skip-joint-diagnostic`; the initial assessment, displayed blocker and
apply refusal remain. The receipt and recap disclose the deferral. This
supports obtaining the blocker evidence, not bypassing it or approving a
change to identity policy. The same sealed preparation may be reused in
this Universe under a new run ID after focused verification.

Preview `most-wanted-expanded-20261202-05` started at 16:13 with that
preparation and diagnostic deferral. At 16:13:43 its Python worker PID
52932 was CPU-active after completing source inventory; wrapper PID 42736
and shell `expanded-05` owned the same job. It was subsequently stopped
without a receipt or apply, as recorded above. The focused
deferral, recap and safety tests passed. A 534-test shared regression had one
launcher failure because its subprocess selected the wrong PATH Python; that
test passed with the existing processing environment on PATH. The other
533 tests passed in the original run. Installed proof and comparison remain
open under the later delivery plan.

<!-- markdownlint-enable MD013 -->

Pending user answers (asked Nov 23, interrupted): change Angelica's
workflow selection now to `angelica_shot_20261019152053` (0.784, top
Sandbox score, in the user's hand-sorted set); and whether only Production
rebases, or Sandbox too, write IU7 replacements to `workflows/workspaces.json`.
The user identified the current selection (`image_7513773530805044436`) as
Petra Cole, a likely future character.

**Answered Nov 23 17:09:** (1) yes: Angelica's selection is now
`angelica_shot_20261019152053_944x1104.png` via `bin\inputs.cmd set`
(only that `workspaces.json` line changed; ComfyUI `inputs reset --hero
Angelica` deployment is left to the workflow side). (2) Sandbox runs must
not touch Production `workspaces.json`; a separate Sandbox selection store
is wanted (IU15). (3) Implement the identified fixes below, then rerun;
gate changes (Prospect vs Potential) come after, unless a fix needs one.

<!-- markdownlint-disable MD013 -->
```text
Here's my responses before I do actually leave.  1.  Yes, we can change the workflow for Angelica so that it doesn't cause issues with our runs and it's the best one.  2. Maybe we need a separate place for how we manage the workspaces.json so we don't conflate or confuse things between the Production runs and the Sandbox runs.  When running in a Sandbox we don't actually want to be touching the Production workspace.json as they are just a Sandbox for verification of the code changes prior to running the code against Production.  But if we need to for the short term - we can just update the workspaces.json to make it less of a problem for the Sandbox since I will not run anything in production until the Sandbox work is clean.  3.  Given what you know needs to be done and as long as it's written in the docs/plans - you can work on the defined fixes and we can do another run.  I do also want to adjust the gates around what constitutes a Prospects vs. Potential so that we minimize the fall-out we're seeing.  I can also drop more images in certain Various/named person folders once we see how it runs after this set of changes - so we minimize the amount of things happening at once.  But the few things you identified are what I see myself and need to be fixed/updated so they work as expected.  Then we can start to adjust gates (unless we need to fix a gate to fix the identified issue).
```
<!-- markdownlint-enable MD013 -->

### Nov 23 named-core fix contract

**Historical iteration:** the release paths, margins, workflow movement and
acceptance sequence below describe the Nov 23 experiment, not permission to
move protected photos or run settlement in the current normal flow. IU15's
Sandbox-local selection work remains open.

The named-core run showed four defects. Root cause: in each matching round
an existing member whose best *other* match passes the Review gate leaves
for that identity's Review, and every non-cast folder whose core contains a
leaving photo is retired (`retiredLowerCores` in `normal_admission.py`);
its remaining members then re-route without their own core.

- **IU13 Recompute instead of switch-off (user-clarified Nov 23):** when a
  member leaves an identity during matching, recompute that identity's core
  from its remaining eligible members (the existing core minimum still
  applies); never withdraw the whole core (`retiredLowerCores`). The
  remaining members keep attracting photos. No identity, named or not, is
  exempt from releasing low-scoring or misplaced photos.
- **IU13a Beat-home rule for existing members (user-confirmed Nov 23):** an
  existing member moves upward (to another identity's Gallery or Review)
  only when the rival passes its normal destination gate **and** beats the
  member's score against its own (home) core by the photo-route margin
  (0.10); otherwise it stays. This applies to every destination including
  Angels/Sisters, superseding the Nov 18 rule for the home score only
  (other lower-category rivals still never veto cast entry). Low-at-home
  members without a clear rival still leave through the existing settle
  release (below yellow, groups of 4+/5+). Arrivals keep the normal gates.
  The user accepts this for this iteration and will tune from results.

Final release paths after this contract: (1) upward moves use the beat-home
rule; (2) a departing member triggers core recompute, never a switch-off;
(3) settle passes release below-yellow members; (4) Angels/Sisters release
red/orange/unscored members (cast seeding off); (5) intake releases
one-photo Potentials; (6) workflow-selected photos move like any photo with
a replacement proposal only; (7) the user's Reject forces a new home.
- **IU14 Review-rival audit:** the observed cases (Review placements whose
  rival scored higher, some by 0.3) came from the core switch-off that IU13
  removes. Measure remaining cases in the post-fix universe runs first;
  enforce (reject the Review placement and keep the photo with the
  higher-scoring identity or its Review) only if cases remain. Report them
  in the run comparison.
- **IU7 (revised scope):** workflow-selected photos move like any other
  photo in every SIMPLE rebase. The receipt and recap record the identity's
  highest-scoring remaining Gallery photo as the proposed replacement.
  Sandbox and universe runs never write `workflows/workspaces.json`;
  Production writing waits for IU15. Universe identical-copy swaps are no
  longer needed.
- **IU15 Separate Sandbox workflow selections:** design a Sandbox-local
  selection store so Sandbox verification never changes Production
  `workspaces.json`; coordinate the interface with Beacon (WF1,
  Q-d01e8fdb3329-15) before implementing.
- **Acceptance:** focused tests for each rule; full likeness suite and
  `bin\check.cmd`; then rerun `B:\Most Wanted\Various` in a new universe
  (no swap, `seed`, 4 x 8 workers) and compare with `most-wanted-seeded-02`:
  Fia/Freya/Olivia members retained, no Review placement with a
  higher-scoring rival beyond the margin, and the workflow photo moving with
  a recorded replacement proposal. Gate tuning (IU10) follows separately.

User clarification of IU13 (Nov 23, answering which option to take when a
member leaves):

<!-- markdownlint-disable MD013 -->
```text
I would have expected the group to recompute, but there must have been a reason it was switched off - but I don't know why that's working.  But if we do release a photo from an existing identity - the remaining ones can still attrack other images.  I guess I'm a little confused.  We don't want to excempt them from any really low scoring or mis-placed photos and we don't want to exclude them if we do release a photo.   Am I answering the question properly?
```
<!-- markdownlint-enable MD013 -->

Beacon's partial answer to Q-d01e8fdb3329-15 (Nov 23 23:04 UTC) recommends
exposing IU7 replacements as proposals only until the shared selection
interface is agreed, which matches the revised IU7 scope.

### Nov 23 post-fix universe runs (IU13, IU13a, IU7)

Code: `a25342dc1` plus `ed73589c1` (SIMPLE rebases move workflow selections
past the shared permission check). Full likeness suite 1,377 tests passed.
All runs used LEAN, fresh preparation and 4 x 8 workers. Each preview,
apply and check exited 0; no identical-copy swap was needed.

| Run | Input | Identities | Single / pair groups | Review | Various | IU14 audit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `mw-named-iu13-01` | 13 named folders + 138 unsorted | 65 (8 Prospects) | 35 / 10 | 17 | 2 Gallery, 8 Review | 1 |
| `most-wanted-seeded-02` (before fixes) | same | 66 (8 Prospects) | 36 / 12 | 18 | 5 Gallery, 4 Review | not measured |
| `mw-flat-iu13-02` | 275 unsorted | 121 (2 Prospects) | 45 / 42 | 0 | 6 | 0 |
| `angelica-green-iu13-02` | green band, 1 hop: 449 photos, 13 source identities | 104 (1 Prospect) | 30 / 27 | 0 | 5 | 0 |

- **Named folders:** all 137 hand-sorted photos stayed (133 before). Fia
  Hadley kept 4 of 4 and gained 1 Gallery and 1 Review photo; no core was
  switched off or recomputed. Gains: Nadia Lora +14 (+5 Review), Cloe Reyes
  +4, Zara Lane +3 (+4 Review), Angelica Vale +3 (+2 Review), Katia Duvanti
  +3, Jacinta Alden +1 (+2 Review), Petra Cole +1 (+2 Review), Freya Hadley
  +1, Amara Cross +1, Fia Hadley +1 (+1 Review). Angelica's 3 fewer Gallery
  gains than before are borderline: two now sit in her own Review (0.36,
  below the Gallery lead) and one was released by settle as orange and
  went to Aurelia Monroe Review (0.33).
- **IU14 audit:** one Review photo (`shot_20261023111219`) sits in Jacinta
  Alden Review at 0.316 while Aurelia Finley, a group formed later in the
  same run, scores 0.432. Enforcement is not yet needed; it is a
  formation-order case for IU10.
- **Flat run:** identical to `most-wanted-baseline-02` (121 identities,
  same sizes). IU13/IU13a govern existing members only; fragmentation of
  unsorted photos comes from new-identity formation (every member must
  score yellow against the group), which IU10 owns.
- **Angelica universe:** the green band cut the pull from about 1,200 to
  449 photos but still brought all of Sisters/Drakniss through one shared
  photo; Drakniss formed five pure groups (68, 18, 16, 13, 12). Angelica's
  core formed one 45-photo group (34 of her originals plus 11 Various); her
  99 original photos spread over 12 groups, including a mixed group of 19
  (8 Angelica, 7 Jacinta Alden, 4 Fia Hadley). Trusted-core mode (IU4/IU11)
  should exclude whole-identity pulls such as Drakniss.
- The first flat preview stopped safely on a second workflow-protection
  check (fixed in `ed73589c1`); the first Angelica preview stopped safely
  because its reusable preparation predates today's configuration change,
  so it ran with fresh preparation.

Run logs and the summarizer are scratch in `tmp\iu13-runs\`. Next: user
review of the three universes, then IU10 formation rules and the
Prospect/Potential gates.

### Nov 23 named-intake gate round (approved changes 1, 2, 4)

Evidence from `mw-named-iu13-01`: of 65 photos left in small groups or
Various, 13 scored 0.25-0.30 for one named person with a 0.10 lead (11
Nadia Lora), 7 tied (>= 0.30, lead < 0.10) between two named people
(mostly Nadia/Zara), and 3 cleared both gates but did not join (to trace).
Named cohesion varies widely: Angelica Vale median own score 0.27 (8+
below 0.15), Zara 0.35, Petra 0.32; Fia 0.73, Freya 0.68, Cloe 0.67. A
face hidden behind a handwritten letter passed the face gate (later
quality work).

Implemented in `cad12ee46` (full likeness suite 1,379 tests passed):

1. **Named near-miss Review:** an arrival whose best match is a user-named
   identity, scoring from `photoRouting.namedReviewMinimum` (0.25, new
   optional policy key) up to the review minimum with the 0.10 margin,
   goes to that identity's Review. Review never votes.
2. **Named tie Review:** an arrival at or above the Review floor whose top
   two matches are both named identities but without the Review lead goes
   to the higher one's Review with the runner-up recorded.
4. **Named cohesion report:** the receipt and run output list named Gallery
   members scoring below orange (0.15) against the rest; report only.

`likeness.py seed --apply` now records named identities in
`_likeness/named-intake.json` (by display name, so category moves keep
them); only those identities get rules 1 and 2. Change 3 (named
Prospects use the 0.30 Gallery bar) and change 5 (centroid formation,
IU10) wait for these results. The user does not want Angelica split: many
Most Wanted photos are her or a close lookalike; 3-5 blondes and 3-4
brunettes are "the same but not the same" (eye colours differ, faces
match).

**Results (all previews, applies and checks exited 0; fresh preparation,
4 x 8 workers):**

| Run | Identities | Single / pair | Named Review | Various | IU14 audit |
| --- | ---: | ---: | ---: | ---: | ---: |
| `mw-named-r2-01` | 62 (8 Prospects) | 35 / 7 | 31 | 2 | 2 |
| `mw-named-iu13-01` (previous) | 65 | 35 / 10 | 17 | 10 | 1 |
| `mw-flat-r2-01` | 121 | 45 / 42 | 0 | 6 | 0 |
| `angelica-green-r2-01` | 104 | 30 / 27 | 0 | 5 | 0 |

- Named run: all 137 hand-sorted photos stayed. The new rules made 15
  Review placements (8 ties, 7 near misses; Nadia Lora 8). Nadia's Review
  now holds 13 for the user. Cohesion flags (below 0.15, report only):
  Angelica 7 of 44, Zara 5 of 30, Lorelei 2 of 7, Katia 1 of 5, Cloe 1 of
  10.
- New audit case: a round-1 near miss went to Nadia Review (0.28) before a
  better new group formed in round 2 (Fiorella Lowe, 0.51). Next: apply the
  near-miss rule only in round 2.
- Flat and Angelica runs are unchanged (no named identities); one-photo
  groups (35 named, 45 flat, 30 Angelica) come from formation (IU10).
- Traced exceptions from the previous run: a Zara arrival released by
  settle as orange became a one-photo group; a two-photo group formed
  before Katia's small core could claim it; a 0.31 Nadia arrival missed
  the 0.35 Prospect bar (change 3 would place it).

Proposed next round (not yet approved): near-miss only in round 2; change
3 (named Prospects use the 0.30 Gallery bar); then IU10 centroid
formation tested in the flat universe.

### Nov 24 named-identity retention and gate round 2 (approved)

**Historical iteration:** the retention, force and gate settings below do not
override the Dec 2 protection, pooling and nonmoving-audit rules. IU16 remains
open for durable identity and photo protection.

The user requires a lasting safeguard: a user-named identity is retained
across every rebase the way Angels/Sisters are; its photos are not released
back unless a release is forced by category. More named identities will be
added over time.

<!-- markdownlint-disable MD013 -->
```text
So, during a normal rebase - if we did provide a named identity, we'd want to remember that we should not release all those photos back as well - unless a force is done to release them by category.  So what this would be building for lower level categories a person specific approach to attempting to retain that identity in the same way we are doing for angels/sisters - over time, I willl be bringing in more named person identities - so we'll need to ensure that safeguard is in place now.
```

```text
Also, let's work on the near-miss rule and the other recommended changes agan.
```
<!-- markdownlint-enable MD013 -->

- **IU16 Named-identity retention:**
  - **Marker:** `likeness.py seed --apply` marks each named person in the
    likeness catalogue (`namedIntake` on the person record). This replaces
    the `_likeness/named-intake.json` register, which a Sandbox rebuild
    drops. Production writes the git-tracked catalogue, so named people
    survive Sandbox rebuilds; a Sandbox or universe without a local
    catalogue first copies the current one locally (as the rebase does)
    and never writes Production's.
  - **Retention:** named identities are exempt from the intake release of
    small Potentials; in a fresh-source release their members are released
    only when scored red/orange (unscored members stay). Existing rules
    still apply: recompute (never switch-off), beat-home, settle release of
    below-yellow members and user Reject.
  - **Force:** `normal-rebase.cmd --release-named-category CATEGORY`
    (repeatable; Models, Prospects or Potentials) treats that category's
    named identities as ordinary for one run; the receipt records it.
- **Gate round 2:** (1) named near-miss and tie Review apply only in round
  2, after new groups have formed; (3) arrivals to a named Prospect or Model
  use the Potential Gallery bar (0.30 with the 0.10 margin); (5) IU10
  formation: a new group's member must reach yellow against the group's
  centroid without itself, instead of against every member; test on the
  flat universe first, then rerun all three universes.

**Results (code `cd545562d` + `412c9e5cf`; full likeness suite 1,384 tests
passed; all previews, applies and checks exited 0):**

| Run | Formation | Identities | Single / pair | Named Review | IU14 audit |
| --- | --- | ---: | ---: | ---: | ---: |
| `mw-named-r4-01` | average | 64 | 36 / 9 | 22 (8 tie, 6 near miss) | 1 |
| `mw-named-c4-01` | centroid | 54 | 29 / 2 | 22 | 2 |
| `mw-flat-c3-01` | centroid | 94 | 65 / 7 | 0 | 0 |
| `angelica-green-c3-01` | centroid | 66 | 45 / 8 | 0 | 0 |

- Seed marked all 13 named people in each universe's local catalogue; the
  git catalogue was unchanged. The first named previews stopped safely
  because the final admission check did not know the named Gallery bar
  (fixed in `412c9e5cf`).
- Named people kept all 137 photos. The named Prospect bar moved photos
  from Review to Gallery: Nadia Lora +17 Gallery/+9 Review (was +14/+13),
  Zara +5/+2, Petra +2/+1, Jacinta +2/+2.
- Remaining audit cases are arrivals routed to Nadia Review before a
  better new group formed in the same round (Fiorella Lowe 0.51; Petra
  Moss 0.41 under centroid). A final re-check after formation would catch
  them (next step).
- **Answer-key score** (the user's 137 hand-sorted photos, flat input):
  centroid formation put 70 photos in their person's largest group versus
  48 for average, but merged lookalikes (Jacinta 10 + Fia 4 + Petra 4 +
  Zara 2; Nadia 9 + Zara 7). An offline sweep on the saved vectors
  reproduced both runs; no bar from 0.30 to 0.55 separates Nadia from Zara
  while keeping recall (centroid 0.40: 57 together, Nadia 7/Zara 6 still
  mixed; 0.45: 46 together, Fia/Jacinta mixed). The face model cannot
  separate these lookalikes; named seeds can.
- Angelica centroid: 59 of her 99 photos in one 118-photo group that also
  absorbed Jacinta Alden 13, Freya Hadley 6 and Petra Wilde 4; Drakniss
  formed pure groups (131, 69).

Decision pending (user): adopt centroid formation in the shared policy
(fewer fragments, more lookalike merging among unnamed people), or keep
average formation and rely on named seeds. Scratch: `tmp\iu13-runs\`
(`answer_key.py`, `sweep.py`, `policy-centroid.json`).

**Decided Nov 24 (user):** do both: centroid formation is now the shared
default (`identityActions.formationLinkage: "centroid"`), and named folders
anchor lookalikes. A named folder's members must survive; only truly low
scores leave it, and they are not absorbed elsewhere. Implemented: in a
Sandbox fresh-source release a named member is released only when red
(below 0.15) or explicitly rejected; orange members and evidence-less
unscored members stay, and settle passes exempt named members above red.
Ordinary rebases already never release original members. Next: the user
reviews the final named + centroid results (`mw-named-c4-01`), then the
Prospect/Potential category rules are revisited once more (IU10), plus a
final re-check after formation for the remaining audit cases (IU14).

### Nov 24 rival-backed release and 0.25 Potential trial

**Historical iteration:** IU17's movement-capable settlement and the 0.25
trial are not current normal-flow rules. Their evidence remains useful when
assessing separately invoked maintenance; no such maintenance is selected.

The user saw red and negative own scores in named Angelica/Zara Galleries:
ordinary rebases never released original members (settle only releases
photos the run placed). Clarified intent: named photos that score red or
orange after processing are released under the normal rules when a rival
is clearly better; it may regroup and return; avoid churn; keep nothing
obviously low that has a better home. Measured on `mw-named-c4-01`: 53
named members are below yellow at home; 9 (3 red, 6 orange) have a rival
of 2+ photos beating home by 0.10; 44 have no clear rival and stay.

- **IU17 Rival-backed release (implemented):** in every SIMPLE rebase,
  settle passes may release an original member of a non-cast, unprotected
  identity (named or not) that is flagged red/orange when an established
  rival (2+ photos, non-cast) reaches yellow and beats its home score by
  the own-core lead (0.10). If the rematch does not land at that rival's
  Gallery or Review, the photo stays home (no churn, no new fragment).
  Real protections and cast rules are unchanged.
- **Category-bar settle flagging:** a lower-category member is flagged
  only below its category's Gallery bar, so a lower Potential bar cannot
  cause release-and-return churn (no change at today's values).
- **0.25 Potential bar trial:** the user is seeing many photos at
  0.25-0.29 that may fit another Potential. Measured on the same run: 17
  of 35 leftover photos score 0.25-0.30 against an established identity;
  9 are near ties (lead below 0.08) and 8 have one clear target. Trialled
  with a variant policy (Potentials Gallery and Review minimum 0.25), not
  the shared policy.

<!-- markdownlint-disable MD013 -->
```text
A quick peek at Angelica shows Core Similarity of red and even minus numbers - that's odd.  Wouldn't those have been handled during the audit and release them?  Seems like they want to land at a rival.  I see some of the same in other folders.  Is there something I answered that might I might have not understood that's driving this?  Same with Zara as well.  What I thought could happen is that if I did put images into a named folder and they scored red and orange after processing we would release them under the normal rules that supported that.  So even a protected identity can release things that truly don't belong.  It may group and then come back if those images do score properly.  I won't want to get into a churn over and over, but we also don't need to have obviously low scoring images being retained if they have a rival they belong to.  I'm also considering of the Potentials bar could even be 0.25 - as while that's in the orange range, I am seeing many images in the 0.25-0.29 range that might actually fit with another potential.  So, let's look at both those items and see what would happen if we can address those.  Because the first item to release images will likely have a significant impact on where images do land.  So the multi-pass processing will help refine the library organically in case I did make mistakes in my own visual formation of the images, even named folders I brought in.
```
<!-- markdownlint-enable MD013 -->

<!-- markdownlint-disable MD013 -->
```text
I agree with the approach in how we can do both.  When I supply a named folder, that does mean I expect those to survive and be retained and only release any that truly score low against that core and not absorb them.  I'd also want to review the final results and see how it all turns out and whether or not having all the potentials is still correct or whether or not we re-look at those rules on the potentials as well as prospects one more time.  But this is a good sign so far.
```
<!-- markdownlint-enable MD013 -->

<!-- markdownlint-disable MD013 -->
```text
Let's make your recommended changes and re-run all three just to see how things land.  For the most part, I feel like the Angelica photos are actually her in various settings and outfits and side views.  So not sure if splitting her up is a good thing or not as I am sure MANY of the images for Most Wanted are her or someone pretty must like her- lookalike with leeser breasts.  That's been the problem with Angelica and where I pulled all these Most Wanted photos.  I think 3-5 blondes and 3-4 bruntettes are the same but not the same.  Eye colors differ, but the face seems same.  That's been the challenge to sort out.
```
<!-- markdownlint-enable MD013 -->

**Runs (IU17, commit `778acc282`):**

| Universe | Policy | Identities | Singles | Named photos |
|---|---|---|---|---|
| `mw-named-c5` | shared (centroid, Potential 0.30) | 57 | - | 7 moved to a better rival, 7 kept by the no-churn rule |
| `mw-named-p25` | Potential bar 0.25 | 54 | 29 | - |
| `mw-flat-p25` | Potential bar 0.25 | 94 | - | identical to flat centroid (70 of 137) |

The 0.25 Potential bar gives a small benefit on named intake and none on
flat intake; it stays a variant until the user reviews `mw-named-c5` and
the IU10 category rules.

### Nov 24 named folder matching an existing identity (N12/N13)

**Historical iteration:** the thresholds and automatic name-correction sketch
below are not sufficient evidence for a current identity merge. IU18 remains
open and the later look-alike and naming-contract safeguards apply.

A named folder whose photos clearly match an existing identity (any
category, including Sisters and Angels) corrects that identity's person
name instead of creating a second identity. The contract is the
[N12/N13 naming contract](2026-10-22-identity-family-naming.md#oct-30-named-and-unnamed-various-acceptance-contract);
this round implements its clear-match core.

- **Clear match (user choice: merge rule):** the named folder's centroid
  scores at least `identityActions.autoMergeMinimum` (0.55) against one
  identity's core and leads the next identity by
  `autoMergeMinimumMargin` (0.10), with at least
  `autoMergeMinimumIndependentPhotos` (2) usable named photos. Otherwise
  the old behaviour applies (a new named Prospect/Potential) and the close
  rival is shown.
- **Correction:** the named photos join the matched identity. Its person
  takes the supplied name as both original and current name
  (`originalSource: named-intake`); previous names stay in
  `names.previousNames`, the action record and the `z_` history. A
  non-cast folder is renamed; a Sister/Angel character folder and slot
  never change. The identity is marked `namedIntake`.
- **Name collision:** if another identity holds the supplied name, the
  names swap through the existing confirmed-swap path when the matched
  identity's old name is a recorded full person name; otherwise the other
  identity gets a generated random name labelled `generated`. The
  displaced identity's original name is replaced only when it was the
  supplied name; otherwise it is kept.
- **Holds:** an occupied name held by several identities, a refused rename
  (for example a non-cast identity holding a workflow-selected photo), or
  an unregistered match holds the named folder in Various with the reason.
- **Order and undo:** the named photos first join the matched identity
  (a `likeness undo` batch); the correction is then re-planned against
  the current files, must still be the previewed kind, and is applied as an
  ordinary rename/swap action batch with a scoped catalogue/history backup.
  Undo newest first: `bin\likeness-actions.cmd undo --root <Working> --apply`,
  then `likeness undo`. A refused correction leaves the photos in the
  matched identity under its old name and says so.
- **Test (user choice: small universe):** a universe with `Sisters/Draknoxa`
  (person name "Sydney Sky", wrong), `Potentials/Lia Joyce` (the real
  Sydney Sky) and a sample of other identities plus look-alikes pulled from
  the main Sandbox; `Various\Sydney Sky` built from Lia Joyce's photos must
  rename Lia Joyce's identity to Sydney Sky and give Draknoxa's person
  "Lia Joyce", leaving the Draknoxa slot unchanged.

- [ ] **P1 ai** IU18 Named-intake name correction for a clear match, with
  swap/generated-name collision handling, holds and undo; verify in the
  small Draknoxa/Sydney Sky universe. Reopened: the current face-only match
  can conflate distinct look-alikes; the identity-evidence gate and
  contaminated-member handling need the clarification below.

**IU18 result (`named-rename-01`, 18 identities copied from the main
Sandbox: Draknoxa, Lia Joyce, 5 look-alikes of each, 6 random):**
`Various/Sydney Sky` (3 of Lia Joyce's 5 Gallery photos) matched
`Potentials/Lia Joyce` 0.67 against the next identity, `Prospects/Rachel
Pizzilato`, at 0.57, exactly the 0.10 margin. Lia Joyce became
`Potentials/Sydney Sky` (5 photos, `named-intake`, previous name kept);
Draknoxa's person became Lia Joyce (`named-intake-swap`, "Sydney Sky" kept
in `previousNames`), and the `Sisters/Draknoxa` folder and its 15 photos are
unchanged. Both undo steps were exercised and the universe was then re-applied
for review. The later clarification below identifies Rachel and Sydney as
distinct people; proximity is not proof of identity.

### Nov 24 distinct look-alikes and contaminated memberships

The user identifies Sydney Sky and Rachel Pizzilato as distinct people and
expects manually named identities to survive even when they resemble each
other. Existing memberships can contain cross-assigned photos; assess those
individually rather than treating a whole folder's resemblance as evidence
that everyone in it is one person. Combining an asserted name with an
existing identity is intended only when they really are the same person;
the evidence sufficient for automatic correction needs a decision.

**Further clarification:** automatic merging is acceptable when it is clear
that all photos belong together. The named folder asserts the person's name;
existing folders may contain mixed photos from historical processing, so
check and route their members individually rather than importing a
contaminated folder wholesale. Duplicate IDs may already exist; do not treat
copies as independent witnesses or discard conflicting versions without
lineage and recovery. The evidence and photo-level gates defining "clear"
remain open, including how to handle unscored and ambiguous members.

**Current implementation risk:** `seed` currently permits a face-score
threshold and margin alone to trigger an entire person-name correction and
move the named arrivals into that folder. Before the later safeguard below,
it also counted repeated copies of one image as separate usable evidence.
In isolated synthetic previews, a
distinct look-alike triggered a whole-person rename at 0.70, and two
byte-identical copies triggered a rename at 0.83. Neither preview applied
changes. A same-name folder preview also planned to admit two conflicting
synthetic photos without checking them. Do not rely on the current match
rule for this scenario.

**Read-only universe observation:** the current `named-rename-01` Galleries
contain 5 Sydney and 53 Rachel photos, all usable in the saved cache. They
have no shared byte-identical Gallery files. Against the opposing full
Gallery centroid, no member scores at least 0.10 higher than its leave-one-out
own Gallery centroid. These scores are diagnostics, not proof that either
Gallery is clean or that any individual belongs to a person. The earlier
seed experiment used three photos selected from Lia Joyce's existing folder;
that establishes their origin in that experiment, not a general rule for
inferring whole-person identity from contaminated folders.

**Supplied-example diagnostic:** the user staged 23 Rachel and 50 Sydney
originals in the universe's named Various folders. All have stable IDs after
the existing original-filename normalization, although the direct catalogue
ID parser does not recognize their unnormalized filenames. The Rachel inputs
contain one byte-identical pair with different IDs. Twenty-one Rachel input
IDs also occur in the existing Rachel Gallery: 10 pairs have identical bytes
and 11 have different bytes, with lineage not yet verified. No Sydney input
ID or bytes matched the surveyed existing Galleries and Reviews.

A local read-only YuNet/SFace measurement compared uncentered normalized
mean vectors of the supplied groups, deduplicating identical bytes and
excluding the candidate's ID and bytes from each comparison core. All 131
photos produced vectors, but three supplied Rachel photos had multiple
detected faces, so their selected face requires particular care. For 28 of
53 existing Rachel Gallery photos the Sydney supplied-example mean scored
at least 0.10 higher than the Rachel supplied-example mean; none of those 28
shares a supplied Rachel ID, and each had one detected face. None of the
five existing Sydney Gallery photos scored higher against the Rachel examples.
All 73 supplied examples scored higher against their own leave-one-out mean
than against the other supplied group; one Rachel example scored below 0.25
against its own mean. These are diagnostic raw-cosine comparisons, not the
library's centered scoring or evidence of confirmed identities, and do not
authorize moves. They explain why comparing two contaminated existing
Gallery centroids alone missed the apparent mixed-membership signal.

The user confirms the two newly supplied sets are clean and expects neither
their combination nor release of any of their photos in this scenario.
Treat them as asserted examples, not automatic outlier-release candidates.
The 28 are existing Gallery members, not members of the supplied Rachel set;
their scores warrant investigation, not an automatic Sydney assignment.

**User-directed cleanup:** trusted named examples should take precedence over
contaminated existing identities. A matching photo ID should remove the
duplicate from the existing identity; other clear individual matches should
move to the trusted identity without merging distinct people. Preserve
different-byte older versions recoverably, including their provenance and
decisions; ID alone is not proof of byte identity or valid preparation.
The user expects this case to inform other contaminated identities.

The 21 matching IDs all belong to old Rachel Gallery photos: 10 match the
supplied original bytes, while 11 have different bytes and no verified
retained-preparation link. Two of those 11 were visually inspected and show
crops of their corresponding supplied originals; the other nine have not
been visually checked. No supplied Sydney ID or exact bytes matched any of
the 334 surveyed existing Gallery/Review files. A perceptual-hash search
between the supplied Sydney set and old Rachel Gallery did not find a
near-identical whole-frame image at distance 12 or less; crops or other
versions can still be missed.

As a diagnostic only, compare each of the 334 existing Gallery/Review photos
with the two supplied, byte-deduplicated raw-vector means; exclude all 21
trusted-ID matches. A provisional best raw cosine of at least 0.60, with a
0.15 lead over the other supplied core and one detected face, selects 28
old Rachel Gallery photos, two old Rachel Review photos, and five photos
already in the old Sydney Gallery; all favor Sydney. The 28 Gallery
candidates score 0.615-0.883 against Sydney and lead Rachel by 0.181-0.471.
No other surveyed folder meets this provisional comparison. This compares
only the two trusted cores, not all possible rivals; it is not a calibrated
global policy, an approved assignment, or a verified identity decision.

**Expanded Sydney examples:** after that measurement the user added 20
photos to `Various/Sydney Sky/gallery`, increasing it from 50 to 70. All 70
have distinct normalized IDs and distinct bytes; none shares an ID or
bytes with the 23 Rachel examples. The new comparison found 20 Sydney IDs
in the existing Galleries/Reviews: 16 in Rachel Gallery, one in Rachel
Review, and three already in Sydney Gallery. Nineteen have identical bytes;
one old Rachel Gallery image has different bytes and no verified retained
lineage. All 20 existing photos pass the provisional comparison even when
their own ID and bytes are excluded from the Sydney reference core.

With the expanded reference set, the same read-only two-core experiment
finds a further 12 Rachel Gallery and one Rachel Review photos meeting its
provisional score and lead, plus two already in Sydney Gallery; these have
no ID or exact-byte match to either supplied set. As before, this is a
diagnostic, not a validated global rule or proof against every other rival.
All 70 Sydney examples score higher against their own leave-one-out mean
than against the Rachel mean. The incoming images remain unchanged, and no
Gallery/Review assignment or duplicate disposition has been applied.

**Latest requested behavior:** reassert the trusted supplied identities,
remove their matching-ID copies from contaminated existing cores with
recoverable versions, then apply the established all-identity rival-routing
rules to other misplaced photos. This is a general named-folder capability,
not a new raw-cosine cutoff for Sydney. Normal rebase can omit named Various
folders from its inventory, and legacy `seed` is unsafe for this case. A
fail-closed normal-rebase preview/apply guard now reports pending
named folders before processing; it is not the requested intake, cleanup or
routing implementation. IU18 remains open until those operations and their
recovery are implemented and tested in the universe. The actual
`named-rename-01` preview stopped with both pending folder names; the normal
rebase regression module passed 90 tests and `bin\check.cmd` passed. No
cleanup run was applied.

**Partial implementation:** named `seed` match evidence now counts identical
source bytes once and holds an incoming named folder with conflicting bytes
for one normalized photo ID, even with `--no-match`. This does not resolve
collisions with existing identities, establish trusted cores, justify a
face-only identity merge or implement the requested rebase. The named-rebase
guard remains in place. Ungrouped or uncertain source photos remain distinct
from user-asserted named inputs; their eventual classification is still open.
The likeness and normal-rebase suites passed together (157 tests), including
the new duplicate-witness and incoming-version hold cases; `bin\check.cmd`
also passed. These fixture tests do not establish installed universe behavior.

Additional legacy `seed` safeguards now check recorded rejections using
normalized original-filename IDs and hold each named folder involved in a
cross-identity ID or exact-byte conflict, including rejected sources. The
likeness and normal-rebase suites passed together (167 tests), as did
`bin\check.cmd`. These safeguards do not make `seed` safe for the
contaminated-gallery case or implement transactional trusted intake.

**Read-only inventory:** `normal-rebase.cmd --named-intake-preview` now inventories
named inputs and all general-library Gallery/Review sources, including
Review-only folders, with normalized IDs and full-byte hashes. The actual
`named-rename-01` inventory reports 93 named and 334 existing photos:
Rachel has 10 identical-byte and 11 different-byte same-ID old Gallery
copies; Sydney has 19 identical-byte and one different-byte same-ID old
copy (16 in Rachel Gallery, one in Rachel Review, three in Sydney Gallery).
Rachel has one repeated-content pair with different IDs. No trusted-source
ID or cross-identity exact-byte conflict was reported. This is read-only
evidence, not a match, lineage decision, runnable rebase plan or cleanup.
Trusted core formation, transactional reconciliation, rival routing and the
universe apply/check remain open. Two consecutive inventories matched
exactly; the likeness and normal-rebase suites passed together (165 tests),
and `bin\check.cmd` passed.

### Nov 24 trusted named intake: applied universe result

The separately authorized experimental Sandbox-only path was previewed and
applied as `named-trusted-lean-01` in the `named-rename-01` Working tree.
Its bound receipt and applied recap remain under that tree's `_reports`.
Production, the main Sandbox and frozen Source were not changed. The earlier
inventory and no-apply statements above describe the preceding checkpoint.

- The LEAN receipt accounts for 427 source rows: 306 Gallery, 80 Review and
  41 recoverable duplicate archives. All 23 supplied Rachel and 70 supplied
  Sydney photos were retained under their respective named identities; their
  retained-original links were checked against the supplied SHA-256 values.
  The 41 archived old versions were also hash-checked: 29 identical-byte and
  12 different-byte versions. A matching ID alone does not establish lineage.
- Existing all-identity rival routing moved 13 additional old Rachel
  Gallery/Review photos to Sydney Gallery. This is a routing result, not
  human confirmation that those photos depict Sydney. Four photos remain
  flagged did-not-settle: two supplied examples retained by the explicit
  exemption and two existing Rachel members. Three supplied Rachel photos
  were retained but did not meet reference-quality requirements.
- Applied `--check`, `--repeat` and `--recover` preview succeeded. Two empty
  Potential folders, Belen Rathbone and Cleo Gray, were retired inside the
  publication transaction. The scoped backup, journal and run receipt must
  be preserved; the checks and recovery bind the exact implementation hashes.
- The installed Overview shows 31 people and 306 Gallery photos; Review shows
  31 people and 386 Gallery/Review photos. Rachel's filter shows 28 and
  Sydney's 85. Native Gallery has 386 entries. Representative thumbnails
  loaded, and one Sydney intake-detail link and its current-native link
  opened. The recap shows the 427-row accounting. Reloads of the four pages
  showed no browser page errors or failed requests. This is not a visual
  identity or crop approval.
- Review reports two `Catalogue folder not found` warnings for the two
  retired folders. The viewer warns whenever a catalogue person has no
  active folder; the retired folders exist under `_retired`. Whether and
  how the historical catalogue records should be represented needs a
  tested, recovery-aware resolution; do not hide the warnings or edit the
  installed catalogue ad hoc. One inspected Sydney retained detail says
  `Photo ID: unregistered` for an original-named input, although the
  normalized ID is recorded for the published photo. Treat the detail label
  as misleading and investigate its producer before relying on it.

**Nov 25 detail-label fix:** preparation evidence records the source filename's
ID, which can legitimately be absent before publication. Newly staged or
verified-and-refreshed retained details label that as the source ID and show
the current published ID separately; transfer previews keep both labels.
The source row and original preparation-detail hash remain unchanged. The
isolated retained-preparation and normal-rebase suites passed 178 tests.
No previously installed detail or receipt was rewritten; the two retired
catalogue warnings still need a recovery-aware resolution.

The tests for the trusted-intake implementation passed (401 targeted tests,
plus `bin\check.cmd` and `git diff --check`). Human review of identity
placements and crops, the four unsettled flags, and the viewer diagnostics
remain open. The new path does not implement automatic correction of a
differently named existing identity in this applied run; legacy face-only
`seed` is still not safe evidence for that operation.

**Nov 24 contamination clarification:** a supplied folder asserts its name;
recover its photos individually. An old identity with photos left stays
under its old name. The user describes claiming the supplied name and likely
retiring the old name only when all its photos are reclaimed and its gallery
is empty. An empty old folder caused by routing elsewhere does not establish
that condition. Current transactional empty-folder retirement checks that
Gallery/Review originals have left, but does not require that all went to
one trusted identity; retirement alone therefore is not proof of complete
reclaim. See the [naming contract](2026-10-22-identity-family-naming.md#oct-30-named-and-unnamed-various-acceptance-contract).

**Complete-reclaim implementation:** a new trusted-intake preview binds every
old Gallery/Review original in a retiring folder to a supported placement in
one trusted Gallery, including archives linked to their selected keeper.
Only that complete case can record the old catalogue person as merged history
of the trusted identity, with source-person lineage on recovered photos.
Partial, split, tentative/Review or unrelated destinations do not establish
complete recovery. Protection, anchors, family, photo groups, rejections,
stale memberships and missing/ambiguous catalogue records hold continuity
instead of silently merging. An emptied Sisters/Angels folder still stops
for the separate cast decision. Existing cast person names are considered
when binding a trusted name without renaming the fixed slot.

Isolated fixtures exercise full and partial recovery, old Review originals,
same-ID archived versions, preview binding, publication and rollback. This
change has not been installed or tested with another real trusted batch.
Read-only evaluation of the new reclaim decision against the earlier saved
Rachel/Sydney plan and hash-checked pre-apply catalogue proposed no complete
identity merge; it did not replay or modify that applied run. Different-name
correction behind a cast slot, name collisions, manual identity/crop review
and the two viewer diagnostics remain open. The user says universe run
recovery is disposable; the code snapshot already made is local to that
universe, not Production, and no cleanup is authorized by that statement.
IU18 retains the name/cast and ambiguous-identity proof. The newer
[incremental named-intake plan](#incremental-trusted-named-intake-and-full-library-proof)
sets out the requested full-library continuation. Assess the remaining
unassigned population with the user before deciding whether more manual
grouping or uncertain-name `Various/gallery` intake is appropriate; this is
not permission for a bulk intake or a Production run.

**Next gate (IU18, RA2d/RA2j):** specify and test photo-level reclaim,
ambiguous matches and protected cast/name-collision handling with fixtures
and selected real trusted folders. Compare separate named look-alikes,
duplicated evidence, mixed memberships and old-name history. The requested
full-library Sandbox proof below supersedes the earlier next-batch universe
proposal; it does not close IU18. Do not infer identity or merge permission
solely from a score or mere folder emptiness.
Resolve the two viewer issues with focused tests while preserving the applied
run's hash-bound recovery; do not alter its receipt to accept changed code.

<!-- markdownlint-disable MD013 -->
```text
There's one additional named person scenario we need to cover. If I bring in a named person and it is actually already assigned to an idenity (any of them, including Sisters and Angels, Models, etc...) what I expect is that it would then rename the existing Sister or Angel and update it's history and adapt the original name (especially if it was randomly generated).  I can test this in a scenario with a few identities that already exist in the full sandbox or we can construct a small universe for the testing.  I just want to make sure logic is in place to handle that potential scenario.  
```
<!-- markdownlint-enable MD013 -->

## Incremental trusted named intake and full-library proof

The user selects trusted named folders as the long-term approach when the
person is known, with `Various/gallery` reserved for uncertain-name arrivals.
The 62 folders are a future population, not an instruction to ingest them
all now. One folder or a small selected batch should search the **whole
eligible library** for recoverable members without reassigning the whole
library or requiring a full rebase. A search is not an automatic move.
The user also explicitly retains the whole-library rebase as a viable option,
including all 62 trusted folders in one rebase. Both modes must use consistent
identity, naming, matching and recovery rules; the incremental mode limits
its mutation scope, whereas a rebase deliberately reassesses the full
population. Rebase-specific source release must not become an implicit
incremental operation, and incremental selection must not break rebase intake.
The user reports clearing Production `Various`; its actual contents and the
disposition of those originals have not been independently checked.

**Existing versus missing:** normal `bin\library.cmd` selects
`Various/gallery` arrivals and compares against eligible identity cores; it
does not ingest a trusted folder or search existing members for reclaim.
It can also release small Potentials, so calling it unchanged is not a
strictly selected named recovery. Its current planner refuses missing cached
identity measurements instead of silently narrowing rivals. The experimental
`--trusted-named-intake` is bound to the fresh-release **whole-library**
rebase, not an incremental command. Its named-source inventory, strict
reference handling, collision evidence, complete-reclaim rules and staged
publication are prior art, not proof of an incremental workflow. The legacy
`seed` face-only name match is not a safe substitute for contamination.

**Fixture progress:** the normal-arrival planner now applies the named-identity
gates and preserves bound, non-voting Gallery or tentative Review admissions
through move construction and FAST product staging. A whole-rebase FAST
fixture plans, stages, publishes, verifies and recovers 62 named folders with
124 mocked measured sources. This does not test a real 62-folder library,
FULL preparation, or incremental/rebase parity. Selected trusted-folder
recovery now has a Sandbox-only, read-only evidence preview through
`library.cmd --named-recovery-preview --named-folder NAME`. It requires
current source/model-bound measurements for the selected inputs and all
rivals; unresolved duplicate dispositions or stale bindings stop it. It can
propose guarded identical-content archives or a same-ID different-byte version
without recorded decisions; other duplicate/version cases remain unresolved. It
does not prepare inputs, assert names, bind an apply plan or publish.
An experimental Sandbox-only FAST path binds a preview and uses scoped staged
publication and recovery journals. An isolated fixture exercises stale input
rejection, identical-content archives, a decision-free different-byte
version, duplicate-only name assertion, partial old-identity retention, complete
reclaim, publication, journal binding, rollback and recovery. Identical
incoming copies under one ID are archived; distinct IDs with identical bytes
remain present but do not add independent reference votes. A frozen fixture
compares those trusted-source dispositions with the whole-rebase path.
An isolated two-batch fixture also keeps an earlier identity and its
memberships unchanged when the next selected folder is processed, including
previously retained duplicate content; unrelated non-voting copies are not
silently archived during the later batch. This does not establish general
batch-order equivalence. A separate frozen mocked fixture exposed a parity
gap: selected recovery proposed moving `owner_image_101` from an existing
Prospect to the trusted Potential, while the whole-rebase planner retained
it in its home identity, even with the same initial reference version and no
released photos. Both paths now build the same protected candidate and use
candidate-independent trusted scoring. Rebase removes proposed departures
from its subsequent voting cores; it may retire a core only after all its
originals have a supported complete reclaim, otherwise it stops. An isolated
fixture verifies the matching move, protected-owner hold, bound replay and
real final admission check; a competing protected rival fixture retains the
same candidate in both preassessments. A Review fixture confirms ordinary
Review recovery and accepted-match holds across both paths; a fresh rebase
deliberately reconsiders a prior `sent-to-review` hold and records its history,
while selected recovery retains it. Another stages, publishes and restores a fully
reclaimed identity. These fixtures use mocked measurements and Sandbox
guards, and do not establish complete parity, installed behavior or human
identity acceptance.
An isolated FAST run using the actual local models and real viewer finalizer
generated Gallery, Overview and Review pages, verified its journal and restored
its source images; an exception after actual finalization also restored the
prior report, catalogue and originals. Sandbox guard checks were stubbed for
those fixtures. Another isolated model run verified cache reload,
source/model-bound zero-face evidence and an unchanged source cache. The
prototype explicitly scopes the API's general domain, including the default
cache lookup, restores the caller's domain on success or failure and refuses
changed model bindings during inference. These are not installed-library,
browser or human acceptance. The experimental
Sandbox measurement inventory, separate local-inference cache and read-only
cache check are exposed through `library.cmd`; they do not prepare images or
publish recovery. The selected assessment also rechecks its rival-folder and
source inventory before returning; isolated fixtures reject a rival added
during assessment. This is not a lock against concurrent writers. Measurement
inference now saves a periodic, atomic, scope-bound Sandbox checkpoint and
can resume after revalidating the source inventory, original cache, model,
policy, configuration and code. An isolated fixture resumed after an injected
inference failure, rejected changed and corrupt evidence, and left the
original cache unchanged; a child-process interruption preserved the prior
checkpoint. A separate isolated run used the real local YuNet/SFace models
and actual Sandbox path guard: after an injected interruption it resumed two
zero-face fixtures, verified the completed cache and left the source cache
unchanged. Work since the last checkpoint is repeated. The final cache is
published atomically without overwrite; a child-process fixture confirms an
abrupt exit before publication leaves the final path absent and preserves
partial evidence.
Checkpoint throughput on the real library has not been measured. Bound FAST preview, apply,
check and explicit recovery are now exposed through `library.cmd` for an
authorized Sandbox experiment; an isolated fixture exercised the command
lifecycle using mocked Sandbox and viewer collaborators. Other duplicate and version handling,
broader parity and the remaining acceptance gates are still
open. An internal assessment path now accepts an exact unretained-source
native mapping, binds measurements to those prepared bytes, and refuses a
changed native or an unsafe prepared-content alias. Its isolated fixture uses
mocked inference. Selected measurement also rejects incomplete cached face
results and refreshes them when inference is enabled. Selected FULL/LEAN
binding now prepares all unretained measurement sources, records sealed
preparation and both prepared-native and original-viewer measurement proofs,
and rechecks those bindings before publication. An isolated CLI fixture exercised
the real Sandbox path guard, preparation, staging, duplicate/version archives,
Gallery/Overview/Review generation, transaction check and rollback in both profiles; face
inference and authorization were mocked. It did not establish a real-library
run, browser behavior, runtime cost or human acceptance. At that checkpoint,
FULL/LEAN binding had no interruption resume. The subsequent library validation passed 94 suites and 2,090
tests with one skip. At that checkpoint, a hard interruption
during viewer finalization left a pending journal and shared recovery
deliberately refused to proceed without inspection. A
child-process fixture abruptly exited after writing a partial finalizer report;
both recovery preview and apply refused and preserved the published image,
partial report and journal. This does not establish automatic crash recovery
or an interruption of the actual viewer generator. IU19
and IU20 remain open.

**Nov 25 finalizer interruption continuation:** shared recovery can now
restore an interrupted publication when every file in the recorded viewer
directories still matches the pre-publication snapshot. A child process
exited before viewer writes; the isolated fixture verified recovery and
refusal of changed, missing and new report files, plus continuation after an
interrupted rollback. A separate hard-interruption
fixture still refuses partial viewer output and preserves the journal and
published bytes. This is not a concurrency lock or automatic recovery of
partially written reports; installed runs remain bound to their recorded code.
The affected transaction, retirement, rebase and viewer suites passed 244
tests before the additional rollback-interruption assertion passed separately.

**Nov 25 sealed-preparation continuation:** `--named-recovery-bind-resume`
reuses complete, origin-sealed FULL/LEAN preparation under the same run
after checking the current source set, profile, manifest and artifacts.
It reassesses the current state and repeats inference; it does not resume
partial preparation or a native cache. Isolated CLI fixtures interrupted
both profiles after real preparation, rejected changed source, manifest,
seal and profile plus an existing cache, then resumed, published, checked
and rolled back. Inference and authorization were mocked. No real-library
run or human acceptance is implied.
Selected runs now also write a separate start binding covering helper
implementations, installed distribution versions, actual local preparation
model bytes, recipe and inputs before preparation. This
allows `--named-recovery-bind-resume` to reuse per-image checkpoints when
that binding and the original preparation start seal still match. Isolated
LEAN and FULL fixtures interrupted after one image, rejected changed source
and helper-code and detector-model bindings, then reused the checkpoint.
Older incomplete runs without the new binding, or runs interrupted before the
origin-start record, remain non-resumable; never overwrite their evidence.
An output published without its complete origin seal also remains a hold.
After these changes, `bin\validate.cmd --scope library --check` passed 94
suites and 2,094 tests with one skip; inference and authorization remain
mocked in the continuation fixture.

The requested whole-process completion also depends on IU18's cast/name
correction evidence and collision transaction. A choice between automatic
per-photo evidence, exact-content/lineage evidence, or explicit review was
requested; the user later clarified the desired outcome: the trusted name
follows recovered photos, the same-name remainder receives a verified prior
or generated name, and a different-name remainder keeps its name. The
[canonical naming contract](2026-10-22-identity-family-naming.md#oct-30-named-and-unnamed-various-acceptance-contract)
records the distinction. IU18/IU19 remain open for the full identity-evidence,
collision and cross-path transaction implementation.
An isolated same-name fixture exposed an old member matching a rival while
selected preview silently retained it under the trusted name. Selected
preview lists assessed same-name remainders that do not qualify for that
identity. Trusted rebase lists and stops
publication if its independently assessed same-name remainder is still in
that identity after rebase routing; a released photo can instead route
elsewhere. FAST selected recovery binds a nonvoting Gallery copy to an
individually admitted same-folder photo only when their original bytes match
exactly, without adding a vote. Other nonvoting copies are held unless rebase
routes or archives them elsewhere. These are safeguards, not a complete
duplicate-held assessment.
An isolated filesystem-journal fixture now exercises a proposed split shape:
old and new name histories and a catalogue replacement publish together and
recover exactly, including an injected publication failure. It does not stage
real retained artifacts or implement the identity split.
The experimental selected FAST binding now stages a restricted generated-name
split for a non-cast identity with supported original and history assets. A
fixture exercises the real bind, permissions, native/catalogue staging,
projected matching, family finalization, journal publication and rollback,
including an injected viewer-finalizer failure; viewer generation itself is
stubbed. Recovery refuses new content in its created folders before modifying
the library. Generated identity folders are created exclusively; fixtures
also preserve and hold concurrent folder creation or new files instead of
merging them into the split. FULL/LEAN intake, rebase, unresolved nonvoting
copies, unsupported auxiliary assets, fixed cast and protected/dependent cases
remain held.
The FAST split also stages verified owned derivatives and partitions their
manifests; fixtures check altered/unowned assets, journal rollback and the
original manifest bytes. This is
not installed Sandbox or human identity/crop acceptance.
The FAST split also transfers verified active retained preparation sets with
displaced photos and preserves kept sets. FULL-set staging and LEAN
shared-native fixtures verify publication and rollback; the LEAN fixture
uses the real selected bind/apply path with mocked viewer generation.
Altered or unowned artifacts and historical indexes, including external
indexes referencing transferred photos, remain held. Eight affected suites
passed 519 tests after this change; the supported library scope then passed
94 suites and 2,117 tests with one skip. No installed Sandbox acceptance is
implied.
Before the derivative split, the supported full-library check passed 94
suites and 2,114 tests with one skip. After the derivative split, eight
affected suites passed 512 tests, including the exclusive-folder race guards.
Review now distinguishes a missing catalogue folder from a recoverably
retired one only when an applied publication journal binds the current
catalogue and verifies its retirement and recovery evidence. Stale or
ambiguous evidence remains a warning. Isolated tests cover this distinction;
the previously observed installed warnings have not been rechecked.
The affected intake/rebase, reconciliation and Review suites passed 411 tests.
A cross-path fixture also checks Sister and Angel outliers: selected recovery
retains them as cast-protected, and trusted recovery proposes neither for
reclaim. The fresh rebase independently releases these low-scoring members
to `Various/review` under its existing release rules; this is a scope
difference, not approval of a cast-name correction or a whole-slot move.
Another isolated fixture verifies that conflicting trusted folders sharing
an ID or exact content are rejected when either or both folders are selected
and by the whole-rebase planner, without changing their source bytes. The
cross-path integration suite passed 31 tests; this is not general
batch-order equivalence or installed-library proof.

The broader library validation initially found that the existing machine
tuning test was missing from `bin\validate.cmd`'s full-test inventory. It was
added to the launcher, and the affected quality-gate and machine-tuning tests
passed. The repeated `bin\validate.cmd --scope library --check` completed
successfully: 94 suites, 2,087 tests, one skipped, including linked recovery
directory and journal guards (Windows junctions). After the measurement CLI
and inventory guard changes, an isolated real-model run measured two face
fixtures and one zero-face fixture, rechecked the saved cache, and ran the
matching preview without changing the source cache; its Sandbox guard was
stubbed.

- **IU19 test debt (RA2j):** the selected-recovery scenarios currently share
  an oversized `test_normal_rebase.py` fixture. Extract a cohesive named
  recovery fixture without changing its assertions before treating the test
  suite as the long-term maintenance home.

- **IU19 transferred to the [execution spine](../../2026-11-05-priority-reset.md#m1-execution-and-transfer-ledger):**
  design and implement selected incremental trusted named-folder intake,
  building on existing transaction and named-intake primitives rather than
  running a whole-library rebase. IU12 still owns native named intake in SIMPLE; IU18 owns
  name/cast proof, IU16 named retention, IU14 rival Review audit, and
  RA2d/RA2j the evaluation and shared normal-flow gates.
  - **Select and bind:** explicitly select one or more
    `Various/<Name>` folders and their Gallery/Review sources; bind safe
    names, paths, stable photo IDs, full hashes, catalog, policy, code and
    measurement/recipe identities. Show unselected arrivals and unrelated
    identities as unchanged. A supplied folder asserts its name, including
    when all its photos already exist; it does not assert that a mixed old
    identity is one person.
  - **Inventory and measurements:** inspect eligible person Gallery and
    Review, incoming and relevant retained/archive versions with exact
    provenance and explicit exclusions; keep Artists separate. Reuse only
    content- and model-bound valid measurements. On a fresh snapshot, identify
    missing/stale measurements and provide a safe, explicitly scoped way to
    establish them without silently skipping rivals or installing a rebase.
    Record its preparation, cache and write effects and distinguish it from
    the relatively small set of final assignment changes.
  - **Trusted cores and rivals:** form references from eligible independent
    trusted Gallery originals, deduplicated by actual content; do not let
    contested, Review-only, unusable or unverified aliases become votes.
    Assess existing photos individually against the trusted and all relevant
    eligible rival cores under the applicable admission/quality rules.
    Report unavailable evidence, close rivals and held/protected cases;
    similarity or shared IDs alone cannot prove a whole identity is correct.
    Do not release unrelated small Potentials or silently perform a
    whole-library reassignment.
  - **Duplicates and history:** separate same-ID/same-byte, same-byte across
    IDs, verified preparation lineage and same-ID/different-byte cases.
    Respect the supplied trusted version's precedence without calling
    different bytes identical or deleting originals; preserve recoverable
    old versions and content-bound decisions. Detect conflicts between
    trusted folders and report exact dispositions. Duplicate-only intake
    must still assert the name and record its evidence rather than becoming
    a no-op.
  - **Names, partial and complete recovery:** keep a partly recovered old
    identity and its remaining photos. Keep its different name; when it uses
    the trusted name, free that name and give the remainder a generated or
    verified historical name. Only supported complete recovery
    to one trusted Gallery may establish old-person continuity/retirement;
    the existing guards and held cases remain visible. Resolve occupied names,
    protected identities, decisions, workflow selections and changed person
    names behind fixed Sister/Angel character slots through IU18 and the
    [naming contract](2026-10-22-identity-family-naming.md#oct-30-named-and-unnamed-various-acceptance-contract);
    keep unresolved collisions on hold rather than forcing a swap or merge.
    Preserve person IDs, aliases, history and affected references as required.
  - **Preview, apply and inspect:** provide supported selection, preview,
    bound apply, check and recovery with a repeat-safe journal and visible
    per-photo source, prior owner, rival evidence, proposed destination,
    version disposition, name/history changes and holds. Changed input,
    catalogue, configuration or measurement evidence invalidates the plan;
    errors and partial publication must be explicit. Preserve source files,
    unaffected memberships and cast slots, and refresh/check affected
    Gallery, Overview and Review products without touching Production.
    Document launcher/help, scope, profile/recovery and side effects.
  - **Test:** isolated fixtures cover new identity, duplicate-only name
    assertion, partial and complete recovery, mixed/look-alike identities,
    all-rival competition, ambiguous and unavailable evidence, Review,
    same-ID different bytes, cross-folder conflicts, name/cast collisions,
    protections and workflow references, stale preview, interrupted
    publication, recovery and repeat. Verify sequential small batches and
    batch/order conflicts explicitly; do not assume 62 simultaneous folders
    produce the same result. Apply the selected rules and resolve remaining
    boundaries through the current design rather than assuming old thresholds.
    Exit also requires IU20's installed proof and
    human identity/crop acceptance; passing fixtures alone is not delivery.
  - **Cross-path parity (IU19/IU12):** exercise the same source-bound
    assertions, duplicate/version rules, rival evidence, partial/complete
    reclaim and fixed-cast/name guards through incremental and whole-library
    entry points. Compare like-for-like decisions where the frozen inputs
    and eligible rivals are equivalent, and explicitly explain differences
    caused by scope, batch composition or rebase release. Exercise a
    representative 62-folder rebase fixture without claiming a real
    62-folder run or requiring identical results for different snapshots.

### Nov 25 cast contamination and disposable-test feedback

The user asks to verify a differently named trusted identity associated with a
fixed Sister/Angel slot, where some old-slot photos do not belong to the
trusted identity and a supplied trusted-folder photo may instead belong to a
close rival. IU18 owns the fixed-slot/name transaction and IU19/IU12 own
incremental/rebase parity. A fixed character folder must not be renamed or
silently treated as one homogeneous person. Preserve per-photo evidence,
remaining memberships, names and histories; unresolved cast correction,
protection or name collisions remain held. Do not equate a stronger rival
score with an identity decision.

The legacy seed match now ranks and tests unrounded scores rather than
rounding candidates into the automatic threshold or rival margin. Boundary
fixtures and its 70-test command suite pass. This does not resolve its
face-only identity limitation or implement the selected fixed-slot transaction.

Both selected recovery and trusted rebase now report an independent
leave-one-out assessment of supplied photos, excluding the candidate's ID,
original content and prepared-measurement content. Ambiguous or unqualified
photos are held; a rival proposal must pass the existing destination gate and
all-rival margins. Selected FAST fixtures can route a clear rival or hold an
ambiguous photo outside the trusted core when each asserted identity retains
a supported core and protections allow it. Insufficient independent evidence,
including a singleton, or a protected hold blocks publication; matching
decisions are provisional when blocked. Trusted rebase reassesses supplied
photos and proposed recovery after settlement, binds that evidence to replay,
and can route a clear rival or hold an ambiguous source outside the trusted
core when those checks pass. Missing final rival cores, a formerly supported
source losing support, or a changed recovery destination block publication.
FAST fixtures cover a rebase rival transaction and recovery, a Review hold,
and bound-plan and missing-rival refusals. Selected FULL and LEAN fixtures
also exercise rival routing and ambiguous holds through real preparation,
publication and recovery; subsequent FULL/LEAN rebase fixtures cover the
same routing and recovery with mocked detection/embeddings. Installed
acceptance remains open. A fragmented
old identity may compete with the asserted name and exhaust its independent
core; its recovery/assessment ordering remains a blocker. A blocked cast
preview now reports provisional moves without claiming their publication
permissions were verified, and apply still refuses them. Reassessment also
retains the initial per-photo decision when the remaining core disappears.
If removing other rejected voters changes a previously rejected source into
a supported one, it may rejoin only when its asserted identity already has
an independently supported supplied voter and a fresh leave-one-out joint
assessment still supports every retained voter. Otherwise it remains held;
its earlier rival proposal is not reused as a final routing decision. Focused
fixtures cover successful restoration and a restoration that would disqualify
another voter. This does not resolve an overlapping identity without an
independently supported supplied anchor. The reconciliation, fresh-integration
and normal-rebase modules passed 366 tests after this change.
For that overlapping case, a previously clear rival is now re-evaluated
against all remaining independent rival cores when only its asserted core
has disappeared. It must still pass normal admission and the applicable
margin over the recorded earlier own score and every remaining rival;
otherwise it stays held. The earlier own score remains explicitly identified
as historical evidence and does not become a current core vote. This
preserves a clear rival in the preview but does not unblock publication when
the asserted identity has no supported source. Selected-intake and rebase
fixture previews and a changed-rival refusal passed; publication and installed
acceptance remain open. The affected reconciliation, fresh-integration and
normal-rebase suites passed 366 tests after this change.
The five-module regression passes 412 tests after its transaction fixtures
were changed to use mutually supported trusted photos; a separate fixture
preserves the overlapping-old-core case as a blocked hold. The user later
reiterated the immediate priority to run and verify the clean no-incoming
Sandbox rebase. That test does not exercise or close the remaining named
intake and disposable-archive gaps; keep those open for their own fixtures
and later universe scenarios.
The user clarified that the identity should use the best-supported fit
available at the time, with uncertain photos in Review and clear rivals
routed normally. IU19/IU12 own implementing and testing this in both entry
points; a blocked preview does not yet satisfy that clarification. Disposable
Sandbox and universe runs are already authorized to skip backups. RA2j owns
the remaining supported no-copy behavior, while retaining source inputs,
receipts and GUI dependencies.

**Nov 26 trusted-fragment clarification (IU19/IU12, open):** a trusted named
arrival must not lose to an old Gallery placement merely because the same
photo is already there. Reconcile matching duplicates and versions to the
named input, preserve displaced bytes and provenance, and reassess affected
fragmented photos under the normal gates: an old placement may recur because
it wins on current evidence, not because it was retained by default. Other
groups should be able to form organically. Ambiguity goes to Review, not an
unsupported identity. This is a requested outcome, not yet established by
the current selected recovery, which can retain an out-of-scope old member
and blocks some recorded or protected collisions. IU19/IU12 own the
incremental/rebase implementation and parity; IU18 owns affected cast and
identity-continuity safety. Define and bind the affected source scope without
silently converting ordinary incremental intake into a whole-library rebase.
Preserve original bytes, decisions and recovery evidence; do not infer a
same-photo relationship from an ID or visual similarity alone.
One deterministic planner characterization confirms the gap: from one old
Gallery, a candidate matching the selected trusted identity is proposed there,
but another candidate with a qualified `Models` rival is marked
`preserveStaged` solely because that rival is outside the selected set. It is
not yet evidence that affected-gallery repooling or its publication works.
The existing two-round admission planner can form a coherent new identity
from a jointly pooled fixture after the former core is withdrawn. Wiring
that into recovery still requires an inventory-bound affected scope,
independent reference withdrawal, protected/nonvoting dispositions, preservation
of old names and identity lineage, and a checked transaction for both partial
and emptied old folders. Bound rebase replay must validate the selected
decisions; the later audit is nonmoving. Merely allowing every unrelated rival
in the current per-photo helper would not implement this contract.

### Nov 27 Most Wanted standalone: expected outcome and restart point

**Nov 27 preview-interpretation feedback (IU9/IU12/IU19/IU20, open):**
the user needs a plain-language explanation of supported, grouped, matched,
Review and held diagnostics at the top of the preview, with conditional
Gallery/Review/staging views, per-photo rival evidence and reasons. Distinguish
provisional suggestions from actual moves; avoid forcing a named match or
splitting identities solely on an uncertain comparison. Show original and
selected prepared pixels separately, preserving manifest and source bindings;
investigate processing selection rather than assuming logos or borders were
removed. IU9/IU19 own the grouping and rival decisions; IU12 owns intake/rebase
parity; IU20 owns the clean-universe full-processing, applied Gallery/Review
and human-acceptance evidence. This feedback does not close those tasks.
The user now specifies three sequential Most Wanted validation scenarios:
(1) fresh, (2) existing Sisters/Angels, then (3) full existing Sandbox. Review
each processing GUI and decision for the baseline, and repeat affected
scenarios after code or logic changes before advancing. These are IU9/IU20
acceptance sequencing, not permission to change Production or silently reset
the reusable inputs.

**Nov 27 priority and scope:** the then-selected scenario was the 13
user-supplied named folders in a fresh universe containing no other photos.
The user expected all 13 named
identities to survive and appear in the resulting Gallery. The input folder
name is the asserted identity, not proof that every submitted photo belongs
there. The supported identity should retain its name; eligible movable photos
may route or form a new group under the current contract, while unplaced
singles and sub-minimum candidates stay individually in `Various/review`.
Protected photos and existing cores stay. Close scores are not an instruction
to force every photo into the supplied name. Preserve source history, photo
bytes, independent-voter, quality and protection safeguards.
If evidence cannot support a name or an assignment, show the limitation;
do not manufacture a core, silently drop the name or relax thresholds merely
to reach 13. The unresolved best-supported-group decision remains governed
by the [naming contract](2026-10-22-identity-family-naming.md#oct-30-named-and-unnamed-various-acceptance-contract).

**Observed, not installed:** `most-wanted-alone-20261127-21` is a LEAN
read-only diagnostic, not a successful named-intake result. It conserved all
275 inputs and still blocks publication. The 54 supported, 53 conditionally
grouped, 24 matched, 50 Review and 94 held decisions are exploratory and
not final assignments or accepted identities. Only eight source names have
supported diagnostic photos; the other five have no supported named core.
This does **not** meet the user's expectation that all 13 survive.

| Submitted folder | Inputs | Supported | Grouped | Matched | Review | Held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Freya Hadley | 4 | 3 | 0 | 0 | 1 | 0 |
| Katia Duvanti | 2 | 0 | 0 | 0 | 0 | 2 |
| Amara Cross | 29 | 5 | 5 | 2 | 10 | 7 |
| Angelica Vale | 55 | 8 | 17 | 5 | 8 | 17 |
| Arden Hart | 5 | 0 | 0 | 0 | 1 | 4 |
| Fia Hadley | 31 | 9 | 7 | 3 | 5 | 7 |
| Jacinta Alden | 21 | 10 | 2 | 1 | 4 | 4 |
| Lorelei Fletcher | 8 | 0 | 1 | 1 | 1 | 5 |
| Nadia Lora | 20 | 7 | 1 | 4 | 7 | 1 |
| Olivia Vale | 6 | 0 | 1 | 0 | 0 | 5 |
| Petra Cole | 48 | 8 | 14 | 2 | 4 | 20 |
| Petra Moss | 6 | 0 | 1 | 0 | 1 | 4 |
| Zara Lane | 40 | 4 | 4 | 6 | 8 | 18 |

These are counts by **submitted folder**, not counts currently installed in
those identities. The diagnostic found no local multi-photo seed for Katia,
competing seeds for Arden, and failed unique seed qualification for Lorelei,
Olivia and Petra Moss. It saved the individual failure evidence for three
withdrawn Lorelei seed members; the remaining two-member seed still failed.
The 54 previously supported photos remained supported in that seed experiment.
Receipt SHA-256:
`a6ca7411f30c73544f4d5ba51b0aa7a6e7315cbb7055b01a2b8af964fb4ce8cd`.

**Pause and resume:** as of Nov 27, no rebase process was running; preview
21 exited 0 without publishing or moving photos. The existing Working is
`B:\Sovereign Territories Universes\most-wanted-alone-test-20261126\Sovereign Territories Sandbox\Working`.
Its reusable input baseline and run 03 preparation remain intact. The
run 03 preparation manifest SHA-256 is
`48488b98e8045653735fb354483e7f8acd4492ad4b775077adcf83bbe256e6dd`.
The read-only joint disposition and named-seed diagnostics now also reject a
changed frozen-reference version, even if the reference photo IDs are
unchanged. They also bind the saved source and measurement hashes of both
retained and withdrawn references. These diagnostic safeguards do not bind
every scoring input or permit publication; preview 21 predates the code
changes. Candidate source folders and source/measurement hashes are checked
before stabilizing a reused diagnostic and again before planning dispositions
or named seeds; this is not a fresh byte verification or complete policy and
vector binding.

**Nov 27 preview 22:** the rival bound now enumerates all nonempty equal-weight
reference subsets when there are at most six, falling back to the existing
conservative bound for larger or nearly cancelling sets. This does not change
admission thresholds or authorize publication. The shared reconciliation,
normal-rebase and fresh-integration suites passed 392 tests; `bin\check.cmd`
passed. The new LEAN preview reused the verified run 03 preparation, conserved
275 sources and remained publication-blocked. Its conditional dispositions
were 58 supported, 48 grouped, 20 matched, 52 Review and 97 held. A two-photo
Lorelei seed conditionally qualified after three seed members were withdrawn;
the 58 previously supported sources remained supported in that separate
experiment. Katia has no local multi-photo seed, Arden has competing seeds,
and Olivia and Petra Moss have failed seeds. These observations are neither
final assignments nor evidence of human identity acceptance. Receipt SHA-256:
`c33e57fd22bbeb7455270489f089da10b907e9f142c9faaf1292e768bb691c4d`.
The shared reconciliation, normal-rebase and fresh-integration suites
passed 391 tests with the processing environment; fixture success is not
installed or human acceptance. The worktree contains extensive uncommitted
work, including untracked `normal_named_import.py`; preserve it across
restart and do not reset, clean, commit or push it implicitly.

**Nov 27 fragmentation investigation (IU9/IU19, open):** the user questions
the number of new identities and staged photos, especially for Angelica Vale
and Petra Cole. Preview 22 is not an applied result: the ordinary fresh
release selected zero photos and its settle pass released or moved zero.
Its separate blocked joint diagnostic first assessed the submitted trusted
cores, then withdrew unsupported votes and regrouped pending photos against
the remaining cores. Three stabilization passes withdrew 11 and then two
previously supported votes, leaving 58. The source-folder breakdown is:

| Submitted folder | Initial supported | Initial rival | Initial hold | Diagnostic supported | Grouped | Matched | Review | Held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Angelica Vale | 14 | 2 | 39 | 11 | 16 | 2 | 10 | 16 |
| Petra Cole | 10 | 0 | 38 | 8 | 12 | 2 | 6 | 20 |

Angelica's 16 grouped photos occupy nine provisional groups; Petra's 12 occupy
eight. These are exploratory groupings, not proof of different people or
authorized releases. In one Angelica example, the saved home-core score was
0.156 after assessment, while its proposed three-photo group, all submitted
as Angelica, showed a 0.745 independent group score. In one Petra example,
the home score was 0.144 and the regrouping offered a singleton Potential
because the recorded rival scores were below the 0.30 yellow threshold.
Scores use different reference sets and are not directly interchangeable.

The saved assessment and final ungrouped diagnostic deliberately force
`referenceQualityEligible` false while checking matches against fixed cores.
Consequently their generic "match-only dominant-face" reason can describe
that temporary restriction rather than an actual face-quality finding: the
Petra singleton above carries that initial reason but the pooled grouping
marks it reference-eligible. Do not interpret that label alone as evidence
of multiple faces. IU9/IU19 retain investigation of core formation,
reference withdrawal, score trajectories, singleton creation and misleading
diagnostic reasons, with photo-by-photo review before any rule change. IU12
retains shared intake/rebase parity and IU20 retains applied/human acceptance.

**Preview 23:** the blocked diagnostic now also reassesses the unambiguous
conditional named seeds together with compatible proposed groups and
previously supported sources, and the recap labels that context. This remains
diagnostic-only; no name or placement is approved. The preview reused the
verified LEAN preparation, conserved 275 sources and remained publication
blocked. Its seed-inclusive results were 58 supported, 50 grouped, 20 matched,
53 Review and 94 held; Lorelei Fletcher's two-photo seed was included. The
recap check passed and the two Lorelei original and selected prepared images
loaded in the browser. Shared reconciliation, rebase, fresh-integration and
recap suites passed 441 tests; the new integrated seed fixture also passed.
Receipt SHA-256:
`1079a43b0477bd9bfb78b1fd02139d05f1c8e01c6e413d722bd1f3819a7544ed`.
These checks do not prove installed placements or human identity acceptance.

On Nov 27, at the user's request to distinguish current work, 18 older
universe directories were moved intact into
`B:\Sovereign Territories Universes\_archive`. Seven current directories
remain at the universe root, including the standalone test, prepared source
and populated fresh inputs. Each move's top-level inventory was checked;
the standalone preview 21 receipt and run 03 manifest hashes remained
unchanged. This was a same-drive move, not deletion or a full content-hash
audit, and reclaimed no space. Historical receipts may contain their former
absolute paths: restore the relevant archived directory to its original path
before relying on path-bound checks or reports.

The Nov 27 restart point was preview 21's per-member evidence, followed by
joint-disposition and naming work, a fresh code-bound preview and standalone
acceptance before the existing-gallery comparison. Later previews and applied
results are recorded below. The Dec 2 delivery plan now orders the shared
engine and Sandbox proof; preview 21 is evidence, not an instruction to patch
the old orchestration. IU12/IU19 and IU9 retain grouping, name continuity and
matching obligations; IU20 retains installed and human acceptance. Preserve
source, transaction/recovery and rebase/selected-intake parity.

**Nov 26 Most Wanted comparison (IU9/IU12/IU19/IU20, open):** the user wants
the same named-source, duplicate and best-fit rules in both incremental intake
and rebase. After implementation and validation, test the user's prepared Most
Wanted named folders first in a fresh empty universe and also against current
rebased galleries. Compare what remains together, is reclaimed from fragments,
moves to a clear rival, splits into an organic identity or needs Review.
The user expects some of their own groupings may be wrong; no named source
automatically proves identity. Preserve reusable, separately identified fresh
inputs/baselines and copy them into disposable Working runs rather than
overwriting the reusable copy. Bind inputs and document the run/profile, code,
conservation and viewer evidence so rule changes can be replayed comparably.
Production and source folders remain untouched; human identity/crop acceptance
is separate. IU9 owns the Most Wanted comparison, IU12/IU19 own path parity and
regrouping, and IU20 owns installed runs and reusable baseline verification.
On Nov 26, a read-only directory listing found 275 direct image files in 13
named folders under `B:\Most Wanted`, plus an empty `Various` child. That is
the user's preserved source, not a processed result; re-inventory and bind
the actual bytes when preparing a run. The empty child is the unnamed pool,
not an asserted identity called Various.
The previously empty `most-wanted-fresh-20261126` Working has since been
populated: its `Various` now contains those 13 named folders, an additional
`Confident Allure` folder with 15 direct files, and `Originals` with 275
direct files. Preserve these separately supplied inputs; do not treat that
Working as empty, silently process `Originals` as a person, or reset it to
make the comparison. Their provenance and overlap are not established by
the directory counts.
A read-only SHA-256 multiset comparison found 273 exact byte matches between
that `Originals` folder and the 275 named-source files in `B:\Most Wanted`,
with two unmatched files on each side. The two unmatched files must not be
discarded or assumed to be the same photos without further evidence.
The separate `most-wanted-prepared-from-b-20261126` input baseline was
previewed and copied from `B:\Most Wanted`: 275 photos in 13 named folders,
73.1 MiB, no byte-identical extras, no skipped entries, and one workflow-photo
replacement note requiring the normal rules. Its independent check verified
both 275 Working files and 275 reusable Universe-Source files against
manifest SHA-256
`75d421c050eb769fbc9e139c4fe2d0af42de79092d34f3b73380dfafbd20121e`.
It does not include the separately supplied `Confident Allure` or the two
unmatched `Originals` files in the other Working; their disposition is not
inferred. The baseline has not been processed or identity-accepted.
The read-only `--named-intake-preview` on this fresh Working reported 275
named sources, 13 selected identities, zero existing-gallery sources and zero
trusted-conflict sources. Its 275 distinct-content reference candidates have
not been measured for face quality or identity; the inventory is not an
atomic snapshot, matching result or authorization to publish.
The disposable `most-wanted-alone-test-20261126` Working was copied from
that Universe-Source and independently verified all 275 inputs (manifest
`71d491913408d6a06962eb35bb08cef4e0fa830d99d6fe3214de2bfdfcb03cf7`).
Its first trusted LEAN preview stopped before preparation: two singleton
arrivals shared workflow-selected IDs from shared configuration, and the
trusted-replacement guard treated them as replacements even though this
Working had no old photo or catalogue record. A focused regression reproduced
the stop. Classification now permits only the no-prior-source, no-record
singleton case; selected photos with an old source or record and explicit
locks/anchors remain protected. Three targeted classification tests passed.
The fresh integration and normal rebase modules plus the normal-admission
class subsequently passed 332 tests. This does not change shared workflow
configuration or prove installed results.
The next preview stopped before preparation because the configured four
workers required 11 GiB and only 4.20 GiB was available. A new run,
`most-wanted-alone-20261126-03`, used one worker, prepared all 275 photos and
completed its LEAN trusted preview. It proposed 275 moves but explicitly
blocked apply: all 275 final trusted-source assessments were held after
candidate-independent cores became unavailable. The preserved prior
assessments include seven rival proposals, six quality holds, 175 photos that
did not independently qualify for their asserted identity and 87 unavailable
core holds. These are provisional assessments, not final dispositions.
The receipt, origin seals and preparation remain under the test Working's
`_reports\runs`; do not apply this blocked preview or discard its evidence.
IU9/IU12/IU19 own the missing organic regrouping and independent-core handling.
The prior decisions included 105 match-only dominant-face photos unable to
found an identity individually and 62 existing-identity matches requiring
Review. The later cascade removed all 13 cores, so these numbers must not be
presented as final placements or bypassed by merely ignoring unavailable
rivals; the requested joint pooling and protection/lineage checks remain open.
A narrowly scoped experiment retained a withdrawn singleton as nonvoting
rival evidence, while still holding ties, protected rivals and measurement
aliases. Its synthetic regression and 333 shared admission/rebase tests
passed against the experimental code. A new standalone LEAN preview,
`most-wanted-alone-20261126-04`, independently verified and reused the prior
preparation manifest rather than rewriting the old receipt. The experiment
did not solve the real case: two other named cores, Olivia Vale and Petra
Moss, also became unavailable and the final assessment again held all 275
photos. The trial was reverted; current `named_intake.py` again matches the
earlier preview's hash. Preserve the trial receipt (SHA-256
`aebb65545a8bd7564750b09f7c24c5d73d2436c127165bec81dc8a3c31e2ebe0`)
as historical evidence, not an apply candidate; it binds a different
implementation. The next IU9/IU12/IU19 gate is a complete joint grouping
design and focused fixture that handles unsupported multi-photo groups and
organic identities, with independently bounded rival evidence and protected
lineage. Do not start the existing-gallery comparison until a standalone
preview has sound, conserved dispositions and passes the relevant gates.
The new read-only `trustedJointGroupingEvidence` runs ordinary pooled
matching without the asserted named cores or name claims. The earlier
`most-wanted-alone-20261126-06` LEAN preview reused the verified preparation
and conserved all 275 inputs: its diagnostic proposed 90 provisional groups
(62 singletons), including 17 groups with photos from multiple named source
folders, and held six. These are exploratory grouping results, not accepted
identities, name assignments or installed photos. They do not include rivals
inside excluded named folders and cannot resolve the named-core collapse;
publication remains blocked. The receipt SHA-256 is
`5881d8fadd5d045f7e72320cc7ae39736cfc78507626456ad179f48eb599acd0`.
`most-wanted-alone-20261126-09` adds per-folder candidate clusters using the
same ordinary formation rules; 12 of 13 named folders had at least one group
of two or more reference-quality candidates, while Katia had none. Fia had
two equally sized largest groups, so no winner is implied. These are local,
preliminary candidates, not independently all-rival-qualified cores.
The conservative trusted-rival span bound passed focused fixture cases but
the real preview still held all 275; it is not an apply candidate. Its
receipt SHA-256 is
`6f6778747642519b3e2d4d3096b535a88632a412ce7415553fa2c864433ec1d2`.
After the diagnostic and bound changes, `bin\check.cmd` passed and
`bin\validate.cmd --changed HEAD --check` exited 0 for both the 53 isolated
mutation checks and the full offline regression. Existing unclosed-file
`ResourceWarning` messages remain; these checks do not prove installed
placements, complete the grouping fix or authorize applying preview 09.
Subsequent preview `most-wanted-alone-20261126-10` still held all 275. A
read-only conditional seed assessment in preview 11 qualified no candidate
groups; preview 12 recorded the individual rival-bound blockers. A tighter
certified nonnegative-cone bound in preview 13 produced 62 supported sources,
nine provisional rival matches and 204 holds, but five asserted folders still
had no supported source. Its seed diagnostic still qualified no groups, and
publication remains blocked. These are not installed placements or identity
proof. Preview 13 conserved all 275 inputs, reused the verified preparation,
and its receipt SHA-256 is
`565875004667d8542fa97a3d38d7c66c71c215e43677e101bceb3ae9c56d7c08`.
The 335-test shared admission/rebase/integration run passed before the
conditional-seed and cone additions; after them, the 117-test admission
class and 194 combined admission/integration tests passed, as did
`bin\check.cmd`. The later `bin\validate.cmd --changed HEAD --check` also
passed both the 53 isolated mutation checks and the full offline regression
against the cone and conditional-seed implementation. A later diagnostic-only
guard prevents a unique seed candidate from being reported while another
source seed remains held; the 117-test admission class passed after that
guard. Joint pooling, supported naming, transaction parity and the standalone
apply/check remain open.
During regrouping work, a separate direct-input defect was reproduced: a
held or rival photo directly under `Various\<Name>` failed move validation
because the old path exception also asserted supported named membership.
Direct-source provenance is now distinct from identity support. FAST fixtures
exercise selected-intake Review and rival publication/recovery, plus rebase
rival publication/recovery and Review preview. This does not resolve the
standalone core collapse or authorize applying an older preview. The shared
reconciliation, normal rebase and fresh integration suites passed 381 tests;
the four final direct-source tests and `bin\check.cmd` also passed.
Preview `most-wanted-alone-20261127-14` added fixed-group qualification to
the pooled diagnostic without surviving named cores: 47 of 90 proposed
groups qualified conditionally, 43 were held and six inputs were
unclustered. This is not name, placement or identity proof. Its receipt
SHA-256 is `5d59a1a4a391d5376dd6147e5453d5e18ebabc7993f6cc9ba3d8db69f939e4eb`.
Preview `most-wanted-alone-20261127-15` preserved the 62 supported
sources and withdrew unsupported votes before regrouping. It conditionally
qualified 45 of 64 proposed groups against the surviving named references;
19 groups were held and 62 photos were outside the groups. When those
conditionally qualified groups were added as rivals, seven of the 62
previously supported sources became held. The preview conserved all 275
inputs and remains blocked; the 45 groups are not final placements, and
withdrawn named rivals and changed reference versions need further
assessment. Its receipt SHA-256 is
`6512dfc4fcc67df9225bbe298fa61db1997f910cb1bb9cf6455df0f365ba2109`.
Both previews bind earlier code and must not be applied. Fixed-reference
regrouping now prevents matched arrivals from silently becoming existing-core
votes; 123 focused tests and 78 fresh-rebase integration tests passed after
that change. Final joint revalidation, naming, cross-path transaction parity
and standalone apply/check remain open.
Preview `most-wanted-alone-20261127-16` added conservative bounds for
withdrawn named rivals: 35 groups qualified conditionally and 29 were held.
Preview `most-wanted-alone-20261127-17` repeated grouping after votes were
withdrawn; three passes reduced supported sources from 62 to a stable 54.
Its final grouping conditionally qualified 34 groups containing 53 photos.
Preview `most-wanted-alone-20261127-18` additionally reassessed ungrouped
photos against the final references: 54 supported sources, 53 group members,
24 nonvoting matches and 144 holds. These are diagnostic results, not
placements, and all 275 inputs remained accounted for. Publication remains
blocked; name claims, lineage, transaction/recovery and installed validation
remain open. Receipt SHA-256 values for previews 16, 17 and 18 respectively:
`d5a3603cdf6894fcf74281622ba4e4d2dbee4666dde2b9c4df23041524eb341a`,
`c054a87a7d3115352e15da7841ef0553f5f1c7d54185ad17b4ee61b94938f25b`,
`ab7b8eb4e99e15dd2cf36acf02f9e593864fe0e92f1574bcd44b0c96cb0b488e`.
The shared read-only diagnostic is now also available in blocked selected
intake; fixture evidence covers both paths, not publication parity.
Preview `most-wanted-alone-20261127-19` routed diagnostic near misses to
Review: 54 supported, 53 grouped, 24 matched, 50 Review and 94 held, with
all 275 inputs accounted for. Preview `most-wanted-alone-20261127-20`
also tried withdrawing an individually failing member and rechecking the
remaining unique seed. No missing named core qualified: Katia Duvanti had
no local seed, Arden Hart had competing seeds, and the Olivia Vale,
Petra Moss and Lorelei Fletcher seeds failed. Three Lorelei members were
withdrawn before the remaining two-member seed failed; the surviving 54
previously supported sources remained supported. These are conditional
diagnostics, not placements or permission to apply. Receipt SHA-256 values
for previews 19 and 20 respectively:
`2ad389977d3c9147eb55e58bb9468c0ccb31125c942d138b5ad7702a68d88958`,
`22c41a5a4bef8318b9a06f02de276ea23a656f514551110ecd177443cdb657cf`.
Both bind earlier code and must not be applied. Subsequent diagnostic code
retains each withdrawn member's failure and prior voters; preview 20
predates that evidence field. IU9/IU12/IU19 still require final joint
revalidation, the specified best-supported naming decision, transaction
and recovery parity, and a fresh code-bound standalone preview before
installed or human acceptance.
The separate `most-wanted-existing-test-20261126` full-gallery comparison
preview bound the clean rebased Working: 30,396 files, 15,784,961,005 bytes,
and 7,171 reproducible derivatives; preview SHA-256
`e7b660cc714812744edeeeebdf20d301495687fdef9d13a0beae5caa1ebe9fcb`.
It excludes archive, backup and prior reports; apply/check, copied named
inputs, viewers and the actual comparison remain separate gates. The reusable
`full-sandbox-20261126` is not overwritten.
At the user's direction to prioritize the standalone failure and proceed one
universe at a time, the comparison apply was stopped during read-only
revalidation, before it wrote a staging or destination directory. Its
preview evidence remains historical; do not resume comparison work until the
standalone scenario has been fixed and validated.
After the singleton correction, `bin\validate.cmd --changed HEAD --check`
selected full regression plus isolated mutations and both subprocesses exited
0 (199.77s and 939.07s respectively). Existing unclosed-file
`ResourceWarning` messages appeared in likeness tests and codex drift;
the run does not establish installed identity or visual acceptance.
The old-universe inventory found run receipts in every earlier experimental
Working, including `named-rename-01`; their uniqueness and disposition have
not been established. Preserve them rather than bulk-cleaning evidence.

Selective current-state universe support now has a preview-hash-bound
`--mode current` apply/check path and 28 independently passing universe
fixture tests. It preserves selected rebased identity trees and their
catalogue, preparation, retained-processing, cache and workflow-selection
dependencies. Missing or ineligible rival measurements cause the whole
candidate folder to be included as an explicitly unscored hold; only normal
single-face-quality Gallery photos vote, and each seed needs an eligible
reference. Confirm actual measurement coverage and the receipt-bound inputs
before creating the three requested universes; their installed checks and
viewer acceptance remain open. A
read-only cache/stat audit found all 2,323 named records bound and measurable,
but 36 records in 21 folders fail the normal single-face reference gate.
The selective mode excludes those photos from centroid votes, reports their
uncertainty and preserves their files. The five identified initial seed
folders each have at least one eligible Gallery reference. Its source-tree
input fixture also checks the unnamed `Various` child and destination-name
collisions; installed behavior remains to be verified.
The first live current-state preview, `rachel-sydnex-current-20261126`,
selected the conservatively chosen Rachel Pizzilato, Lia Joyce and Draknoxa
seeds, two scored rivals (Florence Brookfield and Francesca Rothwell), 20
unscored holds and two dependency folders. It bound 910 source photo records,
910 retained links, 30,257 files and 14,468,771,084 bytes; its preview SHA-256
was `4d8801d9571cdbbb1f4b9eaca0da68dc080c8ae95dfd1b3279f8d38c9969e0e9`.
These scores are selection evidence, not identity decisions. Apply and
independent installed checks both exited 0; the latter verified 30,257 files
and 4,083 directories against manifest SHA-256
`70883ed6334c7cd96e4ec68336198f1952624cbaf5b82ebda557c5a720951788`.
Reports-only generation and its independent check also exited 0. The actual
Overview showed 27 people, 854 Gallery photos and 205 loaded thumbnails;
the Rachel-filtered Review showed 21 of 21 photos, loaded visible thumbnails,
and zero staged actions. Review reported 910 photos overall. This sampled
browser check did not establish identity, crop acceptance or every link.
The empty-universe README generator and the user's existing Most Wanted
README now describe both direct named photos and `gallery` photos; the
28 universe fixtures pass after this documentation correction.
The `drakness-nyxene-current-20261126` preview selected Drakness and Nyxene,
two scored rivals (Cleo Gray and Georgina Baird), 20 unscored holds and two
dependency folders. It bound 945 source photo records and retained links,
30,480 files and 14,501,093,225 bytes; preview SHA-256
`807d11514e9b8e72d232b2848fd953c18d56f1eee30a414f3ea28957fd772a5f`.
Apply and independent snapshot check exited 0; the latter verified 30,480
files and 4,109 directories against manifest SHA-256
`c7bf3d40c3f89a02f95d65635e3bee89d90de03bc0bbca32e0c7ba9d09841a28`.
Reports-only generation and independent check exited 0; Review reports 26
people and 945 photos. In the actual browser, Drakness showed 94 of 94 photos
and Nyxene 22 of 22, with visible thumbnails loaded and no actions staged.
These are sampled checks, not identity or crop acceptance.
The `sisters-angels-current-20261126` preview selected all 21 current cast
folders, 15 scored rivals, 16 unscored holds and one dependency folder.
It bound 1,725 source photo records and retained links, 39,334 files and
19,487,285,188 bytes; preview SHA-256
`bf83f2a9108230047dbbd1290079c07e572c1780b3a1270f9dc12708fbd86001`.
Apply and independent snapshot check exited 0; the latter verified 39,334
files and 5,174 directories against manifest SHA-256
`b7f4540fa64690e14c9712383de33448e7a725e74613ad117a1e6eef76653e3b`.
Reports-only generation and independent check exited 0; generated Review
reports 53 people and 1,725 photos. Browser sampling and human identity/crop
acceptance remain separate.

A focused Nov 26 fixture checks that selected intake and trusted rebase
hold a same-ID, different-byte collision instead of assuming it is the same
photo, whether or not a Gallery membership is recorded. A subsequent fixture
allows the narrower case where a catalogue-bound displaced native's verified
retained original exactly matches the incoming source: both paths bind and
revalidate the manifest and artifacts, and the fixture covers publication,
recovery, changed proof and protected/grouped holds. Selected publication
mocks viewer generation; rebase publication is exercised through staging and
the transaction rather than its CLI. Other modified copies without that
proof, fragment pooling and installed universe acceptance remain open.
An additional fixture exercises the complete-identity case: a verified
displaced native may count toward a complete trusted reclaim when its bound
retained original matches the incoming source. Both selected intake and rebase
plan it and exercise publication and recovery; selected viewer generation is
mocked, and the rebase test uses the staging/transaction boundary. A changed
proof and an unverified same-ID version remain blocked.
The earlier trusted/reclaim-focused regression
across the fresh integration and normal rebase modules passed 26 tests;
the collision, protected-source and exact-copy transaction selection
passed nine tests. After the complete-reclaim correction, the fresh integration
and normal rebase modules plus the normal-admission test class passed 331
tests in 409.7 seconds. These are fixture evidence only.

The `full-sandbox-20261126` Working snapshot applied and its independent
check verified 30,396 files and 4,625 directories. `Various/gallery` is
absent in both the source and snapshot; the check reported the absence but
passed. The first reports-only refresh failed because domain-scoped
configuration did not match the copied workflow selection's shared-config
binding. The scoped-selection fix passed workflow/gallery fixture tests and
a read-only check against this universe. The retry succeeded with 170 people,
2,420 Review records and 7,260 shared thumbnails; reports-only check passed.
Browser sampling opened Overview, filtered Drakness and Nyxene Review,
a retained detail, native photo and history. A later fix adds the workflow
selection and domain modules to reports-only freshness binding; the earlier
reports consequently became out of sync. The final refresh exited 0 after
1,197.49 seconds and bound 22,406 files (11,058,669,480 bytes); the
subsequent reports-only check exited 0. Read-only browser sampling of the
new pages showed 170 people and 2,223 Gallery photos in Overview, 2,420
records in Review, three Drakness and six Nyxene Review photos, loaded
representative thumbnails, retained detail and its current-native link, and
the history-link target. No actions were staged. Human identity and crop
acceptance remain open; the browser console and all possible links were not
exhaustively checked. The snapshot is reset-only and excludes prior report,
archive and backup storage.

Acceptance requires source-bound exact-byte matches across identities and
different IDs, same-ID changed versions, remaining old fragments, clear rivals,
ambiguous Review, newly formed groups, protected/cast conflicts and
partial/complete retirement. Verify both entry points, bound replay,
publication/conservation and recovery in fixtures, then the requested named
universe scenario and actual viewers. No fixture or no-incoming rebase proves
that installed scenario.

The existing rival-backed original-member release is narrower and does not
establish this case. IU19/IU12 and
RA2d/RA2j must specify and implement how to surface and safely resolve such
disagreements, including close rivals and inadequate evidence, without
silently contaminating a trusted core or discarding an original. Preserve the
user's name assertion; do not assume every supplied photo is correct. The
user selected automatic clear slot mapping with an explicit choice for
ambiguity, and clear-rival routing of eligible movable trusted photos before
they can contaminate the core. The earlier request to release unsupported
old-slot photos does not override existing cores, photo protection or the
Dec 2 unresolved-reference and initial-release rules. The
[naming contract](2026-10-22-identity-family-naming.md) records these
decisions; exact evidence, ordering and failure behavior still need tested
implementation in both entry points.

When a character's workflow-selected photo leaves, select the top remaining
Gallery photo in the Sandbox-local selection store, without writing the
Production workspace. Surface an empty/unusable Gallery rather than inventing
a replacement. IU15/RA2j own the missing local selection and its consumers.
The prior proposal-only descriptions do not establish this implementation.

The user authorized a fresh Production-to-Sandbox baseline with no new
incoming photos, replacement of the current disposable Working, then a
complete clean rebase under the then-agreed cast-core and release rules. That
authorization was for the dated run below, not a standing reset or rebase
instruction. Named-intake and disposable-archive follow-up remain open.
Existing universe cleanup is separate; do not bulk-delete old universes.
RA2j owns the run evidence, IU18/IU19/IU12 the named/cast paths, and IU15
the Sandbox-local workflow selection.

On Nov 25, `fresh-production-20261125-01` refreshed the authorized Sandbox
baseline from Production and replaced disposable Working. Its preview reported
7,988 files, 5,038,298,188 bytes, no carried-forward history and no reset
blockers; Production `Various/gallery` was empty and no named incoming folder
was present. Apply and a separate check both passed with the same counts.
The receipt is under Sandbox `_baseline-state/receipts`. The subsequent clean
rebase applied and passed its independent check; its run evidence, sampled
browser checks and remaining gates are recorded in the
[execution spine](../../2026-11-05-priority-reset.md). The best-fit and remaining
agreed implementation gates above stay open. Production was read-only.

An initial no-incoming fresh-release slice now uses each cast category's
independent-core minimum, keeps insufficient-comparison members flagged,
and excludes the former slot for its selected cast candidates. The same
cast-core selection also runs when trusted named inputs are present; a
focused fixture verifies the unrelated cast release and bound plan replay,
and another verifies that unsupported existing cast members are released
while supplied trusted photos remain retained in the assessment.
FULL and LEAN fixtures now exercise contested trusted-source rival and hold
routing through real preparation, publication, check and recovery, with
fixture detection/embeddings. Sequential runs also cover the separately
generated recap index without weakening viewer integrity checks. This does
not by itself establish different-name cast binding or installed cross-profile
acceptance. Focused fixtures, settle-routing fixtures and bound replay pass. SIMPLE also binds
eligible cast workflow replacements to a main-Sandbox-local selection store, stages
them in the normal publication journal and reads them in the Overview, Review
and subsequent normal intake. Full-library snapshot universes can carry and
update their own bound local selections; other universe modes remain
proposal-only. Focused
transaction/recovery and regression fixtures pass. This does not establish
installed/browser acceptance or complete trusted-source contamination and
intake parity.
The dated clean run did not close the remaining named-intake or
disposable-archive work.

A Sandbox-only explicit `--cast-slot` choice now binds a selected trusted
name to a fixed Angel or Sister slot in selected intake and trusted rebase.
The name/history correction is journalled and unresolved old-member
dispositions or name collisions hold publication. Individually resolved mixed
old members now use normal routing, and the fixture covers transactional
cache recovery. Unresolved plausible cast conflicts require a fixed-slot or
explicit `NAME=NEW` choice. Affected suites passed 473 tests, including
FULL/LEAN fixtures with mocked detection and embeddings. The explicit flag
alone does not establish automatic selection, installed behavior or human
review.
Both selected intake and trusted rebase now measure independent old Gallery
and incoming source-original pixels before owner-dependent duplicate
classification. They select only a uniquely highest-scoring slot supported by
at least two distinct eligible supplied Gallery contents and independent old
references, then reclassify with the chosen owner and bind the evidence to
replay. Exact ties, missing rival cores, competing slot claims, protection and
collisions prevent automatic selection. A close rival is reported without
requiring the ordinary photo-routing margin for the name choice; this does not
grant the photos Gallery admission or waive their separate routing gates.
FULL/LEAN subsequently run their usual prepared-pixel assessment; the
preliminary name choice itself is not separately re-scored against prepared
old cores. Preliminary selected-intake inference is not checkpointed until
cast assessment and classification complete. Focused fixtures cover both
entry points and replay drift. FULL/LEAN selected intake and rebase now also
exercise automatic binding, real preparation, publication, check and recovery
with fixture detection and embeddings. Installed behavior, ambiguous
overlapping-old-core recovery and human review remain open. On the current
code before the joint-reassessment change, `bin\validate.cmd --scope library
--check` passed 94 suites and 2,226 tests with one skip, and `bin\check.cmd`
passed. After joint reassessment, `bin\check.cmd` and the library scope passed
94 suites and 2,228 tests with one skip. These checks predate the best-fit
clarification and do not establish installed or human acceptance.

IU20's eventual controlled universe test must cover both outcomes together:
different-name cast binding with mixed old members, plus a deliberately
misplaced trusted-folder photo and a closely resembling rival. Show each
photo's original and destination, own/rival evidence, holds, unchanged cast
slot, name/history changes and conservation through selected intake, audit,
release/reprocessing and rebase where supported. Verify no-contamination and
no-churn behavior, unresolved protections and human identity review. Record
unsupported or blocked paths rather than claiming parity.

The user also requests excluding generated `944x1104` images from backup,
archive, retirement and other preservation copies, including full backups;
GUI-required products may be generated for display. RA2j owns a cross-workflow
inventory and implementation/validation of that requested change, with S27
retaining full-recovery requirements. Full-library backups, including `--full`,
now omit only derivatives proven exactly reproducible without retained
preparation; preparation-dependent outputs remain copied. Normal publication's scoped backup
omits derivatives proven to regenerate exactly without retained-preparation
dependencies, saving a source-only support copy when needed; recovery restores
the derivative without overwriting an unrelated later source. Fixture tests
cover tampered recovery inputs, edited or unsupported derivatives and
failed-publication rollback. Cold-backup archives now also omit exactly
reproducible derivatives present in older snapshots, while preserving the
original snapshot manifest and reconstructing its exact files on recovery;
fixtures cover source drift, forged proof and v1 compatibility. Other scoped backups
and archives/copies have separate behavior; universal exclusion is not
implemented. Folder retirement retains its entire directory to preserve its
current exact rollback contract. Strict Production-to-Sandbox baseline copies now also omit
exactly verified reproducible managed derivatives, record each omission and
retain original, edited, unproven and preparation-dependent files; fixture
checks cover changed inputs, lost preparation context and retry. The legacy
category reset also regenerates exactly proven outputs in its Working stage
instead of copying them, and retains unproven files; fixture checks cover
source drift before publication. Installed
and GUI regeneration checks remain open.
Distinguish generated products from originals, unknown or edited
files and retained processing evidence; do not discard unverified unique
data. Test source/metadata conservation, manifest and exact recovery
contracts, regeneration failures and actual GUI rendering before changing
those contracts or claiming exclusion.

For throw-away Sandbox and universe scenarios, the user prefers no backup or
archive copies unless rollback or that behavior is itself under test. RA2j
owns identifying and implementing missing supported modes and IU20 owns
proving the test scenario. Existing explicit disposable LEAN rebase-flow
skips the baseline backup. SIMPLE LEAN/FAST now also has a preview-bound
reset-only mode that skips its transaction backup; selected named LEAN/FAST
intake now has the same explicit preview-bound transaction option. A new
empty, blank or named universe can also explicitly omit its extra
`Universe-Source` copy; sealed preparation and Working evidence still remain
for blank/named modes. Its check
does not claim moved Working photos were verified. Both transaction paths still
create normal preparation and duplicate-archive evidence. Fixture tests cover
publication, failure and refusal to roll back, not an installed run. This does
not establish that every intake or preservation command supports no-backup operation.
Choose a supported mode explicitly; never bypass a required transaction
backup, misrepresent rollback or delete existing evidence. Preserve the
source, scenario inputs, receipts and GUI dependencies needed for the test;
Production and reusable baselines remain separate.

The universe builder has a reset-only full-library snapshot mode for configured
Production or main Working. Its preview binds inventory, catalogue, configuration
and implementation, and apply checks that binding and source stability before
publication. It excludes backup/archive/report history and regenerates proven
derivatives in Working; viewers must be rebuilt. A Working-local cast selection
is validated and carried into the clone. Fixture tests cover both sources,
source drift, local selection, derivative regeneration and check failures;
installed usability and browser acceptance remain open.

- [ ] **P1 either** IU20 After the incremental workflow and its fixture
  gates are ready, establish and check a fresh **full-library Sandbox**
  snapshot from current Production, then test a few selected trusted folders.
  First confirm exact Production, Source, Working and recovery roots,
  active writers, scope/exclusions, disk capacity and the actual `Various`
  state; account for the user's cleared photos without assuming they were
  deleted or adding old test output as source. Identify any unique evidence
  and required preservation before the reset. The supported
  `bin\sandbox-baseline.cmd` preview shows the replacement and exclusions;
  its Production refresh replaces Source and discards old Working history,
  whereas frozen-Source replay is a different operation and does not
  refresh Production. Verify the selected layout and its receipt/check;
  do not assume the existing disposable universe is a full-library snapshot.
  Stage only the user's selected trusted folders in Sandbox, verify their
  hashes, and run incremental preview/apply/check, not an automatic full
  rebase. Include, as available, a new-photo case, an all-duplicate naming
  case and mixed/partial recovery or cast/name collision; document unavailable
  scenarios instead of fabricating them. Compare proposed and installed
  outcomes, original/version conservation, unrelated identity stability,
  reports and recovery; the user reviews identity and crop quality. Baseline
  and measurement prerequisites, profile, exact roots and any reset side
  effects must be reviewed before running. Production stays read-only.

- [ ] **P3 either** IU21 Later assess non-destructive raw-image duplicate
  triage before ungrouped arrivals. Inventory exact-byte candidates and
  distinguish ID collisions, different-byte versions and near-duplicates;
  compare existing `duplicates.cmd` and `various-cleanup.cmd` scopes and the
  narrower [U4 near-duplicate report](2026-10-22-library-upkeep.md) before
  proposing tooling. Provide a reviewable conservation/recovery plan; do not
  delete, prune active sources or perform Production cleanup under this
  planning task. User decides later what to process and how.

## Open decisions for the user

- The default expansion band (yellow) and hop depth, after seeing the IU2
  universe size.
- Which photos form the IU4 hand-picked core.
- Which experiment's configuration, if any, carries into the next full
  rebase.

### Nov 27 trusted orange-core experiment

The user authorized a fresh Most Wanted preview with asserted non-cast
named-source photos considered down to the configured orange band floor.
The floor is 0.15 in the current draft policy, rather than the earlier
0.20 Prospect/Potential core-floor proposal. Qualifying requires
candidate-independent home evidence, single-face reference quality, distinct
content, no conflicting protection or rejection, and the required lead over
actual rivals and conservative unavailable-rival bounds. Red photos do not
qualify through this exception. Unasserted arrivals still use their separate
entry and Review gates; cast rules are unchanged. The bounded iterative
assessment rechecks retained voters after exclusions rather than allowing
unchecked chains. This is Sandbox experimental behavior, not an accepted
Production rule or evidence that a score proves identity.

The current trusted assessment and joint diagnostic do not by themselves
establish that every red photo will be published through ordinary regrouping;
record observed destinations and any publication block from the new receipt.
IU19/IU20 retain incremental parity, actual install, image-processing GUI,
human identity review and the later populated-library scenarios.

Preview `most-wanted-alone-20261127-24` used the same 275-source universe,
LEAN disposable profile and verified run-03 preparation manifest
`48488b98e8045653735fb354483e7f8acd4492ad4b775077adcf83bbe256e6dd`.
The source inventory check passed, but the preview stopped before a receipt
or placements with `stabilized joint groups changed qualification against
final references`. No apply was attempted. The initial focused and shared
test pass after the orange-only correction covered 443 tests; it did not
reproduce this real-universe diagnostic inconsistency.

Preview 25 reproduced the failure: a proposed singleton qualified while
another proposed group existed as a rival, but needed named Review after
that rival was withdrawn. The final recheck was correct. The diagnostic now
withdraws newly failing groups and rechecks surviving groups until stable,
without promoting initially held groups or partially salvaging a group.
A real-vector regression reproduces the failure; 222 reconciliation/recap
tests and four focused rebase/intake integration tests passed afterward.

Preview `most-wanted-alone-20261127-26` completed with the same preparation
manifest. Its receipt SHA-256 is
`46470212d274c5deca7e41aa888a3e7a28303e94905dfe10a8d9859db46f3c64`
and implementation SHA-256 is
`498d3f47242bb3491562d6a39ac2d61be9720accf10bf5e06d77e22330be2598`.
All 275 distinct primary source rows were hash-bound and classified, with
13 asserted named folders. The receipt remains publication-blocked; no
photos were moved. All 275 source roles are still `trusted-source-retained`,
so this is not evidence that red photos actually flow through release.
The preview reused prior image preparation rather than rerunning processing.

The initial assessment improved from 71 supported, 10 rival and 194 held in
preview 23 to 78 supported, 12 rival and 185 held in preview 26; six of
the rows carry trusted-orange evidence, but only five of those are
supported; the sixth is held after reassessment. However, the comparable
stabilized disposition diagnostic worsened from 58 supported, 48 grouped,
20 matched, 52 Review and 97 held to 53 supported, 53 grouped, 22 matched,
54 Review and 93 held. Angelica's supported count fell 11 to 10 and Petra's
fell 8 to 4. Preview 23 additionally had a seed-inclusive diagnostic;
preview 26 has no qualifying named seed and no seed-inclusive disposition
table. These are conditional classifications, not installed destinations.
The counts do not isolate the orange change from the stabilization fix or
prove which rival caused each withdrawal. Investigate individual score and
group evidence before drawing that conclusion or changing another gate.
Three of Petra's previously supported photos are now conditionally matched
back to Petra rather than supported as voters; one is held. Thus the loss
of four supported votes does not mean four proposed departures. Of the six
rows carrying orange evidence, one is supported in the final diagnostic,
one matches its asserted identity, one is grouped and three are held.
For example, Petra's `photo:image_7513773530805044436` initially qualified
under the orange exception at 0.2920 with a 0.1099 lead, but its vote was
withdrawn in the first joint pass; the final nonvoting match back to Petra
scored 0.4520 with a 0.1689 lead. Petra's
`photo:shot_20261019152320` was initially held even though a later
reassessment supported Petra at 0.3271 and a 0.1418 lead: restoring a
withdrawn vote requires another joint assessment. These examples show
why a later Gallery match does not automatically restore a vote, but the
receipt does not establish that either photo is the same person or prove
the precise initial reason for every withdrawal.

The user requested a pause for discussion on a major unexpected result;
after the trace, they authorized the alignment changes and further previews.
Apply remains separately gated. The remaining partial-group change,
red-release behavior, installed verification, image-processing GUI, human
identity review, incremental parity and populated-library scenarios remain
open. Preserve preview 23, preview 26 and run-03 preparation.

The latest request is covered by IU19 for trusted-source voting and diagnostic
rechecks, IU12 for source-conserving release and intake parity, IU16 for
scenario acceptance, and E4 in the art-tools structure plan for complexity
and bounded legacy cleanup. A diagnostic restoration alone does not close
any installed-routing or daily-intake acceptance gate.

Preview `most-wanted-alone-20261127-27` rechecked eligible home-matching
nonvoters by rebuilding the provisional groups and requiring every trusted
voter to pass the independent joint assessment again. The same 275-source
inventory and run-03 preparation were used. Its receipt SHA-256 is
`191aa3b90486ca21ff8987a825a4f5b96ec941b365e2e0d849500a7cc62ef727`;
the receipt binds `named_intake.py` SHA-256
`2e510c6f3e8e216bc6bc199f6909db7e96e043c57acc2b2af652cea19ab6a3a3`.
The top-level implementation hash names the rebase composer, not that
shared module. Relative to preview 26, ten diagnostic votes were restored:
supported 53 to 63, grouped 53 to 52, matched 22 to 19, Review 54 to 51
and hold 93 to 90. Angelica's supported count rose 10 to 11 and Petra's
4 to 8. The original withdrawal passes remained 78 to 61 to 53; the
restorations followed those passes. No photos moved and publication remains
blocked. A browser check opened the actual recap and loaded representative
Angelica original and prepared thumbnails. Neither this diagnostic nor its
image scores prove identity, installed routing, a fresh preparation pass or
subsequent-intake parity.

The receipts also expose an unexpected performance regression: the recorded
bounded-admission phase took 39.21 seconds in preview 26 and 966.41 seconds
in preview 27, approximately 24.7 times longer. Both used the same saved
preparation, but the phase includes diagnostic work and the receipts do not
isolate individual rechecks or control all machine load. Preview 28 was
started to evaluate an additional singleton retry; after observing this
regression, it was stopped while still CPU-active, without a receipt or
published photo moves. Its unverified singleton retry was removed, leaving
the shared module matching preview 27's binding. Further work resumed after
the user's follow-up to keep working. Any replacement must preserve
independent rival and whole-voter checks and measure the same scenario
rather than bypassing those safeguards.
After restoring that module, 520 reconciliation, recap, rebase and intake
tests passed, and the repository quality check passed. Those fixture results
do not establish installed or human acceptance.

Preview `most-wanted-alone-20261127-29` added a conservative early check for
an already-retained named rival that makes the required home margin
impossible. The full independent joint recheck still applies to every
remaining restoration trial. On the same reused preparation, the recorded
admission phase fell from 966.41 to 601.96 seconds, with 71 full restoration
trials and 60 early rejections across successive passes. All 275 individual
diagnostic decisions and their complete evidence were equal to preview 27
when JSON object-key order was ignored; the ten restored photo IDs and final
reference version were also identical. The phase remains much slower than
preview 26's 39.21 seconds. The preview 29 receipt SHA-256 is
`f9c95f1db2f7407f0ca4f323b716cbfa7539798dd1c18bea372fc421ef143493`.
No photos moved and publication remains blocked.

The next bounded routing change records eligibility for named nonvoting Review
only when an unprotected, quality-eligible non-cast asserted photo has an
independent home score at least orange, all measured rivals and conservative
unavailable-rival bounds remain below yellow, and the home identity is not
rejected. Missing evidence and stale rejection data do not qualify. This
changes the proposed destination only when the existing publication gates
permit it; it does not release red photos or unblock preview 29's rebase.
Focused assessment and movement fixtures passed; real preview, installed
transaction, later-intake continuity and human identity review remain open.
An isolated cross-path fixture now also verifies the same named Review
destination, identity association and nonvoting membership through selected
intake and SIMPLE rebase publication, followed by recovery of the original
source in each path. This is not a real-library install or later-intake
continuity test.

Preview `most-wanted-alone-20261127-30`, again using the verified run-03
preparation, records 49 initial assessments eligible for named Review. It
remains publication-blocked: all 275 destinations are provisional and no
source, catalogue or membership changed. Compared with preview 29, none of
the 275 stabilized diagnostic statuses, destinations, Review destinations
or voter flags changed. Counts remain 63 supported, 52 grouped, 19 matched,
51 review and 90 held; Angelica has 11 supported and Petra Cole has 8.
The same ten votes were restored in 71 full trials with 60 early rejections;
the recorded admission phase was 567.29 seconds. Fresh release selected zero.
Its receipt SHA-256 is
`a0ba11c1f0029d6f116fda4479185712ce6bfbd41b3e504103766d1cd91dfd5b`;
its `named_intake.py` binding is
`46d4ebaffbfcf159725510e690cbc02bb35c21692519a747996cd38dd775ed80`.
These 49 flags do not mean 49 photos were installed in Review: their earlier
assessment evidence is not a substitute for requalification against a
publishable final core.
The actual preview recap opened read-only in a browser; source and selected
prepared thumbnails loaded for the Olivia and Petra seed-conflict examples.
The browser reported an initial `net::ERR_UNEXPECTED` resource error whose
target was not established. This limited check is not installed-Gallery or
human-identity acceptance.
The separate `most-wanted-alone-20261127-30-review-evidence.html` recap
exposes the 49 pre-regrouping Review flags, their saved home and rival scores,
and any unavailable-rival bounds alongside, but separately from, the later
diagnostic dispositions. It was generated and checked from the unchanged
receipt; a browser check confirmed the count, labels and representative
loaded source/prepared thumbnails. The 51 recap tests passed. This is
report-only evidence and does not change or approve any placement.

The blocked-core trace requires human review rather than forced seeding.
Katia Duvanti has no qualifying diagnostic seed and one of its two sources
previously failed single-face quality. Olivia Vale's conditional seed fails
because one member matches the proposed Petra Moss core at 0.466; Petra
Moss's seed also fails because one member favors Olivia Vale at 0.369 and is
routed to Review. These are candidate-independent scores against conditional
proposed cores, not proof that the named folders contain the same person.
The assessment must not silently promote either conflicting seed or bypass
the other blocked-core safeguards.
The separate `most-wanted-alone-20261127-30-review-and-rivals.html` recap
shows each failed seed's saved best conditional comparison, lead, and
unavailable-rival upper bounds beside the affected source and prepared photo.
It was regenerated and checked against the unchanged receipt; browser checks
confirmed both example scores and both source/prepared thumbnail pairs.

In preview 30's fresh-source release selection, 54 entries were scored red
but marked `trustedSourceRetained`, and none was selected for release. Those
are earlier independent comparisons against that selection's references,
not the final restored diagnostic core or proof of misidentification. The
separate `most-wanted-alone-20261127-30-full-trace.html` recap exposes this
selection and the successive pre-regrouping trusted assessments per photo;
superseded scores are labeled as such. It was generated and checked against
the unchanged receipt. A browser check verified the red-retention explanation
and prior score history for representative Amara and Olivia photos, with
source and prepared thumbnails loaded. This report does not implement release.

In preview 27, 89 saved trusted-source assessments had an available
candidate-independent own score below 0.15: 85 were held and four had rival
proposals. Those scores were taken at the assessment's own reference version,
not recomputed against the final restored diagnostic core. The fresh-release
stage selected zero because the trusted assessment remained blocked, so these
counts do not establish actual red releases or prove the photos are different
people. Source-conserving red routing and a supported core for every asserted
folder remain implementation and transaction gates, not just report changes.

An isolated later-intake reconstruction probe confirms a separate continuity
gap. Three distinct, current catalogue members were marked supported and
`coreUse=true`, with no manual anchors; two vectors matched each other and
the third scored 0.20 against them. Rebuilding with the explicit trusted
source bindings included all three, while ordinary `frozen_identity_cores`
reconstruction included only the matching pair. This demonstrates that the
stored membership flag alone does not preserve an orange voter; it does not
prove that a real published trusted-orange admission survived or failed a
subsequent intake. Persisted automatic voting evidence must remain separate
from manual protection and be revalidated against current source/measurement
bindings, exclusions and independent rivals before this gap can be closed.
Ordinary reconstruction now reports previously supported `coreUse` members
omitted from its voting core, including a folder with no usable references.
Saved SIMPLE recaps surface those diagnostics without claiming a membership
change. Focused fixtures cover the omitted orange voter and report escaping;
this is visibility only, not the continuity fix.
An additional isolated selected-intake transaction confirms the full
failure path: a trusted-orange source is published with `coreUse=true`,
then a subsequent selected-intake preview reports that voter omitted from
the rebuilt core. The fixture uses the configured 0.20 core floor and
recovers the original; no real library was installed or changed.
An independent SIMPLE-rebase publication fixture reproduces the same later
selected-intake omission and recovers its original as well. The complete
fresh-rebase integration suite passed 82 tests with both fixtures.
The affected reconciliation, recap, selected-intake, fresh-rebase and
normal-rebase suites passed 530 tests before the additional rebase fixture;
`bin\check.cmd` also passed.

Subsequent implementation persists automatic trusted-vote evidence separately
from manual anchors and requalifies eligible voters during later reconstruction
against current independent home and established rival references. Isolated
selected-intake and SIMPLE-rebase publication fixtures now retain the tested
orange voter in subsequent selected-intake previews; the selected-intake fixture
also checks an ordinary unassigned intake. That last check exposed and corrected
an unassigned arrival being treated as an established rival. This evidence
does not validate the full Most Wanted run, migrate older unbound records, or
implement the source-conserving red release. Missing evidence remains fail
closed, and the contested identities and publication guard remain unresolved.
The shared reconciliation, publication, import, rebase, recap, metadata,
maintenance and manifest regression run passed 628 tests. Later focused
fixtures verify that prebinding receives current workflow/measurement context,
changed staged native bytes are refused, and a preview receipt rejects changes
to the continuity implementation or catalogue schema. These are isolated
checks, not a completed FULL/LEAN prepared-native or installed-library run.
Both selected-intake and SIMPLE previews now identify held non-cast sources
that are independently red against available current references, with
source/measurement hashes and a reference version. The SIMPLE recap labels
these as diagnostic candidates, not releases; blocked assessments do not
produce a complete candidate list. A focused isolated fixture identifies
the same red source through both paths and preserves one proposed move per
source. This is not yet red routing, grouping, or an installed result.
The 631-test shared regression run had one Windows access-denied failure in
the native cast recovery fixture, followed by a missing-file error in that
fixture; rerunning that fixture alone passed. The broad run is therefore not
claimed as passing.

An isolated prepared-native transaction fixture now verifies different source
and prepared hashes, publication of the measured native, later requalification
of the orange voter, and rollback to the original source. This does not execute
the real FULL/LEAN image-preparation workflow.

Both intake paths now also save a separate, non-executable grouping simulation
for independently red candidates. It uses bound source and measurement hashes,
excludes shared-content aliases and the former home, and does not change the
actual proposed moves. A two-red isolated fixture groups the candidates in
both paths; 363 reconciliation, integration and recap tests passed. Real red
release, final settle and publication remain unimplemented. A further 248
rebase, normal-import, maintenance and metadata tests passed.

An isolated selected-intake transaction fixture manually converts the two-red
simulation into moves and checks that staging binds the named owner, original
source hash and measured native hash, including when prepared bytes differ
from the original. Changed prepared bytes or bindings are rejected, and a
source or staged native changed after staging is refused before publication.
Normal intake, selected named recovery and SIMPLE rebase now pass their staged
native hashes into this publication check. A second isolated
fixture manually converts the SIMPLE rebase simulation into moves; both
fixtures publish and roll back to the original sources. This optional staging
check does not itself require red evidence on every move or verify a reference
version against the final settled core. No production planner creates these
moves: final independent reassessment, one-disposition integration in both
intake paths, and integrated transaction/recovery proof are still required.
The selected/rebase integration, normal-import, normal-rebase and maintenance
suites passed 316 tests after the publication binding was added. The two
transaction fixtures also passed after the missing-staged-file check was added.

For previously bound voters, reconstruction now records the first observed
eligibility, hash, score-floor or rival safeguard that prevented
requalification, including trial scores where available. Missing or
ineligible reference cores are also identified. These are diagnostics of the
existing gates, not changes to voter eligibility or proof of identity. The
reconciliation, fresh-rebase integration and recap suites passed 326 tests.

**Safety finding:** in a separate synthetic test with
two home-like vectors and two mutually similar vectors nearly orthogonal to
the home group, all four sources were classified supported; the latter pair
scored about 0.436 and 0.458 against their leave-one-out trusted cores. Their
votes moved the shared centroid toward their own subgroup, masking their
difference from the original pair. This demonstrates a possible
self-reinforcing mixed core, not that any real photos are different people.
Do not treat this fixture as visual identity evidence or publish affected
identity decisions without reviewing the real images and resolving competing
subgroups. The user subsequently authorized measured gate adjustments; that
does not make the mixed-core ambiguity safe for automatic red release.

Preview `most-wanted-alone-20261127-31` reused the same run-03 preparation
and completed with 275 source rows and destinations, but remains blocked.
The initial trusted assessment has 78 supported, 185 held and 12 rival
proposals. Angelica has 14 supported of 55; Petra Cole has 13 of 48.
Katia, Olivia and Petra Moss have no supported seed, so the shared assessment
cannot settle final references or evaluate red release. Among the held,
55 had an orange home score at that assessment step, of which 37 had every
saved rival score or conservative bound below yellow. These are not final
dispositions or identity proof. The receipt SHA-256 is
`c341217e3f1b43333f1cff12acf917eff214c0db0d40a048ad96d22cb7e74ea7`.

The next bounded experiment retains an independently supported trusted
orange voter when each rival or upper bound is below yellow or already trails
by the existing required margin; it uses the same rule for bound trusted
voters in later reconstruction. Generic arrivals, red release, quality,
protection, hash and final-publication safeguards are not loosened by this
change. A failing-before fixture covers the weak-rival case in both paths;
327 reconciliation, fresh-rebase integration and recap tests passed. This is
not yet a measured real-preview improvement or authorization to install.

Preview `most-wanted-alone-20261127-32`, with the same preparation, reports
153 initially supported, 107 held and 15 rival proposals. Angelica's initial
supported count rose from 14 to 37; Petra Cole's rose from 13 to 24.
Two sources previously supported became held, and the final diagnostic
regrouping retained 95 supported, 37 grouped, 27 matched, 47 in Review and
69 held. Those are provisional diagnostic counts, not installed results.
The first joint pass introduced 29 qualified proposed groups and withdrew 40
votes; further passes withdrew 23 more, then five votes were restored.
The single remaining initially seedless named group, Katia, still blocks
publication and final red assessment. No originals or membership changed.
The receipt SHA-256 is
`ff4ec4a43bc36c2a2094d9c2eeb4ae0390fa3b2c05ab5210c93f4ec1e76b0d47`.
In preview 31, 39 held photos, including 12 Angelica and eight Petra Cole,
had a saved earlier home score at least orange but a later score below orange
after reference withdrawal. A red result against the reduced core alone
therefore cannot prove an independently red source.

The blocked diagnostic's restoration prefilter still required the old home
lead even for trusted orange sources with sub-yellow rivals. It now uses the
same preliminary orange rival rule as initial assessment; a passing prefilter
still requires the full joint trial. A failing-before regression covers the
misalignment and a stronger rival, and 327 affected tests passed. The impact
of this second adjustment on the real diagnostic remains to be measured.

Preview `most-wanted-alone-20261127-33` measured that adjustment with the
same preparation. Initial assessment remained at 153 supported. The stable
diagnostic restored seven votes rather than five: 97 supported, 37 grouped,
27 matched, 48 Review and 66 held, with Angelica at 24 supported and Petra
Cole at 13. It remains publication-blocked; no originals or membership
changed. Its receipt SHA-256 is
`607f6219047382fa87754722d88d38a250e92a6465f68e74b6b6f2155f602bb3`.
These diagnostic dispositions are not installed placements.

In preview 32's first joint regrouping, 26 of 29 qualified provisional
groups had only one reference voter. Such a provisional identity can become
a rival for the trusted group from which its single voter came: one Angelica
photo scored 0.287 against home and 0.390 against a provisional singleton
drawn from the same Angelica input. The supplied originals show different
clothing, expression and lighting, but do not prove either identity. This
feedback loop and whether single-voter proposals should be able to displace
trusted voters require further safety analysis; they are not established
identities. Katia's two inputs lack a supported seed: one initially lacked
eligible single-face quality and the other lacked an independent home
reference. This is a local evidence limitation, not permission to discard
either source or bypass rival and publication checks.

The next diagnostic-only safeguard treats an orange-or-better asserted source
contested by an independent one-voter joint proposal from the same asserted
folder as uncertain, not an automatic rival match. It remains nonvoting in
named Review only if other rival evidence is complete and below yellow;
otherwise the later disposition simulation uses generic Review, while initial
assessment keeps its ordinary rival path. Established or multi-voter rivals
and red home scores retain their existing paths. Protected, rejected, ineligible and
aliased sources are not exempted. This does not prevent the singleton itself
from forming a provisional group or implement real release. The focused
provenance and boundary cases and 330 reconciliation, fresh-rebase
integration and recap tests passed.

Preview `most-wanted-alone-20261127-34` reused the same sealed preparation.
Three first-joint-assessment results changed from rival proposals to named
Review holds, including one Angelica and one Petra Cole photo; other
assessment-history steps also show the safeguard. However, the same 40 votes
were withdrawn in that first pass, the subsequent pass counts were unchanged,
and final diagnostic dispositions were identical to preview 33: 97 supported,
37 grouped, 27 matched, 48 Review and 66 held. Angelica retained 24 voters and
Petra Cole 13. The change therefore did not resolve core shrinkage.

One Petra Cole source was initially held with a 0.331 home score and a 0.293
provisional rival, then independently supported at 0.440 after withdrawal
changed the home core; restoration still required a fresh joint assessment.
An Angelica source scored 0.449 at home against a 0.368 same-source singleton
but remained held under the rival margin. These are step-specific scores, not
identity proof. The first joint pass withdrew 40 voters, 30 with a provisional
one-voter group as their highest saved rival; four had no saved scores and
the other six had a named or multi-voter highest rival. A high singleton
similarity can instead expose a separate coherent subgroup, so source-folder
provenance alone is not proof of a safe merge.

Of the 40 first-pass withdrawals, 12 moved from initially orange to red and
two from initially yellow to red; four lacked a saved later home score.
Three Petra Cole inputs illustrate the instability: their initial home
scores of 0.320, 0.160 and 0.235 became approximately 0.000, -0.097 and
-0.099, while their scores against a same-folder provisional singleton were
0.659, 0.874 and 0.644. The initial pooled diagnostic also placed these
three in a seven-photo Petra-only seed candidate. This is evidence of a
coherent subgroup, not proof it depicts the named person. A red score against
the shrunken mean is not by itself a safe red-release decision.
Read-only inspection of the three source-bound control thumbnails
`shot_20261022153149`, `shot_20261022153218` and `shot_20261022153308`
shows a matching burgundy floral outfit and outdoor setting; the latter two
are visually very similar. Three retained Petra reference thumbnails
(`shot_20261010125509`, `shot_20261019151731` and `shot_20261019152415`)
show different outfits or settings. These observations support investigating
the first set as a coherent scene, but do not determine whether both sets
depict the same person or authorize a merge.
The user was unavailable for the immediate subgroup decision. For this
experiment, retain such ambiguous sources without automatic release and
treat named nonvoting Review as the conservative intended disposition until
independent rival and final-core evidence is available. The current blocked
preview does not install that disposition; implementing subgroup-aware
qualification and maintaining consistency between groups, voting references
and final dispositions remains open.

Preview `most-wanted-alone-20261127-35` tested a distinct margin exception:
retain a reference-quality trusted yellow-or-higher voter when home leads its
only close rival and that rival is an independent same-folder singleton.
Other rivals, bounds and protections kept their existing safeguards. A
failing-before fixture covered the 0.449 versus 0.368 example and 331 tests
passed under the experimental code. In the actual preview it qualified one
first-pass Angelica voter, but changed 35 final diagnostic decisions: total
supported remained 97, Angelica fell from 24 to 22, Petra Cole rose from 13
to 14, grouped rose from 37 to 45, matched fell from 27 to 21, Review rose
from 48 to 54 and held fell from 66 to 58. The first joint pass withdrew 42
instead of 40 voters. These are non-publishing diagnostic outcomes, not human
identity decisions. This unexpected regression does not meet the intended
continuity goal, so the exception was removed. A characterization test keeps
the current margin behavior visible while the joint group-authority problem
is reconsidered.
In the first joint reassessment, the exception retained one Angelica voter
and shifted the rebuilt home reference: three other previously held Angelica
photos became supported, but six previously supported Angelica photos became
held. This explains the net two additional first-pass withdrawals; it does not
isolate a single unsafe photo or prove that either grouping is correct.

Preview 35 retained 275 source rows and 275 proposed destinations, remained
publication-blocked, reused the same preparation and changed no original,
membership, catalogue or cache. Its receipt SHA-256 is
`155e6eaecbe041347d2ccf054fec3c5c1899405881e7cd310b74d8c359ad29cc`.

The diagnostic restoration prefilter also required the normal matcher's best
match to be the trusted home, even when the candidate's independent home score
was orange and a stronger rival remained below yellow. It now tests the frozen
home score directly and retains the named-rival gate and full joint trial.
Protected or staged candidates, red homes, rivals failing the named-rival gate
and trials that invalidate existing voters remain excluded. A regression failed before this
change; 332 reconciliation, fresh-rebase integration and recap tests passed
afterward. This is diagnostic behavior, not an installed placement or evidence
that a real photo belongs to an identity; its effect on the 275-photo universe
was measured in preview 36.

Preview `most-wanted-alone-20261127-36` reused the same 275 prepared inputs,
policy and configuration as preview 34. Initial support remained 153 and all
275 source rows and proposed destinations were conserved; publication and final
red assessment remained blocked. Final diagnostic voters fell from 97 to 95:
Angelica 24 to 23 and Fia 10 to 9, with Petra Cole unchanged at 13. Grouped
remained 37, matched 27, Review 48 to 47 and hold 66 to 69. The number of
qualified groups remained 22. These are provisional diagnostic results.

The two lost votes were previously restored despite a `preserveStaged`
decision, and the new safeguard prevents that. Their home scores were 0.2892
and 0.2942. However, the disposition path explicitly sets
`referenceQualityEligible` to false before calling generic matching, which
classifies those candidates as match-only; the generic match-only staging
reason therefore does not establish their original face quality. The frozen
home prefilter change and staging safeguard were measured together, so this
comparison cannot isolate the effect of the home-score change alone. Resolve
the distinction between genuine quality holds and diagnostic nonvoting flags
before changing either gate or accepting these two voters. No source,
membership, catalogue or cache was changed. The receipt SHA-256 is
`eb4a9f2f85ab4064b77debba2357766815e0c3fd0a47de4fab77fa507df702fb`.

The user was unavailable for an immediate decision, so the diagnostic now
preserves each candidate's real reference-quality flag while still disabling
reference growth for its fixed-reference normal match. Genuine match-only and
other staged outcomes remain held; the full joint trial is still required
before restoring a voter. A real-matcher fixture distinguishes a nonvoting
reference-quality source from a genuinely match-only source, and 333 affected
tests passed.

Preview `most-wanted-alone-20261127-37`, with the same preparation, policy and
configuration, again retained 95 diagnostic voters and 22 qualified groups.
Angelica remained at 23 and Fia at 9; the 275 sources and destinations were
conserved and publication remained blocked. The two contested photos are no
longer labeled match-only: generic matching instead proposes a one-photo
Potential and leaves `bestScore` empty because no existing rival reaches
yellow. The restoration prefilter treats that empty field as a reason not to
trial either trusted home, even though its frozen home reference is available.
This generic single-photo formation gate is distinct from a genuinely staged
or quality-held source; resolving it still requires the complete joint trial.
No source, membership, catalogue or cache was changed. The receipt SHA-256 is
`ee10c12427d1f4485e26e7fc7eb73d918d624ef07cf79dda858b24028e29fee0`.
The restoration diagnostic now allows a provisional single-photo outcome
without a `bestScore` to be trialed against its independent frozen home score;
missing decisions and `preserveStaged` remain excluded. The same rival,
quality, protection and complete joint-voter checks apply. The focused
regression failed before this change and 333 affected tests passed afterward.

Preview `most-wanted-alone-20261127-38` measured the additional change with
the same preparation, policy and configuration. It retained 100 diagnostic
voters versus 95 in preview 37 and 97 in preview 34. Compared with 34,
Angelica remained at 24, Fia rose from 10 to 11, Zara rose from 16 to 18 and
Petra Cole remained at 13. No preview-34 final voter was lost; three were
added, and 17 diagnostic dispositions or targets changed. It restored 10
voters after 202 joint trials versus
seven after 56 in preview 34. The final diagnostic had 22 qualified groups,
37 grouped photos, 25 matched, 49 Review and 64 held. The goal of roughly
five to ten additional identities remains unmet, and these classifications
are not identity proof. The 275 sources and destinations were conserved;
publication and final red assessment remained blocked. The admission phase
reported 1,848.6 seconds versus 545.4 seconds in preview 34; the expanded
trial count is an observed difference, not a separately isolated timing
experiment. Reused preparation is not a fresh image-processing pass. No
source, membership, catalogue or cache was changed. The receipt SHA-256 is
`233fc3b364d4837665bc894a68dfe65068586e54fa8c7b793d50515fffe6acc9`.
Fifteen of the 22 final qualified groups are single-photo groups. Three of
those singleton sources were initially supported (two Angelica and one Petra
Cole), while 12 were initially held; 11 of those 12 held sources initially
scored below orange against their then-current home. Initial home scores are
not final independent red-release evidence. The first joint pass withdrew 40
of 153 supported sources; subsequent passes withdrew 10, 11 and two before
restoration. This supports investigating provisional group authority and
home-core shrinkage, not a blanket suppression of singleton rivals.
The 100 final supported photo IDs in this preview exactly match the 100 saved
trusted reference IDs; the reported count is not inflated by an extra
nonvoting Gallery decision. `supported` also participates in Gallery
retention, however, so it must not be changed to a quality hold merely to
exclude a photo from voting. Preserve the separate `referenceEligible` and
actual frozen-reference evidence when addressing that distinction.
Joint-pass diagnostics now optionally record each main assessment iteration's
status, complete available scores and unavailable-rival bounds before further
voters are withdrawn. Restoration trials do not collect this trace. A fixture
confirms score changes across a withdrawal without changing decisions; 334
affected tests passed.

Preview `most-wanted-alone-20261127-39` verified trace-only parity with
preview 38: the same 100 voter IDs, 22 qualified groups, 202 restoration
trials and 275 dispositions and targets. It remained publication-blocked and
reused the same preparation, without changing source, membership, catalogue
or cache. Its receipt SHA-256 is
`ff2648d163e86c2fbb3a60b71c8cd6069cd29696f856bad9ad5df2d768e93ae0`.

The first joint assessment withdrew 30 voters immediately: 19 had yellow and
11 orange independent home scores. Of their strongest available rivals, 28
were one-photo provisional groups, including 13 from the same asserted
folder; two were two-photo groups. Subsequent withdrawals changed the home
references. Two initially supported Angelica photos fell from 0.2084 to
0.1305 and 0.1746 to 0.1459 respectively; an initially supported Petra photo
fell from 0.1713 to 0.0973. Each crossed below orange after earlier
withdrawals while its strongest available rival score remained unchanged and
below yellow. This demonstrates score drift, not that any photo is correctly
assigned or independently eligible for red release.

Nine immediate withdrawals had a yellow home score while every available
rival and unavailable-rival bound was below yellow. A bounded candidate
adjustment applies the existing sub-yellow rival treatment to reference-quality
yellow trusted sources as well as orange sources, including later requalification
of properly bound trusted voters. It retains existing margin requirements
against yellow-or-better rivals and preserves quality, protection, rejection,
independent-reference and conservative unavailable-rival checks. Focused
fixtures and 334 affected tests passed.

Preview `most-wanted-alone-20261127-40` showed that this candidate adjustment
is not safe to keep. Final diagnostic voters increased from 100 to 134 and
first-pass withdrawals fell from 40 to 19, but Petra Cole's 13 previous
voters were all lost and replaced by seven different voters. Angelica changed
from 24 to 29 voters, losing three and gaining eight; Zara changed from 18 to
25, losing five and gaining 12. Qualified groups increased from 22 to 28,
including 15 versus 20 singletons. Diagnostic grouped, matched, Review and hold
counts changed from 37/25/49/64 to 50/17/46/28. Higher totals therefore do
not demonstrate improved continuity or correct identities. The candidate
exception was removed; the three affected implementation files again match
their preview-39 SHA-256 bindings exactly. Stop this tuning for discussion
before another gate adjustment; the previous preview-35 exception against a
yellow rival also remains off.

Of Petra's 13 previous voters, three were withdrawn in preview 40's first
joint pass after their home scores fell just below orange (0.142-0.148);
the remaining ten were withdrawn in its second pass. At that later point,
six had sub-orange home scores and four still had yellow home scores but
failed the existing rival margin. Final diagnostics proposed ten of the 13
for provisional groups, one as a match and two as holds. These are blocked
proposals, not installed moves or proof that either subgroup is Petra.

Read-only inspection covered all 13 preview-39 and all seven preview-40 Petra
voter sources. The former includes multiple near-repeated fountain-scene
frames and two white-dress frames; the latter includes five burgundy-dress
staircase frames and two green-dress frames. The difference is not simply a
change in voter count: each outcome favors a small set of repeated looks.
The current frozen-reference rebuild uses an equal mean of the remaining
measurement vectors; it rejects identical measurement hashes but does not
deduplicate visually similar frames. Repeated scenes could therefore
overweight a subgroup in the centroid, but this visual observation does not
prove that the looks depict the same or different identity or establish how
much these particular frames contributed to the switch. Before joint
regrouping, Petra's supported set changed only from 24 to 26: the two added
sources were `photo:shot_20261019152359` and
`photo:shot_20261022153308`, each assessed orange at that stage. The first
joint pass then withdrew ten of 24 in preview 39 versus eight of 26 in
preview 40; the second pass withdrew none of the remaining 14 versus 11 of
18. For example, the burgundy-frame source `photo:shot_20261022153308`
scored 0.171 against its independent home in the initial trusted assessment
and 0.702 against the changed independent final reference. In contrast,
the fountain-frame source `photo:shot_20261019152425` scored 0.694 in
preview 39's first joint pass but 0.095 when withdrawn in preview 40's
second joint pass. These are different reference populations and stages,
not fixed pairwise likeness scores. This supports investigating subgroup
representation and voting stability before choosing another threshold, not
accepting either core as ground truth.

Preview 40 conserved all 275 source rows and proposed destinations, reused
the same preparation, remained publication-blocked and changed no source,
membership, catalogue or cache. It was not a fresh image-processing pass.
Its receipt SHA-256 is
`a7be056dcb4b55736cbdad4e58734075eb74806fb30462b5f57b8d797da72bc7`.
In the browser, the preview-40 recap's conditional Petra Gallery group opened
and all seven displayed source and seven selected-preparation images loaded;
one Reason and scores link reached its diagnostic row. The browser reported
one `net::ERR_UNEXPECTED` resource error on initial load; its cause was not
established. This limited check is not installed Gallery, Overview, Review,
fresh-processing or human identity acceptance.

The preview retained 275 source rows and 275 proposed destinations, remained
publication-blocked, and changed no original, membership, catalogue or cache.
It did not perform fresh image preparation. Its receipt SHA-256 is
`0117d0cc924761c1b9e8dc0a1363260e3fbea3f1c67cac4ce1f6311c0ee06cf8`.
IU9/IU19 retain the needed joint voter/group-authority investigation; IU12
retains actual intake/rebase routing parity and IU20 the installed and human
acceptance scenarios.

<!-- markdownlint-disable MD013 -->

## Primary user source

### Angelica universe sandbox - verbatim feedback

Source: `feedback/angelica_sandbox_testing.md` (filed to the local feedback archive on Nov 23 after coverage verification).

````text
It's sort of a mess right now and with the rules the way they are right now - moving things into another model, prospect or potential's gallery won't hold them there and I do want to see them.  I almost feel like that I need a separate Sandbox where I'd just focus on using Angelica and the related high-scoring photos to do some investigation and runs with a much smaller set of photos.  Because, there are some things I don't quite understand - like Fia Hadley photos aren't Angelica - that I know now and several that are in Anglica Review I would have expected to land with Fia - except that Fia has several with smiles that don't bring them together.  So, maybe what I actually need to work on is the work Beacon is laying out around the Various/[person name] processing and if I re-stage the photos with better hand-picked grouping,  instead of trying to release them and hope they land somewhere else, that I could drive that into a new core identity and it could then build better and attract more image?

I guess here's the people that I think are part of the Angelica universe problem to solve.

- Angelica
- Fia Hadley
- Cecily Radcliffe
- Jacinta Alden
- Delia Foster
- Petra Cole
- Delia Ames
- Delia Foster
- Francesca Rothwell
- Belen Rathbone
- Belen Thorne
- Lorelei Fletcher
- Elva Olander

and more I possibly missed.  I know there are a few other key images that are part of Angelica that I am missing and need to identify to properly resolve the Angelica universe problem.

Once I better understand this, it'll probably help with other identities as well and improve the overall accuracy of the system in grouping and identifying related images.

Basically - I am looking for ideas and strategies on how I could create a smaller sandbox of all the images that were originally part of my Angelica universe and then got split out later and some left behind and use that sandbox to better understand the relationships and improve the grouping and identification of related images.

If we can create this sandbox with all the images that are part of this Angelica universe, it would allow us to experiment and analyze the relationships between the images more effectively, and potentially improve the overall grouping and identification process.

Additionally, having a dedicated sandbox would make it easier to test different strategies for grouping and identifying related images without affecting the main dataset, providing a controlled environment for experimentation and refinement.

Ultimately, the goal is to improve the accuracy and reliability of the system in recognizing and grouping images that belong to the same identity, starting with the Angelica universe as a focused case study.

Can you give me ideas on how to handle that - we do have the original set of Angelica from a point in Production - but that was after some of the photos had split out and formed other identities already.  Some valid being separate and some not.  So what is in production is really a contaminated set of the Angelica universe.  Honestly, I didn't bring in Angelica on her own.  I incrementally brought in Various images that started to group and I just assumed it was all working well and then I promoted that Prospect up to Angelica - so it was formed with much lower bars at the time and hence why I didn't realize that some of the images weren't actually Angelica.  I then brought in more Various images and just let them land where they landed vs. forcing them into Angelica - but even if I had done that, I would have continued the contamination. 

So - does this make sense in where we are at, but where I want to get to?  Please offer me up a proposal for creating the smaller sandbox where we can focus on the Angelica universe and moving ahead.  I am open to all options - even just starting out a brand new sandbox with Various and throwing all the images that I think are part of the Angelica universe - not having history, basically brandnew and just focus on seeing what Prospects and Potentials are created if we don't keep anything at all.  Basically, it would be all new names and a fresh start for analyzing the Angelica universe.  Just so I can see how things work without any bias.  We could then alter gates and see how things change in each run - without any existing bias at all.

Another is we create a new Sandbox and I then force certain photos into Angelica/gallery and we use that as the core from my hand-selected ones.  We then process all the other images from her universe and see how that processes.  

What other ideas and what systematic system could be build so we could take any named identity (Angels/Angelica, Sisters/Nyxene, etc...) and then create a new sandbox and automatically pull the related images from the universe that score high enough to be of interests as well as images from other identities that score high enough from those.  So, being able to see the other identities that we need, plus identities related to those identities that might also be in the right scoring range.  It basically looks like any identities that an image scores Green, Yellow and even Orange against are interesting subjects for that Sandbox.

I feel like this is a recurring problem and I just see it with the way things play out with Angelica ... and hence the desire for an automated way to snap a sandbox in that manner, so that we can systematically analyze and refine the grouping and identification of related images for any given identity without the contamination and bias present in the main dataset.

Does this all make sense?  Give my your recommendation based on all this.  

Also, feel free to work on the recommendation while I am away.  I will return in the morning and we can review your proposal, results and any insights you have gathered from the sandbox experiments.  Additionally, if you identify any patterns or recurring issues during the sandbox testing, please include those in your report so we can address them systematically.

Finally, please provide a summary of the key findings and any actionable steps that can be taken to improve the overall accuracy and reliability of the system in grouping and identifying related images, both within the Angelica universe and for other identities in the future.

Lastly, I want all the GUI reports, recap, etc... that would execute in this smaller sandbox.  Basically, it's just a smaller sub-set of the Production sandbox so that things can run faster when we're making adjustments and such.  This will help us quickly iterate on different approaches and validate the effectiveness of our sandbox strategies without the overhead of the full dataset.
Additionally, please ensure that any insights or anomalies observed in this smaller sandbox are clearly documented and compared against the results from the main Production sandbox to understand the impact of the reduced dataset on the system's performance.
Furthermore, if any discrepancies or unexpected behaviors are identified, please provide a detailed analysis of the potential causes and suggest possible corrective actions to mitigate these issues in future sandbox experiments.
````

### Empty-sandbox option - verbatim chat

```text
I actually have one place I could use to start a brand new universe from and it only has 345 images in it - not all are Angelica, so it might actually prove useful for me to just have a brand new sandbox and drop in those 345 images into Various/gallery and let it process them.  That's one additional option we can do - but I also like the automatic snap-back.  But being able to generate certain sandboxes - either completely empty and ready for intake or based on the automation we discussed.   Both could serve a purpose in moving us ahead to get this done.  I like having the universe tool as well as the option I just realized I could do since I have that group of originals all together - along with a few others.
```

### Universe-testing feedback - verbatim

Source: `feedback/universe_testing_feedback.md` (filed to the local feedback archive after this incorporation).

````text
# Universe Testing Feedback

I have serveral items to address accross the universe testing.

## General

- I think that we should allow a workflow photo to be renamed, moved and if that happens we'd just auto-select the higher scoring photo in the gallery for the identity that the workflow is assigned to.

- I also feel like the lessons we're learning in both the automatic and manual processing of these universes should inform how we adjust our grouping and scoring rules moving forward.  

## Most Wanted Universe

### 1. Clean Up

Can we clean-up the duplicates in the B:\Most Wanted, universe source directory and universe working.  I want to do this as first priority and get that done so I can move onto the next couple steps. 

### 2. Distinct Identities in Most Wanted Universe

In this universe there are probably 10-15 distinct identities that we need to account for (at most).  The actual source for those only indicates 7-10, but I think that his roster isn't up to date and may be missing some entries.  

I'm going to work on another variation of the B:\Most Wanted where I will hand create a few of the "I know these for sure" named directories (giving them my own names) and then leave other photos in the B:\Most Wanted\gallery for processing - and then we see how the system behaves.

These will be seed cores for the processing and then I'll see how things work with the current rules in that universe before moving onto the next step.

### 3. New Group Rule Changes

I'd like to discuss how we change the grouping rules - I think this run with only the 300 images proves that we have issues in how we form identities and we need to re-adjust our approach to grouping.  Originally it was much looser, but then I saw that it was doing the opposite and bringing in photos that weren't the same person - which lead to Angelica having the rivals in her gallery instead of their own.

## Angelica Universe

### 1. Tightening the Scoring

How can we tighten the scoring so that we only pull more accurate or suspected results that match angelica.  Could we change to still traverse using the yellow scoring on groups, but then apply stricter comparison on an image by image to Angelica's top-9 to see how they score against each image?  Then choose based on a stricter score there?

Or what can you suggest we can try to improve the accuracy of the Angelica universe source creation?

If we can't do this reliably to trim down the number, then maybe we abandon this - but I feel like it's also a good exercise in understanding how photos relate to each other.
````

### Plan file request - verbatim chat

```text
Part of this is a docs/plans file as well - that should be something in the feedback documentation - so that we record the full docs/plan for this and then we can execute that.  Hope that is part of your work as well.
```

### Nov 24 distinct named identities - verbatim chat

```text
So Lia and Rachel are two distinct people, but in current production may have some crossed photos due to contamination and fragmentation - that's where it's not always right to just auto-merge them and check for individual photos that might be cross-pollinated based on errors and runs in Production.  That's why I plan to drop in Various named persons like Rachel and Sydney so that their identities are retained when I do that vs. merging them.  But again, if my new name is 100% the same as an existing - then we bring them together under the new name from Various person name.  We can run through some additional tests in the universe we're building to ensure things work properly when these scenarios happen.
```

```text
Maybe it's actually moving potentially contaminated photos instead of an entire merge.  Ideally we're more selective in how we want to do this.  Does that make sense?
```

```text
If it's clear that all the photos should be together, then auto merge is fine.  What we're trying to deal with when I bring in named person folders is asserting THAT is the name of the person and where we see those other identities we need to bring in photos from (which might have duplicate id's already) we want to reject any potentially contaminated photos from production runs where things were merged and shifted all around.  That's part of why the rebase is running to help with all that mess.
```

```text
There is not contamination in what I just put into those two various galleries - so I would not expect them to combine or release any photos.  I guess I need to know more about this scenario so we don't setup a rule that automatically combines two people who are not the same but are look-alikes.  That's how stuff was contaminated in the first place.
```

```text
The older gallery is likely contaminated and it DOES have the Sydney Sky pictures in it - that's all part of the problem we are trying to fix.  I would expect some of those actually have id collisions and duplication to highlight where some of that contamination is specifically.  This is a great case to solve for and address.  So, I guess what I would be expecting is my two supplied sets should override existing contamination and if the id's match remove the duplicate that is in the existing indentity.  For other ones that obvious score so high against the trusted identity in Various, I guess I would wan them moved as part of a clean-up.  This is likely to happen in many other cases of identites that in the Production galleries were contaminated when we didn't protect certain identities and groups did auto-merge incorrectly and I didn't revert that out.
```

```text
I found the other Sydney Sky photos and put into her gallery now.  What does that tell you now then we can answer the questions.
```

```text
In this case, I'd expect that we've now re-asserted Sydnex and Rachels identities and we're remove any duplicates already included in a contaminated/existing core and after the run - I'd expect any other photos that ARE misplaced in any gallery might come back to Sydney and Rachel based on proper scoring for rivals and where they should route to following our rules.  Basically, I need to do that for many other fragmented identities given the success I have seen with how passing in a trusted named folder actually works so much better than just allowing free-formation and routing of Various/gallery
```

```text
Go ahead and work on that.  Ultimately what I am thinking I will do is to send in all the named/trusted folders I do have and know about in order to attempt to recover lost and fragmented identities.  I also have a bunch of photos that I did not group properly and need to figure out what to do about them and how things will work.
```

```text
Let's keep on going with the work so we can use this case to test things out.  Then I can try a few other named folders to drop in and see how it actually works in dealing with the potential fragmentation of those.
```

```text
Not sure I understand the safe evidence rule blocking the renames?  Me providing the trusted folder should be enough to assert the nameing.
```

```text
That is true - we would not rename Rachel as once we recover the photos, her other identity should live - that's probably the right thing to do in this contamination scenario, since the name we are wanting is Sydney and I believe that the name Sydney was else where originally.  We'd only claim the name if we reclaim 100% of the images and the gallery is empty - then we'd likely retire an older name.  I guess the contamination is a bit more complicated.  So if there are images left behind that old name and identity would stay as what was left.
```

```text
I think we need to implement that and then I need to know if there is still other work remaining.  I do have a lot of trusted named folders I can bring in that I think will help start to pull back and assert new the real identities and after we do that - we can see what the remainder of the population of images looks like and whether or not I need to do even more manual grouping on the outside and only let Various/gallery intakes happen when I am really uncertain of a name and just want a random name assigned.
```

```text
I really don't care about recoveries in the sandbox universe - ultimately we'll just remove all those temporary runs once we prove things all work anyway.  Just so you know that's the intent.
```

```text
If we're keeping the runs for the universe alongside production history - that's probably a mistake.  Is that what was happening because of how the code was working?
```

```text
So here's my question - given where we are at and some great positive progress.  Here's what I am wondering.  If I want to recover things by dropping in a named identity into Various -do I need to run a full rebase for that to happen or can it be part of an intake that processes just that new folder.  The folder may have existing images in the existing galleries, but I'm wondering if I should try to recover things one person at a time or in small batches - like we did with Rachel and Sydney (as testing) or do I need to do that during a complete and full rebase of the entire library.  I have 62 identities I can assert.  Some will have new photos, but the core will then pull other photos in (as I saw with Sydney) some will just be duplicates of older images (but I still want to pull in the name).  Some may line up to a character that is assigned already.  Some may be whole replacements of an identity.  So, I'm unclear how I can approach next steps.
```

```text
At this point - I honestly think that makes the most sense for long term as well - the point of the rebase was an attempt to recover the accidental fragmentation that happened without having to "start totally from scratch" - but as we've done things, I have been manually grouping images into named identities, since I've seen how much better the gallery processing works for long term.  There will still be scenarios where I drop in a bunch of random images into the Variout/gallery and expect them to behaving under the rules - but now that we're moving ahead with the trusted names work - I can see that's a better long term approach when I know that identity in the first place and do want it to hold together and not get fragmented like things did.
```

```text
Yes - please figure out all the work needed for that.  Then we'll want to re-create a clean sandbox to test that incremental intake for a few folders against the entire sandbox as a new snapshot from production.  I cleared out the Production/Various of all those thousands of images (which at some point I may still want to process because of how poorly I did mange image collection to start with) but if we get many identities cleaned up - many will be duplicates and discarded.  Some will then directly line up with existing trusted identities easily and then I can see how that's working.  There's also some work we could probably do to help me clean-up the raw images of duplicates ahead of even processing things as well ... but I guess we'll cross that bridge when we get there.
```

```text
Let's build out the incremental workflow properly so that I can attempt to use that as my primary path to address the fragmentation as best I can.  I also want to make sure the incremental work for dropping photos into the Various/gallery on a daily basis would also first try to land the new images into a existing identity if that made sense rather than creating a new one for images that clearly already match someone.  I believe that's how it should work - but want to confirm that as well.   So the focus now pivots from a rebase (and potentially we won't actually ever run the rebase and I'll incrementally recover production with the named and trusted folders I am in process of creating and getting working)
```

```text
Ideally we do have a working rebase and daily intake where the rules and processes of how things work is similar or exactly the same in terms of being able to drop images into Various whether gallery or named folder and have them processed.  The rebase just pulls everything back so we get a clean-run and the daily assumes the state of existing galleries is fine, but in terms of asserting the trusted name and or grouping and pulling images I would expect logic and such to remain consistent.  So, don't abandon the rebase work completely - I need both of them working as maybe I do need a rebase and then incremental updates.  Both are viable paths for me - I could drop all 62 folders into a rebase and that should also be one option I can work with.  But doing things incrementally is easier for me to see what is happening where the rebase has so many moving items that sometimes it's confusing.  Does this make sense in how I do need both path working by the time I can figure out the best way to recover production and eventually close out this branch.
```

```text
Is all the coding done and passing tests and ready for some example runs in the universe sandboxes?
```

```text
Oh - we definitely need the entire process coded and working so I can try things out in various sandbox scenarios
```

```text
So, what I'm wanting is that the incoming name pulls all photos in and uses the trusted folder name.  If the existing folder has same name and remaining photos we'd assign a new name or recover an existing and free name from history if somehow it was merged before.  If the folder is emptied, then we basically just replace the name.  If the folder has a different name, we just leave that name and let any other trusted identities try to reclaim those photos and address the naming.  Does that answer th question or did I mis-understand.
```

### Nov 25 feedback - non-sensitive verbatim excerpts

The original chat retains the first scenario and personal relationship
details; those details are not reproduced here.

```text
Is that handled in the normal audit, release and reprocessing routines?  I know there are a ton of edge-cases we'll run into and have to find and fix them as we test things in the universe.
```

```text
ALSO - I want to ensure that when we run backups, archives, retirement and all things we exclude all 944x1104 generated images in any copies we're making.  Since those are always generated, no need to store them in any location.
```

```text
FINALLY when we're running things in Sandbox and Universes, especially for testing - we can skip doing backups, archives and such unless I specifically am concerned about testing those scenarios.  So, if we keep creating new versions and running specific scenarios - the backups are only important IF we intend to revert.  If it's really just a "throw-away" type test we can avoid excessively storing images and taking up time and disk space in the process.  We'd only need copies IF there is something that the GUI depends on for rendering - otherwise we can avoid that excess.
```

```text
1. We need to anchor in the best fit at the time rule based on evidence. Put things in review if not a clear rival.  2.  It's ok to skip backups for the sandbox and universe runs.  I agreed to that already.
```

```text
Don't stop where you are.   But I want to restate... You seem to be stopping short of the final mission.  Please do not stop all work until the new sandbox is ready and we can start a real test.  Run the clean rebase and verify the output.
```

### Nov 26 trusted-fragment clarification - verbatim

```text
So, when we do the testing - how does the process handle incoming duplicates that are already in other galleries.  If I send them in through intake, I am expecting them to be processed according to the rules - which means, if I send in something like Angelica Vale and many of them are already in the gallery - what I am asserting is this new  trusted folder should include those images as the person - regardless of how fragmented they may be in the existing galleries.  So, I want to basically reverse any fragmentation and assert these new images (which may also be modified from the ones in the gallery) and build this new identity and then run through the normal rules - but what that might do is remove images from existing galleries as part of that process.  I guess, I need to ensure that's how the intake processing will handle when I send them in and not try to keep them where they are in the sandbox galleries.  Can you confirm that is how it will work?
```

```text
We'll want it to work that way- and not leave those photos where they are. If they land there due to the gates and rules, that's how it will work - but otherwise, we'll need to pool them all the way the named and trusted folders are and the other groups form organically.  Hope that helps clear things up.
```

### Nov 26 Most Wanted comparison - verbatim

```text
  Keep on doing what you're doing with testing and eventually move onto this work.  The rules on the named folders and how to handle existing duplicates should apply to both a rebase and not daily intake runs.  Just so if I drop one in for simple processing we can see how it reclaims an original identity that may be fragmented in contrast to me sending in pretty much the entire universe through a rebase to attempt to re-establish a large set of identities and names.  Both are viable paths for me to attempt to recover things that have been fragmented.   So, ideally we can test the Most Wanted items in the empty universe and also against the existing galleries to see a) how do they group just by themselves in a fresh sandbox and how do they recover fragmented identities in the existing sandbox.  So, that's why I want both available for use and potentially re-use if we need to adjust rules/gates and try mulitple times.  I know we only have the Working folder and not the source, but that's fine - we could always just directory copy from the "prepared" and fresh directories for each run.  So, when you finish up with the entire validation - let's work on that for both scenarios.  For the most part, I think the images in the named folders I prepared for Most Wanted will group together, but it's possible that I made mistakes and that's what I want to see what happens with the rules, gates and standard processing we establish.  What stays together, what moves where, what splits out to new identities if they don't match the core.  Basically, it's a test of my own attempt to recover the names of the Most Wanted identities.  Go ahead and think about all of this, make whatever coding changes are needed and let's get ready to run things.  If we need to save the existing fresh directories under Sovereign Territories Universes that serve as those fresh directories we can establish a convention for that and put them somewhere that makes sense.  I'll let you think about htis all and then get going on what makes the most sense for next steps.
```

```text
Seems like we need to fix things so the Most Wanted would work as expected.  I'd like to start as the priority.  Because all other tests aren't useful if there is an issue like that present, so we'll need to step through the test universes one at a time to ensure we don't rush ahead and run tests when we know that the first step did not work right.
```

### Nov 27 Most Wanted expected outcome - verbatim

```text
So, what I expect from Most Wanted into a fresh sandbox without other images is that the 13 trusted named folders would survive and show up.  Now, some of them might have photos that don't belong, so if they are released and either land by themselves or group together into a new identity - that's fine - based on rules.   If they land in review for the identity, based on rules, that's also fine.  I know that some of the trusted folders will have image that could go into either place based on scores, but the rules should provide the right approach.  I think what we should do is write up a docs/plans around the most wanted universe (if we don't have one) so that we're clear on the expected results and what results we are getting.  Basically, I want to focus on that one test for now.  But I am planning to also restart VS Code and potentially this computer.  So - do a quick write-up based on my feedback or adapt existing docs so we can get clear on what we're doing.
```

### Nov 27 preview interpretation and processing - verbatim

```text
I also need to understand what the HELD, SUPPORTED, GROUPED, MATCHED all mean to the final results.  It's a bit confusing to me on what each of all the different diagnostics actually mean to where the file moves to and what purpose it serves in that location.  I really want to see the same type of results as the final gallery/review etc... just so things are clear to me on what it actually means. (NOTE:  Add an explanation of those diagnositics to the top of the Preview page)  If that makes sense?  It also looks like we skipped the image processing to remove logos, crop away borders, etc... or is it just the preview that's showing the original instead of the photo that is actually processed?  I want to test the full intake and image processing along side the grouping and likeness output.  Don't foget what you are doing - but this is my last piece of feedback on what I am seeing overall.  Please log the feedback and let's keep on going with Most Wanted processing in it's clean universe.  I am ok with doing this ahead of apply as long as we get the information that helps me understand scores against rivals and where the images would land and why.  Ultimately - the rules, diagnostics and such need to be clear.  If something should be released to a rival, it should indicate that.  I don't want to force things to land in an identity where the rules say it belongs somewhere else, but I also don't want to break up an identity unless it's clear it's truly separate identities.  That's what I am trying to understand at the end of the day.
```

### Nov 27 processing GUI and validation sequence - verbatim

```text
Ideally - we also have the impage processing gui that I can review so I can also see the results of the image processing and what it decided to do.  Basically, I want to review the gui for each step in the entire process that we have, so I can get that true baseline of how things land in this fresh and clean universe.  Once we have that - we'll do a Most Wanted along with existing Sisters and Angels to see what happens into a sandbox that already has some identities as well.  Just these 275 photos are a great baseline to see how a few key items will be working.  So - the Most Wanted (fresh) and Most Wanted (with Angels/Sisters existing) is the first two.  Then we'll run with Most Wanted against the full sandbox.  So 3 phases of validation with Most Wanted, then we'll move onto some other scenarios.  If at any point we end up making changes to the code, logic, etc... we'll need to start back over at the scenarios that are impacted so we can see it going and where things land and why.
```

### Nov 27 fragmentation feedback - verbatim

```text
Finish where you are at - but my initial feedback is that ... Looking at the preview it seems like we are releasing too many images out to separate identities and I see too many being left behind in the Various galleries as well.  So we definitely need to do more analysis of what is causing so much fragmentation as the grouping I have should be pretty solid and I'll want to see how the scores actually are driving the separation.  Some of them I might agree with splitting out, but others might not be what I'd want.  So, we'll need to understand why Angelica, Petra Cole and a few others aren't staying as tight as I thought they might.  So - can you dig in a bit more to understand causation and where in the process these are happening.  Is it the final release rules or was it in the initial core grouping or how did that work out in each step.
```

### Nov 27 trusted voting and orange boundary - verbatim

```text
I'm not sure what you are recommending.  What goes into Review today - orange, red or nothing?  I am ok that since I have it in the gallery to start there is potential for it to vote and help keep other oranges and that might score higher overall.  But we don't want to pollute it automatically, so there is a logical boundary of what goes into the gallery, what can vote and what needs a review as we are truly uncertain.  The point is to allow the core to expand as we find images that are close to the identity -rather than keeping the core formed with exact same images and ignoring the side poses, smiles and others that should be voting and score low just because it's not exact same as a core of ones that truly are grouped.  Am I making sense and how also does that impact our rules?  Again, I am ok with the core expanding as long as it's not pulling in images that are obviously another identity entirely.
```

```text
Let's make that change and do a fresh test - and like with normal processing, the reds would be released, orange stay and contribute (since I am asserting an identity even if I have some odd photos of someone else by accident - those should fall out withe the "red rule").  Basically I think we have so many of the right pieces in place it's just tuning this a bit so we can get ready for the next series of runs and work on "healing" existing fragmentation by pulling those images into the new way we build the cores for these trusted identities.  Basically, what we're saying in short is the rule for trusted photos is to attempt to build the core from all of them, take out the reds and let them flow with the rules, and if we find any low scoring oranges need to be moved, maybe we adjust the gates for what is orange and red - but we can tune that later.  Is that essentially what you said or am I thinking slightly different.  But that said - we are close and I think you know what I want and you can implement that and do the preview and let's see how it works out in a new fresh run and preview.
```

### Nov 27 trusted-core alignment and complexity - verbatim

```text
Having the voters fall after the change seems the wrong direction.  So we need to figure out which other gates and reviews are pulling things from the core and address those through a discussion about the full trace and what to change next to allow those cores I am sending in to retain "most - if not all" of their incoming photos and keeping the core larger - especially when I am sending in 10+ images in the named folder.   The idea is that we don't have so many fragmented identities with only 1-3 photos - only when it's clearly obvious that happens.
```

```text
So - can you make all of those changes and ultimately give me an assessment of the complexity of the code at this point and maybe there are some legacy pieces we can remove or deprecate or make conditional when dealing with the trusted folders vs. a generic Various/gallery intake where I don't assert any identity on those photos and let them flow more freely.  Basically - we want the core set of rules the same when it comes to looking at things after establishing a core with greens/yellows and certain oranges.  It's all about making sure things are aligned so that if I do a subsequent intake run it doesn't all of a sudden shrink a core because we have a wrong margin setup somethere that pulls things out ... so it's adjusting those pieces as well.  I know you can do it and make sure this works the way we want.
```

```text
We can change the gates, that's the whole points of this evaluation on how things are working.  So, feel free to make adjustments on how things should work the way I am expecting. My gates might be wrong and that's what this whole work in the universe is about.
```

```text
I want you to continue analysis of the runes until you figure out where things are dropping the main core of the identity and let's figure out which gates we put in place are causing it and maybe those need revision based on the results.  Maybe the rival needs to be more clear or maybe we need more organge held from the inputs or we need to track on each image if it was from a trusted folder vs. a generic Various/gallery and treat them differently so the rules allow some random ones to be released more easily and ones from trusted are more associated or possibly protected automatically based on score.   Using already existing mechanisms and making sure we don't remove those ones from the identity.  But always, a really low scoring red item should always be released.  Does that make sense in how I think about the trusted vs. generic intake and how the tie to an identity should happen.  Many existing gates were to get rid of random images assigned, but the trusted identities and photos are different inputs.
```

### Dec 1 lower-category routing trial - open

- [ ] **P1 ai** IU12/IU19: Reconcile lower-category routing across named
  intake and rebase with the Dec 2 shared design: category colors are score
  gates, a clearly stronger eligible rival's Review takes precedence over a
  weaker Gallery, and protected photos and cores stay protected. Exact
  boundaries, rival clarity and Review eligibility remain open. Test both
  paths, boundaries, missing evidence, protections, publication and recovery.
- The Dec 1 trial selected an orange floor and a strict greater-than-0.01
  Gallery lead; those values are historical trial evidence, not the complete
  current cross-category rule.
- A first shared-threshold implementation passed isolated orange-routing
  fixtures but failed broader reconciliation and fresh-rebase integration,
  including unresolved trusted-name and publication/recovery paths. The
  tentative runtime and policy edits were withdrawn at that checkpoint.
  After withdrawal, policy, reconciliation and fresh-rebase
  integration ran together: 328 tests passed. No new rebase or apply was run.

### Dec 1 lower-category routing feedback - verbatim

```text
Ok - so I think that the review floow needs to be lowered to allow those oranges to land and if a rival is too close for decision, we should prefer the trusted folder name (if it came in one) or take the highest rival.  Since we allow for oranges to come into the gallery in the first place now - I think trying to place them into a Review for an identity is better than leaving them behind.  Also, I think the rival lead decision needs to be re-thought and at one point I though I did explain to prefer we focus on not requiring a lead.  Scaling back the gates is fine for where we are and making sure that we don't have gates in place that don't align with the fact we do allow orange images into a gallery now directly as well as in review.  So, the review of an identity is for uncertain placement due to a rival, but we need to make that rival gap smaller as well.  So if it's a 0.01 difference then it's review.  More than that and it can be in gallery and then fall into the normal core vs. non-core rules.  Basically, I only want to see photos held back that truly have no placement - red against identity.  yellows and orange do need to land somewhere.  Basically - realign our gates with how we're supporting what can be in a gallery vs. what is in review.  Later on with Angels and Sisters - we will have higher gates, but the Models, Prospects and Potentials should allow more things to cluster in.  Eventually, I plan to run the rebase with these Most Wanted against the existing Sister and Angels and we can see how things play out there, but for now we're just dealing with them all as the lower categories to similate if I was starting fresh.
```

```text
Some of the identity merge safeguards may also need to be revisited as we do this work - so if you have questions about why they are there or how to adjust them to allow what we're trying to accomplish we can discuss those as you encounter them.
```

### Dec 2 audit-first settlement correction

**Historical implementation evidence:** the movement-capable settlement
described here is not the selected nonmoving normal-flow audit.

The Most Wanted settlement path at this checkpoint was conservative and audit-first. Its
default is one pass (zero disables it). Core members, protected photos and
protected identities are never released by settlement. Only a non-core,
unprotected red member scoring below 0.05 may move, and only to a non-cast
rival with at least two members, a yellow-or-better score and the existing
configured minimum lead. This retains IU17's proven-rival safeguards rather
than introducing a new rival threshold. The rematch must land at that exact
rival; a mismatch leaves the member at its source and reports the failed
destination.

Orange members and red members at or above 0.05 remain for audit. Settlement
does not dissolve or reclassify a provisional identity when a qualifying
outlier leaves; a below-minimum group and its category-specific minimum are
recorded instead. The recap now explains the current gate, shows best-rival
score/lead for unresolved members and lists retained under-minimum groups.
This changes settlement only; it does not change initial admission gates or
prove installed routing behavior.

**Code validation:** the focused settlement/policy/recap checks passed (32
tests); the complete affected normal-rebase, recap and policy modules passed
(229 tests). No Universe run was performed, so no installed or visual
outcome is claimed.

No Sandbox preview or apply was run in that shared/unconfirmed command
environment. The subsequent independent experiments are recorded below;
this code/test closeout was not Universe, Production or human-identity
acceptance.

### Fresh Most Wanted settlement preview - blocked

The subsequent authorized isolated Universe preview
`most-wanted-settle-20261201-01` used fresh run-local preparation and
metadata from the 273 originals in `B:\Most Wanted`; their paths and hashes
matched the earlier `most-wanted-revised-clean-20261201-01` inputs.
Settlement reported zero releases and moves and 141 audit flags. Its plan
is **not publishable**: one initially supported Fia Hadley core voter was
first released to a clear rival, then reassessed as an ambiguous nonvoting
Review candidate. The final disposition no longer qualifies as a clear
rival release, so the initial-core continuity guard correctly flags a lost
voter. The preliminary move rows are placeholders, not installed results.

The independent regrouping diagnostic is also explicitly publication-blocked.
It suggests Frita Hadley Review for the disputed photo, with competing
orange rivals. The user chose nonvoting Review at the highest rival rather
than restoring the red-home voter. The narrow transition and post-settlement
revalidation have focused fixture coverage; broader tests and a new empty
Universe preview are required before apply. Preserve the blocked preview
receipt and log, and do not reuse its preparation. No apply or installed
Gallery acceptance has occurred for this attempt.

### Fresh Most Wanted Review-release apply

The independent `most-wanted-review-20261202-01` empty Universe copied and
verified the same 273 input paths and hashes. The approved narrow Review
release is implemented and revalidated after settlement; 544 shared policy,
reconciliation, fresh-rebase, normal-rebase and recap tests passed. The
LEAN preview passed its publication gates, and the bound Sandbox apply
installed all 273 destinations. The installed rebase check passed.

Compared with applied `most-wanted-revised-clean-20261201-01`, Various Review
fell from 60 to 21, named Review from 30 to 8, and named Gallery rose from
183 to 244. Both runs had 14 named identities; categories and memberships
changed, and the policy hashes differ, so this is not a settlement-only
comparison. Nine photos changed between differently named identities.
The installed audit matched all 273 destinations and reported five red
own-core scores and 21 unscored records, versus ten red and 60 unscored
previously; these are score findings, not identity proof.
Among 168 scored photos that stayed in the same named Gallery in both
reports, mean own-core score rose from 0.3697 to 0.3797: 90 increased,
66 decreased and 12 were unchanged within 0.000001. Cores and membership
differ between runs, so these are descriptive comparisons, not proof of
improved identity. The current report shows 25 Gallery photos with a
higher-scoring rival, 21 with a lead greater than 0.01; 17 of the 25 are
current core members. These are recalculated audit observations, not
automatic reassignment proposals.

Settlement released and moved zero in both runs; its audit flags changed
from 57 to 53. This run records 178 initially protected voters, seven clear
rival releases, one close-rival nonvoting Review release, no unexplained
lost voters and 23 protected-voter conflicts. The close-rival photo went to
Frita Hadley Review, not the voting core. Of the 21 Various holds, eight
needed joint reassessment after later support, eight had best eligible
scores below the orange Review floor, and five failed the trusted
single-face quality gate. Human identity and crop acceptance remain open.

The installed Review was generated before the applied receipt existed, so
its saved hold explanations are unavailable. A separate current Review and
Overview under Working `_reports/current-review` were generated after the
receipt; all 21 holds have bound explanations. Its full Gallery check passed
with zero actionable diagnostics and one intentionally unavailable head
framing. Browser checks covered the 21-hold filter, representative loaded
thumbnails, Frita Review, an intake-detail link, Native Gallery, Overview,
history and applied recap. The original installed Gallery check remains
out of sync because its report-state receipt is absent; the initial
generation also logged 242 thumbnail backup-eligibility diagnostics.

The first installed check failed because the apply console log continued
changing inside the transaction-sealed report tree. The full log and failed
check were preserved outside Working; the log was restored to the exact
journal SHA-256 and the check passed. Creating the separate reports also
rewrote a shared pairing report outside its requested output. Its regenerated
copy was preserved, the original exact journal hash restored, and the
installed check passed again. Follow-up debt: fix receipt timing and
report-state publication for normal rebase viewers, and constrain
reports-only alternate output so it cannot rewrite shared pairing reports.

### Reduced Most Wanted clean Universe

The user removed source photos and authorized another independent clean
Sandbox run through apply. `most-wanted-reduced-20261201-01` started from
an empty, reset-only Universe and 248 SHA-256-verified originals, without
reusing prior Universe metadata or preparation. The LEAN preview actually
prepared with four workers; its later replan reused that same run's sealed
preparation. Preview and bound apply exited 0; the installed rebase check
exited 0 with 248 source rows, 248 destinations and six viewers. The draft
policy override was Sandbox-only; no Production publication is implied.
The preview and apply logs and Gallery check log are outside Working at the
Universe root; the applied receipt and recap remain under Working `_reports`.

The previous applied run had 273 inputs. By photo ID and original SHA-256,
248 were retained, 25 removed, and none added. Removed photos originated
in Lorelei Fletcher (8), Olivia Vale (6), Arden Hart (5), Petra Moss (5),
and Frita Hadley (1). One retained photo moved in the source from Olivia
Vale to Angelica Vale. The two applied receipts have identical recorded
implementation, configuration and policy bindings; population and source
placement nonetheless changed, and worker count differed.

| Installed outcome | Previous, 273 | Reduced, 248 |
| --- | ---: | ---: |
| Named Gallery | 244 | 217 |
| Named Review | 8 | 6 |
| Various Review | 21 | 25 |

Across only the 248 retained photos, 206 remained in named Gallery, five
went from named Gallery to named Review, and 14 from named Gallery to
Various Review. Six moved from named Review to Gallery and one remained in
named Review. Five left Various Review for named Gallery and 11 remained in
Various Review. The other five previous Various holds were removed inputs.
Overall 196 retained photos kept the same identity and bucket, 49 changed
identity or Various assignment, and three changed bucket within the same
identity. Frita moved from Prospect to Model; Lora from Prospect to Potential.
These are routing observations, not proof of identity.

Settlement converged in one pass, flagged 52 and released or moved none.
Initial continuity recorded 164 protected voters, eight clear-rival releases,
no close-rival Review releases and no lost voters, with 16 conflicts flagged.
Of 25 Various holds, the final trusted-source assessment records eight
requiring renewed joint assessment after later support, 11 that did not
independently qualify for their asserted identity, and four lacking
eligible single-face quality; two have no matching final trusted-source
assessment. Their separate held decisions record best scores of 0.1076 and
0.1354, below the 0.15 Review floor. These are saved assessment reasons, not
human identity findings.

Browser inspection confirmed the actual 217-photo Overview, 25-photo
Various Review filter, representative loaded thumbnails, an intake-detail
link, Native Gallery, native history and 248-row applied recap. The installed
Review still cannot display saved hold reasons because it was generated
before the applied receipt. No reports-only refresh was run because of the
known shared pairing-report side effect. The read-only Gallery check exited
1: zero pending renames or derivatives, zero actionable diagnostics, one
intentional unavailable head framing, and out-of-sync report state. Apply
also logged 188 thumbnail backup-eligibility diagnostics. Existing viewer
publication and reports-only isolation debt above remains open; human
identity and crop acceptance remain separate.

### Fresh Most Wanted hold explanations and rival placement

The user authorized permanent installed hold explanations and a fresh run
using the 0.01 lower-category Review lead. Normal rebase now passes its
bound in-flight publication evidence to the Review finalizer; the journal,
catalogue and native bytes are checked before displaying a saved reason.
This avoids regenerating a sealed report after receipt publication. A newly
supported post-settlement source can be placed nonvoting using complete
independent scores: a lead over 0.01 goes to the highest lower-category
Gallery; a close result goes to Review, preferring a qualifying trusted
source. Protection, rejection, quality and missing-reference checks remain.
The final shared report, routing, policy, normal-rebase and integration
regression run passed 596 tests.

The independent reset-only `most-wanted-hold-routes-20261201-01` Universe
copied and verified 248 originals, with identical photo IDs, hashes and source
paths to the reduced run. Fresh LEAN preparation used four workers; preview,
bound apply and installed rebase check exited 0. All 248 destinations are
unique. The same policy was used, but the implementation changed; this is
not an identical-code repeat. Settlement ran one pass, flagged 52, moved
and released none; initial continuity recorded no lost voters.

| Installed outcome | Reduced run | Updated run |
| --- | ---: | ---: |
| Named Gallery | 217 | 225 |
| Named Review | 6 | 6 |
| Various Review | 25 | 17 |

Eight previously held photos went to named Galleries without a reference
vote; all other source-keyed identity/bucket placements were unchanged.
The six named Review decisions had recorded top-two leads from 0.00022 to
0.00920. The actual installed Various Review showed 17 bound reasons and
tags: 13 below the Review match floor and four failed the trusted
single-face quality gate. Browser inspection included loaded Review
thumbnails, intake detail and current-native link, Overview, Native
Gallery, history and the applied recap. Scores are not identity proof and
human identity/crop acceptance remains open.

The separate read-only Gallery check still exits 1 for the known out-of-sync
report state, with zero pending renames or derivatives, zero actionable
diagnostics and one intentionally unavailable head framing. Apply logged
188 thumbnail backup-eligibility diagnostics. No post-apply reports-only
refresh was run; the report-state and shared pairing-report side effects
remain separate open debt. Logs are at the Universe root and the applied
receipt and recap are under Working `_reports`.

<!-- markdownlint-enable MD013 -->

### Dec 2 diagnostic simplification - verbatim chat

<!-- markdownlint-disable MD013 -->
```text
I think it need serious re-thinking as well - given what we're trying to accomplish with the re-assessment and maybe we missed this due to the small sample set, so it's good we did try it on a larger one.  Because, if it didn't really have an impact on how the final results of our Most Wanted smaller set testing - then I feel like it's doesn't have the value.  So we either need to make some aspects optional and used if we run into major issues later on or just remove them and streamline all the steps.  Not just optimize same logic if the logic isn't aligned to the end-goals and was put in for earlier verifications.  A preview and such is interesting, but some of this deeper checking - maybe it's not essential.

If it wasn't in the smaller set is it due to a different set of parameters on this run that caused it?  Seems like the complexity of all the parameters on the process are one additional issue - many things were put in place long ago and may no longer be needed.  That's part of simplification.  AND at this point, I would rather kill the process if we have zero ETA and figure out how to resume without running it.  So this is bad situation we're in now.

Don't foget where you are but now - I also feel like the "blockers" and overly protective logic in place around allowing an apply have also caused other major coding issues and complexity.  Again, I want to simplify some of the complex pieces put in long ago as part of this reassessment and only add things back when we understand that things are essential to stopping the apply.  That's why we're testing in the sandbox universe and not in production.  I understand the safeguards we do want when it's a production run and a daily intake and we don't want to totally fragment or blow things up.  But the legacy coding was band-aid after band-aid and maybe we did not fix the right issues.  When we added gates and other parts of the process we tuned things and I guess I just want to make sure we have all the right steps and reduce unnecessary or overly complex assessments.  They might have a purpose, or maybe that purpose is long gone - but the code still executes and causes potential issues we don't care about.  I really don't want to start this all over again - as I liked the outcome for Most Wanted after you and I worked on tuning things and I do expect issues with those gates with the new 1600+ images ... but we can assess what to do when that happens - the trusted named folders and automatic image protection should help prevent many of the issues of the past and hence older code and logic may no longer be needed and it's possible it's actually causing more harm than good in some steps.

I know the entire process is complex - but I guess what we should do is step back and look at the entire process, with all our changes and any other legacy things we did not touch and left in place and determine their purpose and if it's truly essential given our path we're on with the simplification.  We agreed to a more general simpler and cleaner path - so we can do that while the preview finishes and since it's the sandbox universe, we can just do the apply so I can see the final results with the final content in the gallery pages.  The preview is only useful in certain context and it's the actual end-result that matters in the end.

Don't forget where you are at - but we had agreed that we would also auto-protect incoming images in trusted folders based on their initial scores - to prevent them from being removed.  I believe it was all the green/yellow/orange we agreed to auto-protect whether or not they were core or non-core voters.  It was only reds we'd not handle that way on the initial grouping.  It's the trusted folders that was the key.  Did we skip that specific and HARD requirement we discussed or lose it fixing other things?  When something comes in through Various/gallery as just a random group of images - that's a different scenario and we do need to figure that out.  But everything we are doing with trusted folders needs to be locked down and then we'll handle the "untrusted" source images.

AND we also agreed to one shared matching engine - so does the current processes you are calling out violate that agreement as well?

I was under the assumption and it's my bad for not digging in that what we discussed in the open document was the path we headed down and fully implemented - while we might have run into issues along the way, I thought that we were on same page with how it all works and that we'd have the same logic for trusted folders on a rebase and daily intake processing.  The only untrusted will come from Various/gallery directly or Various/review if we held them back and they fall into a daily intake or rebase.  To me - the only real difference is that a rebase brings everything back - keeps trusted folders, core and protected images in place and everything that is non-core and un-protected is then put into Various/gallery.  The old rebase logic was only keeping Sisters/Angels - but with trusted folders (trusted identities) and automatic protection of trusted images based on the score - the rebase would protect and save many more folders and images that are in place for re-running.  In short - we just have a rebase or daily intake run - just two types.  That's the goal - not multiple flavors of runs that aren't working off the same engine, comparison and such - it's really just the starting point for what we leave in place and run new things coming into Various/trusted folder or Various/gallery or if we pull more things back and start over more clean.  Is this making sense -- I know that I tend to get caught up in fixing things and moving quickly and we branch off on work and then have many loose ends and fragmented code - but this re-assessment is about fixing that and removing old code that cause issues in the past.

Ok - so with all the existing and open docs/plans and other documentation - how do we remove, archive or clean things up so we can get to the end-state of the reassessment and simplification.  The entire point of adding in the trusted folders portion was that it was going to prevent the fragmentation that happened and corrupted the production library in the first place.  So without all those rules in place to automatically protect identities and images based on the initial scores, the other comparisons moved around protected images and when we bring in more identities that look-alike there was a lot of cross-over and mismatching of yellow and organge level images - because I did not manually protect each and every one.  The automatic protection is supposed to prevent that.  We also discussed only automatically releasing a subset of reds (which I called purple as a new proposal - things scoring negative or < 0.x - I forget that number).  So maybe we need that purple level scoring and we incorporate that into the approach to get to final state and then when images are checked - it's only things that we intend or would allow to move - not each and every image.

I agree on that as the threshold for Purple - the point is that we want the gates tied to the colors and ranges defined.  And while we do have separate gates per category - that's why I speak in colors instead of numbers - that's the point of the colors is to define how we treat an image and hence what gates and rules apply to that image.  So the higher level categories do change the ranges - but maybe if we get the process working properly - the ranges will collapse.  That's future work and testing, but those ranges were put in place to prevent unwanted incoming images on daily Various/gallery intake and not trusted folders (since they did not exist when the concept of gates came into place early on)

I want to make sure I'm clear that the category gates and colors should be one-and-the same ... just to make sure we're clear.

So - how do we get past this, because at this point - I'm not sure I care about the results of the preview and apply of the latest test as it seems like without the auto-protection and the different scoring paths being taken - it's not what I really want in the end.  So I need a single and concise path to get to done - and not a partially implemented approach that isn't what we agreed to.

At this point, what I have seen with our scoring is that it's only purple photos to automatically release.  But I want to know whether or not our future process does allow for releasing a unprotected images that end up scoring higher with a rival - maybe it's a new identity and now the rival score is high for organge and red and purple.  So it's the context of when the automatic release happens and whether we just have one pass for grouping or whether or not we are still having a settlement in the new approach.  My answer may change when I understand the big picture.  That's partially why things get off track as we have point-in-time questions I answer that may not be exactly what I want in the end as I didn't understand the implications of my answer.

I actually like that flow - and it was close to my initial flow - but since we did not have automatic protection of non-core images in place, it would automatically move things around and fragment things based poses, smiles, etc.. but now with the rules we defined for a new trusted folder and the color ranges "more clear and settled" ... I believe that much simpler approach works much, much better than the conflated scenario we have now.  That said - instead of settlement moving things, consider it an audit - after the fact to FLAG things that show up clearly in the GUI that are potentially an issue.  Maybe what we do with settlement becomes a separate "maintenance" tool we can use on a monthly basis to do what it's doing now and it's not part of a normal rebase or intake.   AND ideally we never need rebase after we get this right.

The reason we allows it for automatic movement was due to issues - so hence the fact we may still need that piece - it may just be optional that I run from time to time - like a defragmenter approach when a filesystem used to get fragmented.

Back to my original comment as well - orange would be protected automatically during trusted folder processing and not into the pool.  So as long as that's clear, then any orange, reds and purples that are unprotected (which should only happen from photo being assigned from an untrusted Various/gallery input) could go back to the pool.  If that proves to end up re-processing too many images on a daily basis, then it's more likely it's reds and purples that are unprotected.  Trying to minimize the churn and if I wanted an orange sent away, I can do that by releasing it or rejecting it.  So - does that make sense in the context of your question

If the daily intake isn't sweeping up the purple photos and automatically reprocessing them - then it needs to stay in Various/Review with specific reasons and the tags, and explanations until the next intake and then automatically re-processed with the intake group

What is next now - again, taking the entire simplified process into account.

proposal

Use this direction - if the majority are wrong, it's my fault for putting them in wrong, so seems reasonable to go with this for my work.

Keep going on the Q&A and take recommended answers based on what you know about what I want and keep the approach simple and streamlined.  It's fine for you to make the recommended decisions as long as we keep things simple and streamlined.
```
<!-- markdownlint-enable MD013 -->
