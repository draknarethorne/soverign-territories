# Duvals, Dec 8: red trusted photos stay in their named Gallery

Verification Universe `duvals-20261208-02`. This run is a fresh, disposable
Universe with no earlier metadata reused. It checks the Molly/Mauve fix
recorded in the [delivery plan](../../plans/_archive/completed/2026-12-02-likeness-delivery.md)
parking list.

| Field | Value |
| --- | --- |
| Input | `B:\Sovereign Territories Intake\Duvals 2026-12-05`, 134 photos (same as `duvals-20261208-01`) |
| Code | `189b98c8d` + uncommitted worktree (red gallery-nonvoting rule, unprocessable holds, preflight) |
| Profile | SIMPLE `normal-rebase`, LEAN, 2 workers |
| Timings | Preview 148 s, apply 167 s, check 1 s, people-gallery check 12 s |
| Storage | 1.14 GB (Working tree) |
| Result | All steps passed; publication not blocked; 4 empty source folders removed |

## Change under test

A trusted photo that is red but not purple (0.05 ≤ own < 0.15), with no
close or higher rival, now stays in its named Gallery as a nonvoting,
unprotected photo. It no longer falls through to the ordinary Review floor
and lands in `Various\review`. Purple photos are still released.

## Placement compared with `duvals-20261208-01`

| Folder | Band | `-01` destination | `-02` destination |
| --- | --- | --- | --- |
| Models/Molly Duval | red (26) | Various | Molly's Gallery (nonvoting) |
| Models/Molly Duval | purple (24) | Various | Various (unchanged) |
| Models/Mauve Duval | red (3) | Various | Mauve's Gallery (nonvoting) |

Totals: Molly has 79 in her Gallery (53 protected + 26 red nonvoting) and 25
in Review (24 purple + 1 quality hold). Mauve has 30 in her Gallery. The
catalogue holds 134 photos, 2 people and 80 protected photos. There are no
rivals and no cross-placement. The audit raised 34 flags (29 orange, 5 red;
33 Molly, 1 Mauve), which are warnings only. Red-release diagnostic
candidates fell from 46 to 23.

Publication took 151 s of the apply. Product and workflow staging took 104 s
and viewer finalization 39 s.
