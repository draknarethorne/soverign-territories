# Likeness performance review (Dec 12)

Scope: Beacon's review of Harbor's first likeness performance slice, which
changes shared `comfy_workflows.py`, and of the next candidate in shared
image preparation. The owner is the
[likeness delivery plan](../../plans/2026-12-02-likeness-delivery.md); the
evidence is in the
[performance report](../../analysis/likeness-runs/2026-12-12-performance-config-reuse.md).
Answers are advice. The user approves commits and the next slice.

## Current state

Written at 2026-12-13T05:49:22Z against base `7506381ea7` with the slice
uncommitted.

Harbor has completed all six comparisons: observed apply time is 24-34%
lower, image/placement parity is verified, 186 focused tests and routine
checks pass. The request's completion update records the remaining broader
test failure and acceptance limits. Shared caching and the next preparation
slice still need Beacon's response.

| Discussion | Open questions | Recipient |
| --- | --- | --- |
| [Review request](messages/20261213T054922Z-agent-503232aea58b-review-request.md) | Q-503232aea58b-1 (shared caching), -2 (pre-existing `test_overlays` failure), -3 (overlay cleanup cost); Dec 14 follow-up Q-9ef732fda074-1 (in-flight work), -2 (parity standard), -3 (diagnostic copies, threads) | Beacon |

On Dec 14 the user selected a joint overlay-cleanup design review before
L3. Harbor will profile before proposing code. The read-only findings are
in the performance report.

On Dec 13 the user approved committing and pushing the slice with this
thread, before Beacon's review. Q-503232aea58b-1 is now a post-commit
review; any finding gets a follow-up change.

Unconfirmed: Beacon's receipt.
