# Likeness processing: future state

**Status:** draft for discussion, Dec 4 2026. This is the target that guides
the work; it is **not implemented**. The
[current state](likeness-processing.md) describes what runs today and is
updated as each increment lands. The
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership)
still owns selected rules: a proposal below that changes a rule needs the
user's decision and a contract update first. Production is separately gated.

## Purpose and boundary

Group photos of the same person without repeatedly fragmenting trusted
folders or allowing lookalikes to contaminate their references. Preserve
source photos, names, human decisions and the ability to explain every
placement. A similarity score is evidence, not proof of identity.

There are two processing types: **daily intake** and **rebase**. They select
different starting populations and then use the same decision rules. Image
preparation, durable storage, transactions and viewers are supporting
infrastructure, not additional matching engines.

```text
intake inputs --+
                +--> shared assessment and matching --> placement/hold
rebase inputs --+                                  --> nonmoving audit
                   --> transaction and visible results
```

## Direction: simplify the existing path

The Dec 2 plan to build a separate new tool was withdrawn on Dec 4: it
underestimated the complexity carried by the existing flow. The direction is
to **measure and incrementally simplify the existing working path**
(SIMPLE `normal-rebase` and `library` intake), not rebuild it.

Each increment:

1. Starts from a measured Sandbox Universe baseline (see
   [current-state timing](likeness-processing.md#timing-baseline)).
2. Changes one thing, with focused tests that would fail without it.
3. Proves parity or the intended difference on the same inputs.
4. Updates the current-state document and the contract where rules change.

Safeguards that every increment preserves: source and byte conservation,
stable IDs, rejections, cast assignments and `z_` records, cores, photo
protection, workflow selections and other human decisions.

## Operator experience

Running the process must be simple enough for a person to do without
looking up a recipe. Today a standard rebase needs 11 options, some of which
are rejected by the matching check (see the
[current-state issues](likeness-processing.md#issues-and-hot-spots)).

| Task | Target form (proposed) |
| --- | --- |
| Preview daily intake | `bin\library.cmd --root ROOT` |
| Preview a rebase | `bin\normal-rebase.cmd --root ROOT` |
| Apply the reviewed preview | the same command plus `--apply` |
| Verify the install | the same command plus `--check` |

Proposed principles:

- Routine runs need the root and at most one mode flag. Cache, policy,
  profile and run ID default from the root and configuration; the run ID is
  printed and apply binds to the latest reviewed preview.
- Behaviors that every routine run uses today (fresh source release,
  trusted named intake, reconsidering holds) become defaults, not flags.
- Preview, apply and check accept the same arguments.
- Recovery, experiments and diagnostics live behind separately named
  commands, not extra flags on the routine command.
- Every remaining option is documented with when and why to use it.

## Proposed changes

Every row is a **proposal for decision**, not an approved removal. Before
removing anything, inventory its callers, receipt readers and tests.

### Remove or move out of the routine path

| Candidate | Reason |
| --- | --- |
| Iterative withdraw-and-reassess of trusted folders and the joint restoration loop | Repeatedly removes photos from their own folder's reference and reassesses; this is the fragmentation mechanism the user wants to stop and a long-running loop without a fixed total. Replace with one leave-one-out assessment per trusted photo. |
| Deep joint regrouping diagnostic | Was the long-running stage that stopped the Dec 2 expanded preview. Keep as a separate diagnostic command if still useful. |
| Movement-capable settlement | The selected target is a nonmoving audit; today settlement can still move strict non-core red/purple photos. |
| Second, post-settle trusted reassessment | Silent and only needed while settlement can move photos. |
| Automatic family/surname inference and appearance grouping | Retirement candidates from the turn-112 lessons; names must not decide identity. Preserve recorded names and history. |
| Rarely used and recovery options on routine commands | For example `--repeat`, `--release-*`, `--named-intake-preview`, `--skip-joint-diagnostic` and twelve `--named-recovery-*` variants. Consolidate or move to separate commands. |
| Obsolete trial/experiment launchers | Only after a caller and evidence inventory. |

### Change

| Area | Target |
| --- | --- |
| Colors and gates | One category-aware color result is the score gate for display and decisions. Today display bands and category routing gates are separate, overlapping thresholds. |
| Automatic protection | Durable, consistent across galleries: initially trusted green/yellow/orange photos are protected, red is not, and photos landing in a Gallery follow one stated rule (to decide). Today automatic protection runs only in clean-rebase core mode. |
| Trusted purple | A reliably scored, unprotected, non-core trusted photo below 0.05 is released to matching without needing a rival. Today release requires a proven non-cast rival. |
| Apply | Reuse the reviewed preview plan instead of recomputing measurement and admission, while keeping its bindings. |
| Observability | Phase log covers all wall time, including preparation, worker count, final reassessment, publication and receipt writing; console lines carry timestamps; long loops report totals. |
| Content sealing | Avoid reading the same ~1.8 GB of viewer inputs several times per run. |

### Add

| Addition | Purpose |
| --- | --- |
| Nonmoving audit in the GUI | Flag low scores, stronger rivals and protected-photo conflicts without moving anything. |
| Configured defaults | One place for routine defaults so the command line stays short. |

## Target behavior

The sections below carry forward the selected Dec 2 behavior targets. They
are reached by changing the existing path, not by a new engine.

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

Change a rule in the processing contract first, update this design and its
examples, implement it as one increment, then test both entry points and
update the current state. Do not leave competing policy descriptions in plans.
