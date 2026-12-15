# Beacon handoff: base-set deployment baseline

**Created:** December 15, 2026  
**Recipient:** the user's next Beacon session  
**State:** published repository handoff; no separate private payload  
**Branch:** `work/sandbox-rebase-acceptance`  
**Initial publication:** `770990824c` includes this handoff, captured Female
custom workflows and the deployment-baseline updates. Its generated source
baseline is `56527fc071` (Angel Primes and Drakn Sisters prompts/workflows).

## Work and verified baseline

- The user deployed the regenerated Female set to Sovereign Test and the
  Sovereign Females home, plus Angel Primes and Drakn Sisters to their home
  workspaces. Drakness receives shared Drakn Sisters workflows.
- Fresh deploy dry runs report Sovereign Test Sarazin 1,783 aligned and
  Female 2,091; Sovereign Females 2,091; Angel Primes 8,459; Drakn Sisters
  5,673; Drakness 1,849. No generated changes remain. Expected staged scenes
  remain excluded (Angel Primes 92, Drakn Sisters 20, Drakness 2). No render
  or visual acceptance is claimed.
- The last complete status scan before these deploys reported zero
  install-only generated workflows across known active workspaces. Fresh
  post-deploy dry runs are clean. Nizaras remains intentionally undeployed
  in Sovereign Test; avoid an unfiltered test-set deploy.
- The pull captured 45 changed Sovereign Females custom workflows into the
  repository mirror. It changed 44 tracked files; workspace-side changes
  were limited to Save-prefix normalization in two files. Both workspace
  backups were verified in run `20261215-160958-962816`. A fresh pull dry run
  reported 210 custom workflows aligned; the `zz_Workflows` pilot itself
  contains 209 files in both the workspace and repository.
- `cmd /c bin\check.cmd` passed after the user-authored JSON and generated
  workflow changes. Focused deploy and pull dry runs all returned no pending
  work.

## Authority and boundaries

- The user authors and maintains hand-curated identities, studies, policies
  and workflow choices. The assistant may run generation, tests and approved
  deployments so those authored edits flow through unchanged, per
  [art-data ownership](../../data/art/README.md).
- No renders, Production changes, blanket migrations, schema changes or
  other workspace deployments are authorized by this handoff. Deployment
  requires its own preview and approval.
- Preserve the active plan's Queue focus. The current workflow owner is the
  [art base sets plan](../../plans/2026-12-10-art-base-sets.md), with focus
  BS0, BS1e and BS1d.

## Next entry gate

1. Resume at BS1e's second design re-review, then BS1d, as the active plan
   requires before the BS5a family migrations. Angel Primes and Drakn Sisters
   still use per-hero sources and do not yet compose the human base. Their
   overlapping cards are source redundancies, not installed orphans. Compare
   each set one at a time; remove only sources proven redundant after prompt
   comparison and review, preserving authored exceptions. Drakn Sisters is
   the smaller likely first migration; Angel Primes also needs its shared
   defaults reviewed.
2. The user selected the same 209-file Female `zz_Workflows` pilot scope and
   asked to retain the 45 captured workspace edits. Prototype regeneration
   has **not** run. A later bounded preview should build converted copies in
   ignored `tmp\`, compare inputs/seeds/toggles with the captured copies, and
   show the exact result. No `zz_` deployment is approved yet. This is
   separate from generator V2 support (BS8).
3. Keep the staged-scene exclusions and the unrendered state explicit. The
   user still needs to inspect and accept workspace behavior under BS0.

## Processes and evidence

- The targeted prompt, workflow, deploy and pull commands completed. The
  broad read-only `bin\status.cmd` scan was stopped after exceeding six
  minutes; use the completed per-set deploy dry runs and custom-pull dry run
  above as the current reconciliation evidence.
- Sovereign Test ComfyUI was running (PIDs 28072 and 28028 observed at
  16:24). Three `cmd //c` shells with earlier deploy command lines were also
  present (PIDs 38168, 33316 and 36776); they were left untouched. No
  generator/deploy/pull Python process remained. Check the shells before
  using that terminal; do not infer that any workflow was rendered.
- The workspace backup receipt for run `20261215-160958-962816` verified two
  backups. No Python generator/deploy/pull job remained active at the process
  check; the old command shells are noted above.
- No reset, intake, migration, render or workspace deployment is needed to
  resume the next analysis step.
