# Dec 12 performance slice 1: config and storage-root reuse

The first measured performance change from the Dec 11 "performance before
L3" decision in the [delivery plan](../../plans/_archive/completed/2026-12-02-likeness-delivery.md).
It removes repeated configuration loading and storage-root resolution during
publication. Placement and output bytes match the
[Dec 12 verification series](2026-12-12-verification-series.md) baselines.
No Production files or intake sources were changed.

## What changed

- `tools/workflows/comfy_workflows.py` (shared with the art pipeline):
  - The JSON-schema validator is built once per schema file version (keyed
    on path, size and modification time) instead of on every `load_cfg`.
  - The pure path-geometry checks of a storage root (working-root equality,
    under-root, protected photo categories, `_archive` overlap) and the
    pairwise overlap check are memoized. They read no filesystem state.
    Failures are never cached, so a refused configuration still raises on
    every call. Every call still checks the working root and each path
    component for junctions and reparse points, and still resolves paths.
- `tools/art/likeness_library/retained_preparation.py`: an operation-local
  `config_scope()` (a context variable, like `verification_reads`). Inside
  it, the configuration is loaded once and each (storage name, root)
  resolution is reused, including its refusal. Every built path still goes
  through `_safe`'s per-path link and reparse checks. Outside the scope,
  behavior is unchanged: tests that patch `load_cfg` or `storage_root`
  still see every call.
- `normal_rebase.py` enters the scope only when run as the command (the
  `bin\normal-rebase.cmd` launcher), covering preview, apply, staging and
  viewer finalization.

Before the change, one Duvals apply made 17,001 `storage_root` calls and
7,448 `load_cfg` calls (about 127 per photo). Each re-read the JSON, rebuilt
the schema validator and re-resolved every root.

## Setup

- Harbor, branch `work/sandbox-rebase-acceptance` at `7506381ea7` plus the
  uncommitted change above. Same machine, inputs, flags and defaults as the
  Dec 12 series: empty Universe, `females-v1` centering, LEAN,
  `--fresh-source-release --trusted-named-intake --reconsider-holds
  --disposable-no-backup`, four preparation workers with eight threads each.
  ComfyUI closed; 15.8-17.6 GiB free (Dec 12: about 19.9 GiB).
- New roots: `B:\Sovereign Territories Universes\<Universe>`; run IDs equal
  the Universe names. Runs were sequential with no other heavy work.
- Publication step times come from each apply receipt's
  `plan.phaseLog` (`durationSeconds`); wall times from the step log.
  Single runs per input. The MW apply was repeated: 267.7 s and 267.4 s.
  This is a same-machine comparison, not a randomized controlled benchmark;
  cache warmth and ambient load were not independently controlled. The
  series began Dec 12 and finished Dec 13 at 01:52 Harbor time.

Measured runs: `duvals-perf-20261212-03`, `mw-perf-20261212-01`,
`people-perf-20261212-01`, `female-perf-20261212-01`,
`combined-perf-20261212-01`, `sovereign-females-perf-20261212-01`.
The repeat is `mw-perf-20261212-02`. Profiled Duvals runs 01/02 are
excluded from the unprofiled timing table.

## Results (unprofiled, seconds)

| Input | Photos | Apply Dec 12 | Apply now | Change | Staging Dec 12 / now | Viewers Dec 12 / now | Preview Dec 12 / now |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| Duvals | 134 | 171.5 | 123.2 | -28% | 113 / 74 | 36 / 29 | 114.8 / 118.6 |
| Most Wanted | 243 | 351.9 | 267.7 | -24% | 221 / 151 | 77 / 63 | 445.6 / 451.9 |
| People | 944 | 1,141.4 | 816.3 | -28% | 695 / 431 | 281 / 226 | 943.1 / 936.9 |
| Female | 1,722 | 2,237.0 | 1,632.2 | -27% | 1,419 / 925 | 504 / 406 | 1,747.1 / 1,747.3 |
| Combined | 1,964 | 2,812.9 | 2,083.6 | -26% | 1,920 / 1,334 | 545 / 422 | 1,990.5 / 1,983.0 |
| Superset | 3,641 | 6,220.2 | 4,108.5 | -34% | 4,153 / 2,389 | 1,268 / 984 | not timed / 3,797.0 |

