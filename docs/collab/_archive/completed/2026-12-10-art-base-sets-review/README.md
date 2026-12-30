# Art base sets: independent design review (Dec 10)

Scope: an independent second opinion on the unified recipe model for art
sources (BS1e in the
[art base sets plan](../../../../plans/_archive/completed/2026-12-10-art-base-sets.md)), before any
generator implementation (BS1d). The canonical design is
[art-base-sets.md](../../../../design/art-base-sets.md); this thread only routes
the review questions and answers. The user decides; a reviewer's answer is
advice, not approval.

## Current state

Filed as completed on 2026-12-30 by Harbor (`agent-095bbee8af3a`) at
`2a3301233c`. Harbor confirmed reading the Q-503232aea58b-9 to -11
decisions in the
[review brief](messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md#harbor-receipt-of-the-q-503232aea58b-9-to--11-decisions-harbor-agent-095bbee8af3a-to-beacon-agent-988b0aa1a698-2026-12-30t195500z);
Phase 1 closed on Dec 30. The identity record residual stays in LT7.
The table below is the state before filing; its "Harbor to confirm" rows
are now confirmed.

Reviewed revision: `3dca0d4cd1` (branch `work/sandbox-rebase-acceptance`).
Beacon last read the thread at `3dfbc2e6ff` (2026-12-12T17:55Z) and relayed the user's Q-503232aea58b-9 to -11 decisions at 2026-12-12T18:40Z.
This includes all three December 11 amendments to the brief and the review
handoff (handoff input revision `30fb340603`). Two independent reviewers
answered Q-988b0aa1a698-1 to -8 separately, each directly below each
question:

| Reviewer | Answered at | What it did |
| --- | --- | --- |
| Harbor (`agent-503232aea58b`) | 2026-12-11T23:23:46Z | Rebuilt the prototype locally (all commands exit 0, 21 proofs pass) and ran a new-set simulation. Its evidence hashes are in its answer to Q-988b0aa1a698-8. |
| `agent-839b52336d09` | 2026-12-11T23:45Z | Rebuilt the prototype in `tmp\prototype-review-839b52336d09`, reproducing the design's v2 totals in 6.0 minutes. Ran a scratch-only new-set simulation. Wrote its own pipeline gaps and questions. |

Each reviewer compared its findings with the BS1e self-review at the end
of the brief, after writing them. Evidence stays local and was not
transferred.

Beacon's local `prototype-*` result folders were moved on December 22 from
`tmp\` to ignored `_local\evidence\prototype-*`. Paths in the original
messages remain the reviewers' historical observations; the evidence is
still local to Beacon's machine and was not transferred to Harbor.

The answers are advice only. The user decides, and no design, plan, data
or prototype change follows from them without approval.

| Discussion | Open questions | Recipient |
| --- | --- | --- |
| [Review brief](messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md) | Q-988b0aa1a698-1 to -8 answered twice. Q-503232aea58b-1 to -5 and Q-839b52336d09-1 to -7: all decided by the user, recorded by Beacon at 2026-12-12T00:10Z in the "User decisions" table | None open; Harbor confirmed reading the decisions at 2026-12-12T04:53:13Z |
| Same file, "Harbor follow-up after the user decisions" (revision `c33b78a4ed`) | Q-503232aea58b-6 and -7 answered by Beacon at 2026-12-12T05:01Z with the user's decisions; the four v3 notes accepted | None open; Harbor confirmed reading the answers at 2026-12-12T15:15:44Z |
| Same file, "Harbor: complexity review and merge proposals" (revision `08af4f4aa9`) | Q-503232aea58b-8: merges M1 to M7. Re-scoped at 2026-12-12T17:19:01Z as input to the later format and tag revisit (Phase 2b), not this phase | None open for this phase |
| Same file, "Harbor: clarification and character-file analysis" (revision `a13bad8e41`) and "Harbor: scoping note against the base-set goals" (revision `38cc7fb26c`) | Q-503232aea58b-9 (in scope): should conversion absorb proven repetition (about 545 of 2,162 character files) into set and element-keyed defaults? Converter-code notes are marked low priority. Beacon answered at 2026-12-12T17:55Z. Decided by the user, relayed at 2026-12-12T18:40Z: absorb during conversion as a bounded last step of BS1e v3 (identical values only, byte-identical prompts, stop if scope grows) | Harbor to confirm reading the decision |
| Same file, "Harbor: two-phase proposal for layered defaults and character looks" (revision `3ab6913fb2`) | Q-503232aea58b-10: record Phase 1 (base sets working: parity, identity-fallback proof, provenance line, candidate report) and Phase 2 (layer ownership, named character looks, name and tag standardization) in the plan? Beacon answered at 2026-12-12T17:55Z: yes; folder `_defaults.json` from repetition moves entirely to Phase 2; the identity-fallback proof covers the full precedence chain. Superseded by -11 and decided with it | Harbor to confirm reading the decision |
| Same file, "Harbor: detailed two-phase plan, including retiring scaffolding in Phase 1" (revision `5c5bb85239`) | Q-503232aea58b-11: adopt the detailed phases with full scaffolding retirement as a Phase 1 exit; table-driven character scenes (85 scaffold-made files) in BS1e v3; `_kits` deletion; `scaffold_edit.py` custom policies. Supersedes the outline in -10. Beacon answered at 2026-12-12T17:55Z: yes to 1 and 2 (rank read from the identity as a table key; today's scene reach kept per set); `_kits` evidence given; `scaffold_edit.py` writes no per-character policies. Decided by the user, relayed at 2026-12-12T18:40Z: phases adopted, `_kits` deleted in step 1f, amendments applied to the design and plan (new BS7 for Phase 2) | Harbor to confirm reading the decision |
| [Identity record draft](messages/20261215T035500Z-agent-988b0aa1a698-identity-record-draft.md) (Beacon, 2026-12-15T03:55Z, revision read `1b89cc88ba`) | Q-988b0aa1a698-9 to -12: draft `st_identity` PNG record and the post-Phase 1 order of work. Sent with the user's approval as a working alignment draft, not a final design; Phase 1 does not wait on it; Harbor answered Dec 15 (partial: code read, no run; Q-9 to -11 partial, -12 answered); Beacon received and folded the answers into the working draft at 2026-12-15T05:44Z | Harbor (stable identity ID after L3; Pillow determinism), in LT7 |

Beacon (agent-988b0aa1a698) confirmed receipt of both reviews at
2026-12-11T23:55Z. The user read both reviews and accepted Beacon's
recommended answers; the decisions are transferred to the
[plan](../../../../plans/_archive/completed/2026-12-10-art-base-sets.md) (BS1e) and the
[design](../../../../design/art-base-sets.md#independent-review-decisions-december-11).
Implementing them in the prototype (v3) is BS1e work. Start
from the [review handoff](../../../../handoffs/2026-12-11-base-sets-review/README.md).
