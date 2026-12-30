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
  [art-data ownership](../../../../../data/art/README.md).
- No renders, Production changes, blanket migrations, schema changes or
  other workspace deployments are authorized by this handoff. Deployment
  requires its own preview and approval.
- Preserve the active plan's Queue focus. The current workflow owner is the
  [art base sets plan](../../../../plans/_archive/completed/2026-12-10-art-base-sets.md), with focus
  BS5a (Drakn Sisters first) and BS0; BS1e and BS1d follow the migrations.

## Next entry gate

1. December 15 reorder (user): BS5a migrations on the current base-set
   generator come before BS1e/BS1d; the v3e prototype folds in afterwards
   to trim the static catalogue. Drakn Sisters is migrated and deployed
   (awaiting user acceptance). Angel Primes deployed December 16 with
   clean checks. User approved Prime drift cleanup: 50 female overrides
   removed; male bases aligned; Angelo's four outfit exceptions now extend
   the base and his Enhance Pose override is removed. Regeneration then
   passed. Base promotion Groups A (12 recipes, 214 copies removed) and C
   (24 female heels/celestial recipes with own-piece fallback, 508 copies
   removed) are applied in the repository and checked; see BS5a. Group C
   part 2 added per-set bases (26 Angel/Sister recipes, 274 copies removed,
   prompts and workflows unchanged); themes stay hero files. Drift item 1
   (showcase scenes) moved 62 scenes into the bases and added 808 new
   prompts and repo workflows. Drift item 2 (element showcase families)
   added per-element files (`data/art/elements/`), six shared effects
   pieces and 10 base recipes; 156 prompts reworded, 25 new. Nothing
   is deployed since December 16. Hero standard jewellery is applied
   (signature set first in showcase and scene recipes; 10 new Sister
   sets; 235 prompts reworded). Drift item 3 (wardrobe try-on) added a
   210-recipe library catalogue to the female and male bases; 824 copies
   deleted, 3,287 new prompts and repo workflows. Drift item 4 (theme
   catalogue) now has 218 theme recipes in the female and male bases;
   themes are no longer hero-only files. 325 Angel copies were deleted,
   902 new prompts and 4,786 new repo workflows. Male armour now covers all
   26 themes, including five user-approved pairings with existing general
   or related armour; female armour now covers all 26 themes, with Celtic
   Scale Hauberk, Danish Frost Crystal Armor, Egyptian Golden Regalia, Greek
   Hoplite Bronze and Thanksgiving Stagwarden Leaf Armor pairings added. The
   male Greek recipe now points to the Greek-tagged Hoplite asset instead of
   the generic Bronze Scale Hauberk. After the user's shared
   base-file updates, all groups were regenerated (17,487 prompts and
   34,148 workflows updated, 13 new each, 0 missing); subsequent additions
   created 39 more prompt/workflow pairs and corrected 52 workflow paths.
   The female Celtic, Danish and Egyptian recipes each added 23 prompts and
   workflows; all three workflow sets were applied to the four repository
   groups only, not deployed. Greek added 23 prompts/workflows and updated
   13 male prompt/workflow pairs across five repository groups. No workspace
   deployment. The generic female Light Bronze Breastplate test was renamed
   and retained, updating 23 prompts and workflows in the four female
   repository groups. Thanksgiving added 23 prompts and workflows in the
   four female repository groups; no workspace deployment. `bin\check.cmd`
   passed. Group B item 5 is now resolved: the shared
   `barefoot-fine-anklets.json` component has the common "bare feet with fine
   anklets" wording; 16 Drakn Sisters references were redirected and the
   duplicate removed. The canonical component now has 96 source-file
   references. Scene regeneration updated 253 prompts and 506 repository
   Qwen/FireRed workflows, with 0 created or missing; no workspace deployment.
   Group B item 6 now has shared female Wardrobe celestial armour and
   showcases, including the Female/Angelica/Sandalyn Rising match; see BS5a.
   The Alpha armour tests are retired from the repository. Next: review the
   remaining Angelica overrides and deferred heels rename. Revised deploys
   still need approval; December 18 per-group dry runs (counts in BS5a)
   show that everything after December 16 is repository-only. The v3e
   audit will be rerun as v3f once drift settles. December 19: the
   wardrobe body-showcase pass is committed (`99a92be4c9`) and deployed;
   every active workspace dry run is aligned (counts in BS5a). Next for
   images: the Universe mirror, then the BS0b photo map, retarget and
   input layout; cleanup is AT18.
2. Beacon completed BS1e's second design review on December 15. It found no
   additional Phase 1 model change; the earlier S1-S7/O1-O4 proposals are
   reconciled against the selected rules. BS1e remains open for the user's
   review of the refreshed v3e audit and the 41 element-gated Sister pieces,
   plus completion of the BS1d entry checklist. Angel Primes now composes
   the human base too (see item 1); its 63 kept overrides await review.
   Preserve authored exceptions in later sets. No render is authorized by
   this review.
2. Done later on December 15 at the user's request: the `zz_Workflows`
   pilot was regenerated with `convert.py` and fully replaced (218 files,
   adding 9 new Female workflows) in Sovereign Females, Sovereign Test and
   the repository mirror. The prior Sovereign Females copies are in Git
   (`770990824c`, JSON-identical) and pull backup run
   `20261215-164018-535063`. The two prior Sovereign Test files that differed
   (`Female_Qwen_Edit_Full`, `Female_Qwen_Alpha_1_Prime`) are kept
   byte-for-byte under
   `workflows\_custom\_archive\zz-pilot-prior\Sovereign Test\zz_Workflows`.
   Deploy and pull dry runs report 218 aligned.
   The user is inspecting them in ComfyUI. This is separate from generator
   V2 support (BS8).
3. Keep the staged-scene exclusions and the unrendered state explicit. The
   user still needs to inspect and accept workspace behavior under BS0.

## Processes and evidence

- The targeted prompt, workflow, deploy and pull commands completed. The
  broad read-only `bin\status.cmd` scan was stopped after exceeding six
  minutes; use the completed per-set deploy dry runs and custom-pull dry run
  above as the current reconciliation evidence.
- The anklet consolidation prompt and workflow runs completed for Angel
  Primes, Drakn Sisters, Sovereign Females and Sovereign Test. The workflow
  applies updated 506 files with 0 created or missing; no workspace command
  ran.
- A second-review process scan still observed Sovereign Test ComfyUI (PIDs
  28072 and 28028) and command shells with deploy lines (PIDs 13472, 38168,
  33316 and 36776). They were left untouched. The filtered scan found no
  other Python generator/deploy/pull process; no new job was launched. Do
  not infer that any workflow was rendered.
- The workspace backup receipt for run `20261215-160958-962816` verified two
  backups.
- No reset, intake, migration, render or workspace deployment is needed to
  resume the next analysis step.
