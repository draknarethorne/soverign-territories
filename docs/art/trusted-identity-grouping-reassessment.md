# Trusted identities and grouping: reassessment

**Status:** Discussion draft. On Nov 30 the user favored the parent-first
direction, clarified the preference for nonvoting retention over
fragmentation, approved a three-photo Potential minimum and selected manual
reintake from `Various/review`. Implementation and an inspected Sandbox
apply are requested, with a stop for fragmentation or major score conflicts.
For implementation, the count ladder uses 5-9 Prospects and 10+ Models;
cast resemblance remains matching/Review evidence. This is not a new active
plan or evidence that the implementation is complete.

**Dec 2 clarification:** The user confirmed the two processing types,
shared engine, trusted-folder protection and rebase starting population in
the [processing contract](likeness-processing-contract.md#latest-precedence-and-ownership).
Those target rules supersede conflicting older descriptions in this draft;
implementation and installed acceptance remain open.

## Dec 2 category-color proposal

**For discussion, not approved or implemented.** Use one category-aware
color calculation for both display and score-based decisions. The following
initial Sandbox proposal keeps the current 0.15 orange floor for the
selected trusted-protection rule, the lower-category orange trial and the
cast 0.50 Gallery evidence floor, while expressing the cast floor as a color
boundary. Trusted automatic protection and this unified model are not yet
implemented.

| Category | Green | Yellow | Orange | Red | Purple |
| --- | --- | --- | --- | --- | --- |
| Potentials | >=0.55 | 0.30 to <0.55 | 0.15 to <0.30 | 0.05 to <0.15 | <0.05 |
| Prospects | >=0.55 | 0.30 to <0.55 | 0.15 to <0.30 | 0.05 to <0.15 | <0.05 |
| Models | >=0.55 | 0.30 to <0.55 | 0.15 to <0.30 | 0.05 to <0.15 | <0.05 |
| Angels | >=0.55 | 0.50 to <0.55 | 0.15 to <0.50 | 0.05 to <0.15 | <0.05 |
| Sisters | >=0.55 | 0.50 to <0.55 | 0.15 to <0.50 | 0.05 to <0.15 | <0.05 |
| Artists | Not proposed: artist-specific permissions and evidence need separate review. | | | | |

- **Trusted arrival:** initial green/yellow/orange receives durable photo
  protection regardless of voting. A score of 0.33 remains protected in
  either category, but displays yellow in a Potential and orange in an Angel.
  An unprotected, non-core trusted photo with a reliable purple home score
  enters the matching pool without requiring an existing rival. No usable
  score means unresolved, not purple; reference reliability criteria remain
  open.
- **Loose matching:** for lower categories, keep the selected orange-or-better
  trial and >0.01 lead for Gallery, with close eligible rivals in Review.
  For Angels/Sisters, tentatively use yellow-or-better as the Gallery
  *score* criterion, preserving the existing 0.50 floor. That criterion alone
  does not grant admission: the current protected-identity restriction,
  quality, rival and other permissions need their own resolution. Do not
  transplant the lower-category lead to cast without a decision.
- **Rebase:** protected photos and cores stay; unprotected non-core photos
  enter the pool. Recalculate candidate colors for the relevant destination
  category; changing category/color must not silently erase the durable
  protection given at initial trusted assessment.
- **Audit:** flag potential issues and rival evidence without moving photos,
  changing locks or changing voters. Use the same category-aware colors.
- **Other rules:** the new-identity 3/5/10 count ladder, quality and
  independent-vote evidence, rejection, identity protection and manual
  decisions are distinct from score colors. How colors govern voting and
  formation, cross-category rival comparison, cast Review, no-reference cases
  and Artist treatment still require decisions and tests.

**Why this proposal:** Current display bands are global; the lower-category
trial uses 0.15 and a >0.01 lead, while cast Gallery admission uses 0.50 and
other evidence. The 248-photo lower-category Sandbox result moved eight prior
holds to named Gallery without a vote, but it does not calibrate cast gates,
prove identity or implement the new locks. The proposal's cast yellow band
is unusually narrow and would recolor scores from 0.30 to <0.50 from yellow
to orange for cast. The cast ranges are therefore a conservative starting
hypothesis, not a measured optimum or proof of parity. Test boundary scores,
historical photos, protection and false matches before selecting them.

### Consequences to resolve before selecting ranges

| Scenario | Proposed interpretation | Open consequence |
| --- | --- | --- |
| Trusted Angel photo scores 0.33 against its initial home reference | Orange; protect it even if it is not a voter. | The old global display calls this yellow. Recoloring must not silently lower its protection or decide whether it votes. |
| Loose photo scores 0.33 against a Model and 0.49 against an Angel | Model yellow meets the lower-category score floor; Angel orange is below the proposed cast Gallery floor. | The user selected the stronger Angel's Review if independently eligible, otherwise `Various/review`, rather than the weaker Model Gallery solely because it admits the photo. The exact general comparison and Review-eligibility rules remain open. |
| Loose photo scores 0.51 against a Sister | Sister yellow meets the proposed cast Gallery score floor. | A score is not admission: the current protected-identity restriction, independent evidence, rival lead and manual decisions still affect the outcome. |
| An initially protected photo's identity changes category or its recalculated score becomes red | Its original trusted-protection decision remains recorded. | Neither recalculation nor audit may silently unprotect or move it. Show initial protection and current score separately. |
| Trusted initial photo scores below 0.05 and has no suitable match | A reliable unprotected, non-core photo is released without requiring a rival; if unmatched it goes to `Various/review` with reasons and next-intake retry. | A weak or missing independent reference is unresolved, not a purple score; exact reliability criteria remain open. |

The applied 248-source `most-wanted-hold-routes-20261201-01` receipt records
157 final settlement score rows, all for Models, Prospects or Potentials.
Of those 157 scores, 76 are >=0.30 and <0.50; 11 are >=0.50 and <0.55.
These are saved settlement scores, not all 248 photos and not a cast trial.
They show that the proposed cast color split could materially change labels
*if comparable scores occurred in cast identities*; they do not prove how
many cast photos would change or what the correct placements are.

The selected stronger-rival Review example still needs a general comparison
rule. Settle that rule and how colors affect trusted voting before declaring
the 0.50 cast yellow boundary ready. The
0.50 floor cannot tell us where every cast color boundary belongs, and the
248-photo evidence does not establish one. Preserve the existing numerical
proposal as a testable hypothesis; do not turn it into policy or a new
processing run without agreement.

### Protected identity growth and unresolved-reference recovery

The generic [`evaluate_photo_route`](../../tools/art/likeness_library/policy.py)
currently blocks automatic moves into a protected identity, while staged cast
admission has a separate evaluator. The selected trusted-identity lifecycle
requires reconciling these paths; the code difference alone does not establish
which real inputs currently diverge.

**Selected by delegated recommendation, not implemented:** Allow a qualifying
incoming photo to join a
protected identity without unlocking or moving existing protected members.
Use the shared category/color matching rules and preserve quality, rival,
rejection and manual protection decisions. An untrusted loose photo does not
become automatically protected merely because it joins a trusted identity;
voting remains a separate decision. A trusted named arrival receives its own
independent initial assessment and applicable protection. Apply the same
rules in intake and rebase, and leave the later audit nonmoving.

For a trusted folder without a reliable reference, hold new unresolved
arrivals in its named Review with their association and reasons visible.
Existing protected and core photos stay in place. Retry this local hold when
relevant independent trusted evidence becomes available or the user requests
reassessment, at most once per intake. If still unresolved, retain the hold;
do not sweep other Review items, fabricate a score, or claim a vote or
score-based protection. Exact reference-reliability criteria remain open.

Test a qualifying loose arrival, a close rival, a rejected or protected source,
trusted named arrivals, an unchanged existing core, local hold and recovery,
and intake/rebase parity.
The relationship between identity protection, Gallery admission and core
eligibility must be explicit; do not simply remove every protection guard.

## Short answer: a cleaner path

**Yes.** Keep one shared matching engine, but give trusted named inputs a
different starting assumption: **this is one asserted identity**, not a
pool of unrelated photos. Keep placement, voting and protection separate.
Most photos should stay associated with that identity while genuinely strong
conflicting evidence is investigated; the folder name is not proof that
every photo is correct. This is the selected direction, not implemented
behavior or a promise that a particular number of identities is correct.

For the initial reference, the user accepts a coherent majority of a curated
trusted folder as the practical starting assumption. Preserve a correctly
bound existing valid core where applicable; otherwise construct a provisional
representative from usable, independent folder evidence while resisting
obvious outliers. Score each photo without itself or duplicate content, then
record its initial color/protection and eligible votes. A folder without a
reliable reference remains locally unresolved. Do not interpret the majority
assumption as proof of identity or let an old, incorrectly bound core silently
override the user's named source. Exact selection and conflict criteria
remain to be designed and tested.

### Automatic handling without contaminating the core

- **Good independent support and usable quality:** keep the photo in the
  named Gallery. Initial green/yellow/orange trusted photos are selected for
  automatic protection even when they do not vote; let them vote only when
  they pass the applicable reference and rival safeguards. This protection
  is a target, not a delivered persistent lock.
- **Lower-scoring but plausibly the same person:** prefer the named Gallery
  or a parent-associated appearance group over a new identity. The user
  selected initial voting for trusted orange photos with usable independent
  evidence and no convincing conflict. If evidence is insufficient for
  voting, keep the photo **nonvoting**: it must not enter matching references,
  subgroup rival cores or later rebuilt cores and thereby attract unrelated
  photos. Initial orange still calls for protection whether or not it votes;
  the initial reference and conflict criteria remain to be defined and tested.
- **Unusable quality, no reliable score or genuine ambiguity:** exclude it
  from voting and ordinary pool clustering; retain the trusted association
  with a clear unresolved reason. For a folder with no reliable reference,
  the selected local hold and targeted recovery are described above and do
  not stop unrelated folders. Poor quality is not proof of a different
  person; existing hard protection may prevent an automatic move.
- **Credible wrong-person evidence:** independently reassess against a
  representative home and valid rivals. Flag conflicts with protected photos
  without automatically removing them. Consider an unprotected photo for
  release or routing only under agreed rules; a red score against a shrunken
  core, or an unavailable score, is not sufficient proof.

The user has selected purple as scores strictly below 0.05 for initial
release of reliably scored unprotected, non-core trusted photos without
requiring a rival. Reference reliability and other quality/conflict criteria
still need resolution and tests. Retention and
nonvoting are distinct concepts in the current contract, but reliable
end-to-end enforcement across intake,
rebase, grouping and later rebuilds remains to be demonstrated. Actual
trusted-red routing is not yet implemented.

**Where breakup occurs today:** In the blocked Most Wanted diagnostics, the
initial independent assessment holds or withdraws some prospective voters.
Joint regrouping makes qualified groups from those pending photos into
provisional rivals, sometimes singletons from the same named folder. It
then reassesses the remaining trusted voters against those rivals, withdraws
more, and rebuilds the home core; the changed core can lower other home
scores and trigger further withdrawals. Later restoration requires every
voter to pass a new joint trial. In preview 39, 30 voters were withdrawn
immediately, all with orange or yellow home scores; 28 had singleton groups
as their strongest rivals, 13 of those from the same folder. These were
**diagnostic voter withdrawals and proposed destinations**, not installed
photo moves. Later requalification is another point where trusted votes can
be lost; it does not itself remove Gallery membership.

| Processing step | Trusted named folder: recommended change | General `Various/gallery` |
| --- | --- | --- |
| Source and preparation | **Keep** source bindings, face quality, duplicate, rejection and independent-evidence checks. A photo without a usable score is unresolved, not red. | Keep the same safeguards. |
| Starting ownership and core | **Update:** retain the named parent association and allow eligible green/yellow and qualifying orange photos to contribute to a representative core. Poor quality can prevent a vote without automatically evicting the photo. | No asserted parent: match to existing identities or form candidate groups normally. |
| Same-folder grouping and rivalry | **Skip as a default:** promotion of a same-folder appearance cluster or singleton into an independent identity/rival that can displace its own asserted parent. Preserve the evidence as a tentative subgroup under the parent instead; assess a convincing conflict rather than suppressing it. | Keep ordinary clustering and qualified multi-photo provisional rivals; retain singleton evidence for later matching, but do not create a new singleton Potential. |
| Repeated withdrawal and restoration | **Update/simplify:** do not automatically shrink and rebuild a trusted core merely because its own tentative subgroup wins a margin contest. Reassess genuinely independent strong rivals, unsafe voters and missing evidence; retain a bounded, explainable safety check. | Keep normal rival and regrouping safeguards. |
| Placement and release | **Update:** protect initially green/yellow/orange trusted photos, including non-voters; retain them with the parent and flag conflicts. Assess unprotected red cases under an agreed release rule. | Continue normal match, Review, grouping, naming and release rules, without disturbing protected identities. |
| Later intake and rebase | **Update:** persist the trusted association and initial photo protection across both entry paths; core voting remains separate. The later selected follow-up is audit-only, not automatic settlement movement. | Continue normal intake; honor existing trust and protection. |

**Simplification boundary:** This proposes bypassing the *same-source
independent-rival outcome*, not all rival checks, quality checks or the
ordinary loose-photo path. Retire overlapping trusted-only retry/withdrawal
branches only after a simpler replacement proves equivalent safety and both
entry paths work; no particular legacy code is yet proven safe to delete.
Keep existing flat originals and group metadata for the first experiment;
physical nested folders and group-aware Gallery/actions are a separate,
unfinished layout choice, not a prerequisite for testing core continuity.

**Smallest useful next step:** Compare this parent-first proposal with preview
39 on the same inputs, tracing each retained or removed voter and subgroup,
especially Angelica and Petra. Include a known wrong-person example, a strong
external rival, low-quality or missing-seed cases, protected photos and
repeated-scene images. Check false merges and releases as well as continuity
and unnecessary identities. Then implement accepted behavior consistently in
daily intake and rebase, verify recovery and real Gallery/Review, and repeat
the three requested scenarios. The Katia missing-seed/global-block issue and
actual red routing still need solutions; this proposal does not bypass them.

### Category ladder and waiting singles

The previous policy allowed **1-4 usable photos** for a Potential and used
cast resemblance to distinguish Models from Prospects at five or more.
The [draft policy](../../data/art/likeness-engine-policy.json) now expresses
the selected count ladder, but integration is incomplete. Counts alone
never prove a person is distinct.

**Selected direction:** require **three usable photos** before creating a
new Potential. The user expects Prospects at 5-10 photos and Models at 10+.
These ranges overlap at 10; for implementation, select 3-4 Potential, 5-9
Prospect, 10+ Model by count, retaining cast matching and Review as safety
checks rather than a Model prerequisite.
A single photo can still match an existing identity when usual evidence and
permissions allow, but cannot create its own Potential or become an
independent identity rival.

Put unmatched singles, including photos from sub-minimum pairs, individually
in `Various/review`, visible in the GUI and out of `Various/gallery`. The
user may move them back to intake manually; do not automatically reprocess
all Review holds on later intakes. The later selected exception for unmatched
released trusted-purple photos is in the
[processing contract](likeness-processing-contract.md#latest-precedence-and-ownership).
The user permits a `various` image name; any
rename must preserve stable IDs, content binding, history and avoid collisions.
A waiting candidate is not a voting identity core. Existing protected or
named identities must not be silently migrated.

The
[normal intake discovery](../../tools/art/likeness_library/normal_import.py)
selects `Various/gallery`, while `Various/review` also serves other holds;
the requested disposition and GUI behavior still need end-to-end verification.
Update and validate the policy, classification paths, consumers and canonical
contract together for this selected ladder. Preview the
Most Wanted Sandbox and stop before apply if fragmentation or score conflicts
are significant; otherwise apply the reviewed, bound preview and verify it
for the user's final review. Preserve originals, IDs and recovery evidence.

### Implementation checkpoint

The classifier and pooled planner have initial changes for the selected
ladder and individual sub-minimum Review holds; focused tests passed. A
broader four-module regression ran 495 tests: 18 failures and 4 errors.
Some tests expect the former singleton/pair and cast-based categories, but
the failures also expose a real coupling: trusted-source seed diagnostics
consume the same planner's identity clusters, so removing sub-minimum
clusters also removes two-photo diagnostic seeds. The old trusted-name
destination helper separately still uses a five-photo boundary. Neither
trusted continuity nor these paths are fully integrated or verified.
The regression command was `python -m unittest
tools.art.likeness_library.tests.test_reconciliation
tools.art.likeness_library.tests.test_fresh_rebase_integration
tools.art.likeness_library.tests.test_normal_import
tools.art.likeness_library.tests.test_normal_rebase`, using the processing
virtual environment and repository `tmp` for temporary files.

A subsequent narrow assessment change prevents a provisional rival made
entirely from the same trusted source from displacing its parent when both
source and measurement bindings prove that provenance. Mixed or unbound
groups remain rivals, red home scores are not automatically retained, and
the excluded group's score remains diagnostic evidence. An explicitly
requested diagnostic can now retain a coherent pair as evidence without
forming an identity or granting a vote. A plausible, quality-eligible
trusted Gallery hold with no yellow rival can also be proposed for Gallery
retention without a vote; a focused catalogue test confirms that membership
is excluded from later cores. These changes have focused fixture evidence,
not end-to-end intake/rebase or installed-run acceptance. The old
trusted-admission regression class was reconciled with the new ladder and
passed all 145 tests; the broader four-module suite has not yet been rerun.

The next four-module regression ran 499 tests with one error: an older
fixture still expected a plausible nonvoting Gallery photo in named Review.
The updated fixture passes through selected intake, rebase staging, catalogue
publication and rollback. A subsequent focused run passed 175 tests,
including an actual rebase preview of an ambiguous loose photo routed to
Review. Loose-photo routing is explicitly scoped so diagnostic and released
sources retain their existing safeguards. New post-settle support remains
nonvoting until joint reassessment and is checked against current rivals.

The next broad regression ran 502 tests with one error: an older fixture
expected an ambiguous loose photo to remain in Gallery; its updated Review
expectation passes individually. A persistent manual-intake marker now
distinguishes new waiting singles from older Review holds. A subsequent
205-test focused run passed, including a later rebase and selected named
recovery leaving marked Review photos in place. The routine `bin\check.cmd`
passes using the existing processing environment; isolated quick validator
mutations also pass (19/19). The shared five-module regression then passed
524 tests; two subsequent duplicate-preservation tests and the later-rebase
fixture also passed.

Open integration issues still prevent a Most Wanted apply: new trusted
folders can bind below the three-photo minimum or to the old category
boundary; final categories must follow usable membership. The focused result
does not prove these unfinished paths or an installed library.

An integration experiment confirmed that both selected intake and rebase
currently allow a newly named two-photo folder to be previewed as publishable.
A late final-membership publication gate caught the pair, but the
90-test integration run then had 6 failures and 4 errors: several existing
transaction and rival fixtures use two-photo parents, and larger red-routing
fixtures expose the mismatch between early raw-count binding and the final
retained membership. The experimental gate was removed rather than leaving
those workflows broken; the restored integration suite passed 89 tests.
That experiment was removed; do not treat it as a safety gate.

The newer implementation routes genuinely new named folders with fewer than
three distinct seed-eligible Gallery sources through individual matching in
both selected intake and rebase. A synthetic pair was previewed, published as
two separate manual Review holds, and rolled back in both paths. Existing and
cast identities are excluded from this initial demotion; unresolved same-content
nonvoting copies block publication. New-name categories are provisionally
bound before reference construction using measured seed-eligible counts.
A synthetic ten-photo folder now binds as a Model in both paths. A separate
synthetic 11-photo folder losing two reds retains nine usable Gallery photos:
both paths now replan it as a Prospect using the final membership. Fixture
tests exercised selected publication and rollback and rebase staging,
publication and rollback. A separate four-photo fixture retained only two
for the asserted name: both paths replanned those as individual Review
holds and routed two photos to an independently matching rival. Category
cycles remain publication-blocking. At this checkpoint these were FAST fixture results; later FULL and LEAN
category-change preparation evidence is recorded below.
Rollback can leave an empty destination directory: it must not by itself
prove that an identity already exists. Empty Gallery/Review directories and
empty known derivative shells are treated as new; a directory containing
unresolved other assets blocks binding. The synthetic Model transaction
exercises the empty-directory case in both planning paths.
At this checkpoint the real Most Wanted preview was still outstanding;
preview 41 is recorded below.

An earlier interim continuity check detected initial-core voters lost during
assessment but did not preserve them. The current selected-intake and rebase
paths now keep first-pass independently supported core voters in the working
core through repeated initial assessment. A later weaker re-score is recorded;
a qualifying independent rival, an equal-or-higher yellow rival, or
unavailable rival evidence blocks publication instead of silently moving a
protected voter. This operation-scoped safeguard does not set durable manual
protection flags. First-pass scoring excludes the photo and its duplicate
measurements, but other incoming voters have not yet been individually
cleared; a wrong peer can inflate initial support. Synthetic multi-iteration
tests demonstrate retention and conflict reporting; the separate post-settle
and forced-loss blockers remain. This does not yet prove protection during
later reconstructed intakes, nor establish results for the real Most Wanted
photos.

A synthetic folder exposed a blended-core hazard: two internally similar
pairs that score below orange across groups nevertheless each scored yellow
against the blended core. Both entry paths now block publication and report
the disconnected groups. This is a conservative signal for review, not
proof that the pairs are different people or permission to create identities.

The shared policy, reconciliation, fresh-rebase integration, normal-import
and normal-rebase suite passed 538 tests. The FULL/LEAN native preparation,
publication and rollback fixture also passed after recognizing only empty
known derivative-directory shells left by recovery; nonempty assets still
block ambiguous new-name ownership. `bin\check.cmd`, isolated quick validator
mutations (19/19), Pylance syntax checks, signature compatibility (31 call
sites) and `git diff --check` passed. These checks are fixture and repository
evidence, not by itself a Most Wanted preview or installed-library acceptance.

A real-preparation fixture now exercises a nine-member final Prospect
replanned from an eleven-photo Model candidate in both selected intake and
rebase, under FULL and LEAN. Each path reuses its sealed preparation, applies
the bound preview, checks and rolls back. A separate later-intake fixture
retains all its initially protected voters through subsequent named intake
and every observed fresh-rebase core rebuild, with no selection for release.
The images and face measurements in these fixtures are synthetic; this does
not prove continuity under every conflict or in the real library.

Remaining work includes adverse subsequent core reconstruction and trusted
release behavior. Preserve existing and cast bindings, independently route
sub-minimum members, and keep source, quality, rivalry and publication
safeguards. Replanning must bind all affected reference versions and preview
evidence consistently.

A later fresh-rebase fixture exposed a specific gap: after an initial
three-voter trusted core was published, five synthetic conflicting
supported members shifted the independent home comparison. All three
previously trusted voters then scored red and were selected for release
before the normal rebuilt-core continuity check. This demonstrates a
possible cascade, not that any real photos are wrong.

The fresh selector now fails explicitly if it would release an earlier
catalogue-bound trusted voter, before changing memberships. This is a
conservative stop, not an automatic rival decision or a durable manual
protection flag: it can also stop genuinely unsuitable old voters, and
currently reports an error rather than a complete review preview. The
fixture confirms the stop and that ordinary members without the trusted
vote marker still follow the existing release rule. A second disposable
fixture gives an existing voter trusted provenance: it initially scores
yellow (0.354) and is not selected for fresh release, but settle then
proposes moving it to `Various/review`. A separate settle boundary now
fails explicitly before that move is published; its normal unmarked
counterpart retains the existing release behavior. These are conservative
stops, not a complete automatic trusted-voter continuity solution.
Subsequent requalification and release in the other paths remain unresolved.

The shared five-module suite passed 540 tests after the pre-settle guard,
and the rebase, fresh-rebase integration and fresh-release suites passed
271 tests after the settle guard. The two guard fixtures and ordinary settle
regression also passed together. These tests use synthetic photos and vectors.

### Most Wanted preview 41: stop before apply

The LEAN diagnostic preview `most-wanted-alone-20261130-41` reused the
origin-sealed run-03 preparation, not a fresh image-processing pass. It
accounted for all 275 physical inputs and proposed 275 destinations, but
**publication is blocked**. None of those destinations was installed.
The receipt SHA-256 is
`c9a5d717e52491dc856eadb4151282fc0fb85580d5af2da9dafee1b216c89272`.

- The initial safeguard retained all 154 initially supported voters, with
  no lost voters. Four later assessments nevertheless reported qualifying
  rival conflicts. The disconnected-core guard also flagged two Fia Hadley
  components of four and twelve supported voters. This is a review signal,
  not proof that the components are different people. All four voters in
  Fia's smaller component scored orange against the initial blended home
  core; the larger component included eight green, one yellow and three
  orange voters. This evidence does not establish which photos are correct.
- All four conflicted voters also began orange. At their later conflicting
  assessments, the highest rival led home by approximately 0.126, 0.071,
  0.043 and 0.245 respectively. These are scores from later rebuilt
  references, not a single unchanged comparison or proof of a match.
- Of 273 assessed bound sources, 154 were supported, 112 held and seven
  had rival proposals. A separate, non-publishing grouping diagnostic
  withdrew 28 voters over two passes and restored 20, leaving 146
  diagnostic voters; it proposed six groups of at least three. Neither the
  diagnostic groups nor its voter changes are installed or accepted.
- Katia Duvanti's two inputs did not form an identity. One match-only
  multi-face photo was proposed for individual `Various/review`, with its
  best rival at 0.126. The other was proposed to Lorelei Fletcher Review
  at 0.301 with a 0.005 lead over the runner-up. These scores are not proof
  of identity, and all proposed moves remain provisional while blocked.

The four conflict records, Fia's components and the small-group rival
evidence need further tracing and review before changing these safeguards.
Do not treat the apparent six-group diagnostic as acceptance or apply this
blocked receipt. Later-intake continuity and actual trusted-red routing
remain separate gaps.

The separate `most-wanted-41-core-review` saved-run recap shows the four
conflict comparisons and both Fia components with original and prepared
preview images. The report-only launcher check passed; browser inspection
loaded all 32 component images and all eight conflict images. It does not
change the saved preview, photos or memberships and is not human approval.

The user subsequently approved four rival Review placements: one to Petra
Moss, two to Amara Cross and one to Zara Lane, plus Fia's four-photo
component in Fia's Review. These are decisions for these specific photos,
not authority to split other components or bypass existing protections. The
planner now accepts explicit source-bound Review choices and excludes their
votes before trusted reassessment. Focused fixtures cover selected and rebase
planning, preview replay, staged nonvoting membership and selected apply and
rollback. Preview 41 remains blocked.

A separate `most-wanted-41-planning-labels` report explicitly labels the
54-photo `Various/review` group as a diagnostic alternative, not a planned
move, and labels blocked source-table destinations as provisional. Its
report-only dry run, write and check passed; browser inspection confirmed
the labels. The recap and legacy recap suites passed 98 tests, and
`cmd /c bin\check.cmd` passed. No source memberships were changed.

### Most Wanted preview 43: stop before apply

The new LEAN preview `most-wanted-alone-20261130-43` reused the sealed
run-03 preparation and bound all eight approved choices to verified original
and measurement hashes. It accounted for 275 inputs and 275 provisional
destinations. It remains **publication blocked**; no photos or memberships
were changed. Its receipt SHA-256 is
`a1794a5add325268c9637fa459759489908d1105a9d07a94db42c50ec7678160`.
The generated recap labels the source destinations as provisional, not
actual moves; while blocked, even the eight Review decisions appear as home
Gallery placeholders. Fixture tests cover their intended nonvoting Review
destinations, but those destinations have not been installed.

The separate `most-wanted-43-review-choices` report lists all eight approved
targets apart from the placeholders and labels them as not installed or final.
Its report-only preview, write and check passed. Browser inspection confirmed
the targets and loaded all eight source and eight prepared images after their
rows were exposed; the browser also reported `net::ERR_UNEXPECTED` for a
resource. The recap and legacy recap suites passed 99 tests. This report
change altered a bound implementation module after preview 43, so any future
apply requires a new preview even if the remaining blockers are resolved.

Removing the eight chosen votes eliminated the previously flagged Fia
disconnected components and four prior conflicts. A new protected-voter
conflict appeared for `photo:image_7513772929200646304`, supplied under
Nadia Lora: on later reassessment its Nadia score was 0.229 and its Zara Lane
Review rival scored 0.335. Scores are not proof of identity. The protection
guard preserved the voter but blocked publication; the user has not approved
a Review placement for this photo. The saved conflict is identical to the
last saved protected reassessment, which proposes Zara Review; it is not just
an earlier conflict superseded by a different saved protected reassessment.

The protected set changed from 154 to 144: besides the eight approved
removals, two Zara voters and one Amara voter lost initial support, while
one Fia voter gained it. These are reassessment changes, not actual releases.
Their effect needs resolution against the requested core-continuity policy
before publication. The 143 `settleDidNotSettleCount` diagnostic is also not
evidence that all scores are resolved.

The user subsequently clarified that protected-photo conflicts should be
flagged with rival scores and attributes in the installed Gallery rather
than blocking Sandbox apply, unless a critical process failure is present.
The authorized implementation retains the protected voter and persists
bound historical score or conflict evidence; missing rival evidence, lost voters,
disconnected cores and invalid source bindings remain blockers. This
changes the preview/apply contract and requires a newly bound preview.

In the subsequent independent core-continuity experiment, the fresh preview
again found two disconnected Fia components (4 and 12 supported voters), with
no lost protected voters and four evidenced rival conflicts. For a disposable,
reset-only rebase, disconnected components are now reported for human review
instead of blocking publication; they are not proof of one identity. Missing
conflict evidence, lost voters and invalid bindings remain blockers. This
exception does not change selected intake or non-disposable rebase gating.
A new independently prepared preview is required after this code change.

For the three voters no longer initially supported, the saved assessment
records a Zara home score of 0.078 with no yellow rival for
`photo:image_7508203249073165946`; a Zara home score of 0.325 with a 0.033
lead for `photo:image_7518041842018935791`; and an Amara home score of 0.332
with a 0.155 lead for `photo:image_7519427129727993277`. The latter two have
nonvoting named-Gallery retention evidence, but no final disposition is
publishable in this blocked preview. These comparisons use changed reference
sets; they do not prove identity or establish that a threshold change is safe.

Preview 42 stopped before producing a receipt because a manually transcribed
Zara source digest was one character short. A subsequent preflight stopped
before launching because the preview-41 receipt digest was transcribed
incorrectly. Preview 43 instead bound each choice directly from the verified
source census and checked all eight original bytes.

The final targeted regression rerun passed 101 tests, including the native
FULL/LEAN transaction fixture and selected import and fresh-release suites.
An earlier 451-test run reported two nonexistent requested test modules, a
test import subsequently restored, and a transaction check interrupted by
source edits; the affected actual modules and failures were rerun successfully.
Pylance found no syntax errors in the four changed planner modules, and
`cmd /c bin\check.cmd` and `git diff --check` passed.

### Revised Most Wanted Sandbox trial

The user finished reorganizing `B:\Most Wanted` before this trial. The new
reset-only Universe `most-wanted-revised-20261201` copied and hash-verified
273 source photos, with no previous catalogue, cache, preparation, Review
decisions or run history. The prior 275-photo trial has two Petra-source
photos absent from the revised input: `photo:shot_20261019152155` and
`photo:shot_20261019152320`. The other 273 source hashes match; 33 changed
supplied folder. No missing photo was restored into the user's source.

Fresh LEAN preview and apply `most-wanted-revised-clean-20261201-01` passed;
the installed check verified 273 moves and six viewer products. The applied
recap matched 273 Review records without stale snapshot diagnostics. The
result has 183 Gallery, 30 named Review and 60 Various Review photos. All
148 initially protected voters stayed in their supplied galleries; 24
installed records carry protected-core conflict evidence. Fifty-one of the
273 shared photos changed final person or bucket versus the preceding
independent trial; both the supplied placements and the input population
changed, so this is not a one-variable algorithm comparison.

Frita formed as a Potential with four Gallery and three Review photos. Two
of her four Gallery photos vote in the displayed core; the other two were
held as plausible nonvoting Gallery members during the initial assessment,
not subsequently removed protected voters. Lora formed as a Prospect with
five Gallery photos and a five-photo core. Of the prior Fia split's four
members, two were supplied under Frita and landed in her Gallery; the other
two were supplied under Fia, with one retained there and one routed to
Frita Review. Those placements and scores are evidence for human review,
not identity decisions.

The same 16 Fia Gallery photos have median scores 0.583 to 0.601; their
red count changed from zero to one. The same 25 Petra Gallery photos have
median scores 0.257 to 0.259, with two red in each run. These comparisons
avoid attributing changed Gallery composition to score improvement.
Browser inspection confirmed 14 people and 183 Gallery photos in Overview,
273 photos in Review, loaded Frita/Lora thumbnails, their displayed cores
and a current retained-intake detail; no actions were staged.

Apply emitted 202 report-thumbnail byte-difference diagnostics, preserved
in the run's `apply-console.log` and not certified for future backup
omission. One Various Review photo intentionally lacks head/face framing
because its crop is too small; Review records no derivative diagnostics.
Human identity review and the thumbnail warning investigation remain open.

### Independent core-continuity Sandbox trial

The reset-only Universe `most-wanted-core-continuity-trial2-20261201`
started with 275 SHA-256-verified original photos and no previous catalogue,
cache, preparation, Review decisions or history. Fresh LEAN preview and
apply `core-continuity-clean-20261201-02` used its local cache and a single
preparation worker. Apply and the installed check exited successfully:
275 sources, 275 moves, six viewer products, no duplicate or junk
dispositions. The applied recap matched all 275 Review records without stale
snapshot diagnostics. The 323 affected integration, audit and
reconciliation tests passed.

All 154 initially supported voters remained in their own galleries. Fia's
two disconnected supported components (4 and 12 photos) were retained and
reported for human review, not treated as identity proof. The installed
Review contains 21 protected-core conflict records with saved score evidence.
Browser inspection confirmed representative loaded Petra and Fia thumbnails,
an intake-detail link, the Zara protected-conflict scores, 12 people in
Overview and 275 photos in Review; no actions were staged. The component
evidence is in the preview recap, not the applied recap: its prepared images
load, but its original source links no longer resolve after the photos moved.

Against the prior applied trial, all 29 Petra Gallery photos are the same;
their displayed core grew from 7 to 25, median score from 0.143 to 0.257,
and red scores fell from 15 to 3. Her five previously lowest scores changed
from -0.195, -0.175, -0.134, -0.111 and -0.101 to 0.188, 0.257, 0.324,
0.171 and 0.342, respectively. Scores depend on reference membership and
do not establish identity correctness. Across the library 18 placements
changed; the prior trial's eight explicit Review choices were deliberately
not imported into this independent run. The new result has 182 Gallery,
35 named Review and 58 Various Review photos.

The apply emitted 178 report-thumbnail byte-difference diagnostics; those
assets were not certified for omission from future backups. Their full
console output is preserved alongside the run receipt. One Various Review
photo intentionally lacks head/face framing because its crop is too small;
no derivative diagnostics were recorded in Review. Human review of
identities, Fia's components and thumbnail differences remains open.

### Most Wanted preview 47 and Sandbox apply

The LEAN, disposable, reset-only run `most-wanted-alone-20261130-47` reused
the sealed run-03 preparation. Preview and apply each accounted for all
275 sources and destinations. The installed `normal-rebase --check` passed:
275 moves and six viewer products; no duplicate or junk dispositions.
The eight explicitly approved photos landed in their requested named Review
folders, with nonvoting tentative membership. All 144 initially protected
voters remained; ten retained voters have saved score/conflict evidence.
Settle reported no releases or moves and 55 remaining flags, not 55 resolved
identity decisions. The preview contained 57 individual `Various/review`
placements: 49 lower-scoring or unscored and eight with yellow best scores
that did not have an accepted named Review decision; none had a green best.

Preview 45 exposed a category loop: Freya's fifth candidate scored 0.316,
qualifying for Potential Gallery but not Prospect Gallery. Lower-scoring
trusted-source rival matches now go to the rival's nonvoting Review; green
matches still require the existing admission and protection checks. Preview
46 exposed 30 held decisions whose already permitted named Review destination
was being discarded. Preview 47 honored those existing recommendations
without relaxing Review margins or unavailable-rival guards. The changed
paths passed 307 selected/rebase and reconciliation tests.

The first apply attempt stopped before publication because the default cache
resolved outside Sandbox Working before the general domain was selected.
The retry used the supported explicit Sandbox-local cache path after verifying
both the preview's default cache and that destination were absent; replay
accepted the bound plan. Fix the default-cache resolution before another
default apply. Do not edit the implementation before an installed receipt
check that requires its current hash bindings.

Browser inspection of the installed Photo Review confirmed all eight approved
placements, their nonvoting status and loaded thumbnails. The Nadia/Zara
protected-core conflict showed the historical home and rival scores in Photo
Review and native Gallery. Overview showed 12 people and 173 Gallery photos;
Photo Review showed all 275. A focused Review reload reported no console or
request errors. The apply emitted 168 thumbnail-byte difference diagnostics:
those assets were not certified for omission from future backups. Their
appearance and regeneration differences still need human/technical review.
The UI also describes the Nadia photo as unprotected while showing its
protected intake-core conflict and trusted vote: intake continuity is distinct
from a recorded persistent manual or automatic protection lock. This wording
and future-intake continuity need review; do not imply a durable hard lock.

Documentation assessment, not an exhaustive audit:

- The [processing contract](likeness-processing-contract.md) selects
  3-4 Potential, 5-9 Prospect and 10+ Model. On Dec 2 the current category
  and grouping summary in [likeness.md](likeness.md#folders-and-categories)
  was corrected to match; other sections remain to be reviewed. The
  processing contract retains superseded category and formation examples
  below its precedence notice; review their remaining active references.
- On Dec 2 the [curation foundations](likeness-curation-contract.md#decisions-and-constraints-from-the-discussion)
  were corrected for sub-minimum candidates, explicit Review reintake and
  the Nov 21 Sandbox release status without erasing the scoped history.
- [original-photos.md](original-photos.md) still describes protected holds and
  lost source support as blanket blockers; align it with the bounded retained
  voter/conflict-evidence gate, without weakening missing-evidence safeguards.
- The [reassessment plan](../plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md)
  (archived Dec 16; no further reconciliation needed) contains older singleton-Potential and zero-Various objectives. Reconcile
  active tasks with the newer contract while preserving historical user input.
  The [universe plan](../plans/_archive/superseded-library/2026-11-22-identity-universe-sandbox.md)
  retains earlier blocked-gate descriptions and needs the same status review.
  Subsequent Dec 2 entries in the Universe plan record the new clarification;
  that does not complete the review of older active descriptions.
- The [focused SIMPLE plan](../plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md)
  still presents its earlier singleton-Potential rule as confirmed; the
  [naming](../plans/_archive/superseded-library/2026-10-22-identity-family-naming.md) (archived Dec 16) and
  [layout](../plans/_archive/superseded-library/2026-11-02-library-layout.md) plans also contain older
  named-singleton rules. Review their live tasks against the new contract,
  while preserving dated decisions and experiment results.
- The [numbered phase map](../plans/_archive/superseded-library/likeness_process/README.md) (archived
  Dec 16; history only) describes
  earlier checkpoint and delivery state. Recheck its current summaries and
  related phase sheets against the installed run and current contract, not
  by treating every historical experiment as current policy. A singleton
  photo within an existing identity is not the same as a new singleton
  Potential; do not rewrite those unrelated organization decisions.
- Recheck [project status](../STATUS.md) and the [generated queue](../todo.md)
  against the current run and owners. RA2o owns coordinated reconciliation;
  regenerate the queue from its source rather than editing it or activating
  holding tasks from this assessment.
- The default cache failure, protection-label distinction, 168 thumbnail
  diagnostics, eight yellow Various holds and later intake/rebase continuity
  remain follow-up work. Human identity and visual acceptance are pending;
  this isolated Sandbox result does not authorize Production.

- [ ] Human-review the retained Nadia/Zara conflict and the three unexpected
  initial-support losses; retention and flagging are not identity resolution.
- [x] Verify the eight approved Review placements in the bound preview and
  installed Sandbox; later requalification still needs broader acceptance.
- [ ] Review the remaining eight yellow Various holds and their margins before
  deciding whether any thresholds need revision.
- [x] Apply the bound preview to the authorized Sandbox and inspect the actual
  Gallery, Overview and Review; human identity/visual acceptance is pending.

The earlier preview instruction was to report actual home scores, eligible
green/yellow rivals, dispositions and parent-retention evidence for singles
and pairs. Preview 47 and its installed outcomes are recorded above; retain
that reporting requirement for future runs. The reproduced pair below is
synthetic and does not establish that the real photos are red or unmatched.
Consider further gate tuning only with evidence, without overriding
independent-evidence or protection safeguards.

A focused planner fixture also exposed a separate pair-routing gap: after
ordinary matching, a two-photo group below the formation minimum went directly
to `Various/review`, without the yellow-rival check used for singletons.
The planner now checks each member independently using that existing check,
including rejection and cast-lock exclusions; a qualifying rival receives a
nonvoting Review proposal when its Review is available. The focused formation
class passed 10 tests, and the five-module shared regression passed 527 tests
including the mixed-rejection case. `cmd /c bin\check.cmd` also passed using
the processing environment. This does not fix trusted-name formation or
establish Most Wanted outcomes.

Complexity is a real risk: rebase, admission, named intake and selected
named import contain approximately 5,100, 3,800, 2,900 and 1,250 nonblank
lines respectively. Naming and trusted-reference decisions cross all four.
The old five-photo `unassigned_home` also has other consumers, so deleting
it or bypassing source and rival safeguards is not a safe shortcut. First
finish and test final-membership classification and individual waiting in
both entry paths; then extract shared binding and disposition logic with
behavior-preserving tests and explicitly retire any proven-unused paths.

Do not treat this checkpoint as an accepted run: the later Most Wanted
preview remains blocked and no Sandbox apply has been performed. Resolve and test diagnostic
evidence separately from identity formation, integrate both entry paths, and
re-run the regressions before binding a preview. Preserve the existing
unavailable-reference and publication safeguards.

## What we learned

- The standalone Most Wanted universe starts from 275 supplied photos in 13
  named folders, not the old Sandbox identities. Results below are blocked
  diagnostics, not installed memberships or proof of identity.
- Initial independent assessment withdraws voters that fail quality,
  home/rival or margin gates. Joint regrouping then creates provisional
  rivals, including singletons from the same trusted folder, and repeatedly
  withdraws more voters. Rebuilding the home mean after each withdrawal can
  change other photos' scores; a new red score against a shrunken core is
  not sufficient proof that the photo is erroneous.
- Preview 39 retained 100 diagnostic voters, including 24 Angelica and 13
  Petra, and proposed 22 groups, 15 of them singletons. An attempted margin
  change in preview 40 raised voters to 134 but replaced all 13 Petra voters
  with seven different photos and increased groups to 28. The change was
  removed. Higher totals alone are not continuity or correctness.
- Petra's competing cores contain repeated images from a few scenes. Each
  distinct measurement contributes equally to the rebuilt mean, so repeated
  looks may exert disproportionate influence; the size of that effect is
  not yet measured. Similar appearance does not establish identity.
- Katia lacks an independently eligible seed, which currently blocks the
  joint publication and final red assessment. Unavailable evidence is not
  a red score. No source, catalogue or membership was changed by these
  comparisons. See the [experiment evidence](../plans/_archive/superseded-library/2026-11-22-identity-universe-sandbox.md).

## Direction requested

This earlier summary is retained for context. The Dec 2 target linked at the
top takes precedence where its protection or rebase rules differ.

For a **trusted named folder**, treat the name and majority of its contents
as an assertion of one identity, while allowing occasional errors. Aim to
keep green/yellow photos in that identity's Gallery; consider orange
appearance groups under the same identity when they cannot reasonably stay
in the primary group. Use Review for genuinely uncertain items and consider
release for erroneous red cases under an agreed independent-evidence rule. Minimize
unnecessary Review and new identities, without assuming every input is
correct. The same intent must survive daily intake and rebase.

For **Various/gallery**, retain ordinary matching, clustering and provisional
identity formation. Existing trusted/protected identities and their protected
members must not be fragmented by that processing. A later explicit trust or
protection decision must carry forward. New identities can receive generated
names; surname sharing follows qualified lookalike/family rules and is never
evidence of a match.

These are requested outcomes, not yet complete operational rules. Scores,
Gallery placement, reference voting and authorization to move are separate.

## Where to reassess the flow

| Step | Current behavior or finding | Reconsider for trusted names |
| --- | --- | --- |
| Inventory and preparation | Stable source and measurement bindings, quality and duplicate checks precede matching. | Keep these safeguards; retain an unmeasurable source without calling it red. |
| Seed and initial assessment | A photo is scored against independent home and rival references; eligible orange voters have a special sub-yellow rival gate. | Retain asserted ownership separately from the decision to vote; define green/yellow retention and uncertain orange handling. |
| Joint grouping and refinement | Provisional groups become rivals; repeated withdrawals and mean rebuilds can change scores and replace a core. | Stop same-source candidates from becoming independent identities by default; assess appearance groups and strong outside rivals without assuming either a merge or a split. |
| Restoration, settle and release | Restoration requires a joint safety trial; final trusted-red routing is only simulated. | Ensure later intake and settle cannot undo trusted continuity; specify independently evidenced red routing and lock exceptions before implementation. |
| Naming and publication | Generic groups can become named provisional identities; moves use bound previews and recovery. | Keep trusted subgroups under their parent rather than create independent category identities; preserve ordinary loose-intake naming, explicit protection and recoverable single-source ownership. |

## Current support and gaps

| Area | Present evidence | Gap against requested outcome |
| --- | --- | --- |
| Named intake and rebase | Named-source assessment, persisted trusted-voter evidence, later requalification and protection checks exist; selected intake and SIMPLE rebase have diagnostic paths. | Requalification and joint grouping can still shrink or replace the core. Real trusted-red routing remains diagnostic/simulated; neither path is accepted end to end. |
| Protection | Person and photo protection exist; a protected photo need not vote. Workflow selections have separate safeguards. | A trusted folder is not automatically equivalent to every photo and the person being hard-locked. Current hard locks conflict with automatic release of those same protected photos unless an explicit exception is defined. Cast has separate scoped rebase exceptions; it is not a blanket model for all named inputs. |
| Groups | Stable parent/group/member metadata, original-backed group indexes and some reversible group actions exist. | Current maintained originals are flat; a physical `identity/Groups/...` layout and end-to-end intake/rebase, discovery, Gallery, Review, derivatives, ComfyUI and recovery support are not delivered. Group names or parent links do not themselves protect members or authorize voting. |
| Generic intake and naming | Shared matching, group formation and family-name infrastructure exist. | Verify protected/trusted continuity across later intake, matching, naming and rebase; a similar surname must not merge identities or override a lock. |

See the [processing contract](likeness-processing-contract.md),
[curation contract](likeness-curation-contract.md) and
[group consumer boundary](../plans/_archive/superseded-library/likeness_process/06_groups_viewers_and_actions.md).
Existing contracts distinguish ordinary hard protection from scoped
experimental release; the new intent needs explicit reconciliation rather
than silently changing either.

## Recommended course

1. **Agree the lifecycle first.** Separate trusted provenance, parent
   association, photo/person protection, Gallery/Review location and voting.
   Define who can unlock or release a protected source, what evidence makes a
   red truly erroneous, what happens for a stronger rival or missing seed,
   and which orange photos or groups can vote safely. The user favors
   nonvoting retention when the alternative is unnecessary fragmentation.
   Do not equate no score with red or infer permission to override a lock.
2. **Reassess the flow, not just thresholds.** Trace inventory and
   preparation; seed and independent assessment; iterative withdrawal;
   provisional group/rival authority; restoration and settlement; release,
   naming and publication; then subsequent intake/rebase. Identify each
   rule to retain, change, condition on trusted provenance, or retire, with
   its generic-intake and protection consequences. Test whether subgroup
   representation reduces core switching without hiding strong rival,
   rejection, duplicate, quality or missing-reference evidence.
3. **Choose group storage explicitly.** Compare physical nested folders with
   the existing flat-original, group-index approach against the request for
   Explorer access, one authoritative original, stable IDs, existing paths,
   all consumers, rename/undo and recovery. Do not move photos or add
   duplicate originals until a compatible contract is chosen.
4. **Prove the lifecycle before wider use.** Use labelled correct and
   erroneous cases, repeated-scene variants, ambiguous rivals, protected
   identities/photos and missing references. Measure retained members and
   voters, false merges, false releases, subgroup churn, Review, new
   identities and source conservation; do not optimize a count alone.
   Repeat impacted tests after rule changes, including daily intake and
   rebase parity, subsequent no-op, transactional failure/recovery and
   Gallery/Overview/Review plus image-processing GUI checks.
5. **Resume the requested three scenarios in order:** fresh Most Wanted;
   Most Wanted with Angels/Sisters; then against the full Sandbox. Fresh
   processing and human review remain distinct from reused-preparation
   previews. Keep Production separately authorized.

Existing work remains with IU10/RA2d (rules and acceptance), IU19/IU12
(incremental and rebase), IU16 (named continuity), RA2j (intake), phase 06
and its action/layout owners (groups and consumers), and RA2o (later plan
reconciliation). No task is closed or transferred by this draft. Once the
direction is agreed, update those owners and the canonical contracts rather
than treating this document as a second queue.

## Feedback log: original text

Source: `feedback\_archive\identity-and-matching\protected_and_groupings.md`
(already filed; retained in place). SHA-256:
`ac962bc0359178c7cfc061801ff89f0ab65e718c4fb6458d9e3618f0c1207941`.
The original is ignored locally; this verbatim record preserves its contents.

```text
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
```

### Nov 30 clarification (verbatim)

```text
I think I'd like to go with that approach - but we do also need to handle the cases where there are poor quaility or images that are not good for the identity and keep them from the pool and those would go to review or be released.  Basically, if I didn't group the photos properly - I do want to know that and handle that.  Can this also be handled so that I can take advantage of some automation, it's just that I don't want it so fragmented.  But if I have to lean on keeping lower scoring items in the gallery or fragmented a trusted folder, I would lean on keeping lower ones as long as they aren't part of the core to attract other improper candidates.
```

This clarification is captured here pending transfer to the existing IU10,
RA2d, IU19 and IU12 owners and reconciliation of the canonical contract.
It does not close those tasks or authorize a protected-photo override.

### Nov 30 singleton clarification (verbatim)

```text
One last thing - I no longer want to allow singleton images to form a Potential - I feel like there must be several photos combined to make a Potential.  We should review the rules on that as well - how many photos before something is considered a Model, Prospect or Potential.  We had a ladder for that at one time, but somehow we allowed singletons to form Potentials and I think that's also a mistake.  Can we bundle this in with this change - we'll need to figure out where to keep the singles - maybe they remain in Various/review and are re-processed on each intake to see if they eventually find a group?  Or in Various/Singles ... just somewhere that they are visible in the GUI later but I'd like them out of Various/gallery when the run is done.  I don't want to overcomplicate things - but these two pieces of the flow are causing me the most pain right now on top of fragmentation.
```

Capture with the same reassessment pending transfer to the existing grouping,
classification, intake/rebase and viewer owners. No existing task is closed.

### Nov 30 ladder and application decision (verbatim)

```text
I agree with 3 photos for Potentials to form a minimum identity.  I would expect 5-10 for Prospects and 10+ to be Models.  I thought we had that figured out so we'd move things around into the different categories.  I am fine with Various/Review for the place they land as a non-identity and could be renamed as "various" as the name of the image.  I'd want them to be singles in there and not a combined identity.  For now we can just leave them there and it's up to me to manually move them back if I want them into intake run of any kind.  If we can implement all these pieces, I think we can get to the next phase of testing Most Wanted.  But first we need to lock this down, preview and actually apply the changes so I can do the final review.  But we can stop at preview if we see things are fragmenting somehow or the scores for the identities are wildly showing conflicts of where I put the images manually.
```

The clarification remains captured here pending transfer to the existing
grouping, classification, intake/rebase and viewer owners. No task is closed.

### Single and pair follow-up (verbatim)

```text
For the two photo groups and singles - were they reds and truly don't have any rivals where they might land in review?  I'll want to understand that in the actual preview and run with Most Wanted.  That might be where we adjust gates for review on trusted identities to prevent things from leaving that do not have a rival and are able to form a group on their own.  That's essentially what leads to fragmentation along the way.  So, anything that would have been a single or double potential - should only stay in review if there is no rival grouping that is green or yellow.  If there is, then it should somehow have found a home.  We can focus on that after we get the coding completed and see how the actual run works this time.
```

### Refinement and red retention follow-up (verbatim)

```text
Also, if the refinement and pushing reds out is actually a major cause of fragmentation, we can look to remove that - if that's where the re-scoring of a core happens and we all of a sudden lose things.  Basically, I feel like somewhere in the process - how things were rescored was actually driving fragmentation instead of helping.  If the reds stay where they are at and they do not contribute to the core vote of an identity - that would be much better than fragmenting everything as a result.  So - maybe that's worth evaluating as we work on Most Wanted ahead of the larger tests.  Don't lost track of where you are at - but this may help if it's one thing we're seeing cause issues?  Don't remove it unless this what I am suspecting is actually happening.
```

Preview 39 already establishes a diagnostic withdrawal/re-scoring cascade,
not actual published red moves: 14 first-pass withdrawals changed from
orange/yellow to red against a smaller core. The fresh preview must trace
initial versus post-refinement scores, voter versus Gallery disposition, and
independent rival evidence. Compare nonvoting parent retention against
release when the evidence warrants it; do not remove refinement or change red
routing based solely on a score against a shrunken core.

### Core continuity and release follow-up (verbatim)

```text
So, have you got enough evidence and testing to ensure that what we do by releasing photos isn't shrinking the core to cause more and more photos to be released in subsequent iterations.  Basically, the idea was that we would only release photos that are NOT contributing to the core.  Basically, I think that in the effort to try and clean-up the erronous images we somehow also shrank the core identity and that is not what should happen.  So guards need to be in place to ensure whatever is released truly needs to go to a rival.  Fine tuning how we mange the core, automatically protect the identities, automatically protect the core images and if non-core are there we need to be more cautious about what is released and the impacts.  I am hoping that will help drive to get much closer to what I expect and can then preview and actually see the apply take place.
```

**Remaining gap:** The initial assessment now protects initially supported
core voters while removing unsupported inputs, but that is not proof of
continuity after settle or in a subsequent run. The fresh selector exempts
trusted sources retained in its bound set, and the post-settle check blocks
loss of their support. Later voter requalification can still decline a
previously bound voter; that is a voting change, not by itself a Gallery
removal. Strong conflicting rivals remain a publication blocker rather than
an automatic override of the protected initial core.

Before apply, establish the accepted core and provenance at the appropriate
boundary; ensure release candidates are non-core, have independently bound
strong-rival evidence, and cannot cause cascading core loss through assessment,
settle or subsequent intake. Add multi-iteration tests across selected intake
and rebase, including later reconstruction, weak/missing rivals, poor quality,
explicit protections and genuine wrong-person examples. Preserve the
distinction between durable identity/photo protection flags and automatic
operational safeguards; do not silently override existing manual protection.
Re-run Most Wanted and inspect the per-photo trace before considering apply.

### Intake-scoped automatic protection clarification (verbatim)

```text
With the trusted folders, we need to auto-protect the incoming images and the identity - so that any release rules do not bypass protection ... doesn't mean every photo is auto-protected, only the ones that are high scoring in the core.  That way, we'd stop a cascade due to protection.  A cascade in an unprotected identity and unprotected images could be acceptable.  It's mainly that in the first step we need to ensure that as we form the identity and it's initial core that images are auto-protected to a point where we can't fragment that identity through the refinement.  Again, if there are errant images in the folder - they would not be protected, but all the key images that are making up that identity should be auto-protected during the intake processing.  Does that make sense in how the protection up front should help with refinement, so instead of skipping it - the refinement is really just removing images and putting them to a rival that is clearly much higher scoring?
```

The initial-assessment safeguard is implemented, but the complete direction
is not yet established across settle and later core reconstruction. Keep
placement, voting and protection distinct, and do not equate every incoming
source with a qualified core voter. Verify repeated refinement,
selected/rebase parity and later core reconstruction before apply.

### Review placements and apply priority (verbatim)

```text
Well, a couple of things.  Just finding things where automatic placement was not safe would mean they should end up in Review for the highest scoring identity in those few cases.  So, these are cases where I think it is ok for that one photo to have went to Petra Moss, two to Amara Cross, one back to Zara and 4 for Fia should have been in Fia's review.  Additionally, I think the lead over next rival for many photos is leaving many high scoring greens in the Various/review folder - so I feel like the rules around the leads and what is happening need to be double checked and maybe the lead needs to be less in order for the photos to land in the "most-likely" candidates gallery (with high score) or review (with lower scores).  What do you think about that feedback based on the review of the preview I just did.
```

```text
I see "Review candidate: Various/review (54 photo(s))" in the report - so I was assuming all these would be held in Various/review ... so, ultimately I'd like to get to the actual apply so I can be sure what is accurate.  Maybe I am mis-reading the preview.  Ultimately the final gallery pages will tell me exactly what is happening.
```

```text
Let's fix the issues with the others based on the rules and push forward to the actual apply so I can see what the actual final outcomes will be.  We'll need to address issues in the diagnostics of the preview reports as it's also confusion.  Ideally, I'd see what the actual final predicted and planned moves are with proper terminology so I what will actually go where.  But I am more interested in the actual results of apply at this point and if there are easy things to fix in the preview, that's fine - but for now we need to focus on getting the apply working and not blocked.
```

### Protected conflicts and apply gate clarification (verbatim)

```text
There may be some conflicts that remain with protected photos and as long as those are flagged and I can see the rival scores and the attributes in the final gallery after the apply, then I can make adjustments or we can decide what needs to change either manually or after the fact.  When we get to the next steage, I expect many more conflicts will happen and we'll need to have proper rules in place to handle flagging those things and working through it all - it should not block the apply - unless there is a critical failure in the process.  So, maybe some gates on when apply can happen also need review for what we can and cannot accept prior to an apply.
```

```text
Ultimately - we'll see if we need to adjust rules to address any conflicts, but that automation is what caused so much fragmentation in the past, so for now we're more conservative on automatically moving images out of a trusted gallery and flagging them unless it's so obvious that it doesn't belong.  Protected, means protected based on the new rules.  I will work on edge cases after we get through the actual apply and I can compare if I made a mistake in where I put images into trusted folders to start.  So, this time don't stop until the apply finishes.  After that we'll need to assess all documentation written up around likeness, intake and decisions we have made and things we might have planned that may or will change.
```

### Nov 30 core-refinement follow-up (verbatim)

<!-- markdownlint-disable MD013 -->
```text
Yes, that's the additional refinement scoring rule that I wanted to revisit and potentially skip or remove as that was the primary cause for fragmentation as we keep shrinking the core and dropping good images out instead of leaving them in - and hence things move and shift that initially scored well enough to stay.  So the refinement rules and shrinking the core aren't really what I want in the end.  That's definitely the area we need to adjust and ensure we're not pre-maturely removing items from the core.  At the end of the day, I'm back at a point where I guess I would like to revisit that piece.  It warrants more testing and another preview and apply.  But the shared-core refinement routine IS at the heart of the issue of fragmentation.  It wasn't intentional and the consequence is what you have just provided here.  So, I feel like we need to adjust how that works or just remove the refinement aspects all together for the time being and just audit.  So any rules that are in effect "shrinking" the core after initial formation and taking somewhat legitimate images out is an issue.  I know it should still exclude the outliers (that could likely be someone else) - like negative scores or definite red scores - but maybe it's much too restrictive in what it keeps.  Actually, my visual eyes and your numbers tell me it is causing issues.  So it needs to be fixed one way or another.  We should not be shrinking the core so dramatically during the process.  I think maybe we should include green/yellow and orange as protected and include oranges in the scoring.  It's entirely possible that drawing the lines where we are is part of the problem.
```

<!-- markdownlint-enable MD013 -->

In the applied Most Wanted Gallery, a read-only reconstruction of Petra's
25 eligible photos found one-pass, candidate-excluded scores of green 1,
yellow 10, orange 12 and red 2. A hypothetical non-red cut would retain 23
instead of the displayed seven, but one excluded red was already protected
at intake. This is diagnostic evidence, not authorization to override a
protected voter, assign an identity or adopt a threshold. The 275 original
named-intake inputs survive under the sealed run-03 preparation inputs and
match the applied source receipt; the current Working tree is post-apply.
The user subsequently requested autonomous implementation and a clean
independent Universe run. The selected bounded change retains individually
qualified, content-bound trusted voters during core reconstruction, without
turning them into manual anchors or automatically admitting unqualified
photos. Quality, exclusions and independent-rival evidence remain in effect.
The new Universe is built from the 275 verified original inputs without the
old catalogue, cache, preparation, Review decisions or run history. The
independent trial and its remaining human-review gates are recorded above.

### Revised Most Wanted follow-up (verbatim)

```text
I am going to manually move some folders in the main Most Wanted directory and then want to re-run a fresh and clean rebase with that original placement.  I will split out Fia's 4 conflicting images and then we can see where things land.  I am also going to move a few others around ahead of time as well.  I created a few new identities based on what I think is happening and now I would like to re-run it all again and then compare things and see where they all land now.
```

```text
I am done - it's in the B:\Most Wanted location
```
