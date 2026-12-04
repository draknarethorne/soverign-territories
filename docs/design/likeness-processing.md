# Likeness processing design

**Status:** target design, not an implemented or accepted system. The
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership)
owns selected behavior and takes precedence over this design if wording
conflicts. The [delivery plan](../plans/2026-12-02-likeness-delivery.md)
owns the work and acceptance order; prior plans retain evidence and feedback,
not independent current designs. Production is separately gated.

## Purpose and boundary

Group photos of the same person without repeatedly fragmenting trusted
folders or allowing lookalikes to contaminate their references. Preserve
source photos, names, human decisions and the ability to explain every
placement. A similarity score is evidence, not proof of identity.

There are two processing types: **daily intake** and **rebase**. They select
different starting populations and then use the same decision engine. Image
preparation, durable storage, transactions and viewers are supporting
infrastructure, not additional matching engines.

```text
intake inputs --+
                +--> shared assessment and matching --> placement/hold
rebase inputs --+                                  --> nonmoving audit
                   --> transaction and visible results
```

Build a **new isolated tool**, not another mode inside the existing
orchestrators. Reuse individually verified supporting pieces where useful;
there is no requirement to preserve legacy decision code or behavior.
No old routing, grouping, release or settlement logic may enter the new
normal path, directly or through a helper or fallback.

## Tool and code boundary

The recommended names below are the target design, **not available
commands or implemented paths**:

