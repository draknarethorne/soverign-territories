# Likeness processing: current state

**Status:** describes what runs today, measured Dec 4 2026 at commit
`779820d98` plus uncommitted documentation. It is updated as each
increment toward the [future state](likeness-processing-future-state.md)
lands. It is a description, not an approval of current behavior. Rules are
owned by the
[processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership);
runnable syntax by the [likeness guide](../art/likeness.md).

## Entry points

| Command | Python entry | Role today |
| --- | --- | --- |
| `bin\library.cmd` (+ `library-preview`, `library-check`) | `likeness_library\normal_import.py` | Routine daily intake of selected arrivals; named-folder recovery modes |
| `bin\normal-rebase.cmd` | `likeness_library\normal_rebase.py` | Routine SIMPLE whole-library rebase; used for the Most Wanted baseline |
| `bin\people-gallery.cmd --check` | `gallery_maintenance.py` | Separate Gallery maintenance check; no matching |
| `bin\people-gallery-review.cmd` | `likeness_library\review_gallery.py` | Read-only Gallery/Review viewer |
| `bin\universe-sandbox.cmd` | `likeness_library\universe_sandbox.py` | Builds disposable Sandbox Universes |
| `bin\rebase-flow.cmd`, `bin\lean-continue.cmd`, `bin\rebase-replay.cmd` | `rebase_flow.py`, `lean_continue.py`, `library_rebase_replay.py` | Composed/continued/replayed rebases; `lean-continue` reaches clean-rebase core mode |
| `bin\likeness.cmd` | `tools\art\likeness.py` | Manual actions and maintenance; `reconcile` is a legacy alias |
| `bin\likeness-experiments.cmd`, `bin\likeness-reconcile-trial.cmd`, `bin\library-legacy.cmd` | experiments, trial, `library_sync.py` | Experimental or legacy |

There are 103 `bin\*.cmd` launchers in total. Two decision paths coexist:
the SIMPLE path (`normal_rebase` / `normal_import`, which reaches
`normal_admission`, `named_intake` and `reconciliation`/`planner`) and
clean-rebase core mode (`clean_rebase.py`), the only path that runs
automatic protection.

## SIMPLE rebase flow

```mermaid
flowchart TD
  A[Source inventory and SHA-256] --> B[Classify sources: IDs, versions, aliases, holds]
  B --> C[Prepare natives: detect, crop, quality]
  C --> D[Measure embeddings]
  D --> E[Trusted assessment: withdraw and reassess loop, joint restoration]
  E --> F[Fresh release selection and frozen cores]
  F --> G[Bounded two-round admission]
  G --> H[Settle: audit flags, may move strict red/purple]
  H --> I[Post-settle trusted reassessment]
  I --> J[Bind moves, retained-member check]
  J --> K{Preview or apply}
  K -- preview --> L[Preview receipt]
  K -- apply --> M[Recompute steps A-J, then validate, stage, transaction]
  M --> N[Publish derivatives and viewers, seal viewer inputs]
  N --> O[Applied receipt and recap]
  O --> P[Installed check and separate Gallery check]
```

| # | Step | Main code | What it decides or produces |
| --- | --- | --- | --- |
| 1 | Inventory | `normal_rebase._hash_sources` | Bound source rows and hashes |
| 2 | Classify | `_classify_sources` | Stable IDs, versions, aliases, duplicates, holds |
| 3 | Prepare | `_prepare_with_origin` -> `normal_products.prepare` | Prepared natives and quality evidence (parallel workers) |
| 4 | Measure | `normal_rebase._plan_once` | Embeddings for every selected source |
| 5 | Trusted assessment | `named_intake.assess_trusted_sources` | Supported/rival/hold per trusted photo; in-run protection of initially supported core voters |
| 6 | Release and cores | `_fresh_gallery_assessment` | Released membership; frozen identity cores |
| 7 | Admission | `normal_admission.two_round_plan` | Gallery, Review or Various placement per candidate |
| 8 | Settle | `_settle_plan` | Audit flags; may move unprotected non-core purple photos to a proven non-cast rival |
| 9 | Final reassessment | `assess_trusted_sources` again | Post-settle trusted decisions, without progress output |
| 10 | Bind and check | `_check_frozen_consistency` | Bound moves; retained members checked against frozen cores |
| 11 | Publish (apply) | transaction, viewers | Moves, derivatives, Gallery/Overview/Review, receipt and recap |
| 12 | Verify | `--check`, `people-gallery --check` | Installed receipt and Gallery maintenance state |

