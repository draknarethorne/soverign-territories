# Likeness processing: future state

**Status:** draft for discussion, updated Dec 10 2026 with library lifecycle
scenarios and the selected trusted-protection trigger. This is the target that guides
the work. **Dec 21:** the trusted fresh-build path is implemented and was
approved on `sovfem-1209-l3-20261219-01`; daily intake (IU19), the
untrusted-photo flow (LT1) and clone-based rebase are not yet done.
**Dec 22:** Universes are the library, referenced directly by workspaces;
nothing is copied to the old Production root (IU23 superseded). The
[current state](likeness-processing.md#where-likeness-work-stands-dec-21)
describes what runs today and is
updated as each increment lands. The
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership)
still owns selected rules: a proposal below that changes a rule needs the
user's decision and a contract update first. Production is separately gated.

## Purpose and boundary

Group photos of the same person without repeatedly fragmenting trusted
folders or allowing lookalikes to contaminate their references. Preserve
source photos, names, human decisions and the ability to explain every
placement. A similarity score is evidence, not proof of identity.

There are two processing types: **daily intake** and **rebase**. Rebase has
two distinct starting scenarios: a fresh build with no library clone, and a
rebase from an isolated copy of an existing library. Selected trusted-photo
rules apply where their preconditions hold, but identity formation,
`x_`-marker handling and preservation of existing cast identities are
scenario-specific; do not assume workflow parity from shared scoring rules.
Image preparation, durable storage, transactions and viewers are supporting
infrastructure, not additional matching engines.

## Library lifecycle scenarios (Dec 10 direction)