Every preview, apply, receipt check and Gallery check exited 0. Gallery
checks also ran faster (People 78.7 to 54.2 s, Female 144.6 to 101.1 s,
Combined 172.7 to 115.5 s) from the shared validator and geometry reuse
alone; that command does not enter the new scope.

## Parity

Checked with a read-only comparison of PNG/JPG/JPEG/WebP images under each
pair of roots (same input, Dec 12 versus now):

| Input | Library images, each run | Report images, each run | Retained-set groups | Comparison |
| --- | ---: | ---: | ---: | --- |
| Duvals | 665 | 1,742 | 3 | Identical paths and bytes; equal set multisets |
| Most Wanted | 1,207 | 4,656 | 11 | Identical paths and bytes; equal set multisets |
| People | 4,506 | 12,435 | 39 | Equal after normalizing the duplicate archive's run ID; equal set multisets |
| Female | 8,430 | 22,463 | 50 | Identical paths and bytes; equal set multisets |
| Combined | 9,638 | 26,729 | 30 | Identical paths and bytes; equal set multisets |
| Superset | 17,845 | 48,604 | 75 | Identical paths and bytes; equal set multisets |

- Library images are compared by path and SHA-256. A placement difference
  is a photo at a different path.
- Retained-set images under `_processing` are compared as a multiset of
  (file name, SHA-256) per owner, because set folder names hash in the run
  ID (the publication generation).
- People's only raw path differences are the two names of the same archived
  duplicate beneath `_duplicates/<runId>`. Its SHA-256 matches independently;
  this is not an identity-placement difference.
- All six report-image comparisons have zero path or byte differences after
  normalizing the run ID. All six retained-set multiset comparisons match.
- Text receipts, manifests and HTML were not exhaustively compared across
  all six pairs. Duvals control: two runs of
  the original code differed in 24 text files; the change versus its own
  baseline differed in 18, all a subset of the control.
- Scoped and unscoped `source_is_prepared` and `_library_root` agree on all
  402 Duvals photo paths.

## Where the time goes now

- Preview timings on the five timed baselines are essentially unchanged.
  Preview is now larger than apply on those five inputs; the superset
  remains slightly apply-dominated. It is
  bound by preparation worker compute: Most Wanted spent 419 of 452 s in
  image preparation. Per-row stage times (worker-seconds, Most Wanted):
  head-overlay reconstruction 384, eraser mask 308, head-overlay mask 262,
  eraser 222, first crop 162, everything else about 92. The main process
  waits on workers. Admission and matching take about 2 s.
- Apply staging is now mostly real image work (padded/head/chest PNG
  rendering and encoding) plus repeated per-owner set-directory scans and
  derivative re-verification outside a read session.
- cProfile caller and call counts are internally inconsistent on this
  Python 3.14 build (for example, a function recorded with 134 calls whose
  callee records 1,200 calls from it). Use profiles for cumulative time
  only; prove behavior by parity.

## Follow-up candidates

In expected value order; each needs its own measured slice and parity:

1. Preparation overlay cleanup (head-overlay reconstruction and masks,
   eraser): the largest remaining cost, in both preview and total run time.
   Shared image-preparation code; output bytes must not change. Needs a
   design review before any change.
2. Staging inside an operation-local read session (cached set-directory
   scans and derivative hashes). Staging creates entries in scanned folders
   and copies files without write invalidation, so the session's exit
   validation needs a deliberate design first.