`_plan_once` is about 2,240 lines (`normal_rebase.py` is 5,723). Daily
intake (`normal_import`) routes through `reconciliation.plan_reconciliation`
and `planner`, not `two_round_plan`; its named recovery path uses
`two_round_plan`. Intake's step order has not been traced in the same detail.

## Long-running reconciliation

The long-running part is the trusted-source assessment (step 5) and, when
triggered, the deep joint regrouping diagnostic.

| Mechanism | What it does | Benefit | Concern |
| --- | --- | --- | --- |
| Withdraw and reassess | Reassesses every remaining trusted photo; any photo that is not supported is retired from its own folder's reference, then all are reassessed again until nothing more is rejected | Removes clear outliers before they shape a core | Each round shrinks the trusted core, which can cascade into fragmenting the folder the user asserted; rounds are unbounded |
| Joint restoration | Retries each rejected photo against all voters jointly; restarts after every success | Recovers photos wrongly withdrawn by the cascade | Roughly quadratic; no fixed total. 245 sources took about 2,300 comparisons |
| Deep joint diagnostic | Joint regrouping triggered by an assessment blocker | Explains blockers | Ran without finishing or an ETA in the Dec 2 expanded preview, which was stopped |
| Post-settle reassessment | Repeats step 5 after settle | Keeps decisions consistent after settle moves | Silent; duplicates work |

## Protection and color bands

| Safeguard | Where it applies today |
| --- | --- |
| Automatic photo protection (`protection.plan_protection`) | Only in clean-rebase core mode. Not called by SIMPLE rebase or daily intake. The turn-112 and timing catalogues have 0 protected photos. |
| Trusted-arrival protection (green/yellow/orange) | Not implemented. Step 5 protects initially supported core voters **only within the run**. |
| Protection on landing in a Gallery | Not implemented. |
| Cast (Sisters/Angels) | Category policy protects identities by default, disables automatic routing, merging and splitting; manual assignments and `z_<name>.txt` records are preserved. |
| Rejections, workflow selections, cores | Honored by classification, admission and settlement. |

| Band | Score | Used for |
| --- | --- | --- |
| Green | >= 0.55 | Display, decisions |
| Yellow | >= 0.30 | Display, decisions |
| Orange | >= 0.15 | Display, decisions |
| Red | < 0.15 | Display, decisions |
| Purple | < 0.05 (strict subset of red) | Display, settlement release check |

Category routing uses **separate** numeric gates, not the bands:

| Category | Gallery route | Review route | Merge |
| --- | --- | --- | --- |
| Sisters, Angels | 0.50 + 0.10 margin; automatic routing off | — | 0.65 |
| Models | 0.40 + 0.10 | 0.30 + 0.05 | 0.55 |
| Prospects | 0.35 + 0.10 | 0.30 + 0.05 | 0.48 |
| Potentials | 0.30 + 0.10 | 0.30 + 0.05 | 0.48 |

So a yellow score of 0.32 is not enough for a Models Gallery route. Trusted
purple release without a rival is not implemented.

## Timing baseline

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

## Issues and hot spots

| Area | Observation |
| --- | --- |
| Run flags | `normal-rebase` has 32 options and the standard run needs 11; `library` has 28 (12 are `--named-recovery-*`); `likeness.cmd` has 111. `--check` rejects run flags such as `--fresh-source-release` that preview and apply require. |
| Two decision paths | Automatic protection lives only in clean-rebase core mode, so the routine path never protects photos. |
| Fragmentation | The withdraw-and-reassess loop prunes trusted folders against their own shrinking references. |
| Unbounded loops | Restoration and joint diagnostics have no fixed total or ETA. |
| Duplicated work | Apply recomputes measurement and admission (~140 s); trusted assessment runs twice; viewer inputs are sealed in apply and again by the Gallery check. |
| Observability | Preparation time and worker count are misreported when preparation ran in the same preview; ~160 s of preview after the last phase is unattributed; publication and final reassessment print no progress; console lines have no timestamps. |
| Stacked thresholds | Display bands and category routing gates disagree. |
| Size | `_plan_once` is about 2,240 lines; `normal_rebase.py` 5,723. |
| Diagnostics noise | Apply logs 188 "report asset differs from regenerated bytes" lines. |
