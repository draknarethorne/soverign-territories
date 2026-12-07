# MW Duvals, Dec 7: slow admission no longer reproduces

This run re-ran, on current code, the smallest input that had a slow
admission on older code. On Dec 5 the same source folder took 976 s in
admission and was publication-blocked
(`duvals-most-wanted-20261205-01`, code `51e69dd21`, before slice 1 and
C1).

## Setup

| Item | Value |
| --- | --- |
| Universe | `B:\Sovereign Territories Universes\mw-duvals-20261207-01`, new and empty; manifest SHA-256 `1dc8bcf7…224f` |
| Input | `B:\Most Wanted Backups\Most Wanted 2026-12-04 Duvals`: 380 photos in 13 named folders, the Clean set plus the Mauve and Molly Duval look-alike pair |
| Code | `ddca3d5b4`, which includes slice 1 and C1 |
| Command | Same flags as the [Clean run](2026-12-07-mw-clean-timers.md), with the machine default of 4 workers |
| Receipt | `_reports\runs\normal-rebase-mw-duvals-20261207-01-preview.json`, SHA-256 `3B32C461…9268` |
| Console | `preview-console.log` in the Universe root |

## Measurements

The preview took 695 s and exited with 0. Only a preview was run, with no
apply.

| Stretch (console clock) | Seconds |
| --- | ---: |
| First pass: inventory, preparing 380 images, measuring and the single trusted assessment, until admission starts at 11:39:43 | about 602 |
| First admission | 16.4 |
| Formation replan: inventory, measuring, trusted assessment, second admission | 75 |

Admission sub-steps from the receipt (the replan pass):

| Step | Seconds |
| --- | ---: |
| selected recovery | 0.18 |
| two-round admission | 0.04 |
| non-voting duplicates and held reconsideration | 0.00 |
| settle | 0.03 |
| post-settle trusted reassessment | 16.25 |
| trusted red and recovery checks | 0.78 |
| unformed sources and release bindings | 0.00 |

Outcome counts:

- 380 source rows and 380 proposed moves.
- 12 frozen identity cores.
- 3 admission candidates; 377 photos are trusted sources.
- 2 photos held.
- 9 trusted red candidates.
- 0 apply-blocking collisions, and publication was not blocked.

## Comparison with Dec 5

| | Dec 5 (`51e69dd21`) | Dec 7 (`ddca3d5b4`) |
| --- | ---: | ---: |
| Source rows | 339 | 380 |
| Admission (seconds) | 976 | 17.3 |
| Publication blocked | Yes | No |
| Category replan | No | Yes |

The source folder is the same, but the row counts differ. This run
measured all 380 photos. Why the Dec 5 run had 339 rows was not
investigated.

## Findings

1. On this input, the slow admission is gone. With the withdraw-and-reassess
   loop removed (C1), admission falls from 976 s to 17 s, and the
   publication block does not recur.
2. The post-settle trusted reassessment is now the only admission step of
   note. It grows with the number of trusted photos: 6.1 s for 243 and
   16.3 s for 377.
3. Preparing the images still takes most of the run, at about 520 s for
   380 photos with 4 workers.
4. The formation replan ran again and cost 75 s, which is concern C4.

## Not measured

- Apply.
- Peak memory.
- MW Angels on current code. The Dec 6 MW Angels run had slice 1 but not
  C1, so whether C1 also removes its 18,485 s admission is not yet shown.
