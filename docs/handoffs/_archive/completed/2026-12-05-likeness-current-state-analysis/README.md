# Likeness current-state analysis and future-state work

| Field | Value |
| --- | --- |
| Sender | Harbor session that cleaned the Duval sources and ran the Dec 5–6 Universe series |
| Recipient | A new chat session on this same machine (Harbor) |
| Created | 2026-12-05 22:40; rewritten 2026-12-06 11:00 local with every run's results; the series was stopped at 10:50 |
| Branch / revision | `work/sandbox-rebase-acceptance` at `51e69dd21`, in sync with origin; this folder and the handoff index row are the only changes |
| Status | Local draft; not committed or acknowledged |

## Why this handoff exists

Dec 4–6 were spent running the existing process to prove that it still
works. It mostly does, and the runs exposed exactly where it breaks. The
focus now returns to the work they were meant to support:

1. An **in-depth current-state analysis**. Extend the
   [current state](../../../../design/likeness-processing.md) until it explains,
   with evidence, why each decision and each minute happens.
2. **Future-state work** on the
   [future state](../../../../design/likeness-processing-future-state.md),
   starting with the user's stated priorities below.

The direction is unchanged: measure and incrementally simplify the existing
SIMPLE path (`normal-rebase` and `library` intake). Do not rebuild it. The
Dec 2 new-tool plan failed because it underestimated the existing
complexity.

## User priorities (Dec 6)

The user expects these to streamline the process and resolve many of the
issues below. Work them in this order:

1. **Automatic protection of incoming trusted-folder photos and
   identities.** This is the #1 priority, and its rules still need
   refining with the user. The contract already selects a target that is
   **not implemented**. See the
   [Dec 2 trusted-folder rules](../../../../art/likeness-processing-contract.md),
   around "Trusted named arrivals with an initial green, yellow or orange
   score receive automatic photo protection".

   | Selected (Dec 2) | Today |
   | --- | --- |
   | Score each photo independently of itself and its duplicates. | |
   | Protect initially green, yellow or orange trusted photos regardless of voting. | Automatic protection runs only in clean-rebase core mode, never in SIMPLE rebase or intake. |
   | Do not repeatedly shrink an accepted core over same-folder pose variation. | Step 5 protects initial core voters only within one run. |

2. **The reassessment phase** (withdraw-and-reassess plus joint
   restoration). This is the mechanism that loses cores and that scales
   badly; see F1 and F2.
3. **Lost cores and core conflicts.** Explain them, then prevent them
   through 1 and 2. Do not hide them, and do not relax the publication
   block.

## Run results (Dec 4–6)

All runs are fresh LEAN runs in empty Universes on this machine, using its
default 4 preparation workers. Times are in seconds and come from each
receipt's `plan.phaseLog` and from the series log.

| Universe | Input | Photos (folders) | Preview | Apply | Checks | Outcome |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `timing-most-wanted-20261204-01` | `B:\Most Wanted` | 248 (11) | 758 | 510 | all 0 | Matched turn 112 |
| `duvals-pair-20261205-04` | Duvals (before the final source cleanup) | 134 (2) | ~130 (phase sum) | ~176 (phase sum) | all 0 | Molly 58 kept / 46 Review; Mauve 27 / 3 |
| `angels-20261205-02` | `Angels 2026-12-05` | 750 (11) | 1,130 | 1,451 | all 0 | 700 kept, 40 Review, 10 other identity |
| `sisters-20261205-02` | `Sisters 2026-12-05` | 1,062 (10) | 2,895 | 3,580 | all 0 | 971 kept, 38 Review, 53 other identity |
| `mw-angels-20261205-01` | `Most Wanted 2026-12-05 Angels` | 910 (20) | 10,975 | **exit 1 after 1 s** | not run | **Publication blocked:** 3 lost cores, 30 core conflicts |
| `mw-sisters-20261204-01` | `Most Wanted 2026-12-04 Sisters` | 1,379 (22) | **stopped at 34,600** | not run | not run | Stopped by the user's choice because it would block like MW Angels. Its first trusted assessment finished at about 02:23 after 12,300 comparisons. It then ran silent but CPU-active for about 8.5 hours in admission and final reassessment until 10:50 Dec 6. No plan receipt was written. |
| `mw-duvals-20261204-01` | `Most Wanted 2026-12-04 Duvals` | 380 (13) | not started | — | — | Cancelled with the series; no Universe was created. It has the same new small folders as MW Angels. |

