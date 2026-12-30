# Likeness runs

Evidence from likeness runs: what each run did, what it measured, and how
it compares with earlier runs on the same inputs.

- The [current state](../../design/likeness-processing.md) describes the
  flow and lists the areas of concern. It links here for evidence instead of
  holding run detail.
- The [future state](../../design/likeness-processing-future-state.md) and
  the [processing contract](../../art/likeness-processing-contract.md) own
  the target and the rules. A run never changes a rule by itself.
- What a run teaches and the work it leads to go in the
  [priority-reset plan](../../plans/2026-11-05-priority-reset.md).

Write one document per run, or per comparison, named
`YYYY-MM-DD-<short-name>.md`. Record the Universe or root, input, code
revision, command, receipts and phase times. Keep measurements separate
from interpretation, and say what was not measured.

Universes deleted Dec 9 to prepare the rerun under the Dec 9 rules:
`dupprobe-20261208-01`, `holdprobe-20261208-02`, `duvals-20261208-01`,
`mw-20261208-01`, `mw-angels-20261205-01`,
`mw-angels-rivalreview-20261207-01` and `mw-clean-20261207-01`. Their GUI
links in the run documents no longer open. Their top-level run receipts,
console logs and catalogue were copied, hash-verified, to
`B:\Sovereign Territories Universes\_retired-receipts\<id>`. The latest run
for each source is kept for comparison.

Universes retired Dec 14 with `bin\universe-retire.cmd` (superseded by later
runs of the same input; about 194 GiB): `mw-20261208-02`,
`mw-20261209-01`, `mw-perf-20261212-02`, `duvals-20261208-02`,
`duvals-20261209-01`, `duvals-20261210-01`, `duvals-20261210-02`,
`duvals-perf-20261212-01`, `duvals-perf-20261212-02`,
`combined-20261209-01`, `combined-20261210-01`, `combined-20261210-02`,
`female-20261208-01`, `female-20261210-01`, `people-20261208-01`,
`sovereign-females-20261210-01` and `sovereign-females-20261210-02`.
Their run receipts, console logs, catalogue, centering pin and Universe
manifest are kept, SHA-256 verified with relative paths, in
`_retired-receipts\<id>` with a `retire-receipt.json`; `--check`
re-verifies them. Their GUI links no longer open. The `females-v1`
centering reference is stored in the repository registry and does not
depend on them. Kept: the Dec 12 verification series and performance
baselines, `angels-20261208-01` and `sisters-20261208-01` (the only runs of
those inputs, for L3), and the Dec 14 performance runs.

Universes retired Dec 15 with `bin\universe-retire.cmd` (superseded by later
runs of the same input; about 237 GiB; `--check` verified every kept
receipt): `combined-20261212-01`, `combined-perf-20261212-01`,
`duvals-20261212-01`, `duvals-perf-20261212-03`, `female-20261212-01`,
`female-perf-20261212-01`, `mw-20261212-01`, `mw-perf-20261212-01`,
`mw-perf-20261214-01`, `mw-c8-20261215-01`, `mw-l2-20261215-01`,
`mw-l2-20261215-02`, `people-20261212-01`, `people-perf-20261212-01`,
`sovereign-females-20261212-01` and `sovereign-females-perf-20261212-01`.
Kept: the latest run of each input (`*-perf-20261214-*`,
`mw-l2-20261215-03`, `sovereign-females-l2-20261215-01`), the superset
baseline `sovereign-females-perf-20261214-02`, `mw-perf-20261214-02`, and
`angels-20261208-01` and `sisters-20261208-01`.

Universes retired Dec 17 with `bin\universe-retire.cmd` because their
catalogues no longer validate against the current schema after the L2/L3
retirements (`family`, `groupId`, `identityAnchors`), about 129 GiB;
`--check` verified every kept receipt: `combined-perf-20261214-01`,
`duvals-perf-20261214-01`, `female-perf-20261214-01`,
`mw-perf-20261214-02`, `people-perf-20261214-01`,
`sovereign-females-perf-20261214-02`, `angels-20261208-01` and
`sisters-20261208-01`. Their original inputs remain in
`B:\Sovereign Territories Intake`; the `females-v1` centering reference
does not depend on them. Kept, and valid: `mw-l2-20261215-03`,
`sovereign-females-l2-20261215-01`, `mw-l3-20261217-01` to `-03`, and
`mw-cast-l3-20261217-01`.

## Dec 18 combined cast acceptance

The reset-only combined Most Wanted + Sisters + Angels Universe was applied
from its reviewed preview and passed its installed check. See the [run
report](2026-12-18-mw-cast-l3-applied.md); step-back and human identity/crop
acceptance remain open.

## Dec 19 storage and performance comparison

