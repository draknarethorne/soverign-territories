# Likeness delivery: one simple path

**Status:** supporting delivery plan; implementation and acceptance are open.
**Dec 4:** its new-tool approach (steps 2-3 and the cutover below) is
withdrawn; the work now follows the
[future state](../design/likeness-processing-future-state.md#direction-simplify-the-existing-path)
by incrementally simplifying the existing path. This plan awaits rewrite.
The [execution spine](2026-11-05-priority-reset.md#execution-spine) remains
the only active queue. This document orders the selected likeness work; it
does not create new task IDs, independently activate holding work, authorize
Production, or claim that the new engine already exists.

## Finish line

Daily intake and rebase use one shared decision engine. They differ in the
photos they start with, not the matching and trusted-folder rules. Trusted
names, existing cores and protected photos stay; qualified arrivals can
grow protected identities. Category colors are the score gates. Grouping
finishes with a visible, nonmoving audit. The
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership)
owns the selected rules and their exact exceptions; the
[likeness design](../design/likeness-processing.md) explains the complete
flow and its unresolved decisions.

Deliver the complete flow in Sandbox, with durable protection, understandable
Review reasons, conserved original photos, working Gallery/Overview/Review,
and user identity and crop review. A passing fixture, preview or apply is not
the same as installed verification or human acceptance.

## Five steps

### 1. Freeze the focused design

**Owners:** RA2d, IU10, IU19/IU12; RA2o for documentation.

- Complete the [likeness design](../design/likeness-processing.md): the full
  flow, inputs, outputs, color/gate table, protection, voting, Review and
  audit. Link it from the canonical contract rather than maintaining
  competing rule copies.
- Use its named new `likeness-pipeline` tool and package, typed decision
  boundary, dependency audit and explicit cutover; do not design a wrapper
  around either old orchestrator. Names and interfaces are proposed, not
  yet runnable; freeze unresolved behavior before implementation.
- Resolve reference reliability, category boundaries, rival comparison and
  Review eligibility using existing evidence and bounded tests. Purple is
  strictly below 0.05; the other proposed ranges in the
  [discussion draft](../art/trusted-identity-grouping-reassessment.md#dec-2-category-color-proposal)
  are not calibrated or approved. Include the selected local unresolved
  hold/recovery and purple retry; check that each exception is necessary
  rather than silently adding more.
- Disposition the preserved request for trusted appearance groups and
  their representation, plus family/surname interaction, without assuming
  nested photo folders or adding new naming thresholds. Coordinate existing
  naming and viewer owners; preserve one authoritative original.
- Document representative decisions and expected outcomes for trusted
  photos, loose arrivals, a stronger rival, a missing reference, manual
  protection and rebase. Preserve source, workflow and rejection decisions.

**Exit:** one coherent, testable design and explicit remaining evidence or
decision gates. An unresolved score is not a fabricated color or a reason
to block unrelated trusted folders.

### 2. Build the shared decision engine

**Owners:** IU19/IU12, with the selected likeness slice of E4 and RA2j.

- Build the new `tools\art\likeness_pipeline\` package and its single shared
  decision engine, not another round of exceptions inside old orchestration.
  Reuse or extract individually audited infrastructure only when its
  transitive imports and behavior preserve the design; no legacy decision
  engine, callback or fallback is allowed on the new normal path.
- Cover the complete decision lifecycle: assess trusted inputs, record
  protection and voting independently, match eligible candidates, place or
  hold with reasons, and produce audit flags without audit moves. Preserve
  durable IDs, original bytes, provenance and explicit human decisions.
- Inventory direct and indirect legacy callers, tests, viewers, receipt/hash
  dependencies and recovery paths using the design's disposition matrix.
  Define boundary tests and identify any still-needed maintenance separately;
  do not remove source-integrity, transaction or recovery safeguards.

**Exit:** the new engine implements the complete selected contract with
focused and dependency-boundary tests; no partial engine is presented as
the finished flow. Supporting preparation and publication are reused only
where audited, not preserved or rewritten for their own sake.

### 3. Connect intake and rebase

**Owners:** IU19/IU12, IU16 and RA2j; IU14 for Review/rival cases.

- Make the new tool's intake and rebase modes call the same decisions.
  Daily intake does not sweep existing members; rebase retains cores and
  protected photos and returns eligible unprotected non-core members to
  matching. Do not route either mode through a legacy entry point.
- Preserve the scoped trusted-purple retry and the selected local unresolved
  recovery; do not retry all Review holds. Honor explicit protection,
  rejections, workflow selections and identity bindings in both paths.
- Bind preview to apply and integrate audited transaction, recovery and
  viewer contracts. Prove the normal path cannot directly or indirectly
  execute legacy routing or settlement. Test conservation and migration of
  IDs, originals, protections, rejections, selections and historical state.

**Exit:** parity and failure-path tests exercise both real entry points,
including protected destinations, protected sources, missing evidence, rival
ambiguity, retry scope and no audit moves. Keep FULL/LEAN recovery guarantees
distinct from any explicitly disposable reset-only Sandbox mode.

### 4. Prove the complete contract

**Owners:** RA2d, IU19/IU12, IU14 and RA2j; E4 for legacy decisions.

- Test scores just below, at and above each selected color boundary, including
  0.05; candidate-independent references and duplicates; qualified and
  nonvoting orange; trusted-photo protection and protected-identity growth.
- Exercise wrong-person and pose variants, close and stronger rivals,
  unscored/local holds, scoped retries and repeat behavior. Verify that audit
  can flag protected conflicts without moving photos or changing locks/votes.
- Use leakage-safe evidence and agreed recovery, false-merge, contamination
  and churn bounds under RA2d. Compare earlier results as evidence, not as
  identity truth or an obligation to reproduce legacy placements.

**Exit:** focused and integrated tests pass, decisions are traceable, and
remaining unmeasured or human-only outcomes are explicit. Do not tune a
new exception to make a single fixture or run look better.

### 5. Deliver and inspect Sandbox

**Owners:** IU19/IU12 and RA2j for the run; RA2d and the user for identity
and crop review; RA2o for documentation and retirement.

- Bind the completed implementation, policy, inputs and profile to a new
  plan. Reuse the preserved same-Universe preparation only if its source
  and recipe bindings still match; a new independent Universe must not
  inherit metadata from earlier attempts. Use the supported preview/apply
  and check path within the separately authorized Sandbox scope.
- Verify installed checks, unique photo IDs and original hashes; inspect the
  actual Gallery, Overview and Review with loaded thumbnails and reasons.
  Record run/profile/code/policy IDs, failures and limitations; the user
  separately reviews identity and crop quality.
- Complete the design's caller-by-caller cutover: after verified acceptance
  and applicable authorization, retire old normal launchers and decision
  routes, update help/menu/runbooks, and preserve or migrate old receipt
  checks, recovery, independent utilities and evidence first. Remove obsolete
  code only after its remaining consumers and hash bindings are resolved.
  Assess movement-capable settlement separately; normal processing remains
  audit-only.

**Exit:** installed and browser evidence is verified, human review and
remaining exceptions are recorded, and superseded routes cannot silently
reappear. Production publication, destructive cleanup and commit/push
remain separate permissions.

## Staying on track

- Start at step 1; steps 2-5 are one delivery, not permission to stop after
  a partial implementation. Existing spine task IDs stay open until their
  own exact exits are met.
- One canonical rule and one shared implementation for each decision. A
  new case first gets a failing example and an explicit disposition; do not
  add a new gate, numeric threshold, retry or parallel engine just to make
  a preview pass. Use the user's delegated recommendations within the
  agreed flow; escalate choices outside that authority or changes to
  protected data and human acceptance.
- Review current other-machine work and dirty changes before editing shared
  files; preserve existing receipts, source photos and concurrent edits.
  A stopped preview is not an accepted result.
- Do not create another active queue. The spine retains executable owners;
  this plan supplies their order and acceptance, the design explains the
  system, and the processing contract owns selected rules.

## Older documents and retirement

| Document | Role now | Why it remains |
| --- | --- | --- |
| [Universe plan](2026-11-22-identity-universe-sandbox.md) | Historical evidence, exact feedback and deferred experiment ownership | IU18, IU20/IU21 and universe experiments still have open work; the interrupted and installed run evidence must remain traceable. |
| [Earlier reassessment](2026-11-09-likeness-process-reassessment.md) and [phase sheets](likeness_process/README.md) | Prior Q&A, evidence and supporting history, not a competing delivery sequence | They retain other owners, untransferred requirements and experiment evidence. Apply later selected rules on conflict. |
| [Art tools structure](2026-10-20-art-tools-structure.md) | E4 and broader tooling backlog | E4 and other extraction tasks remain open beyond this likeness slice. |

The former [scope-test](_archive/superseded-library/2026-11-12-member-refinement-scope-test.md)
and [SIMPLE-review](_archive/superseded-library/2026-11-16-simple-review-and-tuning.md)
documents are historical records, not parallel current plans. Their surviving
work remains in existing owners:
RA2j for profile integration, transaction/recovery, safe experimental
isolation and later utility/dormant-code classification; RA2d for independent
evaluation and human acceptance; RA2b/RA2c and OST4-OST7 for separately
gated experimental evidence; T29/T30 for comparable performance; and RA2o
for documentation reconciliation. Scoped red/orange override runs and
old release/settlement instructions are not current normal-flow rules.
Preserve their raw requests, receipts and links; moving the records does not
complete their surviving work.

RA2o continues to inventory each remaining candidate, transfer every live
request and owner, retain source/evidence, fix incoming links and generated
readers, and follow the [archive guide](../guidelines/ARCHIVE-GUIDE.md)
before an individual move. An archive is history, not deletion or
completion.

### New tool and cutover coverage

The user's requests below were covered by the tool boundary and cutover
design, withdrawn on Dec 4 (preserved in Git history of
`docs/design/likeness-processing.md`):
IU19/IU12 and the likeness slice of E4 build the new named tool and shared
engine in steps 2-3; RA2j owns transactions, recovery and old-route cutover;
RA2d/IU14 own decision and acceptance evidence; RA2o owns documentation and
retirement reconciliation in step 5. The matrix explicitly distinguishes
replaced decisions from audited support, unrelated utilities, historical
receipts and possible separate maintenance. None of these tasks is complete
merely because this design is written.

### Dec 2 cleanup progress and remaining scope

- Archived the obsolete CLI proposal and the scope-test and SIMPLE-review
  sequences. Their owners are recorded above and in the
  [archive index](_archive/README.md).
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
  [discussion draft](../art/trusted-identity-grouping-reassessment.md#feedback-log-original-text);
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