Phase times in seconds (preview, except publication, which comes from the
apply):

| Phase | 248 | 750 | 1,062 | 910 (MW Angels) |
| --- | ---: | ---: | ---: | ---: |
| Preparation (preview only; reused by apply) | ~450 | 658 | 879 | 1,005 |
| Measurement and trusted assessment | 67 | 262 | 687 | 1,309 |
| Admission and final reassessment | 77 | 202 | 1,312 | **8,646** |
| Publication (apply) | 365 | 971 | 1,547 | — |
| Trusted-assessment comparisons (console) | not recorded | 2,200 | 3,100 | **11,000** |

MW Sisters reached 12,300 comparisons in its first assessment, then spent
more than 30,000 s in admission without finishing, compared with 8,646 s
for MW Angels. The apply recomputes measurement and admission rather
than reusing the preview plan: in Angels, both the preview and the apply
spent 261 s on measurement and 202 s on admission. Only preparation is
reused (658 s in the preview, 6 s in the apply).

## Findings

These are observations, not decisions. Scores and routing are evidence, not
identity truth.

- **F1. A few small, look-alike folders destabilize established
  identities.** MW Angels contains the same 750 photos as Angels plus 160
  photos in 10 small new folders. Trusted status (supported / rival / hold)
  of the shared identities changed as follows:

  | Identity | Angels | MW Angels |
  | --- | --- | --- |
  | Adrianna Cruz | 114 / 1 / 5 | 100 / 14 / 6 |
  | Angelica Vale | 54 / 1 / 1 | 45 / 8 / 3 |
  | Anya Sloane | 114 / 2 / 3 | 114 / 4 / 1 |
  | Victoria Belzar | 70 / 2 / 4 | 69 / 3 / 4 |

  The new folders themselves are heavily contested:

  | Folder | Supported / rival / hold |
  | --- | --- |
  | Petra Cole | 28 / 16 / 3 |
  | Zara Lane | 20 / 13 / 2 |
  | Amara Cross | 13 / 9 / 1 |
  | Jacinta Alden | 13 / 7 / 0 |
  | Nadia Lora | 13 / 6 / 3 |
  | Lora Cross | 3 / 6 / 0 |

  Comparisons rose about 5 times and admission time about 43 times for a
  21% increase in photos.
- **F2. Lost cores come from the reassessment loop, and they block
  publication.** In `named_intake.initial_trusted_core_continuity`, a photo
  is "lost" when it was supported in the first pass and was in its folder's
  initial core, but is no longer supported at the end. `normal_rebase.py`
  near line 3248 then blocks publication: any lost photo or blocking
  conflict stops apply, with "trusted source assessment blocks publication".

  All three MW Angels lost cores share the reason "reassessment supports the
  source, but restoring its vote requires a new joint assessment":

  | Photo | Folder | Own score | Best other |
  | --- | --- | ---: | --- |
  | `image_7518035165761508076` | Adrianna Cruz | 0.18 | Amara Cross 0.30 |
  | `image_7518040212685416625` | Petra Cole | 0.18 | Zara Lane 0.29 |
  | `shot_20261019151956` | Angelica Vale | 0.21 | Petra Cole 0.29 |

  None of the rivals is clear: each rival scores only about 0.1 above the
  photo's own folder, near the 0.30 yellow display boundary. Under the selected Dec 2 rule, these photos would have kept
  automatic protection from their first-pass score. The block is a correct
  safeguard; the cause to fix is the loop, not the block.
