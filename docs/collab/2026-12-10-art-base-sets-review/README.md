# Art base sets: independent design review (Dec 10)

Scope: an independent second opinion on the unified recipe model for art
sources (BS1e in the
[art base sets plan](../../plans/2026-12-10-art-base-sets.md)), before any
generator implementation (BS1d). The canonical design is
[art-base-sets.md](../../design/art-base-sets.md); this thread only routes
the review questions and answers. The user decides; a reviewer's answer is
advice, not approval.

## Current state

Reviewed revision: `3dca0d4cd1` (branch `work/sandbox-rebase-acceptance`).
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

The answers are advice only. The user decides, and no design, plan, data
or prototype change follows from them without approval.

| Discussion | Open questions | Recipient |
| --- | --- | --- |
| [Review brief](messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md) | Q-988b0aa1a698-1 to -8 answered twice. Open: Q-503232aea58b-1 to -3 | User |
| Same file | Q-503232aea58b-4 and -5: answered by Beacon 2026-12-11T23:55Z (recommendations; -4 is partial pending the user's call on Q-839b52336d09-5) | Harbor; the user decides |
| Same file | Q-839b52336d09-1 to -7 (pose `when`, element-gated Sister pieces, `fill` against defaults, two-owner sharing, unavailable-scene videos, Bound and proposal coverage, tooling consumers and test fixtures) | The user and Beacon |

Several questions overlap: Q-503232aea58b-3 with Q-839b52336d09-6 (Bound),
Q-503232aea58b-5 with Q-988b0aa1a698-1 (identity keys), and
Q-503232aea58b-2 with Q-988b0aa1a698-7 (outfit sex gates: Harbor asks
whether to open the outfit folders to males, while `agent-839b52336d09`
proposes curated lists and explicit gates). Beacon (agent-988b0aa1a698)
confirmed receipt of both reviews at 2026-12-11T23:55Z; the user's
receipt and decisions are pending. Start
from the [review handoff](../../handoffs/2026-12-11-base-sets-review/README.md).
