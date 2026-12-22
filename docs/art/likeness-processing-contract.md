# Likeness processing contract

**Reconciled:** 2026-11-03; ownership and reading guide updated 2026-12-21.
Approved target rules, not a claim that all acceptance gates have passed.
The fresh trusted rebase was approved Dec 21; daily intake is not yet
accepted. Execution is owned by the
[library spine](../plans/2026-11-05-priority-reset.md) and the held
[likeness open topics](../plans/2026-12-11-likeness-open-topics.md); the
[completed delivery plan](../plans/_archive/completed/2026-12-02-likeness-delivery.md)
holds the L1-L5 history (the earlier [engine acceptance plan](../plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md)
was archived Dec 16); [installed evidence](likeness-sandbox-trial.md) owns the
dated run record; [likeness guide](likeness.md) owns runnable command syntax.
The older phase/example command names below are design illustrations, not
additional shipped CLI contracts. Production remains unapproved.

For the target, see the
[likeness future state](../design/likeness-processing-future-state.md); for
what runs today, the [current state](../design/likeness-processing.md). This
contract remains the authority for selected rules; neither document is an
implementation or acceptance claim.

## Latest precedence and ownership

**Dec 8 reading guide.** Read this contract with the
[current sources and retired concepts](../design/likeness-processing.md#current-sources-and-retired-concepts),
which list the retired concepts not to reintroduce.

- **Implementation status:** the [current state](../design/likeness-processing.md)
  is authoritative. A "not yet implemented" note in a bullet dated before
  Dec 8 may be out of date. **Dec 21:** the Dec 8 C6 decision below is
  implemented: publication writes the photo `protected` flag with
  `protectionProvenance`, and later runs and the viewers read it. Before
  that, the Dec 6 initial green, yellow and
  orange trusted-photo rule kept those photos in their home Gallery as
  voters within a run only. Each trusted photo has one first-pass score of
  record (Dec 7, C1 and C2). Trusted rival matches follow the Dec 9
  green-rival-lead move and two-band flag rule; the Dec 7 rival Review was
  retired with cast-specific admission in L3 (Dec 17).
- **Dec 15, C8:** No appearance subgroup records, family surnames, or
  automatic look-alike associations. An individual photo's `membership`
  owns its person assignment, voting eligibility, and `assignmentEvidence`,
  including entry provenance, rival scores, and protected-core conflicts.
  Remove subgroup navigation and generated reports; keep named identity
  history, explicit photo actions, and the final rival/core diagnostics.
  This does not retire candidate formation or manually authored fictional
  relationships. Old catalogues and receipts are frozen evidence: new builds
  use the current schema, and catalogues with retired fields fail validation
  rather than being silently converted. The recap can still read final
  rival scores and phase counts from the old receipt; it does not render
  retired data. Use the recorded code revision to reproduce legacy output.
- **Superseded older sections:** D2, D3, D6, and the family/group portions
  of D1, D4, D8 and D12 are historical (C8). D10, D11, the "Clean
  sandbox rebase" mode row and the
  [Sandbox rebase operating model](#sandbox-rebase-operating-model) describe
  the old whole-library engine (C16). The "Incremental maintenance" row's
  reprocessing of existing outliers is replaced by the Dec 2 rule that daily
  intake does not sweep existing members. Bullets dated Dec 1 onward and
  later decisions win on any conflict.
- A full reconciliation of this contract's older sections was planned for
  milestone L2 and not completed; the bullets above mark what is superseded.
  Further reconciliation happens when daily intake (IU19) or the
  untrusted-photo flow (LT1) touches a section.

- Dec 6 clarifies **one category-aware color/gate model for placement**,
  not new per-case routing rules. Do not automatically send an initial
  red-but-not-purple trusted photo to Review because it is red. Its named
  Gallery or Review placement follows the applicable category gates and
  scores; lower categories may permit Gallery placement. Review is for a
  genuine conflict or unresolved question, not a default bucket for a
  color that its category may admit. This does not invent a new red
  admission threshold, reference vote or automatic photo protection:
  initial green/yellow/orange protection, strict purple release and
  existing independent-evidence/human safeguards remain separate selected
  facts. Reconcile display colors and the category gates together rather
  than stack exceptions on the legacy thresholds. The user emphasizes
  simplicity and inspecting authorized runs before settling every
  hypothetical adjustment; exact category calibration remains to be proved,
  not selected by this discussion. IU10/RA2d and IU19/IU12 retain that
  design/shared-rule/evidence ownership. This target is **not implemented
  or accepted** and does not authorize a rerun or new gate.
- Dec 6 selects **Held for matching-unusable face evidence**, not every
  reference-ineligible photo. A new trusted arrival that cannot supply
  usable face matching evidence belongs in its identity's Held disposition,
  with the reason visible, unscored and nonvoting. Review remains for
  usable matching evidence with uncertain identity or independent reference
  support. A match-only photo is not automatically Held merely because it
  cannot vote. Preserve bound names, existing protections/cores and source
  history; an unusable score is not red/purple or new score-based protection.
  This selects the semantic boundary, **not an implemented directory
  change or permission to move existing protected/core photos**. Exact
  quality criteria, derivative availability, recovery and layout integration
  remain under IU10/RA2d and IU16/RA2j; shared intake/rebase behavior under
  IU19/IU12 remains unimplemented.
- Dec 6 selects **one independent reference contribution per near-duplicate
  set**, even when its original/prepared bytes differ. Do not let almost
  identical shots validate each other: omit that contribution when scoring
  a member of the set. Preserve each individual photo's identity, source
  history, initial assessment and separately determined protection; one
  contribution does not mean one retained file. The user selects **one
  best-quality usable actual photo** as the contribution, not an averaged
  vector for the set. Quality ranking, deterministic tie handling and the
  near-duplicate criterion remain to be specified and tested.
  The user considers physically placing large repeated sets into Extras
  to make their non-core role simple, but emphasizes understandable results
  and avoiding an overly complex or long-running process. Movement,
  large-set thresholds, directory/derivative layout and performance bounds
  remain **deferred proposals**, not authorization. No small-folder
  self/duplicate-validation exception is selected by noting that smaller
  sets are less problematic. IU10/RA2d own evidence/representation and cost
  proof; IU19/IU12 own shared assessment; IU16/RA2j retain later Extras
  integration. This rule is **not implemented or accepted**.
- Dec 6 reinforces **subtractive, incremental simplification** of the
  existing trusted named-folder path, not adding layers to the reassessment
  loops. Inventory existing routines for safe archival, cohesive rewrite
  or removal, with appearance grouping and family naming explicitly raised
  as retirement candidates. Preserve names, human decisions, historical
  receipts/readers and safeguards; this discussion does not itself retire
  code, change routing or authorize archival/source pruning. IU10/RA2j
  own the behavior/consumer inventory, RA2d proof and RA2o documentation.
  The user wants trusted identities kept intact and points to obviously
  misplaced purple photos as the exception; the later category-gate
  clarification above governs red-but-not-purple placement rather than
  an unconditional Review or reassignment rule.
  **Gallery, Review, Extras and Held** under an identity are concepts to
  implement incrementally, not a big-bang layout change. The user asks to
  discuss unusable-face photos in Held rather than Review. The later
  matching-unusable selection above defines Held's semantic boundary;
  exact quality, protection and derivative/layout details still require
  refinement. Do not silently relocate current holds or invent a usable
  score. IU10/RA2d and IU16/RA2j retain the design/proof and
  structure/integration owners. No runtime change or run is authorized.
- Dec 6 selects **two usable independent reference photos remaining after
  candidate/duplicate exclusion** as the normal minimum for an initial
  trusted home score. For a small trusted named folder with only two usable
  independent photos and no existing valid core, allow each photo to be
  assessed against the other, explicitly identifying the one-reference
  small-folder exception. Keep the named identity protected; a small count
  is not permission to discard its trusted identity association. Initial
  photo protection still follows its independently assessed color, not the
  identity lock or count alone. Identical/duplicate content cannot be the
  other reference, and a singleton cannot score itself; unavailable
  independent evidence stays unscored under the existing unresolved rule.
  Existing valid cores and explicit decisions remain preserved. Independent
  evidence criteria, representative selection, qualified votes and
  convincing conflicts still need refinement and tests; this is **not
  implemented or accepted**. IU10/RA2d and IU19/IU12 retain those owners.
  The user also raises **Extras** for later incremental discussion: many
  similar images in large folders may dominate a core and depress scores
  for other angles/poses (Drakness/Drakniss examples). Investigate reference
  representation, a possible Gallery/Review-level Extras location and its
  944x1104 derivatives, without assuming all Extras vote. This is a
  **deferred concept, not a selected rule**: no extras selection, count cap,
  new directory, source move/prune or derivative change is authorized.
  IU10/RA2d own reference/evaluation discussion; IU16/RA2j retain layout
  and integration questions under the existing owners.
- Dec 8 (L1, C6) selects **one photo protection flag with one meaning**.
  The existing photo `protected` flag is the only photo protection. A
  protected photo stays in its Gallery, is never moved or re-assessed for
  placement automatically, is unprotected only by the user (which records
  the existing `automaticProtectionOverride: disabled` opt-out, so no
  automatic rule re-protects it), and never blocks publication by itself.
  Protection never removes a photo's vote and does not grant one: a
  supported trusted photo votes because it is supported (Dec 6), not
  because it is protected. Rival scores remain evidence and
  stay visible. `protectionProvenance` records which rule set the flag;
  the first automatic rule is trusted named intake (home folder, band, own
  score, run) for initial green, yellow and orange trusted photos; red and
  purple are not protected automatically. A same-content non-voting copy of
  a trusted photo is not protected automatically: only one copy of
  identical bytes may hold protection (fixture-tested Dec 8).
  Further rules (for example green
  on landing) may later set the same flag with their own provenance; none
  is selected yet. The durable trusted-identity marker is the saved person
  `namedIntake` record, which automatic merges and reclaims respect; person
  `protected` remains the user's manual identity lock. The Overview and
  Review viewers must show what is protected and by which rule. The old
  engine's alternative meaning (protected photos excluded from the core
  unless frozen by its recipe; independent-support provenance) is retired
  with this change; removing that engine stays in L5 (C16).
  **C6b implemented and fixture-tested Dec 8:** trusted provenance is bound
  to planned moves, persisted during catalogue publication, and shown in
  Overview and Review; the explicit opt-out is preserved. Installed/Universe
  verification remains an L1 gate. Dec 8 selects publication warnings for
  candidate-level uncertainty: publish safe per-photo outcomes and unrelated
  safe moves, then show the final audit, rather than blocking the whole run.
  Rejection, cast, core and photo-protection rules still forbid unsafe
  per-photo moves; keep an affected photo safely in place or in Review.
  Source/hash/plan integrity and transaction-recovery failures remain hard
  stops. This supersedes the earlier direction to retain the global
  publication block for potential candidate issues.
  **Implemented and fixture-tested Dec 8 (fresh rebase):** trusted hold and
  rival rows are listed in `trustedSourceAssessmentWarnings` and no longer
  block, whether or not the nonmoving audit runs. (Until Dec 18 an
  unformed-folder photo left staged was listed in `unformedNamedSourceWarnings`;
  step 2 below retired that list because nothing is held any more.) A missing or
  duplicate unformed decision, an assessment that leaves a supplied folder
  unsupported, an unsupported protected/workflow/Review photo, a lost or
  conflicting trusted core, and an unresolved formation category remain
  publication blockers. Selected named import keeps its existing gates (see
  the delivery plan's parking list).
- Dec 9 (L1) selects **trusted rival move on a green lead, flag on a
  two-band rival** for Models, Prospects and Potentials trusted folders,
  replacing the Dec 7 rival Review for those two cases only. The rule was
  chosen from the Dec 9
  [run review](../analysis/likeness-runs/2026-12-09-run-review.md) simulation:
  - **Move (A15):** the best rival is green (0.55 or more), leads the
    supplied identity by at least 0.15, beats every other identity by the
    routing margin, and is itself a trusted named folder with a trusted core
    in the same run (not a protected or rejected identity). Since Dec 11 the
    photo's own band must also be at least two bands below green (orange or
    lower, under 0.30), mirroring the B2 gap; a photo still yellow or better
    at home stays and votes there. The superset run showed yellow-at-home
    moves taking same-shoot photos to look-alikes (Gylain Welmont to Nova
    Lane). The photo moves
    to that identity's Gallery, votes there and is protected with
    `trustedNamedIntake` provenance naming the rival as home and recording
    `movedFromFolder`; this overrides initial home protection. A rival that
    is only an existing library folder is never a move target.
  - **Flag (B2):** otherwise, when the best rival's display band is two or
    more bands above the supplied identity's, the photo stays in its
    supplied identity, nonvoting, with `trustedRivalFlag` evidence that the
    Overview and Review show as "Rival conflict".
  - **Everything else is unchanged:** any other decisive rival keeps the
    Dec 7 rule and waits in the rival's Review as a nonvoter. A flagged
    photo, including a purple one, is not released to `Various`.
  - Flagged photos kept home do not count toward the supplied identity's
    category size (as before, when they left for Review).
  - Cast sources and destinations keep the Dec 7 rival Review until the
    Sisters/Angels rules are set.
  - **Dec 10, both paths:** an unflagged purple trusted photo also stays
    nonvoting in its supplied identity, like red, instead of being released
    to `Various`. Selected named import adopted the rebase's two-pass band
    placement the same day; its trusted-red candidate diagnostics, red
    routing preview and red-release staging are retired. On both paths only
    single-face (reference-quality) supported photos join the voting core;
    a match-only photo at orange or better stays home nonvoting.
  **Implemented and fixture-tested Dec 9** in `named_intake` (shared by
  selected intake and rebase), the rebase core build, recovery, staging,
  catalogue validation, schema and both viewers. Universe verification
  remains open.
- Dec 11 selects **unformed named folders stay in place**: a trusted named
  folder with fewer usable photos than the smallest category rule (3) cannot
  use the bands, so its photos no longer go through the old photo matcher
  ("qualified photo match against frozen identity core"), which spread them
  into other identities. Each photo stays staged in `Various/<Name>` with
  `unformedNamedFolder` and a reason naming the usable count, and is listed
  in `unformedNamedSourceWarnings`; this does not block publication. Only
  the in-place stable-ID filename normalization may touch it. The user's
  direction is to carry such folders forward as their own lowest-category
  identity (Potentials now, the L5 bottom category later) with a visible
  border; until that lands they wait in place. If a held photo would be the
  keeper of a duplicate archive, the run stops ("unformed named folder keeps
  a duplicate that would be archived"), because archiving the other copy
  would remove it from its Gallery while the keeper stays staged. Implemented and
  fixture-tested Dec 11 in both rebase and selected named import. The
  hold-in-place outcome was superseded by step 2 (next item).
- Dec 18 implements **unformed named folders form their own nonvoting
  identity** (Dec 11 step 2), fixture-tested on both trusted paths (trusted
  named intake rebase and selected named import):
  - Only a trusted `Various/<Name>` folder qualifies; loose photos never form
    one. The folder still goes through no photo matcher.
  - Placement follows the policy rule `unformedNamedIdentity.category`
    (`Potentials` now; L5 may re-point it). The rule must name a configured
    category that is not Angels, Sisters or Artists and that allows automatic
    Gallery and Review admission.
  - The folder moves as one identity to `<category>/<Name>` (Gallery photos
    to its gallery, Review photos to its review) through the ordinary
    trusted-name publication: binding, moves and a catalogue person with
    `namedIntake`. The person carries
    `unformedNamed: {usablePhotos, minimumUsablePhotos}`, and the run report
    records the same evidence in `unformedNamedSources`, using the final
    policy folder rather than the provisional raw-count category.
    Preview/apply replay compares it.
  - It is nonvoting in this and later runs. Its memberships never have
    `coreUse`, no identity core is built from it, it is no reference, rival
    or admission target, and no A15 move enters or leaves it. Its photos keep
    trusted-folder provenance, not trusted-band protection. It stays out of
    the formation category checks (C4 relabel, `finalNamedFormation`), so a
    count below the category minimum blocks nothing.
  - The Native Gallery, Overview and Review mark it with a red border and
    "Below the formation minimum (N of M usable); nonvoting". Overview and
    Review list it like other members of its category.
  - Upgrade: when a later trusted run for the same name reaches the minimum,
    `unformedNamedUpgrades` records it. The flag is cleared, its existing
    usable members join the trusted voters (`anchorPhotoIds`, published with
    `coreUse`), and the normal count-category rules apply.
  - `unformedNamedSourceBlockers` (missing or duplicate unformed decisions)
    and the duplicate-keeper stop remain fail-closed.
- Both trusted named paths preserve the incoming `z_` person marker
  byte-for-byte, including its history, when the destination Gallery has no
  person marker. Preview binds the marker's hash and destination; publication
  checks the binding and consumes the source marker with the transaction.
  An existing Gallery marker is not overwritten; cast marker handling
  remains separate.
- Dec 17 (user decision) retires **identity-level conflict stops for a new
  trusted named identity**: both the old cast-only check and the Dec 16
  all-category rival screen that replaced it. A trusted folder asserts who
  the person is; rival evidence is handled photo by photo by the trusted
  band rules (A15 move, B2 flag, nonvoting holds) and reported by the final
  audit. Exact-copy, name-collision, occupied-slot, fixed-slot, rejection,
  protection and publication safeguards are unchanged. `NAME=NEW` remains an
  optional explicit assertion that refuses a name or destination already
  held. Gates for untrusted photos are redesigned in L4, not carried over.
- Dec 17 (user option B) retires **cast-only admission**: rebase admission
  places photos into Sisters and Angels under the Models lower rule (orange
  floor, decisive lead, otherwise nonvoting Review), including Models,
  Prospects and Potentials Gallery members moving up on a decisive lead.
  Cast Gallery members stay fixed except by red release or an explicit
  action; their cores are recomputed when members leave. Thresholds may be
  tuned later. Untrusted look-alikes can reach a cast folder until L4
  redesigns intake gates.
- Dec 7 selects **trusted rival matches wait in Review** (Dec 9 replaces it
  for the green-lead move and two-band flag in non-cast folders; see above): a photo supplied
  in a trusted named folder that independently matches another identity
  goes to that identity's Review as a nonvoter, never directly into its
  Gallery, in every category. The rival-or-hold classification is
  unchanged; only the destination bucket changes. Prompted by the MW Angels
  C2 run, where a trusted Nadia Lora photo reached the Angelica Vale Gallery
  on an orange score with a 0.013 lead. Implemented in
  `named_intake.trusted_source_moves`, which selected intake and rebase
  share; installed-verified on the MW Angels Universe Dec 8.
- Dec 6, refining the Dec 2 trusted-arrival rule, selects **identity
  protection immediately when a trusted named folder is bound**. Protect
  that identity against automatic group merges; an eligible arrival may
  still join without unlocking it. An unresolved independent reference
  does not cancel the identity lock or justify inventing photo scores.
  Preserve the selected named Review disposition and existing guards.
  Initial independently scored green, yellow and orange trusted photos
  receive durable photo protection regardless of voting; initial red and
  purple photos do not receive automatic protection under this rule.
  Once protected, skip those photos as reassignment/removal candidates in
  later reassessment phases and subsequent processing; protection remains
  until the user explicitly removes it, not until a later score changes.
  Rival scores and nonmoving audit may still be calculated and displayed.
  This does not authorize new reference votes, removal of existing core
  protection, ignoring rejections, or movement of existing manually
  protected red/purple photos. Voting and reference reliability remain
  separate decisions. The user wants simple rules refined through testing;
  revisiting or removing group merging is deferred, not approved removal.
  IU16 and IU19/IU12 own protection, IU10/RA2d own rule refinement and proof,
  and RA2j owns later-phase integration. This target is **not implemented
  or accepted**; no new run or Production publication is authorized.
- Dec 2, using the user's delegated recommended decisions, selects
  **protected-identity growth**: an otherwise eligible new arrival can join
  a protected identity without unlocking or moving its existing protected
  members or core. A loose arrival does not gain trusted-source protection
  merely by joining; voting is separately qualified. A genuinely trusted
  named arrival follows the same independent initial assessment and
  automatic-protection rules as other trusted photos. Honor photo protection,
  workflow selections, rejections, quality and rival evidence. This applies
  to both entry types; audit remains nonmoving. Reconcile existing generic
  and cast-specific guards without removing unrelated safeguards. This target
  is **not yet implemented or accepted**.
- Dec 2, using the user's delegated recommended decisions, selects local
  recovery for an unresolved trusted reference: keep new unresolved arrivals
  in the named identity's Review, with their trusted association, source
  history and specific reason visible. Existing protected or core photos
  remain in place. Reassess the affected hold when relevant new independent
  trusted evidence becomes available or through an explicit user action;
  process it at most once per intake, and leave it unresolved if evidence is
  still insufficient. This is not a blanket Review retry or permission to
  invent a score, vote or automatic protection. Missing physical Review
  support or conflicting manual decisions must not silently lose photos.
  IU19/IU12 own implementation and recovery tests; this target is **not yet
  implemented or accepted**.
- Dec 2 selects an **audit-only follow-up after grouping**, replacing
  automatic settlement moves in normal daily intake and rebase. It should
  clearly flag potentially problematic scores and stronger rivals in the GUI,
  including conflicts involving protected photos, without moving photos,
  changing protection or changing core membership as an audit action. A
  stronger rival is evidence to review, not automatic permission to move.
  Details of the audit scope, presentation and performance remain to be
  designed and tested. Existing movement logic addressed earlier problems and
  may be useful in separately invoked, occasional "defragmenter" maintenance.
  Assess its purpose and retain needed capability or evidence rather than
  deleting it merely because normal processing no longer uses it. Such a tool
  remains a possibility, not selected work or permission to move photos.
  Rebase remains available, but the desired steady state is reliable daily
  intake without needing routine rebases. This target supersedes older
  automatic-settlement descriptions. Dec 8: rebase settlement became this
  nonmoving final audit (`finalAudit` in plans and receipts). It flags red/orange Gallery members with their best rival
  and never changes a decision, cluster or release binding. This is fixture-tested,
  not installed or accepted. The user corrects an identity by editing the trusted
  source and rerunning a fresh Universe. `identityActions.finalAuditEnabled`
  switches the audit on or off (it replaced `settlePassMaximum` in L2). The GUI
  presentation is **not yet accepted**.
- Dec 2 selects **purple for a score strictly below 0.05**, as the very-low
  subset of red considered for automatic release. A score of exactly 0.05 is
  not purple; an unavailable score is not a color. Purple is not permission
  to override existing manual protection or proof of a correct destination.
  At initial trusted-folder assessment, release a photo into the shared
  matching pool when its reliable independent home score is purple and it
  is unprotected and non-core, without requiring an existing rival. A
  protected photo or existing core remains protected; an unreliable or
  unavailable score follows the unresolved-reference disposition. The
  exact reference-reliability criteria still require design and tests.
  The retired movement-capable settlement used the same strict numeric
  boundary; since Dec 8 settlement only reports and does not implement
  this trusted-release behavior. This target is **not yet
  implemented or accepted**.
- Dec 2 selects a scoped Review retry (superseded Dec 10: trusted purple
  photos are no longer released, so this retry has no trusted input): a released purple photo from a trusted
  folder that has no suitable placement waits in `Various/review`, visibly
  tagged with specific reasons and explanations and its trusted-source
  history. It is automatically reconsidered with the next intake group,
  using the same matcher; if still unresolved, it remains visible for a later
  intake rather than looping within the same run. Preserve IDs, source
  bindings and explicit user decisions. This is not blanket reintake of all
  Review holds or a rule that an unavailable score is purple. Reference
  reliability and retry trigger details remain open. This retry is **not
  yet implemented or accepted**.
- Dec 2 clarifies that **category score gates and color ranges are one and
  the same**: a category's applicable color boundaries are its score gates,
  and decisions and displays should use the same boundaries, rather than
  layering independent category score thresholds over display colors.
  Categories may initially have different ranges; convergence is future work
  and no additional numeric boundaries have been selected. Category-specific
  incoming gates were introduced to avoid unwanted loose `Various/gallery`
  arrivals before trusted folders existed; do not assume their old values or
  purposes are appropriate for trusted sources. Non-score evidence such as
  quality, rival ambiguity and manual protection is a separate question, not
  a second color range; reassess its purpose rather than treating color alone
  as proof of identity.
  The current draft policy has global display bands and separate
  category-specific routing gates, not this unified model. The intended
  behavior, including purple, is **not yet implemented or accepted**; update
  policy, consumers and both paths together, with boundary and parity tests.
- Dec 2 selects the stronger-rival Review outcome for initial matching of
  loose or otherwise movable photos: when a clearly stronger rival cannot
  receive a photo in Gallery but is independently eligible for its Review,
  prefer that Review over a weaker eligible Gallery. If that Review is not
  eligible or available, hold in `Various/review` with the competing evidence
  rather than selecting the weaker Gallery solely on its admission gate.
  Protected photos remain protected, and the later audit does not move them.
  Exact cross-category comparison, clarity and Review eligibility conditions
  still need a consistent, tested rule; this target is **not yet implemented
  or accepted**.
- Dec 2 selects qualified trusted-orange voting: an initially orange trusted
  photo can contribute to the reference core when it has usable, independent
  evidence and no convincing conflict. An orange photo that cannot vote
  remains automatically protected and its nonvoting reason is visible.
  Assess its home score against independent evidence, not itself or a
  duplicate; missing reliable reference evidence is unresolved, not red or
  purple. A later audit does not revoke protection or votes. Reference
  formation, conflict criteria and numerical color boundaries remain open;
  this target applies to both processing types and is **not yet implemented
  or accepted**.
- Dec 2 selects a local unresolved-reference disposition for trusted folders:
  if a reliable independent reference cannot be established, retain the
  affected photos' trusted-name association, show the reason clearly and keep
  them unscored and nonvoting rather than inventing a red or purple score.
  Do not claim score-based auto-protection for unscored photos; preserve
  existing explicit protections and source history. This condition alone
  must not stop unrelated folders from processing. The later local-recovery
  decision above selects intended placement and retry; reference formation
  and recovery implementation remain to be designed and tested. This target
  is **not yet implemented or accepted**.
- Dec 2 selects the initial trusted-reference direction: retain an existing
  valid core for a correctly bound known trusted identity in the target
  library's clean-start baseline; this does not require importing or
  preserving Production or retired-run state. For a new trusted folder, use
  a provisional representative built from usable independent folder photos,
  resisting obvious outliers rather than assuming every photo is correct.
  The user accepts the trusted-folder majority as the practical
  starting assumption for their curated work; similarity alone does not prove
  identity. Score each photo independently of itself and duplicate content,
  record its initial score, and apply the selected trusted protection and
  qualified-voting rules. Do not treat same-folder pose variation as an
  independent rival or repeatedly shrink an accepted core on that basis.
  An unreliable or conflicting reference follows the local unresolved hold
  above; later audit only flags concerns. Representative selection, conflict
  criteria, category boundaries and acceptance tests remain open.
- Dec 2 clarifies the selected simplification target: **daily intake and
  rebase are the two processing types**, using one shared matching and
  comparison engine with the same trusted-folder behavior. They differ in
  their starting populations, not in separate matching implementations.
  Daily intake processes trusted named arrivals and untrusted loose arrivals.
  It does not automatically reprocess all existing unprotected members.
  A rebase retains trusted identities, their current cores and protected
  photos, including protected non-core photos; unprotected non-core photos
  return to the `Various/gallery` intake pool for matching, including any
  unprotected orange, red or purple photos. A different match may change
  placement during that initial reprocessing; the later audit does not move
  photos. The user expects unprotected orange photos normally to arise from
  loose intake, not automatically protected trusted arrivals. Consider
  restricting future reprocessing to red/purple only if measured churn shows
  it is needed; that restriction is not selected now. This describes the
  pool's role and does not require physically moving originals before a
  transaction. Trusted named arrivals with an initial green, yellow or orange
  score receive automatic photo protection against removal regardless of
  voting status; red photos do not receive protection under this rule.
  Trust, protection, Gallery placement and core voting remain distinct.
  Untrusted photos originate from loose `Various/gallery`, selected
  `Various/review` holds, the scoped automatic purple retry described above,
  or eligible released rebase members. This does not authorize blanket
  automatic reintake of all Review holds. Unscored sources
  are not red, and source bindings, manual decisions and protected originals
  remain preserved. Profiles and diagnostic options are not separate
  matching engines. This target supersedes conflicting cast-only initial
  reference descriptions below. The shared-engine and operation-snapshot
  direction was selected Dec 8; implementation and acceptance remain open
  under C7/L1 and C13/L4.
  IU19/IU12 and E4 retain implementation, parity and simplification work in
  the [Universe plan](../plans/_archive/superseded-library/2026-11-22-identity-universe-sandbox.md).
  Production and any destructive operation still require separate authority.
- Dec 8 selects one shared matching engine and an up-front reference build
  for each operation in the clean-start target. Build references once from
  the operation's planned input population before scoring: daily intake uses
  the published target-library cores plus its selected arrivals; fresh
  rebase builds from its full selected source population. New trusted named
  folders get one provisional core from their eligible independent photos.
  Freeze this decision snapshot for one score-and-placement pass; do not
  rebuild or reduce it as candidates are admitted, rejected or moved. After
  all planned moves, refresh core vectors and scores once for every member
  of only those identities whose membership changed. Do not re-place photos
  from this refresh; unrelated identities remain untouched. Then run the
  final audit, which may flag photos (including newly red scores) without
  moving or settling them. Publish the moves and refreshed results together
  only if the transaction succeeds. C7/L1 owns trusted reference alignment;
  C13/L4 owns shared-engine implementation, daily/rebase parity and phase
  timing evidence. Fixture validation is pending; this direction does not
  authorize Production changes or compatibility with Production/retired-run
  behavior. **Implemented and fixture-tested Dec 8 (trusted fresh rebase):**
  admission runs `single_pass`: one frozen snapshot, no mid-pass core
  reduction and no second placement round (`matchingRounds` has one round;
  `referenceRefreshCount` 0). The phase log times the trusted reference
  build and assessment (`trusted-source-assessment-references`) separately
  from `single-pass-admission`. The final audit reports each Gallery
  member's refreshed own score and best rival. A clean start has no prior
  identities, so the affected-identity refresh is exercised by daily intake
  (L4).
- Dec 8 selects an explicit exception for a trusted named folder that cannot
  bind/form a new identity: an individual photo may enter an existing
  identity's Gallery only through ordinary normal admission, with source
  provenance and the rule recorded. This exception does not convert an
  assessed trusted rival into a normal admission, or relax rejection, cast,
  core, photo-protection or publication-block safeguards. The ordinary
  trusted-rival-to-Review rule remains in force for rival proposals.
- Dec 8 selects narrow source-folder cleanup: after successful publication,
  remove an affected `Various/<Name>` folder only if it is empty. Never remove
  source files or a non-empty folder.
- A saved rival notice remains evidence, not an identity decision: keep the
  photo where band placement put it and show the **Rival conflict** (B2) or
  **Moved to green rival** (A15) notice in the final Gallery. The user reviews
  it and may manually adjust the source for a later Universe run. Do not
  automatically move the photo or edit its source from this evidence. Each
  notice lists the five highest identity scores in score order, plus the
  supplied identity as an extra row when it ranks lower; the complete score
  set stays saved. The earlier **Protected core conflict** notice came from
  the legacy trusted route, which the band route replaced in L2; it was
  retired in L3 (Dec 17).
- Dec 1 selects a lower-category routing trial for Models, Prospects and
  Potentials: an eligible orange-or-better match (at least 0.15) can join
  an existing Gallery when its lead over the next eligible identity is
  greater than 0.01. A lead of 0.01 or less goes to identity-associated
  Review, preferring the independently eligible supplied identity when it is
  within that gap, otherwise the highest eligible match. Review does not
  vote. Red matches remain unplaced unless another eligible identity
  qualifies. Missing independent evidence, face-quality failures, rejection,
  explicit protection and other safety guards remain distinct from a red
  score and must not be bypassed. This does not lower Angel or Sister gates
  or authorize Production publication. The current draft policy and shared
  lower-category routing implement this threshold; the
  [248-photo Sandbox run](../plans/_archive/superseded-library/2026-11-22-identity-universe-sandbox.md#fresh-most-wanted-hold-explanations-and-rival-placement)
  applied and checked a subsequent use of it. Cross-path parity, expanded
  inputs, human identity acceptance and Production remain separate gates.
- Nov 30 selects a count-based non-cast identity ladder: at least three
  usable photos to form a new Potential (3-4), Prospect (5-9) or Model
  (10+). At the overlapping ten-photo boundary, Model takes precedence.
  Cast resemblance remains matching/Review evidence, not a prerequisite
  for the Model label; resolve a plausible same-person cast match before
  classification. Count alone does not establish identity. Keep unmatched
  singles and sub-minimum candidates individually in `Various/review`,
  visible without a new identity; the user manually returns them to intake,
  except for the later selected trusted-purple retry above (superseded Dec 10).
  Before that fallback, assess each photo against eligible existing rivals;
  an eligible match can enter the rival's permitted Review without
  voting under the later lower-category routing rule, subject to rejection,
  protection and other existing safeguards.
  Preserve IDs, source history, protection and collision checks.
  Existing protected and named identities are not silently migrated.
  Named inputs assert parent association, but placement, voting and
  protection remain separate. Do not promote a candidate subset from
  that same named source into an independent rival merely to displace the parent;
  retain independent external-rival, quality and red-release safeguards.
  These selected target rules supersede conflicting singleton-Potential
  and cast-resemblance classification descriptions below; implementation
  and Sandbox acceptance are not implied. The
  [reassessment](trusted-identity-grouping-reassessment.md) records the
  source and user-requested preview stop conditions.
- Historically, Nov 21 selected **Sandbox orange/red and unscored member cleanup** across
  identity groupings, prioritizing Sisters and Angels. The user permits
  protected, anchored or workflow-selected low-scoring members to be
  released, with a higher-scoring replacement for a released workflow photo.
  The user also directs that unscored photos not remain in their current
  identity and wants everything scored. These scoped decisions do not alter
  ordinary flows or authorize Production changes. Preserve originals,
  explicit history and identity continuity; never invent a score where
  independent evidence is unavailable. The
  [historical record](../plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-21-red-member-release-planning)
  preserves the exact instructions and applied Sandbox evidence. It does not
  override Dec 2 protection, unresolved-score handling or nonmoving audit.
- Nov 15 clean-test scope is Production -> freshly verified Sandbox `Source`
  -> clean Sandbox `Working`. Current experimental Working is not an input
  overlay, reference population or source of automatic membership decisions.
  Necessary unique originals/manual decisions and compact recovery evidence
  must be accounted for separately before removing obsolete generated
  contents; preservation does not admit them into the test. Production stays
  read-only. Source is immutable for a run and must identify the exact current
  Production snapshot, not an old snapshot merely validated successfully.
  Incoming replacement/version/ID rules remain normal intake requirements;
  they do not justify merging damaged Working output into a fresh rebase.
  The [clean-start procedure and implementation boundary](likeness.md#clean-production-source-refresh-and-working-reset)
  distinguish the required sequence from legacy reset/rebase commands.
- Nov 8 approves individual association rather than whole-group cast Review
  ownership. Candidate groups remain provisional non-cast identities even
  when their normalized centroid resembles a cast; that resemblance remains
  advisory evidence. Eligible individual photos can join through the frozen
  all-category admission gates or move toward a sufficiently stronger rival.
  An automatic Review suggestion is not a manual lock. Reconsideration must
  retain quality, content binding, independent support, rival margins,
  explicit manual protection/anchors/rejections and bounded oscillation
  guards. After the single frozen Gallery-admission pass changes accepted
  evidence, run another bounded membership refinement before naming,
  retaining earlier transition history so admission cannot reset an
  oscillation guard. Do not recursively bootstrap further Gallery admission
  from that same operation. The final continuity/publication guard stays
  authoritative. Do not raise global thresholds or manufacture identity labels to
  recover a desired historical grouping. Preserve competing provisional
  identities without acquiring automatic identity/photo locks from their
  own candidate members. Their leave-one-out scores and reference evidence
  remain visible, but do not certify a manually unconfirmed non-cast
  identity. Explicit manual identity/photo protection and cast-core
  acquisition retain their existing gates. Coherent pose variations may
  stay together, while uncertain
  related-person groups require human acceptance. The sandbox may rebuild
  from verified saved intake; Production publication remains unapproved.
- Nov 3 approves core-only rebase protection with automatically recorded
  per-photo evidence. The [cast decision table](../plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md#nov-3-cast-feedback-after-the-fresh-sandbox-rebase)
  owns category trial minima; engine E13 owns support/quality/manual override
  and transactional acquisition. Slot identity protection must not implicitly
  freeze all Gallery members in this explicitly scoped rebase mode.
  Valid non-cast merges preserve original name/lock lineage through naming
  N14. Non-core cast photos may re-match to cast Review or eligible non-cast
  identities; persistent automatic locks, final-rival audit and convergence
  remain implementation/acceptance work, not claims about the installed
  all-seeds baseline. Ordinary processing and Production permissions are
  unchanged.
- Oct 28 authorizes full sandbox iteration using final recommended prepared
  pixels consistently for Gallery, likeness and ComfyUI. Keep exact originals,
  masks/history and the exact aligned SFace input face with content/model
  binding accessible per photo. Reconstructed pixels remain labelled synthetic;
  using them for matching does not assert recovered identity or automatically
  replace protected anchors. Opt-in `--cast-seeds core` implements the scoped
  low-core experiment: existing core thresholds, protection, identity anchors
  and workflow selections apply; unprotected non-core cast photos can regroup.
  Inspect changed images, actual moves and borderline Review reasons before
  installation. Do not lower thresholds to force zero Review. Production and
  incremental cutover remain separate acceptance gates.
  Pixel-based quality checks must read the same selected image as face
  detection/alignment; original-image coordinates and prepared-image coordinates
  must not be mixed. Source identity/path provenance remains immutable.
- The retained-cast prepared clean-start flow is implemented (`d27098a`,
  `2340157`): inventory, intake-only preparation/check, safe resume into a
  fresh-cache matching preview, reviewed installation and exact undo use the
  existing sandbox launcher. All retained cast images are prepared without
  changing their membership; named/loose Various share the planner, while
  Artists remain preparation-only in their domain. Verified one-to-one
  continuity carries curation/name/family/override decisions; ambiguous,
  missing, unknown or stale inputs hold. No real rebase or production change
  ran at that implementation checkpoint. Real recipe/lineage acceptance and incremental
  production cutover remain open.
  Replacement of already-owned prepared cast outputs is individually inventoried,
  hash-checked and reversible; it is not permission for a broad cast-root reset.
- Prepared natives bypass legacy screenshot cleanup in the maintained
  derivative-rendering/crop path, not in every direct legacy originals caller.
  Keep exact original bytes and actually retained alternatives distinct from
  generated standard derivatives; preparation does not authorize pruning.
  The launchers use the modern CPU runtime documented in the
  [photo-library runtime guide](original-photos.md#python-runtime-and-dependencies);
  historical runtime assumptions are not current setup requirements.
- Historical Oct 25 implementation extended protection acquisition and virtual
  family naming through the existing reconciliation transaction. The working
  policy remains draft: implementing configurable defaults is not production
  calibration or permission to apply them. Person/photo protection, own-core
  evidence and family resemblance remain separate concepts.
- Preserve original/current person-name provenance independently of character
  slots. The historical family-surname overlay is retired (C8); recorded
  names, fixed directories, workflow keys and source files are not changed
  by resemblance.

- Oct 23 foundation work is ordered in the
  [plan index](../plans/README.md#current-library-work-order-oct-23).
  The new [intake plan](../plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md)
  owns implemented sandbox preparation and remaining real acceptance; the
  [cast experiment](../plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md)
  owns configurable seed/retention/release design. Retained-cast preparation
  is delivered; the Oct 28 core-seed experiment is explicitly scoped, not a blanket
  override of D10/D14/D15. Preparation includes retained cast
  images; membership protection does not authorize destructive preprocessing.
  Any release requires an explicit recoverable experiment and exact preview;
  ordinary automation retains its current protections.
- The policy separates evidence, grouping, matching, classification and
  authorization. A cast threshold, display band or action-support count
  never becomes an unrelated candidate-grouping gate.
- Identity protection blocks automation, not applicable explicit manual
  identity actions. Spine IU22 owns the L3 identity-transfer actions; the
  remaining all-category support and the proposed temporary unlock are
  [likeness ideas](../plans/ideas/likeness-and-library.md) since the
  [action](../plans/_archive/superseded-library/2026-10-22-review-actions.md)
  and [layout](../plans/_archive/superseded-library/2026-10-22-gallery-review-layout.md)
  plans were archived Dec 16. Relocking semantics remain undecided.
- Fixed cast slots are separate from recorded names. Protected rename is
  delivered with confirmation, not with the proposed checkbox.
- Catalogue ownership is root-specific: production tracked metadata is
  separate from the sandbox-local `.likeness-library.json`. Never write
  production metadata while inspecting/applying a sandbox action.
- The saved `.3` installed scenario and later `.4` maintenance draft are
  different evidence. Neither is production acceptance. No clean reset
  may silently discard new non-cast rejection/identity decisions.

## Approved direction and constraints

| ID | Decision |
| --- | --- |
| D1 | Use Option A: retain category roots and represent family/lookalike grouping virtually in the people gallery and tracked identity metadata. Do not add physical Families, Twins, or Lookalikes roots. The user wants a reintroduced active `Models/` category alongside Angels, Sisters, Prospects, and Potentials, controlled by the rebaseline classifier and distinguished from legacy Model paths. |
| D2 | Use a shared surname for identities grouped as lookalikes/family while retaining distinct first names. The earlier shared-first-initial preference is not implemented by the Oct 25 draft, which preserves existing first names; new-name preference remains family-plan design/acceptance work. An approved looks-like threshold may automatically associate a group and assign family surnames; naming is never a matching rule. |
| D3 | Apply family naming across cast, Models, Prospects, and potentially Potentials. Reuse a surname only within a threshold-associated or user-associated lookalike group; an unrelated new identity must use an unused surname. Preserve explicit user-approved existing names, including Angelica Vale, without inferring a family link from surname alone. Existing names are candidates, not evidence that people are related. |
| D4 | Names, folder names, and family labels do not influence face matching, identity merges, character-slot assignment, or ComfyUI workflow keys. |
| D5 | Preserve fixed Angel/Sister character-slot paths and each person's recorded `z_<name>.txt` history. Audit incomplete or conflicting records; never overwrite a person's recorded name/history based on a guess. New or renamed non-cast identities may receive threshold-assigned first/last names through the sandbox-tested naming workflow. |
| D6 | Keep family members as separate identities. A validated similarity threshold may automatically associate and name a lookalike group, but that association is organizational evidence—not biological truth or a same-person identity decision. It must be visible, reversible, and excluded from matching inputs. |
| D7 | Artists and historical Model folders/paths must be explicitly traced. A reintroduced active `Models/` category is a distinct-person destination, not permission to ingest every legacy Model path; migrate any legacy source only through an audited, explicit mapping. |
| D8 | Sandbox copies may run the real workflow, including repeatable category resets, moves, and automatic family-name assignment, after verifying isolation from production. The user may iterate on sandbox configs and thresholds without approving each photo assignment. Normal-library changes require an inspectable result, explicit approval, recoverable backup, and focused tests. |
| D9 | Add a likeness rebaseline mode/flag and versioned JSON configuration for classification rules, thresholds, source scopes, and supported grouping options. Validate the config against a schema; do not use executable expressions or arbitrary plugins for the initial POC. |
| D10 | Sandbox iterations may reset only generated Model/Prospect/Potential output directories from the immutable source snapshot. Never delete the source snapshot, production library, Artists, archives, or unrelated sandbox content as part of reset. |
| D11 | **Historical cast-only starting scope, superseded by Dec 2:** Use separate run-scoped matching state: only configured cast roots seed identity references by default; generated categories never become references on the next clean rebase. New clean experiments start an empty run-local embedding cache. An explicit replan may reuse that run's validated measurements; identity references and assignments are always rebuilt. See the latest precedence notice for trusted identities and the separate clean-Universe isolation boundary. |
| D12 | Keep classification stored with stable person identity and reflected in category directory placement. Gallery controls may filter/show/hide family groups or classifications for browsing. An explicit sandbox-config control may enable/disable a class for the next rebase, but must export a validated config and cannot change existing assignments until that sandbox rebase runs. |
| D13 | Use one likeness engine for clean rebase and ongoing incremental processing. Sandbox and production share scoring, decision semantics, and default policy; differences are limited to explicitly configured and versioned sandbox overrides recorded with each run. A full rebase is a recovery/calibration tool, not the normal intake loop after the initial baseline. |
| D14 | Configure category hierarchy/order and category-specific thresholds and action permissions declaratively. Unprotected Potentials and Prospects may merge/split organically with lower configurable thresholds; Models use an intermediate policy with more Review; Angels and Sisters remain conservative and are not automatically stripped of low-scoring photos. Adding a category such as Demons must not require a separate matcher implementation. |
| D15 | Identity Protection blocks automatic changes to Gallery membership, including merge/split and category moves. Incoming candidates may be proposed for separately permitted identity-associated Review without joining the protected core. Photo Protection blocks automatic removal and Review routing of that protected photo but does not force core membership. Workflow-selected photos are automatically photo-protected. Display identity and photo protection distinctly. |
| D16 | After the first sandbox rebase, test incremental organic growth by adding the user's separate batch of 200+ images to the sandbox and running the ordinary likeness process without resetting/rebasing. Also preview the normal likeness process immediately after the rebase and report any proposed changes; do not silently apply them. |
| D17 | The sandbox is a test environment, not the product boundary. A clean-full production rebase of the approved scope is required after acceptance; sandbox-only installation and category-only reclassification are insufficient. |
| D18 | Separate evidence, candidate grouping, identity matching, category assignment, and action authorization. Cast protection and cast-match thresholds must not become candidate-clustering thresholds. A minimum evidence count for an action must not discard valid pair/singleton evidence. |
| D19 | This reference owns the unified engine contract. The focused engine, action, family and layout plans own execution; metadata/manifest/recovery remain shared foundations. Earlier audit-only limits do not override tier-aware automation. |
| D20 | Final recommended prepared pixels are the operational input to Gallery, likeness and ComfyUI. Retain exact originals, processing history/masks, and the exact aligned matching face with content/model binding. Mark synthetic reconstruction explicitly; it is not original identity evidence or permission to replace a protected anchor. |

## Unified processing contract (Oct 21 reconciliation)

This section replaces conflicting earlier design prescriptions in the two
likeness plans. It specifies the target behavior, not a claim that the current
code implements it. Original user discussions remain unchanged in the retired
source records; current constraints and unresolved decisions are retained here.

### One engine; deliberate boundary differences

| Mode | Starting identity references | Candidates | Apply boundary |
| --- | --- | --- | --- |
| Clean sandbox rebase | Source Angels/Sisters only by default; no old non-cast memberships | Flattened selected source photos, plus optional explicitly scoped low-core cast candidates | Verified isolation, immutable snapshot, scoped staging, manifest and rollback; real experimental placements are permitted without per-photo approval |
| Clean production rebase | Same cast-only initialization and accepted algorithm | Approved production source inventory, flattened independently of existing non-cast folders | Fresh verified backup, exact-batch approval, stale-state checks, recoverable installation and verification |
| Incremental maintenance | Frozen established eligible identity cores | Incoming, Review, and policy-eligible affected-identity outliers | Same decision semantics; sandbox experiment authorization or accepted production policy, with preview/audit/backup/undo |

Paths, candidate selection and authorization differ at the boundary. Scoring,
clustering, matching, core rules and category decisions do not fork by mode.
Artist isolation is an explicit source/target constraint, not another matcher;
legacy Model inputs require the audited mapping already required by D7.

### Ordered decision flow

1. **Resolve configuration and inventory.** Validate one effective policy and
   source scope before writes. Record algorithm/version, overrides, exclusions,
   stable IDs, hashes, anchors, protection, and workflow-selected photos.
2. **Measure and freeze evidence.** Use one recorded scoring/centering context
   for the run. Build robust reference cores without Review or excluded
   outliers. A suspected outlier cannot define the core judging itself.
3. **Evaluate existing matches and form candidate groups.** Compare photos
   and groups against eligible references, using separately defined metrics.
   A blocked cast Gallery action does not discard candidate evidence:
   consider cast Review or continue grouping where appropriate. Retain
   coherent pairs and singleton candidates; do not require three photos
   merely to preserve a group.
4. **Resolve against existing and provisional references.** Freeze new
   provisional reference vectors, compare remaining candidates with both
   reference sets, and perform bounded deterministic follow-up. Do not grow
   established cores mid-run, create order-dependent chains, or assign a
   photo repeatedly. Keep ambiguity distinct from a genuine no-match.
5. **Plan tier-aware maintenance.** Evaluate affected identities for coherent
   merges, splits and outliers using both source and destination evidence,
   margins, core safeguards and protection. A low score alone is not a move.
   Preserve individual photo evidence without treating every difference in
   appearance as a distinct person or merging lookalikes by one score.
6. **Classify planned identities.** Resolve plausible same-person/cast cases
   before classifying a distinct person as a Model. Count final eligible
   planned members, not only the seed cluster. Apply category rules after
   follow-up; Review photos never count as active core/Gallery members.
7. **Name and produce one complete action plan.** Preserve source/name history
   and stable identity continuity. Display names do not establish matches.
   Record proposed action, destination/state, supporting
   evidence, applicable rule and authorization separately.
8. **Authorize, stage, apply and verify.** A preview computes the same proposed
   decisions as apply. Draft status prevents unapproved production execution;
   it must not erase proposals or disable the authorized sandbox experiment.
   Verify conservation, conflicts, hashes, protection, history and rollback.
   Publish diagnostics and galleries from actual results.

### States and protection

- **Gallery member:** belongs to an identity; core eligibility is a separate
  decision. Review and hold candidates never strengthen its active core.
- **Identity-associated Review:** a plausible destination exists, but the
  candidate is not an accepted Gallery member. Cast Review admission has a
  separate permission from protected Gallery attachment.
- **Unresolved hold:** the evidence does not select a reliable destination or
  establish a distinct new identity. Preserve group IDs, alternatives and
  provenance. Do not give every held photo a new person name or manufacture
  Review-only identities. Choose and test an explicit recoverable physical
  representation before implementing the installer; the GUI must expose it.
- **New identity:** a coherent distinct-person candidate group meeting the
  category's minimum usable-photo count. Preserve pairs and singles as
  evidence without assigning a new identity before the minimum is met.
- **Protection:** identity protection blocks automatic Gallery changes and
  whole-identity actions; photo/workflow protection blocks automatic movement
  of that photo. Neither makes a low-scoring image mandatory core evidence.
  Anchors, protection and workflow choice remain separate metadata.

### Tier behavior, not a global caution switch

| Tier | Membership and maintenance policy | Core policy |
| --- | --- | --- |
| Unprotected Potentials/Prospects | Allow configured automatic attachment, coherent merge/split and category growth; use selective Review for ambiguity, not blanket manual approval | Orange can contribute; red is excluded. Minimum evidence for destructive outlier actions is independent of forming an identity |
| Models | Intermediate action thresholds/permissions, stronger supporting evidence and more Review than lower tiers | Green/yellow core starting hypothesis; uncertain resemblance cannot establish a distinct Model by itself |
| Angels/Sisters | No routine automatic Gallery stripping or candidate Gallery admission initially; plausible incoming candidates may enter separately permitted Review | User anchors/core control; retained low-score photos need not define identity |
| Explicitly protected identity/photo | Apply the relevant protection regardless of tier | Retention and core membership remain separate |

Configure thresholds and permissions by action and category, including both
ends of a merge. A display color is a visual cue, not authorization or a
universal identity threshold. Adding a category using supported predicates
must not require hardcoded cast/non-cast branches throughout the planner.

### Configuration ownership and threshold separation

The versioned policy owns behavioral parameters: grouping method/threshold,
small-group handling, photo-to-core matching, group-to-core matching,
identity-to-identity merge/split evidence, tier rules, margins, Review
admission, core construction and classification. Workspace configuration
continues to own paths and workflow selections; the catalogue owns identity,
anchor and protection decisions. Compatibility settings/anchor patterns must
be explicitly migrated or resolved with provenance, not silently override the
policy. Conflicting values fail before writes. Algorithm constants may stay
in code; tunable identity/action behavior may not hide in code defaults.

Every effective value must have a defined comparison metric, scope, units,
owner and override provenance. Separate pairwise average-linkage similarity,
photo-to-core similarity, group-to-core similarity, and identity merge
evidence. Equal numeric values do not make those rules interchangeable.
Group size for classification, core viability, independent merge evidence
and permission to move are separate parameters.

The migration must replace the primary routine's separate legacy Review,
sort, singles and rematch decisions with the shared planner before claiming
unification. Preserve launcher compatibility; retain a legacy path only for
a documented distinct operation with explicit scope and regression coverage.
Helpers in a common package alone do not constitute a shared engine.

## Historical Oct 21 investigation: code versus target

The Oct 21 investigation found four coupled failures: the cast-level 0.55
value was independently introduced as a conservative clustering floor
without action-specific validation; the inherited minimum-three gate
discarded pairs; draft execution policy suppressed matching proposals; and
the rebase adapter converted many held photos into new Potential identities.
At that investigation point the ordinary library launcher still executed
legacy decisions, and the merge/split policy evaluator had only test callers. Plans accumulated
historical additions without revising older constraints or completion claims.
These are implementation/design and plan-maintenance failures, not unclear
user goals or a validated reason to keep two engines.

The earlier fragmentation run had 698 Potential folders: 659 single-photo folders
and 502 Review-only folders. Its 1,144 eligible candidate vectors yield the
following **clustering-only** counterfactuals in the saved scoring context:

| Average-linkage threshold | Groups | Singletons | Pairs |
| --- | ---: | ---: | ---: |
| 0.55 | 671 | 508 | 93 |
| 0.40 | 383 | 217 | 80 |
| 0.30 | 217 | 58 | 69 |
| 0.25 | 159 | 25 | 48 |

These counts do not prove identity accuracy. Fewer folders is not acceptance.
A runtime reproduction also showed a perfect two-photo pair becoming two
held candidates under the minimum-three gate. Correct group preservation,
proposal/authorization separation, hold representation and routine wiring
before installing another threshold experiment.

## Calibration starting points (not production approval)

The tracked versioned policy is
[`data/art/likeness-engine-policy.json`](../../data/art/likeness-engine-policy.json),
validated against
[`likeness-engine-policy.schema.json`](../../data/art/_schema/likeness-engine-policy.schema.json).
Its current draft is `draft-2026-10-25.1`, with draft automatic protection and
direct-reference family association enabled for authorized experiments, not
accepted production use. The installed scenario's saved status is `draft`,
version `draft-2026-10-21.3`; the later `.4` and Oct 25 drafts are distinct. The installed
Oct 22 experiment uses 0.25 average-linkage grouping with minimum size one;
it does not reuse the 0.55 cast gate for candidate formation. Runtime settings
now resolve from the policy, and conflicting workspace overrides fail.
The following records the older trial's calibration starting points, not an
inventory of every current draft setting or production approval. In particular,
its disabled family association is historical: the Oct 25 draft implements
conservative direct-reference association and reversible catalogue presentation
names. Earlier shared-initial/new-name proposals are not the shipped algorithm;
family naming was retired in L2 (C8) and the
[family plan](../plans/_archive/superseded-library/2026-10-22-identity-family-naming.md) is archived history.

| Policy area | Draft value | Meaning |
| --- | --- | --- |
| Display bands | Green >=0.55; yellow >=0.30; orange >=0.15; red <0.15 | Preserve the existing gallery color boundaries. |
| Lookalike suggestions in the saved trial | >=0.30; automatic association off in that saved policy | Historical starting point, not today's draft enabled state. Family association never establishes same-person identity. |
| Candidate grouping | Compare 0.25 average linkage, the older baseline, against 0.30/0.40 and recorded 0.55 | Trial values only. Preserve pairs; do not transplant a cast assignment gate. Validate contamination and expression coverage, not folder count alone. |
| Category assignment | Distinct 1-4-photo identities: Potentials; 5+ and cast likeness <0.40: Prospects; 5+ and 0.40-<0.55: Model hypothesis | Apply after same-person resolution and planned-member follow-up. Count alone or crossing 0.55 does not prove identity. |
| Lower-tier photo attachment | Compare the historical 0.40 score / 0.10 margin baseline with labelled alternatives | Separate photo-to-core calibration from grouping; preserve proposed routes when execution is not authorized. Own-core lead applies to a candidate leaving an existing identity, not an unmatched singleton. |
| Cast Review admission | Test 0.30 evidence cue, 0.40 stronger candidate, 0.10 destination margin | Calibrate individual/group evidence separately. Ambiguous matches retain alternatives; blocked Gallery admission does not imply no-match. |
| Cast Gallery admission | Automatic admission disabled initially | Protection is an action permission, not a 0.55 grouping floor. User-staged approval remains available. |
| Identity merge | Historical 0.48 rematch and earlier 0.55 proposal are comparison points, not accepted cutoffs | Calibrate by tier using both identities, margin and independent support. Define independence; multiple near-duplicate shots alone are not independent evidence. |
| Split candidate | Own-core <=0.15, alternative >=0.30, margin >=0.10, at least 2 independent photos | Proposed outlier evidence; automatic split remains disabled by draft status. |
| Model action thresholds | Intermediate between lower-tier and cast permissions; exact values require labelled trials | Do not invent a second global threshold or let the Model classification band authorize a merge. |
| Category protections | Sisters/Angels protected by category; explicit identity/photo and automatic workflow-photo protection | Block Gallery-membership changes, not evidence generation or separately permitted incoming Review. |

The earlier sandbox calibration is evidence only: existing-folder labels are
assumed ground truth, and the saved report conflicts with an older inline
accuracy comment. In particular, the proposed 0.55/0.10 route is not accepted
as an automatic-action threshold until representative gallery examples and
action-specific error targets are reviewed. A clean sandbox run has since
been installed, but remains unaccepted (see the installed evidence); production is unchanged.
The verified pre-run Working backup is
`B:\Sovereign Territories Sandbox\Working\_backup\library-20261021-172221`
(17,582 files; 5,827,811,555 bytes).

## Vocabulary

| Term | Meaning in this plan |
| --- | --- |
| Person identity | One independently tracked person with stable identity and photo history. A folder name is not its stable ID. |
| Character slot | The fixed Angel/Sister directory and workflow identity. It is not interchangeable with the recorded person name. |
| Model | Selected category for a distinct, non-cast person with at least ten usable photos. A cast resemblance is matching/Review evidence, not the Model criterion. |
| Prospect | Selected category for a distinct person with five to nine usable photos; Prospect-to-Prospect families may still be grouped. |
| Potential | Selected category for a distinct person with three or four usable photos; singles and pairs wait without a new identity. |
| Legacy Model path | Existing/historical folder or source using a Model name before this proposal. It is not automatically an active Model identity or an eligible matching source. |
| Family/lookalike group | A human-facing association among distinct person identities; it does not mean biological relation or one identity. |
| Family surname | The shared human-facing surname used only for identities deliberately associated in a family/lookalike group. |
| Suggested association | A score-based candidate shown before the selected threshold is met; it is not yet a family group or a match assignment. |
| Threshold-assigned family | A reversible, score-derived lookalike group with shared-surname naming; it is not a biological claim or a same-person match. |
| Clean rebase | Rebuild selected non-cast memberships from a fixed source inventory and cast-only initial references, in sandbox or approved production. Category-only reclassification is not a clean rebase. |
| Source scope | The exact set of roots, folders, files, and photo statuses eligible to score or route in one run. |
| Rebase configuration | Versioned declarative JSON that defines supported source pools, identity-reference roots, category rules, score thresholds, family grouping, and display behavior. |
| Sandbox source snapshot | Immutable, verified copy of the selected original library inputs from which each sandbox iteration is rebuilt. Generated category outputs are not sources for later clean runs. |
| Incremental self-healing | Ordinary intake that scores new photos against existing identities and updates only affected identities/categories without resetting the library to a source snapshot. |
| Identity Protection | Stable policy blocking automatic Gallery-membership changes and identity merge/split/category actions; incoming Review admission is separately controlled. |
| Photo Protection | Per-photo policy that blocks automatic removal and Review routing but may exclude the photo from trusted/provisional identity-core construction. |

## Sandbox rebase operating model

The following is the enduring target model, including the separately gated
optional cast-release experiment. It is not an executable recipe or a claim
that every proposed source mode is implemented. Today's supported retained-cast,
all-image prepared flow is described above and in the runnable guide; it
supersedes matcher-only raw-source operation as the next acceptance run.

The sandbox is the real-world proof environment. It is allowed to make actual
directory placements and generated identity names inside the sandbox so the
user can inspect the result in Explorer, ComfyUI, and the people gallery.
This replaces a preview-only cycle for primary iteration; reports remain
available as diagnostics, not as the required user interface.

Each rebase run must:

1. Verify the configured sandbox root is distinct from and not nested under
   any production photo, ComfyUI workspace, or repository-controlled source
   root that the run could write to.
2. Verify a manifest/hash inventory for the immutable source snapshot.
   Refuse to run if the snapshot is missing, changed, or contains ambiguous
   identity/photo IDs.
3. Prepare a fresh sandbox working copy from the immutable snapshot for each
   run. Stage source candidates separately from destination roots so existing
   Prospect/Potential folders can be inputs while clean Models/Prospects/
   Potentials folders are outputs. A reset replaces only allowlisted
   generated outputs and per-run identity state; it never recursively erases
   broad roots or touches snapshots, logs, reports, and unrelated files.
4. Rebuild the run's identity references from Angels/Sisters only by default.
   Never seed from the previous run's Models/Prospects/Potentials. Rebuild
   identity centroids/reference indexes from this cast-only set. Start a new
   run-local embedding cache for a new clean experiment. An explicit replan
   may reuse that run's hash-validated measurements; it still rebuilds
   references/memberships and records reuse. Embeddings are not identities.
5. Select the candidate pool by explicit mode: all selected source
   Prospect/Potential photos, optionally plus cast Gallery photos below a
   configured own-core score. Cast anchors and protected photos remain
   excluded unless a separately named override is explicitly implemented and
   enabled. In the optional mode, remove a cast candidate from its sandbox
   source Gallery only when the run assigns it elsewhere; preserve it in its
   original cast location in the immutable snapshot for the next reset.
6. Run the configured category/family rules, write actual directory
   assignments only inside the sandbox, and emit run ID, config version,
   source scope, excluded items/reasons, score evidence, and reversible action
   history. Preserve original photo IDs and source-folder/name history in the
   run manifest; generated family names must be deterministic for the same
   snapshot/config and must not rewrite the immutable source snapshot.
7. Build/refresh the people gallery from the resulting directories and retain
   the prior run's config/report/log metadata so two configurations can be
   compared after each result is inspected. Classification is recorded
   against stable person identity and reflected in the corresponding
   category directory; family membership remains a separate relationship.
8. Run the complete agreed diagnostic suite against each completed sandbox
   result, including library-wide calibration, eligible per-folder consistency,
   and the existing identity-core audit. Record scope, thresholds, exclusions,
   per-photo/per-identity evidence, and elapsed time. Publish machine-readable
   CSVs and a human-readable Markdown report linked from the run manifest.
   Keep diagnostic scores separate from assignment scores; diagnostics do not
   independently trigger moves unless a separately approved rule says so.
9. Feed the saved diagnostic evidence into both gallery views: library-level
   quality/calibration in the overview, key per-person results on both the
   overview card and Review heading, and separately labelled per-photo
   evidence in Review. Do not combine distinct diagnostics into an unexplained
   single score.

Use the existing sandbox launcher and the runnable guide for exact supported
syntax. Earlier `rebaseline --sandbox-root ... --reset-generated` and
`--include-low-cast-candidates` sketches were design illustrations, not shipped
interfaces. Optional cast release still requires explicit policy/source
selection, cutoff and anchor/protection decisions recorded with the experiment;
the implemented prepared flow retains cast membership. Production roots must
be rejected by the sandbox apply path; a later production operation uses the
separate approved manifest and verified-backup workflow.

The first config schema should support named classes with stable IDs, display
names, output category roots, priority, usable-photo bounds, permitted
comparison types/targets, score and margin bounds, same-person precedence,
family-name policy, enabled/disabled state, and explicit fallback behavior.
Expose the existing likeness tuning values that affect outcomes—individual
assignment, margin, cluster distance/minimum size, cast-lookalike/category
thresholds, rematch/single handling, and any new group-to-group parameters—
as validated config values. Every run records the complete effective config.
Add classes through validated data when they fit supported rule types. A new
comparison algorithm or unsupported predicate still requires code and tests.
The GUI's view toggles filter presentation only. A separate explicit
sandbox-config action may export a changed class-enabled state for the next
rebase; it must not silently edit identity decisions or existing directory
placements.

## Acceptance and safety criteria

- No Artist or legacy Model photo enters identity matching through an
  unbounded or accidental parent-folder scan.
- Every run records exact sources, exclusions, configuration, and report
  version; repeated runs on the same snapshot are deterministic.
- Production thresholds remain unchanged until labelled results meet
  approved action-specific criteria. Sandbox configs may vary all supported
  scoring parameters between clean runs; record each effective config.
- A family association never implies a same-person merge; names never feed
  matching; family links target stable identities, not mutable folders.
- Missing or conflicting `z_` names are surfaced for user resolution, never
  guessed. Name changes preserve prior history and do not change character
  slots or workflow keys.
- Review is an explicit routing destination and is excluded from trusted
  identity cores. Review is selective, not a catch-all for all uncertainty.
- Preserve valid pairs and singleton evidence; do not use an action-support
  minimum to break them apart. Unresolved holds do not manufacture identities.
- Assert that grouping and cast thresholds can change independently. A
  protected cast destination must not change unrelated candidate formation.
- Validate photo attachment, pair formation, group classification, whole-person
  merge/split and family association separately; passing one is not evidence
  that the others are safe. Same-shoot support is not automatically independent.
- Compare preview and apply decisions under the same evidence/configuration.
  Every denied execution still has its qualified proposal and denial reason.
- A Model band, display color or family association never authorizes membership.
- Require full-path tests through the ordinary launcher and actual sandbox
  incremental growth before accepting production execution; isolated policy
  unit tests and draft-gated zero-move reports are insufficient.
- All bulk photo/name changes require an inspectable manifest, verified
  backup, explicit user approval, stale-state checks, audit log, and undo
  when applied to the normal library. Sandbox runs instead require verified
  isolation, a protected immutable source snapshot, a scoped reset allowlist,
  per-run logs, and repeatable restore; they may make real changes without
  per-photo approval.
- Any feature sunset has a verified replacement, caller/launcher audit,
  migration plan where needed, and tests for retained behavior.

## Decisions still needed

| ID | Question | Owner |
| --- | --- | --- |
| Q1 | Does the trial Model group-to-cast band [0.40, 0.55) distinguish labelled distinct lookalikes from unresolved same-person cases? Calibrate this separately from candidate clustering and action permissions. | either |
| Q2 | What action-specific precision/recall and maximum Review-volume targets are acceptable for same-person assignment and Review routing? | you |
| Q3 | Which existing Model paths are historical inputs versus reusable active Model people, and how should each be migrated? | either |
| Q4 | Should Potentials receive automatic family names before reaching five usable photos, or only show likeness/family candidates until classified? | you |
| Q5 | Which missing/incomplete `z_` first/last names can be recovered from source history, and which need a new user-provided name? | you |