Eight fresh LEAN Universes ran from the cleaned inputs on Dec 18-19. All
preview, apply, receipt and Gallery checks passed. The [comparison report](2026-12-19-storage-performance.md)
records timing, logical and inode-aware storage measurements, and the
unresolved performance/storage questions. The user's approval of the Dec 19
Sovereign Females baseline (`sovfem-1209-l3-20261219-01`) and the Katia
viewer evidence on that baseline are recorded in the
[delivery closeout](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout).

## Dec 17 Most Wanted control

Harbor, `B:\Sovereign Territories Universes`, L2 `mw-l2-20261215-03`
versus `mw-l3-20261217-01`. Both fresh LEAN, reset-only, three workers,
same 243 source paths and hashes, model and centering. Each run retains
`_reports\runs\console-perf\perf-run.json` and `normal-rebase-<id>.json`
under `_reports\runs`. L3 ran on `56f38bd526` plus worktree diff SHA-256
`53ffd1127a6d79ef1640d53bf8781c4ed220baecff6af3cdcac801c5fb94c40e`.

```text
bin\likeness-perf.cmd run --name mw-l3-20261217-01 --source "B:\Sovereign Territories Intake\Most Wanted 2026-12-08" --workers 3 --centering-reference females-v1 --apply
bin\likeness-perf.cmd compare mw-l2-20261215-03 mw-l3-20261217-01
```

All exits 0 (09:09:33-09:22:36): build 1.45 s, check 0.47 s, preview
503.58 s, apply 253.31 s, receipt check 3.68 s, Gallery check 20.40 s.
The 1,207 library and 4,656 report images matched paths and bytes; all
11 retained groups matched. Mapping generated IDs by folder and normalizing
run IDs, all moves, photo records, trusted assessments, core snapshots,
final scores and 27 audit flags matched. Only ten named-intake timestamps
differed in the catalogue. Policy/configuration and run fingerprints
differ; the 228 initial release rows lost only a null `castSeed` field.
Browser smoke opened Native Gallery, Overview, Review and recap; not human
acceptance or comprehensive link/thumbnail verification.

No cast markers, existing identities or recorded rejections here. Among
234 photos counted toward their own supplied identity, 166 had a saved
rival score of at least 0.30, across all ten people. These were peers in
one batch, not existing rivals. This is a sensitivity warning for the
new-name stop, not a measured incremental hold rate.

## Dec 17 Most Wanted after rival-stop retirement

Harbor, fresh reset-only LEAN `mw-l3-20261217-02` versus L2
`mw-l2-20261215-03`. Same 243 source rows and hashes, three workers, and
`females-v1` centering/model. The run receipt binds `56f38bd526` plus
worktree diff SHA-256
`6f315ef05c4600e14ea1a43484d5d7a0429e629c5f7df13d38dbf1ccfabf8723`.

```text
bin\likeness-perf.cmd run --name mw-l3-20261217-02 --source "B:\Sovereign Territories Intake\Most Wanted 2026-12-08" --workers 3 --centering-reference females-v1 --apply
bin\likeness-perf.cmd compare mw-l2-20261215-03 mw-l3-20261217-02
```

All six steps exited 0 (10:27:03-10:40:00): build 1.45 s, Universe check
0.43 s, preview 496.48 s, apply 255.06 s, receipt check 3.66 s, and Gallery
check 19.56 s. Receipts and console logs are preserved under the run's
`_reports\runs`. All 1,207 library images and 4,656 report images matched
paths and bytes; the 11 retained processing groups matched. All 243
moves, trusted assessments, core snapshots, final scores and 27 audit
flags matched. The normalized catalogue (person IDs mapped by folder,
run ID and named-intake timestamps ignored) matched for all 10 people
and 243 photos. Initial release assessments matched after omitting the
retired null `castSeed` field.

Browser smoke loaded a representative image in Native Gallery, People
Overview, Review, and the recap's prepared evidence. The recap still
requests 329 missing thumbnails from the former `Various` paths (270
source and 59 prepared links), the same counts as both controls. No
human acceptance, existing-rival exercise or combined cast proof here.

## Dec 17 Most Wanted after cast admission retirement

Harbor, fresh reset-only LEAN `mw-l3-20261217-03` versus L2
`mw-l2-20261215-03`, after cast admission was retired (option B). Same
243 source rows, three workers and `females-v1` centering. The run receipt
binds `7ea5994b10` plus worktree diff SHA-256
`b8375c3be19c4c2993caf0941db28b0c5ad052b249d6b28b898748702e18f14f`.

```text
bin\likeness-perf.cmd run --name mw-l3-20261217-03 --source "B:\Sovereign Territories Intake\Most Wanted 2026-12-08" --workers 3 --centering-reference females-v1 --apply
bin\likeness-perf.cmd compare mw-l2-20261215-03 mw-l3-20261217-03
```

