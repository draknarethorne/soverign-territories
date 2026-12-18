# 2026-12-11: likeness open topics

**Status:** holding (likeness backlog; none of these items is Queue focus.
Select or transfer an item into the
[likeness delivery plan](2026-12-02-likeness-delivery.md) at a step-back.)

**Stream:** the library stream (Harbor leads likeness). This file holds
likeness questions, debt and later ideas found during the L1-L5 work that
no L1-L5 exit depends on. It is a backlog, not a second active plan. The
delivery plan keeps only what its milestones need, so it can close without
closing these.

**Origin:** Dec 11, moved from the delivery plan's parking list and
milestone notes. Each item names where its evidence lives. The user's words
are at the [end](#dec-11-open-topics-plan-original-user-words). The art
equivalent is the [art open topics](2026-12-10-art-open-topics.md).

**Review gate:** the final acceptance step of the likeness delivery work is
to re-review every item here together with the older likeness plans: close
it, transfer it with its remaining work, or archive it as no longer needed.

## Untrusted photos

- [ ] **P2 either** LT1 Untrusted-photo flow: `Various/gallery` arrivals
  and unprotected photos, settlement, the nonmoving audit for them and
  grouping thresholds (C9, RA2d, IU10). Design it incrementally from the
  current band rules, as for trusted folders. Discuss new identities from
  untrusted clusters before building: past clustering without
  auto-protection caused the Production fragmentation. Evidence: the
  delivery plan's Dec 10 scenario review and its verbatim Dec 10 answers.
  **Open conflict:** the delivery plan's Dec 9 cast row puts the untrusted
  redesign in L4, while its milestone notes put this flow after L5;
  confirm which at the L2 step-back.
  **Dec 16, parked from archived plans:** an evidence base for this flow:
  whole-process Q&A on identity and category meanings (reassessment OST1);
  labelled positive, negative and uncertain examples with held-out
  identities (OST3, engine E6: Fia/Amara, Jacinta/Freya and other
  look-alikes); held-out evaluation of recovered photos, false merges and
  cost (OST6); approved confidence, support and rival-margin gates with
  persistent manual-override semantics (engine E13); and one validated
  effective-policy resolver with provenance and conflict refusal (engine
  E3).
- [ ] **P3 either** LT2 Auto-protect a photo that lands in a Gallery, or
  moves to a rival, with a green score. A second rule on the single photo
  `protected` flag with its own provenance; when adopted it amends the
  Dec 2 "a loose arrival does not gain protection by joining" sentence in
  the [processing contract](../art/likeness-processing-contract.md).
  Parked Dec 8 during L1 C6.

## Workflow coordination

- [ ] **P3 either** LT3 Select workflow photos by image id (cast slice 4,
  IU15). **Gate:** after L3 cast, coordinated with Beacon. Evidence:
  [cast markers and rebuild](_archive/superseded-library/likeness-cast-and-rebuild.md).
- [ ] **P3 either** LT7 Embedded identity record for the generator
  (`st_identity` PNG text chunk; Beacon's AT14 in the
  [art open topics](2026-12-10-art-open-topics.md) and the
  [naming prototype notes](../../prototypes/comfy-filename-naming/DESIGN-NOTES.md)).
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
  [identity record draft](../collab/2026-12-10-art-base-sets-review/messages/20261215T035500Z-agent-988b0aa1a698-identity-record-draft.md)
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

- [ ] **P3 either** LT8 Before a run with competing same-ID incoming files,
  choose the file with the newest modification time, per the user's earlier
  decision. Parked Dec 16 from the archived cast-seeded rebase plan (C10).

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