- **F3. Core conflicts** (`intakeCoreProtectionConflict`) by run: Duvals
  Run 04 had 10, Angels 33, Sisters 37 and MW Angels 30. The receipt's
  `initialTrustedCoreContinuity` records protected, released-to-rival, lost
  and conflicted IDs for each run. Neither Angels nor Sisters lost a core
  photo. A6 asks where conflicts come from and whether they match the
  contract's color and gate tables.
- **F4. Empty Universes do not test cast behavior.** `--source-various`
  imports each named folder as `Various/<name>`, so trusted named intake
  forms new identities under Models, Prospects or Potentials. Every
  destination in these receipts is `Models/...` or `Various/review`, even
  for Sisters and Angels inputs. Cast rules never applied: automatic routing
  off, the 0.50 gate and identity protection. That is how 30 photos from the
  392-photo Maisie Savannah folder could be routed to Natti Nova. Before
  judging cast behavior from a Universe, decide whether Universes must seed
  cast categories.
- **F5. Source quality dominates the outcome.** After the Duval cleanup,
  Molly kept 103 of 104 photos (Run 04: 58) and Mauve kept 28 of 30.
- **F6. The cross-identity content guard works.** A preview stopped in
  7 seconds when one photo was in two named folders. Keep this guard.
- **F7. Same-ID, different-bytes pairs are untested.** A Facebook original
  and an old renamed crop (`<name>_image_<id>`) both map to
  `photo:image_<id>`. They were removed from the test inputs, so whether the
  engine blocks, aliases or silently picks one is unproven. A small fixture
  test should settle this.
- **F8. Observability is poor at scale.** Long phases print nothing for
  20 minutes to more than 7 hours; liveness was confirmed only through CPU
  use and file times. Admission and publication have no progress or ETA.
  Console lines carry no timestamps.

## Gaps in the current-state analysis

Each answer belongs in the current-state document with its evidence (a
receipt, `file:line` or a measurement), not in this handoff.

| # | Question | Starting evidence |
| --- | --- | --- |
| A1 | Exactly how does trusted assessment work today: first pass, withdrawal, reassessment and joint restoration? What is protected in-run, and what is lost? How many rounds and comparisons does it take, and what drives the count? | F1, F2; `named_intake.assess_trusted_sources`, `initial_trusted_core_continuity` |
| A2 | What would the Dec 2 trusted-arrival protection and a single leave-one-out assessment change on the same inputs? Which existing tests and receipt readers depend on the current loop? | Contract Dec 2 bullets; MW Angels inputs |
| A3 | Why does admission grow so much faster than photo count? | Phase table; MW Sisters partial `preview-console.log` |
| A4 | How does daily intake (`normal_import` -> `reconciliation` / `planner`) work step by step, and where does it differ from rebase? | Current state says it "has not been traced in the same detail" |
| A5 | How are `z_<name>.txt` and `x_<name>.txt` records read, and what do they protect, in Production and in a Universe? | Requested in the turn-112 review; not documented end to end |
| A6 | Where do "clear rival" moves, Review holds and core conflicts come from? Do they follow the contract's color and gate tables? | F3; current state notes that display bands and routing gates disagree |
| A7 | Which repeated work could reuse the preview: apply recomputing the plan, trusted assessment running twice, viewer sealing twice? Which bindings must stay? | Phase table; current-state "Duplicated work" row |
| A8 | Should Universes seed cast categories so they test cast behavior? | F4 |
| A9 | What option and launcher surface do routine runs actually use? | 103 launchers; 32 `normal-rebase` options |

## Live process

**No likeness job is running.** At the user's request, the series was
stopped by process ID at 2026-12-06 10:50, because the remaining runs would
block like MW Angels.