| Scenario | Starting state | Result and lifecycle |
| --- | --- | --- |
| Fresh library build | No clone; build a new Universe from selected trusted named folders | The accepted fresh Universe is the library in place (Dec 22); it is not copied to a Production root. The legacy Production library is not its source or a compatibility requirement. Fresh-build `x_` handling forms new cast identities; implemented in L3 and accepted Dec 21 (see [cast identities](likeness-processing.md#cast-identities)). |
| Existing-library rebase | Copy a verified existing library, including its current Sisters/Angels identities and state, to a separate candidate root; add only selected new inputs | Processing leaves the source library unchanged. After acceptance, the candidate may replace the source, remain an independent library, or be discarded as a test. How incoming `x_` markers apply to already-existing cast identities: a marker on an already-cast character stops the run, and slot changes go through `likeness transfer`; clone-based rebase itself is not implemented. Acceptance, promotion, retention and discard are distinct lifecycle actions, not part of rebase processing. |
| Daily intake | Clone of the current Universe plus the day's photos from `B:\Sovereign Territories Intake` | **Dec 22 direction:** intake runs into a clone, so it looks like a full rebase that starts from the current Universe. Whether existing members are rescored, and how an accepted clone replaces the referenced Universe, are open under [IU19](../plans/2026-12-11-likeness-open-topics.md#intake). |

The user has abandoned the legacy Production library: it is renamed
`B:\Sovereign Territories Archive` and no longer used (Dec 22). Universes
are referenced directly. A general clone-to-candidate rebase and its explicit
outcome actions are future capabilities, not current implementation.

**Library roots (user, Dec 23).** The Production root becomes the Universes
folder, `B:\Sovereign Territories Universes`, and a separate current-library
setting names the active Universe (today `sovfem-1209-l3-20261219-01`).
Every processing run writes a new Universe beside it. A rebase is either a
fresh Universe or a clone of an existing one; daily intake always uses a
clone. They differ in their inputs: a rebase returns everyone to Various to
be reprocessed as named folders, and daily intake processes only the
incoming images against the already-processed library.

Implemented December 23: `paths.productionRoot` names the Universes folder
and `paths.currentLibrary` names the active Universe beneath it; tools that
default to the library use `productionRoot/currentLibrary`. The Universe
guard in `universe_sandbox.py` refuses the current Universe, its staging and
source siblings, but allows new sibling Universes; `universe_retire.py`
refuses to retire the current library. Switching libraries is a one-line
`currentLibrary` edit. `SOVEREIGN_TERRITORIES_PRODUCTION_ROOT` still
overrides the whole library path for one run but is no longer needed.
Cloning and promoting a finished Universe to current remain IU19.

```text
intake inputs --+
                +--> shared assessment and matching --> placement/hold
rebase inputs --+                                  --> nonmoving audit
                   --> transaction and visible results
```

## One admission rule set (selected Dec 10)

One color-banded rule set governs admission, voting and protection for
**every** identity, regardless of scenario (fresh build, clone rebase or
daily intake). Sisters/Angels are Models with an assigned character slot.
The goal is to replace the older gates and complex checks, not port them.

- **Own trusted folder:** current trusted band assessment applies.
- **From outside its own folder** (another trusted folder now; non-trusted
  intake later): only the A15 rival rule admits it today (green rival with
  a lead of at least 0.15, and since Dec 11 an own score at least two
  bands below green). B2 flags without moving.
- **Admitted by A15:** becomes a core voter and is photo-protected, the
  same as a photo from the identity's own trusted folder.
- **Provenance:** every admitted photo durably records how it entered:
  own trusted folder, trusted rival (A15 from another trusted folder) or
  non-trusted source. Provenance is evidence only; the band rule, not
  provenance, governs admission and protection.
- **Open:** an assigned character may later need a different A15 scope
  than a Model. Decide from run evidence; do not add it in advance.

**Current code versus direction (traced Dec 10):**

| Agreed direction | Current behavior |
| --- | --- |
| A15-admitted photo votes and is protected | Done since Dec 9 (L1): it votes in the destination core and is protected with `protectionProvenance.movedFromFolder`; verified in the `mw-20261209-01` (3) and `combined-20261210-01` (1) catalogs. Dec 10: the GUI protection text now names the A15 move and its source folder. |
| Same rules for Sisters/Angels (selected Dec 10) | Sisters/Angels test photos were processed as Models in the Universe runs to prove the band rules; the user selected treating them as Models and retiring the old `castAdmission` rules for them. **Implemented Dec 10 (fixture-tested, not yet run in a Universe):** trusted cast photos take the same band placement, A15/B2 rival rules, core voting and photo protection as Models; A15 works into and out of a slot; publication and catalog validation accept a cast band arrival only with trusted entry provenance, so a legacy cast arrival without `castAdmission` is still refused. A close non-A15 cast rival is now evidence, not a publication block. Slot protection stays identity-level (no automatic merge, split, rename or folder retirement), and slot-default protection is no longer mistaken for manual identity protection. |
| Provenance for every admission (selected Dec 10) | **Implemented Dec 10:** every published membership records `assignmentEvidence.entry` with `origin` (`trustedFolder`, `trustedRival` or `nonTrusted`), the supplied folder for trusted origins, the source path and, for trusted moves, the run ID and `rule: green-rival-lead` for A15. Unchanged republications carry the old entry forward. The Review and People pages show it as an "Entry:" line. Existing detail stays in `trustedSourceVote`, `protectionProvenance` and `trustedRivalMove`. Provenance is not a rule input; it keeps future rule changes possible if fragmentation or pollution reappears, with clone-run-approve Universes as the safe test place. |
| Still staged | Non-trusted `cast_route` and manually protected Models identities still refusing A15 arrivals. Fresh-source cast seed/core release overrides, the `castAdmission` engine switch and the cast-only conflict screen for new names were retired in L3. |

### Legacy purpose review

Every older piece is reviewed by asking why it exists, whether that reason
survives this rule set and, if it does, what the new solution is. Agreed
Dec 10 as direction; the trusted-path rows marked done are implemented and
fixture-tested, the rest are not. Inventory callers, receipt readers
and tests before removing anything.

| Existing piece | Original reason | Reason survives? | New-approach answer |
| --- | --- | --- | --- |
| `castAdmission` key as engine switch | Enabled the newer admission engine | No | Normal admission is always on (Dec 16). The key supplies only the remaining cast thresholds; missing settings are invalid, not a way to select the old engine. |
| `cast_route` (Prospects to Sisters/Angels gates) | Kept polluted-library lookalikes out of slots | No | Shared rival/band rule; independence already enforced |
| Approved close pair | Two cast members are legitimately alike | Yes | Lookalike fact plus B2 GUI flag, not an admission gate (trusted path: done Dec 10) |
| Pre-binding cast conflict check | Prevent duplicate identities (fragmentation) | No, for trusted folders | Retired Dec 17 with its Dec 16 all-category replacement: a trusted folder asserts identity, and per-photo band rules plus the final audit handle rivals. Fixed-slot choices remain explicit. Untrusted fragmentation gates are L4 design work. |
| Cast seed/core release | Shrink polluted Production cast cores | No | Remove (selected Dec 10); retire the old releasing with the reduced frozen core |
| Manually protected identity refuses A15 arrivals | Freeze a hand-curated identity | Partly | Likely legacy (Dec 10); decide under the band rules |
| Per-category merge, split, Review and routing thresholds | Patches for pollution and fragmentation | No, per Dec 10 direction | Retire or express as band rules; inventory before removal |
| Non-trusted routing and clustering into new identities | Daily intake | Yes | Not the future design; redesign incrementally with the band rules; discuss new-identity formation first |
| Sisters/Angels category gates | Extra caution for slots | Partly | Model rules for photos (trusted path: done Dec 10); keep identity-level slot protection |
| Cast receiving lock | Freeze cast during runs | Likely no | Removed Dec 16 (L3); covered by trust and protection |
| Workflow-selected photo protection | Art workflows bind photos | Yes | Keep as shared photo protection |

## Direction: simplify the existing path

The Dec 2 plan to build a separate new tool was withdrawn on Dec 4: it
underestimated the complexity carried by the existing flow. The direction is
to **measure and incrementally simplify the existing working path**
(SIMPLE `normal-rebase` and `library` intake), not rebuild it.

Each increment:

1. Starts from a measured Sandbox Universe baseline (see
   [run evidence](../analysis/likeness-runs/README.md)).
2. Changes one thing, with focused tests that would fail without it.
3. Proves parity or the intended difference on the same inputs.
4. Updates the current-state document, its
   [areas of concern](likeness-processing.md#areas-of-concern) and the
   contract where rules change; records the run in
   [likeness runs](../analysis/likeness-runs/README.md).

Safeguards that every increment preserves: source and byte conservation,
stable IDs, rejections, cast assignments and `z_` records, cores, photo
protection, workflow selections and other human decisions.

The Dec 6 discussion emphasizes removing complexity as the existing
path changes: inventory routines for safe archival, focused rewrite or
removal rather than append more reassessment exceptions. C8 removed family
surname naming and appearance subgroups, including their viewers; see
[changes to the routine path](#remove-or-move-out-of-the-routine-path).
Preserve required consumers, human decisions and historical
receipts; a rewrite of a cohesive slice is not a new parallel engine.
Prioritize trusted-name continuity and the selected protected-photo rule.
Purple release remains scoped to reliable, unprotected non-core inputs;
since Dec 10, a trusted purple photo on the rebase path stays nonvoting in
its named identity instead (only A15 moves it);
other initial red placement follows the unified category color/gates,
not a new unconditional Review rule.

### Order of work: trusted named folders first

Selected Dec 7. Finish the end-to-end flow for **trusted named folders**
first: protect their photos and identities with one assessment and no
re-scoring of protected photos. This should be a much shorter flow than the
current one.

**Daily intake follows the same approach (selected Dec 7).** Libraries grow
by adding photos, not by reprocessing everything, so trusted named folders
must be handled consistently by both flows. Acceptance test, with details to
be agreed later: build a clean Universe from
`B:\Most Wanted Backups\Most Wanted 2026-12-01 Clean`, then run daily intake
with `B:\Most Wanted Backups\Angels 2026-12-05` supplied into its `Various`
folder. The result should match a single rebase of
`B:\Most Wanted Backups\Most Wanted 2026-12-05 Angels`, provided those
backups are organized consistently. This follows the trusted-folder rebase
work and the daily-intake trace (C13).

**Goal and cast characters (Dec 8; lifecycle clarified Dec 10).** The
fresh-build goal is defined in the lifecycle scenarios above. In L3,
`x_<character>.txt` markers in trusted named folders establish new cast
identities, and photo names carry the person rather than the character.
The current rules are in [cast identities](likeness-processing.md#cast-identities);
the earlier draft is
[archived](../plans/_archive/superseded-library/likeness-cast-and-rebuild.md).

**Deferred: untrusted photos.** These still need a defined flow, using the
same single shared scoring:

- loose arrivals from `Various/gallery`;
- photos the user unprotects and wants the system to reassign.

**Scenario-specific cast markers (decided Dec 15).** In both a fresh build
and a clone-based rebase, a marker forms a new cast identity and stops the
preview if the target library already holds that character. Existing
Sisters/Angels identities need no marker, and their slots change only
through the identity-transfer actions. See
[cast identities](likeness-processing.md#cast-identities).

This untrusted-photo work will likely become its own plan, handed off to a
separate chat, once the trusted-folder flow works for rebase and daily intake.

Reassessment may still be needed for these. Since Dec 7 (C2) the
[post-settle reassessment](likeness-processing.md#areas-of-concern) is
removed: every trusted photo keeps its first-pass row as the score of
record, and a folder left without a core after the final audit is a warning,
not a publication block. Since Dec 8 the former settlement is a nonmoving
final audit (`finalAudit`); it flags but never moves untrusted photos.
The behavior targets below describe loose arrivals in outline only; how
untrusted photos are matched, re-scored and reassigned will be decided
when that work starts.

## Operator experience

Running the process must be simple enough for a person to do without
looking up a recipe. Today a standard rebase needs 11 options, some of which
are rejected by the matching check (see the
[current-state concerns](likeness-processing.md#areas-of-concern)).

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
| Iterative withdraw-and-reassess of trusted folders and the joint restoration loop | **Removed Dec 7 (C1).** Replaced with one leave-one-out assessment per trusted photo. On the Duvals input, admission fell from 976 s to 17 s ([run](../analysis/likeness-runs/2026-12-07-mw-duvals-timers.md)). |
| Deep joint regrouping diagnostic | Was the long-running stage that stopped the Dec 2 expanded preview. **Selected Dec 7 for retirement to git history (C3):** it ran only when the trusted assessment blocked, which protection and C1 now prevent on the measured inputs. A blocked run stops and lists its blockers. |
| Movement-capable settlement | **Retired Dec 8 (L1)**: rebase settlement is a nonmoving audit that flags red/orange members with their best rival; accepted with the Dec 21 fresh rebase. |
| Second, post-settle trusted reassessment | **Removed Dec 7 (C2)**, with the settled-core recovery re-plan, cast recovery recheck and red check. Settlement already exempts trusted photos, so the first-pass score is the one score of record for trusted photos. Lost cores after settlement are now a warning. |
| Category re-plan loop | Redoes measurement, trusted assessment and admission (up to 8 passes) only to relabel a category that depends on photo count. **Reduced Dec 10 (C4)** to at most one relabel pass; a category that still differs is a warning, not a publication block. |
| Family surname naming and appearance subgroups | **Retired from active code Dec 15 (C8)**, including automatic look-alike association and report/UI surfaces. Keep recorded names and history; the individual photo's assignment evidence keeps rival scores and protected-photo conflicts visible. |
| Rarely used and recovery options on routine commands | For example `--repeat`, `--release-*`, `--named-intake-preview` and twelve `--named-recovery-*` variants (`--skip-joint-diagnostic` goes with C3). Consolidate or move to separate commands. |
| Obsolete trial/experiment launchers | Only after a caller and evidence inventory. |

### Change

| Area | Target |
| --- | --- |
| Colors and gates | One category-aware color result is the score gate for display and decisions. Today display bands and category routing gates are separate, overlapping thresholds. |
| Automatic protection | Durable, consistent across galleries: initially trusted green/yellow/orange photos are protected, red is not, and photos landing in a Gallery follow one stated rule (to decide). Today automatic protection runs only in clean-rebase core mode. |
| Trusted purple | A reliably scored, unprotected, non-core trusted photo below 0.05 is released to matching without needing a rival. Today release requires a proven non-cast rival. |
| Core snapshots and final scores | **Selected Dec 8:** implement the lifecycle in the [canonical contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership). Build one reference snapshot up front from the operation's selected inputs; score/place once. After moves, refresh scores once for every member of only the identities whose membership changed. Do not loop back to placement; the final audit may flag newly red photos but does not move them. Candidate-level issues are warnings when a safe per-photo disposition exists; transaction-integrity failures still stop publication. Daily intake and rebase share this engine and lifecycle. |
| Apply | Reuse the reviewed preview plan instead of recomputing measurement and admission, while keeping its bindings. |
| Observability | Phase log covers all wall time, including preparation, worker count, reference build, first-pass scoring/placement, moved-item counts, the one affected-identity post-move refresh, final audit, publication and receipt writing; console lines carry timestamps; long loops report totals. Partly done Dec 7: admission sub-step timers with timestamped lines, and earlier category-pass timings kept in the receipt. Daily intake ([IU19](../plans/2026-12-11-likeness-open-topics.md#intake)) must verify complete phase coverage and comparable daily/rebase timings. |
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
The Dec 6 selection requires two usable independent reference photos after
excluding the candidate and duplicates for a normal initial score. In a
two-photo trusted named folder without an existing valid core, assess the
two independent photos against each other and mark the one-reference
small-folder exception. Preserve its protected name even below the
ordinary new-group formation count. A singleton or duplicate-only set
cannot independently score itself. Representative selection, independence
criteria and convincing conflicts remain open; see
[open design decisions](#open-design-decisions).

The user selected one reference contribution for a near-duplicate set,
not one contribution per file with different bytes. When scoring a member,
exclude its set's contribution so near-duplicates cannot validate each other.
Keep individual source histories, scores and protection; do not deduplicate
or move the originals. Quality ranking and identifying such sets still
need a simple, bounded, tested rule. Physical Extras placement
for larger repeated sets remains deferred, not part of this selection.

The contribution is now selected as one actual best-quality usable photo,
not the set's averaged vector. Define the quality ranking and deterministic
ties using existing evidence before implementation; the near-duplicate
criterion and representative-selection cost still need proof.

If there is no reliable reference, keep the trusted association and a
specific unresolved reason. New unresolved arrivals belong in the named
identity's Review when usable matching evidence exists. Under the Dec 6
Held selection, new matching-unusable arrivals instead receive a named
Held disposition. Existing protected/core photos remain in place. Do not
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
| Identity protection | Lock a trusted named identity immediately on folder binding, including when its reference is unresolved; prevent automatic group merges. Preserve protected members and permit otherwise qualifying arrivals without unlocking it. |
| Core vote | The photo is eligible reference evidence; placement or protection alone does not grant a vote. |
| Placement | Gallery, Review or selected matching-unusable Held disposition, with a reason; Review/Held are not voting cores. Extras layout is still deferred. |

Initially trusted green, yellow and orange photos receive photo protection,
including nonvoters. An orange photo may vote when its evidence is usable
and independent and there is no convincing conflict; otherwise keep it
protected and nonvoting with a reason. Do not let a nonvoter enter a rebuilt
reference or rival core indirectly. Existing manual protection, workflow
selection and rejection decisions remain in force. Audit never silently
changes locks or votes.

Under the Dec 6 refinement, durable initial protection remains until the
user explicitly removes it. Skip protected photos as reassignment/removal
candidates in later reassessment and subsequent processing, rather than
repeatedly testing whether later scores should unlock them. Rival scoring
and nonmoving audit can still continue. Initial red/purple photos do not
receive automatic protection under this rule; existing explicit locks and
core safeguards still apply. Binding an identity does not invent an
unresolved photo's color or vote. Group merging may be revisited separately;
its removal is not selected. Keep this rule simple and refine it against
authorized test evidence before implementation.

For an initial trusted assessment, a reliably scored **unprotected,
non-core** photo below 0.05 is purple and enters the common matching pool
without requiring a known rival. Exactly 0.05 is not purple. Protected
photos and existing cores stay; an unavailable or unreliable score is not
purple. For other initial red cases, apply the selected unified
category color/gates to named Gallery/Review placement. Red alone does not
require Review, invent a reference vote, or authorize reassignment.

### 3. Match, place or hold

Use one category-aware color result for both display and score-based
decisions. A category's color boundaries are its score gates: do not stack a
second, conflicting numeric color threshold on top. Categories can initially
have different boundaries. Quality, independent evidence, ambiguity and
explicit human decisions are separate safeguards, not proof of identity.

The Dec 6 clarification rejects a hard-coded red-to-Review fallback.
Where the applicable category gates permit named Gallery, retain that
placement; use Review for an actual conflict or unresolved question.
Do not fill Review with photos merely because a global/legacy color
label disagrees with their category's admissible range. Implement and
display one category-aware gate/color result; calibrate it using authorized
evidence rather than invent successive special-case thresholds.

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
The Dec 6 small-folder selection preserves a bound trusted named identity
even below that formation count; do not treat it as an unasserted new group.
Its category and singleton/unscored placement need explicit refinement,
not an invented count-based identity or reference vote.

A released trusted-purple photo without a suitable placement waits in
`Various/review` with source history, reason and tags (selected named
import only; the rebase keeps trusted purples home since Dec 10). Retry it with the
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
| A named folder has no reliable reference. | Keep the association and continue unrelated folders: named Review for usable matching evidence, selected Held disposition when matching evidence is unusable; do not fabricate protection or votes. |
| A trusted named folder has two usable independent photos and no existing core. | Keep the identity protected and score each against the other under the marked small-folder exception; initial color determines photo protection, not voting by default. |
| A movable photo has a clearly stronger rival that cannot accept Gallery. | Use the rival's independently eligible Review; otherwise use `Various/review`, not a weaker Gallery merely because it can accept the photo. |
| A later audit finds a stronger rival for a protected photo. | Flag it for inspection; do not move or unlock it. |
| Rebase sees an unprotected, non-core orange photo. | Include it in the rebase pool; ordinary daily intake does not sweep it. |
| A trusted photo is initially red but not purple. | Named Gallery/Review follows the applicable category color/gates; red alone does not require Review. No automatic photo protection is granted by this rule. |

## Open design decisions

These are not permission to invent default values or add ad hoc exceptions:

1. Select and test category color boundaries beyond purple; the
   [category proposal](../art/trusted-identity-grouping-reassessment.md#dec-2-category-color-proposal)
   is not calibrated or approved. Artist-specific behavior remains separate
   from the current named-photo scope.
2. Specify how to form a reliable independent reference, resist repeated
   similar photos and identify a convincing conflict without using a photo
   or duplicate to validate itself. The normal two-reference minimum and
   two-photo small-folder exception are selected; their evidence/quality
   checks and singleton/category handling still need refinement and proof.
   One contribution per near-duplicate set is also selected; its criterion,
   representative and measured cost remain open.
3. Specify cross-category rival clarity and Review eligibility using the
   same category-aware gate/color model. Initial red placement follows it,
   not a separate red-to-Review rule; Review represents conflict or a real
   unresolved question. Validate remaining calibration against authorized
   runs rather than decide every hypothetical adjustment upfront.
4. Validate that the selected local unresolved recovery is necessary and
   implementable without an unbounded retry or unintended movement.
5. Define measurable recovery, false-merge, reference-contamination and churn
   acceptance bounds using leakage-safe evidence. Audit scope and cost need
   measurement; scores and earlier placements are not human identity truth.
6. Confirm C8 at fresh-run acceptance: placement must hold without
   appearance subgroups or family surnames, with names/history intact and
   per-photo rival and protected-conflict evidence still visible. Do not
   invent physical folders, duplicate originals or new naming thresholds.
7. Later, discuss and test the user's **Extras** concept for large trusted
   folders (Drakness/Drakniss examples): many similar photos may dominate
   the reference and depress other angle/pose scores. Consider an Extras
   bucket at Gallery/Review level with 944x1104 derivative support and
   without making every Extra a core voter. Reference weighting, selection,
   count limits and the entire directory layout remain proposals, not
   rules or permission to move/prune sources. IU10/RA2d own reference
   evaluation; IU16/RA2j retain structure/integration questions. Discuss
   incrementally in a later phase, not during this protection decision.
   The user subsequently connected this concept to the selected one-vote
   near-duplicate sets and considered moving large repeated sets to Extras.
   What counts as large, physical movement and acceptable processing cost
   are still undecided; smaller sets do not need a separate complex rule.
8. Implement the selected **Held semantic boundary** only after design and
   an approved increment: Held is matching-unusable, while Review has usable
   matching evidence with uncertainty. Reference ineligibility alone does
   not mean Held. Gallery, Review, Extras and Held are identity-level
   layout concepts to integrate incrementally, not an approved migration.
   Specify exact quality, scores/protection, recovery and 944x1104 derivative
   availability without inventing face evidence or moving existing locks.
   IU10/RA2d and IU16/RA2j retain rule/proof and integration ownership.

Change a rule in the processing contract first, update this design and its
examples, implement it as one increment, then test both entry points and
update the current state. Do not leave competing policy descriptions in plans.
