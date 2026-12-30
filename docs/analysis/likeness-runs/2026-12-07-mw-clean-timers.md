# MW Clean, Dec 7: admission timers

First run with the admission sub-step timers from
[concern C11](../../design/likeness-processing.md). The input is small, so
this run tests the timers. It was not expected to reproduce the slow
MW Angels admission.

## Setup

| Item | Value |
| --- | --- |
| Universe | `B:\Sovereign Territories Universes\mw-clean-20261207-01`, new and empty |
| Input | `B:\Most Wanted Backups\Most Wanted 2026-12-01 Clean`: 246 photos in 11 named folders under `Various` |
| Code | `ddca3d5b4`; implementation SHA-256 `e54bfee8…f838` |
| Command | `bin\normal-rebase.cmd` with the Dec 6 flags (`--profile lean --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup --dry-run`) plus `--preparation-workers 3` |
| Receipt | `_reports\runs\normal-rebase-mw-clean-20261207-01-preview.json`, SHA-256 `48F65372…8906` |
| Console | `preview-console.log` in the Universe root |

The first attempt used the default of 4 workers. It stopped after 3 s
without writing anything, because 4 workers need 11 GiB of free memory and
only 9.93 GiB was free. Its log is kept as
`preview-console-attempt1-memory-stop.log`. The retry used 3 workers.

## Measurements

The preview took 603 s and exited with 0. Only a preview was run, with no
apply.

| Stretch (console clock) | Seconds |
| --- | ---: |
| First pass: inventory, preparing 246 images, measuring and the single trusted assessment, until admission starts at 10:55:39 | about 547 |
| First admission | 6.0 |
| Formation replan: inventory, measuring, trusted assessment, second admission | 47 |
| Report and recap | under 1 |

Admission sub-steps from the receipt (the replan pass):

| Step | Seconds |
| --- | ---: |
| selected recovery | 0.12 |
| two-round admission | 0.03 |
| non-voting duplicates and held reconsideration | 0.00 |
| settle | 0.02 |
| post-settle trusted reassessment | 6.10 |
| trusted red and recovery checks | 0.86 |
| unformed sources and release bindings | 0.00 |

Outcome counts:

- 246 source rows and 246 proposed moves.
- 10 frozen identity cores.
- 3 admission candidates; the other 243 photos are trusted sources.
- 2 photos held.
- 21 trusted red candidates.
- 0 apply-blocking collisions, and publication was not blocked.

The run reports five report-only named-cohesion warnings, for example
4 of 28 Petra Cole photos score below 0.15 against the rest.

## Findings

1. The timers work. Every admission step is recorded and printed with a
   timestamp.
2. This input does not reproduce the slow admission. Admission took 7 s,
   compared with 18,485 s for MW Angels. The step that took longest was
   the post-settle trusted reassessment, at 6.1 s, which is the step
   [C1](../../design/likeness-processing.md) left in place.
3. Preparing the images took most of the run, at about 500 s for 246
   photos with 3 workers.
4. The formation replan repeats measuring, the trusted assessment and
   admission once. That cost 47 s here. It ran because three named folders
   (Freya Hadley, Frita Hadley and Lora Cross) are not in their required
   category.
5. Measurement gap: after a replan, the receipt's `phaseLog` holds only the
   replan pass. It shows 4.6 s for preparation because the second pass
   reuses the first pass's preparation, and the first pass's ~547 s are
   not in the receipt. Only the console clock shows them. Fixed after this
   run: superseded passes are now kept in `formationReplanPhaseLogs`.

## Not measured

- Apply.
- Peak memory.
- The slow MW Angels admission. That needs an input that combines small
  look-alike folders with established identities.