- Driver: `tmp\dup-audit-20261205\run-series.ps1`.
- Log: `tmp\dup-audit-20261205\series.log`.
- `mw-sisters-20261204-01` is a partial preview with no plan receipt. Its
  console log, `preview-console.log`, is kept for timing evidence.
  Do not resume or reuse it.
- `mw-duvals-20261204-01` was never created.

An unrelated Universe viewer `http.server`, running on port 18791 since
Nov 27, is not part of this work.

Rerun a Universe only under a new name and only if the user asks. Never
reuse a partial one, and never start a second writer on the same root.

Read-only helpers in ignored `tmp\dup-audit-20261205\`:

| Helper | Output |
| --- | --- |
| `summarize_run.py <universe>` | Per-identity summary from an applied receipt |
| `summary-*.txt` | Saved summaries |
| `cross-angels.jpg`, `maisie-to-natti.jpg` | Contact sheets of photos placed in another identity |

## Authority

- **Allowed:**
  - Read-only analysis of code, receipts and Universes.
  - Editing the current-state document with measured evidence, and the
    future-state document with recorded user decisions.
  - Running focused tests.
  - Read-only browser checks of Universe viewers.
- **User decides:**
  - The refined auto-protection rules and every other rule or contract
    change.
  - Every future-state row.
  - Every identity call, including the 30 Maisie photos, the
    cross-identity placements and the Originals callouts below.
  - Any new Universe run, and every commit or push.
- **Prohibited:**
  - Changing Production (`B:\Sovereign Territories`).
  - Resetting or removing Universes.
  - Pruning or moving sources without a request.
  - Weakening the publication block or the rejection, cast, core or
    photo-protection safeguards.
  - Hand-editing `docs/todo.md`.

## Source state and open user decisions

The Dec 5 source cleanup is summarized only by category. The detailed logs
and inventories are local-only in ignored `tmp\dup-audit-20261205\` and are
optional context.

- **Duvals:** `B:\Most Wanted Backups\Duvals 2026-12-05` is the canonical
  set (Mauve 30, Molly 104, plus the `x_`/`z_` records). It was replicated
  byte for byte to the six Duval folders in Backups and Originals.
- **Duplicates:** exact and near duplicates within the same folder, and
  renamed crop variants, were removed from Backups or set aside in
  Originals under `B:\Sovereign Territories Originals\_set-aside\`. Nothing
  was merged across folders.
- **Open callouts for the user:**
  - Remaining cross-folder and cross-identity overlaps in Originals,
    including Adrianna Cruz/Isabel Garcia (33), Coralie Quinn/Nova Lane (29)
    and Duval copies in Various 9.
  - One Aria Muse/Kylie Voss photo is still in both Originals folders.
  - The Kelly Oconnel/Oconnell folder-name typo.
  - Near-duplicate pairs reported but not changed.

## Resume

No reset, intake or rerun is needed to begin.

1. Confirm that no likeness process is running and that the worktree
   matches the branch and revision above.
2. Read the [current state](../../../../design/likeness-processing.md), the
   [future state](../../../../design/likeness-processing-future-state.md) and
   the contract's Dec 2 trusted-folder bullets.
3. Answer A1 and A2 first. Trace trusted assessment in code, and use the
   MW Angels preview receipt as the worked example. Record the answers in
   the current-state document.
4. With the user, refine the automatic-protection rules for trusted photos
   and identities one question at a time. Record decisions in the contract,
   then in the future state.
5. Propose one increment, with a measured baseline and focused tests, that
   implements the selected protection and replaces the repeated
   reassessment with one independent assessment. Prove it on the MW Angels
   inputs: no lost cores, comparable placements, and a lower comparison
   count and admission time. Pair it with the minimal observability needed
   to measure it (timestamps, phase totals, admission progress).
6. Continue A3–A9 as the work needs them. Ask the user before committing,
   and run `cmd /c bin\check.cmd` with `.venv-processing\Scripts` on
   `PATH` before any commit that includes docs.