3. Per-folder derivative-manifest reuse during staging (previously loaded
   and saved per photo) and the triple `verified()` re-reads. Both are
   implemented in the Dec 13 working slice: manifests are reused in memory
   and flushed once per staging operation, including when staging raises,
   and each photo's source hash and prepared state are computed once for
   `maintain` and all three framing checks. The Dec 14 Duvals and Most
   Wanted comparisons and image-parity checks are recorded below. Larger
   inputs and a repeat are still pending; these two single runs do not
   establish a causal or series-wide speedup.
4. Parallel derivative rendering with byte parity.

## Preparation and overlay cleanup (Dec 14-15)

The user selected this for review with Beacon before L3, with the
condition that intake must not change in a major way and the cleanup of
icons, text, badges and overlays must keep its quality (FAST, LEAN and FULL
remain the profiles, C18). Beacon's review answers: byte parity is the
default, pixel-only changes need a named user-approved exception.

### Setup

`tmp\prep-profile\profile_prep.py` (ignored scratch) mirrors a sample of
the preserved `mw-perf-20261214-02` preview `preparation\inputs` into `tmp` and runs the
real `image_preparation.publish(..., storage_mode="lean")`. `compare_runs.py`
compares every image byte and every report row, ignoring only the detail
HTML hash (timings and root paths). Machine default: 4 workers, 8 torch
threads per worker. Most Wanted context: preparation was 464 s of the
499 s preview (243 photos, 1.5 GB written).

### Where preparation time goes

cProfile, 1 worker, 8 threads, 30 images (`run-01`, committed `fc74f5d5fc`):

| Component | Seconds | Share |
| --- | ---: | ---: |
| Person segmentation (Mask R-CNN, `subject.detect`) | 28.8 | 27% |
| LaMa fill (39 calls) | 28.6 | 27% |
| Overlay proposals (badges 11.1, score circle 5.8, references 4.0) | 15.6 | 15% |
| Clutter detection (glyphs 2.9) | 9.0 | 8% |
| Image saves (PNG encode 6.4) | 8.3 | 8% |
| Hashing (`sha_file`, 1,946 calls) | 3.5 | 3% |
| Copies into the stage | 1.9 | 2% |
| Total | 106.6 | |

Corrections to the Dec 14 read-only review: in the current v23 sequence
only the selected output gets a padded copy (30 for 30 images), not every
variant; LEAN keeps masks, thumbnails, chain outputs and the final padding
and drops only non-chain alternatives, the `control` PNG and non-final
paddings (about 2% of the time). Both models already run once per worker
under `no_grad`.

### Thread and worker series (no code change)

| Run | Workers x threads | Images | Seconds | Bytes vs baseline |
| --- | --- | ---: | ---: | --- |
| `t8` | 1 x 8 | 30 | 109.7 | identical (326/326) |
| `t4` | 1 x 4 | 30 | 121.2 | 6 differ, all LaMa outputs |
| `t2` | 1 x 2 | 30 | 163.6 | not compared |
| `w3` | 3 x 8 | 60 | 124.6 | identical to `w4` |
| `w4` | 4 x 8 | 60 | 117.2 | baseline |
| `w5` | 5 x 8 | 60 | 118.4 | identical to `w4` |

LaMa output depends on the torch thread count, not on the worker count, so
changing threads changes pixels. Four workers is already the plateau on
this machine; neither lever is a byte-safe speed-up.

### Byte-identical changes (Dec 15)

- `save_image` hashes the encoded bytes while Pillow streams them to disk
  (`_HashingWriter`) instead of re-reading the file; output still streams
  to disk because of the earlier `MemoryError`.
- `copy_new_file` accepts the expected source hash, hashes while copying,
  removes the target and stops on a mismatch, and still verifies the
  target. `render_photo` and `publish` pass the hash they already hold, so
  the separate source pre-hash is gone. The final `verify` pass is
  unchanged.
- `overlays.score_circle` samples all ring points at once with NumPy.
  Checked identical to the committed loop on 4,000 random in-image cases.
- `clutter.glyphs` builds its small-component mask from a per-label lookup
  instead of one full-image comparison per component.

Results on the same inputs:

| Run | Workers x threads | Images | Seconds | Bytes and rows vs |
| --- | --- | ---: | ---: | --- |
| `run-02` (profiled) | 1 x 8 | 30 | 98.6 (was 106.6) | identical to `run-01` (326/326, 30/30) |
| `w4b` | 4 x 8 | 60 | 117.5 (was 117.2) | identical to `w4` (650/650, 60/60) |

One worker is 7.5% faster (score circle 5.8 to 3.7 s, glyphs 2.9 to 1.9 s,
saves 8.3 to 6.9 s, hashing 1,946 to 870 calls). At the machine default the
wall time is unchanged: the two models' 8-thread torch work saturates the
CPU, so the saved Python time does not shorten the run. Focused tests pass
(`test_overlays`, `test_image_preparation`, `test_intake_sequence`,
`test_clean_preparation`, `test_eraser_benchmark`: 199 tests).

### What is left needs a decision

About 54% of preparation is the two models, and every remaining lever
changes pixels or the retained-set contract:

1. Torch threads per worker (for example 6 workers x 4 threads): different
   LaMa pixels, untested throughput.
2. Smaller segmentation input (`subject.DETECT_SIZE` 800) or LaMa patch
   (768): quality change to masks and fills.
3. Skip rendering artifacts LEAN discards: about 2%, changes the manifest.
4. GPU inference: the processing environment has CPU-only torch
   (`2.10.0+cpu`); a GPU build is a dependency decision.

Older-engine remnants found in preparation are on the delivery plan's
parking list for a separate decision; they cost no time in LEAN v23.

## Timing-run protocol

For each later performance slice, so results stay comparable with the
tables above:

- Use `bin\likeness-perf.cmd run --name <input>-perf-<date>-NN --source
  "B:\Sovereign Territories Intake\<Input>"`; preview first, then add
  `--apply`. It uses a fresh empty Universe (never an earlier one), the
  same LEAN flags and `females-v1` centering as above, and pins four
  preparation workers, so it stops rather than silently using fewer when
  memory is short (four need 11 GiB available). Close ComfyUI and run no
  other heavy work; record free memory at the start (the run writes it to
  `perf-run.json` with the revision and a hash of any uncommitted diff).
- Run inputs one at a time, smallest first: Duvals, Most Wanted, People,
  Female, Combined, then the superset. Stop at the first failure or parity
  difference. Duvals and Most Wanted are enough for a first read; run the
  larger inputs before claiming a whole-series change.
- Baselines are the slice 1 runs (`*-perf-20261212-*` above). Compare
  with `bin\likeness-perf.cmd steps <new>` and `bin\likeness-perf.cmd
  compare <baseline> <new>`; the superset baseline's run ID equals its
  Universe name. Re-run Most Wanted once when a change is under about 5%.
- `steps` and `compare` reproduce this report's method: staging/viewer
  times from `plan.phaseLog`, and Duvals `duvals-20261212-01` versus
  `duvals-perf-20261212-03` reports identical placement, bytes and sets.
  Logs stay in ignored `tmp\likeness-perf\<name>` and are copied without
  overwriting into `<root>\_reports\runs\console-perf`.

## Dec 14 initial measurement: manifest batching and source facts

The first two inputs were run sequentially after ComfyUI was closed. Each
used a fresh empty LEAN Universe, `females-v1`, `--fresh-source-release
--trusted-named-intake --reconsider-holds --disposable-no-backup`, four
preparation workers and eight threads per worker. No prior Universe
metadata or cache was reused. The input folders match the slice 1 runs.
Available memory was 21.3 GiB before Duvals and 20.8 GiB before Most
Wanted; the four workers require 11 GiB. The Dec 12 runs recorded 15.8-17.6
GiB free. Cache warmth and ambient load were not controlled, and peak
memory/I/O were not measured.

