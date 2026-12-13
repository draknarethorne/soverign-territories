# Dec 12 performance slice 1: config and storage-root reuse

The first measured performance change from the Dec 11 "performance before
L3" decision in the [delivery plan](../../plans/2026-12-02-likeness-delivery.md).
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

## Candidates (not started)

In expected value order; each needs its own measured slice and parity:

1. Preparation overlay cleanup (head-overlay reconstruction and masks,
   eraser): the largest remaining cost, in both preview and total run time.
   Shared image-preparation code; output bytes must not change. Needs a
   design review before any change.
2. Staging inside an operation-local read session (cached set-directory
   scans and derivative hashes). Staging creates entries in scanned folders
   and copies files without write invalidation, so the session's exit
   validation needs a deliberate design first.
3. Per-folder derivative-manifest reuse during staging (currently loaded and
   saved per photo) and the triple `verified()` re-reads.
4. Parallel derivative rendering with byte parity.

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
  [Beacon review request](../../collab/2026-12-12-likeness-performance-review/README.md),
  which is pushed with it. Beacon's review of the shared config caching
  remains open; a finding there gets its own follow-up change.
- No admission, protection, rejection or cast policy changed. The old
  whole-library engine is not used; C8 family/appearance-group retirement
  and the other remaining L2 obligations are not declared complete.
- Browser and human identity/crop acceptance remain open. This performance
  slice does not close L1/L2 or authorize L3.
- No further optimization or dependency adoption was performed.