| Responsibility | Proposed location or interface |
| --- | --- |
| One operator entry point | `bin\likeness-pipeline.cmd` |
| New Python package | `tools\art\likeness_pipeline\` |
| Package entry point | `python -m tools.art.likeness_pipeline` via `__main__.py` |
| Processing modes | `intake` and `rebase`, selecting inputs for the same decision engine |
| Decision engine | `decisions.py` in the new package, called by both modes |
| Tests | `tools\art\likeness_pipeline\tests\` plus focused integration tests of the launcher and real consumers |

These names are currently unused in this checkout. `likeness-pipeline` is
deliberately different from the existing `likeness.cmd`; we do not rename
an old implementation out of the way and then accidentally keep calling
it. Both modes are part of **one** new tool, not separate implementations.
The package may split cohesive supporting code as implementation warrants;
do not create a framework or promise a file for every box in the diagram.

The dependency direction is: launcher/CLI -> input selection and preparation
-> one decision engine -> publication/checks and viewers. The engine receives
explicit, validated data and returns decisions; it does not read or write
live galleries, run transactions, invoke either old orchestrator, or choose
a mode-specific matcher. Shared infrastructure can supply evidence or
consume results, but cannot independently decide placement. Profiles change
preparation, storage and recovery capabilities, not the matching rules.

Define concrete typed records and versioned serialized contracts during
implementation, without inventing fields or thresholds before the open
decisions are resolved:

- **Input snapshot:** run/root and selected mode, source photo IDs, paths
  and original hashes; named associations and retained identity/core
  bindings; protection, workflow selections and rejections; validated
  measurements, quality, policy and reference evidence. Include explicit
  unavailable/stale/conflicting reasons rather than dummy scores.
- **Decision result:** one traceable disposition for every selected photo,
  including destination or hold, reasons, trusted-source history, applicable
  scores/colors and rival evidence, independent protection and voting
  states, and reference provenance. Audit flags are separate, nonmoving
  observations. Explicitly account for retained/noncandidate inputs and
  duplicates so inventory and original bytes can be reconciled.
- **Bound plan and receipt:** bind the exact inventory and hashes, identity
  and human-decision snapshot, policy, configuration, selected profile,
  measurements/recipes, implementation and intended output. Record changes,
  diagnostics, publication state and the actual recovery guarantee.
  The serialization and any migration need tests and compatibility review;
  this document does not approve an unreviewed persistent format.

The proposed Python boundary is deliberately small:

```python
def decide(snapshot: DecisionSnapshot) -> PlacementPlan: ...
def audit(snapshot: DecisionSnapshot, plan: PlacementPlan) -> AuditReport: ...
```

Both selectors construct the same `DecisionSnapshot` type; mode-specific
selection happens before `decide`, not in a second matcher. `PlacementPlan`
describes the intended result, not performed filesystem operations.
`audit` returns observations and cannot mutate the plan or snapshot.
Publication validates and consumes the bound plan separately. These names
describe the intended interface, not existing importable symbols; exact
record fields must be specified and tested as step 1 resolves the rules.

At the decision boundary, use new-package data types, not an old `likeness`
API object that exposes legacy matching methods. Review the **transitive**
imports and calls of every reused operation, including lazy imports, callbacks,
dynamic dispatch and the two existing Python import namespaces. Allow only
an explicit inventory of audited supporting operations; isolate or extract
them if they carry decision code. Fail a dependency-boundary test if a
normal run can invoke legacy decision code, including through an adapter.
Do not silently substitute an old matcher when evidence, a new module or
the new plan is unavailable.

### Intended operator lifecycle

The exact arguments and receipt format must be implemented and documented
before these illustrative forms are advertised as runnable:

```text
bin\likeness-pipeline.cmd intake --root ROOT --profile PROFILE --run-id RUN
bin\likeness-pipeline.cmd intake --root ROOT --profile PROFILE --run-id RUN --apply
bin\likeness-pipeline.cmd rebase --root ROOT --profile PROFILE --run-id RUN
bin\likeness-pipeline.cmd rebase --root ROOT --profile PROFILE --run-id RUN --apply
bin\likeness-pipeline.cmd check --root ROOT --run-id RUN
bin\likeness-pipeline.cmd recover --root ROOT --run-id RUN
```

Intake and rebase default to preview; an explicit apply consumes the
reviewed preview identified by its run ID, not a newly recomputed or stale
plan. Bind the root, mode, profile, inputs, decisions, code, configuration
and policy; refuse a mismatch or incomplete evidence. A run ID must not
silently overwrite an existing plan or receipt. Preview must disclose any cache,
measurement or staging writes: no gallery or catalogue publication is
implied, but preview is not automatically a completely read-only operation.
Check verifies the installed result; recovery is explicitly selected and
bound to the actual run and its profile. FULL's backup/rollback guarantees
must not be claimed for an explicitly disposable reset-only Sandbox run.
Failure is visible, never an apparent success or implicit legacy fallback.

## Cutover and legacy disposition

The existing code is not an independent foundation merely because a file
has a reusable name:

| Present path | Observed responsibility and target disposition |
| --- | --- |
| `bin\library.cmd`, `bin\library-preview.cmd`, `bin\library-check.cmd` -> `normal_import.py` | Existing selected-arrival path, checks and recovery; replace normal processing with the new tool. Keep old receipt-specific checking/recovery available until its obligations are satisfied or safely migrated. |
| `bin\normal-rebase.cmd` -> `normal_rebase.py` | Existing whole-library composition; replace normal rebase with the new mode, not a wrapper around it. Its current admission, optional fallback and movement-capable settlement are not the new engine. |
| `normal_named_import.py`, `named_intake.py`, `normal_admission.py`, `reconciliation.py`, `planner.py`, decision portions of `engine.py`, `policy.py`, `scoring.py` and `audit.py` | Mixed named-source, reference, scoring and routing behavior. Treat as legacy decisions by default: neither wholesale import nor indirect execution is approved. A small operation may be extracted only after checking its full dependencies and behavior against the new contract. |
| `normal_transaction.py`, `normal_finish.py`, `metadata.py`, preparation, derivatives and report products | Supporting candidates, not automatically safe: audit and extract the required operations. For example, `normal_transaction.write` lazily imports `normal_import`; sever such dependencies before reuse rather than importing an old orchestrator under a new name. |
| `likeness.py` / `bin\likeness.cmd`, Gallery/Overview/Review and explicit utilities | Mixed decisions, reports, manual actions and viewers; migrate affected decision consumers individually. Preserve unrelated viewing, manual operations and recovery until equivalent, tested support exists. In particular, Review imports `likeness.py` today, so adapting a viewer is not automatically proof of engine isolation. |
| Existing movement-capable settlement and experimental paths | Excluded from normal intake/rebase. Preserve their evidence and assess whether separately invoked occasional maintenance is needed; do not make that possible future tool a dependency or authorization for automatic movement. Retire obsolete routes only after that disposition. |

Concrete current coupling includes `normal_import._route_plan` calling
`api.plan_reconciliation`, rebase calling `normal_admission.two_round_plan`
and, on an alternate branch, `_route_plan`, and named intake importing both
orchestrators. `scoring.core_scores` also selects and refines cores; it is
not just a neutral vector operation. Historical receipt checks and
movement history can depend on exact old implementation hashes. Audit actual
callers and hash bindings before removing any of these files.

Use the following cutover sequence under the existing owners:

1. Inventory all launchers, menu items, direct imports, lazy calls, scripts,
   tests, GUI actions, schemas, docs and old run/check/recovery consumers.
   Classify each as new-engine caller, verified supporting operation,
   independent utility, evidence, or legacy recovery. No compatibility alias
   may execute old matching for a new normal run.
2. Build the new tool alongside the old, with isolated fixtures and an
   explicit approved dependency list. Existing commands remain identifiable
   as legacy during development; they are not proof of the new behavior.
   Reuse old code only after extraction and tests; no blanket re-export or
   use of `likeness.py` as the decision API.
3. Before selecting the new route, prove migration/round-trip conservation of
   photo and person IDs, original bytes and lineage, trusted associations,
   cores, protections, Review state, rejections, workflow selections and
   other human decisions. Reject missing, ambiguous or stale records
   explicitly. Preserve old run receipts, backups and required readers;
   never reinterpret a legacy preview as a new-engine plan.
4. Prove real intake/rebase parity, dependency isolation, viewer and
   transaction compatibility, failure/recovery behavior and the complete
   Sandbox acceptance in the delivery plan. Ensure no partial old publication
   or unresolved journal is silently abandoned. Stop publication on stale
   bindings; use only the recovery supported by that particular old or new
   receipt. Do not run competing writers.
5. After verification and the applicable authorization, update menu, help,
   runbooks and callers together. Make `likeness-pipeline.cmd` the sole
   normal-processing name; retire `library.cmd`, its preview/check wrappers
   and `normal-rebase.cmd` rather than silently redirecting ambiguous flags
   or supporting two matching paths. A temporary old-run recovery entry must
   be explicitly labeled recovery-only, reject new planning/apply, and bind
   to an existing legacy receipt. Remove obsolete decision entry points,
   tests and code only after callers and receipt obligations are resolved;
   retain independently needed utilities or extract them first. Git history
   and preserved evidence are not a second runnable normal engine.

For rollout failure, stop the new writer and preserve its journal and
evidence. Recover using that run's supported transaction or reset an
explicitly disposable Sandbox only when authorized; never replay a new plan
through legacy matching. Returning to an old implementation for a separate
diagnostic or old-receipt recovery is not automatic fallback and does not
make it the selected normal path. Production, deletion of retained evidence,
and any destructive cleanup still require separate permission.

## What goes in

| Input | Meaning in the shared flow |
| --- | --- |
| Trusted named arrivals | A user-curated folder asserts a person and name; it is a useful starting assumption, not proof that every photo is correct. |
| Loose arrivals | Unasserted photos enter matching from `Various/gallery`; they do not acquire trusted-photo protection just by joining an identity. |
| Retained identities | Existing names, correctly bound valid cores, protected photos and explicit decisions are preserved. Qualified arrivals may join a protected identity without unlocking its existing members. |
| Selected Review input | Manual reintake is explicit. The trusted-purple retry and locally unresolved trusted-reference recovery are narrowly scoped exceptions, not a blanket Review sweep. |
| Rebase candidates | Rebase adds eligible existing unprotected, non-core members to the matching pool, including orange, red and purple. Daily intake does not sweep them. Logical pooling does not require moving originals before a transaction. |

Preserve stable photo IDs, original byte hashes, source and identity
bindings, protection, workflow selections, rejections and relevant quality
and measurement evidence. An absent, stale, conflicting or unusable input
must remain visible as an unresolved condition rather than becoming an
invented score or a successful placement.

## One flow

### 1. Prepare and establish references

Use the same preparation and quality evidence for either processing type.
For a trusted name, retain its correctly bound valid existing core when
available. Otherwise, build a provisional representative from usable,
independent photos in the curated folder, resisting obvious outliers. The
user accepts a coherent majority as a practical starting assumption; a
wrong majority can still yield a wrong identity.

Score each trusted photo against evidence that excludes the photo itself
and duplicate content. A same-folder pose, expression or appearance variant
is not automatically a separate identity rival that repeatedly shrinks the
parent core. A genuinely independent conflict remains evidence to assess.
Exact reference sufficiency, representative selection and convincing-conflict
criteria remain open; see [open design decisions](#open-design-decisions).

If there is no reliable reference, keep the trusted association and a
specific unresolved reason. New unresolved arrivals belong in the named
identity's Review; existing protected/core photos remain in place. Do not
give the affected photos an invented color, vote or score-based protection.
Reassess that local hold when relevant new independent trusted evidence
becomes available or the user requests it, at most once per intake; leave it
unresolved if still insufficient. This condition alone must not block other
folders.

### 2. Assess trust, protection and voting independently

The following are distinct facts, not synonyms:

| Fact | Effect |
| --- | --- |
| Trusted source | The photo came from an asserted named folder and is assessed against its trusted home. |
| Photo protection | The photo must not be automatically removed merely because later scores or rivals change. Record the initial protection decision and its provenance durably. |
| Identity protection | Preserve the protected identity and its protected members; do not prohibit an otherwise qualifying new arrival solely because the destination is protected. |
| Core vote | The photo is eligible reference evidence; placement or protection alone does not grant a vote. |
| Placement | Gallery or Review location, with a reason; Review is not a voting core. |

Initially trusted green, yellow and orange photos receive photo protection,
including nonvoters. An orange photo may vote when its evidence is usable
and independent and there is no convincing conflict; otherwise keep it
protected and nonvoting with a reason. Do not let a nonvoter enter a rebuilt
reference or rival core indirectly. Existing manual protection, workflow
selection and rejection decisions remain in force. Audit never silently
changes locks or votes.

For an initial trusted assessment, a reliably scored **unprotected,
non-core** photo below 0.05 is purple and enters the common matching pool
without requiring a known rival. Exactly 0.05 is not purple. Protected
photos and existing cores stay; an unavailable or unreliable score is not
purple. The handling of other unprotected initial red cases still requires
a fully specified rule; do not infer automatic release.

### 3. Match, place or hold

Use one category-aware color result for both display and score-based
decisions. A category's color boundaries are its score gates: do not stack a
second, conflicting numeric color threshold on top. Categories can initially
have different boundaries. Quality, independent evidence, ambiguity and
explicit human decisions are separate safeguards, not proof of identity.

Compare eligible identities using the same evidence and rules in intake and
rebase. An otherwise qualifying new arrival may enter a protected destination
without unlocking its existing photos. A photo protected at its source or
covered by a rejection/workflow decision must not be moved by ignoring that
decision.

For a movable photo, when a clearly stronger rival cannot accept Gallery
placement but independently qualifies for Review, prefer that rival's Review
over a weaker Gallery. If the stronger rival's Review is unavailable or
ineligible, use `Various/review` with the competing evidence. The general
definition of a clear lead and Review eligibility is still open; a raw
higher score alone is not the selected complete rule.

For new non-cast identities, the selected usable-photo ladder is Potential
3-4, Prospect 5-9 and Model 10 or more. Count alone does not establish a
person. Assess eligible existing matches first; retain unplaced singles and
sub-minimum candidates individually in `Various/review`, rather than
creating a singleton identity. Preserve existing named/protected identities.

A released trusted-purple photo without a suitable placement waits in
`Various/review` with source history, reason and tags. Retry it with the
next intake, at most once in that run; if still unresolved it remains for a
future intake. Other Review holds are not automatically reintaken by that
rule. The named no-reference recovery above is a separate, local scope.

### 4. Audit, publish and explain

After grouping, audit highlights potential issues, including low scores,
stronger rivals and conflicts involving protected photos. It does **not**
move photos, change protection or alter core membership. Any later
movement-capable maintenance is a separate possibility, not part of normal
intake/rebase or authorization to move anything.

The decision result must give publication and viewers enough information to
show each photo's disposition, reason, source association, relevant
scores/colors, protection and voting state. Preserve competing evidence
and human decisions; distinguish unavailable evidence from a low score.
Publication must conserve photo identities and original bytes, follow the
selected transaction/recovery profile and surface failures. The Gallery,
Overview and Review must show the installed results, not just a preview.

## Examples that define the intended behavior

| Case | Expected outcome |
| --- | --- |
| A trusted photo is initially orange but cannot vote. | Keep its trusted association and automatically protect it; record why it does not vote. |
| A loose photo qualifies for a protected identity. | It may join without unlocking existing photos; it does not receive trusted-source protection simply by joining. |
| A trusted photo scores below 0.05 with independent reliable evidence, is non-core and unprotected, and has no match. | Match it; if still unmatched, hold in `Various/review` with reasons and retry on the next intake. |
| The score is exactly 0.05 or cannot be measured reliably. | Exactly 0.05 is not purple; no score is unresolved, not a color. |
| A named folder has no reliable reference. | Hold new unresolved arrivals locally, keep the association, and continue unrelated folders; do not fabricate protection or votes. |
| A movable photo has a clearly stronger rival that cannot accept Gallery. | Use the rival's independently eligible Review; otherwise use `Various/review`, not a weaker Gallery merely because it can accept the photo. |
| A later audit finds a stronger rival for a protected photo. | Flag it for inspection; do not move or unlock it. |
| Rebase sees an unprotected, non-core orange photo. | Include it in the rebase pool; ordinary daily intake does not sweep it. |

## Open design decisions

These are not permission to invent default values or add ad hoc exceptions:

1. Select and test category color boundaries beyond purple; the
   [category proposal](../art/trusted-identity-grouping-reassessment.md#dec-2-category-color-proposal)
   is not calibrated or approved. Artist-specific behavior remains separate
   from the current named-photo scope.
2. Specify how to form a reliable independent reference, resist repeated
   similar photos and identify a convincing conflict without using a photo
   or duplicate to validate itself.
3. Specify cross-category rival clarity, Review eligibility, and initial
   unprotected red handling consistently with the selected examples.
4. Validate that the selected local unresolved recovery is necessary and
   implementable without an unbounded retry or unintended movement.
5. Define measurable recovery, false-merge, reference-contamination and churn
   acceptance bounds using leakage-safe evidence. Audit scope and cost need
   measurement; scores and earlier placements are not human identity truth.
6. Resolve whether and how trusted appearance groups should be represented
   under a parent identity, including viewer/Explorer access, original-photo
   ownership and compatibility with existing consumers. Clarify how existing
   family/surname naming interacts with protected identities. Do not invent
   physical folders, duplicate originals or new naming thresholds. IU10/RA2d
   own the likeness decision; existing naming and viewer owners retain their
   independent work.

The delivery plan owns decisions, implementation and proof. Change a rule
in the processing contract first, update this design and its examples, then
test both entry points; do not leave competing policy descriptions in plans.