| Input (photos) | Preview Dec 12 / Dec 14 | Apply Dec 12 / Dec 14 | Staging Dec 12 / Dec 14 | Viewer Dec 12 / Dec 14 | Observed apply delta |
| --- | ---: | ---: | ---: | ---: | ---: |
| Duvals (134) | 118.6 / 117.82 s | 123.2 / 103.52 s | 74 / 56 s | 29 / 26 s | -16.0% |
| Most Wanted (243) | 451.9 / 451.28 s | 267.7 / 246.91 s | 151 / 125 s | 63 / 66 s | -7.8% |

These are elapsed observations, not proof that this slice caused the
difference. In particular, Most Wanted viewer finalization was 3 seconds
slower; preview times were essentially unchanged. Run `mw-perf-20261214-01`
completed in 12 minutes and should be repeated when evaluating a small
change. Run `duvals-perf-20261214-01` completed in 4 minutes.

Both `bin\likeness-perf.cmd` checks returned exit 0:

| Baseline -> new run | Library images | Report images | Retained-set groups | Result |
| --- | ---: | ---: | ---: | --- |
| `duvals-perf-20261212-03` -> `duvals-perf-20261214-01` | 665 each | 1,742 each | 3 each | Zero placement, library-byte, report-path or report-byte differences; retained sets equal |
| `mw-perf-20261212-01` -> `mw-perf-20261214-01` | 1,207 each | 4,656 each | 11 each | Zero placement, library-byte, report-path or report-byte differences; retained sets equal |

The timing records and copied console logs are in each new Universe's
`_reports\runs\console-perf`; receipt phase durations remain under
`_reports\runs`. Both `perf-run.json` records bind revision
`749abfe8bd2f43e5bfdd15c2f7a85bcc881668e5` and tracked worktree-diff
SHA-256 `01a0b799057465869c43ee22e96562f0c8fb70067376ce8e42d99ab3812c704c`.
The runner used was `tools/art/likeness_library/perf_run.py`, SHA-256
`4bc35c32262a6040c544712b945e5776c7a403f77e2cb0153f0602574bd398fe`.
This is preliminary two-input evidence; People, Female, Combined and the
superset still need runs before judging the larger workload.

## Dec 14 full series: manifest batching and source facts

The series ran sequentially from 16:53 to 22:12 local
(`tmp\likeness-perf\series-20261214*.ps1`), under the same protocol as the
initial measurement. Available memory at each start was 16.2-17.8 GiB.

**Code revisions recorded.** The Most Wanted repeat and People recorded
revision `749abfe8bd` plus an uncommitted diff. Female, Combined and the
superset recorded `ddfb0168da`, which contains the same slice 2 code
(commit `4a870b74bc`). Between those runs only documentation and the
help text changed.

**Disturbances.** Commit checks and focused tests ran during the first
minutes of People. The superset's first attempt (`-01`) copied all 3,641
originals, then failed to rename its staging folder to the Universe
(`WinError 5 Access is denied`). No likeness step had started. The
partial staging was removed, the failed attempt's log was kept in
`tmp\likeness-perf\sovereign-females-perf-20261214-01`, and the retry
(`-02`) was set up without error.

| Input (photos) | Preview Dec 12 / Dec 14 | Apply Dec 12 / Dec 14 | Apply delta | Staging Dec 12 / Dec 14 | Viewer Dec 12 / Dec 14 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Most Wanted repeat (243) | 451.9 / 499.39 s | 267.7 / 262.08 s | -2.1% (first run -7.8%) | 151 / 132 s | 63 / 73 s |
| People | 937 / 1,012.5 s | 816.3 / 802.25 s | -1.7% | 431 / 391 s | 226 / 246 s |
| Female | 1,747 / 1,778.64 s | 1,632.2 / 1,477.2 s | -9.5% | 925 / 758 s | 406 / 420 s |
| Combined | 1,983 / 1,995.95 s | 2,083.6 / 1,843.1 s | -11.5% | 1,334 / 1,041 s | 422 / 466 s |
| Superset (3,641) | 3,797 / 3,835.1 s | 4,108.5 / 3,538.56 s | -13.9% | 2,389 / 1,879 s | 984 / 933 s |