All six steps exited 0 (12:03:39-12:16:36): build 2.18 s, Universe check
0.45 s, preview 492.47 s, apply 258.21 s, receipt check 3.67 s and Gallery
check 19.82 s. A first attempt stopped at the memory precondition (1.9 GiB
free while ComfyUI ran) before creating the Universe. All 1,207 library
images and 4,656 report images matched paths and bytes; the 11 retained
groups matched. With person IDs mapped by folder and code/policy hashes,
timestamps and the retired cast fields (`castNameCorrections`,
`lockCastAdmission`, `automaticCastEvidence`, `castCoreRelease`,
`castReviewMinimum`, null `castSeed`) ignored, the run report and the
catalogue matched L2 exactly.

Browser smoke: Gallery 88/88, Review 103/103, applied recap 270/270 and
audit 240/240 images loaded, no page errors and no cast-admission wording.
Most Wanted has no cast folders, so this proves non-cast parity only; the
combined Most Wanted + Sisters + Angels Universe remains cast acceptance.

## Run index

| Run | Input | Code | Outcome |
| --- | --- | --- | --- |
| [Storage and performance comparison, Dec 19](2026-12-19-storage-performance.md) | Most Wanted 243; Duvals 134; Angels 817; People 944; Sisters 1,075; Female 2,309; MWSA 2,056; Sovereign Females 3,641 | `42fb38e10e` + worktree diff | All eight preview/apply/receipt/Gallery checks pass. No broad, controlled speedup established; logical footprint is lower, but physical savings are unpaired. Sovereign Females: 23.35 GiB unique, 28,860 hard-linked paths |
| [Performance slice 1, Dec 12: config reuse](2026-12-12-performance-config-reuse.md) | Same six inputs as the Dec 12 series | `7506381ea7` + worktree | Observed apply 24-34% lower (superset 6,220 to 4,109 s); six-run image/placement parity verified; all run checks and 186 focused tests pass; broader selection has one pre-existing import failure |
| [Verification series, Dec 12](2026-12-12-verification-series.md) | Superset 3,641; People 944; Most Wanted 243; Duvals 134; Female 1,722; Combined 1,964 | `3dfbc2e6ff` | All six preview/apply/receipt/Gallery checks pass. Superset A15 moves 14 -> 6; unformed photos stay staged. Duvals catalogue parity holds; Combined differs only by Katia's 3 staged photos. Browser/human acceptance remains |
| [Timing baseline, Dec 4](2026-12-04-timing-most-wanted.md) | `B:\Most Wanted`, 248 photos | `779820d98` | Passed; 758 s preview, 510 s apply |
| [Universe series, Dec 4-6](2026-12-05-universe-series.md) | Angels, Sisters, MW Angels, MW Sisters | `51e69dd21` | Three passed; MW Angels blocked; MW Sisters stopped |
| [MW Angels, Dec 5: blocked baseline](2026-12-05-mw-angels-blocked.md) | MW Angels, 910 photos | `51e69dd21` | Publication blocked by 3 lost cores |
| [MW Angels, Dec 6: trusted auto-protection](2026-12-06-mw-angels-auto-protection.md) | Same as Dec 5 | Slice 1 (uncommitted) | Passed through apply and checks; 0 lost cores; all 850 protected photos in their home Gallery |
| [MW Clean, Dec 7: admission timers](2026-12-07-mw-clean-timers.md) | MW Clean, 246 photos | `ddca3d5b4` | Preview passed in 603 s; admission took 7 s, so the slow case did not reproduce |
| [MW Duvals, Dec 7: slow admission gone](2026-12-07-mw-duvals-timers.md) | MW Duvals, 380 photos | `ddca3d5b4` | Preview passed in 695 s; admission took 17 s, down from 976 s on Dec 5; not blocked |
| [MW Angels, Dec 7: single assessment confirmed](2026-12-07-mw-angels-confirmation.md) | Same as Dec 5 | `b767ecffd` | Preview 1,332 s, apply 1,666 s (Dec 6: 19,718 s and 20,204 s); admission 105 s; 0 lost cores; checks pass at `b767ecffd` |
| [MW Angels, Dec 7: publication sub-step timings](2026-12-07-mw-angels-publication-timers.md) | Same 910-photo input | `1ff817912` + local timing patch | SIMPLE `normal-rebase` / LEAN profile; apply 1,708 s, publication 1,379 s; product/workflow staging 974 s |
| [MW Angels, Dec 7: first pass final (C2)](2026-12-07-mw-angels-c2.md) | Same 910-photo input | `fc108470d` | Preview 1,617 s, apply 1,692 s; admission 2.6 s (was 111.9 s); 0 lost cores; one placement changed (rival kept); checks pass |
| [MW Angels, Dec 8: trusted rivals wait in Review](2026-12-08-mw-angels-rival-review.md) | Same 910-photo input | `b22c76ed9` | Same assessment as C2; exactly the 12 rivals moved from the rival's Gallery to its Review; checks pass |
| [Most Wanted, Dec 8: L1 baseline](2026-12-08-mw-baseline.md) | `Most Wanted 2026-12-08`, 243 photos | `941a59183` | Preview 490 s, apply 381 s; 202 protected in-run but 0 in the catalogue; Katia formed no identity and one photo reached Lora Cross's Gallery; 11 empty source folders |
| [Most Wanted, Dec 8: L1 single pass](2026-12-08-mw-l1-single-pass.md) | Same 243 photos, byte-identical | `17102a608` + L1 worktree | Preview 657 s (2 workers), apply 417 s; placement identical to the baseline; 202 protected in the catalogue; 22 empty source folders removed; 78 audit flags; 4.74 GB; checks pass |
| [Duvals, Dec 8: L1 single pass](2026-12-08-duvals-l1-single-pass.md) | `Duvals 2026-12-05`, 134 photos | `17102a608` + L1 worktree | Preview 174 s, apply 175 s; 80 in Gallery, 54 held in Review (51 Molly); no rivals or cross-placement; 34 audit flags; 1.06 GB; checks pass |
| [Angels, Dec 8: L1 single pass](2026-12-08-angels-l1-single-pass.md) | `Angels 2026-12-05`, 742 photos | `17102a608` + L1 worktree | Preview 1129 s, apply 1264 s; 695 in Gallery, 41 held (36 face quality), 6 rivals in the rival's Review; 46 orange audit flags; 9.30 GB; checks pass |
| [Sisters, Dec 8: L1 single pass](2026-12-08-sisters-l1-single-pass.md) | `Sisters 2026-12-05`, 1058 photos | `17102a608` + L1 worktree | Preview 1622 s, apply 2086 s; 969 in Gallery, 37 held, 52 rivals in Review (32 Maisie Savannah photos score as Natti Nova); 66 audit flags; 10.98 GB; checks pass |
| [Duvals, Dec 8: red trusted photos stay in Gallery](2026-12-08-duvals-red-gallery.md) | `Duvals 2026-12-05`, 134 photos | `189b98c8d` + worktree | Preview 148 s, apply 167 s; Molly's 26 red and Mauve's 3 red now in their named Gallery (nonvoting); 24 purple still released; 1.14 GB; all checks pass |
| [Female and People, Dec 8-9: overnight bulk runs](2026-12-09-female-people-bulk.md) | `Female 2026-12-08` 1,722 photos; `People 2026-12-08` 944 photos | `189b98c8d` + worktree | Female: preview 3,181 s, apply 2,831 s, 21.46 GB. People: preview 1,284 s, apply 1,327 s, 11.71 GB. All checks pass, not blocked; 3 two-photo folders placed into another identity's Gallery |
| [Run review, Dec 8-9: six Universes](2026-12-09-run-review.md) | MW, Duvals, Angels, Sisters, Female, People (latest runs) | Receipts only | Core solid: all passed, none blocked; remaining edges are source cross-over (Maisie Savannah / Natti Nova, Nova Lane / Coralie Quinn, Petra Cole, Aria Laurent) and unformed folders; HTML companion in `reports\likeness-run-review` |
| [Most Wanted, Dec 9: rival rule A15/B2](2026-12-09-mw-rival-rule.md) | `Most Wanted 2026-12-08`, 243 photos | `0a9292e42` | Preview 591 s, apply 372 s; 3 A15 moves, 9 B2 "Rival conflict" flags (6 Petra Cole), 11 rivals in Review; 4.79 GB; all checks pass |
| [Duvals and combined, Dec 10: reruns after retiring the old engine](2026-12-10-l2-reruns.md) | `Duvals 2026-12-05` 134 photos; `Soverign Territories 2026-12-09` 1,964 photos | `475f87977` | Duvals: Molly 103 in Gallery (was 79), 5 holds (was 54). Combined: preview 2,820 s, apply 3,419 s (was 3,387 s and 4,165 s); no rival Review spill; 1 A15 move; 2 purples released, which led to the Dec 10 stay-home rule; all checks pass |
| [Verification reruns, Dec 10: cast-as-Models and entry provenance](2026-12-10-verification-reruns.md) | Duvals 134; combined 1,964; `Female 2026-12-08` 1,722; `Sovereign Females 2026-12-09` 3,733 | `78c7d8cab7` | Gate passed: Duvals identical; combined differs only by the 2 purples kept home; Female changes only by band rules (13 A15 moves). Every photo has an entry record. Superset first stopped at preflight on 44 cross-identity duplicates; after the user merged them, `sovereign-females-20261210-02` passed every step: 81 identities, 3,686 photos, 14 A15 moves |
