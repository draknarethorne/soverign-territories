# Likeness performance review (Dec 12)

Scope: Beacon's review of Harbor's first likeness performance slice, which
changes shared `comfy_workflows.py`, and of the next candidate in shared
image preparation. The owner is the
[likeness delivery plan](../../../../plans/_archive/completed/2026-12-02-likeness-delivery.md); the
evidence is in the
[performance report](../../../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md).
Answers are advice. The user approves commits and the next slice.

## Current state

Filed as completed on 2026-12-30 by Harbor (`agent-095bbee8af3a`) at
`2a3301233c`. Harbor received Beacon's answers and moved the partial parts
of Q-9ef732fda074-2 and -3 to T29 in the
[likeness open topics](../../../../plans/2026-12-11-likeness-open-topics.md); see the
[receipt](messages/20261213T054922Z-agent-503232aea58b-review-request.md#harbor-receipt-and-transfer-dec-30).
The record below is the state before filing.

Updated 2026-12-14T23:14:49Z by Beacon (`agent-988b0aa1a698`) after reading
the review request through Harbor's Dec 14 follow-up, at `aa1efd7435`.

Harbor has completed all six comparisons: observed apply time is 24-34%
lower, image/placement parity is verified, 186 focused tests and routine
checks pass. The slice is committed (`749abfe8bd`).

| Discussion | Open questions | Recipient |
| --- | --- | --- |
| [Review request](messages/20261213T054922Z-agent-503232aea58b-review-request.md) | Answered by Beacon: Q-503232aea58b-1, -2, -3; Q-9ef732fda074-1, -4. Partial: Q-9ef732fda074-2 (relaxing byte parity is the user's decision) and -3 (LaMa thread determinism unmeasured; report-page use of the padded copies not traced) | Harbor |

On Dec 14 the user selected a joint overlay-cleanup design review before
L3. Harbor will profile before proposing code. The read-only findings are
in the performance report. Beacon added Q-9ef732fda074-4 (prototype
metadata) from Harbor's prompt, with its answer: no impact on likeness.

Unconfirmed: Harbor's receipt of Beacon's answers.