Every `bin\likeness-perf.cmd compare` returned exit 0, with zero placement,
library-byte, report-path or report-byte differences and equal retained
sets:

| Baseline -> new run | Library images | Report images | Retained-set groups |
| --- | ---: | ---: | ---: |
| `mw-perf-20261212-01` -> `mw-perf-20261214-02` | 1,207 | 4,656 | 11 |
| `people-perf-20261212-01` -> `people-perf-20261214-01` | 4,506 | 12,435 | 39 |
| `female-perf-20261212-01` -> `female-perf-20261214-01` | 8,430 | 22,463 | 50 |
| `combined-perf-20261212-01` -> `combined-perf-20261214-01` | 9,638 | 26,729 | 30 |
| `sovereign-females-perf-20261212-01` -> `sovereign-females-perf-20261214-02` | 17,845 | 48,604 | 75 |

**Reading.**

- **Staging gains grow with library size.** Product and workflow staging,
  the step slice 2 targets, fell 9-22% (People 9%, Most Wanted 13%, Female
  18%, Combined 22%, superset 21%).
- **Noise is about 6%.** The two Most Wanted runs differed by about 6%
  in apply time, so whole-run apply deltas under roughly 6% (Most Wanted
  and People) are within run-to-run noise.
- **Larger inputs gained 10-14%.** Female, Combined and the superset show
  apply reductions above that noise.
- **Preview and viewer moved within noise.** Slice 2 does not change
  either. Preview was 1-10% slower and viewer finalization moved from -5%
  to +10%.
- **Not measured.** Peak memory and I/O were not measured, and cache warmth
  and ambient load were not controlled.

## Evidence

- Step logs and receipts stay in each Universe's
  `_reports\runs` folder; console logs and wall times were copied without
  overwriting and SHA-256 verified in `console-perf-20261212`.
  Scratch timing, comparison scripts and profile files are in ignored
  `tmp\likeness-perf-20261212`. Profiles: Duvals apply before
  (`duvals-perf-20261212-01`, 329 s profiled) and after
  (`duvals-perf-20261212-02`, 157 s profiled); Most Wanted preview
  (`mw-perf-20261212-02`).
- Tests: `tools.workflows.test_comfy_workflows` (132 pass) and
  `tools/art/test_retained_preparation.py` (54 pass), including new scope
  and cached-geometry junction tests; the combined 186-test run was
  repeated successfully. `bin\check.cmd` passes. `bin\validate.cmd --changed HEAD
  --check`: all selected suites pass except `tools.art.test_overlays`, which
  fails identically on clean `7506381ea7` (`ModuleNotFoundError:
  comfy_workflows` when run as a module; reported to Beacon).

## Remaining gates

- The user approved committing this slice on Dec 13 ahead of the
  [Beacon review request](../../collab/_archive/completed/2026-12-12-likeness-performance-review/README.md),
  which is pushed with it. Beacon reviewed the shared config caching on
  Dec 14 and found no staleness risk for current callers. His one
  suggestion, a comment on `_check_storage_geometry` about clearing its
  cache when `PROTECTED_LIBRARY_CATEGORIES` is patched, is added.
- No admission, protection, rejection or cast policy changed. The old
  whole-library engine is not used; C8 family/appearance-group retirement
  and the other remaining L2 obligations are not declared complete.
- Browser and human identity/crop acceptance remain open. This performance
  slice does not close L1/L2 or authorize L3.
- No preview cleanup, staging read-session or parallel-render optimization,
  and no dependency adoption, was performed in this measured slice.
- Slice 2 (manifest batching and one source hash per photo) is committed
  as `4a870b74bc` and measured on every input; see the Dec 14 full series
  above. Exact parity held everywhere. Remaining performance work is the
  preparation overlay cleanup review, which starts with profiling.
- The `tools.art.test_overlays` module-order failure is fixed in its test
  (Beacon's diagnosis): the test now adds `tools\workflows` to `sys.path`.
