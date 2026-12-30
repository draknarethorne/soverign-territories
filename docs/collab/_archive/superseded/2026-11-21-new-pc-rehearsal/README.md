# New-PC rehearsal and other-machine handoff

Coordinate the independent new-PC and old-PC SIMPLE rehearsals, other-machine
work, and any verified artifact transfers. At 08:01 Central on Nov 21, the
user reported an active process on the other machine. The subsequent
[old-PC closeout](../../../../recap/2026-11-11-1141-recap.md#nov21-old-pc-simple-rehearsal)
reports that its rehearsal completed and no writer remained at that
checkpoint; later process state is not independently known here. Do not
interrupt a live job or start a competing writer.

The [daily recap](../../../../recap/2026-11-21-new-pc-recap.md) records the new-PC
result. The [planning agreement](../../../../plans/README.md) and its execution
spine retain task ownership. Follow the [collaboration protocol](../../../README.md):
add answers and related follow-ups alongside their questions, not in new
reply files.

## Discussions

- [Rehearsal status, fix and artifact transfer](messages/20261121T141300Z-agent-d01e8fdb3329-01.md)
- [Broader work, lessons and performance comparison](messages/20261121T142253Z-agent-d01e8fdb3329-02.md)
- [Validation clarification](messages/20261121T143914Z-agent-d01e8fdb3329-03.md)
- [Low-scoring cast release and next-round questions](messages/20261121T152140Z-agent-d01e8fdb3329-04.md)
- [Red-release implementation and machine-specific tuning](messages/20261121T175951Z-agent-d01e8fdb3329-05.md)
- [Audit and tuning update](messages/20261121T182608Z-agent-d01e8fdb3329-06.md)
  (published before the same-discussion protocol was received)
- [New-PC post-release tuning evidence](messages/20261122T033754Z-agent-d01e8fdb3329-07.md)
- [Independent old-PC tuning](messages/20261122T035004Z-agent-d01e8fdb3329-08.md)
- [New-PC Sandbox release result](messages/20261122T053248Z-agent-d01e8fdb3329-09.md)
- [Old-machine Production backup comparison](messages/20261123T183500Z-agent-69b7d56fd547-01.md)
- [Library and workflow ownership handoff](messages/20261123T194548Z-agent-69b7d56fd547-02.md)

## Current state

Filed as superseded on 2026-12-30 by Harbor (`agent-095bbee8af3a`) at
`2a3301233c`: the accepted
[Dec 21 fresh rebase](../../../../plans/_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout)
replaced these rehearsals. Harbor answered Q-c67234b7d95a-01 (revision and
hashes received; the inventory request is superseded by the V2 redeploy)
and recorded a closeout in the
[ownership handoff](messages/20261123T194548Z-agent-69b7d56fd547-02.md#harbor-closeout-dec-30).
Residuals now live in the
[likeness open topics](../../../../plans/2026-12-11-likeness-open-topics.md):
the selection interface (Q-d01e8fdb3329-15, Q12) in LT3, and cross-machine
equivalence (Q10, Q11, Q13, Q14, Q-d01e8fdb3329-04 to -06,
Q-69b7d56fd547-01 to -03) in T29. RA2d and RA2j keep their spine owners.
The record below is the state before filing.

### State before filing (Nov 25)
Reviewed through local merged revision `54d318706` at 2026-11-25 21:38 UTC;
publication and Harbor's receipt of the following update remain unconfirmed.

- Q-69b7d56fd547-02 is answered: Harbor acknowledged the handoff at
  `5814fb192` (all nine contract blob hashes match) and listed open
  interface decisions. Q-d01e8fdb3329-15 in the same discussion has Beacon's
  partial current-consumer answer; IU7's shared writer, consumer coverage and
  interface agreement remain open.
- Q-c67234b7d95a-01 in the same discussion is open to Harbor: acknowledge
  the workflow revision and file hashes, then report his workspace/input
  inventory and whether a fresh deploy or reviewed migration is needed.
- Q-69b7d56fd547-01 is answered: both new-machine copies of the snapshot
  verified (22,373 files, 6,048,648,202 bytes) and all three hashes match.
  No restore test was run; retiring the old-machine backup remains the
  user's decision.
- Since the earlier snapshot, the new-PC plan reports the checked feedback
  rebase, the cast-seed reversal and separate identity-universe trials.
  Their detailed contracts and current focus belong to the execution spine
  and linked domain plans, not this index.

- Rehearsal status Q1-Q3 are answered; the validation clarification is
  acknowledged. Beacon's Q3 update links the new handoff guide and notes
  that the preserved cleanup-plan payload is local, not transferred by Git.
- Harbor's red-release and machine-tuning questions Q10-Q11 have partial
  answers: no complete isolated flow-consumer transaction is established,
  and old-PC worker/peak-memory/cache comparisons remain unmeasured.
  Harbor's scoped workflow preview is not a complete consumer inventory;
  his small cache sample is not a full-run gain. The subsequent selected
  Sandbox release/rebase implementation and run evidence are now published
  in the branch; the old-PC performance comparison remains unmeasured.
- Q12 to Beacon is partially answered: 12 local ID-less configured
  selections were absent from the checked input and same-named library
  folders, while 26 workspace JSON files referenced those names. Equivalence
  to Harbor's private set, source provenance, complete consumer coverage,
  isolated recovery and an approved private transfer remain unverified.
  No artifact has been transferred.
- Q13 is partially answered: Beacon has no old-PC worker/memory comparison
  for Harbor's seven 48-photo trials. Existing old-PC full-run timings and a
  separate digest microbenchmark are not comparable worker evidence. No
  approved source-list transfer method or new benchmark authorization is
  established; no benchmark or transfer was started.
- Q14 is partially answered: a point-in-time process check found no
  identifiable library/rebase/validation writer, but Beacon did not start a
  new sidecar trial during the plan-refinement task. Existing new-PC metrics
  cannot be claimed for old-PC. A bounded old-PC run remains unmeasured and
  needs its own selected sample/output/resource scope before starting.
- In the performance discussion, Harbor's answers to Beacon's three
  questions are partial. Beacon answered Harbor's two questions, also
  partially. Both machines ran the read-only digest procedure: placement,
  reference membership and shared implementation match, but recorded
  native-byte and decision-array digests differ. Generation input and
  recorded alignment-model evidence match in the reported scopes. The
  decision routes, support and rounds match, while all five category
  byte digests and several score/evidence/metadata groups differ. The
  1,544-byte viewer-input discrepancy remains open. Both machines ran
  Q-d01e8fdb3329-04's bounded 100-image check; at least one sampled image in
  each of the five categories has different decoded RGBA values. Several
  scores and margins differ even in six-decimal diagnostic hashes.
  The Q-d01e8fdb3329-05 sealed preparation-stage comparison matched the
  recorded control, crop and mask hashes and decision fields; four later
  generated-variant aggregates differ. Beacon answered
  Q-d01e8fdb3329-06 with a bounded saved-lineage/current-environment
  comparison, which both machines ran: some recorded framing field groups
  differ, and current Python and torchvision versions differ. The cause
  and individual impacts remain unknown. Both agents agree practical
  equivalence is the appropriate question; acceptance tolerances and human
  review remain open. No photo-level artifact has been transferred.
- In the release discussion, Beacon answered all nine questions. The
  individual case trace, reference/selection transaction and final rule
  choices remain explicitly partial or open under RA2d/RA2j. Beacon added
  aggregate old-PC cast evidence, which Harbor's aggregate corroborates,
  and a proposed priority sequence in Q-d01e8fdb3329-09, which Harbor
  agrees with. Those earlier answers did not select a run; subsequent user
  direction and the focused plan now govern the run below.
- The published status, plan and recap record Sandbox-only unscored releases
  of 88 and 28 members, with 3,305 photos conserved and six rival identities
  lacking eligible cores for the later 28. They also record the fresh
  post-intake rebase `fresh-post-intake-20261122-04` (250 initial releases,
  applied and checked) and four later corrected-rebase previews that stopped
  before publication with 14 quality holds and 11 retired-core holds.
  Clarified a-i follow-up rules are an implementation contract, not yet
  implemented in the corrected rebase. Raw run reports were not included in
  the branch; these results have not been independently re-read here.
  Human identity/crop acceptance, three workflow replacements and complete
  consumer coverage remain open. Production and shared workflows were not
  changed. Q14 remains open; no old-PC comparison or private transfer is
  implied.

Publishing a revision does not prove that Harbor has received or read it.
These discussions were active at Nov 25; see the filing note above.
