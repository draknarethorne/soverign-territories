# MW Angels, Dec 8: trusted rivals wait in Review

This measures the Dec 7 rival-placement rule on the current `normal-rebase`
path (SIMPLE workflow, `lean` profile): a trusted-folder photo that
independently matches another identity goes to that identity's Review as a
nonvoter, never straight into its Gallery. It repeats the
[C2 run](2026-12-07-mw-angels-c2.md) on the same input with the same
arguments, so placements can be compared directly. It does not test daily
`library.cmd` intake or the future shared assessment.

## Setup

| Field | Value |
| --- | --- |
| Universe | `mw-angels-rivalreview-20261207-01`, new empty disposable Universe; no earlier Universe data reused |
| Input | `B:\Most Wanted Backups\Most Wanted 2026-12-05 Angels`; 910 photos in 20 named folders |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean`; reset-only `--disposable-no-backup` |
| Git/code | `b22c76ed9` (rival placement); clean worktree. The receipt's implementation SHA-256 `f977495f...` matches the C2 run because it binds `normal_rebase.py` only; the change is in `named_intake.py` |
| Run ID | `mw-angels-rivalreview-20261207-01` |
| Machine | Harbor; about 6.9 GiB free memory, so the same per-run `--preparation-workers 2` override; machine settings unchanged |

The Universe was created and checked as for the C2 run (910 verified
photos, no rebase receipts). Preview used `--dry-run`; apply used
`--apply --sandbox-apply-draft`, with the C2 run's other arguments.

| Evidence | Binding |
| --- | --- |
| Universe manifest | SHA-256 `828a8a77f095b5439e81f6eeeb99496764b4659f3363535a387fd1d7c6ac4490` |
| Preview receipt | `_reports\runs\normal-rebase-mw-angels-rivalreview-20261207-01-preview.json`; SHA-256 `7f4c1dd9b1cd77089dc1c0179af73441a53df24c6939484f4a2119cf47a8e69e` |
| Applied receipt | `_reports\runs\normal-rebase-mw-angels-rivalreview-20261207-01.json`; SHA-256 `acdcd1cd4062bef4e4701545b178fc11226c8139410ac16fc4ff2b632a8de477` |

## Measurements

Wall times are from console-log file times, so they are approximate.

| Operation / phase | This run (s) | C2 run (s) |
| --- | ---: | ---: |
| Preview wall | about 1,663 | 1,616.8 |
| Preview admission | about 3 | 2.6 |
| Apply wall | about 1,660 | 1,691.9 |
| Apply admission | about 2 | 2.1 |
| Apply viewer-input sealing | 307.7 | not recorded separately |
| Gallery check | 97.1 | 108.4 |

Timing is unchanged within run-to-run variation; the rule changes only
where 12 files are written.

## Outcome

- The trusted assessment is identical to the C2 run on all 907 rows:
  850 supported, 45 held, 12 rival.
- Exactly 12 placements differ from the C2 run, all of them the rivals.
  Each moved from `Models/<rival>/gallery` to `Models/<rival>/review`.
  On disk after apply, all 12 are in the rival's Review, with no core use
  and no protection. Their Gallery admission evidence was not copied.
- The 12 rivals went to 9 identities: Angelica Vale (3), Dara Ives (2),
  Victoria Belzar (2), and one each to Valentina Rivers, Jacinta Alden,
  Fia Hadley, Anya Sloane and Adrianna Cruz. Their scores to the rival ranged
  from 0.228 to 0.546: Fia Hadley (0.546) and one Angelica Vale photo
  (0.425) are yellow, the other 10 orange, none green.
- Not blocked; `settleLostCoreWarnings` is empty and no person has
  `settleWarning`. Continuity: 850 protected, 0 released to a rival, 0 lost,
  106 conflicted.
- Apply moved 910 rows (58 to Review, up from 46), with 0 duplicate archives,
  0 junk dispositions and 0 retired identity folders.

## Checks and limits

| Check | Result |
| --- | --- |
| `cmd /c bin\check.cmd` with `.venv-processing\Scripts` on `PATH` | Passed before the pushed commit |
| Likeness suites (fresh integration, reconciliation, rebase, recaps, Review Gallery, import) | 661 tests passed, 1 expected failure |
| `universe-sandbox.cmd --check` before the rebase | Passed: 910 verified photos |
| `normal-rebase.cmd --check` | Passed: 910 source rows, 910 moves, 6 viewers, 0 retired identity folders |
| `people-gallery.cmd --root <Working> --cache <Working cache> --check` | Passed: 9,260 files (5.0 GB) sealed in 97.1 s |

No Production change, source modification, Universe reset or pruning
occurred. No browser, visual identity or human acceptance was performed;
whether the 12 photos belong to the rival or to their own folder is a human
Review decision.
