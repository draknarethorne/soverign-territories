# Project Status

**Updated:** 2026-12-30 · This is the one working document: where the project is, what has
been decided, what is open, and what is next. Rules live in the canonical docs listed in
[README.md](README.md); this file only tracks state and decisions.

## Current checkpoint

**Dec 30 branch close (`work/sandbox-rebase-acceptance`, draft PR #3):**
the user accepted the workspaces and closed base-set Phase 1, so the
[art base sets plan](plans/_archive/completed/2026-12-10-art-base-sets.md#result)
and Harbor's
[candidate templates plan](plans/_archive/completed/2026-12-22-art-candidate-templates.md#result)
are archived and the retired
[execution plan](plans/_archive/superseded-prompts/2026-12-07-comfyui-execution.md)
moved EX1 to SC12. The workflow stream's active plan is now the
[Phase 1a and Phase 2 plan](plans/2026-12-22-art-base-sets-phase-1a.md),
Queue focus BS1e then BS1d; the remaining set migrations follow under BS6.
V3 prompt and pose work (PV1-PV6) is in the holding
[V2 prompts prototype](plans/2026-12-22-art-workflow-v2-prompts-prototype.md)
and Harbor's sidebar and command-line series (SC1-SC12; SC4 also owns
BS4a and AT24) in the holding
[ST ComfyUI tools plan](plans/2026-12-30-st-comfyui-tools.md); the user
chooses what starts. Delivered on the branch: the ST ComfyUI tabs (Batch,
Jobs, Live, Queue, Upgrade; [panels design](design/st-comfyui-panels.md)),
engines composed at queue time, FireRed kept to `0_Edit` and Final, and a
per-machine image size (Beacon runs 944x1104 from its git-ignored
`machine-tuning.local.json`). The ST Folder Queue node overlaps the ST tabs
and moved to AT28 in the [art open topics](plans/2026-12-10-art-open-topics.md). On
Dec 30 every workspace on Beacon's machine was rebuilt from Harbor's final
templates (`deploy --all --mode rebuild`). Still with the user: restarting
the ComfyUI installs, marking PR #3 ready and merging it.

**Dec 30 field-free prefix node (SC13):** the user decided that the
filename prefix node should need no field filled in: the default preset
instead of Custom, only the group kept (a generated workflow's set, else
the workspace name), stage, label and variant derived from a queue-time
path stamp, `{variant}` named in every preset, one conversion rule for ST
Upgrade and deploy, and a regeneration with blank fields checked by a
full-path parity report. Rules: [filename prefix design](design/st-filename-prefix.md);
work: SC13 in the [ST ComfyUI tools plan](plans/2026-12-30-st-comfyui-tools.md#sc13-field-free-prefix-node),
the most urgent next item; the user approved the plan on Dec 30.

**Dec 21 fresh Universe rebase:** the user approved the Dec 19 Sovereign
Females baseline `sovfem-1209-l3-20261219-01`, also the photo baseline for
Beacon. The [likeness delivery plan](plans/_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout)
is closed for fresh rebase and archived; remaining work is in the
[likeness open topics](plans/2026-12-11-likeness-open-topics.md). Daily
intake (IU19) belongs on a later branch;
performance and GUI follow-ups remain held.

**Dec 22 Universes are the library:** workspaces reference Universe
libraries directly; nothing is copied to the old Production root, now
renamed `B:\Sovereign Territories Archive` and unused (IU23 superseded).
Daily intake will clone the current Universe and run intake into the clone
from `B:\Sovereign Territories Intake`. Branch final acceptance is running
Beacon's updated handoff (workspace alignment) and the `tmp` cleanup; the
[priority-reset spine](plans/2026-11-05-priority-reset.md#dec-22-universes-are-the-library)
is retired after that.

**Dec 22 workflow state:** filename naming, the ST Folder Queue node (moved
to AT28 on Dec 30) and selected V2 stage templates are promoted
under BS8c; Sovereign Test's V2
workflow/template deployment is applied and verified. These features handle
identity-based paths and batching, not runtime prompt composition. The next
custom-node prompt prototype is the holding
[Workflow V2 prompts prototype plan](plans/2026-12-22-art-workflow-v2-prompts-prototype.md)
(AT20, BS8a, BS8b, BS8d);
the exact boundary between fully server-generated prompts and declared
ComfyUI-substituted tags remains to be designed.

**Dec 22 Phase 1 rescope:** the user narrowed the
[art base sets plan](plans/_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22)
to Phase 1, which closes with all kits and scaffolders retired, table-driven
scenes (BS1g), the Drakn Bound repository migration, the 15 missing default
photos and Female's photo, every active workspace on the Dec 22 layout,
Harbor's clean independent run and the user's ComfyUI acceptance. Queue
focus is BS2c, BS1g, BS3c, BS5a, BS8c, BS0b, BS0. The BS1e review (v3f
audit, 41-piece variety, `fill`), the rest of the generator model (BS1d),
analysis, bindings, refresh speed and the input layout moved to the holding
[Phase 1a and Phase 2 plan](plans/2026-12-22-art-base-sets-phase-1a.md),
which becomes active when Phase 1 closes. This supersedes the earlier Dec 22
order of BS1e, BS1d, then BS5a.
Dec 23: BS1g, BS2c and BS3c are done (kits and scaffolders retired); the
focus is BS5a, BS8c, BS0b, BS0 (see the
[Dec 23 recap](recap/2026-12-23-art-workflow-state.md)).

**Local scratch/evidence:** `tmp\` is disposable scratch. Thirteen prototype
runs and four workflow/audit evidence folders were moved to ignored
`_local\evidence\`; their before/after SHA-256 manifests matched. The
user-approved repository cleanup removed 61 folders and 233 loose files,
preserving the six live scratch folders recorded under AT18. Workspace backup
folders were not touched, so AT18 remains open for that gated work.
`_local\evidence\` is machine-local and is not shared by Git. Older references
to `tmp\` in historical records do not guarantee that the files remain
available. See the
[local-data rule](guidelines/QUALITY-GATES.md#test-scratch) and the
[workflow handoff](handoffs/2026-12-22-art-workflow-vnext/README.md).

**Dec 13 workflow prototype v3d audit (refreshed for v3e):** a read-only HTML audit
(`_analysis\audit\index.html` in the scratch chain) now explains every
output delta and gives a reason for each production source file. The
refreshed v3e page is awaiting the user's review; see the
[prototype README](../prototypes/art-workflow-sources/README.md#v3d-audit).

**Dec 12 workflow prototype v3c:** the fresh scratch chain passes with
zero unexplained parity changes; the read-only check reproduces 51,927
selections without errors. All 92 celebration, realm and haunt scene outputs
retain their IDs and card payloads, and the identity-only Angel fallback and
scene-pick overlap proofs hold. The wing default extends to `showcase` only;
`glamour` and `themes` remain outside Phase 1. This is prototype evidence,
not production implementation or migration; see the
[active plan](plans/_archive/completed/2026-12-10-art-base-sets.md) and
[design result](design/art-base-sets.md#v3c-prototype-result-december-12).

**Dec 11 workflow design refinement:** the
[base sets design](design/art-base-sets.md#governing-principle-add-once-generate-where-it-belongs)
now anchors workflow management to add-once discovery and trait-driven
selection, without per-character recipe subscription lists. Local recipes
stay local; incompatible components warn rather than vetoing an eligible
workflow. BS1e scratch analysis covers phases 0 to 7, with broad Halloween
coverage proved for all 44 current humanoids. Video-source scope and
later-phase prompt/component order remain gates; this is not production
implementation, render-ready workflow parity or migration approval. Two
independent reviews and the user's decisions are recorded in the
[active plan](plans/_archive/completed/2026-12-10-art-base-sets.md) and its linked design.
Beacon's second BS1e design review on Dec 15 found no additional Phase 1
model change and reconciled the old S1-S7/O1-O4 proposals. BS1e remains open
for the user's v3f audit and Sister-piece variety reviews and the BS1d entry
checklist; BS1d has not started. The user set the Dec 22 order to BS1e, BS1d,
then one-set-at-a-time BS5a migrations on the current generator; the later
Dec 22 Phase 1 rescope (above) moved BS1e and BS1d to Phase 1a. A later
prototype phase remains holding work in its own prototype plan.
Dec 15: Drakn Sisters migrated (set file, 2,303 redundant per-hero cards
removed, face line moved into the female base) and deployed with clean
post-checks. Angel Primes migrated in the repository (3,371 cards removed,
63 overrides kept for review). Dec 16: Angel Primes deployed and verified;
both workspaces await user acceptance. Prime drift review then removed 50
female source overrides, aligned male Prime bases, and reduced Angelo's
overrides to outfit-only; regeneration passed. Base promotion Groups A and C
(36 shared recipes, 722 per-hero copies removed, own-piece fallback for heels
and celestial armour) are applied in the repository, not deployed. Group C
part 2 added per-set bases (`<group>/{sex}`): 26 Angel and Sister recipes,
274 copies removed, no prompt or workflow change. Themes stay hero files
(rotation picks). Drift discussion item 1 (showcase photo and editorial):
62 base scenes, 319 copies removed, 229 Angel and Female picks now
`extends` overlays; existing prompts unchanged, 808 new scene prompts and
repo workflows await deploy. Item 2 (element showcase families): one file
per element in `data/art/elements/` fills `{{ELEMENT_*}}` tokens in six
shared effects pieces; 10 base recipes, 24 cards deleted, 141 overlays,
156 prompts reworded and 25 new, not deployed. Hero standard jewellery:
showcase and scene recipes use the hero's signature set first (new
Sister sets; 235 prompts reworded), not deployed. Item 3 (wardrobe
try-on): 210 female/male base recipes give every hero the whole library;
824 copies deleted, 3,287 new prompts and repo workflows, not deployed.
Item 4 (theme catalogue): 218 female/male base recipes replace hero-only
themes; 325 Angel copies deleted, 334 overlays, 902 new prompts and 4,786
new repo workflows. Male armour now covers all 26 themes, including five
approved pairings with existing general or related armour; female armour
now covers all 26 themes. Its five additions reuse the unisex Scale Hauberk,
Frost Crystal Armor, Golden Regalia Armor and Greek-tagged Hoplite Bronze
Armor, plus Autumn's Stagwarden Leaf Armor for Thanksgiving. The male Greek
recipe was corrected to use the Hoplite asset instead of the generic Bronze
Scale Hauberk it had referenced.
After the user's shared base-file updates, all
groups were regenerated (17,487 prompts and 34,148 workflows updated,
13 new each, 0 missing); subsequent additions created 39 more
prompt/workflow pairs and corrected 52 workflow paths. The female Celtic
addition generated 23 prompts and workflows; workflows are applied in the
repository groups only, not deployed to workspaces. The Danish addition
generated and applied 23 prompts and workflows to the repository groups;
the Egyptian addition did the same. Greek added 23 prompts/workflows and
updated 13 male prompt/workflow pairs to align the male recipe with the
Greek-tagged Hoplite asset. The generic Light Bronze Breastplate test was
renamed and retained, updating 23 prompts and workflows. Thanksgiving then
added 23 prompts/workflows. All are repository-only; no workspace deployment.
The user-approved anklet consolidation retained
`barefoot-fine-anklets.json`, redirected 16 Drakn Sisters references, and
removed the duplicate component; 96 source files now reference the canonical
component. Scene prompt regeneration updated 253 prompts, and repository
workflow regeneration updated 506 Qwen/FireRed workflows, with no creations
or missing workflows. No workspace deployment. `bin\check.cmd` passed.
Group B items 5 and 6 are resolved in source. Celestial armour and showcases
now inherit from the female Wardrobe base; the Alpha armour tests are
retired. Angelica's Prime swimsuit and studio bikini body overrides remain
for review.
See BS5a for the drift cleanup and generated-output evidence.
Dec 18 reset: read-only per-group deploy previews confirm that no art change
after Dec 16 is in any workspace (about 8,000 new and 38,000 updated
workflows pending across five workspaces; 890 retired workflows to back up
and remove). Each deploy still needs approval; deploy Sarazin explicitly. The
v3e audit is stale against the migrated library. It will be rerun as v3f
after drift settles.
Dec 19: the wardrobe body-showcase pass (`99a92be4c9`) is deployed with
inputs kept. Every active workspace dry run is aligned: Drakn Sisters,
Drakness, Angel Primes, Sovereign Females, and Sovereign Test for Sarazin.
The workspace photo retarget and the new `Sisters/Angels/Models` input
layout wait for the new baseline gallery, `sovfem-1209-l3-20261219-01`
(BS0b). Backup and scratch
cleanup is AT18.
Queue focus (Dec 20): BS1e (the v3f audit and review), then BS1d, then
Drakn Bound under BS5a. BS0 and BS0b follow the image work.

**Dec 10 workflow stream moved to base sets:** at the user's request the
[art base sets plan](plans/_archive/completed/2026-12-10-art-base-sets.md) is now the
workflow stream's active plan, Queue focus BS0 (workspace acceptance,
carried unchanged from WFP7) and BS1a (review the Sovereign Test
prototype). Sovereign Test is now defined by
`data/art/_sets/sovereign-test/sovereign-test.json`, and Sarazin carries one
replace and one extends test card. The user then closed the
[source-driven art pipeline plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md)
and it is archived (WFP0-WFP6 closed): WFI1 and WFC1 moved to BS0b and BS2d,
and WFC2 plus the remaining follow-ups (token resolution at Alpha, silk-crouch
duplicates, Drakness denoise, render review, generated workflows in git,
watcher, codex sync) to the holding
[art open topics](plans/2026-12-10-art-open-topics.md); WFC3 is superseded
by base-set catalogs. Losing git history for per-hero copies deleted during
migration is approved. The next Beacon session starts from the
[base sets handoff](handoffs/_archive/superseded/2026-12-10-base-sets/README.md).

**Dec 9 WFP6 closed:** all five active workspaces are aligned with 0
stale, 0 missing and 0 install-only workflows, and no generated repo
workflow lacks a source. The new `bin\prune-backups.cmd` (preview first)
removed 201 workspace backup runs older than 7 days, freeing 1.05 GiB.
Queue focus is now WFP7: the user inspects the organized workspaces. See
the WFP6 closeout in the
[pipeline plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md).

**Dec 9 refresh fix:** `bin\refresh.cmd` now deploys per hero to a home
that holds only some heroes of a group (Drakness), instead of failing with
"neither home for nor accepts". A full costume refresh then applied in place
with picks kept and all five active workspaces checked clean. Refresh then
skips the post-check of any scope its deploy left untouched, and workflow
commands cache the source scan per run: a no-change full refresh fell from
24.5 to 8.6 minutes (prompts about 3 minutes, deploy about 4.5).

**Dec 9 WFP4 closed:** source-derived placement is fixture-proven with
synthetic structural tests, none tied to card data or template wording. The
final fixtures cover a move then rename across two homes (picks kept,
backup, idle rerun), a shared-piece text change patched into an existing
graph, and refresh phase timings. gen_prompt's unused positional card form
was removed. Workflow tests 131/131, CLI surface tests 21/21 and
`bin\check.cmd` pass. Queue focus is now WFP6, the workspace migration
review, which needs approval; WFP7 acceptance follows. See the WFP4 task in
the [pipeline plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md).

**Dec 9 1_Alpha library outfit catalog:** Female, Drakness and Angelica
gained 437 outfit studies covering every unused female library piece, with
default footwear by family, plus boots, flats and sandals footwear studies.
That is 1,738 cards with pose variants and 3,496 workflows, now deployed and
aligned; nothing was rendered. See the
[catalog record](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#1_alpha-library-outfit-catalog-december-9).

**Dec 9 1_Alpha pose-group folders:** each 1_Alpha folder now holds one
pose group (a source and its `-a`/`-3qr`/`-3qg`/`-crouch` variants), with
the primary group allowed at the phase root. 302 Female, Drakness and
Angelica sources moved. Names are unchanged, and 814 installed copies moved
to the new folders; all workspaces are aligned. A validator guard enforces
the rule. See the
[regroup record](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#1_alpha-pose-group-folders-december-9).

**Dec 9 template-driven denoise:** a template's `Denoise ~lo-hi.` line sets
the stage default and a card's optional `denoise` overrides it. A missing
line means 0.9, and the workflow uses the high end of the range. `make` and
deploy now carry it into existing graphs and workspace copies. `golden` and
`denoise_hint` are retired, about 7,400 stale card values were removed, and
Prime cards say `~1.0`. The change was applied and deployed. A slot-order
defect that damaged 17 Sovereign Females copies was fixed, and the copies
were repaired; a rerun reports everything aligned. A second regression,
the brand Harmonize edit dropping to 0.9, was fixed with `Denoise ~1.0.`
in the brand templates. Nothing was rendered or
committed. See the
[denoise record](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#template-driven-denoise-december-9).

**Dec 9 WFP4 outfit proof:** Drakness and Angelica each gained 29 Alpha
outfit sources with scaffolded poses (242 files across the two heroes), in
new family folders such as `bikini`, `lingerie` and `one-piece`. They
generated 105 prompts and 105 Qwen graphs per hero. Prefixes and placements
follow the folder, and no mapping or config changed. A new fixture covers an
unconfigured hero, a new family and a move. Checks passed. A finding was
recorded: pose-only pieces that embed `{{FOOTWEAR}}`/`{{SHEEN}}` fail on Alpha
templates (template/tag debt). The proof is now deployed (105 new per hero;
the rerun reported no changes). Nothing was rendered. FireRed was simplified
per aspect: Alpha, scenes, `envFirst` and Final are kept, `fxScenes` is
dropped, and card/brand (190 graphs plus 16 installed, backed up) and
`ST0_FireRed_Text` are retired. See the
[outfit proof](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#wfp4-outfit-proof-without-mapping-december-9)
and the [FireRed simplification](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#firered-simplification-december-9).

**Dec 9 WFP3 contract closeout:** the validator and generators now use
source stems for pose provenance and animation art links. Qwen text-to-image
intent is declared by the source instead of `textGroups`; existing graph
inputs and stage template choices are preserved. The workflow suite passed,
and read-only previews found no changes to the tested prompts and graphs.
No deployment, render or publication was performed. Queue focus is WFP4
(add/move/rename and scaffolder fixtures); WFP6 migration review and WFP7
installed/human acceptance remain open. See the [WFP3 closeout](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#wfp3-source-contract-closeout-december-9).

**Dec 9 WFP5 Slice 6 implementation:** the old refresh/video-prompt/workspace
forwarders are consolidated into one coordinated `refresh`, one combined
`prompts` command, and a `status` overview/check surface. Status reports
generated-role duplicates separately from custom `zz_` same-basename files;
the coordinator previews every phase read-only, times phases, stops after
failure, deploys with existing workspace backups, then checks the result.
The workflow/CLI/generator focused suites passed (125/18/189 tests). The
supported workflow selector passed all ten modules (396 tests). The actual
refresh launcher also completed a dry-run against two isolated fake homes
with no files or Git-status changes. No prompt or workflow generation, real
workspace deployment, render or human acceptance was performed. WFP5
implementation is closed at fixture/CLI validation; WFP7
installed and human acceptance remains open. See the [Slice 6
closeout](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#slice-6-implementation-closeout-december-9).

**Dec 8 WFP2 closure and custom workflows (Slice 5):** the source/reference,
path, collision, consumer and workspace inventory is complete. Custom pull
now mirrors every workspace `zz_` path into its own `_custom/<Workspace>/`
store without renaming or hero mappings. All 242 current copies were
verified; 32 unmatched old versions were preserved byte-identically before
retiring the 102 old custom masters. Save-folder changes have verified
workspace-local backups, and a real pull rerun was a no-op.
The user's shortened pose wording was regenerated across all prompts;
68 repository workflows and 68 installed copies were updated, with inputs,
seeds and all other graph settings verified unchanged. All five installed
active workspaces have zero stale/missing/install-only generated workflows;
lint is clear and all migrated customs still match their receipts.
Workflow tests and routine checks passed.
Queue focus is WFP5's remaining status/prompts/single-refresh slice; contract
closeout and human acceptance remain, not watchers or art-template tuning.
Its first increment is done: the refresh/animate launchers' `--dry-run` no
longer writes prompts (verified no-op previews; 188 generator tests).
See the [verified closeout](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#slice-5-verified-closeout).

The dated entries below preserve their original snapshots; the latest
closeout above supersedes their WFP2-open and earlier command/store wording.

**Dec 8 Bare A-pose and workflow republish:** the explicit Bare Figure A-pose
selection and footwear fix are in the regenerated repository workflows. All
8,916 art prompts were regenerated; Qwen/FireRed generation created 260 and
updated 253 workflows (11,343 unchanged), while the 956 animation prompts and
MiniMax workflows remained unchanged. The five
installed active workspaces report zero stale, missing or install-only
generated workflows after deployment. Workspace-local backups were verified;
manual `zz_Shots`, staged workflows and local input choices were preserved.
Sovereign Dawn Series is configured active but was absent from disk and was
not deployed.
The cleanup preview's video-prompt false positives are fixed and covered by
a regression test. The focused workflow validator and repository checks
passed. No images were rendered; reload ComfyUI to use the updated workflows.
WFP2 remains open for its broader read-only inventory. See the
[workflow plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#december-8-source-name-reset).

**Dec 8 workflow input defaults (Slice 4d):** first-shot workflows keep the
original photo; downstream image workflows use one source-derived Alpha 2 Bare
or Alpha 1 Prime placeholder, with the brand collage preserved. Per-stage
image maps and `inputRoles` are removed. The focused workflow and CLI tests
passed (128 tests); the broader workflow selector remains blocked by
in-progress Female footwear source edits that were preserved. No prompt or
workflow regeneration, workspace deployment, images or renders were made.
The `inputs` lifecycle remains within the existing G4 disposition; this slice
did not expand that side system. See the [Slice 4d closeout](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#slice-4d-closeout).

**Dec 7 workflow acceptance and workspace reconciliation:** WFP1 remains closed
by the user's design approval, and WFP0 source-move/placement/prefix behavior
has now been manually reviewed and accepted. All five active workspaces have
their current generated workflows aligned, and old-named generated copies were
moved to backups after previews. The review found and resolved one duplicate
Drakness workflow path; its differing copy is preserved in a verified
workspace-local backup. WFP2 remains open because status can hide duplicate same-named paths, in
addition to its documented residual read-only inventory. A no-write loader
pass resolved all 2,631 reusable art pieces, 8,916 art-card token sets and
956 animation dependency graphs with no resolution failures. The data
validator still reports eight exact-folder mismatches for the user-moved
Drakness sources; the selected required-prefix/extra-subdirectory rule is
recorded for WFP3/WFP4, not implemented.
A launcher and consumer simplification review (WFP2.L1) is now decided: one
no-argument incremental `refresh`, deploy-owned reconciliation, and
retirement of finals, the reference render pilot, inputs/denoise/sync-inputs,
completed migrations and forwarder launchers. Nothing has been removed yet;
removals (WFP2.L2) need implementation approval. ComfyUI execution
automation is deferred to a future separate plan that starts clean.
No renders or WFP3 implementation were authorized. The user's clean-slate
naming/storage direction remains unchanged. Evidence and remaining gates live
in the [workflow plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#december-6-wfp1-closeout-and-wfp2-inventory).

**Dec 4 likeness direction:** The
[likeness future state](design/likeness-processing-future-state.md) is the
target, reached by incrementally simplifying the existing path; the
[current state](design/likeness-processing.md) records today's flow and the
fresh 248-photo timing baseline. The Dec 2
[delivery plan](plans/_archive/completed/2026-12-02-likeness-delivery.md) was rewritten Dec 8
as likeness milestones L1-L5 (trusted rebase correct, clean-out, cast, daily
intake, rebuild root), each closed by a fresh Universe run and a step-back.
Trusted-folder protection is saved in the catalogue (C6b) and was accepted
with the Dec 21 fresh rebase. L1-L3 are closed; the L2 acceptance evidence is recorded in the
[likeness delivery plan](plans/_archive/completed/2026-12-02-likeness-delivery.md#step-back-log).
The target is a clean-start rebuild: Production and retired runs are not
compatibility constraints, and no Production changes are authorized. Dec 10
clarified that the current fresh Universe build (no clone, trusted named
folders) is intended to become the first official Production library from
the new process after acceptance; the legacy/current Production library is
not its source and is intended to be abandoned/discarded, without authorizing
physical changes now. Future library rebases must use an isolated candidate
and leave the source unchanged during processing; after acceptance, replace,
retain independently or discard as a test. This clone-based workflow is not
implemented, and the new library's exact root/official transition remains
open. Fresh-build `x_` handling for creating cast identities must be
specified separately from cloned-rebase handling of existing Sisters/Angels;
older cast/rebuild drafts are not current instructions. **L3 status (Dec 18):**
Universe import carries top-level `x_`/`z_` files, and trusted rebase preview
binds new markers to kit-validated cast folders. Publication stages the
markers and person files transactionally and records cast assignment
metadata. A fixture CLI run verified preview, apply, check and recovery,
including refusal to apply after a marker or kit changed. Automatic cast-name
correction, the cast receiving lock, cast-only admission rules and direct slot
selection are retired; identity transfer and marker publication are
implemented and fixture-tested. The fresh, combined reset-only Universe
`mw-cast-l3-20261217-01` was applied from its approved preview and passed its
installed check. The [run report](analysis/likeness-runs/2026-12-18-mw-cast-l3-applied.md)
records timing, sampled browser evidence and remaining discrepancies: three
held Katia Duvanti photos remain on disk under `Various`/Gallery but are
absent from the Review snapshot. This is missing report evidence, not evidence
of file loss. No Production was changed. L3 step-back and human identity/crop
acceptance remain open.

C7 now targets an upfront reference build,
one placement pass, a single affected-identity score refresh and a nonmoving
final audit; candidate-level issues warn when safe outcomes can publish.
Rejection, cast, core, photo-protection and transaction-integrity safeguards
remain. Human identity and crop acceptance remain separate gates.

**Dec4 workflow source refresh and video cleanup:** the WFP0 source/policy
changes and regenerated prompt/workflow outputs are committed and pushed.
Updated workflows were patch-deployed to the four active workspaces with
verified backups. After explicit approval, 985 superseded MiniMax video
workflows were moved to workspace-local backups; each receipt was verified,
and filtered video status reports zero stale or missing workflows in every
workspace. The Sovereign Females custom video example was preserved, along
with top-level, `zz_` and Angelica `Alpha_2_Bare` work. No renders or human
visual acceptance were performed. Detailed run receipts and remaining
install-only items are in the
[source-driven art pipeline plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md).

### Dated checkpoints (historical)

The dated instructions and run details below describe their original
checkpoints; they do not override the current direction or authorize a run.

**Dec3 workflow refresh:** the user's Edit, Alpha template and identity edits
were regenerated and patch-deployed in two passes: 1,462 workspace updates,
then 1,312 after further hair-colour changes. Workspace-local backup receipts
were verified. Drakn Sisters, Drakness, Angel Primes and Sovereign Females
reported zero stale or missing generated workflows; inputs and output prefixes
were checked on representative updates. This is not a placement audit or
render acceptance. The source-driven placement
[design](design/art-workflow-generation.md) remains proposed for review.

**Dec3 workflow plan consolidation:** the manual migration plan was closed and
archived; the workflow-placement sheet, CLI simplification, finals/MVP and
reference-rendering plans were archived as superseded. Every open task has a
recorded disposition in the
[source-driven art pipeline plan](plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md#transfer-ledger-2026-12-03),
now the single active workflow plan (Queue focus WFP0, WFP1). Library tasks
from reference rendering were handed to the other machine through a
[collaboration note](collab/_archive/completed/2026-12-03-workflow-plan-consolidation/README.md).
The spine keeps the library stream. Plan-stream rules are in the
[planning agreement](plans/README.md#stream-rules-dec-3-consolidation).

**Dec2 prompt audit:** negation phrase matches are advisory only, not a prompt
generation gate. Cleanup, preservation and other negative instructions are
reviewed in the context of the requested image edit and engine. The report
patterns remain available for contextual review.

**Dec2 workflow baseline:** 8,916 prompts were regenerated from art JSON.
Qwen, MiniMax and FireRed workflows were rebuilt, including 175 new FireRed
Alpha graphs, then patch-deployed with verified local backups to Drakn Sisters,
Drakness, Angel Primes and Sovereign Females. All four homes now report zero
stale or missing generated workflows. Curated, shot, install-only and legacy
items were preserved. No renders were run; manual ComfyUI review remains open.
Detailed counts and backup receipts are in the
[daily recap](recap/2026-12-02-2148-recap.md).

**Dec2 data-scope note:** validation still reports 20 bust/hips documentation
differences for the ten Drakn Sisters between the identity JSON and the
[physique page](codex/heroes/drakn_sisters_physique.md). The JSON remains the
source of truth; this unrelated documentation drift was not changed during
workflow deployment.

**Nov25 custom policies:** explicitly selected, reusable append/replace
policies now have populated Edit and Prime examples and a separate video
example; other phases use supported explicit template anchors. Generator and
workflow fixtures and isolated quick validator mutations passed; the three
repository graph previews match. Metadata is not an emitted prompt token,
template preservation can conflict, and MiniMax has no negative widget.
Images, workspace deployment and human visual acceptance remain separate
gates. See the [custom policy contract](../data/art/README.md#custom-policies-across-phases)
and [workflow plan](plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md#nov-25-custom-art-policy-review-proposal).

**Nov25 motion studies:** all 463 motion assemblies and prompts now use
`2_Studies/motions`, as do their 463 generated Qwen and six existing FireRed
graph prefixes. Prompt bytes and template semantics are preserved. The 489
installed motion graphs in Sovereign Females, Angel Primes, Drakn Sisters and
Drakness were patched with verified workspace-local backups and moved into
Studies. Their selected inputs were preserved and repeat previews align. The
40 old Male copies in Angel Primes were subsequently retired with a verified
workspace-local backup; Sovereign Males remains planned and uninstalled. Old
output images and manual work remain untouched. WFM1 owns visual acceptance; the
[workflow runbook](../workflows/README.md#updating-existing-motion-installations)
describes the procedure for future installations.

**Nov25 phase organization:** first-shot and celestial families, Layers and
Head names are aligned across their existing sources, generated files and
active installed homes with verified local backups. Planned Male, Drakn Bound
and Elder Dragons homes remain uninstalled; 20 Bound/Dragon Head assemblies
had no repository graphs to migrate. Old images and manual work remain
untouched. Female input availability and human render acceptance remain open.
Inventory and evidence are in the [workflow plan](plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md#nov-25-phase-organization-reset).

**Nov25 generic namespace simplification:** 107 Female and 20 Male assemblies,
their identities, active prompts and generated workflows use the dedicated
groups without an `alpha` division. Sovereign Females has 132 relocated
graphs with verified workspace-local backups. Sovereign Males remains planned;
its 40-file clone was removed from Sovereign Females after comparison and a
verified workspace-local backup. Reference prompts were moved byte-identically
to the Female group and their consumers rebound; existing output images remain.
The independent generic scaffold has preview/check/apply modes; Angel `--alpha`
support was removed. The Female setup preview shows 132 aligned, none missing;
it also proposes copying 34 historical candidates, so review before applying.
The configured Female photo and Prime input are absent from its actual
running input root. Evidence and remaining gates are in the
[workflow plan](plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md#nov-25-generic-namespace-simplification).

**Nov23 machine split:** Harbor leads likeness, Gallery, studio, named-intake
and image processing on the new machine; Beacon provides old-machine help
only on Harbor's direct request. The
[library planning handoff](handoffs/_archive/superseded/2026-11-23-library-studio-planning/README.md)
preserves open decisions and existing owners. Beacon's WF1 companion began
as a source-first reset of `0_Edit` and `1_Alpha` planning; the user subsequently
authorized the additive implementation described below.
A local preliminary comparison covers selected `0_Edit` and `1_Prime`
drafts; WFC1 Cleanup, five Background, three Enhance and Full adaptations
are fixture-tested. The user removed the Deluxe manual-only gate; source
exclusions and visual acceptance remain open. The user
requests additive updates without removing existing generation and selects
Sovereign Females and Angel Primes as initial publication targets.
The original 18 generic Female Edit assemblies now select the shared ordered
shell, including Deluxe and pose auditions; the
[prompt structure](art/prompt-structure.md) records the approach and the
bounded later-stage inventory. Older generated prompts remain unchanged.
The user selected an A-pose for the conflicting Outfit source and
`1_Alpha/4_Outfits` for outfit auditions. Generic Female Prime now uses
the source-ordered Alpha template in its assembly and a separately generated
audition, retaining the old Prime prompt. Source-outfit and source-color
adaptations, relocated existing assemblies and photo-input/path routing are
fixture-tested; Prime reference consumers now use their preserved prompts in
the dedicated Female group.
Seven outfit auditions now retain additional source-inspired pose cues in
reusable view pieces; their installed prompt patches and backups were
verified. The remaining source comparison and visual review are open.
The target now includes shared vocabulary and `0_Edit` across the workspace
suite, with generic Female in Sovereign Females and eventual republishing of
impacted workspaces. Generic Female home routing and reference-job protection
are fixture-tested. Opt-in workspace-local deploy backups and read-only
receipt verification are fixture-tested; the additive installations below
initially required no replacements or backups; later prompt patches have
verified workspace-local backups. The initial 18 generic Edit, 13 Outfit and one Prime audition prompt and workflow
have been generated and installed additively in Sovereign Females. Installed
bytes, prompts, input names and new output
prefixes were checked; the configured input photo is not present in the
workspace. The older suite's `reference/manual` output images remain untouched;
reference prompt bindings now use the dedicated Female group. An Angelica Enhance pilot using
her identity-specific appearance and frame is installed and checked in Angel
Primes; a Background Basic pilot uses identity appearance and frame while
preserving any incoming clothing and clearing accessories. Grounded pose
auditions are installed for all 11 female Angels, preserving source physique
and any incoming clothing without selecting a new outfit. Background Basic auditions are also installed for all 11
female Angels: the ten with adaptive identity notes use their individual
frames while preserving source appearance, and Angelica selects her identity
appearance. Enhance Basic likewise covers all 11 using the same
identity-specific versus source-adaptive distinction. Standard Background,
Background Bust and relaxed three-quarter pose are also installed for all
11; the Bust adaptation selects a neutral reusable detail, not an
identity-specific one. Cleanup, Cleanup Basic and Cleanup Enhance also
cover all 11, each using its identity frame and the family's selected
source-relative changes. Background Enhance and Background Plus now also
cover all 11 using their identity frames; Enhance continues existing clothing
when present, while Plus selects a replacement. Four Deluxe variants and Full
extension also cover all 11 using their identity frames; Deluxe does not
select an outfit. Enhance Plus and Pose now cover all 11 as well, preserving
source appearance for the ten adaptive identities and selecting Angelica's
appearance. The original 18-variant Edit suite is installed for
each female Angel (198 workflows); all prompt pairs, configured photo
selections and output prefixes were checked. All await visual review. Four new Deluxe workflows were installed before the user removed
the former P18 manual-only gate; visual acceptance remains open. Full cross-character Edit coverage,
remaining output-prefix migration, other Alpha families, character rollout
and visual review remain open.
Four additional generic Deluxe auditions now pair neutral source-inspired
poses with a high-angle environmental camera. They were installed additively
and their graph bytes, prompt pairs, input names and output prefixes checked;
they do not replace the earlier four and have not been rendered or accepted.
Those four variants now also exist for all 32 named Angels and Sisters
(128 repository graphs). The 44 female-Angel graphs are installed and
verified; 44 male-Angel and 40 Sister graphs remain repository-only. The
male relaxed-edge and seated-edge auditions select heels for review.
Two additional generic Layers auditions preserve the incoming person and
pose while changing the selected outfit. Their installed graphs use a
provisional configured Prime input and `0.7` denoise; bytes, prompt pairs
and output prefixes were verified. Input availability, rendering and
visual acceptance remain separate gates.
One separate covered Alpha figure audition is also installed and verified;
it uses the configured Prime input and does not replace the legacy Bare chain.
Two separate footwear auditions likewise use the configured Prime input and
preserve the existing outfit and setting; their installed graphs, `0.7`
denoise and output prefixes were verified. The Prime input is absent and the
legacy Bare-input footwear workflows remain intact.
All ten Sisters have the original 18 Edit adaptations as generated prompts
and repository workflows only (180 total); no Sister workspace was changed.
Selected variants provisionally use each identity palette and frame, while
source-preserving variants retain their source policies. Prompt pairs, input
names and output prefixes were checked; source-policy interpretation and
visual acceptance remain open.
Each male Angel has the original 18 Edit auditions in the repository only: 17 generic
suite counterparts and a separately named Background Frame alternative to
the female Bust variant. Selected identity-frame variants use the male frame;
the ten adaptive identities preserve source appearance where appropriate,
while Angelo's fixed Prime appearance is provisional for Edit. The Plus
variants select a source-color two-piece swimsuit; two Deluxe variants select
heels. Configured male Angel photos were absent from the resolved input root.
No male workspace was changed or render performed; wardrobe choices,
source fidelity and visual acceptance remain open.
Each of the 22 Angels and ten Sisters also has a separately named ordered
Prime audition using their identity frame. The 11 female Angel workflows
are installed in Angel Primes; male and Sister Prime graphs remain in the
repository only. Adaptive Angels preserve source colors, while the Sisters'
palette selection remains provisional. These auditions do not replace legacy
Prime workflows or complete all Alpha variants; all await visual review.
Covered-metallic Celestial and neutral silk-crouch outfit auditions are also
installed in Sovereign Females as source-inspired alternatives, not source
equivalents; their configured input is absent.
The 18 existing later-phase generic graphs use protected `reference/manual`
prefixes. Eighteen separately named alternatives are now installed in the
Sovereign Females namespace: nine Studies auditions opt into their card
denoise ranges and nine other phase auditions preserve existing prompts and
settings. Configured inputs are absent; denoise discrepancies, phase
normalization and visual acceptance remain open. The
[workflow plan](plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md#nov-24-source-comparison-and-integrated-workflow-work)
records the counts and the transition gate.
Seven additional card-range Wardrobe, Scene and Bench denoise comparisons and
two visibility-compatible back/profile Studies auditions are installed
additively. Existing workflows remain intact; all await inputs and visual
review. Reusable high-angle framing and independent figure, lighting and gaze
pieces were added without changing character identities or existing selections.
The two source-photo Wardrobe replacements now select pose, background and
lighting independently; their installed prompt patches and backup were
verified. They still select an A-pose and await visual review.
Further additive alternatives cover five directional Studies views, two hair
styles, two source-photo Wardrobe looks, two source-photo Scenes and three
Prime-input Bench motions. Their installed graphs and prompt bindings were
checked; configured input availability and visual acceptance remain open.
Independent hand-gesture pieces are available in the repository, and an
opt-in Alpha Silk gesture audition is installed for review. It does not
replace the smiling versions and still needs an input and visual review.
Four independent neck/shoulder details are available as opt-in Edit and Alpha
components; they do not change existing character selections.
A separate Alpha Gown replacement audition retains source colors and fabric
when present while requesting a new garment design; it remains unrendered.
Six generic Edit variants and their corresponding named-character graphs now
include a source-inspired environmental camera cue. The generic and 66
female-Angel graph patches and backups were verified; male Angel and Sister
graphs remain repository-only. Three generic Edit families and corresponding
named auditions also select a source-inspired wide-open eye detail; generic
and female-Angel patches were verified. The four additional generic Deluxe
auditions now include the source's high-angle film-still framing, with
verified prompt-only patches and backups. Fourteen generic Prime and outfit
auditions also include film-still framing, with verified prompt-only patches
and backups. The 32 named ordered Prime auditions now use the same framing
and level, wide-open eye detail without changing their color policies; the
11 female-Angel workspace patches and backups were verified, while male and
Sister graphs remain repository-only. Visual acceptance remains open.
The four newer Deluxe variants now also select a source-inspired flat frontal
key for generic Female and all 32 named characters. Their 132 repository
graphs and 48 installed generic/female-Angel patches and backups were
verified; male and Sister graphs remain repository-only and visual
acceptance remains open.
The four original Deluxe variants now select the same key: another 132
repository graphs and 48 installed patches and backups were verified.
Twelve generic Alpha outfit auditions now select source-inspired slender
heels; their installed patches and backup were verified, not visually accepted.
See the
[workflow plan](plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md#nov-24-source-comparison-and-integrated-workflow-work)
and [execution spine](plans/2026-11-05-priority-reset.md#execution-spine).

**Nov22–23 new-PC Sandbox work:** the other-machine plan and recap report
that `feedback-rebase-20261122-02` applied the a-i feedback and passed its
check; human review remains open. After review, the user disabled cast
top-9 seeding by default. Separate identity-universe experiments and the
named-core intake gap are recorded in the
[universe plan](plans/_archive/superseded-library/2026-11-22-identity-universe-sandbox.md); the
[execution spine](plans/2026-11-05-priority-reset.md) owns current work.
These new-PC artifacts have not been independently re-read on the old PC.

**Nov22 old-PC Sandbox storage:** the user-approved failed publication stage
for `simple-rebase-oldpc-20261120-01` was retired after image-survivor,
metadata and dependency checks, reclaiming 15,493,390,371 logical bytes before
retained evidence costs. The installed successful stage, reused preparation,
run15, Source, active galleries and backups remain. A separately approved
historical run07 failed stage was also retired after preserving its metadata,
catalogue and image survivors, reclaiming another 14,146,804,034 logical
bytes before evidence costs; run09 remains. See the
[storage record](plans/_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#nov-22-old-pc-failed-stage-retirement);
this is not the newer Sandbox checkpoint below.

**Nov22 fresh post-intake rebase (Sandbox):** `fresh-post-intake-20261122-04`
started from a verified post-intake state, released 250 red/orange/unscored
photos before core formation, applied in 1h20m37s and passed its check.
Outcomes were 100 named Gallery, 62 named Review, 18 new-identity clusters
and 70 Various Review quality holds. Eighty-nine emptied Potentials folders
were retired recoverably and the refreshed viewers passed their check; the
final Review conserves 3,305 photos. At this checkpoint, the later a-i
feedback had not yet been implemented. Four subsequent corrected-rebase
previews stopped before publication; the latest identified 14 quality holds
and 11 retired-lower-core holds, so no corrected rebase was applied in that
sequence. The later feedback rebase is recorded above.
Human identity/crop acceptance and hold resolution remain open. No
Production or shared workflows changed. The
[execution spine](plans/2026-11-05-priority-reset.md) owns the next steps;
the [focused plan](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-21-red-member-release-planning)
retains detailed run evidence and unresolved gates.

**Nov21 orange/red Sandbox release:** the user selects release of orange and
red core-similarity members across identity groupings, beginning with
Sisters and Angels. The scoped run may override member protections and
workflow selection, with a higher-scoring replacement and traceable
destinations. [The focused plan](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-21-red-member-release-planning)
owns selection, unresolved transactions and audit. Sandbox-only experiment
`red-release-sandbox-20261121-01` moved seven red photos and passed its
publication check and recovery preview. The later
`orange-red-release-20261121-01` moved all 109 orange candidates from the
checked post-red Review; publication check and recovery preview passed.
The first refresh passed its reports-only check and browser inspection;
its census identified four further orange/red candidates and 88 unscored
named-person photos. `orange-red-continuation-20261121-01` moved those four
orange photos (two named Galleries, two Various Review); publication check
and recovery preview passed. The final refresh and reports-only check passed;
its checked Review has no red/orange candidates among scored named-person
photos and 88 unscored at that checkpoint. The user subsequently directed
release of unscored photos. Two checked Sandbox releases moved 88 and 28
unscored members; the latter are all unassigned holds because six identities
had no eligible rival core. The final checked Review has zero orange/red or
unavailable scores among named-person photos. Independent rival scores are
recorded in the release reports; they are not own-identity scores, and three
quality-failed photos remain low-confidence holds. See the
[focused plan](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-21-red-member-release-planning)
for non-voting and duplicate safeguards. Browser checks opened both viewers
and a retained detail; human identity/crop acceptance remains open. Three workflow-selected
releases (one red and two orange) remain unreplaced; the red photo was moved
again in the unscored continuation. Workflow replacement and
consumer coverage remain open. No
separate Artist root is present in this Sandbox. Shared workflows and
Production were not changed. The two original
saved runs have identical source-keyed placements; per-photo score impact
and human identity/crop acceptance remain open.

**Nov21 new-PC SIMPLE:** the cleaned raw inputs matched all 3,490 run15 paths
and hashes. Fresh LEAN preview completed in 1h47m47s; after an apply-only
direct-script import fix and a new preview using sealed preparation, Sandbox
apply/check/repeat passed. The [execution spine](plans/2026-11-05-priority-reset.md)
records timing, the preserved failed apply, tuning samples, browser evidence and
remaining human gates. Production, frozen Source and copied run15 were preserved.

**Nov21 old-PC SIMPLE rehearsal:** the [installed result and recovery](recap/2026-11-11-1141-recap.md#nov21-old-pc-simple-rehearsal)
passed apply/check/repeat with 3,490 sources accounted for, 184 recoverable
duplicate archives, one confirmed no-face junk disposition and no existing
cast Gallery departures. Representative installed viewers and report links
were browser-checked. Human identity/crop acceptance and performance
comparison remain open. No old-PC writer remained at that closeout. Run15,
the failed stage, frozen Source and Production were preserved. The following
dated statements are historical.

Post-run13: the [next-preview contract](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-19-post-run13-tuning)
stages stricter starting cores and resolves duplicate IDs before matching.
Keep cast Review at 0.35 and outbound cast placement locked. Replay from the
frozen Production-derived Source, not run13's inputs or results. Baseline
`simple-clean-20261119-14` is restored and verified; old Working and run13
are preserved. The historical LEAN `simple-rebase-20261119-14` preview
exited 0 with 1,979 archive proposals, 1,185 path changes and no
apply-blocking collision. It was never applied.

The separately authorized [raw-baseline cleanup](art/likeness.md#clean-exact-various-copies-and-replace-approved-originals-before-a-rebase)
verified Sandbox Working and Production: 1,799 exact Various copies removed
and 180 approved edits installed per root with displaced originals retained.
The frozen Source was not changed. The run14 preview is now historical.
Both Various Galleries contained 1,069 photos immediately after cleanup
with zero candidates under the shared exact-only preflight.

**Nov20 other-machine installed SIMPLE result.** LEAN `simple-rebase-20261119-15` passed
apply/check/repeat on cleaned Sandbox Working, with all 180 edited inputs
verified and no reset or Production rebase. The
[installed evidence](recap/2026-11-18-simple-foundation.md#nov-20-installed-cleaned-baseline-run15)
records 1,108 path changes, 2,177 same-path operations, 97 cast Gallery and
285 cast Review admissions, no cast Gallery departures, and no unresolved
ID collisions. All 3,490 sources have distinct destinations. Gallery,
Overview, Review and the applied recap/audit were verified in the browser.
No writer remains. Human placement and crop review is next under RA2d;
no rerun is needed to start it.

The [Review feedback follow-up](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-20-review-and-various-dispositions)
implements ordinary grouping for untouched Review, recoverable distinct-ID
duplicates and confirmed no-face junk. Isolated transaction checks pass;
run15 remains unchanged. Lower-core
retirement and provisional cast-Review priority are separately visible
policy questions, not resolved by moving Review back into the candidate pool.
The [new-PC handoff](recap/2026-11-11-1141-recap.md#new-pc-simple-rehearsal)
recommends a fresh LEAN preview on verified raw inputs on the new PC, while
preserving run15 on the other machine. The Nov21 checkpoint above records the
subsequent new-PC execution.

**Nov19 installed SIMPLE result.** LEAN run13 applied successfully on existing
Sandbox Working without reset or repeated preparation. The
[installed closeout](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov19-installed-run13-closeout)
records apply/check/repeat exit0 and actual Gallery/Overview/Review, retained
detail/history and applied recap/audit browser evidence. No run13 writer remains.
There are 733 publication rows (686 changed paths, 47 same-path updates),
including 123 cast Gallery and 271 cast Review admissions, with no existing
cast Gallery departures. Drakness receives 13 Gallery/10 Review; Nyxene one
Review. The 5,454 source rows conserve 5,450 current destinations, three exact
coalescences and one superseded native version.

The initial installed check exposed recap output ownership, not failed native
publication. Applied reports now have a separate `rebase-recap/applied/`
directory; exact sealed preview bytes were restored from verified backup.
The receipt/journal were never edited; strict check and repeat pass.
All 87 affected report/rebase tests pass, following the earlier 140-test
staging proof, 1,048 library tests, 290 remaining tests and 53/53 mutations.
Original failures and run09/baseline02/preparation evidence remain preserved.

Of the original 2,221 Various rows, 218 entered named identities; 2,003 remain
in Various, including preserved/non-voting versions, not 2,003 newly unmatched
people. RA2d owns human identity/crop review and subsequent residual-core/
ambiguous-version analysis. T29/T30 retain measured performance work; no
whole-run speedup is claimed. Production remains read-only.
Final routine/data/new-document lint passes. Repository changes are grouped
as coupled runtime/policy/tooling, the preserved workspace setting and
documentation. Record remote-head verification with run evidence; do not
infer remote CI or human acceptance from local success.
Dated fixture/no-run statements below are historical, not another resume.

**Nov19 collaboration decision policy:** the user selects repository-scoped,
tiered autonomy: proceed on bounded reversible work, record minor
scope-preserving assumptions, ask on material choices, and never infer
permission for destructive, Production, shared-workspace, publication,
commit/push or external actions. The
[decision policy](guidelines/ASSISTANT-DECISION-POLICY.md) and
[structured matrix](guidelines/config/assistant-decision-policy.yaml) are discoverable through the
project skill and entry point. This adds guidance, not authority or an
additional execution plan; PR7 records its scope and checks in the spine.

**Nov19 clarified next test:** this machine is to run a fresh, clean
Production-derived Sandbox baseline and daily incoming-image processing, then
compare outputs and performance with a clean old-machine run before returning
to the more complex assignment rules. Sandbox assignments/rejections/
approvals, if used, are test actions only; no manual result is selected for
Production now, though future explicit promotion remains possible. Old
Working memberships/cache/prepared outputs are not inputs to this fresh run,
but their exclusion does not authorize deleting old evidence. Production stays
read-only. Compare only after matching commit, Production snapshot,
policy/configuration, profile and model versions; report runtime differences.
The other-machine duplicate-version fix must arrive and pass tests first:
the current read-only Production check stops at two byte-identical Various
sources with a tied timestamp. See the [execution spine](plans/2026-11-05-priority-reset.md#nov19-new-machine-comparison-direction).

**Earlier Nov18 fixture checkpoint (superseded by installed run13).** The
[implementation closeout](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#implemented-foundation-fixture-proof-not-a-library-run)
records **296 passing focused tests**, including upward lower-core recovery,
one qualified reference boundary/two rounds, retained-native publication/
exact recovery, persistent non-core/protection guards and both viewers.
Synthetic Gallery browser evidence shows the warning; Review rendered-page
evidence passes, with a screenshot-scroll timeout explicitly retained.

Cast receiving ignores lower-category rival scores, not other cast rivals.
The [approved close-pair exception](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov18-optimistic-gallery-exception-for-approved-close-pairs)
starts with Drakness/Nyxene: otherwise qualified admissions can enter Gallery
unconfirmed/non-core/unprotected when every blocking cast rival is approved.
Weak likeness or unrelated ambiguity remains non-recruiting Review.
No automatic pair-distance cutoff, extra whole-fragment admission veto,
experimental reactivation or outgoing cast-Gallery reassignment.

Repository policy defaults are now **draft updated settings**. Working,
Production, source photos and historical receipts remain unchanged.
Daily intake retained selected-arrival scope. At this checkpoint, the
receiving-only lock was bound to preview, apply and check.
RA2j's next gate is cached real-case evidence before authorized whole-library
preview/apply and installed viewer acceptance; RA2d retains identity/crop
acceptance. No library preview/apply/reset, commit or push was started.
Various before/after accounting remains next-run acceptance; deeper residual/
unusable-core analysis follows it. Suspected processing defects remain open,
not dismissed by a pool badge. Queue focus is unchanged.

**Nov17 timed viewer baseline complete.** Generation/repeat/independent
check and recap preview/apply/check exited0; actual representative browsers
pass. No writer remains. All5,454native paths/bytes, catalogue/cache/policy
and09receipt stayed unchanged. Generation1h45m47s /repeat1h29m10s remain
slow, not a claimed whole-apply speedup. Old normal versus full maintained
context changes displayed core/rival/score diagnostics; repeat is stable.
Future policy comparisons must use the same coordinator or prove context
parity. No rebase, inference, placement, threshold or Production changes.
The [focused contract](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#selected-timed-viewer-baseline-before-configuration-changes)
and [timed evidence](recap/2026-11-16-simple-rebase-recap.md#nov-17-timed-reports-only-baseline)
own bindings, differences, browser proof and remaining performance/human gates.

**Nov 16 focused continuation:** [SIMPLE review, tuning and plan housekeeping](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md)
is the concise next-session contract under spine RA2j/RA2d/RA2o.
**Nov17 completed baseline:** run09 apply/check/repeat exited0; no writer
remains. Saved-receipt movement recap and placement/reference audit are
installed and browser-verified, without another intake or placement change.
Canonical readers and shared viewer proof/provenance are reconnected with
independent seals. The
[timed evidence](recap/2026-11-16-simple-rebase-recap.md#nov-17-completion-and-report-reconnection)
owns counts, receipt hash, tests, browser observations and bounded real-data
measurements; no whole-run speedup is claimed.
The [latest feedback and ordered follow-ons](plans/_archive/superseded-library/2026-11-16-simple-review-and-tuning.md#nov-17-selected-recap-audit-and-performance-reconnection)
separate this baseline from cast-admission configuration, later
Prospects/Potentials tuning and future rebuilding/refinement application.
Thresholds, protection, policy and Production are unchanged.
Broader installed-viewer/human acceptance, whole-operation performance
measurement and conditional commit/push remain open. No reset/republication
is needed; old machine checks retain their original code bindings.

**Historical run08/09 startup (superseded by completion above):** run08 rolled back after a held same-ID alias's correct crop
refusal incorrectly aborted Review. The diagnostic-only viewer fix passes
140affected tests and an actual-byte proof; strict preparation/crop guards
and policy remain unchanged. New `simple-rebase-20261117-09` started at
05:36:43Z/23:36CST under attached `run09-controller`, controller32004/
preview child50016. It reuses preparation and requires source/move/protection
parity before apply/check/repeat. Freeze runtime/policy/inputs and reuse that
job; final installed/browser acceptance and conditional commit/push remain
open. The [timed recap](recap/2026-11-16-simple-rebase-recap.md#apply08-review-rollback-and-repair)
owns failure evidence, timing and proof hashes.

Earlier run07/08 history follows:
Apply07 stopped before publication at15:08CST, native exit1 after11785.94s,
on the repository-catalogue/Working relative-path boundary. Fifteen failure-
evidence files are byte/hash-preserved; no run07 publication occurred.
The fallback-catalogue repair now passes71targeted tests. Run08 restarted
at17:04CST with verified completed-preparation reuse and a source/move/
protection parity gate before apply, followed by check/repeat. Reuse attached
`run08-controller`; freeze runtime/policy/inputs and monitor failures through
actual installed/browser acceptance. Oldstage is preserved, not certified
for resume; new staging may take hours. Final viewers are not yet ready.
Next is the installed/browser gate, then bounded performance recovery
alongside human placement review, selected category tuning and later plan
housekeeping. The user
selects an ordered threshold hierarchy for review, not exact new values.
Production remains read-only. Commit/push is conditional on successful
review readiness and is not authorized by this failed run or docs lint.
The focused contract now records SIMPLE's performance carry-forward gaps:
forced serial preparation and incomplete cross-viewer proof/index sharing,
not loss of all shared optimizations or proof of a delivered threaded viewer.
Keep current runtime frozen; execute the selected measured, behavior-preserving follow-up
after acceptance, with an explicit practical-value/complexity check.

**Overnight SIMPLE execution authorized:** the user delegates clear prior
documented choices, permits discarding all old Working history and requests
full fresh intake through files/manifests and actual GUI verification.
[RA2j authorization and coverage](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#overnight-clean-simple-execution-and-viewer-acceptance)
keep Production read-only and human identity/crop acceptance separate.
Normal restoration/organization are verified. Guarded
[Production -> Source -> clean Working](art/likeness.md#clean-production-source-refresh-and-working-reset)
now passes45baseline/reset/quality tests and final real read-only preview.
Baseline`simple-clean-20261116-01` preview/apply/separate check all exit0;
its process has exited and transaction/old Source staging are gone.
Old Working history was removed. Source was intact but stale; selected
baseline is11,048managed physical files/5,496,847,211bytes, not unique photos.
Old Working was86,965files/35,521,139,053bytes; no old experimental overlay
or history is selected. Two small predecessor receipts are hash-preserved
outside Working under Sandbox `_baseline-state/evidence`.
Fresh primary input has5,469physical copies/3,465distinct byte hashes,
not independent votes or confirmed people. Stable SIMPLE composition is
frozen after219parent shared-consumer tests and50latest composer/import/
engine tests pass, including no-download model loading on preview/apply.
Fresh LEAN `simple-rebase-20261116-01` completed3298preparation rows, then
preview exited1 after15,708.5907544seconds:
`category has no likeness policy: Various`. No assignments applied; former
processes exited. Original code/config/log/manifest evidence is hash-preserved
in the sibling failure-01 report directory. Both repaired code slices are
frozen; parent236consolidated tests pass and read-only incoming review finds
no significant issues. Preview02 exited0 in690.709seconds, but actual audit
finds all1158candidate vectors invalid: zero assignments/clusters, so apply
is blocked. Complete preview/producer evidence is preserved before diagnosis.
User now requests all remaining steps and a
[final timed step/viewer recap](recap/2026-11-16-simple-rebase-recap.md).
Candidate centering bug is fixed in composer c1bed6c9...,100targeted tests
pass; three actual samples have finite128-element vectors. **User resumed
after reboot Nov16at09:22CST**, using ignored `tmp/rebase_simple_finish.md`.
Entry code/preparation/baseline/proof bindings match; no task writer at entry.
Post-fix238consumer tests pass;93targeted tests pass after repairing Windows
long-path aligned-evidence persistence/verification. Actual FULL/LEAN/FAST
cycles and genuine external-ID distinct-byte update pass/check/exact undo.
Incoming Various prepared-claim live proof remains explicitly open.
Preview03 has815assignments and cast continuity but is withheld for
destination-ID collisions. Canonical source-ID/collision repair passes147tests.
Preview05 passes matching/cast/ID audit, but15existing exact-alias targets
would block ordinary publication. Explicit hash-bound alias coalescence and
two-path recovery now pass142consumer tests. Preview06 exits0 and its actual
outcome/alias audit passes. Apply06 fails safely before staging/publication
because2Drakness Gallery->Review moves violate protected policy. Policy stays
unchanged: recommendation-only protected/unsplittable audits and preview
permission preflight pass70tests. Preview07 and actual audit pass;
same-run07 Sandbox apply later fails before publication after staging.
Preserved evidence and the focused contract above own the next repair;
actual receipt/check/files/browsers remain before acceptance.
Legacy generation hash stays unknown; current validator is separate.
No repeated four-hour preparation, relaxed policy, receipt rewrite or reset.
Corrected preview/apply/check/GUI and live daily-ID/version proof remain open.
New incoming-ID/version rules remain tracked; old mixedr04rows are not the
new input population.

### Earlier normal restoration and manifest diagnostics

**Nov 15 normal intake restoration selected:** user clarifies that normal
Various imports and rebase are different scopes. Restore the good-enough
FULL/LEAN/FAST normal flow, with exclusive experiments under a separate
package/entrypoint composing stable pieces. Spine RA2j owns the
[replacement build and bounded proof contract](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-15-selected-normal-flow-and-experimental-composition-contract).
No fourth matching engine, global normal-import regrouping or further
directed retry. First acceptance is a reversible <=16-photo Sandbox
mini-library. Bounded machine restoration now passes: selected preparation,
shared matching, scoped audit/rivals/family, prepared-update recovery and
actual viewers. Parent verifies172affected tests,22bound hashes, live29
launcher check and loaded Gallery/Overview/Review images. Human identity/crop
approval and full-library compatibility are separate gates. The
[owning checkpoint](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#current-checkpoint-corrective-implementation-and-original-input-recovery)
records frozen revisions, the repaired staging-catalogue incident and verified
empty-template attribution; original newline bytes were not captured.
Supporting utilities are moved and independently checked; no eligible
dormant payload was found. Legacy auto-merge controller is isolated in
experiments; final53focused tests and live29check pass with unchanged normal
bindings. Stable whole-library composition remains gated on the proposed
source/reference/candidate manifest; legacy multi-pass rebase is not selected.
User selects the
[proposed full-rebase manifest](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-15-approved-full-rebase-manifest-scope):
Production originals plus verified unique Sandbox arrivals, qualified frozen
cores and non-core Gallery/Review/Various candidates, names/locks preserved.
First manifest preview exposed a cache-boundary bug: duplicate imported
contexts selected global legacy evidence rather than the absent normal
Working cache. Parent verifies19focused/32quality tests and18bindings for
cache/report-stage corrections. Source-ID/version reconciliation remains
open: one JPEG/PNG pair has verified lineage, and raw Facebook names recover
stable keys through existing normalization. Those proposal boundaries are
corrected:22parent tests and a read-only8,759-row preview pass with zero scan
issues,24missing IDs and317verified versions. Exact identical Production
copies still block source qualification; proposal-only canonical/alias
handling is under repair, with all bytes/decisions preserved. See the
[diagnosis](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-15-full-manifest-cache-boundary-diagnosis).
That correction passes25parent tests/help/bindings; read-onlyr03completes
exit0with8,759rows/zero issues,1,634Production aliases,2,182cross-root
aliases,719verified versions and1,319unresolved rows. No cores qualify.
One copied-anchor/owner-provenance false conflict is under repair; other
source conflicts remain open. No report apply, inference or current writer.
Anchor correction passes26parent focused/32quality tests. Proposed
report-onlyr04build and supported`--check` complete exit0,8,759rows retained;
no source/cache/Gallery changes or inference. User then corrects version
precedence: new same-ID incoming original wins, or its verified matching
Sandbox prepared version; preserve older versions and explicit decisions.
The named-Production-first choice is superseded before implementation.
Retained worker implements/tests the
[approved proposal-only version boundary](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-15-incoming-replacement-and-matching-prepared-version-precedence).
User also requests the established incoming-ID generation for originals
without valid IDs, preserving existing IDs and pre-processing source identity.
No new scan/apply/inference/cleanup or final-ID approval.
Next is corrected source/writer preflight and manifest verification for actual-ID review;
no immediate reset/publication or new numerical policy is approved.
After those gates, user permits a
[checked clean Sandbox restart/fresh stable rebase](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-15-clean-sandbox-restart-after-core-restoration)
to retire obsolete experimental outputs. Source/decision coverage and
writer checks precede any cleanup; no current-area wipe is underway.
Current Working read-only preview refuses3,268missing current measurements;
no bulk inference or metadata promotion is selected. Current installed
Gallery/Production stay unchanged; live29is only the copied-photo mini proof.

### Earlier pause and corrective cycle

**Nov 15 paused for basics review:** user asks to explain the existing
process thoroughly and consider separating source preparation/944framing
from likeness before further work. No active job; r03failed at average-link
cap before result/capture/install, evidence preserved. No further repair/
retry/pixel processing is selected pending agreement. The
[primary feedback/command findings](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-15-basic-steps-and-image-only-separation-feedback)
own exact requests, existing capability boundaries and proposed simplification.
Both feedback originals remain in place; Production untouched.

### Prior corrective cycle, superseded as immediate execution authority

**Nov 14 corrective cycle approved and implementation active:** user accepts
the [six-part repair contract](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-14-approved-corrective-rebase-contract)
under spine RA2j. Worker `corrective-runtime-repair`
(`4cf732a7-b6ea-420a-afb2-a579adfb513a`) owns bounded runtime/tests; the old
worker is unavailable. Parent owns full-population comparisons and actual
preview/check/install/quality/report/browser acceptance and publication.
No current library writer. Iteration10 quality undo preview/apply/check
exits0:3,290active/0quarantined, exact original content digest and scoped
backup verified. Matching artifacts remain unchanged comparison evidence.
The corrective destination coupling is now fixed/tested; historical recipes
remain unchanged. Frozen runtime fingerprint
`5666498219736e8c4bc540e773137125bdc97ac6dcfa5d34cf7dcad6f5b17a9b`.
All three inventory previews pass. Original3290full matching preview045
completed exit2 at reference-neighbourhood qualification cap, before
run.json/capture or installation. Seven failure files/8,894,857bytes are
hash-verified/preserved in its `failure-evidence-qualifier01`; no live writer.
Exact bounded repair now passes82directed/4focused tests:952,574operations
under unchanged2,000,000cap for the saved failing pool, no gate/witness change.
Frozen fingerprint `8d7946dd48722c24528aff54e14b2c8ed39d85da904bd1139d619ae54d624467`;
all13hashes matched at launch. Original-source045-r02preview/shell2426
exited2 at64MiB immutable-boundary evidence limit; no result/capture/install.
The [primary checkpoint](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#current-checkpoint-corrective-implementation-and-original-input-recovery)
owns the now-tested lossless representation repair and retained worker's
one supervised045-r03execution assignment. Runtime refrozen; parent owns
acceptance; startup log is confirmed and completion evidence pending. No install. Full
comparisons/parity are not complete.
No new extraction, blind threshold relaxation, Production or unrelated
GUI/role work. Material policy conflicts still stop the affected slice.

### Prior diagnosis and installed baseline

**Nov 14 starting-core intent clarified:** the user's earlier0.60example
only selected strong starting photos from existing Sisters/Angels; it was
not intended to tighten unrelated grouping/admission/reference-growth/
correction gates. The main reassessment contract now states that scope.
This does not silently choose0.60instead of the later0.80preservation guidance.
RA2j/RA2d retain comparison and gate selection; runtime/library unchanged.

**Nov 14 human-review concern traced, read-only:** cached vectors/centering
match the saved clean preparation; reference qualification and downstream
gates explain the score changes.387cast Gallery photos have no qualified
core score;88display below0.30.18low-score photos meet source incompatibility
but none has a destination>=0.60. Existing source-owned members cannot enter
new independent-owner creation. Tentative cast assignment still inherits
the four-support cast/protection gate;150provisional photos belong to
2-4member cohorts unable to supply four other reference witnesses.
The [score/gate trace](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-14-score-weak-member-release-and-provisional-fragmentation-trace)
owns exact evidence, feedback and recommended bounded adaptations.
No runtime/threshold/library change or new run follows from this diagnosis.
Historical check confirms ordinary cast core0.30, clean-rebase seed0.40,
then directed qualification0.60plus four pair supporters; the preserved
0.60discussion was an illustrative continuity/correction example, not
explicit selection of that combined rule. Earlier average-linkage0.25
grouping differs from current complete-link0.45owner formation. The
[historical discussion record](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-14-historical-gate-check-and-discussion-boundary)
owns evidence and pending gate decisions. Discussion precedes further changes.

**Dominant-provisional10 installed and verified:** original3,290content tuples and
1,034qualified/exported reference tuples match exactly.20additional intake
photos now have provisional non-reference placement; pre-disposition Various13 comprised
10substantial-multiface,2measured-small-face and1zero-face exception.
Review remains9.656provisional assignments occupy345containers/219singletons,
not345certified people; all547owners have explicit family assessment status.
200tentative rival associations intentionally retain their original physical
home, without reference authority. Independent preview check exits0.
Install exits0; shared-gallery verification3449.84s,31,087content reads/
15,583,346,998bytes. Actual Overview1,404/1,404thumbnails load with zero
broken images (545active named containers/3,268Gallery photos).
Independent applied check exits0 (`10-installed-check.log`).
Guarded quality preview/apply/check exit0:3,288active+2recoverably quarantined
=3,290exact tuples conserved. Batch `batch_04a088ae80314c24af16a156f973c779`
has a verified seven-file5,248,896byte backup;11genuine intake holds remain.
Reports-only refresh/check and subsequent quality check exit0; undo preserved.
Refresh3562.97s/31,079content reads/15,580,789,171bytes; independent report
check21.55s. Actual final Overview1,404/1,404, Various11/11, Angelica61/61,
Draknara98/98and provisional control2/2images load; native/detail/group
controls resolve and actual Angelica padded image is944x1104.
Full changed-file publication validation exits0, including isolated mutations
and selected regressions (regression subprocess1653.81s); all nine routine
hooks, markdownlint and whitespace checks pass. Incremental publication is
authorized on `work/sandbox-rebase-acceptance`; no Production deployment.
The scope-test's current A01-A17 table records integrity passes separately
from unresolved fragmentation,11cast-core insufficiencies, actual full-order
parity and independent/human accuracy acceptance. Production untouched.
Actual dominant provisional control Isadora Davenant loads2/2images and
explicitly displays core-use-no/no-reference-authority and dominant-face
opt-in uncertainty. All11final Various exceptions load with explicit reasons.
237targeted tests/19isolated schema checks also pass. No active library writer;
original inputs and recovery receipts remain intact. Ready for human review,
not numerical/identity acceptance or permission for another unattended rebase.

### Earlier checkpoints (superseded by the current checkpoint above)

**Real quality transaction/recovery verified:** apply/check0 conserved
3,288active+2quarantined=3,290, scoped seven-file5.24MBbackup.
Guarded undo preview/apply/check0 restores3,290active with exact same hash;
durable receipt retained as `undone`, no source deletion. No live writer.
Next bounded implementation: opt-in existing dominant-face ratio guard for
provisional non-reference intake only, plus receipt-bound undone-quality
continuation handling.20candidates may resolve;10substantial-secondary and
1zero-face remain exceptions. No core/cast/correction gate relaxation.
Implementation progress published at `ecf8b3369`; next real full acceptance
and final publication still pending.

**Quality09 preview0/apply active:** two measured56px single-face photos
previewed to recoverable Sandbox `_junk`;31other exceptions preserved.
Preview conserves3,290tuples. Apply PID52568/shell `intake-quality-apply09`,
log `09-quality-apply.log`; freeze through quality check. No deletion or
unknown/multiface Junk. Next adaptation can provisionally place20dominant-
face cases under existing ratio guard without core authority; correct
post-action continuation/undo sequence must be verified first.

**Install09 exits0, applied check running:**3,290photos published, Overview
1,387loaded thumbnails/zero broken; provisional control displays explicit
no-reference-authority/core-use-no. Wait `directed-intake-installed-check09`
before guarded quality disposition. Full changed-file validation and routine/
commit gates pass; verified incremental commit `ecf8b3369` pushed to existing
work branch. Actual quality/check/final viewer and outcome acceptance pending.
No Production/threshold changes.

**Intake09 verified; install active:** preview/check exit0;59,786,159-byte
receipt conserves3,290contents and1,034qualified references. Various33 now
fully explained:30multiface,2measured small face,1zero-face measurement;
none is silently marked unusable.636provisional/846tentative remain non-core,
Review9. Supported installer PID39676/shell `directed-intake-install09`,
log09-install. After installed check use guarded quality preview/apply/check
for only eligible measured unusable photos; then actual browser acceptance.
Full publication validation initially failed one discovery-mode test import,
fixed and exact5test selector passes; complete validation02 reruns.
No commit/push until gates pass, no Production/threshold changes.

**Intake09 active / recoverable disposition implemented:**259 targeted
tests pass for guarded quality transactions, retained-byte undo, assignment
and publication. Supported `likeness-actions.cmd quality RUN` preview/apply/
check/undo verified synthetically. No unknown/multiface automatic Junk;
durable receipt verifies active+quarantined conservation without rewriting
rebase history. New quality-classified candidate
`directed-intake-completion-20261113-02` runs PID46516/shell
`directed-intake-preview09`, log09. Frozen runtime; actual quality counts,
install/check/quarantine/browser remain pending. Supported full changed-file
publication validation runs independently; incremental commit/push authorized.
No Production changes or thresholds lowered.

**Intake08 preview/check exit0; quality follow-through active:** all3,290
contents conserved;1,034qualified refs equal exports; Various680drops to33.
636incoming photos assigned provisional Potentials,11tentative Prospects;
Review remains9.339provisional containers/222singletons are explicitly not
confirmed persons. Family assessment now covers all541owners with distinct
qualified/provisional/insufficient statuses;4links, not forced relationships.
13quality exceptions have evidence;20generic missing-reason exceptions need
repair before safe disposition. No active writer/install. Same runtime
owner traces reason propagation and supported recoverable quarantine; no
threshold relaxation or automatic Junk from absent/ambiguous detection.

**Intake-completion candidate08 active:**296 focused tests plus19isolated
schema checks and routine hygiene pass. Runtime now separates safe tentative/
provisional assignment from permanent non-reference authority, including
reload/next-run safeguards; family assessment uses final all-owner qualified
evidence. Candidate `directed-intake-completion-20261113` reuses original
3,290 prepared inputs; PID49832/shell `directed-intake-preview08`,
log `08-preview.log`. Frozen through independent check. Actual residual/
family/container counts still unverified. Recoverable automatic Junk remains
an explicit integration gap; quality exceptions preserved, not silently
discarded. No thresholds/Production changes or Git publication yet.

**Nov 13 intake-completion continuation selected:** user clarifies Various
must empty except genuine unresolvable exceptions;680 explained holds is
not the required end state. RA2j reopens assignment/reference separation:
credible tentative assignment or named provisional non-core Potential,
recoverable unusable disposition only with quality evidence, no automatic
Review merely for low scores. Provisional/tentative members cannot attract
or vote after reload/next run. Same implementation owner active, no library
writer. Appearance/family outcome assertions and A01-A17 re-audit required.
User authorizes incremental verified commit/push; Production still untouched.
Numeric threshold adaptations are measured recommendations, not silent
relaxation. Exact authority/words preserved in the scope-test record.

**Installed Sandbox ready for diagnostic human review:** candidate
`directed-repair-20261113-04` preview/check/install/installed-check exit0.
Reader fix63tests, supported reports-only refresh/check exit0; browser
now exposes all680 Various holds,680/680 thumbnails loaded without errors.
Overview793/793 images load; its all-location Various link is correct.
Review total3,290 agrees installed population. Actual named Gallery cases
and retained detail/navigation also verified. No process remains from these
jobs. Human identity/quality approval is not claimed:11cast owners have no
qualified core,680Various holds and fragmentation remain explicit evidence/
policy limitations. Next review the installed result and choose measured
reference/policy follow-through under RA2d, not another automatic reset.
Production untouched; no commit/push.

**Sandbox install06 exits0; consumer acceptance still open:** all3,290
assignments installed. Installed-publication check runs as PID5656/shell
`directed-repair-installed-check06`; reports-only Gallery check exits0.
Actual Overview793/793 thumbnails load; Draknara Gallery97 photos/98visible
images load without errors; retained detail/native/944 links open correctly.
Found a real viewer gap:680 Various Gallery holds are excluded from main
Review, while Overview's unresolved link silently clears its absent Various
filter. Existing recap/lifecycle includes them, not an adequate main viewer
substitute. Reader repair selected after verifier exits; no rematch/reinstall.
Two diagnostics concern absent empty catalogue folders, not lost images.
Production untouched; final viewer-ready claim remains blocked.

**Candidate06 preview/check exit0; Sandbox install active:** receipt
56,884,983 bytes, all3,290 content tuples conserved,1,034 qualified reference
tuples equal exports. Configured Brielle/Draknara negative resolves to stable
owners; zero prohibited crossings or cast outflows.121 upward assignments,
eight qualified independent cohorts/79 assignments; no forced tentative moves.
680 Various remain:200 tentative,172 no qualifying cluster,150 insufficient
independent references,125 classification-review hold,33 quality hold.
These are explicit evidence/policy exceptions, not silently waived.
Supported installer PID8060/shell `directed-repair-install06`, log
`06-install.log`; actual installed checks/viewers remain pending.
Eleven cast owners still lack qualified cores; membership stays in place.
No threshold changes or Production writes; human identity acceptance remains.

**Candidate05 exits2; no install:** new overlapping reference hypotheses
expose decision-evidence size114,766,748 bytes after interning, above unchanged
64MiB. No run/catalogue saved. Five input artifacts remain immutable in
`directed-repair-20261113-03`; exact failure log copied there with SHA
verification. Worker exited; same implementation owner investigates lossless
hypothesis/evidence redundancy before another distinct candidate. Do not
raise limits, truncate rivals, alter bindings or treat this as outcome
acceptance. Candidate04 remains independently verified; original prepared
inputs intact. No reset/intake/extraction/installation/Production changes.

**Candidate04 preview/check both exit0:** `directed-repair-20261113-02`
conserves all3,290 prepared outcomes;1,000 final qualified references equal
catalogue exports exactly. Invalid tentative independent moves are gone;
ten new qualified independent cohorts all have measured cast similarity
below0.30.685 Various residuals remain. No writer/check remains.
Next bounded repair is selected: enforce configured identity negatives lost
by the directed adapter, and supplement overly restrictive complete-link
reference reconstruction with independently qualifying neighbourhood views,
without connectivity unions or threshold relaxation. Same runtime agent
owns fixes/tests; original candidates remain immutable. No install or
Production changes. Full Sandbox completion still requires actual audit/
install/viewer evidence after these demonstrated defects are addressed.

**Retry03 saved, not accepted:** preview exits0;53,922,036-byte receipt
retains all3,290 photos and ten actual boundaries within unchanged64MiB.
Independent check exits2: only `directed_reformation.py` differs from its
saved implementation binding. Do not edit that binding or install.
Actual audit exposes null cast-similarity classification for all99 new
candidates,81 new Potentials with no qualified references, tentative physical
routing and many cast identities without a qualified core. Same-task causal
repair/re-audit owns these gaps; no matching writer remains. Bounded source
viewer loads100/100 thumbnails without broken images/overflow; this is not
final Gallery acceptance. Original inputs/proposals remain reusable; no reset,
intake or Production writes. Authorized full Sandbox completion remains open.
Current-byte secondary controls reuse24 hash-verified descriptors without
extraction or fusion; head-context succeeds only on tiny inherited development
controls, so no calibrated broad identity override is established.

**Retry02 exited2; no install:** decision packing now fits, but full manifest
79,192,840 bytes exceeds unchanged64MiB, principally real stage rows32.5MB
and workflow inventory25.5MB. Seven artifacts plus exact failure log are
non-overwriting/hash-preserved in `directed-repair-20261113-failed02`.
No matching worker remains. Lossless stage storage repair is selected.
Intermediate catalogue also exposes unresolved fragmentation/core issues
(293 people, zeroModels, Angelica zeroqualified core); these are actual audit
exceptions, not accepted identity results or reasons to tune to a quota.
Detailed counts/score-metric distinction live in the scope-test evidence.

**Retry02 live:** lossless repeated-evidence interning is fixture-tested
(178 focused tests); original64MiB stored-uncompressed/SHA bounds remain.
Supported cached corrected proposal retry runs as PID20236, shell
`directed-repair-preview02`, log
`tmp/session-logs/directed-repair-20261113/02-preview.log`.
Original and failed01 evidence preserved. Runtime frozen; no duplicate
writer. Actual outcome/receipt size and installation remain unverified.

**Nov 13 actual-population retry required:** the first corrected cached
candidate exits2 after all3,290 cached measurements: directed decision
evidence exceeds unchanged64MiB uncompressed bound. No accepted proposal
or installation. Five incomplete files and exact log are non-overwriting/
hash-verified preserved in `directed-repair-20261113-failed01`; original
intake/proposal intact. Matching PID17656 has exited; no live library job.
Same-task evidence-redundancy repair in progress, not threshold relaxation
or witness truncation. User additionally authorizes autonomous full Sandbox
audit/fix/re-run iterations through actual assignment Gallery; main versions
and core944x1104 sufficient, all variants unnecessary. Human visual acceptance
remains later; Production untouched.

**Nov 13 complete Sandbox run authorized and started:** user now selects
the whole Sandbox process through actual movement/publication and final
viewers while away. Separate cached candidate `directed-repair-20261113`
reuses the verified3,290 prepared outcomes from `directed-rehearsal-20261112`;
old proposal preserved. One matching worker, shell `directed-repair-preview`,
PID17656, log `tmp/session-logs/directed-repair-20261113/01-preview.log`.
New true-boundary/high-baseline-correction follow-through passes261 combined
tests; original-preparation check exits0. Audit A01-A17, independent candidate
check, supported Sandbox install and actual consumer verification remain to
be performed; no outcome success claimed yet. This supersedes preview-only/
installation permission holds below for this one candidate. LEAN/disposable
recovery; no new reset/intake/extraction, Production/shared-workspace changes
or commit/push. [Exact authority](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-13-complete-sandbox-execution-authority).

**Nov 13 goals agreed; runtime repair selected:** front-door
[goals and A01-A17 iteration checklist](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#end-goals-and-operating-principles---nov-13-agreement)
now define the outcome and review contract. User clarifies0.80+ as starting
Angels/Sisters reference preservation, not admission policy or a hard lock;
very clear independent wrong-person correction remains automatic.
Actual saved scores have87 >=.80 across5of21 identities, so0.80-only sole
seeding would empty16 identities and is not selected. RA2j repairs
maintained-path defects, then re-audits complete requirements and design/
configuration conflicts. One bounded implementation agent; no live library
job, new reset/intake/extraction, replan, installation or Production writes.
Conditional secondary-cue tests precede individual-case questions if
corrected face/multi-view evidence still falls short.

**Nov 13: clean proposal behavior incomplete; full audit complete.** Human
review rejects treating the proposal as complete regrouping: unmatched
incoming clusters did not become new identities. Read-only inspection also
finds missing lower-category target owners, unavailable cast reference
views, asymmetric cast admission and exported references disagreeing with
qualification. [The full audit](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-13-full-reassessment-audit)
owns counts, code/config evidence and complete requirement coverage.
RA2n closes on the coverage map; RA2j is reopened; RA2k baseline remains valid. RA2l human
proposal acceptance and RA2m installation are blocked. No active job,
new reset/replan/intake, installation or Production writes.

### Earlier run checkpoints (historical, not current behavioral acceptance)

**Flow reconciled at proposal gate:** supported flow reconciliation exits0
and records match-preview done, with intake/check skipped as already
complete. It explicitly stopped before install; no active job remains.
Human gate2 and actual browser verification remain open (browser tool
timeouts), not another automatic run.

**Verified proposal saved; browser verification blocked:** resume08 exits0
and independent supported `--check` exits0 for all3,290 outcomes. The saved
preview is63,743,825 bytes, below64MiB. Exact folder comparison finds55
cross-folder proposals:54 Various arrivals plus one Potentials arrival into
Sisters, zero cast-folder departures. Targets: Draknora49, Drakniss3,
Drakness2, Draknisa1; all589 strong initial cast-core members remain.
Filename/format changes are not identity moves. All231 stage pages have
100-or-fewer images and23,030 image references resolve. Two integrated
browser opens timed out; visual acceptance is NOT claimed. Supported flow
reconciliation is running as shell `directed-flow-reconcile`, bounded at
match-preview, reusing the saved proposal and skipping finished intake.
No install or Production writes. Human gate2 remains open.

**Measured receipt repair; resume08 active:** profile07 shows55.6MB photo
rows (50.8MB directed diagnostics),25.5MB workflow inventory and16MB stages.
Complete directed diagnostics now use deterministic lossless compression
inside the same hash-bound receipt; readable scalar/stage summaries remain
and both64MiB limits stay enforced.179 tests/routine checks pass.
Incoming correction yields55 qualified proposals in the failed profile,
not yet an accepted preview. Cached resume08 is active
(`directed-match-resume08`, PID18568); verify actual receipt/browser next.
No repeat intake/reset or installation.

**Receipt-size diagnosis ongoing:** resume06 still exceeds the unchanged
64MiB bound (105,497,982 bytes); no run.json or accepted proposal exists.
Refusal now reports largest section/field sizes instead of guessing at
further reductions. Fresh Various qualification is fixed with evidence and
cast gates retained;178 tests/routine checks pass. Same-cache profile07
is live, shell `directed-match-profile07`, PID13916. No repeat intake,
reset or installation. Actual receipt size and viewer remain unverified.

**Receipt compaction; resume06 active:** route guards now pass with one
qualified move and additional held cast candidates. The proposal exceeded
the unchanged 64 MiB manifest bound because full decision evidence was copied
into each stage. Stage snapshots now link to complete per-photo evidence
instead of duplicating it;177 affected/retention tests and routine checks
pass. Cached shell `directed-match-resume06`, PID56180, is live. No install.
Fresh Various routing coverage remains a separate unresolved acceptance
gap; successful receipt publication alone is not the requested outcome.

**Cast-admission evidence wired; resume05 active:** diagnostic04 identifies
the Potentials/Calliope Brantley to Sisters/Drakness proposal missing its
required admission receipt. Runtime now evaluates frozen original support
and unchanged shared admission gates before proposing cast arrivals, carries
the receipt on qualified rows and holds failed gates. The actual route
validator and disabled-admission regression pass; 171 affected tests and
routine checks pass. Same-cache shell `directed-match-resume05`, PID 56332,
is active. No installation, repeat intake or reset. Full incoming routing
coverage and actual proposal/browser acceptance remain open.

**Source-continuity correction:** resume02 was blocked by the existing cast
admission validator. It exposed old flattened routes surviving directed
hold/same-home decisions. The adapter now restores exact source destination
unless a qualified proposal changes it; strengthened fixtures and 170 tests
pass, with routine checks. Same-run cached resume03 is active, shell
`directed-match-resume03`, PID 58596. Existing cast guards are unchanged;
no installation or repeated intake. Route conservation remains an explicit
real-run acceptance check.

**Matching resume02 active:** the first recovery passed missing-vector
handling but found directed stage rows nested as a dictionary. The producer
now returns the required row list; full stage-population assertions and 170
affected tests pass, as do routine checks. Same-run cached matching resumes
as shell `directed-match-resume02`, PID 57212. No repeat intake or install.

**Rehearsal recovery checkpoint:** all 3,290 intake outcomes completed and
the separate intake check passed. Matching failed on an unmeasured cast
member incorrectly sent to vector-cache support scoring. Failure logs and
flow receipt were hash-preserved under the run's
`failure-evidence-20261112-match01`. The targeted guard retains unmeasured
members with explicit uncertain membership; 134 affected tests pass.
Supported `sandbox-rebase --replan` now resumes the same run using verified
preparation and saved measurements, not another intake or reset. Shell
`directed-match-resume01`, PID 58188; no installation or Production changes.

**Nov 12 16:57 gate 1 approved:** user approves the starting baseline and
required intake/matching under RA2l. Selected current-Working LEAN disposable
run `directed-rehearsal-20261112` uses three workers and the labelled
experimental directed-core-continuity recipe. Supported preview and 26 flow
tests pass after fixing a direct-launch import error. Execution stops at
`match-preview` for human proposal review; no install or Production writes.
Baseline approval does not declare all cast photos trusted references.

**Nov 12 14:57 real-flow sequence approved:** the user approves integrating
the directed rules into the maintained rebase, preparing a clean current-
Production-derived Sandbox and stopping at baseline/trusted-core review,
then pre-install matching review, then separately approved installed review.
Selected tasks RA2j/RA2k/RA2l/RA2m now live in the existing spine.
One bounded runtime agent implements RA2j. The supported full reset and
corrected read-only postcheck exit zero; active file/byte totals and
Gallery/Review image-file counts match current Production. Incident/source
evidence is preserved outside Working with verified hashes. Preservation
removed manifests needed by reset's processed-copy classifier: 943 prepared
copies were unintentionally carried, then individually hash-verified and
moved to external holding without deletion. The original receipt is unchanged;
the [baseline disposition](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-12-1457-approved-execution-transfer)
records this correction and zero remaining active carry forwards.
RA2j/RA2k implementation and baseline viewer are verified: 168 focused tests
and routine checks pass. The source-only viewer separates 5,480 originals
from 4,738 derivatives and presents all 1,266 hash-verified cast candidates
with filters and pagination. Candidates are explicitly unmarked/unmeasured:
no compatible Sandbox catalogue exists. Next is RA2l human baseline review,
not automatic trusted-core selection. No intake, matching or installation
has run. Production remains read-only. Old shadow bindings are now
historical, not a valid viewer of reset Working or proof of baseline acceptance.

**Nov 12 directed-reformation Q&A selected shadow implementation:** answers
1-13 in the [scope-test source](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#nov-12-directed-reformation-qa)
now select bounded RA2b saved-input shadow behavior and explicit recipe
comparison. The [phase02 contract](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#nov-12-directed-reformation-contract)
owns upward canonical consolidation, named supported/tentative groups across
categories and strong-evidence versus borderline corrections. Phase04 owns
validated reference recovery; phase05/06 retain separate fictional-role and
GUI/protection integrations. Approximate `.60`/`.30` values are illustrative,
not selected policy. Review comparison results before any installation.
The installed incident run, originals and Production remain untouched.

**Nov 12 directed shadow viewer ready:** the full 3,290-photo saved-input
comparison, reverse-order verification, receipt check and actual paginated
image/group browser verification pass. Independent initial reference
validation, coherent subset reconciliation, separate same-rank ownership and
jointly validated original-witness growth now precede proposals. Base/lower
admission recipes propose 63/86 upward associations, including 46 Sabine
photos into Draknora; all initial cast placements and 589 strong cast-core
members stay put. Eight Sabine-source photos remain held. Thirty-four
directed regressions pass; all 3,290 current image mappings resolve.
The
[scope-test checkpoint](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md#earlier-shadow-implementation-checkpoint-historical-not-installation-acceptance)
owns the final viewer, exact exceptions and no-growth deltas. Earlier
report01-04 are development history. No active job or installed change;
next is human RA2d review, not recipe selection, recovery or Production.

**Nov 12 Overview layout:** the maintained Sandbox report-only refresh and
check pass. Names appear above/below photo grids; per-thumbnail captions
are removed only on Overview. Browser checks cover all 161 cards; 60
focused tests and routine hygiene pass. This does not change assignments
or resolve the cast-placement incident below.

**Nov 12 cast-placement incident: FAST outcome acceptance suspended.**
The user reports depleted Sisters/Angels galleries. Read-only inspection
confirms actual rebase moves, not just a viewer filter: Draknava, Draknira
and Nyxene have no remaining Gallery/Review originals in their cast folders;
Drakness has two Gallery originals versus 93 pre-run photos. The earlier
file-conservation/report checks did not establish appropriate cast placement,
and must not be described as acceptance of this result. All 3,290 current
destinations still exist with original hashes. All 1,051 pre-run cast
originals also verify in the retained external rollback area.
The [incident ledger](plans/_archive/superseded-library/likeness_process/07_rebase_and_acceptance.md#nov-12-cast-placement-incident)
owns exact counts and recovery location. No repair, undo, restore, new
matching or Production operation has been performed.

**Nov 12 whole-process Q&A reconciliation:** the user's intent was not
misstated as "never reassess core." The Q&A allows deliberate rebase to
reassess unprotected core members and qualify arrivals, while requiring
member-level evidence, separate source/reference/placement gates, and no
identity change based only on lost reference support. The receipt routed 166
non-cast-origin photos into cast folders (71 recorded as cast admissions),
but also routed 303 cast-origin photos out; neither direction proves
correctness. The likely gap is that global regrouping rebuilds targets and
rewrites routes without a source-association fallback when evidence is weak.
The [Q&A reconciliation](plans/_archive/superseded-library/likeness_process/07_rebase_and_acceptance.md#nov-12-whole-process-qa-reconciliation)
and [proposed scope test](plans/_archive/superseded-library/2026-11-12-member-refinement-scope-test.md)
record that earlier comparison. Answers 1-13 above now resolve tentative
routing and select bounded shadow code only; recovery, installed threshold
changes and a new installed run remain unapproved.

**Nov 11 evening GUI continuation:** RA2i selects a non-biometric fictional
relationship editor with active-on-save authored story roles, reject/edit/
undo, durable history and explicit failed/stale-write handling. It is now
published and report-checked in Sandbox, with source tests and isolated
browser interaction tests passing. No conceptual answer is needed to open
it; connecting the library directory grants file permission for actual saves.
The verified FAST run below is not completion of every GUI or
broader identity-lifecycle requirement. Photographs, matching, identity
membership and existing generated family naming remain unchanged.
The [editor runbook](art/likeness.md#fictional-relationship-editor) explains
save versus export, narrative-only scope and remaining display limitations.

**Nov 11 full-cycle FAST verified:** RA2h completes the explicitly
authorised current-Working Sandbox run `fast-cycle-20261111`. All 3,290
FAST intake outcomes are verified and face measurements are saved. The
recoverable installer, installed-run check, People maintenance check and
report-only refresh/check pass. Every installed original retains its exact
hash/ID; actual stage, appearance, Gallery/Overview/Review browser checks
pass. Preview11 is now the pre-run historical baseline. The new opt-in
recipe and maintained viewers preserve supported/tentative/quality/unresolved
states rather than certify contamination-free results. LEAN/FULL share
tested integration and launcher previews, not full-sized run acceptance.
Production is untouched; the pre-existing action-undo batch was not settled.
The [phase07 checkpoint](plans/_archive/superseded-library/likeness_process/07_rebase_and_acceptance.md)
owns exact results, recovery, diagnostics, timings and remaining acceptance;
the full raw request remains in the main reassessment. The
[current recap](recap/2026-11-11-1141-recap.md) and generated queue are updated.

### Earlier checkpoints

The entries below retain their increment-specific scope. RA2h above
supersedes their no-intake/no-installed-change statements only for the
selected Sandbox run; broader accuracy and Production gates remain.

**Nov 11 planning/recap checkpoint:** the
[current resume](recap/2026-11-11-1141-recap.md) now separates installed
preview11, experimental grouping and bounded FAST/shared-profile delivery.
Today's recap/pinned-index omission is repaired, not a whole-day closeout.
Named appearances are the next bounded design dependency under RA2b;
the [proposed contract](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#nov-11-appearance-organisation-checkpoint-proposed-not-activated)
keeps supported/tentative membership, person/group IDs and reference
authority distinct. RA2f is resolved: the user selected `primary-singletons`,
preserving supported isolated non-core photos in the primary Gallery and
stable lineage when a coherent appearance later shrinks.
No new rule/path migration, numerical acceptance or contamination-free
claim is made. The same spine/phase owners and FAST -> LEAN -> FULL order
remain; genuine unresolved/error Review tasks are still necessary.

**Nov 11 rival-reference follow-through:** RA2g's
[shared/exclusive evidence](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#nov-11-shared-and-exclusive-rival-evidence)
publishes current `view-associations-02`: 23 partial-overlap / 30 disjoint
tentative rows, unchanged 48 unique tentative photos and zero new qualified
placements. Prior decisions/full-population state match suffix01 exactly.
Candidate source-group filtering and inline subset examples are verified;
44 focused tests and actual launcher/reverse/receipt/mobile browser checks
pass. This is diagnostic instrumentation, not activated group membership
or permission to ignore competing hypotheses.

**Nov 11 FAST/shared-flow increment:** `--profile fast|lean|full` now selects
the maintained sandbox rebase/flow path.
[Phase07 owns the verified increment and limits](plans/_archive/superseded-library/likeness_process/07_rebase_and_acceptance.md#nov-11-selected-flow-increment-fast-first-compatible-lean-and-full).
FAST publishes unchanged originals and defers editing/944x1104 generation
through install and maintenance, retaining separate full/disposable
recovery. Shared matcher/naming/route publication remains in use; the new
experimental person/view/association lifecycle is not silently activated.
The final 168-test suite passes, including all three profiles' synthetic
install/check/undo and stable IDs, plus actual launcher previews and
original/filename/deferred/mobile browser checks.
RA2e closes only this bounded seam. FAST is primary for grouping/naming/
association testing, then LEAN, then FULL acceptance; selective later
completion and full-population acceptance remain open. A final Production
snapshot requires separate approval. No real Working change, intake or
Production operation was performed.

**Nov 11 smaller-view / FAST continuation:** the initial non-core state viewer was
`view-associations-01`.
[Phase02 records the implemented state and verification](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#nov-11-smaller-view-non-core-associations).
It scopes 93 photos across fourteen uncertified views and constructs
48 unique tentative non-core associations (53 rows), without reference
influence, rival removal or new qualified placements. Full signed margins
still block those rows; pooled/partial rival overlap is the next concrete
diagnosis, not permission to discard rivals. All 3,290 photos remain
represented. The 179-test combined run and actual launcher/reverse/browser
checks pass. No installed changes or intake.
The user clarifies [FAST likeness-first rebase](plans/_archive/superseded-library/likeness_process/07_rebase_and_acceptance.md#nov-11-fast-likeness-first-rebase-contract):
skip editing/944x1104 generation while preserving real intake, comparisons,
assignment/move/rename and original-backed viewers; LEAN balances, FULL
finishes final processing. At that checkpoint runtime did not expose the
bypass; the bounded increment above now supplies it.
T18 owns processing semantics; RA2c owns rebase/viewer integration.
The existing saved-evidence experiments already avoid image generation.

**Nov 11 original-anchor reconciliation:** current viewer is
`hypothesis-reconciliation-02`.
[Phase02 records the paired result and limits](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#nov-11-original-anchor-multi-view-reconciliation).
One additional 18-reference Ione view passes every original-anchor and
joint-core check; fourteen uncertified views remain outside rivals with
explicit directional reference exceptions. Against matching saved controls,
both no-growth and growth variants restore two admissions and lose none.
Cross-folder proposals are 36/39 versus 35/38; all 3,290 photos are conserved.
Fifteen of the earlier 17 no-growth margin holds remain, not evictions or
different-person findings. Small views can lack reverse witness coverage
without being contaminated. The viewer shows strongest rival scores,
active/fallback status and inline exception examples. The 140-test related
suite passes. No new required review, model, installed policy/protection/
library change or intake. RA2b/RA2d/RA2c remain open.

**Nov 10 ordered-range and view-reconciliation follow-through:** the current
experimental viewer is `entrance-range-trial-04`, with exact unchanged
scored evidence from the ten-variant suffix02 run.
[Phase02 records recipes, gains, regressions and next boundary](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#ordered-entrance-and-core-range-experiments).
The experimental ladder is consistently Sister/Angel/Model/Prospect;
membership retention, entrance, core qualification and physical protection
are separate. Ordinary core qualification materially improves reference
coverage; lowering entrance alone does not repair the splits. Three
member-safe provisional reference unions include Dahlia/Ione and
Sabine/Draknora. Paired cross-folder proposals rise from three to 35
(38 with staged growth), with 66 newly qualified and 17 no-longer-qualified
entrances versus middle. Those 17 are competitor-margin holds, not photo
evictions or different-person findings. Known split recovery remains open.
The viewer preserves original names, distinguishes scoring view from
provisional display owner, exposes regressions and is 97.70% smaller than
the initial full-evidence HTML. The 124-test suite passes; launcher
preview/apply/repeat/check and browser mobile/reference checks pass.
The user's [fictional card-art/narrative purpose](plans/_archive/superseded-library/likeness_process/05_readiness_continuity_and_relationships.md#nov-10-clarification-fictional-character-art-clusters-not-identification)
is explicit; no real-world identification or biological kinship inference.
Installed policies/libraries/protections remain unchanged; no intake.

**Nov 10 category/cue continuation:** the current diagnostic viewer is
`category-diagnostics-03`, a sidecar to unchanged `membership-reassessment-05`.
[Phase02 records the measured distinction](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#own-core-retention-and-category-diagnostics):
796 measured photos are retainable under maintained existing-member rules
but fail the shadow's new-join recipe; 200 below `.50` are retainable.
Another 1,823 have only original-view scores, not qualified active cores.
These are not identity confirmations or different-person findings.
Saved category floors differ; the shadow's `.55` reference/protection
coupling materially restricts coverage. No threshold is selected/enabled.
[Phase03's existing-CLIP ablation](plans/_archive/superseded-library/likeness_process/03_secondary_evidence.md#bounded-existing-clip-region-and-cache-ablation)
executes 16 development pairs / 24 images / 48 region descriptors with
exact persistent warm/reverse reuse and zero new extraction. Head-context
is promising on this small sample but includes the face, so it is not
independent hair evidence or accepted identity gain. Thirteen new tests,
100 related regressions and actual launcher/browser checks pass.
No user review is required now; known splits, runtime integration and
accepted full rebase remain open. Installed libraries/policy and intake
remain unchanged.

**Nov 10 17:14 continuation:** the current viewer is
`membership-reassessment-05`; all paged photos now render inline beside
original filename links. The [frozen-reference follow-through](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#frozen-reference-follow-through-and-inline-review)
reaches a two-boundary fixed point with 662 refs and no pending views.
Placement outcomes remain unchanged; known splits are not declared solved.
A pinned, isolated local SmolVLM-500M CPU observer has also been set up and
tested on six below-face crops in both orders (final
`local-cue-observer-02`: 12 calls / 307.945s; all six order checks match).
[Model disposition](plans/_archive/superseded-library/likeness_process/03_secondary_evidence.md#nov-10-local-observer-selected-for-feasibility):
coarse review assistance only, no demonstrated identity recovery gain or
automatic fusion. AI observations do not replace human labels. Installed
sandbox/Production and policy remain unchanged; no intake.
The 87-test focused suite, routine checks and actual launcher/report/browser
verification pass.

**Nov 10 own-membership and repooling implementation:** the opt-in shadow
replay now separately assesses current membership, reference fitness and
physical locks, then permits eligible members to regroup across folders.
The [implementation evidence and limits](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#own-membership-assessment-and-reassessment-pool)
record 3,290 conserved photos, 486 supported current memberships, 113
questionable unprotected memberships logically released, and 1,830 pooled
photos in 446 provisional clusters. No named singleton identities or new
qualified regroupings on this dataset. Three reference boundaries remain
incomplete; known splits are not declared solved. The current viewer is
`membership-reassessment-03`, with person-scoped view IDs, own/rival
evidence and logical-pool status. Its decisions match suffix02; no installed changes or intake.
RA2b remains the active implementation owner; no new review is required.

**Nov 10 16:42 viewer meaning correction:** "unresolved" meant no newly
qualified regrouping, not loss of the existing identity/location or a fresh
correctness confirmation. The
[report reading contract](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#reading-the-report-retained-is-not-verified)
separates retained/no regrouping, blocked HOLD, automatic grouping proposals
and recorded human intent. Suffix04 republishes suffix03's identical state
without scoring; installed photos, memberships and policy are unchanged.
Sample feedback is optional, evaluates handling rather than asserting
same/different labels, and is not a request to place 2,170 photos manually.

**Nov 10 15:45 actual reformation construction:** RA2b now builds
cross-folder proposed person/face-view/residual state from saved measurements,
not only rankings. All 3,290 photos are conserved: 283 automatic proposed
memberships, 28 explicit intent, 809 held and 2,170 unresolved. One automatic
cross-folder person hypothesis contains 63 Sabine/Draknora members; six
other cross-folder hypotheses reflect explicit intent, not automatic
recovery. The four-pass run still has three pending reference withdrawals
and is clearly `bounded-incomplete`. Ione/Dahlia/Katerina remain unresolved;
Nyxene/Anya's common intent is not an automatic recovery gain.
The [implementation and next boundary](plans/_archive/superseded-library/likeness_process/02_identity_reformation.md#nov-10-implemented-shadow-construction)
record missing general-person multi-view reconciliation, reference growth,
residual reforming, cue/owner/family/runtime integration and acceptance.
The final before/after viewer is `reformation-candidate-03`; 62 focused
tests and actual report/reverse/browser checks pass. Cached scoring retains
all rivals, matches the initial implementation on a 383-photo cohort and
brings full construction/reverse/publication to 18.109s. Zero direct
negative/uncertain co-assignment violations does not establish accuracy:
only six of 197 labelled positive pairs share a proposed person.
No installed
changes, threshold tuning, model download or intake.

**Nov 10 15:14 rebase-scope correction:** the entire reassessment/Q&A was
reread. Current full-population experiments largely reconstruct references
inside existing identity folders; they do not implement the intended
cross-folder person/appearance reformation lifecycle. Old partitions and
current holds are not the target answer. The
[numbered phase map](plans/_archive/superseded-library/likeness_process/README.md) now records all
Q&A1-40 requirements, component evidence, missing behavior, implementation
steps and exit gates without moving the original sources or creating a
second queue. RA2b's opt-in shadow reformation is the explicit next build;
runtime activation still requires RA2d acceptance, and RA2c retains full
replay/install/viewers. Same-person appearance groups, tentative associations
and distinct fictional-family links remain different outcomes. Secondary
cues must be evaluated before acceptance if face-only is inadequate.
This is a planning/ownership correction, not newly implemented regrouping.
Installed sandbox, Production, thresholds, models and intake are unchanged.

**Nov 10 returned action evaluation:** ten cases validate; nine Agree,
one Disagree, and all prior image labels are unchanged. The
[complete-member split investigation](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#returned-action-evaluation-and-complete-member-split-investigation)
checks three group pairings across 138 photos, with 227 directed member
rows and 23 representative images. Saved history confirms Ione-origin
fragments and Nyxene/Anya provisional routing. Nyxene's reference set
already includes two Anya-filed photos: intended person, appearance,
physical owner and old family suggestion must be reconciled separately.
High group similarity does not supply enough individual support for a
blanket merge. The user's Nyxene owner preference is preserved; no
installed changes, model inference, threshold changes or intake.
RA2d follow-through, not lifecycle/rebase acceptance or a new questionnaire.

**Nov 10 14:13 review clarity:** the
[recommendation-first candidate page](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#returned-candidate-feedback-distinguish-rivals-from-proposed-moves)
now distinguishes hold from move proposals, shows subgroup scores,
difference/support and policy reasons, and collects action agreement/
explanation separately from identity and exact-photo labels. Weak rivals
remain useful diagnostic controls, not implied moves. Ten returned
image-label cases load unchanged; action answers start unevaluated.
Suffix04 reuses existing numerical/context evidence without inference or
installed changes. Combined action/image evaluation binds packet/result
hashes; existing image-only feedback stays compatible. 46 targeted tests
and browser controls pass. This closes the presentation correction,
not matching accuracy, lifecycle, secondary-model or rebase acceptance.

**Nov 10 14:06 returned candidate feedback:** ten answers validate:
all ten current identities fit; six displayed outside rivals are different,
four comparisons fit both identities. All six rejected rivals were held,
not move proposals; five even score below the current identity. The page
misleadingly calls held outsiders "Suggested identity." The one displayed
move proposal is Both, supporting a split rather than wrong current
ownership. Record this as a candidate/presentation limitation, not accepted
cleanup or installed regression. Exact pairs: 18 same / 12 different.
See the [returned-feedback disposition](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#returned-candidate-feedback-distinguish-rivals-from-proposed-moves).
RA2d must separate actual moves, held rivals and split associations before
another candidate claim; no threshold relaxation, installed change or intake.

**Nov 10 connected candidate:** the
[photo-based candidate replay](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-connected-candidate-delivery-and-reconciliation-contract)
now feeds original/repaired subgroup scoring through the existing
membership-decision function without direct pair labels in scoring.
All 3,290 photos remain accounted for: two non-executable move proposals,
3,288 holds and 53 repair-affected decisions/associations, not proven fixes.
Neither move results from repair; broad cleanup is not yet demonstrated.
Ten new queries / 40 photos show current versus proposed handling, with
39 available local contexts. 103 related tests and actual browser/source/
receipt/repeat checks pass. Numerical evidence is reused across publisher
fixes rather than rescored. RA7 is a diagnostic integration seam, not
accepted full lifecycle or a completed rebase. Local VLMs remain an explicit
uninstalled option; no download/upload, threshold change, install or intake.
RA2d/RA2b/RA2c/OST4 retain the unfinished outcome requirements.

**Nov 10 appearance/family handoff:** the
[explicit member-scoped disposition layer](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-appearance-and-family-disposition-handoff)
now carries verified RA5 evidence into seven same-person appearance
candidates, two conditional separate-lookalike handoffs and one unresolved
case. Fourteen appearance hypotheses are not verified outfit groups or
whole-folder admissions. All 3,290 photos remain conserved; family types,
automatic discoveries and executable moves are zero. Viola's conflict and
residual uncertainty stay visible. Ten new tests and 22 related tests pass;
actual preview/apply/repeat/check verifies the frozen source chain without
rescoring. RA6 closes only this report-only contract. Proposed acceptance
gates await approval; unlabelled behavior, runtime integration and actual
sandbox viewer/recovery acceptance remain with RA2d/RA2b/RA2c and OST4.
No new manual full-gallery task, installed changes, downloads or intake.

**Nov 10 reconciliation implementation:** the
[four-variant full-population comparison](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-implemented-reference-repair-and-direct-association-comparison)
implements frozen reference-use repair and direct appearance associations,
not just another questionnaire. All four variants conserve 3,290 photos.
Three shadow withdrawals change 39 tentative suggestions versus the same
updated-label control; 16 human-supported association records cover nine
queries. These are not 39 proven corrections or automatic discoveries.
An earlier same/new different Viola pair is held uncertain, and Neither
retains no guessed owner. 116 tests and actual reverse/repeat/receipt
checks pass. No installed changes. RA5 is complete in bounded experimental
scope; RA2d evaluation, RA2b lifecycle, RA2c rebase/viewers and OST4
secondary cues remain open under the existing outcome map.

**Nov 10 11:47 fragment answers:** all ten validate against the exact
[fragment packet; results and disposition](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-returned-fragment-review-and-rule-disposition):
seven same-person split associations, two current-only and one Neither;
19 same / 11 different displayed pairs. Four supported targets also have
specific different-person reference exceptions. The richer Angelica/Ruby
Both answer revises its earlier identity-level rejection, with both exports
preserved. Context was helpful nine times and misleading once, but machine
scores overlap same/different pairs. Keep member-first fragment discovery,
not whole-group merges or a context identity threshold. RA2d owns exact
fixture/evaluation follow-through before RA2b/RA2c integration/rebase gates.
No new manual packet merely to reconfirm these splits, no installed changes.

**Nov 10 outcome alignment:** the
[original-step traceability checkpoint](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-outcome-checkpoint-and-original-step-traceability)
maps RA increments to OST obligations without closing them by implication.
RA4's coherent-subgroup/context experiment is delivered, not integrated rebase
behavior. Its [new review and measured result](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-coherent-fragments-and-a-bounded-non-face-diagnostic)
cover 3,290 conserved rows, 482 reference subgroups and ten comparisons
using 39 distinct photos with separate identity/pair/context answers.
Five supported prior fixtures clear subgroup qualification, neither rejected
fixture does; all 24 retain their suggested target, not a proved cleanup.
All rows remain non-executable/reconsiderable; context crops do not complete
the planned series/hair/cache work. The review has now returned; next is rule disposition/
acceptance under RA2d, accepted lifecycle integration under RA2b, and full
replay/install approval/viewer verification under RA2c. Reports alone are
not the intended outcome; no full intake or installed changes.

**Nov 10 returned general review:** all 24 candidate-07 answers validate:
22 support / two reject. The
[mixed-reference clarification](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-completed-general-review-and-mixed-reference-clarification)
preserves visual support, not preferred placement or clean references.
The [09:24 fragmentation clarification](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-10-same-person-fragments-versus-preferred-placement)
adds that current cast identity and outside suggested identity may both
represent the intended person. Quinn/Drakness and Xena/Drakniss are explicit
examples; additional associations and spelling limits stay in the plan.
The answers remain valid, but 22 supports are not 22 misplaced photos.
Occasional 30-40-image coverage is authorized; next review distinguishes
current/target/both/neither compatibility and individual reference exceptions.
Zoe Mallory, Viola Lujan, Ruby Vale, Xena Eden and Francesca Oakes
have user-reported mixed examples, with no exact offending photo IDs yet.
All supported proposals still fail placement qualification; both rejected proposals
are blocked too. Next compare reference coherence/member support without
blanket gate relaxation. Raw answers are preserved, not converted into pair
labels or core approvals; no installed changes or measured accuracy claim.

**Nov 10 review usability:** the
[whole-library candidate review](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#meaningful-next-reassessment-without-sorting-809-cases)
now opens as a guided 24-case comparison: queried photo, suggested identity
examples and current identity context are explicitly separated. Plain
Same/Different/Cannot-tell answers record and advance; Back/revision,
answered progress and export/import support stopping and resuming.
Technical tables and fictional drafts are optional collapsed context.
Matching decisions, thresholds, installed library and review sample are
unchanged; existing candidate-05 answer exports remain compatible.

**Nov 9 whole-library candidate:** the
[general realignment increment](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-whole-library-realignment-candidate)
now rebuilds provisional reference and member/face-view hypotheses across
all 3,290 saved photos, including non-character identities. This is opt-in
experimental pipeline code, not just another cast-answer report or an
installed matching change. Automatic targets remain tentative: none clears
all existing safeguards. A diversified 24-case window with candidate-bound
assessment export/import supports the next meaningful user reassessment,
without asking for full-library manual sorting. RA3 stops at this verified
candidate; RA2/RA2d still own acceptance before lifecycle/routing integration
and rebase installation. Secondary appearance cues, physical groups and
workflow invalidation remain separately gated. No production changes,
fresh intake, installed moves or new Review locks.

**Nov 9:** the [individual-association correction](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#nov-8-approved-individual-association-implementation)
is implemented and installed in sandbox preview11 from original verified
intake. All 3,290 photos remain: 3,270 Gallery / 20 Review, versus the
formerly installed 3,060 / 230. Group resemblance no longer owns a whole
cast Review group or automatically locks an unconfirmed non-cast identity.
Existing manual/workflow/cast safeguards remain. Final matching has zero
eligible post-continuity moves; real Overview/Review/recap checks pass,
including all Freya/Mira/Sabine thumbnails and Mira's unprotected identity.
Supported installed-receipt/Gallery CLI checks also pass. The
[human review handoff](recap/2026-11-04-1130-recap.md#nov-9---individual-association-baseline-and-human-review)
keeps unresolved identities explicit. E19 is now user-owned; T29/T30 remain
the bounded performance follow-up. No fresh intake or Production publication.

The [execution spine](plans/2026-11-05-priority-reset.md#execution-spine)
now owns the ordered LEAN -> trusted cast -> selections -> source fidelity
-> generic Females -> character art milestones. Selected task IDs have
actual source/destination transfer records; domain plans retain technical
contracts and deferred work, not parallel active queues. At that rollout,
one plan was active, 21 holding and one proposed; these are historical
counts, not the [current inventory](plans/README.md#plans).
Working instructions and generated queue follow that agreement; no whole
plan is falsely completed or archived.

Documentation/working-agreement rollout and the requested Copilot
efficiency assessment are pushed through `035221410`.
At the earlier Nov 5 18:40 checkpoint, the continuation install,
installed-run check and corrected Gallery check all pass; actual viewers and installed family/name histories are
verified. A tested empty-retired-folder reader fix resolves the first
Gallery failure without reset/intake/reinstall or receipt edits. Exact
results are in the [spine closeout](plans/2026-11-05-priority-reset.md#nov-5-1840---final-continuation-and-viewer-acceptance).
LY4/N16 and shared C12/C13/E18/L21/S30 scenario checks close for that
installed policy; the Nov 6 record below sets the revised review-feedback
order, not automatic human identity approval or M1 performance completion.
Production/FULL/shared-publication boundaries stay
protective; the later local path is selected, not moved.

## Dated decision record

Earlier state/owner/monitoring wording below is dated evidence, superseded
where noted by the current checkpoint and spine transfers.

**Nov 9 likeness-process reassessment approval:** the user's
[separate held plan](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md)
has evolved from the outfit-series theory into whole-process Q&A and a
staged evolution of the existing engine. It records identity,
reference, protection and appearance-group distinctions; face-first paired
tests, broader Vale/outlier scope and full saved-batch shadow acceptance
before publication. Performance/churn and reversible browsing remain gates.
The user now authorizes incremental work. The
[spine's RA1/RA2](plans/2026-11-05-priority-reset.md#nov-9-likeness-reassessment-increments)
owns the receipt/cache-only baseline foundation, then photo-level acceptance
cases and isolated face/member/reference variants. OST2 has an explicit
ownership transfer; the domain plan is not a second active queue.
No new intake, model download, secondary-cue analysis, directory migration
or installation follows from this first slice; preview11 remains unchanged.
RA1 is now verified: the new `bin\likeness-shadow.cmd` binds 148 identities /
2,237 photos while replaying all 2,230 original scored candidates against
21 original cast cores. All saved initial scores and recorded provisional
refinement numeric signatures match; repeat/reversed-input decisions agree.
Each trial takes 8.5-9.3 seconds with no image reads or inference. This is
initial-stage evidence, not final Gallery parity or identity acceptance.
[Exact measurements and next boundary](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#verified-first-increment-results)
remain in the owning plan; RA2 is next.
RA2 now has a
[visual baseline packet](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-next-increment-visual-baseline-review):
70 cases / 199 unique photos, current/rival references and optional
pair-label export/import. Saved final own/rival arithmetic is verified,
but no new grouping rules or independent final-decision replay ran.
RA2 remains open for small balanced human labels, leakage-safe held-out
groups, acceptance bounds and isolated member/reference trials.
The user has now completed all 371 pair answers. Four focused
[clarifications](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-completed-human-packet-and-clarification-ledger)
resolve the detected pair/chain contradictions without editing raw feedback;
uncertain judgments remain uncertain. Effective-label ingestion is delivered
in the next increment below; leakage-safe evaluation and acceptance bounds
remain open, not another full manual review or intake.
The
[inherited-core risk](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-inherited-core-risk-and-practical-success-criteria)
is now explicit: preserving an existing core is not proof it is clean.
RA2 must separate reference repair from incoming-member decisions;
reference trust, gallery placement and deliberate art selection are
distinct concerns. Production contamination is a hypothesis, not a finding.
The subsequently authorized
[source-copy audit](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-read-only-production-snapshot-cast-assertions)
verifies all 1,266 Angels/Sisters Gallery source hashes across 21 identities.
Saved prepared-reference evidence contains six human-different pairs in
Angelica's inherited core; using only her three configured anchors still
scores those members above the existing 0.4 core similarity minimum. This supports
reference/member reassessment, not blanket two/three-image truncation.
The Oct 21 snapshot and prepared-versus-original measurement limits are
recorded; live production and installed memberships remain unchanged.
The
[cleanup sequence](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-actionable-cleanup-sequence-and-fictional-associations)
now explicitly targets improved rebase outcomes, not parity alone:
tested label ingestion, bounded character-seed confirmation, separate
reference/member trials and provisional non-character groups. Appearance
support remains a measured follow-up; fictional family links are creative
associations independent of identity matching. No rule or install changed.
The
[next delivered increment](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-implemented-label-intake-and-six-character-confirmation-packet)
validates the completed human pair inputs and produces a separate
six-character confirmation packet: Angelica 12 photos plus five contrasting
Angels/Sisters at eight each. Tested label ingestion preserves uncertainty
and raw feedback; character intent is never prefilled from pair labels.
All 70 targeted tests and launcher/browser checks pass; 104 images load.
Next needs human reference-intent answers, held-out/budget gates and
isolated variants. Installed preview11 and production remain unchanged.
The [returned character confirmation](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-completed-character-reference-answers)
now validates all 52 answers: 42 references, two same/non-reference, five
different and three uncertain. It confirms both disputed Angelica members
and individual supported photos elsewhere across several characters.
Ravaelle's confirmed example currently under Draknira is an explicit
cross-character case, not an authorized move. RA2 reference/member trials,
evaluation gates and the other 15 character confirmations remain open.
The [autonomous frozen-reference increment](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-implemented-full-population-frozen-reference-trial)
now delivers a reusable full-population trial and visual results, not
another questionnaire. All 3,290 saved rows remain; 42 confirmed references,
nine cross-folder withdrawals and 149 changed strongest rivals produce
zero moves under existing gates. Mean and individual-reference scalar
profiles still overlap on the three characters with explicit negatives.
RA2a now selects per-member evidence/abstention, followed by independent
reference lifecycle and complete routing replay; appearance support remains
a measured conditional prerequisite. The 96-test suite, launcher receipts
and browser controls pass. No intake, installed reference/member changes,
new model or production publication.
The [next implemented member-outcomes increment](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md#nov-9-implemented-per-photo-outcomes-and-abstention)
closes RA2a's record/abstention construction: all 3,290 photos have independent
reference proposals, placement proposals, saved safeguards and evidence.
Ten recoveries and 34 retains reflect explicit human intent, three current
members need reassessment, and 3,243 photos hold. The 335 experimental
reference withdrawals include 318 unselected examples, not 335 proven
wrong identities or approved removals. All 112 targeted tests, reversed
population, hash receipts and browser filters/image checks pass. Evaluation
and numeric budgets transfer to RA2d before enabling new rules; lifecycle
and full routing integration remain RA2b/RA2c. Installed preview11,
Production, raw feedback and matching thresholds remain unchanged.

**Nov 8 individual-association approval:** the user authorizes the
[narrow implementation and sandbox replay](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#nov-8-approved-individual-association-implementation),
superseding the preceding analysis-only boundary. Cast resemblance no
longer consumes a whole provisional identity into cast Review under the
new draft policy. Automatic Review suggestions may be reconsidered; explicit
manual intent and existing quality/support/margin gates remain intact.
The shared library regression selector passes 1,015 tests, the final
focused suite passes 78, and isolated mutation smoke passes 19/19.
A new original-intake matching replay is underway; no new intake,
Production publication or human identity acceptance.

**Nov 8 cast Review investigation:** the
[Angelica/Freya stable-ID trace](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#nov-8-angelicafreya-review-attribution)
confirms preview3 -> preview8 adds no Review photos or changes to remaining
Review owners; 31 leave Review. However, older group-driven cast Review
associations can persist with weak per-photo matches. The earlier original
result -> preview3 replay added 47 holds while removing 83; net totals hid
that traffic. E19 now explicitly retains the cast Review association
question. No routing change or installation is approved by this analysis;
preview8 is not a resolution of the concern. Installed preview3 is unchanged.

**Nov 8 21:39 causal follow-up:** the
[saved-vector ablations](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#nov-8-causal-probes-two-distinct-candidate-bridges)
now isolate two different transitions. In first LEAN, removing only the
new Various candidate restores Freya's six as separate Models (0.5063
instead of the eight-member group's 0.5938). In preview3, removing only the
released old workflow candidate restores Fia ten / Jacinta seven as separate
Models (0.5139 / 0.4136 instead of the combined 19-member group's 0.5551).
Means, cores, other candidates and policies stay fixed in each probe.
All five full-pool baseline/reversal assertions pass. The workflow exclusion
worked for initial cores but its candidate participation **did** pull other
groups toward Angelica; the earlier core-only explanation was insufficient.
Other cast cohorts also changed, with causes still unisolated. Keep E19 and
independent complete-rebase/viewer acceptance open; no deletion, routing
change, fresh intake or install was performed for this explanation.

**Nov 8 21:57 scoring/legacy-rule review:** the
[pipeline assessment and measured 0.60 sensitivity](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#nov-8-2157-scoring-path-review-and-legacy-rule-assessment)
find group formation, cast association, Gallery admission and outlier
reconsideration enforce different contracts. Raising only the group cutoff
changes zero planner/refinement destinations because of the Model-band gap;
raising both shifts 27 Angelica holds into the same combined Model groups,
not the original separate identities. No other destinations change in this
bounded stage; final admission/publication were not rerun. Main correction
candidates are preserving provisional alternatives, revalidating automatic
Review associations and consolidating the older own-score shortcut, while
retaining frozen evidence, quality, margins and manual intent. Three
sensitivity assertions and 40 existing tests pass. Proposed behavior needs
agreement/labelled positives and negatives before implementation; E19 and
independent complete-rebase acceptance remain open. No runtime or installed
state change.

**Nov 8 extended-history correction:** the
[older receipt chronology](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#nov-8-extended-chronology-naming-and-clean-rebase-question)
shows Freya was a separate Model in Nov 2/3 and first joined Angelica
Review in Nov 4 LEAN: six members became eight and the group score crossed
the unchanged 0.55 gate. Population, centering and reference context changed
together; the planner/refinement implementations did not. The original
workflow selection has stayed out of the initial core and in Review since
preview3. All completed continuations rebuild from the original inputs and
the same empty seed catalogue, not installed generated memberships.
Lujan's surname-chain issue is separate from this earlier group association.
Freeze the input/seed/reset contract and resolve association behavior before
an independent clean-rebase acceptance; another blind full intake is not
justified. Three focused continuation tests pass. No installed state changed.

**Nov 6 review feedback:** L25 navigation/comparisons and N17/C14/E20's
complete saved-input preview now pass. `postrun-review-preview4` selects
direct-only surname inheritance and gated Angels >=0.45 / Sisters >=0.50:
Lujan 29 -> 7, Review 230 -> 199, 33 Angel Gallery arrivals, all 3,290
stable IDs conserved, zero eligible residual automatic moves. This is
**uninstalled**; current Gallery/Overview/Review still describe preview3.
Preview person/photo links use its own expandable prepared-image evidence,
not the installed roster. E19/L23 human/detector cases and remaining
bounded performance work are explicit, not falsely closed. The measured
manifest/detail/report reuse slice is tested; final latest-code report
synchronization and independent check pass, with all installed bindings
and 3,290 destinations unchanged. No full intake,
installed photo/name/policy mutation or receipt rewriting.
The [combined-preview closeout](plans/2026-11-05-priority-reset.md#nov-6---combined-preview4-and-performance-slice)
owns exact counts, tests, browser evidence, preserved refusal/retry and
remaining gates. The [pinned recap](recap/2026-11-04-1130-recap.md)
provides direct links to proposed and installed who-went-where reports.

**Nov 6 core-coverage follow-up:** E19's
[measured Noelle/Sammara comparison](plans/_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md#measured-noellesammara-core-coverage)
now provides verified exact recognizer crops and separates core coverage
from protection, averaging and human identity. A tested recap-only fix
shows final audit core references instead of stale initial seeds; both
recaps are rebuilt. No matching-engine binding or installed state changes.
Weak Various candidates need an explicit destination choice; quality
holds cannot inherit invented identities. Human labels and routing
approval remain open, not another automatic intake or forced merge.

**Nov 6 external-inventory progress:** a sealed, owner-scoped T20
improvement passes focused tests and same-owner paired measurements.
Preview5 passes independent saved-input check and exactly
matches preview4's photo, family, refinement and audit records. Both
remain uninstalled; the full read-only cast inventory independently seals
all 11,786 paths. This is not installation acceptance.
The later manifest-digest reuse changes the engine binding: preview5 is
review evidence, while separately checked preview6 matches its full photo,
family, refinement and audit records and remains uninstalled.
The [pinned recap](recap/2026-11-04-1130-recap.md) links preview6.

**Nov 6 review-search update:** L26 adds text search over the closest
identity evidence already displayed in Photo Review; the exact-owner
dropdown and routing remain unchanged. Focused JavaScript and browser checks
pass; the report-only sandbox refresh and synchronized check pass. The
installed preview3 page finds 46 Noelle photos when searching Sammara;
preview6 remains uninstalled and human identity review remains open.

**Nov 6 detector-label clarification:** the preview6 recap's 16 saved
multi-face holds now explicitly distinguish detector observations from
confirmed people counts. The saved reasons and holds remain intact; the
producer wording is corrected for new runs; detector calibration remains
open under L23/I60.
Both installed preview3 and uninstalled preview6 recaps were rebuilt and
checked; this is not detector or identity acceptance.
The [historical two cases](plans/_archive/superseded-library/2026-10-22-gallery-review-layout.md#milestone-transfer-record)
are now identified by stable ID and hash-verified in installed Review.
The saved detector model reproduces a background-region second detection
for each; this does not justify a global threshold change.

**Nov 6 preview7:** the same saved inputs and combined policy were replanned
after adding a missing likeness-producer implementation binding. Preview7
passes independent continuation and recap checks and remains uninstalled.
All photo records match preview6 except 20 reason-text substitutions;
family, refinement, audit and cast-admission objects match. The 16
multi-face Review cards use the new uncertain wording. Preview6 lacks the
new binding and is historical review evidence, not an install candidate.
Installed preview3 and its catalogue are unchanged. See the
[pinned recap](recap/2026-11-04-1130-recap.md) for the new review link.

**Nov 6 preview8:** a retained-detail refresh now refuses an edited detail
or manifest before a navigation-changing write. This makes preview7's
implementation binding stale; do not install it. The saved-input preview8
passes independent continuation and recap checks and matches preview7's
photo, family, refinement, audit and admission records. It remains
uninstalled. The [pinned recap](recap/2026-11-04-1130-recap.md) links the
current review and records the comparison; human acceptance remains open.

**Nov 6 bounded performance follow-up:** recap continuity counts now
aggregate once rather than scan all photos per identity. Both actual
recaps were byte-identical at that optimization; isolated section timings improve by about
0.12 seconds, not a full-run speedup. The five-photo generation probe now
also records process memory and repeatable output hashes. T29/T30 and the
remaining T20-T22 work stay open; no proof or recovery guard was weakened.

**Nov 5 22:37 review correction:** current placements/catalogue still match
the final applied run, but Overview predates the retained-reader fix and
contained obsolete crop diagnostics. Supported report-only refresh and
synchronized check now pass; rebuilt Overview loads all 1,229 images with
zero broken/stale errors, and full Draknara review shows all 93 photos.
A normal Gallery check had not rebuilt the HTML. Overview's
nine-photo limit is intentional; Photo review has the full cohort.
The user corrects cast intent to both Sisters and Angels, with Sisters
slightly harder. Spine C14 owns the gated saved-input preview: first the
common >=0.50 baseline, then Angels >=0.45 versus Sisters >=0.50 under
delegated decision authority, keeping >=0.10 margin and other gates.
Neither policy nor installed receipts changed. Decision: the installed
baseline is consistent and ready for manual review, not a full clean
intake; it still reflects the old Sisters-only admission policy.
The [23:20 closeout](plans/2026-11-05-priority-reset.md#nov-5-2320---report-repair-and-review-gono-go)
supersedes the stale-page qualification with actual repaired-page evidence.

**Nov 5 18:54 collaboration implementation:** the user authorizes
independent improvements while away. PR6 delivers three repository-local
on-demand procedures and narrowly tested customization-prose quality
selection; primary E19 focus and all human/Production gates remain.
The [adoption record](audits/2026-11-05-copilot-efficiency/proposal.md#adopted-nov-5-under-pr6)
distinguishes actual validation from unmeasured host-discovery/credit
benefits. No model changes, automatic hooks, new dependencies or broad
always-on safeguard removal. D4 and residual D23 proposals remain holding.

**Nov 5 16:35 autonomous safe-work decisions:** current acceptance tasks now
name remaining evidence instead of asking to rebuild delivered code or
repeat intake. LY4 produces shared final-run evidence; naming/cast/engine/
gallery/storage owners retain their exact scenario and human gates.
Protected FULL recovery is separate, not a backup added to disposable LEAN.
Under delegated planning authority select
`C:\Sovereign-Territories\sovereign-territories` as this machine's later
local target. Workspace direction is female-first/generic-first with named
jobs on demand; Males/experimental drafts stay deferred and curated/manual
files need an explicit migration map. See the
[reconciliation](plans/2026-11-05-priority-reset.md#nov-5-1635-current-milestone-task-reconciliation).
No runtime, path, config, library or installed workspace changed; no new
final verification result is claimed.

**Nov 5 16:10 publication checkpoint:** user chooses to wait on optimization
coding rather than create an isolated development copy; publish the existing
tested implementation/plans after hygiene, without changing active runtime
bytes. Derivatives finish at 16:09:59 in 54m29s and detail refresh starts;
installation, final checks and viewers are not yet claimed complete.
The [pinned recap](recap/2026-11-04-1130-recap.md#nov-5-1610-wait-on-coding-publish-existing-checkpoint)
records counters, verification evidence and safe remaining planning work.

**Nov 5 15:59 repeated-work core:** demonstrated avoidable thrashing anywhere
in the affected pipeline is core assessment/fix scope, not just derivatives.
[Performance T30](plans/_archive/superseded-library/2026-10-28-intake-performance.md#nov-5-1559-pipeline-wide-repeated-work-core-and-execution-design)
records phase owners, coordinator/worker ownership, bounded queues,
invalidation, resource/failure contracts and paired acceptance. The extras
threshold still governs additional acceleration, not exclusion of cheap
redundant-work fixes in other phases. No runtime edits or benchmark I/O
while the active installation runs.

**Nov 5 14:59 wider planning:** the
[priority map](plans/2026-11-05-priority-reset.md#remaining-work-map-nov-5-non-archive-plan-inventory)
now inventories all 22 non-archive plans and separates current cast
acceptance/selections from source-faithful prompts, generic workspaces,
representative end-to-end art and later automation/tooling/game tracks.
User decides Production cutover is not a blocker for returning to supported
prompt/art work with verified sandbox source bindings after cast review/
selection. Comparison and any Production publication still require their
own gates. PR1's item-level closure/ownership transfers remain open; no
whole-plan archival or implementation acceptance inferred.

**Spelling scope clarified:** the user wants meaningful checked-out naming
and useful older documentation to read consistently correctly; old Git
history is acceptable. Archive location alone is not an exemption.
[Spelling SP1b/SP2](plans/2026-11-02-sovereign-spelling-rename.md#nov-5-clarification-correct-the-visible-project-not-git-history)
now owns this scope, with explicit handling of preserved raw quotations,
path/hash-bound evidence and any verified obsolete-document retirement.
At that checkpoint the local target was undecided; the 16:35 delegated
choice above settles it. No spelling migration has run.

**Nov 5 14:41 pre-new-PC scope:** user chooses the core-conditional bundle
and measured stopping rule. Capture this PC's paired baseline before runtime
optimization/path migration; prioritize inventory reuse, person-owned
derivatives/details and cross-page history reuse. Conditional extras need
a remaining phase of at least 10 minutes and demonstrated savings of at
least 20% and 2 minutes, with unchanged outputs/checks. See
[performance T29 and the decision](plans/_archive/superseded-library/2026-10-28-intake-performance.md#nov-5-1441-bounded-pre-new-pc-benchmark-bundle)
for exact evidence/stop rules. Basic PC setup need not wait for every extra;
rename/clone and active-run boundaries remain unchanged. No benchmark or
runtime modification occurred in this planning exchange.

**Nov 5 14:25 planning lane:** approved downstream performance work is now
recorded with historical timings, effort/risk, ownership and acceptance in
[performance T20-T28](plans/_archive/superseded-library/2026-10-28-intake-performance.md#nov-5-approved-downstream-parallelism-and-bounded-speed-work).
First investigate redundant external inventory work, then person-owned
derivatives/details and report image/history work. New-machine intake worker
tuning is separate; publication remains ordered. No runtime changes while
installation is active. The five active feedback notes are fully mapped and
individually filed with original bytes/hash verification; their tasks and
decisions remain open in the [source ledger](plans/README.md#nov-5-active-feedback-reconciliation).
No whole-plan archive or broad consolidation is claimed.

**Current authorization supersedes the earlier matching-only limits below:**
at 13:19 the user authorized verified `postrun-lean-preview3` through install,
installed-run and gallery checks, then Gallery/Overview/Review verification.
The existing visible task is left running for the user to monitor. This is
an active install/check checkpoint, not a completion claim or human acceptance.
Production, shared selections, directory names and runtime bindings are
unchanged by the documentation pass.

**Nov 5 matching preview verified:** `postrun-lean-preview3` completed
report-only recovery and stopped before installation. The recap now follows
the original sibling run's hash-bound source overlay instead of expecting
a copied overlay. All 50 focused tests and hygiene pass; actual continuation
and recap checks verify the saved preview and current report. Counts:
3,290 photos, 230 Review, 195 new identities, 139 emptied. These are preview
results only; human placement/scenario acceptance and installation remain
separate gates. The installed library is unchanged.

**Nov 5 second pickup guard:** the user reported the matching preview's
10m10s failure on inconsistent cast evidence. Final-membership release
flags now update their policy decision/reason consistently, retaining the
original seed evidence; strict route validation remains. All 108 focused
tests pass. No valid new preview or installation is claimed; failed run
artifacts remain, and the terminal has not been restarted for this fix.

**Nov 5 priority decisions:** LEAN readiness is bounded by correctness and
measured major bottlenecks; routine LEAN processing does not waive Production
protection. Human acceptance includes both Sister/Angel Galleries and their
Review queues, then selection review. Snapshot promotion versus Production
rebase stays undecided until afterward. Correct spelling in place after the
running job is settled, before the new-machine clone. Re-review updated
manual prompt fidelity with user oversight; generic Females comes first,
then full cast workflow/lower-stage coverage and representative animation/
video acceptance. The user monitors the terminal; leave it alone until asked.
These are sequencing decisions, not runtime or workspace changes.

**Nov 5 visible pickup:** the user authorized matching-only terminal
execution. Its first actual attempt stopped before installation on a
raw-Facebook-name versus normalized-photo-ID continuity mismatch; the
reported Angelica photo is present and hash-matches the original prepared
output. The guard now reuses the matching ID resolver, without bypassing
missing/unknown input checks. All 72 targeted regressions pass; read-only
real-sandbox inventory verifies 3,290 photos. Keep failed preview evidence;
the separately named retry remains matching-only. No installation authorized.

**Nov 5 final pickup preflight:** full terminal output is available with
`--verbose`; timing references distinguish Nov 5 LEAN from Nov 3 and respect
the requested stop boundary. Completed-preview resume cannot slip into
installation. Overview collection/evidence now reuse verification within
one fully sealed operation; broader cross-page history sharing remains L18,
not an untested cache. The [pickup gates](art/likeness.md#pickup-acceptance-gates)
cover all approved scenarios. Focused validation passed 110 tests with one
symlink-privilege skip; real launcher dry-run created no target. No actual
matching, installation, reset or intake ran. Next is the visible-terminal
walkthrough, then separate matching-preview authorization.

**Nov 5 post-run implementation:** approved family thresholds, Sisters
Gallery admission and workflow-photo resets are implemented with
audit-aligned refinement. Sandbox disposable LEAN now creates no backup or
transaction rollback; a separately named continuation references original
prepared pixels/measurements and restarts at matching. Duplicate staging
hashes/content seals and repeated space-tree walks are reduced; FULL remains
protective. The [runbook](art/likeness.md#saved-input-lean-continuation-sandbox-only)
owns the commands and exact contract. Only inventory previews and synthetic
tests have run: the installed baseline, Production and shared selections are
unchanged. Actual saved-measurement preview, viewer/placement acceptance and
new runtime measurements still need authorization. Protected priority notes
remain in place for the later discussion; no broad plan reorder.
Validation: 54 library modules / 954 tests (one symlink-privilege skip),
94 final focused checks, isolated validator 19/19 and routine hygiene/data
checks pass. No end-to-end rerun or new speed measurement is claimed.

**Nov 5 09:44 no re-run:** refinement now includes an audit-recipe-aligned
bounded membership pass before protection, with retained cast coverage,
independent-support/lock/quality holds and post-continuity installation guards
(engine E18). Saved-run scenario acceptance and the other approved N16,
C12/C13, E19 and L23 changes remain open. No sandbox inputs, policies,
receipts or viewers were rewritten. Prepared bytes and cached measurements
remain available, so a later verified matching-only preview can skip intake;
the existing applied disposable run cannot be undone/replanned in place.
The [pinned recap](recap/2026-11-04-1130-recap.md#nov-5-0944-prepared-input-reuse-no-re-run-authorized)
records the exact reuse boundary and remaining gates. User review continues;
do not start reset, matching replay or intake without a later go-ahead.

**Nov 5 09:36 approvals:** family direct >=0.40 / secondary >0.35
(naming N16); Sisters auto-admission >=0.50 plus >=0.10 rival margin (cast
C12); cast workflow-photo exclusion/reset and manual-protection exception
(C13). These are approved next-run implementation rules, not applied changes.
Engine E18/E19 owns the 35 flagged final-audit follow-ups and Briar
Cruz/Sammara discrepancy; gallery L23 owns misleading moved-source warnings.
The reported Jade Pryce photo is present and hash-verified in final Review.
No new intake until tested implementation and saved-evidence previews.
The pinned recap's next-rebase section gives the 6-7 hour processing forecast
(reserve 7-8 hours on this machine), dependencies and unchanged Production gate.

**Nov 5 09:08 policy review (superseded by approvals above):** the user asks to tighten broad family links,
revisit cast auto-accept and allow all/scoped workflow-photo resets during
full rebase. [Naming N16](plans/_archive/superseded-library/2026-10-22-identity-family-naming.md#nov-5-tracing-broad-families-before-tuning)
records all 31 Lujan paths and threshold sensitivity;
[cast C12/C13](plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md#nov-5-cast-auto-join-and-workflow-selection-review)
records Review admission and workflow reset evidence. Cast auto-join is
currently disabled, not just high-threshold. Five low-score cast selections
are retained despite already being excluded from scoring cores. Proposed
defaults are review-only; thresholds/selections and Production are unchanged.

**Nov 5 final overnight checkpoint:** `fresh-20261104-lean2` is installed;
installed-run, recap and reports-only checks pass, and Gallery/Overview/Review
load in the browser. The full gallery scan completed but returned exit 1:
137 unreproducible head crops plus six unavailable framings for three
inputs (two faces below the 60-pixel minimum, one undetected);
zero collisions, renames or derivatives pending. LY4/N15
remain open, not full acceptance. Do not reset/start another intake to fix
these quality holds. Working is 29.53 GiB (37.5% smaller); disposable rollback
is retired and baseline-backup bytes are zero. Timings, exact commands,
remaining hotspots and the new-machine resume baseline are at the top of
the [pinned recap](recap/2026-11-04-1130-recap.md).

**Nov 4 11:30 LEAN trim and machine hand-off:** measured where the rebase
spends time and space ([layout LY14](plans/_archive/superseded-library/2026-11-02-library-layout.md)).
Denoise and tone were never auto-selected and occupied about 8.5 GiB of
historical comparison outputs; LEAN no longer renders them (LY14a; FULL still
does). The earlier 55% CPU attribution was overstated: variant timers include
deferred pipeline work, not isolated filter CPU. The
rebase apply prints per-phase timings. 944x1104 derivatives cost about 54 min
and 7.2 GB per full apply; capping them to core/protected/workflow photos is an
open user decision (LY14). The last re-run on this machine is a fresh LEAN run
from Production (replacing the undo/replan route below) so the trim applies.
The main README gains a new-machine setup section. Recap:
[2026-11-04 11:30](recap/2026-11-04-1130-recap.md). 12:30: a full reset plus
fresh run is the chosen test, and the reset removes the old 23 GB run (approved).
`bin\rebase-flow.cmd` runs the whole sequence with live progress, step and phase
timings, an ETA and space after each step (LY14b), in
`tmp\session-logs\rebase-flow\RUN\flow.md`.

**Nov 4 measured result and duplicate finding:** the fresh LEAN run is
installed, report recovery succeeded and the installed-run check passes.
Final gallery checking found six held name collisions; its already-failing
read-only scan was stopped, not accepted as a pass. Intake took 181 min
for 3,517 outcomes; derivatives and detail refresh took 120 and 80 min.
Working grew 42.08 -> 47.29 GiB despite run state falling 23.06 -> 20.75 GiB:
the larger derivative-bearing baseline backup and active trees offset LEAN.
The user's re-added Various photos expose a real gap: 227 extra byte-identical
inputs, including 209 ordinarily routed under distinct IDs. Their raw bytes
do not explain the whole increase; repeated preparation and installed sets
still waste work and can inflate matching evidence. LY14c owns early
exact-content aliasing before another full intake. Ranked proposals and cons
remain in layout LY14 and performance T17/T18; no detection skips, source
deletion or storage redesign was silently authorized. See the pinned recap
above for measured totals and the unchanged run/resume command.

**Nov 4 22:02 authorization:** fix early exact-content aliases and bounded
verification reuse, then completely reset from Production again as
`fresh-20261104-lean2`. Explicit `--recovery-mode disposable` skips pre-intake
derivatives and the full baseline backup, retaining transaction rollback
until verified publication and retiring it afterward. Sandbox/LEAN only;
FULL/Production remain protective, reports and image-quality guards remain,
and FAST remains deferred. LY14c/LY14d/LY14e prerequisites now pass; N15/LY4
still own fresh-run acceptance. Keep core-only cast protection and eligible
non-core releases. The pinned recap now owns the updated commands.
The fixes are published as `335988add`; the fresh flow started at 22:25
with reset active. Use its live flow recap for current phase/counts; do not
mistake launch for completed acceptance.
The first reset stopped safely after 3m27s on active-path conflicts; no
new intake began. Inspecting the supported preview before resolving it.
The preview isolated one changed 75-byte name-history sidecar (LY14f).
Known gallery `z_*.txt` history now preserves both versions through the
verified reset metadata bundle; unknown/image conflicts still block.
The reproducer and all 40 reset/flow tests pass; fresh reset will resume.
Published as `7fa5198ea`; reset retry finished in 4m51s at 22:42,
Working 5.21 GiB. Actual intake starts with 3,290 distinct hashes/rows
and four workers, no pre-intake derivative generation or baseline snapshot.
Nov 5 01:27: intake verified all 3,290 outcomes in 2h44m32s, with zero
denoise/tone variants; matching is active. Working is 17.26 GiB before
installation, with zero backup/processing bytes. Final sizes and automated
acceptance remain pending; the pinned recap records one distinct-original
pair converging to identical selected composition bytes.

**Nov 4 family naming decided and built:** score-band family trees. A new or
renamed non-cast identity joins the family of its closest cast member when that
score is yellow (0.30) or better, otherwise of its closest peer identity at
yellow or better, and takes that family's surname. Each Angel/Sister's family
surname is the surname of their recorded original person name, so Angelica
stays Vale. Surnames are exclusive: one surname, one family. Angels/Sisters claim
theirs first, then the oldest; unrelated holders keep their first name and get a
fresh unused surname. Without a recorded surname, the tree adopts the oldest member's
surname upward. The policy key is `familyNaming`. It runs inside the clean-rebase
plan, records `names`/`family` in the catalogue, carries `z_` name history
forward, and shows a Families section in the recap. Production self-heals on its
next rebase, with no hand edits. The earlier undo/replan command is superseded
by the fresh `fresh-20261104-lean` sequence above
([naming N15](plans/_archive/superseded-library/2026-10-22-identity-family-naming.md)). Speed/space
feedback (cap 944x1104 derivatives to core/protected photos; measure
bottlenecks first) is
[layout LY14](plans/_archive/superseded-library/2026-11-02-library-layout.md). Recap:
[2026-11-04 10:30](recap/2026-11-04-1030-recap.md).

**Nov 4 clean core-trial rebase installed:** sandbox reset from Production and
rebased as `fresh-20261103-core` (core seeds, recorded core protection,
refinement, final audit). All 2,814 outcomes applied (309 min apply); the
post-install check passes. 153 photos left Angels/Sisters, 64 cast gains wait in
cast Review, Drakness -> Nyxene 4; refinement made 9 moves and refused one
merge; the audit flags about 26 cast members scoring higher against clusters
formed from their own released photos (engine E16 decision) and one demotion
by refinement (E17). Recap and review list:
[2026-11-04 recap](recap/2026-11-04-0230-recap.md).

**Nov 3 14:17 bounded refinement:** the user asks for automatic refinement
applied in place after rebase routing, including identity merges as
membership evolves. Implemented as engine E15 inside the plan before naming
(frozen cores per pass, existing route/merge gates, cast gains to cast Review
only, protected/locked/rejected photos frozen, four-pass limit, oscillation
reporting); the final audit runs after it and reports what remains. The
library suite (409 tests) passes. A reset preflight now detects held folders
before staging; the first reset attempt rolled back cleanly on an Explorer
directory handle, released by restarting Explorer.

**Nov 3 12:46 source-rehearsal continuation:** the user selects naming,
core-protection, final-membership audit and recap feedback prerequisites, then
a new clean sandbox copied from current Production rather than last run's
output ([layout LY10](plans/_archive/superseded-library/2026-11-02-library-layout.md)).
The approved core trial is explicit run-local policy, not changed ordinary
defaults. Both whole-identity retention gates now permit eligible releases in
that mode while preserving photo locks, anchors, workflow choices and rejects.
Complete protected-Prospect merges require verified oldest-original continuity.
The final audit records own-versus-rival evidence and follow-up candidates
after the E15 refinement pass (14:17 above). Shared gallery report-state
publication and compact reset-history preservation are implemented; prior run
JSON is historical evidence only, not new matching seeds. Focused code tests
are passing; full preparation/recovery and schema gates are still running.
The current reset is read-only preview; no new intake/install has started.

**Nov 3 10:50/12:12 review update:** automatic rebase core protection and its
persistent per-photo record are approved; category trial values live in the
[cast decision table](plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md#nov-3-cast-feedback-after-the-fresh-sandbox-rebase).
Models/Prospects follow higher automatic-protection minima; Potentials receive
no automatic locks. Valid Prospect merges retain the oldest original name;
non-character identities require first and last names (naming N14). Final
own-versus-rival audit and bounded recomparison are engine E14/E15, not an
assumed existing cascade. The full fresh-rebase recap feedback is preserved in
[gallery L21-L24](plans/_archive/superseded-library/2026-10-22-gallery-review-layout.md#nov-3-fresh-rebase-recap-feedback)
with every request mapped to its owner. Rank-prefixed source filenames remain
an idea, not an approved rename. The content-ID filename slice of LY12 is
implemented and recovery-tested; report-state integration remains open.
Core auto-protection and recap UI changes are planned, not applied to the
current installed baseline. No new full intake or spelling migration started.

**Nov 3 first review decisions (extended by the update above):** cast gains held in Review are right for now;
later, high-confidence cast matches auto-join and only questionable ones go to
Review ([cast C12](plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md)). Protect
only each Angel/Sister's core (trial 0.40, to tune) so that non-core photos are
re-matched, including to another cast member (C11). Today all-seeds mode, catalog
protection of 20 of 21 cast identities and a 0.30 core keep every cast photo; 29
of 1,266 cast photos score higher against another cast member (four Drakness ->
Nyxene). Non-standard `Various\gallery` names get a stable ID and Various naming
([layout LY12](plans/_archive/superseded-library/2026-11-02-library-layout.md)). `Prospects\Camaris` is a
retired face ("Camaris Bloom", replaced Oct 19) whose folder kept the cast name:
a collision guard is LY13.

**Nov 2 evening current direction (supersedes the paragraphs below):** the
[library layout](plans/_archive/superseded-library/2026-11-02-library-layout.md) LY2/LY3/LY5/LY7 are done
(person folders keep only `gallery`, `review`, `944x1104`; processing history
in `_processing`; Artists left out of the sandbox). The fresh sandbox
`fresh-20261102` was reset from production and its intake completed
(T6 per-image recovery proven live across two resumes). Apply attempt 3 (all
moves and renames applied, `--preserve-legacy-derivatives`) completed Nov 3
04:49: 2,814 photos, 792 moved, 749 renamed, 118 in Review, 68 new
identities ([Nov 3 recap](recap/2026-11-03-0500-recap.md)); attempts 1-2
were interrupted and kept as evidence; apply speed is LY9. Decided: every
`sandbox-rebase.cmd` step now writes an automatic, repeatable recap
(`Working\_reports\library\rebase-recap\index.html`: moves, renames, Review,
cast gains/losses, new identities by surname and nearest cast member, run
comparison), with look-alike picks and expected placements kept in
`rebase-expectations.json` beside Working; cast matches stay in Review this run
and tuning follows the user's review (LY11), then a core-seed comparison
(LY10). Spelling "Soverign" -> "Sovereign" is planned, holding
([SP1-SP7](plans/2026-11-02-sovereign-spelling-rename.md)).

**Nov 2 earlier direction:** the user
accepted the [library layout](plans/_archive/superseded-library/2026-11-02-library-layout.md) decisions:
person folders keep only `gallery`, `review` and one `944x1104` folder;
processing history moves to `_processing\<domain>\<set-key>`; install moves
instead of copying; LEAN keeps no unselected alternatives. Next is LY2/LY3
code, then a clean sandbox reset and in-sandbox LEAN rebase timed with Acronis
off; no full intake on the old layout, and `tmp\r4` no longer exists. A full
SHA-256 audit retired 14.3 GB of redundant production `_archive`/`_backup`
copies with receipt and a verified metadata ZIP (production now 10.9 GB);
unique pre-crop originals and the newest backup are kept.

**Nov 2 post-reboot safety override:** the user reported a complete OS hang.
Windows ESENT events confirm severe C: system-write stalls, up to 602 seconds;
physical SSD failure is not yet established. All cleanup/replay work remains
paused pending storage-health review. Sandbox retirement completed before
reboot; old C: replay deletion was interrupted mid-first-child and must be
reconciled, not blindly rerun. Detailed hardware counters were permission
denied. The [Nov 2 incident handoff](recap/2026-11-02-0830-recap.md#post-reboot-safety-override---system-io-incident)
supersedes the ordinary resume instructions below. Follow-up: with Acronis
protection/backup off, deleting all of `tmp\r4` (including corrected `n`)
took 210 s, freed 262 GB and logged no stalls, pointing at Acronis rather
than SSD failure. S27 now needs a new replay designed under S32.

**Nov 2 paused for ComfyUI:** corrected isolated `tmp\r4\n` completed
installation, backup, ordinary recovery and report-only rebuilding. All
3,072 photo roles, 2,793 routes and 273 name/history summaries match.
Independent installed cast/name audit and actual recovered People/Artist
Overview/Review/history/detail browser checks pass. At the user's request,
the final read-only audit and owned check/watch jobs were stopped to free
memory; ComfyUI was untouched. Final exit-zero verification/publication and
S27 remain unaccepted; receipt `complete` is not that proof. Resume with
`--out "C:\Soverign-Territories\soverign-territories\tmp\r4\n" --check`,
not another full intake. The [Nov 2 handoff](recap/2026-11-02-0830-recap.md)
owns exact commands, proofs, limitations and remaining work. No new pruning.
The later explicit cleanup request supersedes that no-pruning inventory state:
abandoned sandbox staging and incomplete r21 are now removed with exact
survivor/metadata proof; the old failed replay's image-tree children are being
retired separately. Corrected `tmp\r4\n`, FULL comparison, sole sandbox backup,
active galleries and installed `gallery_intake` remain protected. The
[storage plan](plans/_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#nov-2-explicit-cleanup-authorization-and-installed-history-boundary)
owns cleanup accounting and remaining S24/S25 lifecycle gaps. Heavy final
verification remains paused for ComfyUI.

**Nov 1 acceptance blocker (resolved in corrected metadata, final audit pending):** recovered Overview/Review/detail and
2,793 People / 279 Artist history rows passed actual browser inspection.
The additional name/history audit correctly rejected the image-only replay:
181 installed summaries versus FULL's 273, including missing cast/Artist
history and shortened generated summaries. Setup copied original photos but
omitted original non-image identity provenance. The correction carries 261
sealed Source-overlay summaries and 265 original pre-install Working summaries,
not final FULL output fixtures. A read-only installer-rule projection reproduces
all 273 expected summary paths/hashes, and 71 focused regressions pass.
The launcher preview verified those input counts without starting models.
The existing replay is preserved and its new `--check` explicitly refuses
name/history acceptance. S27/S30 and final savings remain unaccepted until
a corrected isolated replay passes installation, metadata and recovery gates.
No plan qualifies for archival; the Nov 1 recap and plan index record why.

**Earlier Nov 1 replay:** controlled repeats proved a thread-count dependency,
not a FULL/LEAN storage difference. All 50 previously differing sources match
the frozen role hashes at four threads. The fresh supported `tmp\r4` replay
records three workers/four threads each on this 12-thread host; its complete
3,072-source preparation and all 2,793 matching routes now match the FULL
baseline exactly. Preparation took 10,946.617 seconds; matching preview
1,005.919 seconds. The full pre-install backup verified 40,108 files /
22,036,424,359 bytes. Installation and its independent check passed, followed
by actual installed People/Artist Overview, Review, history and retained-detail
browser checks with no broken images in the inspected views. The installed
full backup verified 88,717 files / 48,684,163,533 bytes; ordinary recovery
reproduced installed categories and retained lineage exactly. Restored-viewer
maintenance was interrupted; its resumed preview exposed an orchestration
defect: ordinary housekeeping proposed renames/derivative changes instead of
only rebuilding reports. Apply was stopped during preflight. The supported
replay now uses the tested `--reports-only` path. The original exact-restore
proof is kept separate from rebuilt-report hashes (64 focused tests pass),
retaining exact recovery/category/lineage and report checks. Actual recovered
browser inspection caught empty history caused by saved absolute roots.
Guarded portable history and exact 2,793/279 history-row gates are now tested
(178 focused tests pass); actual regenerated-history acceptance is pending.
It is resumed without
restarting intake or completed launcher stages. Restored viewers, the final
independent replay check and S30 remain unaccepted. Preserve failed
`tmp\r3`, active sources and the independent FULL baseline. The current
storage execution queue is S27/S30; S29/S31 lifecycle and eligible older
production retirement are verified. Human C7/N7 decisions stay separate.

The real 202-identity family preview produced 179 suggestions, 115 proposed
names and 16 same-person review holds, with no automatic changes or name/folder
collisions. These are not accepted families. Single-word cast labels supplied
no original surnames; original-name correction and naming acceptance remain
[N7/N9/N12/N13](plans/_archive/superseded-library/2026-10-22-identity-family-naming.md).

**Oct 31 late backup cleanup:** the user explicitly authorizes actual sandbox
and production backup pruning after verification. S31 now owns the legacy
content audit, exact large-library packing/recovery and explicit retirement
receipts. Keep active sources, the newest production directory snapshot and
the sole sandbox FULL snapshot. Actual synthetic current/legacy NTFS recycle,
Bin identity/content checks and Shell undelete passed. B: is exFAT, so that
guarded NTFS API cannot recycle its backups; permanent pruning is a separate
explicit operation, never a fallback. The first actual production archive
preview refused a manifest/payload mismatch; hold it pending content audit.
The completed audit verifies Oct 19 and Oct 20 exactly. Oct 14 has 2,920 missing
files and seven changed payloads and stays held; do not conceal this by rewriting
its manifest. Oct 19 now passed exact archive materialization and ordinary
recovery; its redundant directory was explicitly pruned. Independent archive
and repeat retirement checks passed after source/proof removal. Net logical
backup reduction is 611.11 MB; 11.67 GB of disposable C: recovery proofs was
removed too. The newest Oct 20 directory and sandbox FULL baseline remain.
The active queue now exposes S27/S31/
S29/S30 instead of hiding the newly requested acceptance work.

**Oct 31 evening replay blocker:** all 3,072 intake outcomes completed in
11,294.13 seconds. The exact comparison stopped before matching: 50 sources
have differing artifacts, including 27 selected natives and 17 selected
paddings. Original bytes, recipe, recommendations and outcomes agree;
selected-native differences peak at 2/255 per channel. Cause is unproven;
do not waive the gate or claim complete rebase/viewer/recovery acceptance.
No replay worker remains and the last FULL baseline is unchanged.
Next is bounded reproducibility diagnosis, then the remaining complete
replay. S29 adds actual sandbox legacy/current backup retirement and
recoverable Recycle Bin proof before production; recycling is not freed
space until final purge. S30 explicitly covers cast admissions/releases,
core/workflow retention and original-name/surname acceptance.

**Earlier Oct 31 complete-replay iteration:** fresh v23 preparation
and sandbox rebase now default to LEAN evidence without skipping processing.
Saved/interrupted modes persist and explicit FULL remains available.
Lossless bounded snapshot packing/materialization and four same-state
complete sample backups/eight archives restored exactly. Smaller omission
backups saved 65.60 MB but were materially slower, so the complete replay
uses explicit full-scope hot backups with LEAN preparation. Cold packing is
optional. Retiring only new trial snapshots/materializations reclaimed
10.48 GB; all eight archives checked independently after source removal.
A fresh isolated 3,072-input replay remains the current acceptance gate,
not yet reported as complete. Its observed mirror-publication lock now uses
the existing bounded atomic retry, with transient/permanent failure tests.
The last FULL baseline and sole independent B: backup remain unchanged.
Three older production backups include unique bytes and are held, not
deleted merely by age. First-pass visual inspection found existing composition/foot-margin issues
shared by FULL and LEAN, so storage equality is not blanket quality approval.
[S27/S28](plans/_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#oct-31-default-and-complete-replay-iteration)
own the new end-to-end gates and both preserved user requests. The older
default/no-rerun statements below are historical checkpoints.

**Oct 31 installed LEAN/history iteration:** opt-in fresh rebase publication
now shares its own native bytes for exact-equal original/variant roles and
retains differing originals. Two mixed 24-photo FULL/LEAN cohorts completed
real matching, installation/check and full backup/materialized restore,
including unchanged and genuinely processed inputs. Native/preview/selected
padding hashes and routes agree; installed bytes fell about 24-25%.
COMPACT and COLLAGE have independent preview/apply/check flows and measured
reports; COMPACT can increase file count, COLLAGE reduces it.
Recipe-aware counters, complete external wall phases and overlapping storage
scopes are reported. Timing results are mixed under concurrent load, not a
general speedup claim. Gallery/Overview/Review/history and all 48 LEAN detail
pages passed technical browser checks. Human C7/I60 remains separate.
S26 and performance T13 are delivered; S25 defaults/dependency acceptance,
S24 amplification/PRUNE and finer T17 observability remain open. FULL
compatibility stays default; no FAST implementation or generic source PRUNE.
The [owning proof](plans/_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#oct-31-installed-lean-and-history-mode-proof)
records measurements and durable evidence. Existing installed baseline,
source and backup hashes are unchanged; no full-library intake occurred.

**Earlier Oct 31 duplicate-first producer checkpoint:** preventing exact image copies
now precedes packing experiments: S25 producer reuse -> S26 installed-native
references/conditional `gallery_org` -> S24 backup amplification/retention.
The first opt-in standalone LEAN preparation slice is tested: exact-byte roles
share a file within their photo; only the recommendation is padded; FULL and
all processing choices are unchanged. Six real installed-photo sidecars went
from 62 to 46 images / 61.1 to 42.9 MB with identical recommendations,
38 native/preview role hashes and selected padding. Browser index/detail
checks passed; installed baseline/source/backup/receipt hashes are unchanged.
This sample is not a fresh-population forecast or a LEAN installed rebase.
FAST processing and on-demand alternate padding remain unimplemented;
installed original reuse was subsequently delivered above. No existing evidence was pruned. The
[owning storage plan](plans/_archive/superseded-library/2026-10-28-storage-operations-and-retention.md#oct-31-lean-producer-proof)
records the copy map, results, full user feedback and incremental gates.

**Oct 31 speed/storage implementation:** the authorized parallel lane now
has operation-local retained/derivative verification reuse with full end-of-
operation content/path/membership checks. A six-photo installed A/B produced
identical evidence/thumbnail outputs: 16.014 to 5.040 seconds and digest bytes
1,044,319,522 to 166,752,025, including final content checks; this is not a
whole-run speedup claim. Staged history no longer hashes every mirror input
twice; its complete artifact/source audit remains. S24's opt-in backup
benchmark compares directory/STORED/deflate1 creation, verification and exact
mtime/hash restore; mixed-sample compression is not an image-space win or
approval to adopt ZIP/prune. [L18](plans/_archive/superseded-library/2026-10-22-gallery-review-layout.md#oct-31-l18-implementation)
and the [backup runbook](art/original-photos.md#bounded-backup-format-benchmark-explicit-experiment)
record results and exercise boundaries. Human C7/I60 continues; S25 scope,
whole-rebase remeasurement and storage/retention decisions remain open.

The frozen-code isolated Review exercise subsequently completed in
1,621.82 s; all 2,793 records and 8,379 thumbnails match the installed
baseline exactly. Edge filters/framing, retained/face/padded/history links,
2,793 actual history rows and installed Overview passed. Catalogue,
baseline pages, backup manifest, applied receipt and cache hashes are
unchanged. The comparison is Review/history-only, not a replacement Overview.
Two focused batches ran 231 tests successfully (one symlink-privilege skip);
scoped hooks pass. No worker remains or new intake/rebase occurred.
L18 is now the sole selected slice in its reactivated plan; the generated
queue retains all broader UI work as deferred.

**Oct 31, 02:19 installed milestone:** the Various handle cleared without
reboot; authorized same-run resume preserved all 2,793 audited decisions.
The full-scale install exposed a retention receipt-size/transaction rollback
bug, now reproduced and fixed with 80 focused regressions passing.
The existing full backup was reverified and reused. The sandbox is now
published; independent installed and recovery checks passed, followed by
actual Edge Gallery/Overview/Review/history/face/prepared/padded verification.
Browser acceptance also exposed and reproduced a separate history-size
defect: the bounded fix and report-only repair passed 56 focused tests and
restored all 2,793 people traces. Automated C6/I59/T16/S15 gates are complete;
human identity/quality C7/I60 remains open. Optional Outputs/Comparison
navigation still lacks initialized reports (L19); slow repeated evidence I/O
remains measured debt (L18), not solved performance. The
[pinned handoff](recap/2026-10-30-1247-recap.md) records durable proof,
remaining review and storage-before-next-run order. No worker remains,
no new intake or Production change occurred, and manual prompt edits stay separate.

**Oct 31 outcome/speed review:** every frozen route and name-sidecar binding
was audited beyond technical publication. Angels retained 445 Gallery photos,
released 18 and now has 36 Review; Sisters retained 773, released 30 and now
has 27 Review. No new cast Gallery promotion or recorded lock/anchor/workflow
release occurred. All 21 cast name histories survive, but the installed
catalogue has no structured family/name records; family reconciliation and
original-name correction were not exercised, not implicitly accepted.
The [outcome report](plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md#oct-31-cast-routing-name-continuity-and-iteration-audit)
lists per-slot changes, name-lineage limitations and remaining gates.
The [speed analysis](plans/_archive/superseded-library/2026-10-28-intake-performance.md#oct-31-outcome-review-speed-priorities)
identifies repeated provenance reads as the P1 L18 slice before another
expensive iteration; no optimization or new image run was performed.
Human identity/quality review and storage S24/S25 remain the next boundaries.

**Oct 30, 14:28 instruction readiness:** the main Copilot entry point and
all seven specialized agents now follow canonical local-first scope, bounded
roles, focused/holding work, pinned handoffs and validated publication.
Agent model pins are unchanged; runtime availability is not claimed.
The shared selection guide no longer assumes a current agent/project,
numeric rules or tool IDs. Tooling D22 is delivered; the planning checkpoint
after installed-baseline review explicitly returns to D13's bounded content
audit and D4's separate read-only automation. Neither blocks reboot/install
or preempts storage-before-next-run. No image-runtime changes occurred.

**Oct 30, 14:05 archive correction:** both indexes and physical files are now
organized across feedback and all four documentation archive locations.
Twenty-four feedback notes are topic-grouped unchanged; 46 historical docs
are grouped by domain/topic/status or recap month, preserving prose/source
while retargeting links. Ongoing filing updates folders, indexes, references
and generated consumers together; the queue supports nested plan archives.
No active plan, image library, run stage or backup was reorganized.

**Oct 30 navigation follow-up:** archive topic indexes distinguish historical
evidence, superseded scope, completed work and incorporated raw feedback;
no historical files were relocated. The generated queue keeps focused work
visible and collapses deferred/history/card inventories, with complete
multiline summaries and named owners. Bounded read-only analysis and one
independent quality quick win may accompany the main milestone under the
[parallel-lane rules](plans/README.md#parallel-analysis-and-small-improvements).
This does not change installation, masking/erasing or storage acceptance gates.

**Oct 30 finish-first documentation decision:** four plans remain active,
fourteen are explicitly holding with reasons/resume gates, and CLI
consolidation remains proposed. Files stay in place; unfinished scopes are not
archived or cancelled. The generated queue now selects a small explicit
execution window and links to all deferred tasks. The
[plan index](plans/README.md#now-next-and-holding) owns scheduling, and the
[recap index](recap/README.md) owns the pinned post-reboot resume instructions.
Storage budget/backup retention precedes another full run; bounded quality/
statistics work follows the installed baseline. This supersedes Oct 29's
all-plans-active scheduling, not its safety/approval gates.

**Oct 30, 12:31 review disposition:** the complete updated human-feedback
note is preserved with item-by-item coverage in the
[owning intake ledger](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md#complete-source-to-plan-coverage-ledger).
Complete the existing baseline after the planned reboot/Explorer release
before changing recipes. Backup/artifact growth is a top next-round priority,
alongside measured stage statistics, coordinated nonredundant masking/cropping
and calibrated enhancement recommendations. Configurable processing profiles
are separate from storage modes; root migration remains a proposal. These
are prioritized work, not implemented fixes or approval of current quality.
No processing, cleanup, reboot or new image run is part of this reconciliation.

**Oct 29 final CI policy:** the user explicitly requested fast routine CI
with slower/full regression suites only on specific demand. PR/main CI now
runs hygiene/data checks and lightweight gate/isolation guards on 3.14;
no dependency fallback starts full image regressions. Explicit dispatch
retains full offline regressions/mutations and optional compatibility.
Targeted local testing and real-image sandbox acceptance remain required.
PR #2 merged at `3b7016a` after the passed fast CI run; the earlier full
3.14 run passed at a preceding code head. The final handoff records the tested
heads and run IDs; older-Python acceptance is not claimed.

**Oct 29 branch-closeout result:** PR #2 is merged and work continues on
`work/sandbox-rebase-acceptance`. This does not close unfinished plans.
Bounded D17 triage is recorded in [the plan index](plans/README.md): T6
recovery is implemented and tested; the newly identified T12 performance
decision review precedes S15 and the fresh sandbox rehearsal. No broad plan
moves, history rewrite, feedback cleanup, Production change or full intake is
part of branch closeout.

**Oct 29 performance/review clarification:** the paired 128-image v22 profile
is evidence, not final sign-off. Useful person framing must be assessed rather
than omitted for speed; this does not require restoring redundant padded
diagnostics. Workflow-sized padding belongs only
on the recommendation and denoise/tone alternatives. v23 now runs person
detection on no-proposal images and can select a guarded composition; actual
comparison output, profiling and visual review are now verified for the
authorized sandbox iteration. The fixed 128-image v23 pass took 974.34 s;
the unprofiled fixed 30 took 222.75 s. Fourteen guarded compositions are newly
recommended; padding falls from 539 eager outputs to 375 selected/denoise/tone
outputs. T12 records the slower throughput, exact artifact parity and retained
safety checks. All 32 review sheets were inspected; a definite inherited
nested-phone/UI miss remains under I60. This is not production-quality
acceptance. The new S15 inventory preview is 3,072 inputs; no moves or cast
decisions were evaluated.

**Oct 30 sandbox checkpoint:** tested recovery preceded the full v23 intake:
3,072 outcomes, no assessment errors, and an independent launcher check passed.
The revised core-cast preview accounts for 2,793 people separately from 279
Artist outcomes: 1,218 cast retained, 48 eligible releases and 99 Review holds.
A reproduced/tested incoming-download naming fix recognizes 352 existing
filename IDs without altering frozen sources or thresholds; 67 focused tests
passed. Recovery and the fix are pushed as `19e4f76` and `1d9d738`.
All changed-output sheets, non-retained destinations and release triples
received AI screening; all measured exact-face/source/model bindings verify.
The [cast owner](plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md#revised-v23-preview-and-first-pass-audit)
records the evidence and human review priorities. A complete 72,991-file
pre-install snapshot passed verification. Installation began at 00:54 -05:00;
its slow derivative stage exposed repeated configuration/root resolution.
A live sample and regression identified the cause; the narrow native-owner
fix passes 68 focused tests and reduces one identical real guard check from
5.602 s to 0.597 s. The first attempt was stopped before publication, all
2,868 Working input hashes/catalogue verified unchanged, and staging preserved
with a durable receipt. Apply correctly refused the old engine hashes;
supported measurement-reusing replan now rebinds the preserved preview,
without repeating intake or bypassing the guard. Compare all assignments
before retrying apply. Independent installed check and actual viewers remain
pending; [performance T16](plans/_archive/superseded-library/2026-10-28-intake-performance.md#oct-30-measured-installation-blocker)
owns the real retry measurement.

**Oct 30 install blocker:** the engine-bound retry completed all 2,793
derivative sets and retained details but exited at 08:15 -05:00 before
publication on unowned legacy cast derivatives (1,218 padded and 1,183 head).
The plan remains `preview`, `previous` is empty, and complete staging is
preserved. These old files are not proven reproducible. Guarded completed-stage
verification/reuse and explicit exact-byte legacy preservation are implemented,
regression-tested and pushed as `81325da1f`. At the user's 09:22 pause,
the measurement-reusing replan was stopped before publishing a new preview;
the completed stage remains intact, `previous` empty, and plan `preview`.
The user resumed work at 09:53 to reach human review. Supported replan
completed at 10:03:30: all 2,793 rows and frozen input/policy/catalogue bindings
are exactly unchanged. The completed-stage read-only check passed at 10:45:35
(2,793 photos, 48,792 files). Apply reverified the full backup and stage,
then rolled back at 11:46:33 when Explorer's handles on `Various/gallery`
blocked the category rename. All 2,868 Working input hashes and the source
catalogue independently verify unchanged; the plan remains `preview`.
Complete staging and file-empty rollback scaffolding are preserved. No apply
is running; Explorer still held two handles at 11:57. Release that lock before
retrying; never force-close handles or bypass integrity guards. The native
intake report is available for human image-quality feedback, but actual
installed viewers remain pending. The
[current reboot-resume recap](recap/2026-10-30-1247-recap.md) records the current blocker.
The [cast-rebase plan](plans/_archive/superseded-library/2026-10-23-cast-seeded-library-rebase.md) records the earlier pause,
not the current running state. See the
[recovery runbook](art/likeness.md#running-and-observing-a-long-rebase).

**Oct 30 remaining boundaries:** native inspection confirms two cleanup
limitations: the inherited nested-phone/UI miss and the newly reported
Angelica bottom-navigation strip. No proposal is not proof of clean pixels.
Artists remain outside general people matching; the suggested physical
Artists/Humans/Animals split and `_Intake` rename are unapproved proposals,
not changes to make during this installation. Denoise/tone remain
comparison-only pending a calibrated quality/detail-preservation selector.
No plans were falsely closed or raw feedback removed. Production and
historical Source remain outside the operation.

**Oct 29 CI cost correction:** routine PR/main checks use Python 3.14 only;
exhaustive mutations and optional 3.12/3.13 compatibility are explicit
dispatch coverage. No duplicate feature-push CI. The failed PR matrix spent
298-358 s per runtime on exhaustive mutations, then exposed three tests
depending on a locally installed cleanup recipe. Their fixtures now install
their own tiny recipe; 77 focused tests passed. The later fast CI run passed;
this is not a full-suite result for every later documentation/policy change.

**Oct 29 quality-gate decision:** routine commits retain hygiene, script
analysis and data validity, not unit/mutation suites. Push no longer repeats
checks. Deep suites run explicitly through `bin\check.cmd --deep` and in CI;
targeted tests remain required during development. Representative schema/code
checks measured 12.95 s, empty push selection 1.05 s. The CI coverage follow-up
adds branch pushes, all five omitted offline modules and a test-inventory
guard; full mutations run once, and unit regressions no longer repeat through
both manual hooks and the launcher. The consolidated launcher passed 1,125
tests locally. CLI GitHub authentication fails, but the authenticated
integration can read runs; remote matrix acceptance remains tooling D20.
Change-aware follow-up: local `validate --changed BASE` and CI share a
conservative selector. Workflow-only work no longer runs image/library
suites; shared/infrastructure dependencies expand coverage, main/manual
acceptance remains full, and isolated mutations run for schema/validator
changes or full fallback. Test launchers now scope default temporary files
under ignored repository `tmp`; the retained fixture's explicit root scratch
bug is fixed. No Git history rewrite, merge, cache/session deletion or
Production operation is part of this fix.
See the
[quality contract](guidelines/QUALITY-GATES.md) and tooling D18.

**Oct 29, overlay-first checkpoint (v22):** the prior preparation recipe
checked overlay/border proposals before person segmentation. A paired 128-image worker profile
took 524.48 s eager versus 302.50 s gated (42.3% less elapsed), avoiding 90 of
125 subject calls. All 128 recommendations and 1,569 shared image-artifact
hashes agree; 16 composition comparisons (48 artifacts) were omitted. This is
historical v22 evidence, not acceptance of suppressing useful composition.
Both fill stages and their 43 calls / 116 neural patches remain unchanged.
Two unprofiled 30-image repeats average 77.32 s versus 122.76 s eager.
Detailed substeps, input-path costs and overlapping erase/reconstruction masks
are recorded in the [performance plan](plans/_archive/superseded-library/2026-10-28-intake-performance.md).
Reconstruction currently also accepts confirmed background marks: whether to
restrict it to person overlap is discussion T8, not an implemented rule change.
No full intake or fresh sandbox rebase is running; T6 recovery is implemented,
and T12's current measured disposition now permits the intake-only sandbox
iteration, not installation or Production cutover.

**Oct 29, T6 recovery implementation:** per-image checkpoints bind the ordered
source paths and hashes, recipe, configuration receipt and every artifact.
The report staging tree persists across retries, while completed worker
artifacts are removed as their rows are safely materialized. The 74 focused
image-preparation tests and 11 temporary-storage tests pass, including changed
evidence rejection and lock reacquisition after a subprocess exit. Review's
26 tests also pass after shortening Windows temporary evidence filenames that
exceeded `MAX_PATH`. The subsequent focused launcher test environment resolves the earlier
`comfy_workflows` import failure; 216 current focused regressions and 19/19
isolated validator cases pass, including v23 selective-padding recovery and
downstream retained/staged-history compatibility.

The follow-up v22 cProfile locates 114.85 summed worker seconds in the
proposal bank and 59.30 in glyph checks, with overlapping detector times. A
bounded A/B on the same 128 sandbox inputs confirms exact glyph-output parity
and 51.3% lower glyph-only time (25.806 s to 12.573 s) from RGB-bound and
component-mask reuse; it does not measure full-intake wall time. Person
inference and LaMa fill remain the largest behavior-sensitive targets.

**Oct 29 v23 composition and padding:** no-proposal rows now run person
detection. A composition is selected only when the grown-subject mask-loss
guard passes; segmentation can still omit hair or feet, so review remains
necessary. Other composition suggestions on proposal paths remain
comparison-only. Padding is limited to the recommendation and denoise/tone
alternatives; masks and interim candidates stay native-sized. A focused v23
regression exercises selected composition and exact-retained-source padding.
The bounded rerun, actual PNG/padded-image review and measured repeat now pass
as recorded in T12. Full-run I60/C8/C9 and actual viewer acceptance remain
open; no Production cutover is implied.

**Oct 29, 08:45 historical checkpoint:** the earlier fresh intake stopped without
a receipt after 1,445 ordered outcomes; its cause is not established.
The restart was deliberately stopped for bounded profiling. T6 was still a
prerequisite at this checkpoint. No full intake was running. A fixed 30-image worker profile identifies subject
detection and masked repainting as about two-thirds of image-worker time;
original read/copy/hash work is small. One exact-integer overlay optimization
averages 2.8% less elapsed time over two A/B pairs, with identical decisions
and 408 image artifacts; 133 targeted tests pass. Earlier running statements
below are historical checkpoints, not current process status.

## Where we are

This is a historical project-area snapshot, not a current inventory or
authority for likeness processing. See the current checkpoint above and the
linked domain documents for present status.

Design and art are ahead of gameplay data. The repo has no Unity project yet.

| Area | State |
| --- | --- |
| Art pipeline | Working. `data/art/` identities + pieces + templates compile to prompts via `tools/generators/gen_prompt.py`. Core wardrobe plus six theme packs (Greek, Roman, Egyptian, Norse, Celtic, Thanksgiving). Every sister has Signature, Glamour, Elegant Casting, Staged Enchanted Evening, **The Dawn** (rising in her homeland) and **Robe** scenes, each with its own background. How to add to it: [art/tutorial-art.md](art/tutorial-art.md). |
| ComfyUI workflows | Automated prompt/workflow generation and home-workspace sync. Qwen and MiniMax are tracked; FireRed tests are local. `ST0`–`ST6` are the masters; curated workflows are never regenerated. See [the workflow model](../workflows/README.md). |
| Face likeness | Local inspection, shared reconciliation, staged actions and prepared sandbox clean-start use supported launchers. Rules/recovery: [likeness guide](art/likeness.md). Draft policy blocks production matching; real acceptance is unfinished. |
| Original photos | Prepared sandbox publication retains originals/variants and maintained derivatives. Legacy `originals`/incremental `library` cutover and selected-input acceptance remain gated. Choose the supported flow in the [photo-library runbook](art/original-photos.md#choose-the-right-flow). |
| Video | First pipeline built: `data/animation` cards (actions as `Motion:`/`Scene:` blocks with transitions) -> `gen_animation.py` -> MiniMax H3 workflow from `ST6_MiniMax_Reel` (9:16, the default) or `ST6_MiniMax_Match`. Three Drakness example clips are deployed; none rendered yet. Guide: [art/tutorial-video.md](art/tutorial-video.md). |
| Sister variants | Every sister has a **Signature Shiny** (`<slug>-scene-signature-shiny`: the Signature card with a prismatic `overrides.palette` and a glitter-sheen effects line), a **Battle** scene (war gear piece plus homeland battlefield), a **Bond** scene (first meeting with her Elder Dragon) and a **Dawn Rising** video card. First new culture pack: `themes/danish` (Snow Queen inspired) with `draknira-scene-danish`. Prompts and workflows built; none rendered yet. |
| Vision roster | 30 cards (10 Drakn sisters, 10 bound heroes, 10 Elder Dragons) plus 10 pets, all with art identities; prompts generated. |
| Gameplay cards | `data/cards/sovereign-dawn/`: 219 cards, ids `SD-001`..`SD-219`. `SD-041`+ is legacy content (Fire/Water/Earth + Neutral). |
| Validation | Routine commits check schemas/card-art links, not mutations or unit suites; push does not repeat hooks. Local/CI dependency-selected suites and explicit isolated full validation follow [QUALITY-GATES.md](guidelines/QUALITY-GATES.md). Mutations operate on a disposable copy, not live data. |
| Starter decks, packs, manifests | **Broken** (see Data debt). |
| Unity client, backend | Not started. |

## Plans and the queue

The plans, their status and what each is are listed in [plans/README.md](plans/README.md); what is open, by priority and owner (what needs you first), is [todo.md](todo.md), generated from them. This document holds only what is decided and what is still a question.

The dated decisions and run instructions that follow are preserved history;
they do not authorize a new run or override the current checkpoint.

**Oct 28 prepared-image decision:** final intake recommendations now supply
Gallery, likeness and ComfyUI; the obscured original is not preferred merely
because it is original. Keep exact originals, processing history/masks and the
exact aligned face used by SFace accessible per photo. Reconstructed pixels
remain labelled synthetic; assignment is not automatic replacement of a
protected identity anchor. Full sandbox iteration is authorized, including
non-core cast release and family regrouping under existing thresholds.
Investigate Review volume and inspect moves; do not lower thresholds to force
zero Review. Production remains separate.

**Oct 28 storage decision:** after the storage roots and writer routing are
structured, the user prefers to recreate the sandbox Working tree wholesale
from the verified Production/Source baseline rather than manually retain or
prune old sandbox reports, run outputs, backups or undo data. Sandbox recovery
copies are not required. This does not authorize deleting the sibling immutable
`Source` snapshot, Production, or active source photos that exist only in the
current Working tree. Inventory those source deltas and confirm the exact reset
boundary before applying it. The Oct 21 Source snapshot still matches all
8,842 shared Production files, but Production has 358 additions and three
removed `_junk` files, so it is not the current baseline. A hash comparison
found 89 Working-only `Various` JPEGs and 17 gallery metadata files (none in
Source); preserve the photos and carry the metadata for review before any
Working rebuild. See the [storage and retention plan](plans/_archive/superseded-library/2026-10-28-storage-operations-and-retention.md).

Storage-path migration is underway, not complete. The shared resolver rejects
unknown, overlapping, escaping, active-category-overlapping, reserved
`_archive`-overlapping, and reparse-point destinations. Reference workflows,
selected reports, likeness caches/evidence, retained action journals,
junk/retired operations and readers, and incoming duplicate checks now route
through configured roots. Likeness reports, eraser/intake-sequence benchmarks,
and overlay-review reports now also resolve configured destinations; nested
intake validation handles configured sandbox-state roots at arbitrary depth.
Focused verification passed: 74 duplicate/likeness tests, a 77-test
storage-root regression set, and seven targeted regressions for the latest
report routing. The full `bin\test.cmd` launcher passed after those changes
(339 tests across seven suites). The configuration schema/receipt contract
and full writer/reader inventory remain open. That checkpoint preceded the
Oct 29 reset recorded below; its Production baseline and read-only full-reset
preview were verified.

**Oct 29 storage configuration progress:** the versioned schema now covers
the reference ComfyUI workspace and the Production, sandbox, model-cache,
install, input/output and shared roots. Those roots have matching environment
overrides and runtime checks for absolute paths, overlap, escaping workflow
subpaths, and safe workspace names. Workflow deployment, input synchronization,
backdrop workspaces, reference execution and output browsing use the shared
resolvers; workspace configuration edits validate and publish atomically from
owner-locked staging under ignored `tmp`. Configuration receipts are now
included in full reset previews, library-backup manifests and
image-preparation manifests. Focused coverage passed for workflow
configuration (77 tests), preparation/backup (40 tests), and sandbox reset
(13 tests); the full `bin\test.cmd` launcher passed 358 tests across eight
suites.

The refreshed read-only `sandbox-reset --full` preview confirms the exact
Working target and current managed Production baseline of 9,200 files
(5,614,845,723 bytes), excluding 56,059 files (21,429,886,503 bytes) in the
configured operational roots `_actions`, `_archive`, `_backup`, `_generation`,
`_likeness`, `_reports`, `_sandbox-state` and `_tmp`. Production `_junk` and
`_retired` remain in the baseline because they hold user-dispositioned photos
and provenance. The preview found 358 Production additions, 3 removed `_junk`
files, no changed or unclassified paths, and the expected 89 Working-only
photos plus 17 metadata files to preserve. Its receipt contains both
64-character configuration hashes; reset readiness is true with no blockers.
The verified report is
`tmp\storage\full-reset-preview-protected-photo-roots-20261029.json`. S3, S10,
S12 and S13 are complete. The versioned retention ledger
automatically registers new intake/rebase runs; unregistered or incomplete
runs default to keep, only applied runs can be accepted, and only older
accepted runs can reach explicit prune approval. Pruning rechecks a complete
tree fingerprint and Working text dependencies, writes a receipt, and
refreshes regenerable intake-history pages; a report-only repair command can
close an interrupted history publication without restoring deleted run data.
The full fast suite passed 363
tests across eight suites; the latest retention/history-refresh and
auto-registration regressions passed 6 tests.
The live read-only B: retention preview found 10 unregistered runs, kept all,
and wrote nothing. After removing unnecessary tree/reference scans for
no-candidate previews, the measured preview duration fell from 162 seconds to
0.59 seconds. No existing Working run has been registered or deleted. A read-only duplicate
measurement covered 270,191 files / 146,857,778,934 bytes and found 81,028,741,928
bytes of exact duplicates; no deduplication was applied, and S11 remains open
for storage-sharing/recovery validation and B: I/O measurement. S4-S5,
remaining storage receipts and the writer/reader inventory remain open; the
Working rebuild is now verified below. `ST-v9` remains a self-contained historical
bundle; the current retention tool is scoped to the exact sandbox Working
root, so `ST-v9` remains untouched.

The Oct 29 routing follow-up now sends ComfyUI config staging through the
configured temporary root under ignored `tmp`; workflow backup writers use the
configured backup root and record source/destination paths in per-stamp
receipts. Original-photo rename maps use the configured actions root with a
receipt and legacy-read fallback. Likeness diagnostics restrict explicit
`--out` paths to the configured reports root and publish a receipt. The full
`bin\test.cmd` suite passed 363 tests; focused routing checks also passed.
These checks used temporary roots only. The configured active root still
defaults to Production.

The full-reset apply is implemented with configured-root exclusions, staged
hash verification, a receipt, an owner lock, and rollback/recovery tests.
**The clean Working reset is now installed and hash-verified.** Explorer's
hidden handles to `_reports\library` caused the two original denied swaps.
Gracefully closing its window released them. The next swap committed, then
hit Windows MAX_PATH while removing nested old backups. Reusing the backup
extended-path helper fixed cleanup; committed recovery now returns the existing
receipt without starting a second reset. Reset/staging regressions pass
28 tests.

The exact fresh baseline was 9,307 files / 5,694,510,002 bytes: 9,200 managed
Production files, all 89 sandbox-only active photos, 17 metadata files in
`_reports\reset-review-bundle`, and its receipt. Six operational roots,
including the temporary root, were empty after cleanup. This removes 260,884 old
files and 131.47 GiB of logical bytes. Source reverified all 8,845 historical
files; Production and ST-v9 remain untouched. See storage S14 for timings.

Fresh rehearsal uses new `--baseline working`, not the historical Source
default: current assigned galleries plus current Various are frozen in a
hash-bound run-local overlay. The supported dry-run counted 3,072 outcomes
(2,700 assigned inputs plus 372 additions; 75 newer-byte substitutions).
The full v21 intake is running as `fresh-r21-20261029` with three workers.
Source stays immutable. Generated reports are not input candidates; their old
volume affects recursive inventories/history verification, not the canonical
candidate enumeration. Overlay/input-copy and receipt staging now use owned
configured temporary roots; verified complete mirrors/reports can resume after
a receipt interruption. S4-S5 lifecycle/publication gaps, fresh-run validation,
matching/move/visual audits and final performance comparison remain open.

The v11 sequence is promoted as preparation recipe v17 through shared masked
reconstruction code; published v16 evidence remains readable. The new
`r17-20261028` sandbox run previews 2,741 outcomes (2,700 immutable images plus
41 additions, 74 newer-byte replacements). Intake-only preparation and its
artifact check completed: 2,294 original recommendations, 436 prepared outputs
and 11 junk candidates; no processing-error outcomes. Full visual/move audit
and installation remain pending; successful artifact verification is not
visual acceptance.
The core-cast matching preview completed; audit found and fixed quality checks
mixing original pixels with prepared-image face coordinates. A matching-only
replan using unchanged measurements/thresholds reduces Review from 158 to 89
and removes all 55 stale app-bar holds. Thirteen non-core cast photos are
released in the preview; none have moved. Remaining cleanup misses and
destination/core/family audits still gate installation and new Prime samples.
Targeted v18 proofs now remove the two missed transparent GMW logos and three
missed outlined search pills, while preserving clean photo controls. A
bottom-panel flatness guard also stops two clean portraits being cropped as
phone UI. All 186 integrated tests and a real preparation-launcher proof pass;
v17 reports remain readable. This is bounded correction evidence, not a new
all-image v18 rebuild or full cleanup acceptance. Focused visual review,
remaining residuals and assignment audits still gate the next rebuild/install.
Before starting, validation found 134 unlisted additions in immutable Source.
All 8,845 original manifest entries were byte-exact and all extra bytes appeared
in the prior intake receipt. The extras were moved without deletion to
`B:\Sovereign Territories Sandbox\_source-recovery\20261028-v17` with a hash-bound
receipt; the original manifest was unchanged and full snapshot validation passed.
This recovery is not a new identity decision or a production write.

**Oct 28 v20 targeted PiP proof:** preparation recipe v20 adds a conservative
lower-left inset detector inside a confirmed phone-reel frame. It requires a
small secondary face plus bilateral edge, top-bezel and dark-header evidence;
the mask is clipped at the detected picture boundary. A fresh eight-image
report over exact `r17-20261028` inputs detects Ruby Eden's inset at
`[88, 1579, 308, 1738]`, records outside-mask identity, and leaves the three
clean controls Haniya, Draknora and Odette pixel-identical. Full-size review
shows a soft synthetic patch by Ruby's hand/field; Harlow's chest patch also
remains unresolved. The current Working Ruby replacement has a different hash
and no confirmed reel frame, so this rule does not activate there. User review
must decide whether to broaden detection to non-reel phone overlays. The report
is at `B:\Sovereign Territories Sandbox\Working\_reports\ruby-pip-v20-p3\Working\_reports\preparation\ruby-pip-v20-p3\index.html`.
No full v20 preparation, rebase, install, production change or Prime submission
has run.

**Oct 27, 11:05 review pivot:** intake visual tuning is the immediate priority.
The user's Angels/Potentials review is preserved in the intake plan, with all
26 named examples mapped to border, mask, erase-order, framing and quality
checks. Compare a bounded sample plus controls before changing the recipe;
preserve the completed full-input report and leave its matching preview
uninstalled. Crop-before-erase and the app-bar leg-loss exception are under
review, not accepted defaults. Prompt migration must reconcile the manual
wording, section order and independently placed features with existing person
data, not substitute generic preservation policies as an exact migration.
The requested generic Female move into the Sovereign Females test bed and
category/person workflow paths are planned with reference/compatibility gates;
no set, installed workflow or old receipt was moved by this documentation pass.
Supported non-explicit wording remains the migration scope.

**Oct 27 naming clarification:** after intake tuning, an explicit forced
correction must replace a misassigned effective original name, not merely add
an alias. Preserve the erroneous old value only in audit/undo history.
Later family/current first/last-name changes remain separate from that corrected
original identity; stable person IDs and locked cast slots do not change merely
because a name is corrected. This decision resolves N11; implementation N12
and family acceptance remain open. No existing identity was renamed here.

**Oct 27 intake implementation:** all eight current feedback notes have been
preserved, coverage-checked and individually archived. The preparation options
table now includes unselected UI proposals and diagnostic masks; 61 focused
tests pass. A new read-only-comparison launcher publishes saved-LaMa versus
Telea/Navier-Stokes on the frozen masks: 46 selected rows, 22 compared and
24 explicit skips, with apply/check successful. Report:
`Working\_reports\eraser-compare\intake-20261027-46\index.html`.
This does not fix or accept crop ordering, false masks or framing, and does
not replace the v16 baseline or install its matching preview.

**Oct 27 erase-first iteration:** the opt-in sequence experiment now compares
all 46 frozen sources using localized erase before one guarded residual crop.
Real output inspection caught missed hair/toes despite zero segmentation loss;
composition proposals are therefore comparison-only, retaining the cleaned
full input plus padding. The corrected v2 report preserves original dimensions
for all six named hair/feet/shoes/dress/leg checks, including exact original
RGB for Angelica's feet and Camaris's bun. Selected crop mask loss is at most
0.3897%, with no large screenshot-loss exception or repeated fill loop.
Report: `Working\_reports\eraser-compare\intake-sequence-v2-20261027-46\index.html`.
Mask/border tuning and human acceptance are still open; default v16 is unchanged.

**Oct 27, 14:16 direction:** first crop must only remove confidently
subject-free borders/outside clutter on any side; do not sacrifice hair/head
to remove a pill before restoration. LaMa remains the normal eraser, with a
bounded advanced second-pass experiment for difficult cases, not repeated
unconditional repainting. Preserve pre-loss input for alternate reconstruction.
Pause at each new reviewable result. At 14:28 the user positively reviewed
the Fantasy complete-pill/icon LaMa trial, releasing that example's pause.
Next is one larger bounded sample with confirmed GMW/pill references,
hard negatives/clean controls and unchanged/denoise/tone/sharpen comparisons.
The user wants the full rebase promptly after sample confidence and review,
not immediate installation of the old preview. Reference-based detection,
advanced backend and calibrated enhancement recommendation remain open;
the accepted trial used LaMa, not a separately tested advanced model.

**Oct 27 Junk/replacement clarification:** assess usable visible faces before
matching and again on the final prepared candidate. Obvious unusable inputs/
failed restorations belong in reversible, normally hidden Junk; detector
failure or uncertainty belongs in diagnostic hold/Review. Preserve selected/
protected references and surface conflicts. Intentional accepted incoming
replacements may supersede old versions with duplicate/recovery provenance;
newer does not automatically mean better. Next rebase preview must expose
approved core thresholds and explicitly selected workflow seeds, then group/
merge/family rules. Full sandbox verification and original-name correction
precede production cutover; no new numeric threshold or production apply
was authorized.

**Expanded review ready:** 100 frozen inputs in two 50-row sequence reports
(`expanded-intake-20261027-1` / `-2` under `Working\_reports\eraser-compare`).
Ninety-nine usable rows compare denoise/tone/sharpen, one ineligible row
explicitly skips them; unenhanced recommendations retained. Separate
`overlay-references-20261027-1` / `-2` reports show 110 unconfirmed reference
proposals, not automatic GMW labels. All four apply/check workflows passed;
full normal validation passed 940 tests/30 suites, plus focused final
regressions. These original reports remain historical evidence.

**Oct 27, 15:40 follow-up implemented:** the user authorized updating and
rerunning all 100 after the first feedback, replacing the single-example
pause. The corrected report names the recommendation third, with explicit
status and lineage. Synthetic pill reconstruction now retains guarded cleanup
and feeds its composition proposal and enhancement comparisons; it is only a
review recommendation, never original/core likeness evidence. The same 100
were reprocessed; the final responsive review pages are
`Working\_reports\eraser-compare\expanded-intake-v3-20261027-1\index.html`
and `expanded-intake-v3-20261027-2\index.html`. The v3 pages reuse exact verified
v2 rerendered images, correcting heading overflow without another model run.
All runs check; four integrated head results pass cumulative outside-mask
preservation, 99 rows have correctly sourced enhancements, one skips, and no
detector errors or missing image assets were found. First-crop/UI-margin
tuning and remaining overlay coverage are still open (I49/I41); Junk,
replacement and quality-ranking gates are not implemented by this rerun.
Pause for review of the revised sample; no full rebase or production apply.

**Oct 27, 16:29 review correction:** the previous first-Angelica result is
not accepted. The initial crop retained app panels; composition was unselected
and enhancements therefore used reconstruction, not composed output. I48 was
closed prematurely and is reopened. The new single-source review is
`Working\_reports\eraser-compare\angelica-flow-v7-20261027\index.html`.
Paired observed picture boundaries now remove external UI while retaining
the complete pill for fill. Whole caption/icon envelopes fix residual text,
bookmark strokes and the back arrow exposed by enlarged inspection.
Selected `head-overlay-composition` now consumes reconstruction and feeds all
three enhancements; final geometry is 1080x1690, retaining the observed picture.
Every stage and enlarged upper/lower recommendation regions were inspected,
not just lineage tests. Synthetic handbag/background quality still needs user
acceptance. Pause at I50; I48/I49 and broader intake calibration remain open.
No new 100-image run or library installation followed this correction.

**Oct 27, 17:24:** the user approved the Angelica v7 result, including its
synthetic handbag/hand area. One dense-screenshot scenario is accepted; GMW
logos and other layouts are untested with this recipe (I51).

**Oct 27, night (I52/I53):** overlay handling is a data-driven pattern
library (`tools/art/intake_library/overlay_profiles.json` plus `overlays.py`):
phone-reel frames, corner text and caption blocks, sparkles, letterbox bars,
tilted stickers (polygon masks), viewer corner icons, GMW badges and a
reference bank of logo crops in `overlay_references/`. The 100-image proof
`full100-v11` (`full100-v11b-20261027-1`, `full100-v11-20261027-2`) changed
only the intended rows versus v10; waiting for user review before the
recipe is promoted into intake (I54).

**Oct 25 overnight rendering integration:** Sovereign Females is running at
`127.0.0.1:8188` (ComfyUI 0.38.2, 970 node types). Request preview/prepare/check,
four bounded clothed-preservation edit graph bindings, capability/model checks,
isolated workspace staging, durable submit/run/status/reconcile and explicit
selected-output retention are implemented. Static Gallery selection exports the
same CLI request and displays scoped results; it does not directly launch a CLI.
Selected renders remain synthetic, excluded from original/core evidence, and
can feed compatible pilot jobs with verified sidecars. The combined rendering
and Photo Review regression set passed 89 tests, including timeout, deadline,
queue-order and receipt-writer interleaving cases.

The pilot explicitly uses the running clone's misspelled input root
`Sovereigh Females`; its output root is correctly `Sovereign Females`.
No configuration edit or restart was made. Four jobs from two frozen sandbox
sources were compiled/staged, with editable copies under `Reference`. All four
jobs completed sequentially at the normal queue tail and returned one output
each. Their receipt and hashes remain under
`Working\_generation\reference\overnight-edit-proof-02`; no output was promoted
to Gallery or identity/core evidence. The first cleanup output visibly removed
the source GMW mark; generative detail/pose/proportion changes still require
user review. The server had 1 running / 13 pending unrelated jobs before the
remaining samples were appended; none was cancelled, interrupted or reprioritized.
Default waits for idle; the explicitly authorized append-one option puts one
owned job at the normal tail and waits for it, without priority or interruption.
Transient GET polling failures retry within the deadline, never POSTs.
Backup-first correction changed only SaveImage
prefixes in 114 installed manual workflows; all originals were hash-verified
and all non-prefix data compared equal. Repeated preview proposes zero changes.
Generic Female and other workspaces remain untouched.

Four coordinated tracks remain separate: intake/likeness acceptance; dynamic
execution; shared data-driven `0_Edit`/Prime/Bare/template migration; Gallery GUI.

**Oct 26 outputs browser, cleanup batches and pull-back (R17-R20):** the server
queue capacity is 200 jobs; `run` refuses to submit when it would exceed it and
can pipeline with `--queue-depth`. One request is capped at 64 jobs. Gallery
selection is multi-select, can pick several recipes per stage and filter by
cleanup hint. `cleanup-batch` writes requests for intake photos flagged for
ComfyUI cleanup and never queues. Hints come only from verified/ambiguous new
preparation traces, so the sandbox has none until the R11 full preparation run.
`render-reference.cmd outputs` publishes `_generation/outputs.html` (Masthead
**Outputs**), which browses every ComfyUI output by workspace, stage, variant or
subject, with full view and a pull-manifest export. `pull` copies only the
chosen outputs to `_generation/library/<stage>/<variant>/` with a standard
name (`<name>_comfy_<variant>_<sha8>`), a 944x1104 padded copy and a sidecar.
Pulled renders are their own synthetic `pulled-render` source kind, which is
never identity/core evidence. An empty aborted preparation-run folder no longer
marks every photo `unverified`. A live sandbox pull of the Draknava `0c_Cleanup`
pilot output was verified, and repeating it is reported as `already-pulled`.
Manual `zz_shots` graphs are temporary transport proof, not the permanent prompt
architecture. The first generic Female `0c_Cleanup_Basic` is now data-driven and
generates a repository-only Qwen workflow; it was not deployed or rendered.

**Oct 26 large cleanup run (R25-R28):** `render-reference.cmd overlay-scan`
reruns intake's overlay heuristic over a raw intake mirror and maps hits to
Gallery sources by photo key (2,741 scanned, 107 overlays, 74 mapped);
`cleanup-batch --sources` turns the scan into requests. New bound recipes:
`0b Background Basic` and `0d Deluxe Pose`. The `0d` recipe reuses the "Bare"
graph's settings with a clothed re-pose prompt only; unclothed renders of
intake photos are never produced. 190/190 jobs completed unattended on Sovereign
Females in 7 h 16 min; all 74 `0c Cleanup Basic` outputs were pulled back
automatically, and the other 116 wait for your choice on the Outputs page.
The sandbox Rendering page waits on a stale Photo Review (R30).

**Oct 26 evening, light-grey studio standard (R29 decided):** every studio
prompt now asks for a plain neutral light-grey seamless backdrop
(`backgrounds/studio/grey-even` is the default; cream stays as an option), and
the 944x1104 padding is `originals.STUDIO_GREY` (190, 190, 190). New
`bin\backdrop.cmd` swapped the old cream wording, with backups, in 4,788
hand-made and installed workflows and prompts, including every `zz_Shots`
item; `--check` reports all grey. Existing padded copies change when the
rebase regenerates them. Design positions for the three-quarter Prime pose,
render-assisted identity (query only, never evidence), body edits (a design
branch, not cleanup) and staged per-person ComfyUI preparation (instead of
rendering every photo before assignment) are in the rendering plan (R31-R39).
**Oct 26, 21:48 clarification:** the three-quarter variants are approved,
including both feet grounded with one foot forward and its knee bent.
Preparation is also a character audition: independent face/physique/hair/pose
controls, not mandatory original-body preservation. Source-person identity
and rendered-character resemblance are separate reviews; generated lookalikes
can inform intentional virtual-family/casting choices, never source merges.
A hard source-likeness rejection is not the universal artistic ranking rule.
Full edit migration is P13; a bounded comparison and rendered-resemblance
review are R40-R41. These are planned, not new rendered or deployed recipes.
**Implementation continuation:** both approved poses and shared background,
enhancement and clothed full-length controls now have JSON assemblies,
reusable policy components, generated prompts and Qwen repo workflows.
Five `shared-*` recipes are wired to the Gallery/CLI and freeze their generated
prompt as a hashed compilation artifact. Runtime graph/settings transport is
still manual-Qwen; user visual acceptance remains open. Per-job
appearance changes, Prime execution and rendered-family review remain pending.
New automatic compilations now use person-first workflow/output directories:
`reference/<Person_Name>/<stage>/<family>/`, with recipe, UTC preparation
timestamp and unique batch/job IDs in each filename. Existing compiled
batches retain their old layout; the Outputs browser supports both. Internal
receipts/input staging and Gallery pull-back locations remain unchanged.
Four live shared-pose pilot renders completed and verified the new paths.
The relaxed pose is a useful candidate; grounded candidates still raise a
heel despite two prompt versions. The user explicitly accepts a lifted heel
at 23:12, so this is not a remaining acceptance blocker.
The broader `p1026` comparison has 42 jobs across 21 inspected clothed sources
and is running detached at queue depth 8 (initial check: one running, seven
pending; 34 not yet submitted). The worker refreshes both results pages after
completion and never auto-pulls these pose auditions. Photo Review and
Rendering were republished (R30 resolved); Outputs
now lists 6,968 images before the broader batch. No pose render was pulled.
Later edit variants, formal stage-input/promoted-output contracts and
Alpha/Studies recipes remain manual-migration work. Edits stay optional before
Alpha; user visual acceptance and production rollout remain gated.
The late continuation adds two correctly staged shared clothed Prime outfit
recipes under `1_Alpha/1_Prime`, preserving the old studio-pose IDs and their
frozen paths. Deluxe is a bedroom-scene family, not the grey studio poses.
`cleanup-batch --per-person N` now samples assigned original Gallery photos by
resolution and stable person ID, skipping only exact duplicate bytes.
`render-reference.cmd compare` publishes frozen source/output comparisons by
person/source or matched recipe, with incomplete states and exact lineage.
This is human review support, not automated identity/kinship inference.
Rendering and Outputs now use the same shared header/footer wrapper.
The detached `cast1027-01` worker is waiting behind existing queue work:
63 jobs across 10 Sisters and 11 Angels (cleanup and two Prime outfit views),
no auto-pull. A six-hour maximum bounded deadline now accommodates queue wait
plus large selected batches; queue and batch limits are unchanged.
Fresh intake-only preparation of all 2,741 inputs is also running under
`clean-rebase-20261027-full-intake`; first verified progress 101/2,741.
No matching, installation or production change is claimed.
The later snapshot at 05:30 UTC is 669/2,741 intake outcomes and 11/63 cast
renders completed. The original `p1026` controller stopped on a submission
preflight GET timeout; verified history recovered 15 completed / 27 compiled,
without uncertain jobs. A replacement controller waits behind the cast run
and resumes only the remaining compiled jobs. Typed preflight polling failures
now retry within the deadline; uncertain POSTs still never retry.
Four correctly themed clothed Deluxe bedroom variants are implemented, and
eight frozen samples for Draknara/Angelica wait until both render batches
complete. Their supervisor then republishes a five-batch comparison.
A separate supervisor waits for a verified, error-free intake receipt before
saving a matching preview only; no installation or cast reassignment is
scheduled. The shared generated Cleanup Basic is now the default for new
cleanup proposals, preserving older explicit manual IDs and frozen runs.
Isolated mutation validation is supported through
`bin\validate.cmd --isolated --quick`: 19/19 cases pass with the live schema
hash unchanged. The configured normal validation passed 881 tests in
29 suites including the final shared-cleanup binding. Commit/push mutation
hooks now use isolation too, avoiding live intake readers.
The older cast controller subsequently hit the same preflight issue; verified
recovery found 23 completed and 40 outstanding jobs without uncertain states.
One corrected recovery worker is active, with a verified GET-only retry
heartbeat. Rendering, Outputs, People Review and Artist reports have the new
navigation; a five-batch Comparison refresh correctly waits for active receipt
writers to finish, rather than overriding their lock.
The final queue handoff uses one detached sequencer: wait for cast (eight-hour
bound), resume the same pose receipt with a fresh six-hour execution deadline,
then run Deluxe and publish the combined comparison. Only idle controller
wrappers were replaced; no accepted GPU job was cancelled. This prevents
queue waiting from consuming pose's execution budget. All seven report
surfaces now have verified shared chrome; Comparison currently shows the four
completed pilot outputs pending the final five-batch publication.

Oct 27 continuation: all 2,741 preparation outcomes are verified with no
assessment errors. Matching preview caught a verified-original/newer-Various
duplicate-ID edge case; a narrow recovery-bound curation fix passes 47 related
tests. Subsequent naming-only continuity collisions retain current stable
labels without changing matching, and 22 missing-ID Review holds with 11
colliding filenames retain separate deterministic source-bound names.
Incomplete matching can resume with `--replan` from verified intake and
hash-keyed measurements; it never installs. The final retry saved a
**preview**: 279 Artist inputs excluded from general matching, 1,266 retained
cast photos, and 1,196 accounted non-cast inputs (1,048 non-cast gallery
destinations, 40 proposed cast Review additions, 108 Various Review holds).
The immutable manifest, overlay and live catalogue hashes remain unchanged.
Reversible installation and curation acceptance remain gated in the rebase
owner; the preview has not changed assignments.
All 63 cast, 42 pose and eight Deluxe jobs completed. The published five-batch
Comparison includes those 113 new outputs plus four pilots: **117/117
completed**, 42 sources and 39 people, verified by read-only launcher check.
Outputs indexes 7,081 images; Rendering is refreshed too. No new audition
was imported. Deluxe uses the consistent clothed bedroom theme, but Angelica's
seated output retains a top-cropped face; synthesized unseen details and
wardrobe changes remain visual-review limitations, not accepted identity.
Normal validation passes **885 tests in 29 suites**.
The downstream sequencer now holds, rather than fails, on a transient persisted
submission intent; it never advances until every prerequisite is completed.
The agreed guiding principle is now image-first staged progression: automatic
intake/likeness to gallery, explicit user stage selection/branching, and
deterministic promoted-output lineage back into Gallery by stage/recipe.

**Oct 25/26 sandbox execution:** the authorized all-input preparation run
`clean-rebase-20261025-overnight` stopped at 1,302/2,741 outcomes with a
`MemoryError` while Pillow encoded a padded PNG into an in-memory buffer.
It has no complete preparation manifest or `intake.json`; matching preview,
backup/install and fresh full-library Gallery publication were not reached.
Its partial `inputs` tree is preserved. There is no active clean-rebase process,
and the launcher refuses in-place continuation when staging exists without a
receipt; use a new run directory after re-inventory. The writer now streams
copies/hashes and PNG saves to disk and computes image differences in chunks;
`bin\validate.cmd` passed 811 tests across 29 suites after that change. This
does not prove full-run completion. The run originally counted 2,700 immutable
inputs plus 41 additional preparation inputs; 74 mapped inputs use newer
Working Various bytes with both raw versions preserved. This does not mean 41
new people. Earlier exploratory `125/86/9` counts were not reconciled and are
not combined with the saved overlay receipt. The rebase plan owns completion
and recovery.

**Oct 25 Python runtime:** the launchers already use regular 64-bit Python
3.14.3 and a working modern CPU image stack. Added direct core/intake dependency
requirements and extended Windows CI from 3.12 to 3.12/3.13/3.14, retaining the
3.12 compatibility baseline. No global interpreter, ComfyUI environment, GPU
stack or image recipe changed. Runtime setup and local-versus-CI evidence live
in the [photo-library guide](art/original-photos.md#python-runtime-and-dependencies).

**Oct 25 prepared clean-start delivery:** the existing sandbox launcher now
offers read-only inventory, intake-only prepare/check, resume into fresh-cache
matching preview, reviewed install and exact undo. All cast images are prepared
with membership retained; loose/named Various use the same planner and Artists
remain preparation-only in their domain. Exact originals/retained alternatives
follow assigned images; gallery detail has checked current/derivative/return
links. Prepared natives no longer undergo legacy screenshot cleanup again.
This bypass applies to the prepared installer, maintained derivatives and
guarded likeness crop, not every direct legacy `originals` caller.
One-to-one stable-ID decisions migrate only with verified continuity; missing,
unknown, ambiguous, stale or concurrently edited inputs hold. Existing owned
cast outputs and previous categories have checked reversible replacement.
This supersedes the integration-gap statements in earlier Oct 25 checkpoints
below. The later overnight sandbox preparation stopped during encoding as
recorded above; matching and installation remain unverified. No production
change ran; visual/threshold acceptance, optional cast release and incremental
production cutover remain gated.

**Oct 25 automatic-protection/name direction:** the user requests confidence-based
photo protection inside protected people and automatic protection of sufficiently
established identities, alongside family naming that preserves original names.
Engine E13 owns pending calibrated gates and manual opt-out semantics; family
N9/N10 owns original/current/character-name provenance and gallery presentation.
Draft `draft-2026-10-25.1` now implements independent leave-one-out protection,
persistent manual opt-out/re-enable, original/current-name provenance and
conservative direct-reference family association. Shared reconciliation applies
combined metadata patches with source checks, backup and exact undo. Galleries
show the three names and protection reasons. Thresholds remain uncalibrated
working defaults; no real matching, catalogue migration or live change has run.

**Oct 25 clean-start and studio-gallery clarification:** these are incremental
extensions to the existing pipeline, not a new rebuild mode. The next rebase
must prepare all supplied originals first, support intake-only review/resume or
full matching/assignment, and retain verified original/variant/name/override
lineage. No rebase is to run before that integration is ready. The prepared clean-start delivery above now implements the sandbox combined
flow; loss-prevention guards alone are still not migration acceptance.
Shared gallery chrome now includes a native mobile Menu and colored/versioned
studio footer. Commit/push is authorized after clean validation and day hygiene.

**Oct 25 gallery continuation:** Review has separate responsive Reference,
Identity details and Manual actions panels. The primary reference stays visible
under filters and alongside its actionable grid copy. Overview Review-count
badges open the person's Review-only filter; category-use guidance is descriptive,
not assignment or rarity policy. Tested with synthetic browser fixtures; actual
People/Artist republishing and full overview-stat parity remain open. No intake,
scores, action permissions, protection or library files changed. The
[layout plan](plans/_archive/superseded-library/2026-10-22-gallery-review-layout.md) owns remaining work.

**Oct 25 intake-detail navigation:** Review and Artist Review now share a
single preparation-evidence renderer, with a direct intake-detail entry or
an explicit all-runs comparison. The v9 read-only integration preview shows
all 12 incoming photos with 84 checked trace alternatives; sources and the
v16 manifest are unchanged. Real People/Artist republishing remains acceptance work; verified
post-assignment lineage is now implemented by the continuation above. Documentation classification and
safe CLI/refactoring work may continue during intake review; template/generation
work follows the image-processing milestone, not this GUI checkpoint.

**Oct 25 gallery-first clarification:** the target starts at a main gallery,
with separate Intake/Various and assigned-person browsing and per-image detail
reachable from each. After assignment, detail follows verified image lineage
and shows all actually retained versions, including denoise/lighting alternatives,
not discarded intake candidates or an undifferentiated list of old experiments.
The comparison bridge alone did not provide that continuity. Layout L19/L12 and
intake I21/I23 originally owned that integration; the prepared installer now supplies
verified retained-detail continuity. L19's separate Intake landing/real UAT and
L12's broader acceptance remain open. Manual-action A8 holds the future image-centred ComfyUI
execution idea pending the user's write-up. No workflow execution is authorized.

**Oct 25 run-history browser:** gallery navigation now includes **Intake runs**.
Multiple exact traces open a separate searchable run/photo browser rather than
an expanding chooser. The generator publishes it alongside People and Artist
pages; the real v9 preview covers seven runs/84 traces. History checks runs
individually beyond the continuity index's global budget, without relaxing
current-source evidence or domain rules. Invalid runs stay diagnostic/unlinked.
This is historical comparison browsing, not accepted retained-set publication.
Run pruning remains a separate explicit-policy task; nothing is deleted.

**Oct 25 documentation reconciliation:** all 21 active art documents were read
in full and classified before the new review-first daily recap. Current guides
now distinguish v16 prepared sandbox behavior, historical report recipes,
proposal-only features and the still-paused incremental/production route.
The tooling-debt D13 ledger records each disposition; unfinished acceptance is
not closed by documentation cleanup. No sources, real rebase, identities,
ComfyUI jobs or feedback notes changed.

## Earlier checkpoints (dated evidence, not current command authority)

The current delivery/acceptance boundary is above. Statements such as
"not shipped" below describe their dated checkpoint; the current guides and
owning plans resolve subsequent changes.

**Oct 24 composition clarification:** preparation should reduce excess
background and center the full visible subject, not only remove overlays.
Target sequence and storage: exact accessible original in `gallery_org` ->
safe crop/cleanup/final composition -> accepted native image in `gallery` ->
full/head/chest padded derivatives. Preserve visible limbs and head/hair in
full-body references; padding, not limb-cutting, supplies the standard canvas.
This is agreed direction, not delivered live behavior. Existing `*_org`
archiving must be reconciled before cutover. The
[photo-library runbook](art/original-photos.md#agreed-end-to-end-flow-and-current-cutover-boundary)
owns the target; intake I20 owns composition and I12/upkeep U7 the storage/
provenance cutover. No live files were changed for this clarification.

**Oct 23 current priority:** source-preserving image preparation now precedes
broad action UAT. Agreed work order: evaluate practical local cleanup and
immutable-source recovery, integrate downstream derivatives/viewers, test an
explicit configurable cast-seeded all-library rebase, then engine/incremental
acceptance and separately approved production. Exact algorithms, archive
placement, seed counts/thresholds and error/runtime targets remain undecided.
All images, including retained Angel/Sister seeds, need a preparation outcome;
that does not promise every image can be repaired or authorize ordinary
automation to strip protected cast. Whole-body matching is not implemented.
Current analysis is aligned-face YuNet/SFace. See the
[ordered work and ownership](plans/README.md#current-library-work-order-oct-23).

**Oct 23 sandbox preparation pilot delivered:** `bin\prepare-images.cmd`
now previews, creates sidecar comparisons or verifies an existing run.
Initial all-category output is sandbox `Working\_reports\preparation\intake-pilot-20261023-03\index.html`:
28 retained inputs (four/category including Angels/Sisters), control/denoise/tone
alternatives, larger per-photo pages and 84 separate padded 944x1104 examples.
Exact source bytes are retained before decoding; current bytes may already
be cropped, so raw provenance is not assumed. All active image inventories
and captured catalogue/cache/policy/history hashes remain unchanged; repeating
the run leaves all 310 report files unchanged. Focused tests and quick validation
passed including 19/19 mutation cases. User visual/quality acceptance remains.
No new model, overlay repair, automatic enhancement selection, Gallery
replacement, core reassignment or ComfyUI retargeting ran. Existing people-page
comparison integration is planned, not shipped. Already-good images should take
an explicit no-op path; rejected enhancements preserve the last accepted source
with explicit diagnostic/reason semantics, not a silent successful-cleanup fallback.
Latest user clarification: readable images with overlays or failed enhancements
continue unchanged without manual intervention; display original/enhanced and
the reason. Overlays alone are not preparation holds. New pilot code exposes
`sourceTreatment`; existing `-03` comparisons remain unchanged v2 evidence.
Normal people-page integration and automatic quality selection remain planned.
Older-original recovery can follow later, potentially in the next 400+ batch.
See the [pilot evidence and open gates](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md#pilot-delivery-evidence-oct-23).

**Oct 23 upstream geometry comparison delivered:** recipe v5 runs conservative
solid-border planning before denoise/tone, retaining exact input bytes.
New sandbox report:
`Working\_reports\preparation\incoming-geometry-20261023-v5\index.html`.
Fourteen incoming files: one border-only crop, 13 unchanged geometry, eight
separate legacy screenshot-crop proposals (never recommended or fed to filters),
64 padded views. Recommendations link original or border-only geometry, not an
unmeasured enhancement winner. Overlay reconstruction and semantic hair-safety
validation remain open; overlaid content passes through for ComfyUI, without a
manual hold. All 14 input hashes/mtimes, catalogue/seven scenario files and
5,945 active category file paths/sizes/mtimes remain unchanged; exact repeat
preserves all 222 report files. All local links and padded dimensions verified;
30 focused regressions and quick validation (19/19 mutation cases) pass;
Markdown lint/whitespace checks pass, earlier reports still check. No production,
source replacement, matching, new model or ComfyUI operation ran.

**Oct 23 staged processing/face gate (v6):** new sidecar report
`Working\_reports\preparation\incoming-trace-20261023-v6\index.html` captures
113 current incoming files, with original/cleanup/final summaries and explicit
five-step traces. Four report-only Junk candidates skip all transforms (two
no-face, two below existing 60px threshold); detector failures remain errors,
not Junk. Of 109 processed inputs, 86 have provisional border/panel crops,
95 show rejected eraser/mask previews and 72 rejected right-side crop previews.
Denoise/tone consume selected cleanup, with no automatic enhancement winner;
final retains cleanup. This is review instrumentation, not a reliable hair/
body eraser or live crop-path cutover. All 113 inputs and captured state stay
unchanged; 114 HTML pages/794 padded dimensions verified; exact repeat preserves
all 2,609 report files. 38 focused tests and quick validation (native exit 0,
19/19 mutation cases) pass; Markdown/whitespace checks pass. See the
[current pilot evidence and limits](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md#pilot-delivery-evidence-oct-23).

**Oct 23, 21:21 visual UAT continuation (v8):** actual comparisons confirm the
right-only eraser missed colored corner logos, top search bubbles and lower
captions. New comparison-only run
`_reports/preparation/visual-uat-20261023-v8/index.html` attempts four-edge
strokes and bounded corner/top-bubble masks. 107 of 109 usable inputs now have
eraser trials; all remain rejected for automatic use. Direct image inspection
finds remaining logo fragments, smeared fabric/marble and partially erased
bubbles where the hair guard excludes pixels. This is broader diagnostic
coverage, not successful faithful reconstruction or an accepted new winner.
50 preparation tests pass; preview/apply/check and old v7 check exit 0.
All 113 input hashes/mtimes, catalogue/cache and 6,044 active file metadata
records remain unchanged. New comparison evidence costs 1,991,511,772 bytes /
2,714 files. The user authorized renewed bounded sidecar UAT, not live moves,
quarantine, assignment, source replacement or production. The
[visual findings and next work](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md#v8-result-and-direct-visual-acceptance-boundary)
own the mask benchmark, stronger reconstruction comparison and multi-edge
finishing-crop gaps.

**Late bounded replay (v10):** 12 exact retained inputs were replayed at
`B:\ST-v9\Sovereign Territories Sandbox\Working\_reports\preparation\v10`.
Complete detected neutral bubbles can now be attempted across hair while
refusing detected-face intersections; left/right/bottom mask-directed crop
comparisons replace the fixed right-only trial. Direct visual inspection finds
the motivating hair banner removed but replaced by an unacceptable streaked
hair cap, and corner fills still smear. Experimental repairs/finishing crops remain automatically
rejected; the goal of one genuinely clean final source is not complete.
54 preparation tests and actual preview/apply/check pass; v8/v9 still verify.
Final baseline comparison confirms all 113 live input hashes/sizes/mtimes and
two catalogue/cache records unchanged. v9/v10 together add about 363 MB of
retained comparison evidence. I18/I20 are partial; I19 needs an available
stronger-reconstruction slot without interrupting the busy ComfyUI queue.
The [intake plan](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md) records GUI delivery,
visual failures, verification and next steps.

**Same-mask continuation (v11):** the preparation report now compares installed
OpenCV Telea and Navier-Stokes on identical masks/inputs, with explicit
rejected/failure lineage. The actual 12-input v11 replay verifies; direct
inspection finds neither local method restores convincing hair/fabric/marble.
Final full quick validation passes 27 suites / 659 tests plus 19/19 mutations.
Live 113-input/state preservation checks still pass. v11 adds about 206 MB
retained evidence. The ComfyUI queue remains busy (one running / 85 pending);
stronger reconstruction and the genuinely clean final-source goal remain open.

**CPU-only outlined-banner follow-up (v12):** bounded closed outlines now
catch the previously missed translucent top banner in `204050`, merged with
neutral hypotheses before face refusal. Actual repair removes the banner
but stretches the architecture, so remains rejected. 60 focused preparation
tests, replay preview/apply/check, 822 local references and responsive browser
UAT pass; all captured live input/state records remain unchanged. No new GPU
jobs. The [owning plan](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md#cpu-only-continuation-outlined-translucent-banners)
records the delivered safe iteration and remaining acceptance gates.

**23:01 position-aware oval crop (v13):** finishing-crop comparisons can now
use a detected oval's measured lower edge for a guarded top cut, only with
face evidence and clearance above every expanded head margin. Rejected
repairs never feed this crop; no new automatic selection. 62 preparation
tests pass, including end-to-end positive-clearance and overlap/multiple-face
refusal. Saved real examples still overlap the conservative head guard, so
remain unresolved rather than cropping off hair. No extra large report batch,
source changes or GPU jobs were needed.

**Oct 25 v16 intake (AI decisions, to review in I29):** the second crop now
runs before any repaint and is guarded by a Mask R-CNN person mask (at most
0.5% of the person lost). LaMa repaints the remaining clutter on the
second-crop output, and its result is selected. Composition frames the whole
person and keeps the bottom when the mask stops mid-leg. The 12-photo sandbox
run (`v16`, 155 MB) removes every GMW logo, the right icon rails, the search
bubble and an on-body caption. Gaps (I27): picture-in-picture thumbnails,
round avatars, a translucent ad card. The intake code is now the package
`tools\art\intake_library\`; retired v5–v15 geometry is removed and
`legacy.py` only lets old reports verify.

**Oct 24 v14/v15 crop sequence and named folders:** earlier recipes (v6–v13)
never auto-selected a second crop, so recommendations stayed at the original or
the panel geometry. v14 selects a pure overlay crop that:

- removes at least 95% of the mask;
- loses at most 25% of the area;
- keeps a body frame around every face;
- has screenshot evidence, or the mask is one compact corner logo.

Both GMW-logo samples were selected. v15 adds the agreed final framing crop
(the gallery's existing `person_box` rule), so intake runs crop → eraser trial
→ overlay crop → framing → enhancement comparisons. The `123511` reel is now
framed from hair to feet without its icon rail.

`likeness seed` (step 0 of `library.cmd`) restores the
`Various\<Name>\gallery` drop. Before it, the folder scan treated Various as a
single pool and ignored named folders.

Proposed and awaiting decisions:

- retained version sets (`gallery_intake`);
- intake-only stop/resume;
- an all-versions page;
- a directory reckoning for future male/animal subjects (intake plan I21–I26).

Tests: 67 preparation, 58 likeness, 12 library routine. Sandbox only: no source
moves, commits or GPU jobs.

**Oct 23 early Junk/artist scope:** recipe v7 records original artist/general
scope, validated against source paths. Artists share preparation and padding,
not identity assignment pools. Copies in Various can stay for these nonmatching
tests; real intake uses `Artists/<artist>/gallery`. Face confidence filtering is
not species classification: no usable human face stops transforms, while a
human plus an animal is not automatically rejected.
An explicit `prepare-images.cmd --quarantine-junk` mode previews or, with
`--apply`, verifies a scoped backup and moves eligible loose intake to nested
`_junk/<original-path>` with journal and exact `--undo-junk`. Default comparison
apply stays sidecar-only. Registered/catalogued/selected evidence is held for
guarded staged actions; stale paths/bytes and collisions refuse. The actual
113-input v6 batch preview finds four candidates, zero holds; no source moves
ran. Ordinary library runs no longer implicitly `junk --recheck`; the later
active-photo check remains a backstop, explicit legacy retry stays available.
Junk is not routine repair/resubmit; photo retirement is a separately recoverable
state, neither implies deletion. Focused parent tests pass: 47 preparation,
11 library routine and 93 action/retirement/review/metadata tests (including
PersonProtection). Manual `photo-junked` now stages from supported gallery
controls/CLI manifests beside photo retirement, with distinct destinations,
typed history and existing guarded apply/undo. No identity is invented for
Artists/Various; loose ID-less intake uses early automatic eligibility rather
than fabricated manual IDs. New report
`Working\_reports\preparation\incoming-scope-20261023-v7\index.html` retains
113 inputs; all 6,167 source/state records are unchanged, 114 local HTML pages
and 794 padded dimensions verify, exact repeat preserves 2,609 report files,
and v6 still checks. Final quick validation passes all 25 suites (593 tests)
plus 19/19 mutation cases, native exit 0. Markdown lint/whitespace checks pass.
Live crop cutover and species-error acceptance remain open.
See the [early Junk runbook](art/original-photos.md#early-junk-disposition-explicit-sandbox-opt-in)
and intake I14/I15; registered manual Junk delivery is review-actions A9.

**Oct 23 artist likeness boundary:** `bin\likeness-artists.cmd` is a thin
entry into the same implementation, limited to Artists; ordinary likeness
excludes Artists. Intake, models, crop/Junk rules, grouping and derivatives
are shared, not copied. Default state is split into library-local
`_likeness/general` and `_likeness/artists`; artist centering cannot borrow
general/cast evidence, and stale/unstamped saved means are explicitly diagnosed.
Legacy mixed-domain transfers/undo refuse before any moves. Scoped post-move
originals uses `--no-repoint`; selected workflow refresh stays explicit.
Shared library housekeeping still covers both roots, but calls the artist
entry for artist crop/Junk/grouping, face checks and its separate index.
Sandbox read-only previews see 279 Artist versus 2,457 general photos.
Artist check reports 33 unusable images (exit 1), not a successful-cleanup
claim. Captured 6,167 source/state records remain unchanged, no new state
directory was created and existing cache/origin metadata remains unchanged.
Initial 102 focused tests and final quick validation pass: 25 suites,
609 tests plus 19/19 validator mutations, native exit 0. Family-preview's
no-library-mutation contract is preserved with read-only cache handling.
No artist/general source move, production
apply or ComfyUI retargeting ran. See the
[entry-point boundaries](art/likeness.md#general-and-artist-entry-points)
and intake I16; crop cutover and real quality/threshold acceptance stay open.

**Oct 23, 17:05 review handoff:** Artists will not appear in normal people
galleries or have general/cast relationship comparisons. A separate, possibly
simplified Artist GUI is deferred until the people gallery is settled. The CLI
split is delivered; direct people-page builds still need general-domain scoring
and removal of legacy Artist inclusion (intake I17/layout L13), so gallery
isolation is not yet complete. Leave Various/gallery unprocessed until the user
removes Artist test copies and confirms readiness. Existing v7 comparisons
remain reviewable. Isolation and disposable-fixture integration/recovery tests
can proceed without accepting cleanup recipes or touching that incoming batch.
See the [review handoff](plans/_archive/superseded-library/2026-10-23-image-intake-preparation.md#oct-23-1705-review-handoff-and-incoming-batch-pause).

**Oct 23, 17:29 follow-up delivered:** the later authorization supersedes
Artist GUI deferral. Separate read-only Artist overview/photo-review pages now
exist at sandbox `Working\_reports\artists`, with search, artist/group/location
filters, lazy thumbnails, 60-card pagination and shared navigation/footer
styling. Four artists, 71 groups, 279 photos; 279 shared 240x300 JPEG thumbnails
use 4,427,932 bytes, complete output 4,670,943 bytes. Actual launcher
preview/apply/check/repeat and narrow/wide browser navigation pass. Artist
sources/metadata/derivatives (853 captured records), cache/catalogue/origin
state stay unchanged. General people pages now build in the general scoring
domain and explicitly refuse old mixed Artist options/spaces. Their shared
navigation/footer code is tested; real people reports were not refreshed while
Various/gallery is being reviewed. Detailed single-photo intake drilldown is
specified in L12, not implemented by this browser.
Routine backups can omit exactly manifest-owned unchanged browser payloads;
ownership manifests, caches, original placement and identity/history metadata
remain included. Unknown/edited/unmanifested outputs stay included; FULL and
transaction snapshots keep generated browser files. Existing People report
tree measures 249,127,759 bytes (199,959,674 thumbnail bytes), not a new
generation or a claim all old files can be omitted. Full quick validation:
26 suites / 631 tests, 19/19 mutation cases, native exit 0.
See the [Artist browser guide](art/likeness.md#separate-artist-browser)
and [generated-report recovery rules](art/original-photos.md#generated-browser-reports-and-backups).

**Oct 23 shared gallery theme:** all gallery pages (People overview/Review,
Artists, family preview, new intake preparation runs) now share one theme in
`gallery_chrome.py` with a banner cropped from the ComfyUI title art and
published once to `_reports/_assets/gallery-banner.jpg` (54 KB, replaceable,
never overwritten). Artist pages were refreshed; real People pages were not
(regeneration re-scores the library); themed copies are in sandbox
`_reports/library-style-preview` for review. See
[layout L16/L17](plans/_archive/superseded-library/2026-10-22-gallery-review-layout.md) and the
[theme guide](art/likeness.md#shared-gallery-theme-and-banner).

**Oct 23, 19:36 continuation:** shared badge styles now have one owner, linked
tags have hover/focus affordances, and compact page navigation is sticky only
on wide/tall screens. Narrow-screen count and Large-tile overflow are fixed.
Browser checks pass at 1440/760/375/320px; 113 focused tests pass. Historical
People preview copies retain their old evidence/scripts (including Artist rows);
they are presentation previews, not fresh general-domain reports. Incoming
images, cache and live People reports remain untouched; L7 count-color
thresholds and action decisions remain open.

**Oct 23, 20:18 GUI continuation:** Review now has independent Mixed/Split
Gallery/Review grouping and category-first move destinations (layout L8/L9).
Existing ordering, pagination, stable-ID/hash export and staging safeguards are
preserved. 135 focused tests and 50 synthetic browser assertions pass; Split/
Large views fit at 1440/760/375/320px. Only the historical Review preview was
rerendered from saved evidence, with old Artist entries excluded and an explicit
stale-evidence warning; the overview remains the older preview. No rescan,
intake processing, action apply, live-report rebuild or cache/source change.
Protected unlock/relock behavior and broader identity actions remain undecided.

**Oct 23 full-flow clarification:** source preparation and derivative framing
are separate. Agreed sequence: retain original -> prepare native source ->
fresh likeness evidence/assignment -> publish/normalize Gallery reference ->
944x1104 full/head/chest outputs -> derivative-backed viewers and explicitly
selected ComfyUI input sync. The user uses these derivatives, not native Gallery
files, as workflow inputs. Intake I12/upkeep U7 must retire the current
source-overwriting crop route and account for independent screenshot crops in
originals/maintained derivatives/viewer inspection, without removing head/chest
framing. Cutover, chest workflow support and overlay repair are not delivered
by the sidecar report. See the
[full flow and installed-path inventory](art/original-photos.md#agreed-end-to-end-flow-and-current-cutover-boundary).

**Oct 23 delivery versus acceptance:** standard padded/head/chest maintenance,
derivative-backed viewers, stale-output handling and verified lean/FULL backup
support have tested but uncommitted changes. Parent integration: 198 tests;
FULL follow-up: 105 focused tests; normal-temp quick validation passed including
19/19 mutation cases. Real sandbox maintenance was not applied; the final full
preview did not finish. No whole-library output count/visual acceptance is
claimed. Amelia's existing action undo is not settled and the pending
Draknoxa/Lia Joyce swap is not applied. The earlier planning pass did not process
photos; the later authorized sidecar pilot above does not replace library
sources, alter production/Source, download models or retarget ComfyUI inputs.

**Oct 22 full-plan reconciliation:** all current plans were reviewed.
Eight superseded execution plans were archived with dated reasons, preserved
discussions, explicit task/context destinations and not-completed disclaimers.
Focused successors are active; independent older work is retained with dated
questions. The [audit](audits/2026-10-22-plan-feedback-audit.md) records coverage,
not new runtime acceptance. Implementation/image processing remain paused.
All-category manual identity actions and protected-action unlock remain
unfinished; current protected rename still uses confirmation.
The user's manual prompt direction is captured for source/token/data review:
new `0_Edit`, revised Prime/Bare, retire `1b` after verified replacement and
leave `2b` untouched. No templates, art JSON, prompts or image placements were
changed by this documentation pass.

**Oct 22 18:04 current rename acceptance:** Draknisa's recorded person is now
Amelia Morgan in the sandbox. Fixed-slot cast rename apply/undo now use verified
transaction snapshots; this one contains two files totaling 44,318 bytes.
All 275 images remain byte/path-identical; cast IDs/slot/protection, photo
metadata, shared config and production guards are unchanged. Read-only undo
preview passed. Index and both galleries are refreshed using the saved `.3`
policy/cache (232 people, 2,667 review photos). HTML/index/history checks pass;
user visual acceptance remains. Focused tests: 113 passed; final quick launcher
validation: 495 tests plus 19/19 mutation cases passed. Other operations still
use full backups; retention and broader write-set recovery remain planned.
See the [review-actions plan](plans/_archive/superseded-library/2026-10-22-review-actions.md).
No matching/rebase/normalization or production operation ran.

**Oct 22 22:30 confirmed name swaps:** the existing Review rename control now
offers an explicit two-person confirmation for a uniquely occupied name.
Both participants are bound in one guarded action, with swap history,
transaction snapshots, checked pair apply/undo/rollback and fixed cast slots.
101 focused tests and full quick validation passed, including 19/19 mutation
cases. Sandbox galleries are refreshed; Draknoxa/Sydney Sky and Prospect
Lia Joyce remain unchanged so the user can stage their name exchange in UAT.
No production apply, global matching or normalization ran.

**Earlier Oct 22 17:50 rename-test checkpoint (superseded above):** the authorized sandbox Draknisa
recorded-name correction is still unapplied. Its first attempt stopped during
full-backup creation on a long destination path, before the rename.
The extended-path fix passes a real Windows regression, 64 focused tests,
local-fixture launcher preview/create/verify and `bin\validate.cmd --quick`.
A verified 276-file retry preflight passed, but the subsequent read-only
full-backup inventory was stopped after slow filesystem metadata traversal.
No worker remains running; reports and production are unchanged. Action-scoped
recovery/retention are planned, not implemented. See the
[review-actions plan](plans/_archive/superseded-library/2026-10-22-review-actions.md).
The user's Cleanup/Angelica naming fixes are resolved; Lighting remains
a future prompt-stage placeholder.

**Oct 22 current likeness state:** a new true clean sandbox trial is installed
and check-verified; the previous fragmentation run was undone first. Candidate
formation, tier matching, category classification and write authorization are
separate policy decisions. Both clean rebuilding and ordinary incoming/Review
processing now use the shared planner. Runtime defaults no longer live in
`engine.py`; conflicting workspace overrides fail. Draft production apply is
blocked before housekeeping, while preview still shows qualified evidence.
Only sandbox outputs changed; production and the immutable Source remain
untouched. The generated galleries use stable sandbox identity IDs, explicit
holds and the saved clean-run centering context.

The [installed-trial results and limits](art/likeness-sandbox-trial.md#installed-unified-sandbox-trial-oct-22)
are the current evidence, superseding the older run counts below. Fia and
Amara are now Angelica Review candidates, not trusted core additions. The
ordinary post-run preview is not empty and was not applied. Reciprocal
whole-identity merges, red-outlier splits, ID-preserving category transitions
and manual Review reassignment now have tested transaction paths. Apply
performs one read-only affected-core check without cascading moves. The
current `.4` draft's diversity heuristic is not calibrated acceptance.
Registered Models/Prospects now have a separate staged identity-protection
control with stable-ID/state validation, verified-backup apply and undo.
It does not change scores or borrow a photo ID. Synthetic browser export,
cancel/conflict checks and actual sandbox payload checks pass.
Registered identities now also have standalone staged manual rename in the
Review People heading, preserving stable IDs, photo filenames and recorded
history through backup/apply/undo. Angels/Sisters change the recorded person's
name only; their fixed character slot, folder and workflow references remain.
Protection blocks automation, not explicit manual correction, with a staging
confirmation for protected identities. Collisions,
stale inventories and unsupported workflow/workspace references are refused.
Whole-person merge/retire/reject, name swaps and family-link changes remain open.
Family naming, incremental-batch acceptance, global convergence and full CLI
modularization remain unfinished.
A new read-only `family-preview` command now exposes direct reference scores,
surname reuse and collision-aware naming proposals from the saved sandbox
scenario; see the [family/name preview evidence](art/likeness-sandbox-trial.md#naming-and-action-follow-up).
Suggestions do not establish family membership or authorize renames.
Individual photo retirement is now staged separately from rejection: a
verified, undoable original-file archive under `_retired/photos`, excluded
from matching. Protected/anchored/workflow-selected originals are refused.
The regenerated sandbox page exposes eligible Gallery and Review choices;
whole-person retirement remains open. Permanent rejected-identity exclusions
now have a separate staged action, content-bound stable IDs, merged-successor
guards and shared individual/group routing exclusions. Ordinary Reject to
Various remains a nonpersistent pool operation. Stale bytes are held; legacy
moves refuse exclusions they cannot honor, and clean rebuilding refuses
non-cast exclusions until stable-ID migration is supported. Synthetic browser
export/cancel passes; no real rejection was applied.
The overview now keeps an otherwise hidden workflow photo in slot nine with
a dashed score-colored border; sorting recalculates the display pin.
The reported Uma Merritt 0.53 Various hold is traced in the
[installed trial evidence](art/likeness-sandbox-trial.md#installed-unified-sandbox-trial-oct-22):
its initial cast ambiguity and unapplied post-build assignment are distinct.
The separate production clean-full rebuild is still required after acceptance
and approval; there is no production adapter yet. Gallery visual acceptance
also remains open because the integrated browser refused the external B:
location. Review the actual local HTML without treating aggregate counts as
identity correctness.
The latest working-day reflection is the
[current reboot-resume recap](recap/2026-10-30-1247-recap.md);
the overnight recap retains the detailed historical sequence.

Oct 14 photo-library follow-up: the people gallery now shows prospect-to-sister face matches and observable photo-readiness evidence; the standard library routine archives Prospect folders with no gallery or review originals under `_retired`. Pose diversity is not scored; a calibrated readiness ranking remains open in [plans/2026-10-12-tooling-debt.md](plans/2026-10-12-tooling-debt.md).

Oct 14 report update: `_reports` is organized into `library`, `runs`, `comparisons` and `analysis`; the gallery now shows each paired Angel's Sister, canonical hair color and top three eligible Prospect alternatives, with all eligible candidates ranked in `comparisons/pairings/angel-prospect-candidates.md`. Promotion remains a previewable CLI operation, not a browser action.

Oct 15 historical state: the photo-library run was in sync and reports ready for review. Manual drafts under `prompts/_edit/female` remain working references, not generated outputs or approved template changes. The [current migration plan](plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md) supersedes the earlier wait-for-readiness sequence.

Oct 19 working state: the verified pre-run snapshot is `B:\Sovereign Territories\_backup\library-20261019-125822`; the retry snapshot is
`library-20261019-140638` (7,107 files / 3,868,753,524 bytes). Prime frame generation/configuration is removed and 972 library images, 9
input copies, and the corresponding workflows are archived, not deleted. Six updated Angelica shots were pulled before publishing. The
787-photo ingest is complete; 38 new Prospect folders were created, 24 replaced originals were preserved, 3 older same-ID imports remain in
`Various\duplicates`, and 3 problem photos are in `_junk`. The later 916-photo ingest used verified snapshot `library-20261019-171329`
(8,287 files / 4,088,450,098 bytes): 70 exact copies were archived, 39 Prospect folders were created, and 3 incoming multi-face photos went
to `_junk`. The final library check reports an empty pool, 0 active duplicate pairs, 0 ID conflicts, `IN SYNC`, and `NOTHING WAITING`;
`_archive\Various\gallery_duplicates` now has 332 files including earlier history, and `_junk` contains 6 photos total. The reports were
regenerated for 265 people; Camaris's current top candidates are Helena Stratton, Sabine Vale, and Uma Dunn. The Sister-first gallery
cross-links remain active: Angel cards are ordered by pairing fit, while Prospect cards are ordered by descending gallery photo count (name
breaks ties). See the [tooling-debt plan](plans/2026-10-12-tooling-debt.md) for gallery behavior and the [Oct 19 library
plan](plans/_archive/superseded-library/2026-10-22-library-upkeep.md) for batch details. The sync-input step still reports missing/placeholder
workspace assets and a selected Female photo now in Fantasy; these were not changed. The chest crop is deferred pending a visual sample
review. This work was subsequently separated into topic commits, pushed to
`art/curation-and-workspaces`, and the branch is clean and in sync with its remote.

Oct 19 library-management decisions: Prospects have 5+ usable photos; Potentials
are a separate active root for 1–4, and remain matchable as later downloads
arrive. Junk remains the repair-and-resubmit path. Retired is for photos judged
unusable, not good unmatched photos. Sisters stay fixed. Current Angel
alternatives are report-only; the four Angel choices were made manually and
slot names remain fixed. Automatic pairing/swapping is deferred until the
future Demon phase and its counterpart rules are agreed. See the
[library-management rebaseline](plans/_archive/superseded-library/2026-10-22-library-upkeep.md).

Oct 20 closeout: the explicit choices are Aria Muse → Gavrielle, Ruby Eden →
Camaris, Amethyst Montgomery → Ravaelle, and Sabine Vale → Nyxene; Angel slot
names remain fixed. The verified backup preceded the 135 Prospects-to-Potentials
moves. Identity mismatches and Junk matches remain review-only. People Gallery
and Angel Prime workflows were regenerated, saved Angel Primes shots were
preserved, and the accumulated work was committed in four topic groups and
pushed to `origin/art/curation-and-workspaces` (tip `691169850`).

The plan audit found 11 active plans and one proposed plan; the approved
likeness-workflow, art-tools-structure, and rebaseline/family-naming plans
bring the current count to 14 active plans and one proposed plan. No other
plan was ready to archive. The current recap is
[Oct 30, 12:47 reboot resume](recap/2026-10-30-1247-recap.md).
The immediate user task is to finish the manual `0_Edit`/`1_Alpha` prompt set;
do not update shared templates or regenerate their outputs until the user's
batch is ready and reviewed.

Oct 20 likeness direction: a new active plan covers a git-tracked identity
metadata catalogue, separate from ComfyUI photo selection; a focused review
gallery that exports validated CLI manifests; explicit Review versus
Reject-to-Various behavior; combined Review/Various matching with same-run
candidate clusters; and guarded Prospect self-healing. Its metadata, stable
ID, gallery, manifest, backup, and undo foundations remain active there.
Angels and Sisters remain protected from automatic gallery moves. The Oct 21
rebaseline plan now owns rebaseline, family naming, matcher simplification,
and validated routing. Implementation proceeds in tested, documented
increments; no production thresholds change before action-specific validation.
Broader art-authoring and ComfyUI execution UIs are future scope.

Oct 21 likeness decision: Option A is approved—keep the existing category
folders and represent families/lookalikes as virtual groups in the people
gallery. Use shared surnames for identities automatically associated by an
approved looks-like threshold, with distinct first names; names are
human-facing only and never matching evidence. Real end-to-end moves and
family-name assignment may be tested on an isolated copy such as
`B:\Sovereign Territories Sandbox\`, inspected in the viewer, and rerun there
as needed. The normal library remains a separate, reviewed and backed-up run.
Before implementation, the new
[rebaseline and family-naming plan](art/likeness-processing-contract.md)
coordinates current-plan prerequisites, source-scope and code-simplification
audits (including Artists and legacy Model folders), name/history review,
visual no-move scenarios, real sandbox iterations, validated routing, and a
guarded rebaseline. No production thresholds, names, folders, or photos
changed with this decision.

Oct 21 likeness POC direction: add a rebaseline flag and validated,
data-driven JSON config so the complete selected library can be reprocessed
into real category directories in an isolated sandbox. Each run starts from
the same immutable snapshot and rebuilds identity references from Angels and
Sisters only by default; an option includes eligible low-own-core-score cast
photos as candidates. Reset only generated sandbox outputs and run-scoped
identity state, then inspect actual Models/Prospects/Potentials directories
and the gallery; config/threshold changes can be rerun without per-photo
approval. The proposed Model tier is 5+ usable photos and cast resemblance in
the calibrated below-merge band (initially 0.40 to below 0.55); other 5+ groups
are Prospects, and one-to-four remain Potentials with visible likeness scores.
Classification is tied to stable identity and directory placement; gallery
toggles affect presentation only. Production roots remain prohibited to the
sandbox reset path, and the normal-library rebaseline remains a separate
reviewed, backed-up operation. Existing production category rules have not
changed.

Oct 21 sandbox prerequisite: the full-name audit covered 265 active identities
in Angels, Sisters, Prospects, Potentials, and Artist-person folders. Four
incomplete `z_` records were completed: Angelica Vale (user-approved),
Potential Camaris Bloom, Mia Wolfe, and Draknora's recorded identity Jade
Santos. A second audit verified all 265 have exactly one full-name record
whose filename matches the name; no person folders or photos were moved.
Vale is now used by seven active identities; surname reuse alone does not
establish a family link. The sandbox now exists at
`B:\Sovereign Territories Sandbox\`. Its `Source` snapshot and `Working` copy
each contain 8,845 files / 5,570,978,132 bytes; `source-manifest.json` records
each file's relative path, size, and SHA-256. All included file hashes match
across the production source, snapshot, and working copy. `_backup`,
`_archive`, and `_reports` were excluded; `_junk` and `_retired` are retained
only as inert reference data, not matching inputs or reset targets. The
remaining gate is to prove processing/reset commands are confined to the
sandbox before running a rebase. A temporary-storage benchmark excluded C:
because it is the OS drive: B: (Samsung T7 USB SSD, exFAT) led durable
sequential writes at 296.3 MiB/s versus A: (ADATA SP900 SATA SSD, NTFS) at
155.4 MiB/s and D: (Toshiba USB drive, NTFS) at 65.8 MiB/s. Creating/writing
512 small files took 0.20 seconds on both A: and B:, and 4.14 seconds on D:.
Benchmark files and the C: scratch copy were removed; B: is the current
choice for sandbox temp outputs and reports.

Oct 21 gallery refinement: both People Gallery pages now share the
Sisters → Angels → Models → Prospects → Potentials hierarchy, concise copy,
line-separated relationships, consistent category/score badges, and Review
links with a separate in-gallery jump. The overview is for relationships and
a nine-photo scan; Review remains the complete photo/action workspace. Score
colors are display cues only. Both pages were regenerated in
`B:\Sovereign Territories Sandbox\Working\_reports\library` from the
sandbox-local cache with ComfyUI renders disabled: 265 overview cards, 2,667
Review photos across 261 identities, and 6,055 cached thumbnails. Their
embedded scripts and category order were validated. Person-wide protection
for Models/Prospects remains a separate planned identity action from existing
photo protection. No rebase or production move is authorized.

Oct 21 gallery scoring refinement: Review now displays the filename-derived
Photo ID separately from the stable person Identity ID, alongside core mode
and size, membership, face size/count, centered-similarity method, and applicable
thresholds. The People Gallery uses colored adjusted-fit badges and
score-direction jump triangles, and links a chosen source photo even when it
falls outside the nine thumbnails. These are presentation and navigation
changes only; fit colors do not alter matching or routing. Both pages were
regenerated in the B: sandbox with its local cache and renders disabled:
265 overview cards, 2,667 Review photos, 6,055 cached thumbnails. Person-wide
protection remains open; no rebase or production move was run.

Oct 21 gallery follow-up: the People Gallery now shows the workflow photo's
likeness badge, links it directly, and highlights it with a thick score-colored
border when visible in the nine-photo grid. Review uses separate category,
location, and state badges; its identity heading omits the category prefix,
face details link to cached face crops, and expanded scoring evidence is
bullet-form with color cues. Review can stage workflow-photo selection for a
Gallery photo in a configured Angel/Sister; applying uses the existing
workflow-repoint helper, verified backup, audit record, stale checks, and
undo. Flow-specific overrides are untouched, and apply/undo refuse an isolated
sandbox root. Only the pages and documentation were refreshed; no production
workflow selection, rebase, or photo move was applied.

Oct 21 rebase diagnostic decision: each sandbox rebase should rerun
library-wide calibration, eligible per-folder consistency checks across
Sisters, Angels, Models, Prospects, and Potentials, and the existing
identity-core audit. Record separate evidence and elapsed times; publish CSV
detail plus a readable Markdown report linked from the run manifest. Both
gallery pages should consume the saved evidence: library-wide quality in the
overview, concise per-person results on both the overview card and Review
heading, and separately labelled per-photo detail in Review. Measure added
runtime before deciding whether any diagnostic needs an opt-out. Diagnostics
do not independently cause moves or establish identity.

Oct 21 diagnostics/reset groundwork: `likeness diagnostics` now writes a
Markdown report plus four CSVs from one library load. A warm-cache pre-rebase
baseline in
`B:\Sovereign Territories Sandbox\Working\_reports\diagnostics\sandbox-baseline-20261021-161618`
covered 2,543 calibration comparisons and 89 of 194 active folders in 15.22
seconds (0.73 load/cache, 14.49 scoring). It does not yet include the
identity-core audit or attach results to a classifier run. The new
`likeness sandbox-reset` preview verified all 8,845 Source files (5.57 GB)
against the manifest and listed only Models, Prospects, and Potentials for
restoration; the reset was not applied. Unit tests cover preview/apply
boundaries and tampered manifests. The old `rebaseline --apply-categories`
path remains unsafe and unused; classifier isolation, per-run identity state,
and diagnostics integration remain open. No sandbox category reset or
classification, production change, or photo move was performed.

Oct 21 People Gallery follow-up: `Person:` now uses each recorded person name
for all Angels and Sisters, not only identities with Prospect-promotion
history. The renderer is shared, so the label applies to every matching card
in both generated libraries.

Oct 21 likeness engine decision: the approved action boundary applies to one
shared engine for both clean rebase and ordinary incremental intake. Unprotected
Potentials/Prospects can merge and split organically under lower configurable
thresholds; Models use an intermediate policy with more Review; Angels/Sisters
remain conservative. Category order, thresholds, action permissions, and
supported category definitions are declarative so future categories such as
Demons can use the same engine. Sandbox and production share the engine and
default policy; any sandbox override is explicit and recorded.

Identity Protection blocks automatic moves into or out of the identity.
Photo Protection blocks automatic removal and Review routing, while the
protected photo can still be excluded from identity-core construction and
remain available for workflow use. Explicit identity protection is now shown
in both gallery surfaces; photo-level protection remains separately tagged.

Oct 21 draft likeness policy: the versioned policy and schema now define the
shared score bands, categories, routing/action thresholds, lookalike cue, and
protection semantics. The draft preserves green >=0.55, yellow >=0.30, orange
>=0.15, red <0.15; >=0.30 is a visual lookalike cue only, while same-identity
clustering uses a separate draft >=0.55 threshold. Draft status blocks
automatic routing/merge/split and keeps rebaseline apply gated pending user
review. The verified current Working backup is
`B:\Sovereign Territories Sandbox\Working\_backup\library-20261021-172221`
(17,582 files / 5,827,811,555 bytes). Policy tests, focused reconciliation
and gallery tests, the schema check, and `bin\validate.cmd --quick` pass.
Both Models-aware sandbox gallery pages have now been regenerated and checked.
The old
`rebaseline --apply-categories` path now requires an approved policy and a
verified Working backup, but this is not a full clean-rebuild engine.

After reviewing the draft values in the gallery, the agreed validation is to preview
the ordinary likeness process immediately, then add the separate 200+ photo
batch and test incremental growth without another full rebase. No thresholds
or production policy values have been selected.
The separately saved logo-detection/cleanup idea remains outside this
likeness-engine scope; no cleanup implementation or crop change was made.

Oct 21 sandbox category-only rebaseline: the immutable source snapshot and
Working backup were reverified before reset. A clean reset restored Models,
Prospects, and Potentials; the explicit draft override then applied only
category-folder moves in sandbox Working: 13 Prospects to Models and
Potentials/Lia Joyce to Prospects. The report covers 2,667 photos across 261
folders; it still lists five photo-routing and three Junk candidates, and 208
lookalike pairs, as suggestions only. No photo routing, Review/Junk move,
identity merge/split, or production operation was applied. The post-move
calibration/folder diagnostics took 15.73 seconds (2,543 calibration photos,
89/194 eligible folder checks, 2,265 per-photo folder scores); the identity
core audit covered 261 folders and is saved alongside the diagnostic bundle.
The overview shows 265 people (10 Sisters, 11 Angels, 13 Models, 23 Prospects,
137 Potentials, 71 Artists); Review has 2,667 photos across 261 folders and
8,722 cached thumbnails. Both pages were generated from the sandbox-local
cache with renders disabled. See
`B:\Sovereign Territories Sandbox\Working\_reports\library\rebaseline.md` and
`B:\Sovereign Territories Sandbox\Working\_reports\diagnostics\diagnostics-20261021T233723319309Z\diagnostics.md`.
This is an isolated category-classification baseline, not the complete
photo-routing rebase. The read-only reconciliation preview found seven
existing Review candidates and held all seven under the draft policy; no pool
photos were present. A one-photo smoke preview used a temporary copy of an
existing Potential photo: against 261 frozen cores it ranked
`Potentials/Amara Madison` first at 0.9483, but held it for visual review
because policy status is still draft. The probe copy was removed; its report
remains under `Working\_reports\reconciliation`. These previews changed no
photo destinations or production files.

Oct 21 modularization follow-up: cached face embedding, embedding-cache
handling, photo records, centered identity-space scoring, category/home rules,
library reads, and average-linkage clustering now live in
`tools/art/likeness_library/engine.py`; ComfyUI render indexing and
photo/render identity-core composition live in `rendering.py` and
`identity.py`. The existing `likeness.py` CLI remains the stable entry point
and re-exports the public names used by gallery, originals, and test callers.
Focused tests are included in `bin\validate.cmd`. These are bounded
extractions, not a completed split: command orchestration remains in the large
CLI module. The
[art-tools structure plan](plans/2026-10-20-art-tools-structure.md) tracks the
next extraction slices and the package-name decision.

Oct 21 sandbox score investigation: the saved leave-one-out diagnostics
contain 2,265 per-photo folder scores. These are retrospective comparisons
against identities present in the post-category sandbox, not assignment-time
evidence from the earlier pool-clustering run. In `Prospects/Sophie Lloyd`, 8
of 39 photos now score higher against another existing identity than against
Sophie's leave-one-out core; four meet the current 0.40 assignment plus 0.10
margin test. The alternatives include `Potentials/Belle Channing` and
`Prospects/Opal Vale`, identities that were not references in a clean
Prospect/Potential rebuild. They are not evidence that the original run
assigned those photos incorrectly. A 0.29 own-core score versus 0.35 to Lucia
Reyes likewise describes the current state only. Draft policy has not applied
photo routing.

In the post-category snapshot, `Potentials/Fia Hadley` has four usable photos,
and its current best cast score is 0.461 against
`Angels/angelica`; all four photos' cast-audit best match is Angelica
(0.315–0.464). This says how the current folder scores; it does not explain
how the earlier run formed the folder. `Amara Berkley` likewise has four
photos and a best current cast score of 0.456. The detailed post-state evidence
is in `Working\_reports\library\prospect-cast-audit.csv` and
`Working\_reports\diagnostics\diagnostics-20261021T233723319309Z\`.

The review page now calculates and displays the closest eligible other
identity for every usable Gallery and Review photo, using each photo's
centered vector against the policy core centroids; it is separate from the
current-folder core score and does not imply a route. `Identity ID: not
catalogued` is expected while `data/art/likeness-library.json` has empty
people/photos/actions maps. “Provisional” means the core is calculated from
that folder's usable photos without a trusted catalogue anchor; it is not
identity verification. These are the next evidence views to inspect before
changing thresholds or applying any photo moves.

The sandbox Review Gallery was regenerated from its local cache: all 2,552
scored records have a closest-other match and none are missing one. Fia's four
photos now visibly show Angelica at 0.32–0.46; Sophie's
`sophie_lloyd_image_7517978830184149119.jpg` shows own-core 0.29 versus
`Prospects/Lucia Reyes` at 0.35, labeled Review suggested while remaining in
Gallery. No photo files or category folders were moved.

Correction: the immutable Oct 21 `Source` snapshot already contains
`Potentials/Fia Hadley`; the sandbox operation described above was
category-only and did not create that cluster or route its photos. It is not
the pre-cluster state from the earlier run. To test the user's hypothesis
without using Fia as a reference identity, the four source photos were
counterfactually treated as incoming Pool candidates against Angel/Sister
cores only. Their within-group pairwise scores are 0.602–0.795; the four-photo
cluster centroid scores 0.461 to `Angels/angelica`, with the next Angel/Sister
core (`Sisters/Draknara`) at 0.159. Thus the hypothesis is consistent with
the numbers: a 0.55 cast-match gate would miss this group, and the old
1–4-photo fallback could classify it as a Potential. The available artifacts
do not record the exact earlier assignment-time candidate set or thresholds,
so this is a counterfactual, not proof of the historical route.

The shared reconciliation was then run as a read-only counterfactual with
Fia absent from identity cores and all four photos treated as Pool input. The
draft 0.40 small-group cast-review experiment held all four for
`Angels/angelica/review`; no assignment or file move was applied. The same
test on source groups yielded a 7-photo Jacinta cluster as a Model at 0.484
to Angelica, a 5-photo Jacinta cluster as a Prospect at 0.392, and Freya's
6-photo cluster as a Model at 0.535. Sophie split into 14-, 16-, and 8-photo
Prospect clusters with best cast scores 0.157–0.236, plus one held single.
These reruns exclude the current Prospect/Potential cores; cluster names are
synthetic and outputs are suggestions, not applied assignments. They show
that Jacinta/Freya's groups can qualify as distinct Models while Fia's
four-photo cluster is held for Angelica review. The original run's exact
reason still requires its original run manifest/log, which is not present in
the current sandbox evidence.

Oct 21 hierarchy-rule experiment: the previous classifier applied the 1–4
usable-photo Potential rule before the 5+ Model rule. Draft policy
`2026-10-21.2` now tests a separate `smallGroupCastReviewMinimum` of 0.40,
matching the existing lower edge of the Model band. A 1–4-photo group at or
above 0.40 becomes a Review hold candidate before Potential classification;
the best cast folder is recorded as a proposed `<identity>/review`
destination. Five-or-more-photo groups at 0.40–<0.55 can still classify as
Models, and groups below 0.40 keep the current Potential rule (with the
existing >=0.30 visual-review flag). This is deliberately a draft experiment,
not a claim that score proves same-person identity. A second cast match within
the configured 0.10 margin makes the candidate ambiguous instead of selecting
one Review destination. The read-only post-state preview identifies 19 small
groups with one proposed cast Review destination and 5 ambiguous groups; it
does not change folders or files. The shared evaluator also changed
reconciliation so blocked Angel/Sister candidates remain available to form a
candidate cluster instead of being prematurely held one photo at a time.
The Fia/Jacinta/Freya/Sophie counterfactuals above exercise the incoming-pool
path; all proposed placements remain unapplied.

Oct 21 correction completed: a **true clean sandbox rebuild** is now installed
and hash-checked in Working. Run
`_sandbox-state\clean-rebase-20261021-2210` started an empty embedding cache,
used only 21 Angel/Sister identity cores, and flattened all 1,155 source
Model/Prospect/Potential photos before matching. Old memberships were not
references, including for held photos; old names were retained only after
grouping. An initial preview was corrected and replanned from its own fresh
measurements, not an older identity cache. The saved `run.json`, `photos.csv`,
and `report.md` record the exact inputs, settings, destinations, hashes,
initial per-photo cast matches, and decision reasons. Previous category
trees remain under the run's `previous` directory; undo is available.

Actual output: 35 candidates entered Angel Review, 17 entered Sister Review,
317 entered Prospects, and 786 entered Potentials. There are 27 Prospect and
698 Potential folders, with no Models under these exact draft values.
This 0.55 clustering baseline is heavily fragmented and is
**not accepted production behavior**; structural planning/integration defects
also contribute, so lowering one threshold is not a complete fix.
Of the 1,155 photos, 591 are in Gallery
and 564 are in Review. Fia Hadley's four photos are all physically in
Angelica Review, excluded from her core; their cluster's cast score was
0.4294 in this global clean-run scoring space. Three of Amara Berkley's four
photos also entered Angelica Review; one remained a separate Potential.
Sophie's 39 source photos no longer remain one identity: 9 are in the
retained-name Sophie Prospect, 2 joined Neve Granger, 4 formed another
Potential, and the remaining photos were held or separated individually.
These are actual global-run outcomes, not the earlier isolated counterfactuals.

Both sandbox galleries were regenerated: 817 displayed identities and 2,667
photos. All 1,947 photos with an own-core score have a closest-other match;
Review-only identities can have no own core. The ordinary reconciliation
preview immediately afterward examined 564 Review candidates and proposed
zero assignments under the draft policy; nothing further was applied. This
is not proof of incremental convergence, because draft status blocks automatic
routing. Post-rebase calibration/folder diagnostics took 13.03 seconds
(1,894 calibrated photos, 86/243 eligible folders evaluated, 1,700 per-photo
folder scores); the full identity-core audit is saved beside them. Review
scores use their current library/core context and must not be substituted
for the recorded assignment-time scores. Production and immutable Source
were not changed.

Oct 21 scope reconciliation: the
[Oct 21 plan's unified contract](art/likeness-processing-contract.md#unified-processing-contract-oct-21-reconciliation)
now owns engine behavior across clean rebuilding and incremental intake.
Grouping, photo/group matching, classification, core evidence and action
authorization are separate decisions; cast protection is not a clustering
floor. The Oct 20 plan retains metadata, staged actions, UI and recovery
foundations, with integration/configuration work transferred rather than
duplicated. A clean-full production rebuild is a required, separately approved
deliverable after sandbox clean and incremental acceptance. The documented
repair order addresses configuration ownership, lost pair evidence, suppressed
proposals, artificial Review-only identities and legacy routine wiring before
another installed threshold trial. Values remain calibration candidates, not
production approval. This reconciliation changed documentation only; it did
not fix the engine, alter policy JSON or move any photos.

The catalogue foundation now has strict schema/reference validation plus
atomic read/write helpers. A read-only `likeness audit-core` command reports
trusted/provisional cores, score order and Prospect outlier candidates; it
does not move images and may update only the existing embedding cache. The
catalogue remains empty, so current matching behavior is unchanged.
The audit tests now cover stale crop hashes, duplicate source IDs, moved
catalogue folders, protected-only photos, small cores, and conflicting folder
or anchor ownership. Stable source IDs are verified through move/name-prefix
changes, scaled suffixes, crop-with-new-content, duplicate rejection and a
verified backup-copy/restore. Identity continuity is closed for these
originals-managed operations; transformations that discard source IDs remain
unsupported until explicitly mapped. No production thresholds or library
photos have changed.
The separate `people_gallery_review.html` view is available through
`bin\people-gallery-review.cmd`; it is local and read-only, includes Gallery
and Review photos, and provides score sorting, filters and content-cached
lazy thumbnails. It can stage identity-anchor, protection, Review,
Reject-to-Various and Review-approval actions to a versioned JSON download.
The view now defaults to person-grouped inspection, sorting each person's
photos from highest to lowest similarity. Review-only, low-score, per-person
and flat all-photo views are available; the low-score cutoff is adjustable.
Each group retains a visible comparison photo when filters hide it, while
workflow-selected photos, confirmed identity anchors and provisional
score-ranked references have distinct labels. The report remains read-only.
The review page has category-driven person selection, responsive
small/medium/large tiles, selectable head or chest-up crops named from each
master image stem and content key, and closest-other-folder evidence for
Potentials. The overview and full review now share identity sort modes:
Core identity first (anchors, then core members, then other scored photos)
and Highest identity score. The overview's first nine match the filtered
Gallery view in the review page; both use the same cached head/chest crops,
and its framing and sorting controls do not require a second thumbnail set.
Person links open the matching Gallery view in a new tab. Both pages use the
same category/person order, and `bin\people-gallery.cmd` refreshes them
together. Prime-start suitability remains separate from identity ranking.
Staged person renaming and explicit name swaps remain in progress.
The paired report was regenerated in place at
`B:\Sovereign Territories\_reports\likeness-review-20261020-final-grid`:
265 overview cards, all 2,667 full-review photos, and 5,334 cached head/chest
thumbnails. The overview links all 265 names to the correct person-filtered
review URL; all 853 displayed photos use the exact same head/chest cache
paths as the review data. Its HTML is 0.9 MB, with no missing referenced
crops. All 261 overview cards with photos were verified against their
person-filtered Gallery review order; four empty cards correctly have no
thumbnails. Both embedded scripts pass `node --check`. The older dated report
remains intact.
The read-only `likeness folder "Harlow Chase" --all` audit reports 100 usable
photos (97 agreeing, two borderline, one below 0.15). Its two-face photo
scored 0.00; one other image scores 0.39 against Harlow and 0.46 against
Camaris. Camaris's identity history records prior Prospect merges at 0.55,
0.49 and 0.49. These are good manual-review targets, not conclusive evidence
of incorrect identities; the identity catalogue has no confirmed anchors yet.
No thresholds or real-library photos were changed.

Oct 20 prospect-sprawl priority: the first read-only, per-photo Prospect/
Potential cast audit is complete; keep new ingest paused until its evidence
and uncertain-cast routing are reviewed. The report is
`B:\Sovereign Territories\_reports\library\rebaseline-20261020-cast-audit.md`;
its companion `prospect-cast-audit.csv` has 1,146 usable gallery photos.
`Angels/angelica` ranks first for 67 photos (12 scores at least 0.40, four at
least 0.45, two at least 0.50, none at least 0.55). It ranks first for all
four photos in Potentials/Fia Hadley and Potentials/Amara Berkley, three of
five in Prospects/Petra Wilde, and ten of fourteen in Prospects/Jacinta Alden. These
are provisional folder-centroid comparisons, not identity confirmation; a
photo's current peer-folder score is often higher. The whole-library preview
also flags Potentials/Lia Joyce (35 usable photos) for the five-photo category
boundary and Potentials/Wren Thorn (one usable photo) for former-cast history.
No photo or category changes were applied; thresholds are unchanged.
The report also contains 26 threshold-based reassignment suggestions and
three Junk candidates, all unapplied. The next work is visual review and
designing source-grouped staged Review routing; cross-Prospect/Potential
reassignment remains a later pass. The existing `likeness reconcile` input is
Review plus Various and still does not audit ordinary Prospect/Potential
Gallery photos.
The Oct 20 library report for review is
`B:\Sovereign Territories\_reports\likeness-review-20261020-1339\people_gallery_review.html`:
2,668 photos, 2,668 cached thumbnails; initial build 88.3 s and cached
regeneration 7.6 s. The grouped refresh is
`B:\Sovereign Territories\_reports\likeness-review-20261020-grouped\people_gallery_review.html`:
2,668 photos and thumbnails across 261 folders; 146 folders have a usable
primary reference and 21 images are selected by a workflow. The identity
catalogue remains empty, so no stored identity anchors are expected yet.
A real-library staged Review preview passed and confirmed
the source hash was unchanged; it was not applied. That run also caught and
fixed the SHA-1/SHA-256 manifest mismatch in the gallery export.
`bin\likeness-actions.cmd validate|preview` checks manifest schema, photo IDs,
content hashes, current folders, catalogue ownership and action conflicts.
`apply FILE.json --apply` now creates and verifies a backup of active library
files, configured inputs, workspace configuration and the catalogue before
revalidating and applying staged moves or metadata decisions. Every operation
is recorded with before/after metadata snapshots, and `undo [BATCH_ID]`
previews a reversal by default; explicit `--apply` backs up and reverses only
the newest unchanged batch. Tests cover file and metadata-only actions,
rollback on catalogue-save failure, stale state, selected workflow photos,
protected anchors, path containment and backup inclusion. No action was
applied to the real photo library; the tracked likeness catalogue remains
empty, and matching thresholds are unchanged. Folders outside the catalogue's
supported roots are view-only.
Oct 20 reconciliation increment: `likeness reconcile [--out FILE.json]`
provides a read-only combined preview of usable Review and Various candidates
against frozen trusted/provisional identity cores. It clusters both sources
together, supports Review-only runs, and can resolve remaining candidates
against fixed provisional clusters. Protected and duplicate-ID photos, plus
ambiguous or unresolved matches, remain held. The report does not include
Prospect outliers yet; those wait for Phase F1's report-only evidence. Focused
planner/CLI tests pass. No real-library reconciliation or photo move was run.
Phases E2-E4 are complete; E1 and E5 remain open.
The later Phase I covers Prospect/Potential name recovery and renaming.
Initial code trace: promotion keeps a recorded `z_` name when one
exists, but falls back to the fixed Angel slot name if it is missing; the
rename CLI is limited to Prospect/Potential folders and has no explicit
two-person name-swap flow. `people_index.csv` and `.md` are written by the
explicit `likeness index` command, not refreshed by rename or promotion. No
promotion regression test was found in the relevant art test modules. These
are investigation leads, not a confirmed cause for the reported name loss;
Phase I will reproduce and test before making behavior changes.
The user also reports that some original Angel/Sister `z_` files were created
empty, without a `name:` header; Draknora is one example. The current reader
falls back to the `z_` filename slug, but `likeness names` treats any readable
`z_` file as already present. Phase I will verify whether those legacy files
retain enough identity evidence and ensure promotion/return does not replace
that name with the fixed cast-slot name.

Oct 20 tooling structure: the new likeness metadata module and tests are in
`tools/art/likeness_library/`, wired into `bin\validate.cmd`. The initial
inventory found 32 top-level art Python modules, 29 internal imports and 19
launchers. The independent codex roster audit and its tests are now grouped
under `tools/art/audits/`; both focused test suites are wired into the standard
validation launcher and pre-commit. The connected likeness/library/gallery
cluster will be reorganized one tested subsystem at a time rather than moved wholesale.
Retirement is explicitly granular: retiring one unusable photo archives it
under `_retired/photos/`; retiring a person uses the existing operation to
return all photos to `Various`; `archive-list` remains a distinct whole-folder
archive. Markdownlint's maximum line length is now 1,000 characters.

## Decisions made

- **A card is defined once, in the codex** (`data/cards/**`, `codex-schema.json`). Art is built for it and linked by
  `cardId`. Gameplay and art data never define the same attribute; see `data/art/README.md`.
- **First series is Sovereign Dawn.** `cardId` (machine, stable) is separate from `collectionNumber` (`SD-###`, human).
  Products reference card ids or pools; they never copy card definitions.
- **10 elements plus Neutral, released in stages (revised Oct 9, 2026).** The MVP is **Darkness and Light only**, a small
  playable beta to test the whole flow with friends. The next cycle is **Fire, Grass, Water and Earth** (Grass joins the
  Fire/Water/Earth primal group), added as part of the real release; Ice, Lightning, Wind and Poison follow in story order.
  Elements are cosmetic identity in the MVP; the only matchup is the Light and Darkness duality.
- **8 rarity tiers** (Basic 0, Common 1, Uncommon 2, Rare 4, Epic 8, Legendary 16, Mythic 32, Transcendent 64 points).
- **Starter decks stay low-rarity (Oct 2026).** Starter heroes are Rare-Legendary "lower-level" heroes under the
  40-point budget. Bound heroes and dragons (Mythic) and sisters (Transcendent) are earned from packs, campaign
  rewards, or story beats; sisters are apex showcase cards. The budget does not change.
- Player-facing title is **Sovereign**, not "Player".
- **Angel pairing uses a shared two-stage Prospect score (Oct 19, 2026).** Candidates need at least five
  usable photos and 0.45 cohesion; the ranking combines likeness fit with a bounded photo-variety bonus
  (+0.02 at 10 photos, +0.04 at 15, +0.06 at 20+). The preferred likeness band remains 0.15–0.40.
  The pairing command, rebaseline preview, People Gallery, and full candidate report use the same score
  and saved-render evidence. Photo count is a proxy for available material, not pose variety. The score
  is generic for future faction pairings; Demon counterpart direction and bands remain undecided.
- **Art and video are data-driven (Oct 2026).** Pieces, cards and animation cards generate prompts; prompts generate workflows. Prompts
  are never hand-edited. Work is **studio** (light-grey backdrop since Oct 26: poses, heads, hair, armor) or **scene** (realm, background, effects; video
  counts as scene); everything goes to the one workspace per group (see the pipeline phases below).
- **Workspaces are tied to sets of cards (Oct 2026).** Each set has a *home* workspace (`homes` in `workflows/workspaces.json`): `Drakn Sisters`
  (the whole sister pipeline; final art is made there), `Sovereign Dawn Series` (the Sovereign Dawn card set), `Sovereign Territories` (the art and brand set and the `ST?_` templates),
  `Angel Primes`, and the planned `Drakn Bound` and `Elder Dragons`. A deploy goes to the set's home and nowhere else; a set with no home stops the command (a missing home once
  silently filled the brand workspace with 174 card workflows, and the workspaces cloned from it carried the leftovers). A workspace may also take a set on request, for a while, if it lists it under `accepts`:
  `Sovereign Territories` accepts any set (promotional videos for reels and feeds, a scene kept next to the art), `Sovereign Dawn Series` accepts the Drakn sets; you ask with `deploy -w` and remove the copy
  with `deploy --all -w` (whole-workspace reconcile) when you are done, and a workspace that neither homes nor accepts a set is refused. Only `active` workspaces with an install are written to. `Drakness` stays as a deliberate second copy of one
  sister for working through issues with `zz_` items, and any sister can get a temporary one. Hand-made `zz_Shots`, `zz_Curated` and `zz_Test` workflows are mastered in the workspace and never replaced, moved or
  removed by deploy. `deploy --all -w` removes what a workspace is not home for (only when every home workspace has an identical copy; to backup; empty folders pruned). Details and rules:
  [../workflows/README.md](../workflows/README.md#workspaces-one-home-per-set).
- **A hand-made workflow is never overwritten.** Anything tuned by hand is forked or pulled into `workflows/_curated/`; patterns that
  recur graduate into pieces, motions, transitions or templates.
- Prompt injection into ComfyUI workflows is automated; delivering rendered images back to cards is still manual (C1).
- **Variants are art editions of one card (Oct 2026).** `SD-001` stays the only definition; `art.variants` on the card lists editions
  (`shiny`, `holo`; tiers in `data/art/_schema/finishes.json`), each pointing at an art card that carries the same `finish`. A variant
  never changes gameplay; its code is `<collectionNumber>-<SUFFIX>` (`SD-001-HOLO`), derived, never stored. Shiny = recolour and sheen
  for every card hero; Holo = a re-authored edition with a title, ascended pose, upgraded items and a video. The foil/holo shader belongs
  to the client, not the baked art. Every card hero has a Holo (the ascended weapon descriptions are a start for equipment art).
- **One workspace per group, hero first, by pipeline phase (Oct 2026, replaces the per-sister workspaces).** `Drakn Sisters` holds every sister laid out
  `<Hero>/<phase>/...`: `1_Alpha`, `2_Studies`, `3_Layers`, `4_Wardrobe`, `5_Scenes`, `6_Finish` (`polish`, `final` skeletons per sister; upscale is not built yet),
  `7_Video`, and `Bench/motion` (a test run on any phase's image, not a phase). The other permanent workspaces are Angel Primes, Drakn Bound, Elder Dragons, Sovereign Dawn Series and
  Sovereign Territories (brand). A single-sister workspace is spun up only while needed and discarded; only `Drakness` is kept (and kept in sync) until her
  hand-made armor, clothing and scenes are covered by the generated set. The chosen image of each later phase is named `_00000` too (`<Hero>_Qwen_Scene_00000.png`
  feeds Polish, `_Polish_00000.png` feeds Final), so a skipped phase shows as a missing image. The card folders (`data/art/_sets/`), the prompts and the output all use these same phase folders (one layout everywhere). `comfy_workflows.py deploy --all -w` previews (and with `--apply` moves to backup) the workflows a workspace is not meant to hold. Every sister has
  a studio kit; first proven with Draknara: a studio kit (`data/art/_kits/<slug>.json`, built by `tools/generators/scaffold_sister_studio.py`) lists the A-pose
  bases, outfits, armor, motions and showcase shots that suit her class and element.
- **Three kinds of hand-made workflow (Oct 2026).** `zz_Curated` = older hand-written workflows and new ones written from scratch; `zz_Shots` =
  workflows tuned for a render (seed, Turbo or not), kept in the repo under `workflows/_shots/<set>/<Hero>/` with their subfolders;
  `zz_Test` = temporary. Generated workflows are never edited by hand.
- **A-pose bleed tests and real-world showcases (Oct 2026, in progress).** Celestial armor showcases let the A-pose swimsuit bleed through. Options
  under test: a `strip` instruction (`wardrobe/effects/strip/remove-original`, `replace-original`; the celestial strip-test cards were retired, the pieces and the optional `?{{STRIP}}` template line stay for other edits),
  a neutral base-layer A-pose (`<slug>-x-pose-base-layer`) and the user's own nude A-pose workflow (a shot). Also 13 real-world photo showcases per sister
  (`showcase/photo/glamour|romantic|daily`: catwalk, grand staircase, bed, beach, city street, bathroom selfie ...) to see how realistic she stays;
  template `showcase-photo-human.txt`, locations in `backgrounds/modern/`. Whether Turbo is worth it for the A-pose is a render question, recorded as shots.
- **Footwear in the A-pose (Oct 2026, decided).** The A-pose is barefoot by default, which keeps shoes out of every later outfit. One switch,
  `data/art/_settings/studio.json` `aPoseFootwear` (`barefoot` today, `signature` to bring back each sister's heels after a regenerate),
  plus `<slug>-x-pose-heels` cards for glamour work. Showcases are filed in families (`celestial`, `elemental`, `studio`, `editorial`, `photo/<mood>`).
- **Output folders follow card families (Oct 2026).** Cards, prompts and ComfyUI output folders are grouped by family below the stage
  (`scene/signature`, `scene/glamour`, `poses/lingerie`, `clothing/gowns` ...) and the output folder starts with the set and hero
  (`drakn-sisters/Draknara/scenes/signature/...`), mirroring `prompts/`; the rule lives in `tools/generators/art_layout.py` and is
  validated. A variant such as shiny or holo sits beside its main card, and one-card groups stay flat. See `data/art/README.md`.
- **Folders outside the repo (Oct 2026).** Originals live in `B:\Sovereign Territories\Sisters` (and Angels, Prospects, Artists, Various), hand-picked keepers in `...\Masters`;
  everything under `B:\Comfy-Desktop` is a transient copy. Each ComfyUI workspace has its own inputs (`ComfyUI-Inputs\<Workspace>`) and
  writes to a project output folder (`Sovereign Territories`, `Angel Primes` as a test bed, `Sovereign Dawn Series` for production), set
  in `workflows/workspaces.json`. The brand and marketing set (title, logos, icons, key art) will be the `sovereign-territories` set.
- **Brand, card art and video pieces (Oct 2026).** The brand set (key art, plates, title, logo, icons, two videos) lives in
  `data/art/brand/` and `_sets/sovereign-territories/`. Non-hero gameplay cards (units, pets, buildings, tactics, equipment, workers; 174)
  get mechanical card-art prompts from their own name, element and lore (`data/art/cards/sovereign-dawn.json`,
  `tools/generators/scaffold_card_art.py`, stage `card`); they are first drafts, not hand-directed art. Reusable video effect pieces
  (ambient, element, theme) in `data/animation/motions/` feed ten theme scene videos. Nothing from these has been rendered yet.
- **Showcase stage:** a studio-class shot on a coloured or magical backdrop (`backgrounds/studio/*`) with an effects line, between a grey
  studio render and a full scene.
- **Celestial armor and the Celestial finish (design, Oct 2026).** Every sister has her own signature celestial armor
  (`heroes/drakn-sisters/<slug>/armor/celestial-armor.json`): small ornate filigree plates in her metal and class/element motif, each a
  different shape (crescents, flames, leaves, snowflakes, shells, sunbursts ...), covering the area of a small bikini cup and a small
  front hip piece, held by magic alone with no straps or wire. The `celestial` finish (`SD-001-CELESTIAL`, rank 3 in
  `finishes.json`) is the earned top edition: unlocked by a sister's celestial quest chain rather than drawn from a pack, with some
  held back in packs for a small chance (rules are open decision O3). The codex shows a silhouette or masked teaser until it is owned.
- **Body contour on by default (Oct 2026).** `bodyContour` in `data/art/_settings/studio.json` adds a fit-to-the-incoming-body line (`fitted-contour`; `armor-contour` for the armor stage)
  to every outfit, armor, showcase and scene prompt for the female sisters; a card sets `components.body_contour` to another piece (`sheer-contour`) or `"off"` to change or skip it.
- **Key learning: the incoming image decides what bleeds through (Oct 2026).** Outfits fed a bikini A-pose kept the bikini (low-cut dresses were not low cut; celestial armor kept the
  straps). The chain is therefore: original photo, then the standard X Pose (a clean metallic-bikini, barefoot A-pose that also sets the bust and pose), then an edit-only `bare` stage
  (removal plus a small covering or none), then the other poses fed the bare image with the body contour on, then
  outfit, armor, showcase and scene, each fed the incoming image that gives the wanted result; documented in `docs/art/tutorial-art.md`. Complete scenes describe the outfit,
  staged scenes take a dressed image, and a semi-staged scene is a complete scene fed an A-pose that already wears a layer. FireRed versions of the bare study and celestial
  steps exist for overnight non-Turbo comparison; the best bare A-poses become the input for everything else.
- **Standard size and denoise defaults (Oct 2026, provisional).** Originals are padded to 944x1104 (`standardSize`), a Kontext bucket, so the Qwen chain keeps one size;
  FireRed's 1 MP resize lands on the same size. Generated workflows start at the high end of the range in their stage template (1.0 only for the Prime from the original
  photo; `denoise` in `workspaces.json`, tool `comfy_workflows.py denoise`); the edit stages now run at 0.8 to 0.95, see the Oct 8 decision below. Tuning rules:
  [art/comfyui-art-pipeline.md](art/comfyui-art-pipeline.md#denoise-is-the-key-lever).
- **The Alpha stage (Oct 2026).** The first workflows of a hero are not poses: they create her likeness, so they have their own stage and folder, `alpha/`
  (sorts first). Alpha 1 Prime (original photo to the bikini A-pose, standard figure), Alpha 2 Bare (Prime to bare skin: individual build, hair, eyes, skin and
  bust re-asserted; the figure look sits flat in `1_Alpha/2_Bare/`, next to the hand-made `Alpha_2_Bare_Skin` shots; the celestial experiment (kept: it becomes body armor) is Alpha 2b in `alpha/bare/celestial/`; the bare-chest study and the covering experiments were dropped Oct 11) and Alpha 3 Barefoot and Heels (Bare image back into the bikini on her own figure, `alpha/footwear/`).
  `Alpha_2_Bare_Figure` is the intended Bare step; the hand-made `Alpha_2_Bare_Skin` shots are temporary while it is tuned and are not kept long term.
  Bare, Barefoot and Heels are the three golden images, named `<Hero>_Qwen_Alpha_1_Prime|Alpha_2_Bare|Alpha_3_Barefoot|Alpha_3_Heels_00000.png` (the `_00000`
  sorts above the numbered renders); `poses/` now holds only variations fed the Bare image. Input roles: `photo`, `prime`, `bare`, `apose` (the Barefoot image), `heels`
  (`workspaces.json` `inputRoles` and `inputs`, `inputs set --prime`). Sisters and Angel Primes (Angelica and Angelo included) use it; dragons and bound heroes keep their X Pose in `poses/` for now. The Barefoot and
  Heels cards still use the photo-oriented `pose-female-human.txt`; an edit-focused template for them is open, as is the same for the other stages.
- **Individual physique, standard X Pose (Oct 2026).** The 10 sisters and 10 bound heroes each carry their own build (`physique`: `torso` and `arms` are new optional fields; the male
  schema stays `chest`/`waist` plus `arms`), merged from an external review (`docs/codex/heroes/*_physique.md`, `elder_dragons_details.md`); its colours, metals, prompt-assembly sections and
  invented ids were not adopted. The X Pose from the original photo keeps the standard lithe, slender figure (`figureProfile: standard`, text in `data/art/_settings/phrases.json`); the
  individual build is applied from the Bare stage on (`Body:` line), so it never fights the original photo, clothes or background. The 10 Elder Dragons gain structured morphology
  (`silhouette`, `scaleTexture`, `wingMembrane`, `hornsAndCrest`, `elementalVenting`) in our own palettes. Studio smile: new `studio-soft-smile` (A-pose and head default).
- **Two celestial looks and a two-step core (Oct 2026, ideation).** The original larger plates are kept as `celestial-plate-armor`; the new
  `celestial-skin-armor` is thin metallic design formed on the skin by magic (open filigree, form-fitting, skin showing through, her class and element
  motif). The `bare` stage (`Bare_*`) is an edit-only pass on a finished A-pose; `Bare_CelestialPlate` and `Bare_CelestialCore` (skin) produce a
  "celestial A-pose" that can be fed into scenes, showcases or other outfits to carry her celestial form into the picture. Later: Shiny and Holo
  editions add glow, a little more coverage and accessories, probably as a second pass on that image.
- **Theme scenes have two paths over one library (Oct 2026).** Every outfit, armor, jewelry, footwear, headwear and weapon item is a
  library piece, never inline text in a card (generic fillers such as "bare arms" excepted), so a scene can be built either way: a
  *complete* scene (`<hero>-scene-<theme>`) names all the pieces so the model has freedom and a scene can be tested at once, or a
  *pre-staged* path where a studio outfit card (`<hero>-armor|clothing-<theme>`) is rendered first and the `-scene-staged-<theme>`
  card only adds scene, effects and pose. Each sister has six themes (the 12 new packs plus the older ones); effects, expression and pose
  stay literal text on the card. Raven armor is now pieces (`heroes/drakn-sisters/drakness/armor/raven-*`).
- **Every bust is full, firm and lifted, on purpose (Oct 2026).** Clothing and armor that is applied to a flatter or lower body loses the bust line, so the Alpha images
  establish a lifted, crisp cleavage for every sister (shared `bustKey` for the Prime, each sister's own `bust` line for the Bare step through the `ownBust` key; the
  lines differ in shape and detail, not in lift), and the standard `fitted-contour` / `armor-contour` pieces (also `-male` variants, applied to male heroes) tell every
  outfit to follow and support the bust, waist and hips unless a card opts out. Explicit anatomical wording stays in the hand-made `zz_Shots`, never in generated files.
- **Angel Primes is the clean test bed (Oct 2026).** Twenty angels (ten female, ten male, humans only, no card, `testBed`) on a good-to-evil spectrum, one female and one male
  per element in each of ten pairs, each with a bonded non-dragon pet (`data/art/pets/angel-primes/`). New things (themes, backgrounds, creatures, clothing, weapons,
  motions) are tried here and only the ones that work are pulled into the Drakn workspaces; Drakness is no longer the test-everything hero. Roster, kits and the full
  set (about 179 prompts per female angel and about 105 per male angel) are in [../data/art/README.md](../data/art/README.md#angel-primes-the-clean-test-bed). Angelica and Angelo stay as the older pair
  (the only ones named Prime; their art slugs are `angelica` and `angelo`, like every other angel); every other angel has a family name, shared by the pair. Every angel owns signature items
  (weapon, armor, gown or attire, circlet, jewelry, elemental drift) under `heroes/angel-primes/<division>/<slug>/`, each built with `extends` on a library piece plus her element and alignment
  (written by `scaffold_angel_library.py`; her signature, battle, spell-calling, armor-stand and elegant-casting cards use them). The male angels now have the full set too (see the male wardrobe pack decision below).
- **Pieces can extend pieces (Oct 2026).** A piece may name a base (`"extends"`), carry only what differs, and use `{{BASE}}` or a leading `+` to splice the base text in: a standard
  silver necklace plus a hero's own details instead of a second full description. Validator-checked (exists, same kind, no cycle) and tested (`tools/generators/test_gen_prompt_extends.py`).
  `tools/art/extract_literals.py` moved repeated inline sentences (jewelry, anklets, effects, companions) out of 1,604 card slots into 67 pieces with every prompt unchanged. Still inline by design:
  generic fillers ("bare arms", "empty hands") and the long pose literals of the sisters' scenes (a motion piece needs many fields); converting more sister signature items to `extends` is open.
- **Frames, designs and shared poses (Oct 2026).** A base piece can be a frame with named gaps (`[[SLOT]]`); a piece that extends it fills them with `vars`, or takes them from one design file
  (`"varsFrom"`, kind `design`) so several pieces of one hero share one set of values. The ten sisters' four celestial armor pieces (plate, fitted plate, skin armor, skin suit) are now four frames
  in `wardrobe/armor/celestial/frame/` plus one `celestial-design.json` per sister (metal, breast and hip shapes, engraving, gem); every prompt is unchanged. Repeated scene poses and expressions became
  pieces too (kinds `pose` and `expression` in `motion/scene/` and `motion/expressions/scene/`, or in a hero's own folder): the 405-character lineup pose, the battle leap and the bond pose that all
  ten sisters (and every angel) carried inline. Still inline by design: generic fillers ("bare arms", "empty hands"), one-off pose sentences and each sister's own gown, robe and regalia wording (a frame fits
  them, but their grammar differs; do it when one is rewritten anyway).
- **Realism is a setting, not a rewrite (Oct 2026).** The default realm line says "a high-fantasy, Dungeons & Dragons-style realm ... living magic", which pulls Qwen toward illustrated, game-box art. A second realm,
  `realms/fantasy-cinematic`, describes the same fantasy backgrounds as a film still shot on location (real materials, natural light, subtle magic, with bans on cartoon, illustration and cel shading). A realm is
  chosen per card (`components.realm`), per hero (`art.defaultRealm`) or for a whole group (`_settings/studio.json` `realmByGroup`). Angel Primes, the test bed, uses the cinematic realm and grounded versions of
  the ten elemental realms (`backgrounds/fantasy/elemental/grounded/`); each angel also has a Signature (illustrated) twin in the old realm so the two looks sit side by side. The sisters are unchanged until
  you have compared renders. `python tools/art/style_audit.py` ranks the pieces that lean illustrated (the realm line, the elemental realms, forests, caves and libraries score highest; most other
  backgrounds are already grounded). Open: pick the look per set after the first comparison, rewrite the worst-scoring backgrounds, and decide where a card-like (cartoon) look is wanted on purpose.
- **Default images are pulled back from the workspaces (Oct 2026).** The photo and golden images a workflow loads are chosen inside ComfyUI (Load Image node) and live in `workspaces.json` (`photos`, `inputs`). `inputs pull` reads the choices back
  (generated Qwen workflows only; placeholders and other heroes' images ignored; unanimous per hero and role, otherwise `MIXED`), `status` flags `inputs-changed`, `setup` pulls first and `inputs reset` stops until a choice is pulled, so a reset cannot undo it.
  The ten women's photos and Angelica's were pulled this way. Angelica and Angelo now have the same Phase 1 and 2 as every other angel (the old `X_Pose` card and workflow are retired; her pastel bikini no longer carries heels).
- **Male wardrobe pack (Oct 2026).** Ten swimwear and underlayer pieces, twelve clothing sets (tuxedo, suit, military dress, trench coat ...) and one man's outfit for each of the 26 theme packs, written in
  realistic tailoring terms. The male angels now get wardrobe, theme, showcase and scene cards (about 105 prompts each, up from 57). Library pieces are written for women, so for a male hero the generator turns
  she/her into he/his/him in the finished prompt (`masculine()` in `gen_prompt.py`); before this the male angels' motion and hair prompts said "her". Male-angel themes use only male or unisex outfits,
  armor, headwear and jewelry; footwear, props and weapons unless tagged female.
- **One tree in every layer, with divisions (Oct 2026).** A group listed in `data/art/_settings/groups.json` files its work below a division folder
  (`angel-primes`: `female`, `male`, `pets`, `units`, `buildings`, `equipment`, `tactics`, `workers`, the Sovereign Dawn card categories with heroes split by sex). The same path is used for the identity
  (`data/art/heroes/angel-primes/female/seraphine.json`), the cards (`_sets/angel-primes/female/seraphine/...`), the prompts
  (`prompts/angel-primes/female/Seraphine/...`) and the ComfyUI output and workspace folders (`female/Seraphine/1_Alpha/...`), so the Angel Primes workspace is one tree for a
  whole test deck instead of a workspace per kind. The Drakn groups and the Elder Dragons stay as separate groups and workspaces (decided Oct 2026: ten story characters each, they
  will not grow); the Sovereign Territories set is expected to use the division scheme.

## Planned workspaces: what is left

The workspace tool skips any workspace whose `status` is not `active` or whose install folder is missing, so these can be prepared in the repo first.

| Workspace | Home of | Ready in the repo | Still to do |
| --- | --- | --- | --- |
| Drakn Bound | the ten bound heroes | identities and the `homes` rule | art sets and prompts (clone the sister kit: `scaffold-sister`), an install (clone Drakn Sisters), set `status` to `active`, then `deploy --all -w "Drakn Bound"` (brings its sets and removes the cloned sister copies) |
| Elder Dragons | the ten dragons (text-to-image plates, heads, lairs) | identities, lair backgrounds, the `homes` rule | dragon card sets (heads, lairs, a plate stage), the install, `active`, `deploy --all -w "Elder Dragons"` |
| FireRed workspace | the photoreal engine's copies (today local test files, not in git) | `--engine firered` builds, `refresh-firered` | decide whether it gets its own install or stays a folder in each home; a FireRed template check |
| Sovereign Territories set | title, logo, icons, key art, plates | 22 workflows, 4 curated pulled into the repo | divisions for units, buildings, tactics art; the Drakn videos are not published there (publish a set only when you want it: `publish`) |

Order: Drakn Bound first (its heroes mirror the sisters, so the generators already fit), then Elder Dragons.

## Open decisions

This is the earlier game/art decision inventory; check current canonical
contracts and owning plans before treating any row as unresolved today.

| ID | Question | Notes |
| --- | --- | --- |
| O1 | ~~3 or 5 elements in the first public release?~~ Answered Oct 9 | The MVP is Darkness and Light only; Fire, Grass, Water and Earth are the next cycle, added for the real release. The cost of one full element (seen from the sisters and angels) is the reason. |
| O2 | Does "exactly one hero per formation" survive? | Written before the art pipeline made a larger roster cheap. Revisit after a playtest. |
| O3 | How are vision cards obtained? | All 30 have empty `acquisition` today. Needs pack/reward/campaign rules, including the quest-earned Celestial edition, the pack-chance share and the codex teaser. |
| O4 | Transcendent format legality | 64 points exceeds any starter budget; decide special formats (Phase 2+). |
| O5 | Deck rule for Neutral cards | Neutral cards (tactics, items, utility, lower-tier cards, and the Angel Primes herald pair Angelica and Angelo) are meant to be playable in any deck. Write the rule (always legal, count limits, can a Neutral hero lead a deck) into the deck and combat docs. |
| O6 | Angel Primes spells and abilities | Not defined for any angel. The nearest art-side hooks are the signature weapon and the element's magic colour. |
| O7 | Story link between each angel and the same-element Drakn sister | Ally, mirror or rival; the alignment ladder (1 radiant to 10 fallen) is only the starting material. |
| O8 | Adopt `AP-###` into data | Proposal: women AP-001 to AP-011, men AP-012 to AP-022 (Angelica AP-001, Angelo AP-012). Needs a series entry and cards. |
| O9 | Roster page names | `sovereign_dawn_codex.md`, `angel_primes_codex.md` are rosters, not the codex (the JSON is). Rename to `*_roster.md`? |
| O10 | Wording to fix in Draknara | Her arms say "toned forearms without bulk" (a negation that names bulk). Left unchanged until you decide. |
| O12 | Video size and duration | Decided Oct 9: two templates, `ST6_MiniMax_Reel` (9:16 for Facebook reels, the default) and `ST6_MiniMax_Match` (the still's shape), picked by the card's `format`; 8 s, turbo on. The old 640x960 default squeezed the 944x1104 stills about 22% because the video model stretches its first frame. To do: try one clip from each (plan 8.5). Analysis in `docs/art/minimax-h3-video-templates.md`. |
| O11 | Move the Drakn Bound men to the 1_Alpha chain | They still use the older single `X_Pose` Prime card; the sisters and angels use standard figure at 1_Prime and the individual build at 2_Bare. |

## Agreed next steps (Oct 8, 2026)

Five steps (0 to 4), done in this order. Each one ends with a pause: a summary of what was done, then the go-ahead for the next. Step 3 is itself split into phases (3a to 3d) with a pause after each.

| Step | What | Plan |
| --- | --- | --- |
| 0 | **Done (Oct 8).** Commit and push everything | Four commits on `ideation/hero-roster-10-elements`: (1) tooling, schemas, launchers and docs, (2) art and animation data, (3) generated prompts, (4) workflows and `workspaces.json`; then push to GitHub. Backups (`workflows/.sync/`) stay ignored. |
| 1 | **Done (Oct 8).** Alpha test sets: `angel-primes/alpha/female` and `alpha/male` | Two reusable test-bed heroes in a new `alpha` division, so any photo can be tried as an angel without touching a real angel's folders or output. A small version of the phases (see below). |
| 2 | **Done (Oct 8), rolled out to the repo and Angel Primes; Drakn workspaces pending.** Higher denoise for edits that change a lot | Raise the denoise of the Bare, footwear, pose, motion and scene edits (0.7 holds the pose too tight); let the prompt's positive likeness text carry the likeness. Find what you actually used in the Drakness `zz_Shots` first. |
| 3 | **In progress: 3a done (Oct 8).** Signature items for Angelica and Angelo | The same definition and art as the other twenty angels: element and alignment, wings, pet, signature weapon, armor, gown or attire, circlet, jewelry, elemental drift, and the cards that use them. |
| 4 | Sisters' companions from the Elder Dragon definitions | The sisters' dragon companions are text copied into companion pieces and cards; the Elder Dragon identity files are not used. Make one canonical companion piece per dragon from its identity and let each sister's piece extend it with only the scene placement. See below. |

### Step 1: alpha test sets

- **Where:** division `alpha` of group `angel-primes`, one test-bed hero per sex (`data/art/heroes/angel-primes/alpha/<slug>.json`, `_sets/angel-primes/alpha/<slug>/`, `prompts/angel-primes/alpha/<Hero>/`, workspace and output folder `alpha/<Hero>/...`). Their identity is as generic as Angelica's and Angelo's (the reference photo's own face, hair and eyes, no fixed look), so any photo works.
- **What is in the small set:** Phase 1 complete (Prime, Bare, Bare chest, Barefoot and Heels for the woman; Prime and Bare for the man), Phase 2 core (head, face close-up, a few head and body views, two hairstyles), two layer tests, one clothing and one armor card, a few motions and two scenes. Enough to see whether a photo makes a better angel; not the 180-card suite.
- **Using it:** put the photo in the `Angel Primes` input folder, pick it in the Prime workflow's Load Image node, run Phase 1 and 2, and compare. If it wins, give that photo to an angel (`inputs --set` or the same pick in her Prime workflow, then `inputs pull`). `inputs pull` also picks up the test photo, so it never overwrites an angel's.
- **Built (Oct 8):** hero names `Female` and `Male` (folders `alpha/Female/...`, `alpha/Male/...`), made by `scaffold_angel_set.py --alpha` (`bin\scaffold-angels.cmd --alpha`) from library pieces only, with a short studio library (`scaffold_studio_library.py --small`) and a shared `wardrobe/capes/wings/white-angel-wings`.
  The woman has 23 cards and workflows (+2 FireRed scenes), the man 20 (+2): Phase 1 (Prime, Bare, and for her Bare chest, Barefoot, Heels; no 2b experiments), Phase 2 (head, face close-up, 2 head views, 3 body views, 2 hairstyles), 2 layer tests, 1 outfit, 1 armor,
  Glamour and Signature scenes (cinematic realm), 3 motions. Their inputs and photos are in `workspaces.json` (`alpha_female_photo_944x1104.png` and `alpha_male_photo_944x1104.png` are placeholders: pick a photo in the Prime workflow, then `inputs pull`).
  `gen_prompt.py --slug` now matches the hero folder only, so `--slug female` no longer means the whole `female` division. Not touched: every angel's folders, prompts, workflows, photos and output.

### Step 2: denoise

- **Today:** each card carries a hint (`~0.5-0.7`) and `denoise_for` picks the high end (0.7); a full redraw from the photo is 1.0 and drops to 0.7 when fed a golden image. At 0.7 the edit keeps the person and also the pose.
- **Plan:**
  - (a) Read the denoise values saved in the Drakness `zz_Shots` and curated workflows (Drakn Sisters and Drakness) to see what you settled on.
  - (b) Set the new values per stage in one table in `workspaces.json` (`denoise.stages`, over the card hints); proposed starting points are about 0.9 for Bare and footwear edits, motions and scene edits,
    tuned on one angel set first.
  - (c) Strengthen the likeness wording in the positive "Critical details" and fidelity paragraphs of the edit templates, because a higher denoise leans on the prompt.
  - (d) Apply with `denoise --reset` (preview first), which changes only the denoise widget in the repo and the workspaces, so seeds and inputs stay.
- **Risk to watch:** higher denoise loosens the likeness; compare a few renders per stage before regenerating everything, and keep hand-made `zz_` workflows untouched.
- **What you had used (read from the workspaces):** your hand-made Drakness armor edits (`zz_Curated_Drakness_Qwen_Armor_Bikini`, `..._Armor_Bone`) run at 0.9, and the Drakn Sisters `Alpha_2_Bare` shots at 0.8
  (one in the workspace); the older curated ones are at the template default. The generated defaults were 0.7 for edits and scenes, 0.6 for motion, head and hair.
- **Built and applied (Oct 8):** the range is in each stage template, not on the cards (the card `denoise` field is only a note), so the change is 16 template lines plus `denoise.golden` 0.7 to 0.9. New defaults (high end of the range):
  Bare, outfit, armor, clothing, scenes, showcases, body views and the golden-fed Barefoot, Heels and layer tests **0.9**; motion **0.95**; head and hair **0.8**; staged scenes **0.8**; Prime 1.0, final 0.8 and polish 0.4 unchanged.
  Full table in [art/comfyui-art-pipeline.md](art/comfyui-art-pipeline.md#denoise-is-the-key-lever).
- **Likeness in the positive prompt:** the Critical details block (hair, eyes, skin and the hero's own bust line, the same lines as the Prime) is now switched on for every edit stage in
  `TEMPLATE_KEY_DEFAULTS` (hair edits leave out the hair line, staged scenes keep eyes and skin only), and the `hair` and `scene-staged` templates got the slot.
  All 4,996 prompts were regenerated: 4,147 changed, and every changed line is the `Denoise` header or the added Critical details block (checked against git: 0 other lines).
- **Safety:** `denoise --reset` now keeps a denoise you set by hand in a workspace (a workspace file that differs from its repo copy is listed as `KEPT`; `--force` overwrites, with a backup) and takes `-w` to limit the workspaces. 5 new tests (43 in all).
- **Applied so far:** all repo workflows (5,274 denoise values, 3,883 prompt texts), the Angel Primes workspace (prompt text and 3,091 denoise values) and, on Oct 8, Drakn Sisters (1,911 aligned; 1,843 denoise values reset). **Not yet applied:** Drakness and Sovereign Dawn Series, which hold final art and may be in use. Per workspace, preview then apply:
  `comfy_workflows.py setup -w "<workspace>"` then `--apply`, then `comfy_workflows.py denoise --reset -w "<workspace>" --dry-run` and without `--dry-run`.
  `setup` only patches prompt text, so the workspace keeps its old denoise and `denoise --reset` lists nearly everything as KEPT (a hand-set guess).
  Compare against the repo's pre-Oct-8 values (`git show 2d23454d0:<path>`) to find the few that really were hand-set, then run `denoise --reset --force` (each changed file is backed up first) and put those back.
  In Drakn Sisters the only one was `Drakness_Qwen_Alpha_2_Bare_Figure` at 0.8, which was kept.
- **To check on renders:** that the 0.9 and 0.95 edits keep the face (if not, lower that stage's range in its template, regenerate, `update`, `denoise --reset`), and that the Critical details lines read well in the finished prompts.

### Step 3: signature items for Angelica and Angelo

- **3a. Definition. Done (Oct 8).** No cards are generated yet; this is only the definition, for you to review.
  - **Element and alignment:** Neutral (the eleventh element; added to the hero and pet schemas) and Balanced (neutral good), rank 5, as an eleventh pair beside the ten. Their palette is already pearl white and champagne gold, so the tone is "clean, with a quiet shine".
    A new `rotation` key (10) in their kits makes them take their own slice of every library pool instead of repeating Sandalyn and Baracel's rank-5 picks.
  - **Element tables:** material (soft white light, drifting pale feathers), motif (a single white feather within a plain ring), weapon family (polearms), the animation motion `feathers-drift`, and a new realm: `backgrounds/fantasy/elemental/meridian-vale-realm` (a high white-stone plateau) with its grounded twin.
  - **Identity:** each has a `profile` like the other angels (archetype: the first herald and the first sentinel; inspired by the messenger and the guardian angels; wings; pair; pet).
  - **Wings and pets:** pearl-white wings edged in champagne gold (his with dove-grey primaries); pets Plume (a pearl-white dove) and Ward (a lean pale hound), neither a dragon, with `companion` pieces for the scene slot and the two-way links to their angels.
  - **Kits** (`_kits/angel-primes/angelica.json`, `angelo.json`): three underlayers, three outfits, two armors, four motions, heels and a signature scene, picked to differ from the layers and clothing they already have; the paladin plate for her, the parade plate for him.
  - **Generators:** once a kit exists the normal kit builder takes over for them (it only adds what is missing, so their hand-picked cards stay); the "keep it pure" filter for lawful angels also skips shadow, umbral and raven pieces.
  - **To confirm before 3b:** Neutral at rank 5 for the pair, the two pets, and the wings.
- **3b. Signature pieces. Done (Oct 8).** The same six signature pieces as every angel (weapon, armor, gown or attire, circlet, jewelry, elemental drift), each extending a library piece plus their element and alignment tone, and the signature armor and gown wardrobe cards.
- **3c. Cards. Done (Oct 8).** The rest of the angel suite around those pieces (showcases, signature, battle, spell-calling and glamour scenes, theme scenes, video), keeping their hand-picked layers, clothing and modern scenes.
- **3d. Regenerate and verify. Done (Oct 8).** Angelica has 164 cards and Angelo 89, with the same signature pieces as every angel (picked by the kit's `signature` override: her paladin holy plate, spear, column gown and silver circlet; his full plate, halberd, long coat and laurel wreath).
  Validator OK, prompts generated (0 failures, no she/her in Angelo's prompts), workflows made for Qwen, FireRed and MiniMax, deployed to Angel Primes (3,386 aligned, 0 stale, 0 missing), Phase 1 and 2 audit 0 problems.

### Step 4: the sisters' companions from the Elder Dragon definitions. Done (Oct 8)

- **Result:** each dragon has two frames, `data/art/dragons/elder-dragons/<slug>/companion/<slug>-companion.json` (the identity's description, with `[[PLACEMENT]]` and `[[DETAIL]]` gaps) and `<slug>-companion-distant.json` (the opening and name only, for scenes that word the dragon themselves).
  The 20 sister companion pieces and the 20 sentences that scene cards carried inline (now 20 new pieces, 40 in all) extend a frame and fill the gaps with `vars`; the cards name the piece. `tools/art/dragon_companions.py` writes it all (re-runnable; `--apply`), and every conversion is asserted to join back to the old text.
  All 5,271 prompts came out byte-identical, so nothing changed in the images' wording yet; the gain is that an edit to a dragon's identity now reaches the frames, and the full-frame scenes through them.
- **Validator:** a sister's companion piece must extend a piece under `data/art/dragons/`, and a sister scene must name its companion as a piece, not type the dragon (2 mutation cases, both in `--quick`). Pieces under `dragons/<group>/<slug>/` are now validated as pieces.
- **Still hand-worded:** 23 scene texts describe the dragon their own way (distant silhouettes, close-ups), and 10 of them cite only one of its colours or miss one (for example Venomis, tarnished brass). They use the distant frame; review them when you want the dragons to match their identities exactly (`dragon_companions.py` lists them).
- **Original plan, kept for the record:**

- **Today:** each sister has two companion pieces (`heroes/drakn-sisters/<slug>/companion/`, for example "her aligned Elder Dragon, Terrador, a vast distant silhouette on the far ridge...") and some scene cards, such as the Draknara Bond scene, carry the dragon as an inline sentence.
  The Elder Dragon identity files (`data/art/dragons/elder-dragons/<slug>.json`: description, silhouette, scale texture, wing membrane, horns and crest, elemental venting) are not used by them, so the same dragon is described several ways and an edit to the dragon changes nothing in the scenes.
- **Proposed reconciliation:** (1) audit every sister companion piece and inline companion sentence against the dragon's identity; (2) one canonical companion piece per dragon, written from the identity (`data/art/dragons/elder-dragons/<slug>/companion/`, kind `companion`, the dragon as it looks in a scene);
  (3) each sister's companion pieces `extend` it and add only the scene placement with `+` (a distant silhouette on the ridge, towering beside her with its head lowered, ...), and the cards reference pieces instead of carrying sentences; (4) a validator check that a sister's companion piece extends her dragon's; (5) regenerate and review the prompt differences, which will be intentional wording changes where the dragon's own description now shows through.
- **Why this way:** the dragon stays defined once, in its identity, and what a sister adds is only what changes from scene to scene. The alternative, a generator that builds the companion text from the identity at prompt time, hides the wording and cannot be adapted per scene.
- **To decide at the start:** whether the canonical piece is written by hand from the identity or generated by a small tool (proposed: a tool, re-runnable, so a change to a dragon reaches the pieces), and how much of the identity belongs in a scene (proposed: silhouette, scales, wings, horns and venting, not the lore).

## Workspace sync and the zz_ reconcile (Oct 8)

| Workspace | State | What is left |
| --- | --- | --- |
| Sovereign Territories | 18 aligned, 0 stale | its 4 `zz_Curated` items are identical to the repo and their prompts are fully covered by the art data: safe to delete from the workspace |
| Drakn Sisters | 1,987 aligned, 0 stale | its 38 `zz_Curated` are identical to the repo; 25 shots kept; `zz_Shots/alpha/bare/Drakness_Qwen_Alpha_2_Bare_Skin` is a different seed from the Drakness workspace copy (see below) |
| Drakness | 284 aligned, 0 stale | refreshed and its denoise reset to the repo values (Oct 8); 37 `zz_Curated` and 5 shots are identical to the repo and now covered by the art data (see the reconcile below); `Armor_Bikini_00001` is in the repo and was added back |
| Angel Primes | 3,650 aligned, 0 stale, 0 missing, 0 install-only | 35 numbered saves are shots in the repo; the 62 clone leftovers were moved to `workflows/.sync/backup` (22 male `X_Pose` files with no prompt, and 40 MiniMax videos that were rebuilt from the `7_Video` prompts, which come from `data/animation`) |
| Sovereign Dawn Series | 174 aligned | nothing |
| Drakn Bound, Elder Dragons | planned, no install | see the planned workspaces table |

- **Numbered saves are candidates (revised Oct 9).** A workflow ComfyUI saved from a render (`Azaline_Qwen_Alpha_1_Prime_00004_.json`) keeps that render's seed. Left loose in the list it is a candidate
  (see the plan `plans/2026-10-09-finals-and-mvp.md`): `pull` keeps it in `workflows/_candidates/<set>/<Hero>/<phase>/` and `finals sort` files it in `zz_Candidates`; shots are what you save into `zz_Shots`. Moving a good seed into the art data (so the generated workflows carry it) is Phase 3 of that plan.
- **Two seeds, one name.** `Drakness_Qwen_Alpha_2_Bare_Skin` exists as a shot in Drakn Sisters (seed 517397163969845) and in Drakness (seed 119517098111188). A repo shot holds one, so `pull --only shots` now keeps the first and reports `CONFLICT`; rename one in its workspace to keep both.
- **The zz_Curated reconcile (Oct 8).** Every curated prompt was compared with `data/art`. Result: **hair 12 of 12** and **motion 8 of 8** trace to art pieces by their `sourceVariant`; the Bone, Raven, Iridescent and Gown armor and clothing were already folded in (the pieces note the prompt they came from); the X_Head and both X_Pose prompts are replaced by the Prime, Bare and head cards; the 4 Sovereign Territories prompts are fully covered.
  Four designs were missing and are now art: the violet **Chain Bikini** armor, the **Elegant** armor (ornate bikini armor under glowing waist drapes) with an **Elegant Pointed Toe** variant, and the **Bikini-Strap Gown**.
  They are reusable wardrobe pieces (`armor/bikini/chain-disc-bikini`, `ornate-bikini-armor`, `capes/drapes/ethereal-waist-drapes`, three heels, `clothing/gowns/bikini-strap-evening-gown`) in her palette tokens, plus four Drakness cards, with prompts and Qwen workflows deployed. The Raven boots gained the matching upper-left thigh band.
  **Not captured, to decide:** the per-outfit lipstick and nail colours (the curated prompts use Deep, Light or Midnight Violet by outfit; the identity holds one value each); the dimples line of `X_Pose_Original`; the Raven and Bone *battle stance* poses and the Gown_Pose wording (the closest are the Bench motion cards).
- **FireRed 1_Alpha everywhere (new).** Every 1_Alpha step (Prime, Bare, Footwear, 2b experiments) of every hero has a FireRed workflow beside the Qwen one (244 built), and the Angel Primes `alpha/female` and `alpha/male` sets carry the whole suite in both engines (23 and 20 each), all deployed to Angel Primes and Drakn Sisters (and the 9 for Drakness).
  The FireRed steps read the same input images as their Qwen twins, so a FireRed Bare starts from the Qwen Prime; pick another image in ComfyUI to run a pure FireRed chain. Which engine each phase should use is still a test, and the documents that name one are assumptions until you decide.
- **Filename case (Oct 8).** Git tracked 20 older-angel prompts and workflows as `Head_Face_Closeup` while the generator writes `Head_face_closeup`; a branch switch rewrote them and Angel Primes showed 20 missing. They are renamed to the generator's case. Many "missing" and "install-only" pairs that differ only by case point to this.

## Negations in prompts (Oct 9)

"Do not recolour" recoloured and "no pale areas" paled: a model reads a negation as the thing it names. A scan of all 5,475 positive prompts found **39,755 negation hits**, nearly all from a few shared sources (the angels' palette strings, the eye-effect pieces, the contour pieces, the sisters' build text, the studio lighting, the realms and the shared templates).
They are removed at the source (243 data files plus the hair-motion scaffold; about 50 rules, each dropping a tail whose positive half was already in the sentence) and all prompts regenerated: **0 command phrases ("do not", "never", "avoid") and 0 flip-risk phrases are left**; the generic review list fell from about 31,000 hits to about 360 (descriptive ones such as "without bulk"), plus 1,428 in allowlisted video prompts.
Examples: `do not recolour` (5,687), `do not alter undertone` (3,260), `no backlight or rim light` (3,300), `no gap between them ... rather than drooping` (2,540), `not glowing` (1,886), `no pale areas` (1,447), `no footwear` (1,299), `not squinting` and `no squint` (about 2,500), `nothing from the modern world` (929), `no breeze` became `still air`, and "Change nothing else: keep" became "Keep".
At the time, `tools/art/negation_audit.py` (`bin\negation-audit.cmd`) and `validate.cmd` enforced these phrase rules. **Dec 2, 2026 update:** the phrase scan is now advisory only; intended cleanup and preservation wording is reviewed in context, not rejected by a phrase match. Report patterns and excluded paths remain in `data/art/_settings/negation-audit.json`.
**Left on purpose:** the video prompts (no negative prompt on the video model), gameplay-card lore (the card owns it), brand text ("no text"). (The 2b covering experiments, which said "only these three coverings", were dropped Oct 11.)
**Also done (Oct 9):** "lightly enhanced" and "gently enhanced" in the angels' skin, hair and eye strings (24 identities) invited change as much as the old negatives did, so they now say "exactly as in the reference image".
They keep only the detail (evenly toned, healthy shine and dimension, crisp definition).
The eye string is now "irises in their natural colour ..." so it also reads correctly inside the glow pieces (it used to say "natural natural"). 3,260 angel prompts regenerated and deployed.
If one photo needs brightening, do it on that angel's own identity, not as a default.

### Positive-wording pass (Oct 11): what is fixed, what is flagged

The audit tool is a fixed word list and is **not exhaustive**, so the templates and the Alpha-path pieces were also read line by line. Fixed (positive text in the positive prompt, negatives left to the negative prompt):
the Bare templates ("remove all clothing, swimwear, straps ..." became "the subject appears exactly as described in the Result"), `head-human` and `polish-human` ("keep the wardrobe unchanged", "without changing it"), `scene-staged-human` ("unchanged"),
the pieces `bare-skin-study(-male)` ("nothing but", "unretouched"), `skin-tone-base-layer` ("shows no straps ..."), the celestial suit and armor pieces ("Not covered", "none is a cup", "unchanged natural skin"),
and about 15 one-off pieces and cards ("no headwear", "no visible pupil", "without bulk", "nothing in hand", "no bigger than a hand", "without fear", ...). The audit's REVIEW list is now 0.
**Flagged for a later pass (not changed, outside the Alpha path):**

| Where | Wording | Why left |
| --- | --- | --- |
| 20 drakn-bound cards (`_sets/drakn-bound/*/4_Wardrobe/armor/*-armor-default.json`, `5_Scenes/*-scene-signature.json`) | `"jewelry": "none, unadorned"` | a bulk edit of 20 cards; the heroes are not on the current path. Use a positive piece ("bare neck, wrists and fingers") when they come up |
| `wardrobe/effects/contour/*` (4 pieces) | "... unless this prompt says otherwise: ..." (2,629 prompts) | a conditional, not a negation, but it asks the model to reason about its own prompt; needs a test render before changing |
| `_templates/brand/harmonize.txt` | "must not change", "Do not add, remove or merge people" | a command in a positive prompt; brand text is allowlisted, rewrite when the brand set is rerun |
| Brand and icon prompts | "No text, no lettering" | left on purpose: a text-to-image prompt has no other tool |
| `Wearing: only a ...` (406 Alpha prompts) | "only" restricts rather than negates | it is how the Prime keeps one garment; review if the swimsuit bleeds |
| Every template negative prompt | long lists | the Qwen negative prompts are fine; FireRed has none, so test the FireRed output before adding more |

## Angel Primes: builds, colours, roster docs (Oct 9)

- **No body-builder women.** Camaris, Sandalyn, Remiah, Nyxene, Ravaelle and Haniya had strength wording (Sandalyn came out "ape" muscular). The women now vary by height, leg length, softness, curve and visible tone (petite Haniya; tall Gavrielle, Nyxene and Seraphine; curvy Camaris, Ravaelle and Sandalyn; medium Angelica; crisp abs on Remiah and Nyxene, soft on Ravaelle and Seraphine).
  None uses bulk words. Toned abs, arms and legs are wanted; the limit is a body-builder look. The men stay a deliberate mix of lean, heroic and heavy.
- **Sisters audited, not changed.** None of the ten uses body-builder wording and their tone vocabulary is kept. Only Draknara's "toned forearms without bulk" is flagged (a negation that names bulk). `drakn_sisters_physique.md` now mirrors the identity JSON (its palette and build text was out of date) and has a rationale and audit section.
- **Numbering and Neutral.** The angels are grouped women AP-001 to AP-011 and men AP-012 to AP-022 (Angelica AP-001, Angelo AP-012). Neutral is recorded in `sovereign_dawn_codex.md` as a deliberate element slot with no sisters, bound heroes or Elder Dragons, used for cross-element cards and the herald pair; the deck rule for it is an open question.
- **Colours forced.** All 22 angels now define hair, eye and skin colour (plus their negative lists), so the 1_Prime and 2_Bare prompts change the photo to match. Angelica and Angelo used to follow the photo; their colours are a first choice that can be edited. The bound heroes gained `hairColorNegatives` (they already forced hair, eyes and skin).
- **Standard male figure.** Male Prime cards get `figureProfile: standard` like the women (`standardFigure.male` in `phrases.json`; the scaffold sets it for both sexes). The individual build is applied at 2_Bare.
- **Audit.** `python tools/art/identity_audit.py` (`bin\identity-audit.cmd`, run by `validate.cmd`) checks every angel, sister and bound hero: colours defined and carried by the Prime prompt, the Bare prompt applies the build, no strength words on a female angel. The alpha test heroes follow the photo on purpose. Bound heroes still use the older `X_Pose` Prime card.
- **Docs.** New `angel_primes_codex.md` and `angel_primes_physique.md`; `ideation_codex.md` is now `sovereign_dawn_codex.md`. Series IDs fixed: Sovereign Dawn is `SD-###` (the roster wrongly said `ST-###`); the angels are planned as `AP-###` (proposal: women AP-001 to AP-011, men AP-012 to AP-022). The roster tables no longer carry art-progress columns; use `python tools/workflows/comfy_workflows.py inputs status`.
- **Angelica and Angelo keep their look.** Her Prime still wears the iridescent pastel colour-blocked bikini (rose, sky blue, mint, lilac) and nothing in the colour work touched it. His trunks said "iridescent" too; they now say "softly pearlescent" so the sheen is lighter on a male (tune `angelic-pastel-trunks.json` if they look odd when rendered; no male Prime has been rendered yet). Their identity notes were rewritten (they said the colours followed the photo).
- **Roster pages now match the data (Oct 9).** The pages in `docs/codex/heroes` had drifted from the JSON:
  the sisters' and bound men's palette and build text, the dragons' morphology, the pet column (the card's `companion` is the Elder Dragon's name), the dragon race, and the "prompt assembly" sections (the real prompt comes from the templates, bare feet are the A-pose default, the men wear a swim brief). All were brought into line, with the reason for each build written down (`drakn_sisters_physique.md` section 5, `drakn_bound_physique.md` section 5).
  `bin\codex-drift.cmd` (run by `validate.cmd`) now compares the roster tables, the sister, bound, dragon and angel pages with the cards and identities, so a change in the JSON that is not carried into the page fails the check.
- **FireRed refresh fixed.** `comfy_workflows.py make --engine firered` only refreshed the scene class, so the FireRed Alpha cards (1_Prime, Bare, Barefoot, Heels, 2b) and Finals stayed stale after every prompt change. It now refreshes every FireRed workflow that already exists (the class list only limits `--create`). 436 stale FireRed workflows were updated and 351 missing ones created under `workflows/.test/firered` (a local test engine, kept out of git).
- **Open decisions** are listed under O5 to O11 in the table above.

## Library gaps (audit of Oct 8)

`tools/art/library_audit.py` (`bin\library-audit.cmd`) measures where the library is thin, over-used or built from shortcuts, and is meant to be re-run as the library grows. **Over-use is the signal, not unused pieces** (pieces are written ahead of their scenes):
a piece doing most of a folder's work for many heroes means the look repeats, unless it is on purpose (a studio default, ten sisters in one base robe), which is recorded with its reason in `data/art/_settings/library-audit.json`. What it found, in the order to work through it:

| Order | Gap | Result | Still open |
| --- | --- | --- | --- |
| 1 | Robes | **Done.** 15 robes; each angel's robe scene matched to element | more robe families when a theme needs them |
| 2 | Over-used pieces | **Done for the angels.** Modern backgrounds (32, was 14), shared scene effects (18), flats and sandals (10 each), staves (8), wands (7) and the six armor families (+3 each) were filled and spread across the angel cards by element or rotation (238 cards); the audit is clean except for the allowlisted sharing | the Drakn Sisters still share their scenes on purpose (recorded in the allowlist); pieces nothing uses yet (8 helms, 7 cloaks, 6 bracers) are information only |
| 3 | Jewelry | **Done for the angels' occasion showcases.** 31 atomic pieces and nine sets; editorial, glamour and city-street showcases wear a set in each angel's own metal and gem (121 cards); the sets carry no belly ring so they suit gowns | move the remaining cards off the old bundles (`library_audit.py` lists them under SHORTCUTS); belly rings go on bikini and armor cards one by one; grow headwear (circlets, hats, hoods are 3 each) |
| 4 | Makeup and highlights | **Done to start.** 50 makeup looks (was 3) and 20 highlights (was 14); the female angels' 200 occasion showcases each wear a look, spread so no family repeats one | per-outfit lip and nail colour is not supported (one value per identity); only showcase and scene templates render makeup; more looks as trends move |
| 5 | Hair | 10 short styles added (6 male, 4 female) | the male angels' default hair is still the textured crop (allowlisted until their photos are chosen); add hair study cards for the new styles |
| 6 | Races | not started: seven non-human races are one `race.json` each | flesh out when the `{{RACE}}` slot is wired for bound heroes |

## Scenes: series, character and theme (Oct 8)

Scenes now have three tiers (explained in [data/art/README.md](../data/art/README.md#scenes-series-character-theme)): a **series** the whole cast shares for the marketing pictures (Lineup, The Dawn, The Bond, Robe, Casting, Battle, Enchanted Evening, Signature), **character** scenes unique to each hero, and **theme** scenes.

| Added | For | Count |
| --- | --- | --- |
| **Lineup** (the flat-backdrop group cut-out the sisters already had) | the 22 angels | 22 |
| **Duty** and **Quiet**, from the alignment rank: Vigil, Blessing, Judgment, Reckoning, Exile; Cloister, Garden, Study, Watch Fire, Ruin | the 22 angels | 44 |
| **Domain**: the element at work in its realm (11 recipes) | angels and sisters | 32 |
| **Craft**: what the class does (Shaman, Shadow Knight, Bard, Necromancer, Summoner, Wizard, Enchanter, Cleric, Druid, Magician, Alchemist) | the 10 sisters | 10 |
| **Celebration** from a new theme pack, by element: coronation, masquerade ball, midwinter festival, siege defense, victory feast | angels and sisters | 32 |

That is 140 new cards, each with a prompt, a Qwen and a FireRed workflow, deployed to Angel Primes, Drakn Sisters and Drakness. The recipes live in `data/art/_settings/scene-recipes.json` (add a scene type there, then `bin\scaffold-characters.cmd`); the validator checks every rank, element and sister class has one.
Also new: two realms (`fantasy-gothic` for the fallen and grieving, `fantasy-pastoral` for gentle scenes) and five theme packs (31 in all, with a new `ceremony` group).

**Realistic realms for every element and class (Oct 8).** Each sister now has her own country and place, in the library so the males and later common and uncommon cards can use the same ones:
- **11 element homelands** (`realms/<element>-lands`): red-rock canyonlands (Draknara), ashen volcanic badlands (Draknora), tidal coast and reefs (Draknisa), glacial highlands (Draknira), windswept highlands (Draknava), storm plains (Drakneta), ancient greenwood (Drakniya), mangrove bayou (Draknoxa), radiant uplands (Drakniss), fogbound moors and crypts (Draknare and Drakness) and the meridian highlands (the neutral pair).
- **55 country environments** (`backgrounds/fantasy/country/<element>/`, five per element, tagged establishing, road, settlement, weather and night) and **33 class haunts** (`backgrounds/fantasy/haunts/<class>/`, three per class, eleven classes).
- **A realm series for the sisters** (`5_Scenes/realm/`): Homeland, Wayfarer, Settlement, Weather and Nightfall in her own country, plus her class's Haunt, 60 cards; her Craft scene now also uses her class's haunt and her element's realm. All have prompts, Qwen and FireRed workflows, deployed to Drakn Sisters and Drakness.
- **The angels can opt in** to the same series (`scaffold_angel_set.py --realm`, 110 cards); not run yet, to keep Angel Primes quiet while you test.

**Marketing series, still to decide:** the series scenes are the same pose and template for everyone but each hero stands in her own element realm, so a composite needs either the Lineup (flat backdrop) or a shared backdrop per series scene. A "series cut-out" variant of The Dawn, The Bond, Robe and Casting on one common backdrop would make them composable like the Lineup; say if you want it.

**Still open (needs your thinking):**
- **More character scenes.** Each hero could have more: a scene per sister's lore, the pair (an angel with her paired angel), the pet's own scene, seasonal portraits at home, travel and adventure, sports and action, night city.
- **More realms.** Noir city, historic, desert and storm, and a place for each of the sisters' pets and dragons' lairs in the same realistic style; each with backgrounds, effects and wording of its own.
- **More themes.** Valentine, lunar new year, slavic winter, fey court, gaslamp, circus, jungle explorer; the audit does not cover themes yet, and theme makeup, jewelry and robes could extend the new library pieces.
- **Moving over.** The sisters' pieces and the older bundles can be rebuilt on the atomic pieces whenever you want; that changes their prompts, so it is a choice.

## Next work

The MVP data track and Oct 8 signature/companion work remain in the
[roadmap plan](plans/2026-10-12-roadmap-and-mvp-data.md). Deferred scene,
underlayer and related art/video tests are in the
[archived finals plan](plans/_archive/superseded-prompts/2026-10-09-finals-and-mvp.md#deferred-art-and-render-tests).
Neither holding plan is automatically selected by the
[current queue](todo.md).

## Data debt

- `data/decks/starter/starter-decks.json` has 26 card ids that do not exist and is built on the retired Fire/Water/Earth
  trio (old heroes Aria, Thalor, Gaia).
- `mythic-pack` and `monthly-reward-pack` reference nonexistent `HERO_MALAKAR_DEMON_OVERLORD`; packs name seven `cardPool`
  ids defined nowhere.
- `data/manifests/series-manifest.json` still describes the old elements and factions;
  `sovereign-dawn-card-list-mvp.json` says `cardCount: 131` but lists 135 ids.
- None of the 30 vision cards is in a deck, box, or MVP list (only the marquee list and collection checklist).
- `card-schema.json` was retired Oct 2026; `data/schemas/codex-schema.json` is the card schema.

### Generator and automation debt (hidden wording and defaults)

Fixed Oct 2026: the hero prompt wording that lived in `gen_prompt.py` (keep line, bust key, figure negatives, makeup and grooming lines, default breeze,
hairFrom text, "slim waist" and "slim, tapering thighs", card-art grandeur) is now in `data/art/_settings/phrases.json`. Still open:

- `SLOT_DEFAULTS` in `gen_prompt.py` (default expression, underlayer, footwear, sheen, background, framing by stage and sex) is code, not data; move it to a settings file.
- `TEMPLATE_KEY_DEFAULTS` (which details each template calls out up front) and the `FIGURE_FIELDS_*` order are code constants.
- `tokens_for_brand` hard-codes "a woman in ..." for the lineup; `tokens_for_cardart` and the card-art `SIZE` in `scaffold_card_art.py` hold wording and size in code.
- `comfy_workflows.py` `engine_prompt()` rewrites FireRed prompts (environment-first, magic `fx` line) outside the prompt files; its text is in `workspaces.json` but the rewrite is invisible in `prompts/`.
- Defaults derived in code rather than stated: nail colour ("Light <last word of primary>"), eyeshadow, magic and gem colours from the first accent when a hero omits them.
- The three templates still hold some fixed prose by design (studio lines, negatives); a template change is a deliberate edit, not hidden.
- The older studio and glamour expression pieces, and `motion/*` default expressions, still carry closed-mouth or sultry wording; only the A-pose and head defaults were changed.

### Schemas still to write

The validator's coverage report lists data with no fitting schema: packs (16 files, `pack-schema` matches none), boxes (3),
rewards (1), starter decks (1), manifests (4), collection checklist (1), card element-lists (7). For each, decide
whether to rewrite the schema to the data or the data to the schema; do it alongside D3.
Another ~30 schemas in `data/schemas/` (map, player, alliance, store, ...) have no data yet and are not needed
before the systems they describe; `docs/specs/*.md` holds their narrative notes.

## Deferred

- **Several input images per workflow (Oct 9).** The Qwen and FireRed templates accept three images, but the generated workflows wire one. Rendering weapons, backgrounds and wardrobe as separate images is a next phase of artwork, only if scenes as they are made today do not work; see Phase 3.8 of `plans/2026-10-09-finals-and-mvp.md`.
- **Asset delivery (C1).** The chain now reaches a ready ComfyUI workflow; it stops at the rendered image. Needs: where rendered PNGs live and how they are named,
  how the card's `portraitAsset`/`fullArtAsset` and each variant's `fullArtAsset`/`videoAsset` fields point at them, how Unity loads them (provisional
  card-art target 512x768, 2:3), and a validator check that referenced files exist. Running workflows through the ComfyUI API is
  still an option, see [art/comfyui-automation-proposal.md](art/comfyui-automation-proposal.md).
- **Animated card art:** static, animated (looping PNG or WebP) and video trailers are separate outputs; animated art plans are to be
  revisited. Videos are for reels, not the card.
- **Game animation in Unity (Oct 9).** Animated cards and in-game cut-scenes are a different approach from the Facebook-reel clips: PNG (frame) sequences that Unity plays, so each animation needs its own frame workflow and Unity import. Down the road, after the reel videos and the art phases; see Phase 8.7 of `plans/2026-10-09-finals-and-mvp.md`.
- **Foil shader (C2).** Variants are modelled (see Decisions); still open: the in-client holo/foil shader and its mask, finish drop rates
  (with O3), and a reserved tier above Holo.
- **Beyond-card art:** frames, icons, map tiles, battle UI, menus. Rendering quality is checked by hand with
  [art/output-qa-checklist.md](art/output-qa-checklist.md); the generator cannot judge images.
- **Thorne Art Studio:** a Windows tool for editing art JSON, previewing prompts and driving ComfyUI; assessed in
  [art/thorne-art-studio-proposal.md](art/thorne-art-studio-proposal.md). Build the command-line pieces first.
- **Art packs and dynamic ComfyUI prompts (Oct 2026):** zip packs of art JSON and custom nodes that assemble a prompt from a template plus
  chosen pieces at run time, both on one shared prompt library; proposal in
  [art/art-packs-and-comfy-node-proposal.md](art/art-packs-and-comfy-node-proposal.md). Recommended before the Studio app.
- Unity project scaffolding; mining signature pieces back into shared wardrobe/background components.

## Readiness gates

Do not say "MVP ready for Unity" until all pass:

- [ ] MVP, combat, deck, tutorial, and hub docs agree on the baseline.
- [ ] Data contracts in `data/schemas/` are mapped to the selected MVP subset.
- [ ] Starter deck, card inventory, encounters, and rewards validate against real files (blocked by Data debt).
- [ ] A small playtestable vertical slice exists with measurable acceptance checks.
- [ ] Phase 1.1+ work is kept separate from MVP work.

Optional later gates, not MVP: fusion, persistent HP/Mana recovery, equipment, crafting, PvP, complex stores, map
exploration, economy deployment, backend services.

## Documentation rule

One home per fact. Superseded docs are moved (`git mv`) into an `_archive` folder, never kept beside the current
version; `_archive` content is a recycle bin that is ignored as documentation and purged later (see
[README.md](README.md#the-_archive-convention)).
