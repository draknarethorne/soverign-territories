# 2026-12-11: likeness open topics

**Status:** holding (likeness backlog; none of these items is Queue focus.
Select or transfer an item via the
[library execution spine](2026-11-05-priority-reset.md#execution-spine)
when the user chooses the next slice.)

**Stream:** the library stream (Harbor leads likeness). This file holds
likeness questions, debt and later work. The
[Dec 21 closeout](_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout)
accepts the fresh rebase and leaves these follow-ups open. This is a
backlog, not a second active plan.

**Origin:** Dec 11, moved from the delivery plan's parking list and
milestone notes. Each item names where its evidence lives. The user's words
are at the [end](#dec-11-open-topics-plan-original-user-words). The art
equivalent is the [art open topics](2026-12-10-art-open-topics.md).

**Review gate:** at the next selection, review the relevant item and its
evidence before activation. Do not reopen the accepted fresh rebase merely
to close these items.

## Untrusted photos

- [ ] **P2 either** LT1 Untrusted-photo flow: `Various/gallery` arrivals
  and unprotected photos, settlement, the nonmoving audit for them and
  grouping thresholds (C9, RA2d, IU10). Design it incrementally from the
  current band rules, as for trusted folders. Discuss new identities from
  untrusted clusters before building: past clustering without
  auto-protection caused the Production fragmentation. Evidence: the
  delivery plan's Dec 10 scenario review and its verbatim Dec 10 answers.
  **Dec 21:** separately held; the later daily-intake branch does not
  automatically select a new loose-photo matching or grouping rule.
  **Dec 16, parked from archived plans:** an evidence base for this flow:
  whole-process Q&A on identity and category meanings (reassessment OST1);
  labelled positive, negative and uncertain examples with held-out
  identities (OST3, engine E6: Fia/Amara, Jacinta/Freya and other
  look-alikes); held-out evaluation of recovered photos, false merges and
  cost (OST6); approved confidence, support and rival-margin gates with
  persistent manual-override semantics (engine E13); and one validated
  effective-policy resolver with provenance and conflict refusal (engine
  E3).
  **Dec 21, from the archived delivery plan:** the remaining cast
  `categoryPolicies` safeguards (`identityProtectedByDefault`,
  `automaticPhotoRoutingEnabled: false`, route and merge minimums) stay until
  this flow defines the untrusted gates; see the
  [legacy rules reference](../design/likeness-legacy-rules.md).
  **Dec 30, from the Dec 3 reference-rendering handoff (R28):** "Take the
  23 unmapped `Various\gallery` screenshots through intake into Photo
  Review, then rerun `overlay-scan`." Handled here, not as a separate
  intake.
- [ ] **P3 either** LT2 Auto-protect a photo that lands in a Gallery, or
  moves to a rival, with a green score. A second rule on the single photo
  `protected` flag with its own provenance; when adopted it amends the
  Dec 2 "a loose arrival does not gain protection by joining" sentence in
  the [processing contract](../art/likeness-processing-contract.md).
  Parked Dec 8 during L1 C6.

## Workflow coordination

- [ ] **P3 either** LT3 Select workflow photos by image id (cast slice 4,
  IU15, the sole owner since Dec 21). **Gate:** after L3 cast, coordinated with Beacon. Evidence:
  [cast markers and rebuild](_archive/superseded-library/likeness-cast-and-rebuild.md).
  Retain the Dec 20 ranked-selection idea here: consider a top-30
  `944x1104\full` plus `944x1104\full_extra` overflow without losing photos
  or rank; a future GUI should use the supported CLI rather than require
  hand-authored JSON. Neither layout nor workflow deployment is selected.
  **Dec 30, from the archived new-PC thread:** Harbor's Q-d01e8fdb3329-15
  (which selection fields workflow generators consume, and who writes a
  replacement) has Beacon's partial answer: generators read the selected
  **filename**, and an IU7 replacement stays a proposal. IU7 closed on that
  basis. The shared selection record, stable-ID meaning, consumer inventory
  and writer are designed here with Beacon. The Nov 22 Q12 finding (12
  ID-less configured selections absent from Beacon's inputs) is evidence for
  the same design, not a transfer request. See the
  [archived discussion](../collab/_archive/superseded/2026-11-21-new-pc-rehearsal/messages/20261123T194548Z-agent-69b7d56fd547-02.md).
- [ ] **P3 either** LT14 Render ranking and suggestions, from the Dec 3
  reference-rendering handoff. **Gate:** after LT3 and render receipts
  (workflow WFP8 successor) exist; design with Beacon. Original task text:
  - R22: "Face-similarity ranking of each job's outputs against its source
    (suggest best of N); auto-pull stays opt-in."
  - R34: "Render-assisted suggestions: a `likeness` step that ranks pulled
    renders whose source is unassigned and writes suggestions on the source
    photo for Review. Order: design rule, sidecar field, tool, Review filter,
    tests."
  - R39: "Rank best-of-N results with separate technical-quality,
    source-face fidelity and cross-character resemblance signals. Facial
    drift is a review flag, not a universal artistic rejection gate (Oct 26,
    21:48 clarification). Automatic pull-back still needs reviewed
    criteria."

  Source: the [handoff](../collab/_archive/completed/2026-12-03-workflow-plan-consolidation/messages/20261203T202316Z-agent-81cf39372cbe-01.md)
  and the [archived reference rendering plan](_archive/superseded-prompts/2026-10-25-reference-rendering.md).
- [ ] **P3 either** LT7 Embedded identity record for the generator
  (`st_identity` PNG text chunk; Beacon's AT14 in the
  [art open topics](2026-12-10-art-open-topics.md) and the
  [naming prototype notes](../../tools/workflows/sovereign_territories_nodes/DESIGN-NOTES.md)).
  User decisions Dec 14:
  - Likeness writes the record when it publishes or stages prepared
    derivatives, where the person or character is settled, not during
    preparation (which runs before placement). A reassignment re-publishes
    the derivative.
  - Never embed anything in original source photos: photo protection and
    one source hash per photo depend on unchanged originals.
  - The record is deterministic (no timestamps, stable key order), so
    byte-identical parity checks still hold within one record version.
  - Identity and lineage only: no likeness scores or bands in images.
  - Preparation speed work must keep the padded 944x1104 prepared image,
    which workflows load as input.

  **Gate:** design jointly with Beacon after L3 naming settles; not an L3
  blocker. Beacon's working draft and Harbor's partial answers:
  [identity record draft](../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261215T035500Z-agent-988b0aa1a698-identity-record-draft.md)
  (Q-988b0aa1a698-9 to -12). Known follow-ups: identity must enter the
  derivative verification key, and `sync_inputs` must refresh changed
  ComfyUI input copies.

## Source curation

- [ ] **P3 you** LT4 More Prospects and Potentials sources. **Gate:** after
  L3. Raised Dec 8.
- [ ] **P3 you** LT5 Duvals, Angels and Sisters may have cross-identity
  mix-ups like Most Wanted. Corrections are made in the source and checked
  by a fresh Universe run, not by GUI moves or automated settlement. The
  Most Wanted intake folder changed after `mw-20261208-01`, so that
  baseline does not describe the current source. Raised Dec 8.

## Intake

- [ ] **P1 ai** IU19 Daily intake, transferred Dec 21 from the
  [spine](2026-11-05-priority-reset.md#execution-spine) and the original L4
  scope (C13 and the intake portion of IU12). **Gate:** select a later
  branch and agree the proof scope before running anything. Trace the
  existing guarded route; verify shared trusted named-folder decisions
  against the [combined-rebase scenario](../design/likeness-processing-future-state.md#order-of-work-trusted-named-folders-first),
  without sweeping or rescoring existing library members. Preserve the
  ordinary 200+ photo, no-reset check and user approval of the guarded
  incoming path as open criteria; settle the sample and how it relates to
  the trusted equivalence check when selected. Record wall time, worker
  count, phase timings and long-loop totals for preparation, reference
  build, placement, moves, affected refresh, audit, publication and
  receipts. Preserve [current processing safeguards](../art/likeness-processing-contract.md#latest-precedence-and-ownership).
  Builds on the [library roots](../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction)
  (user, Dec 23; configuration and guard implemented Dec 23): Production is
  the Universes folder, `paths.currentLibrary` names the active Universe, and
  the Universe guard protects it while allowing new sibling Universes. What
  remains here is the clone and promote-to-current lifecycle.
  No new loose-photo policy, intake apply or Production change is implied.
  **Dec 22 direction (user):** daily intake runs within the Universes.
  Clone the current Universe, then run intake into the clone from
  `B:\Sovereign Territories Intake`, where the user drops the day's photos;
  it looks like a full rebase that starts from the current Universe. Details
  are to be worked out when selected. Open questions: whether intake into the
  clone rescores existing members (the contract's Dec 2 rule says daily
  intake does not sweep them), how an accepted clone replaces the Universe
  that workspaces reference, and backup/restore for a live Universe.
  **Moved Dec 22 from superseded IU23:** revisit and version the fixed
  `females-v1` centering reference (Dec 9); retire `Various` naming in
  favour of `Intake` and decide its lowest-category role (Dec 11).
- [ ] **P3 either** LT15 All-input sandbox run record, from the Dec 3
  reference-rendering handoff (R11): "Execute the recoverable all-input
  sandbox run and record preparation/matching/install totals, preserved
  cast/curation, holds, recovery and Gallery entry links in the rebase
  owner." **Gate:** at selection, check whether the accepted
  [Dec 21 fresh rebase](_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout)
  already records this; if it does, close it with the user's agreement
  rather than running again.
- [ ] **P3 either** LT8 Before a run with competing same-ID incoming files,
  choose the file with the newest modification time, per the user's earlier
  decision. Parked Dec 16 from the archived cast-seeded rebase plan (C10).
- [ ] **P3 either** LT10 Oversized source photos (over 20 megapixels) are held
  with a warning, not placed. Decide whether preparation should downscale
  them instead, and whether held files move recoverably to
  `_unprocessable\<run>\` inside the publication transaction. Raised Dec 8;
  transferred Dec 21 from the archived delivery plan's parking list.

## Rebase performance and storage

Transferred Dec 21 from the
[spine](2026-11-05-priority-reset.md#dec-21-harbor-fresh-rebase-closeout).
The [Dec 19 comparison](../analysis/likeness-runs/2026-12-19-storage-performance.md)
shows a lower storage footprint, not a controlled general speedup.
These are not rebase closeout or daily-intake entry gates.

- [ ] **P1 ai** T29 Freeze same-machine representative generation/no-op
  and warm/cache baselines with input, config, code and resource IDs,
  timings, read/byte counts and output contracts. Preserve independent
  old/new machine evidence and configured defaults. Evaluate the
  fixture-tested C11 preparation, staging and measurement diagnostics only
  in a separately authorized comparable run.
  **Dec 21, from the archived delivery plan's Dec 8 rows:** trusted
  reference build growing faster than photo count; the 11 GiB memory need
  of the machine's 4 preparation workers; the Dec 20 preparation and
  repeated-measurement timing details.
  **Dec 30, from archived collaboration threads:**
  - Cross-machine practical equivalence (new-PC thread, Q10, Q11, Q13, Q14,
    Q-d01e8fdb3329-04 to -06 and Beacon's Q-69b7d56fd547-01 to -03): both
    machines' November SIMPLE runs agree on placement, membership and
    routes, but byte digests, some scores and decoded pixels differ, and
    Python/torchvision versions differ. Cause, acceptance tolerances and
    an old-PC worker/memory comparison were never measured. Any future
    cross-machine baseline starts here; no transfer of photos is implied.
  - Parity standard (performance review Q-9ef732fda074-2): Beacon agrees
    with identical bytes for every retained artifact; a pixel-only
    exception for diagnostic masks or thumbnails would be the user's
    decision, named per artifact, and only after confirming no validator,
    manifest or provenance page records their bytes.
  - Diagnostic copies and threads (Q-9ef732fda074-3): no workflow consumer
    reads the preparation masks, but the report pages' use of the padded
    copies is untraced, and LaMa fills across torch thread counts are
    unmeasured. Compare bytes at 8 versus fewer threads before any thread
    change.

  Sources: the archived
  [new-PC thread](../collab/_archive/superseded/2026-11-21-new-pc-rehearsal/README.md)
  and [performance review](../collab/_archive/completed/2026-12-12-likeness-performance-review/messages/20261213T054922Z-agent-503232aea58b-review-request.md).
- [ ] **P1 ai** T30 Investigate staged-file publication and installed
  Gallery-check costs before tuning. Attribute work by operation, prove
  parity and invalidation/rollback safeguards, and report actual gains or
  no gain. Keep latest preparation and live `_processing` dependencies
  intact; only design further retention after tracing consumers and getting
  approval. No pruning, weakened checks, or worker/default changes follow
  from the existing timings. The original design constraints remain in
  the [spine transfer record](2026-11-05-priority-reset.md#execution-spine).
  **Dec 21:** also owns concern C10 (apply recomputes measurement and
  admission; the Gallery check re-hashes images) and the Dec 18 question of
  trimming LEAN `_processing` history, which the user wants kept for now.
  Also the Dec 8 rows: generating three head/chest versions for
  low-scoring Gallery photos, and per-run evidence size (`_reports` is
  65-70% of a Universe).
- [ ] **P3 ai** LT12 Rebase command surface and policy keys (concerns C19
  and C20): reconcile `--fresh-source-release`, `--trusted-named-intake`,
  `--reconsider-holds` and `--release-named-category` with the fresh-build,
  clone-rebase and daily-intake scenarios, and remove proven-unused policy
  keys. Paused Dec 10 for the scenario review; settle it with IU19 (IU23
  was superseded Dec 22).

## Gallery and Review

- [ ] **P2 either** LT9 Clean up Gallery/report UX as a separate user-selected
  slice. Capture the page, run and expected behavior for long filenames,
  stale preview links and banner behavior before choosing changes. The
  Dec 18 Katia snapshot gap is historical; the approved Dec 19 baseline
  shows her below-minimum, nonvoting state in both generated viewers.
  Keep the manual identity-transfer UI idea and installed apply/undo proof
  separate from the [fresh rebase approval](_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout)
  (IU22 manual-action residual: fixed cast keys, name history, refresh and
  undo). The CLI is implemented and fixture-tested; neither a live apply
  nor comprehensive browser, crop or GUI acceptance is inferred.
- [ ] **P3 either** LT13 Gallery render results and actions, from the Dec 3
  reference-rendering handoff. **Gate:** after render receipts (workflow
  WFP8 successor) exist; a trusted local bridge versus a command bundle is
  a later choice. Original task text:
  - R8: "Add Gallery export and read-only generation results through shared
    UI/data helpers after R4 receipts exist; submission stays CLI first.
    Cover assigned/unassigned/Artist provenance, stale sources and mobile
    navigation. Static export/results, People masthead and exact Photo
    Review deep links are implemented/tested; full fresh sandbox
    publication, Artist entry integration and real-page user acceptance
    remain open."
  - R23: "Loopback local service so Gallery buttons run the whitelisted CLI
    steps (prepare/compile/run/status/pull) and refresh pages."
  - R24: "Show pulled renders in the People drill-down per person and in
    intake run views."
  - R36: "Add the `designEdit` lineage field and Gallery filter."

  Source: the [handoff](../collab/_archive/completed/2026-12-03-workflow-plan-consolidation/messages/20261203T202316Z-agent-81cf39372cbe-01.md).
- [ ] **P3 either** LT11 Rename steps, receipt keys and GUI wording inherited
  from the old engine so names fit the current rules, in one pass that still
  reads old receipts. C4 already renamed its keys. Raised Dec 10;
  transferred Dec 21 from the archived delivery plan. **Dec 22:** include
  retiring "sandbox" wording for Universes, which are now the library
  (moved from superseded IU23).

## Tooling

- [ ] **P3 either** LT6 Improve the standard tooling (testing, linting,
  timing, output) wherever a run shows a real use, without sidelining C8.
  - **Today:** `bin\check.cmd` runs pre-commit (file hygiene, YAML/JSON,
    markdownlint, PSScriptAnalyzer, data validation and some test hooks);
    `bin\test.cmd` runs `unittest`. There is no Python linter, formatter or
    type checker, and pytest is not installed.
  - **Adoption rule:** any addition is a dependency change that needs
    approval. In the same change, update `requirements.txt` (and
    `requirements-intake.txt` where the processing environment needs it),
    the [quality gates](../guidelines/QUALITY-GATES.md), `bin\help.cmd` and
    any launcher or pre-commit hook that runs it.
  - **Environment audit Dec 11** (Harbor, `.venv-processing`, Python 3.14):
    every third-party import in `tools` and `scripts` is pinned in the
    requirements files and the installed versions match. The only extra
    top-level package is `pre_commit` 4.6.1, which, like PSScriptAnalyzer
    1.25.0, is a pinned manual step in the README. Consider a
    `requirements-dev.txt` so tooling installs in one step on every
    machine, and check Beacon against it.
  - **Candidates:** pytest (runs the existing `unittest` tests unchanged;
    `--durations`, markers for a quick tier, parallel runs with
    `pytest-xdist`); Ruff (fast lint and format, possibly unused-code
    finding to support retirement); a type checker (Pylance or Pyright); a
    phase profiler (cProfile, py-spy). Python 3.14 `unittest` already has
    `--durations`.
  - **Suite timing Dec 11** (each module run alone): 1,060 tests in about
    9 minutes; `test_normal_rebase` (143 tests, 300 s) and
    `test_fresh_rebase_integration` (110 tests, 108 s) take 85%; the other
    30 modules take about 70 s. Per-test `--durations` on
    `test_normal_rebase`: four tests that run the real image preparation
    take 233 s (native profiles 71 s, cast-choice profiles 60 s, category
    re-plan replay 53 s, automatic cast profiles 49 s), one selected
    recovery preview takes 15 s, and the other 138 tests about 52 s. So the
    cost is real preparation in a few end-to-end tests, not the planner.
    The two cast-profile tests belong to cast paths L3 replaces; the
    re-plan replay may shrink with C4. A quick tier that marks the
    real-preparation tests as slow would cut routine runs by about half.
    `test_reconciliation` has 153 tests in 0.9 s, so retiring C8 tests is
    for clarity, not speed. Retire tests with the code they cover (C8 in
    L2, cast paths in L3), never on their own.
  - **Dec 18 L3 apply progress gap:** receipt timings show 1,168.9 s for
    product/workflow staging and 396.4 s for filesystem publication and
    folder retirement, without live progress output during either step.
    Viewer finalization resumed output at 1,024-file intervals. The run
    completed and its installed check passed; this was a visibility gap, not
    evidence of a stall. A bounded, output-only progress callback is now
    implemented on the SIMPLE rebase apply path for destination/product
    staging, previous-native history, derivative retirement, and transaction
    publication/removal/folder retirement. It emits flushed phase/count output
    at boundaries and completion, with throttled updates during active item
    loops. Focused fixture regressions passed; no new Universe run was made to
    exercise the logging. This closes only the observed visibility gap; wider
    LT6 work remains open and L3 scope is unchanged. See the
    [combined-run report](../analysis/likeness-runs/2026-12-18-mw-cast-l3-applied.md).

## Dec 11 open-topics plan: original user words

Source: Harbor conversation, Dec 11.

<!-- markdownlint-disable MD013 -->
``````text
Are there things in the test suite we can and should retire as well?  I'm asking because that's also a long running suite and maybe it's also indicating a performance improvement is the next logical step ahead of the sisters and angels.
``````

``````text
If we should adopt pytest or other testing tools to help with various things - we can look at that as well.  I feel like that we have opportunities in the way we do things to use more industry standard tools in certain cases - but I also don't want that to side-bar the C8 work we need to finish.  Just making sure that we can determine if/when we want more advanced tools to be used in our suite of commands.
``````

``````text
It's not just testing tools - but any tools we could add to the standard linting, testing, etc... that would either improve performance, flexibility, timings, output and such.... we adopted small suite of tools early on, but I am always open to improvements as we run and determine there might be a use - so update the parking lot with that scope as well, while we get timings.
``````

``````text
We'd just need to update the entire requirements.txt and documentation as we bring in new tools as well....
``````

``````text
In fact, those are probably out of date in some cases if we did on-demand installs in this environment only and on another machine we'd run into gaps -- lol
``````

``````text
If we wanted to clean-up the 2026-12-02 likeness delivery .md we could create a counterpart 2026-10-02-likeness-open-topics.md to hold the things that aren't "necessary" for the delivery of likeness work specifically, but uncovered during this time.  That might help ensure we can "close" that plan without having to close all the bigger picture and longer term items.  Would that be useful and help me retain focus so that we can ensure that we only have items in the likeness delivery we NEED?
``````

Answer to "where the tooling row goes":

``````text
At this point, I feel like the likeness open topics and when we're done with this we'll re-review all those open topics and figure out what to do with them and other plans.  The reason, is that older plans need rationalization when we're done to either close them out, update them with remaining work or _archive them as no longer needed.  That's actually the "final" step in acceptance of this work.
``````

``````text
Beacon has done the same for a brand new body of work on the art files - so it makes sense to me.
``````
<!-- markdownlint-enable MD013 -->
