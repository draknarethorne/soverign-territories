# Pull, reconcile and push handoff

- **From:** Harbor session (likeness/Gallery lead), new machine.
- **To:** a new Harbor chat on the same machine.
- **Created:** 2026-12-04 about 17:30 local. Based on local `HEAD` after
  this handoff's commit (parent `0cafba38d`) and on fetched
  `origin/work/sandbox-rebase-acceptance` at `7a77ef668`.
- **Delivery:** tracked continuation only; there is no private payload.
  Verify the actual branch state before acting.

## Dec 4 reconciliation result (same machine)

The original procedure below is historical after this local merge. **No push
is authorized yet.** Ask the user before publishing; recheck the remote tip
first if publication is later approved.

- Verified clean worktree on `work/sandbox-rebase-acceptance`, local parent
  `ce79b3916445f8489204d1fcd1be1eaa7864f398`. Fetch and remote inspection
  found `4273b851ddfb8090818d011662fae6d4da899757`, with 13 local and
  17 remote commits, not the original 16 remote commits.
- Dry-run merge reported the same ten documentation conflicts. Reconciled
  both machines' work using a merge, not a rebase. Code, data, prompts and
  workflows match the automatic merge tree exactly; none was manually edited.
- The user approved retaining the local library Queue focus. Combined plans
  already record WF1 complete, so that closed ID was removed from focus after
  the generator explicitly rejected it. IU3/IU4/IU5/IU11 remain open and
  holding. The workflow plan keeps its own WFP0/WFP1 focus.
- `cmd /c bin\todo.cmd` then exited 0 and regenerated the combined queue:
  five either-owner tasks and eight assistant tasks across both streams.
  P22's relabel survives in the archived manual plan and successor ledger;
  the remote closure decision remains intact. Three links to the moved
  finals plan were repaired.
- Required gates, using `.venv-processing\Scripts` on `PATH`:
  `cmd /c bin\check.cmd` exited 0 (all nine routine hooks passed);
  the three named likeness suites exited 0, **220 tests in 317.572 seconds**.
  Test scratch was scoped through `bin\_test-env.cmd` to ignored repository
  `tmp`; no installed library or human acceptance was inferred.
- No conflict markers or unmerged paths remain. A bounded link/heading scan
  of reconciled documents found the four known STATUS anchor misses, two
  occurrences of an existing spine anchor miss, and the existing historical
  `dual-input-thoughts.md` missing target. These predate reconciliation.
  `git diff --cached --check` reports three remote raw-feedback lines with
  trailing spaces; their bytes remain preserved, consistent with the routine
  hook's Markdown exclusion. This is not a clean whitespace-audit claim.
- Process inspection found no likeness/Gallery/ComfyUI writer. Existing
  read-only HTTP server processes 9948/32152 on port 18791 and their parents
  were left untouched. Production, Universes, sources and runtime evidence
  were not changed. No reset, intake or replay is needed.

## Work

Merge Beacon's 16 remote commits with Harbor's local commits. Resolve the
documentation conflicts so that both directions survive. Run the quality
gates, then push **only after the user confirms**.

Branch `work/sandbox-rebase-acceptance` tracks
`origin/work/sandbox-rebase-acceptance`; the merge base is `a1a4a7728`.

| Side | Commits | Content |
| --- | --- | --- |
| Remote (Beacon) | `2d3c159f6`..`7a77ef668` (16) | Source-driven art pipeline. About 27,500 changed files, mostly `workflows/`, `prompts/` and `data/art/`. Adds the [workflow design](../../../../design/art-workflow-generation.md) and [pipeline plan](../../../../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md), and archives the earlier workflow plans. |
| Local (Harbor) | `4b35db6a4`..`0cafba38d` (12), plus this handoff | Guarded legacy likeness entry points. Turn-112 recovery fixes (`72f0b9f0a`). Purple band (`779820d98`). Likeness design split into [current state](../../../../design/likeness-processing.md) and [future state](../../../../design/likeness-processing-future-state.md) (`0cafba38d`). |

The worktree was clean when this handoff was written. No code or data file
conflicts: 21 files overlap, and 11 of them merge automatically, including
`bin/help.cmd`, `bin/validate.cmd` and `docs/README.md`.

## Expected conflicts

An in-memory dry run (`git merge-tree --write-tree HEAD origin/...`)
reports these 10 files. Raising the rename limit does not change the list.

