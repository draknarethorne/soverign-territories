# Dec 19 storage and performance comparison

## Scope and evidence

Harbor ran eight fresh LEAN Universes from the cleaned intake sets on
December 18-19. Each used four preparation workers, `females-v1` centering,
revision `42fb38e10e0c7173a00ca84870010507f053e906`, and worktree diff
SHA-256 `4d8edb9c8af1812cdabb341bd3d359e97719c0e6433909a9e7945f543dbbbfe3`.
The applied Sovereign Females receipt binds implementation SHA-256
`fd472d180e7fc3bfa4622c82cade6f4b900c79ce590fee74d33b752f09496654`.
The Dec 19 run ID is `sovfem-1209-l3-20261219-01`; the earlier Dec 18 run
is `sovereign-females-l3-20261218-01`. They are distinct runs.
All eight December 19 queues exited 0, including preview, apply, receipt
check and Gallery check. The queue ran 12:57:15-19:43:08, for 6 h 46 min.

Run receipts and `perf-run.json` files are under
`B:\Sovereign Territories Universes\<run>\_reports\runs` and
`tmp\likeness-perf\<run>`. The storage implementation was committed as
`a0f38ed6e6` before these runs. December 18 is the first post-change timing
series; December 19 reran cleaned inputs. The earlier column is a historical
pre-change comparison, not a fully paired benchmark. Input counts grew for
Angels, Sisters, Female, MWSA and Sovereign Females; the December 15
Sovereign Females comparison also predates the L3 cast changes.

## Wall time

Seconds, preview / apply / Gallery check:

| Set (source rows) | Pre-change runs | Dec 18, same input where available | Dec 19 cleaned inputs |
| --- | --- | --- | --- |
| Most Wanted (243) | Dec 17: 492 / 258 | 496 / 223 / 18 | 501 / 254 / 18 |
| Duvals (134) | Dec 14: 118 / 104 | 124 / 109 / 8 | 121 / 121 / 9 |
| Angels (742 -> 817) | — | 725 / 638 / 44 | 833 / 725 / 49 |
| People (944) | Dec 14: 1013 / 802 | 912 / 694 / 56 | 898 / 788 / 66 |
| Sisters (1058 -> 1075) | — | 975 / 1096 / 80 | 1022 / 1192 / 78 |
| Female (1722 -> 2309) | Dec 14: 1779 / 1477 | 1746 / 1376 / 104 | 2351 / 2172 / 148 |
| MWSA (1964 -> 2056) | Dec 14: 1996 / 1843; Dec 17: 1999 / about 2326 | 2027 / 2177 / 124 | 2138 / 2111 / 132 |
| Sovereign Females (3641) | Dec 15: 3672 / 3398 | 3946 / 4398 / 282 | 3834 / 4246 / 260 |

The storage change did not produce a broad, clear wall-time improvement.
Previews are broadly flat. Dec 18 apply times were 7-14% lower for Most
Wanted, People and Female than their historical comparisons, but those are
not controlled comparisons. Dec 19 changes also reflect input growth.

Sovereign Females is the clearest same-row-count comparison: Dec 19 apply
took 4246 s versus 3398 s on Dec 15, but the code and L3 behavior differ.
The apply receipt records 3866 s in final publication, up from 3030 s:

| Publication step | Dec 15 L2 (s) | Dec 19 L3 (s) |
| --- | ---: | ---: |
| Product and workflow staging | 1787 | 2014 |
| Filesystem publication and folder retirement | 215 | 715 |
| Viewer finalization and report binding | 889 | 995 |
| Transaction preflight and source snapshot | 84 | 74 |

The 500 s rise in publication/retirement is notable, especially beside
Female's 150 s for 2309 rows and MWSA's 310 s for 2056. The cause is
unconfirmed; Sisters/Angels folder handling is one hypothesis, not a finding.

## Storage

Logical path totals in GiB, pre-change comparison -> December 19:

| Set | Pre-change | Dec 19 | Dec 19 rows |
| --- | ---: | ---: | ---: |
| Sovereign Females | 45.08 | 29.40 | 3641 |
| MWSA | 24.03 | 16.44 | 2056 |
| Female | 21.68 | 18.66 | 2309 |
| People | 11.76 | 7.68 | 944 |
| Sisters | 11.11 | 7.34 | 1075 |
| Angels | 9.36 | 6.80 | 817 |
| Most Wanted | 4.87 | 3.21 | 243 |
| Duvals | 1.21 | 0.77 | 134 |

These are sums of file paths, so hard-linked files count more than once.
They show a lower logical footprint, but the earlier Universes were not
measured inode-aware; the table does not establish exact physical disk
savings. For the December 19 Sovereign Females Universe, an inode-aware
walk measured 29.40 GiB logical and 23.35 GiB unique across 73,490 paths;
28,860 paths were hard-linked.

Largest first-seen unique-byte areas in that Universe:

