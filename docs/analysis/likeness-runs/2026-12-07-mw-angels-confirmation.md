# MW Angels, Dec 7: single trusted assessment confirmed

| Field | Value |
| --- | --- |
| Universe | `mw-angels-20261207-01` (new, empty) |
| Input | Same as the [Dec 5 baseline](2026-12-05-mw-angels-blocked.md) and [Dec 6](2026-12-06-mw-angels-auto-protection.md): 910 photos in 20 folders |
| Code | `b767ecffd` (slice 1, C1 single trusted assessment, C11 admission timers, re-plan timing fix) |
| Command | Fresh LEAN `normal-rebase` preview with `--preparation-workers 3`, then apply with `--sandbox-apply-draft`, the installed check and the Gallery check |
| Logs | Universe `preview-console.log` and `apply-console.log`; chain runner in ignored `tmp\universe-chain.ps1` |
| Status | Preview and apply exited 0; installed and Gallery checks pass at `b767ecffd` (see [Checks](#checks)) |

## Preview compared with earlier runs

| Measure | Dec 5 | Dec 6 | Dec 7 | Source |
| --- | ---: | ---: | ---: | --- |
| Preview wall time (s) | 10,975 | 19,718 | 1,332 | Chain logs |
| Preparation (s) | 1,005 | 956 | 1,035 (3 workers) | `phaseLog` |
| `fresh-source-measurement` (s) | 1,309 | 264 | 177 | `phaseLog` |
| `bounded-two-round-admission` (s) | 8,646 | 18,485 | 105 | `phaseLog` |
| of which post-settle trusted reassessment (s) | did not run | not timed | 102.9 | Admission `steps` |
| Settle: moved / released / flagged | 0 / 0 / 108 | 0 / 0 / 87 | 0 / 0 / 87 | Receipt |
| Protected photos | — | 850 | 850 | `initialTrustedCoreContinuity` |
| Lost cores | 3 | 0 | 0 | Receipt |
| Released to a rival | 20 | 0 | 0 | Receipt |
| Conflicts in continuity | 30 | 112 | 106 | Receipt |
| Recovery retirements | — | — | 0 | `trustedRecovery` |
| Final statuses: supported / hold / rival | 756 / 3 / 20 (of 779 voters) | 850 / 45 / 12 | 850 / 46 / 11 | `trustedFinalSourceAssessment` |
| Publication blocked | yes | no | no; 0 blockers of any kind | Receipt |

Receipt: `_reports\runs\normal-rebase-mw-angels-20261207-01-preview.json`.

## Observations

- **The single trusted assessment removed the slow admission.** Admission
  fell from 18,485 s to 105 s. The other admission steps together took
  about 2 s; the post-settle trusted reassessment of all 907 photos took
  the other 103 s, 98 percent of admission
  ([C2](../../design/likeness-processing.md#areas-of-concern)).
- **Protection held:** 850 protected, 0 lost, 0 released, and no recovery
  proposals.
- **The post-settle pass changed one final status while settle moved
  nothing:** one rival became a hold (rivals 12 to 11, holds 45 to 46).
  The changed photo is the same Angelica Vale close-rival case seen on
  Dec 6 (0.263 to 0.267, margin 0.013 to 0.010), now sent to its
  identity's Review as "close identity rivals need review".
- **Preparation now dominates the preview** at 1,035 of 1,332 s. It ran
  with 3 workers because of free memory; the earlier runs did not set
  workers.

## Apply and checks

| Step | Exit | Wall (s) |
| --- | ---: | ---: |
| Apply (`--sandbox-apply-draft`) | 0 | 1,666 |
| Installed check, main worktree | 1 | 1 |
| Installed check at `b767ecffd` | 0 | — |
| Gallery check at `b767ecffd` | 1 | 108–125 |
| Gallery check, main worktree | 0 | 134 |

Applied receipt: `_reports\runs\normal-rebase-mw-angels-20261207-01.json`.
Apply phases: preparation 9 s (reused from the preview), measurement
180 s, admission 102 s (recomputed,
[C10](../../design/likeness-processing.md#areas-of-concern); now cheap),
publication 1,361 s.

- **Placement of all 910 photos:** 850 in their home Gallery (all 850
  protected photos); 43 in `Various/review` ("requires identity review");
  4 in another identity's Review (non-voting holds and the close-rival
  case); 13 in another identity's Gallery (11 clear-rival matches and 2
  qualified matches of unprotected photos).
- **187 protected photos carry rival-conflict evidence**, most in Petra
  Cole (31), Angelica Vale (28), Zara Lane (24), Adrianna Cruz (18) and
  Amara Cross (15). 159 of them failed the post-settle re-score and were
  kept. Dec 6 recorded 174.

### Checks

The background code-retirement agent (C17) edited receipt-bound shared
files, including `tools\art\likeness.py` at 12:34, while the chain ran.
The apply had loaded its modules at the start, so it ran entirely on
`b767ecffd`, but it finished at 12:37 and wrote the Gallery report
stamps by hashing the edited files on disk.

- The installed check in the main worktree refused safely ("policy,
  configuration or shared implementation changed"). Run from a git
  worktree at `b767ecffd`, it passed: 910 source rows, 910 moves,
  6 viewers, 0 retired identity folders.
- The Gallery check from the `b767ecffd` worktree reported "OUT OF SYNC:
  derivative-backed gallery reports need refresh" and exited 1, because
  those stamps hash the edited files. From the main worktree, with the
  edited files, it exited 0: 0 renames, 0 derivatives pending, 0
  actionable diagnostics, 22 intentional framing exclusions.
- Neither result is a layout defect. Lesson: do not edit receipt-bound
  code while a Universe chain still has steps to run; use a separate
  worktree for code changes.

## Not measured

- Visual acceptance of the Gallery.
- The cost of the post-settle pass with more candidates. Here admission
  routed 3.
