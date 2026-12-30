# Base sets: independent review (BS1e)

- **From:** workflow-stream session (Beacon, agent-988b0aa1a698), this
  machine.
- **To:** the independent reviewer the user chooses: Harbor, or a fresh
  Beacon chat with no prior context on this design.
- **Created:** 2026-12-11. Branch `work/sandbox-rebase-acceptance`, input
  revision `30fb340603` plus this handoff's commit. Fetch and merge before
  starting; record the revision you actually reviewed.
- **Delivery:** tracked only; there is no private payload. The prototype's
  scratch output is never transferred: the reviewer builds it locally.
  Not yet acknowledged.

## Work

The owner is BS1e (second design re-review) in the
[art base sets plan](../../plans/_archive/completed/2026-12-10-art-base-sets.md). The questions
and the place to answer them are in the
[review brief](../../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md),
routed by the [review thread](../../collab/_archive/completed/2026-12-10-art-base-sets-review/README.md).
The design is [art-base-sets.md](../../design/art-base-sets.md). Do not copy
it here; read it.

| Item | State | Next entry gate |
| --- | --- | --- |
| Design | Governing principle, trait-driven selection, named sharing (`-as-<owner>`) and standardisation decisions recorded | Independent review findings |
| Standardisation prototype v2 | Tracked in [prototypes/art-workflow-sources](../../../prototypes/art-workflow-sources/README.md); 21 proofs pass; all 4,450 retained later prompts match production | The reviewer rebuilds it and evaluates the whole scope (Q-988b0aa1a698-8) |
| Angel classes | Recorded in the [Angel codex](../../codex/heroes/angel_primes_codex.md#classes) and identity `profile.class`; checked by `audit codex` | Names may still be renamed by the user |
| Open for the user | `fill` rule re-review; the 690 Angel "WARDROBE TEST" cards (both in BS1e) | Not blocking the review |
| BS1d and migration | Not started | User decisions after the review |

The reviewer's task is **read-only advice**: answer Q-988b0aa1a698-1 to -8
below each question in the brief, add any new questions as
`Q-<your-id>-<n>`, and say where you agree or disagree with the earlier
self-review only after writing your own findings. The user decides.

## Authority

- Allowed: read the repository; run the prototype into an ignored scratch
  folder under `tmp\`; write answers into the review brief and update the
  thread index; commit and push those answers after fetching and merging.
- Not allowed: edits to `data/`, schemas, generators, the design, the plans
  or the prototype code; workspace deploys, renders or set migrations;
  edits to Harbor's execution spine. Report proposed changes as findings.

## Evidence

- Rebuild on December 11 after the Angel classes
  (`_local\evidence\prototype-final`,
  local only): all seven steps exit 0 in about 6.1 minutes; 21 proofs;
  prompt parity 4,450 identical, 9 class-settled, 1 moved to test;
  186 production outputs removed, each with a reason; 4,087 source files;
  53,525 selections; 5,417 advisory warnings; 0 errors.
- Checks for `30fb340603`: `cmd /c bin\check.cmd` exit 0;
  `bin\validate.cmd --scope data --check` exit 0; isolated data validator
  61/61; codex drift tests 7/7.

## Processes

No background job, writer or waiter is running.

## Exceptions

- Two ask_user answers from the Angel class exchange could not be
  recovered byte-exact; the plan records Beacon's labelled summary.
- Older design sections (rounds 8 to 10, the December 10 self-review) are
  history. Subscription lists and set profiles there are superseded by
  trait-driven selection; dated notes mark the revisions.

## Resume

Build in a **new** scratch folder (`pipeline_model.py` refuses an existing
output), from the repository root:

```powershell
$env:ART_PROTOTYPE_SCRATCH = "$PWD\tmp\prototype-review-<your-id>"
python prototypes\art-workflow-sources\model.py
python prototypes\art-workflow-sources\items.py
python prototypes\art-workflow-sources\later_model.py
python prototypes\art-workflow-sources\pipeline_model.py
python prototypes\art-workflow-sources\pipeline_model.py --check
python prototypes\art-workflow-sources\naming_check.py
python prototypes\art-workflow-sources\drift_inventory.py
```

Results are under `out_pipeline\_analysis\` in that folder (`report.json`,
`prompt-parity.json`, `celestial-parity.json`, `naming\summary.json`,
`transforms.json`, `drift-inventory\`). No reset or intake is needed.
