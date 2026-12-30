# Base sets: start BS0 and BS1a

- **From:** workflow-stream session (Beacon), this machine.
- **To:** the next workflow-stream (Beacon) chat on the same machine.
- **Created:** 2026-12-10. Branch `work/sandbox-rebase-acceptance`, based on
  `ecbdcd8d1c` plus this handoff's commit. Verify the actual branch state
  and fetch Harbor's commits before acting.
- **Delivery:** tracked continuation only; there is no private payload.
  Not yet acknowledged.

## Work

The active owner is the [art base sets plan](../../../../plans/_archive/completed/2026-12-10-art-base-sets.md),
Queue focus **BS0, BS1a**. Mechanism, evidence, bindings and open questions
live in the [art base sets design](../../../../design/art-base-sets.md). Do not
copy them here; read them.

| Task | State | Next entry gate |
| --- | --- | --- |
| BS0 | Workspace acceptance carried unchanged from WFP7. All five active workspaces were checked aligned on December 9; Drakness Background Custom Basic deployed December 9-10. | The user inspects and tests the organized workspaces; record acceptance and exceptions. |
| BS1a | Prototype implemented and fixture-tested; Sovereign Test prompts and workflows generated in the repo only (Sarazin female, Nizaras male; one replace and one extends card on Sarazin). | The user reviews the output and confirms the mechanism before any existing set migrates. |
| BS1b-BS5a | Not started. | BS1a confirmation; BS4a (refresh speed) before full catalogs. |

The source-driven plan is **closed and archived** at
[completed/2026-12-03-source-driven-art-pipeline.md](../../../../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md);
its [December 10 closeout](../../../../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#december-10-closeout)
maps every open item. Non-base-set follow-ups are in the holding
[art open topics](../../../../plans/2026-12-10-art-open-topics.md) (AT1-AT9); none
is Queue focus.

## First task: validate the closeout documentation

The user asked the next Beacon to validate all documentation and confirm
nothing was missed when closing the source-driven work. Suggested bounded
check, read-only unless something is wrong:

1. Read the archived plan's open boxes, prose follow-ups ("open",
   "awaits", "debt", "Owner:", "not yet") and the Dec 3 transfer ledger;
   confirm each has a destination in the closeout table, the base sets plan
   or open topics.
2. Check that live documents no longer call the source-driven plan the
   current owner (`docs/art/*`, `docs/design/art-*`, `data/art/README.md`,
   `data/art/_templates/README.md`, `docs/README.md`, the plans README and
   STATUS). Historical records (recaps, audits, collab, older handoffs)
   keep their prose with relinked targets only.
3. Look for anything the closeout did not cover. In particular,
   [art workflow generation](../../../../design/art-workflow-generation.md) is
   now a historical selected design, with the base sets design as the
   current direction; decide with the user whether it needs a status note
   beyond its December 10 gate sentence.
4. Flag for the user, without editing Harbor's plan: spine M6 ("cast
   workflow/lower-stage outfit/weapon coverage") overlaps base-set full
   catalogs, and spine IU15 still cites the archived plan's WFP4/WFP5.

## Authority

- Allowed: repository docs and code for the base sets plan; Sovereign Test
  generation in the repo (`prompts/`, `workflows/sovereign-test/`).
- Not allowed without explicit approval: workspace deploys, renders,
  migration of any existing set, deletion of per-hero copies, schema
  changes, and edits to the library stream's plans.
- The user pre-approved committing and pushing as changes land, to stay in
  sync with Harbor: fetch and merge first (Harbor works on the same branch).
- Approved: losing git history for per-hero copies deleted as their set
  migrates (each deletion still gets its own preview and approval).

## Evidence

- Commits: `a286b40044` (Drakness custom-basic), `ddcc12e57d` (base-set
  prototype), `2b173d76a5` (merge of Harbor), `ecbdcd8d1c` (stream transfer
  and set file), then this closeout and handoff commit.
- Tests last observed passing (December 10): base sets 12, validator 37,
  prompt generation 202, workflow 132, base sets plus CLI 31.
  `cmd /c bin\check.cmd` was run for this commit.
- Nothing was rendered. Sovereign Test is `planned` in
  `workflows/workspaces.json` and has no ComfyUI install.

## Processes

No background job, writer or waiter was left running.

## Resume

- Sovereign Test workflows without deploying (the `make` step alone):
  `python tools\workflows\comfy_workflows.py make --create --engine both --group sovereign-test --dry-run`,
  then `--apply`.
- Stage names for `--stage` are `edit`, `alpha` and so on, not `0_Edit`.
- Tests: `bin\test.cmd` and `bin\validate.cmd` register the base-set tests;
  run `cmd /c bin\check.cmd` before committing.
- No reset or intake is needed.
