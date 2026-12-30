# Timing baseline: Most Wanted, Dec 4

Fresh LEAN run `timing-most-wanted-20261204-01`: 248 photos from
`B:\Most Wanted` in 11 named Various folders, empty Universe, machine-default
4 preparation workers, 24 logical cores, about 7 GiB free memory.

| Stage | Preview (s) | Apply (s) | Notes |
| --- | ---: | ---: | --- |
| Inventory | 2.2 | 1.9 | |
| Preparation | ~450 | 3.9 | 3,014 files, 1.67 GB; receipt logs only 4.2 s "reuse verification" |
| Measurement + trusted assessment | 66.6 | 62.0 | First assessment: ~2,300 comparisons |
| Release and cores | 1.0 | 0.8 | |
| Admission + final reassessment | 77.5 | 75.0 | Settle time is logged separately |
| Settle + bind | 0.3 | 0.3 | |
| Unattributed | ~160 | ~1 | After the last logged phase: preview receipt (3.9 MB) and recap writing, not broken down |
| Publication | — | 364.9 | Includes 88 s sealing 3,500 viewer files (1.84 GB); derivative publication prints no progress |
| **Wall** | **758** | **510** | |

The installed check took 3 s; the Gallery check 26 s (reading the same
3,500 files again). End to end: about 21.6 minutes. Placement matched turn
112 exactly: 225 named Gallery, 6 named Review, 17 `Various/review`, 52
settlement audit flags. All three checks exited 0.