| Area | Unique GiB |
| --- | ---: |
| Retained preview preparation | 6.94 |
| Models | 5.36 |
| `_processing` (LEAN) | 4.29 |
| Sisters | 2.99 |
| Angels | 2.58 |
| Other `_reports` | 0.70 |

The area assignment counts each file's inode once, at its first-seen path;
it is not a claim that those folders own all linked copies. Preparation is
kept for the latest run because current-state snapshots depend on it.
The retention code retires only preparation owned by superseded, successfully
applied receipts of the same kind; it preserves the latest complete
preparation, preview/foreign/shared trees, and each retired run's `index.html`
and `manifest.json`. `_processing` is separate: its per-photo manifests bind
the current native, original, detail page and retained image artifacts.
`verify_link` and `crop_guard` validate those paths and hashes, while rename
and transfer operations retarget the manifests and detail links. A general
`_processing` prune would invalidate these consumers, so no such change is
supported by this review. No files or Universes were retired as part of this
comparison.

## Performance and storage follow-up

- Preview `accepted-profile-preparation` is the dominant coarse phase:
  3499 s for Sovereign Females (about 90% of preview). Receipts do not break
  it down far enough to identify the work to optimize.
- `fresh-source-measurement` took 273.5 s in preview and 281.8 s in apply
  for the same 3641-row input. Code trace: apply reruns planning against the
  current tree, verifies the preview's source hashes/catalogue, and compares a
  fresh full-population measurement proof with preview. `_infer` always
  refreshes each selected file's SHA-1 before looking up its cached embedding;
  a current cache entry avoids model inference, but the receipt does not record
  hit/miss counts. The phase duration therefore does not show how much time was
  model inference versus file hashing and surrounding assessment work. The
  proof also binds native SHA-256 values, measurement vectors and model identity.
  Do not reuse the preview measurement without preserving these freshness and
  parity checks; instrument cache outcomes before considering that change.
- In the same apply, product/workflow staging took 2014 s and viewer
  finalization 995 s. The separate 260 s Gallery check invokes
  `people-gallery.cmd --check`. It does not regenerate reports: check mode
  returns after read-only source/name/derivative upkeep checks and report-state
  validation. It currently calls derivative maintenance/pruning in both a
  preflight pass and a diagnostics pass; the check's operation-local
  verification session can reuse content hashes and manifests, so this is not
  proof of duplicate file reads. The report-state check also hashes photo and
  manifest inputs plus report outputs. A Dec 21 one-photo fixture profile ran
  three clean checks in 0.126, 0.124 and 0.124 s; each exited 0 and the fixture
  tree was unchanged. Each check recorded 9 initial content reads (129,623
  bytes) and 9 seal reads of those same bytes, with 6 reused hashes and one
  JSON load. The profile confirmed two derivative maintenance passes per
  check and was dominated by derivative checks and repeated storage-root/path
  resolution. This fixture is not representative of full-library performance;
  no installed-check behavior change is justified.
- Publication/retirement time is unusually high for Sisters, Angels,
  MWSA and Sovereign Females. In the Dec 19 Sovereign Females apply log,
  exclusive directory creation reached 21/21 at 1.5 s, and staged-file
  publication reached 32,466/32,466 at 701.3 s. Source removal then took
  5.4 s, ending progress output at 706.7 s. External-target publication and
  empty identity-folder retirement each had 0 items. The same run's receipt
  records 714.9 s for the enclosing step. The 725.3 s progress total was
  from the Dec 18 run, not this receipt. The per-file cost remains unknown;
  the long part of the measured step is staged-file publication, not
  empty-folder retirement.
- Preview preparation (6.94 GiB unique) and LEAN `_processing`
  (4.29 GiB unique) are the largest retained-storage areas. The current
  same-kind preparation retirement boundary and `_processing` manifest,
  detail and crop-protection dependencies have been traced above. Any further
  retention proposal needs its own contract and evidence; no deletion is
  authorized by this report.

## Dec 21 diagnostic instrumentation

The rebase now records selected-source hash time, cache hits/misses, inference
and model-load time, plus the total measurement-loop duration. Fresh-release
receipts also separate current source/model proof hashing, Gallery assessment
and release-binding time. This instrumentation is fixture-tested and does not
change cache reuse, source freshness, preview/apply parity, or placement.
No Universe was rerun to collect these new measurements. The isolated
Gallery-check profile and read-only parity check are complete; the existing
Sovereign Females apply log localizes the 715 s step to staged-file
publication, but the per-file cost remains unexplained. Actual timings for the
new receipt fields still require a separately authorized run.

This report records measurements and hypotheses only. It does not change
processing rules, authorize another run or approve deletion/retirement.
The [delivery closeout](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout)
records the user's later approval of the fresh rebase and the Katia viewer
check on this baseline. T29/T30 remain in the
[holding topics](../../plans/2026-12-11-likeness-open-topics.md#rebase-performance-and-storage).
