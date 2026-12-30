# Most Wanted, Dec 8: L1 single-pass run

First fresh Universe run of the L1 code for
[L1 trusted rebase correct](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#milestones).
The changes under test are single-pass admission, the nonmoving audit,
persisted trusted protection (C6), warning-only trusted holds and rivals,
and empty-source-folder removal. The run uses the same input as the
[L1 baseline](2026-12-08-mw-baseline.md), so the two can be compared
directly.

## Setup

| Field | Value |
| --- | --- |
| Universe | `mw-20261208-02`, new empty disposable Universe; no earlier Universe data reused |
| Library root | `B:\Sovereign Territories Universes\mw-20261208-02\Sovereign Territories Sandbox\Working` |
| Input | `B:\Sovereign Territories Intake\Most Wanted 2026-12-08`; 243 photos in 11 named folders. Paths and SHA-256 hashes are identical to the baseline's (`sourceHashes` equal). The folder was last written at 11:09, before the baseline preview |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup`; explicit `--cache <Working>\_likeness\general\cache.json` on apply |
| Preparation workers | 2, via `--preparation-workers 2`. The machine setting of 4 needs 11 GiB, but 6.7 GiB was available and the first preview stopped safely before writing anything. The machine configuration was not changed. Preparation time is therefore not comparable with the baseline |
| Code | `17102a608` plus the uncommitted L1 worktree; `git diff` SHA-256 `c12ac464794f11c88bd9293c8ecfef6edf8f86c570404fee74005027f154489f`, plus untracked `source_cleanup.py` SHA-256 `e15abeaf2a13be447d6b089499eebe2830e31443e301fa95d3b86f85779ed15d` |
| Machine | Harbor |

| Evidence | SHA-256 |
| --- | --- |
| Universe manifest | `1ff8b55789981f1445fad8b1652dea98591447667916690d06203b09f522b016` |
| Preview receipt `_reports\runs\normal-rebase-mw-20261208-02-preview.json` | `c47952c53123adb558a27ffaee83dc22711c4645943c2b350baae558c8f679f8` |
| Applied receipt `_reports\runs\normal-rebase-mw-20261208-02.json` | `1a41c03e8cab56af22929cbc42e6ebf79869e14408bd735c9bd8ce87872a4297` |
| Installed catalogue `.likeness-library.json` | `6ece35064184dc164e8d71592e8808a172948e95aa36d9cbe953a6334035c104` |
| Console logs | `_reports\runs\console\preview.log`, `apply.log` |

The handoff's resume commands omitted `--cache`. Without it, apply resolves
the cache outside the domain scope, falls back to the shared model cache and
stops safely ("rebase cache must be an unlinked file inside Sandbox
Working"). Earlier runs had passed `--cache` explicitly. The handoff now
includes it.

## Measurements

Wall times were measured around each command; phase times come from
`phaseLog`.

| Operation / phase | Preview (s) | Apply (s) | Baseline preview / apply (s) |
| --- | ---: | ---: | ---: |
| Wall | 657 | 417 | about 490 / about 381 |
| Accepted-profile preparation (2 workers; baseline 4) | 622.9 | 3.6 (reused) | 456.4 / 3.3 |
| Fresh source measurement | 21.9 | 22.6 | 28.6 / 29.2 |
| Trusted reference build and assessment (new phase) | 7.3 | 7.3 | inside measurement |
| Single-pass admission | 0.7 | 0.7 | 0.7 (two-round) |
| Nonmoving audit | 0.0 | 0.0 | settlement 0.0 |
| Publication | not run | 378.8 | 343.7 |
| - product and workflow staging | | 251.4 | 227.6 |
| - viewer finalization and report binding | | 96.5 | not recorded |
| - filesystem publication | | 20.5 | not recorded |

Universe size after apply: 4.74 GB (Models 0.87, Prospects 0.04, Various
0.03, `_processing` 0.64, `_reports` 3.14). The baseline recorded about
8.5 GB of evidence per run.

## Outcome

### Same decisions as the baseline

All 243 photos moved to the same destination as in the baseline, and every
trusted assessment status is unchanged: 202 supported, 21 rival, 17 hold.
On this input, single-pass admission over one frozen snapshot gives the
same placement as the retired two-round admission. Ten identities formed:
9 Models and Prospects/Freya Hadley.

### Protection in the catalogue (C6)

The catalogue records 202 protected photos, the 202 supported trusted
photos. The baseline recorded 0. C6 persistence works in a real run.

### Katia Duvanti (3 photos)

Katia again formed no identity (2 usable photos). Her photos went through
recorded ordinary admission, as the selected L1 rule allows:

| Photo | Destination | Recorded reason | Score, lead |
| --- | --- | --- | --- |
| `image_7518040967496760518` | Lora Cross Gallery | qualified photo match against frozen identity core (`normalAdmission`, `namedIntakeGate`) | 0.197, 0.049 |
| `image_7518040148958912852` | Freya Hadley Review | close identity rivals need review; nonvoting Review | 0.160 |
| `image_7513773271576418822` | `Various\review` | match-only dominant-face photo has no existing match | 0.102 |

The move row in the receipt records the source path and rule. The
catalogue membership records the reason, `normalAdmission` status and
reference version, but not the unformed source folder.

### Cross-identity placements

The Katia photo is the only Gallery placement outside its source identity.
The other 24 cross-identity matches went to the matched identity's Review:
21 trusted rivals, 2 named holds and Katia's close-rival photo. Sixteen photos
wait individually in `Various\review`: 15 supplied photos that need
identity review, and the Katia match-only photo.

### Nonmoving audit

The audit made one pass and moved nothing. It flagged 78 Gallery members
(74 orange, 4 red) with leave-one-out scores and best rivals; it issued no
lost-core warnings. By identity: Petra Cole 21, Angelica Vale 19, Zara
Lane 12, Amara Cross 7, Lora Cross 7, Nadia Lora 5, Fia Hadley 3, Jacinta
Alden 2, Frita Hadley 2. Of the 78 rows, 77 still carry the old settlement
wording, "core member retained regardless of score". That wording should
become audit wording; it was left unchanged during this run series so the
runs stay comparable.

### Source cleanup (IU12)

Apply removed 22 empty source folders, each `Various\<Name>` and its
`gallery`, with no cleanup warnings. `Various` keeps only `gallery`,
`review` and the review's `944x1104\review\full` versions.

## Checks and limits

| Check | Result |
| --- | --- |
| `universe-sandbox.cmd --check` | Passed; 243 photos verified |
| `normal-rebase.cmd --check` | Passed; 243 source rows, 243 moves, 6 viewers |
| `people-gallery.cmd --check` | Passed; 3,335 files sealed in 29.5 s |

The apply log has `DIAGNOSTIC` lines for Review thumbnails whose bytes
differ from regenerated copies. These only affect whether the thumbnails
can be left out of future backups; they do not affect publication.

No Production change, source modification or source pruning occurred.
No browser, visual identity or human acceptance was performed.
