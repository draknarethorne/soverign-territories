# MW Angels, Dec 7: publication sub-step timings

This closes the selected C11 measurement slice for the current
`normal-rebase` path. `SIMPLE` names that workflow; `lean` is its processing
profile, not a separate flow. This is an observation of current behavior,
not a change to matching or protection rules, and not a test of daily
`library.cmd` intake or the future-state shared assessment.
The `--fresh-source-release --trusted-named-intake` combination is the
current Sandbox-only named-source experiment; it does not make this the
future shared intake/rebase flow.

## Setup

| Field | Value |
| --- | --- |
| Universe | `mw-angels-publication-timers-20261207-02`, new empty disposable Universe |
| Input | `B:\Most Wanted Backups\Most Wanted 2026-12-05 Angels`; 910 photos in 20 named folders; 156.0 MiB |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean`; reset-only `--disposable-no-backup` |
| Git/code | HEAD `1ff817912`; local uncommitted publication-timer instrumentation; applied receipt implementation SHA-256 `288a61f2c86d174f26d3219babc0edde1d037f7596cf49c9e280b26f4688f043` |
| Run ID | `mw-angels-publication-timers-20261207-02` |
| Machine | Local configuration requests 4 workers at 2.75 GiB each; no machine settings changed |

The first empty-Universe build (`...-01`) verified and copied all 910 photos
but failed renaming `Working.universe-staging` to `Working` with Windows
`Access is denied`. Its staging tree was preserved. After the user authorized
one fresh Universe under a new name, `...-02` was created and checked. The
source folder was read-only throughout.

The first rebase preview with the configured four workers stopped safely:
4 workers required 11 GiB, while 8.95 GiB was available. No rebase run
directory or receipt was created. The preview and apply therefore used the
supported per-run override `--preparation-workers 2`, matching the reported
capacity; machine configuration stayed unchanged. This worker setting is
part of this run's conditions, not a machine-default or speedup claim.

Both operations used the following arguments; the final mode flag differed:

```text
--root "B:\Sovereign Territories Universes\mw-angels-publication-timers-20261207-02\Sovereign Territories Sandbox\Working"
--cache "B:\Sovereign Territories Universes\mw-angels-publication-timers-20261207-02\Sovereign Territories Sandbox\Working\_likeness\general\cache.json"
--policy "C:\Sovereign-Territories\data\art\likeness-engine-policy.json"
--profile lean --run-id mw-angels-publication-timers-20261207-02
--preparation-workers 2 --fresh-source-release --trusted-named-intake
--reconsider-holds --disposable-no-backup
```

Preview used `--dry-run`; apply used `--apply --sandbox-apply-draft`.
`.venv-processing\Scripts` was first on `PATH`.

| Evidence | Binding |
| --- | --- |
| Universe manifest | SHA-256 `4c76f873efedead286e402d33d3679d4b6cea4e3a4eee844d5555ee40c9332c2` |
| Preview receipt | `_reports\runs\normal-rebase-mw-angels-publication-timers-20261207-02-preview.json`; SHA-256 `1c015e10f524cd9d592e0770070451d55fdd0a4da2a38683419eca3a2277f087` |
| Applied receipt | `_reports\runs\normal-rebase-mw-angels-publication-timers-20261207-02.json`; SHA-256 `449f3d27b05eb8674c1ce07fa15b48d8519251e29ba23277eb2496c127c9e68a` |

## Measurements

| Operation / phase | Seconds | Notes |
| --- | ---: | --- |
| Preview wall | 1,756.8 | 29m 17s; exit 0 |
| Preview accepted-profile preparation | 1,438.9 | 910 selected inputs |
| Preview fresh-source measurement | 188.3 | |
| Preview bounded two-round admission | 111.9 | Includes 109.7 s post-settle trusted reassessment |
| Apply wall | 1,708.2 | 28m 28s; exit 0 |
| Apply accepted-profile preparation | 9.8 | Reuse verification, not a second full preparation |
| Apply fresh-source measurement | 189.5 | Apply still recomputed measurement |
| Apply bounded two-round admission | 112.9 | Includes 110.7 s post-settle trusted reassessment |
| Apply `final-rival-family-viewer-publication` | 1,378.6 | Excludes receipt and recap; 80.7% of apply wall |

Publication sub-steps from the applied receipt:

| Step | Seconds | Share of publication |
| --- | ---: | ---: |
| Pre-publication validation and hash checks | 7.420 | 0.5% |
| Product and workflow staging | 974.115 | 70.7% |
| Final comparison and family preparation | 2.069 | 0.2% |
| Rebase cache staging and report setup | 1.015 | 0.1% |
| Transaction input source verification | <0.001 | <0.1% |
| Transaction preflight and source snapshot | 10.503 | 0.8% |
| Filesystem publication and folder retirement | 57.414 | 4.2% |
| Viewer finalization and report binding | 314.729 | 22.8% |
| Final verification and journal completion | 11.297 | 0.8% |

Step durations are additive estimates and exclude receipt writing and recap.
The viewer step included a 312.83 s seal of 9,260 report inputs totaling
5,003,357,900 bytes. Thus most of this broad “publication” phase was product
staging and viewer/report work, not the filesystem move transaction itself.
The internal work inside the 974 s product/workflow staging step remains
unmeasured.

## Outcome and interpretation

- Preview planned 910 moves, 19 frozen identity cores and one held row; it
  reported no apply-blocking collision or trusted-assessment blocker.
- Slice-1 trusted auto-protection worked as on Dec 6 and Dec 7: the applied
  receipt records 850 protected photo IDs, 0 lost photo IDs and 106
  conflicts. Final trusted-assessment statuses were 850 supported, 46 held
  and 11 routed to a rival. Protection still lasts only for the run; it is
  not written to the catalogue, so the next run or daily intake starts
  unprotected (C6).
- Settlement moved and released 0 photos. The current post-settle trusted
  reassessment still took 110.7 s. This supports the recorded C2 concern;
  it does not show the future-state single-assessment behavior.
- Apply moved 910 rows, with 0 duplicate archives, 0 junk dispositions and
  0 emptied identity folders retired. The applied recap reported 0
  unavailable/stale diagnostics.
- Apply also emitted 338 report-asset mismatch diagnostic lines stating
  those assets were not certified for omission from future backups. The
  Gallery check found 0 actionable diagnostics; the backup-related notices
  are not treated as resolved by that check.

The run confirms C11's selected timing work and shows that product/workflow
staging (974 s) and viewer finalization/report binding (315 s) dominate the
publication phase. It also reproduces current apply-time measurement and
post-settle reassessment. It does not show why product/workflow staging is
so expensive, validate the separate `library.cmd` path, or implement the
future-state shared assessment or catalogue-persisted protection (C6).
Those gaps remain in
the [current state](../../design/likeness-processing.md) and
[future state](../../design/likeness-processing-future-state.md).

## Checks and limits

| Check | Result |
| --- | --- |
| `cmd /c bin\check.cmd` with `.venv-processing\Scripts` on `PATH` | Passed before the run and after documentation updates |
| `normal-rebase.cmd --check` | Passed: 910 source rows, 910 moves, 6 viewers, 0 retired identity folders |
| `people-gallery.cmd --root <Working> --check` | Passed: 0 renames, 0 derivatives pending, 0 actionable diagnostics, 22 intentional framing exclusions |
| `universe-sandbox.cmd --name ...-02 --check` after moves | Exit 1 as expected for reset-only mode: no retained `Universe-Source`; the separate rebase check verifies the applied result |

No Production change, source modification, Universe reset or pruning occurred.
No browser, visual identity or human crop acceptance was performed. The
instrumentation remains an uncommitted local change; no commit or push was
made.