| File | Hunks | Resolution |
| --- | --- | --- |
| `docs/STATUS.md` | 2 | Keep both: Beacon's art-pipeline status and Harbor's Dec 4 likeness direction (design split; new-tool plan withdrawn). |
| `docs/plans/2026-11-05-priority-reset.md` | 3 | Keep both Beacon's workflow/pipeline rows and Harbor's likeness recovery and closeout rows. Keep one Queue focus; ask the user if the two compete. |
| `docs/plans/README.md` | 3 | Keep both link sets: Beacon's pipeline plan, and Harbor's design links and the note that the likeness plan was withdrawn. |
| `docs/plans/_archive/README.md` | 1 | Merge both sides' index entries. |
| `docs/art/prompt-migration-context.md` | 1 | Prefer Beacon's text. Keep Harbor's one-line link change only if its target exists. |
| `docs/plans/2026-10-12-roadmap-and-mvp-data.md` | 1 | Merge both. Harbor relabelled P10 as P22 (manual-source retirement); keep Beacon's newer plan links. |
| `docs/plans/2026-10-22-manual-prompts-to-art-library.md` | modify/delete | Beacon moved this file to `docs/plans/_archive/completed/`. Delete the old path, then apply Harbor's one-row P10-to-P22 relabel to the archived copy if that row exists there. |
| `docs/plans/_archive/superseded-library/2026-10-11-tidy-junk-organise.md` | 1 | Harbor archived this file while Beacon edited it at its old path. Keep the archived path and apply Beacon's edits there. |
| `docs/plans/_archive/superseded-prompts/2026-10-09-cli-simplification.md` | add/add | Both sides archived it, and the copies differ by about 18 lines. Combine both sides' archive notes. |
| `docs/todo.md` | 8 | Generated file: take either side, then run `cmd /c bin\todo.cmd`. Never resolve it by hand. |

Beacon owns workflow, prompt and art-pipeline text. Harbor owns likeness,
Gallery and photo-library text. Never drop either side's paragraphs just to
clear a conflict. The user also edits Markdown on the other machine, so
treat remote text as current, not stale.

## Procedure

1. Run `git status` and `git fetch origin`. If the remote has moved past
   `7a77ef668`, repeat the dry run and update the conflict table.
2. Merge rather than rebase, so the local evidence commits are preserved
   and no force-push is needed:
   `git -c merge.renameLimit=40000 merge origin/work/sandbox-rebase-acceptance`.
3. Resolve the conflicts, then confirm that no markers remain:
   `git grep -n -e '^<<<<<<<' -e '^>>>>>>>' -- docs`.
4. Regenerate the queue with `cmd /c bin\todo.cmd`.
5. Run the gates listed under Evidence, then commit the merge with the
   Copilot co-author trailer.
6. Report the results and ask the user before `git push`. Never force-push.

## Authority

- **Allowed:** fetch; a local merge; resolving conflicts in docs;
  regenerating `docs/todo.md`; running gates; a local merge commit.
- **User decides:** the push, any competing Queue focus, and every
  [future-state proposal](../../../../design/likeness-processing-future-state.md).
- **Prohibited:**
  - Production changes, Universe resets or pruning sources;
  - force-pushing or hand-editing generated tasks;
  - dropping Beacon's workflow or data changes.

## Evidence

- Before the merge, on `0cafba38d`: `cmd /c bin\check.cmd` passed
  (markdownlint, JSON and data-validation hooks).
- The likeness fixes were tested earlier with the `test_policy`,
  `test_normal_rebase` and `test_review_gallery` suites.
- Timing Universe `timing-most-wanted-20261204-01` (248 photos):

  | Step | Exit | Wall |
  | --- | --- | --- |
  | Preview | 0 | 758 s |
  | Apply | 0 | 510 s |
  | Installed check | 0 | 3 s |
  | Gallery check (0 actionable diagnostics) | 0 | 26 s |

  The outcome matched turn-112: 225 named Gallery, 6 named Review,
  17 Various/review.
- After the merge, run both gates and record their exit codes:
  - `cmd /c bin\check.cmd` (required, because Beacon's data and prompt
    changes are included);
  - with `.venv-processing\Scripts` on `PATH`:
    `python -m unittest tools.art.likeness_library.tests.test_policy tools.art.likeness_library.tests.test_normal_rebase tools.art.likeness_library.tests.test_review_gallery`.

  The merge does not touch likeness code. A failure there points to the
  environment or to shared tooling.

## Processes

This session started no likeness, Gallery or ComfyUI job and left none
running. A read-only browser page on the timing Universe's Gallery may
still be open. Confirm that no writer is running before merging.

## Exceptions

- Four anchor misses that `docs/STATUS.md` link checking reports predate
  this work.
- The full likeness suite has occasional transient Windows file-lock and
  flaky failures. Rerun a failing test on its own before calling it a
  regression.
- Universes `turn112-most-wanted-20261204-01` and
  `timing-most-wanted-20261204-01` remain intact as evidence. The recovery
  notes in the ignored folder
  `tmp\likeness-turn112-recovery-20261204-102302\` exist only on this
  machine and are not needed for the merge.

## Resume

No reset, intake or rerun is needed; start at Procedure step 1.

After the push:

1. The user reviews the future-state proposal tables row by row.
2. Then a small first increment: observability (preparation timing and
   worker count, timestamps, publication progress), recorded in the
   current-state doc as it lands.
