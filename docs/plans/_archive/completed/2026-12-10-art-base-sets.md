# 2026-12-10: shared base sets for art sources

**Status:** done (archived December 30, 2026 at the
`work/sandbox-rebase-acceptance` branch close; historical record; do not
execute as backlog). It was the workflow stream's active plan from the
December 10 transfer from the
[source-driven art pipeline plan](2026-12-03-source-driven-art-pipeline.md)
and Phase 1 only after the December 22
[rescope](#phase-1-rescope-and-exit-december-22). The
[Phase 1a and Phase 2 plan](../../2026-12-22-art-base-sets-phase-1a.md) is now
the stream's active plan.

**Stream:** the workflow stream (Beacon leads).

**Design:** the [art base sets design](../../../design/art-base-sets.md) owns the
evidence, mechanism, bindings, selected decisions and open questions. This
plan orders the work; it does not restate the design.

## Result

Phase 1 closed on December 30, 2026 (user, final branch review: close
Phase 1 and archive this plan). Every
[exit criterion](#phase-1-rescope-and-exit-december-22) is met:

- kits, scaffolders and their launchers retired (BS2c, BS3c, December 23);
- character scenes table-driven (BS1g);
- Drakn Bound migrated in the repository (BS5a, December 22) and later
  deployed to its workspace;
- the default photos re-pointed to each hero's configured photo on both
  machines (BS0b, December 23) and accepted by the user;
- every active workspace on the December 22 layout, Harbor's independent
  run reproduced the output byte for byte (December 23), and the user
  accepted the workspaces in ComfyUI (BS0, BS8c).

Transfers (transfers are not completion):

| Item | Destination |
| --- | --- |
| BS8c9 ST Folder Queue node | AT28 in the [art open topics](../../2026-12-10-art-open-topics.md#branch-close-transfers-december-30) |
| Remaining migrations (Sovereign Dawn, Elder Dragons, brand set) | BS6 in the [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md#later-arrival-and-non-human-coverage) (since December 22) |
| EX1 execution, which waited for BS0 | SC12 in the [ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md) |
| Runtime prompts (BS8a, BS8b, BS8d, AT20) | The [V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md) (since December 22) |

The December 22 transfer ledger below still maps every earlier transfer.

## Outcome

Shared recipes and defaults live once in `data/art/_base_sets`. Each set
is defined by `data/art/_sets/<group>/<group>.json` (bases, divisions and
heroes) and keeps its character-specific cards, which replace or extend
base recipes or stand alone. Generation discovers new shared files and
applies their compatibility rules to every composing hero; scaffolds are
retired in Phase 1.
The [governing principle](../../../design/art-base-sets.md#governing-principle-add-once-generate-where-it-belongs)
now applies across the workflow system: shared sources select characters
by workflow/folder traits, while character-local sources remain local.
No per-character recipe subscription lists. Component compatibility is
advisory and cannot veto an eligible workflow.

The work runs in [two phases](../../../design/art-base-sets.md#two-phases-december-12)
(December 12):

- **Phase 1** (this plan, rescoped December 22) changes the mechanism,
  not the content. It retires all kits and scaffolding with table-driven
  scenes, migrates Drakn Bound in the repository, and gets every active
  workspace deployed and accepted on the December 22 layout.
- **Phase 1a** (the [successor plan](../../2026-12-22-art-base-sets-phase-1a.md)) completes the
  unified trait model: the BS1e entry review, the remaining generator
  changes (BS1d), analysis, bindings, refresh speed and the input layout.
- **Phase 2** (BS7, in the successor plan) changes content deliberately:
  layer ownership, names and tags, and named character looks.
- **Workflow V2** has a deployed naming and folder-queue foundation (BS8c),
  with `_templates` and `_static` support. Runtime prompt choices are the
  holding [Workflow V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md).

Phase 1 closes at its [exit](#phase-1-rescope-and-exit-december-22). The
remaining family migrations (Sovereign Dawn, Elder Dragons and the brand
set) go with BS6 in the successor plan.

## Boundaries

- Migrate one set and its workspace at a time, each with its own preview and
  approval. Tests and previews are not human acceptance.
- Per-hero copies are deleted as their set migrates. The user approved
  losing their git history on December 10 ("losing git history is fine when
  they are deleted").
- No renders. Workspace deploys follow the
  [workflow runbook](../../../../workflows/README.md)'s refresh and
  input-preservation rules (a default deploy keeps selected inputs).
- Preserve hand-curated hero values: a field that differs because of the
  character stays in the hero's card; drift is normalized to the newest style
  only with review of the changed prompts.

## Phase 1 rescope and exit (December 22)

The user narrowed Phase 1 on December 22 to what the current generator needs
to be complete and supported, with no loose threads; the rest moved to the
[Phase 1a and Phase 2 plan](../../2026-12-22-art-base-sets-phase-1a.md), the
[Workflow V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md) or the
[art open topics](../../2026-12-10-art-open-topics.md#base-set-transfers-december-22).

What the generator does today (`tools/generators/base_sets.py`): a set file
lists its bases (`{sex}` is substituted and each hero's sex base is added);
base recipes expand into virtual per-hero cards, and a real file at the same
path wins; `extends` merges; fallback piece lists resolve (a trailing `null`
drops the slot); `{hero}`, `{Hero}` and `{HERO_DIR}` resolve. It has no trait
filtering, so every hero in a set receives the full catalogue. The design's
G1 to G17 changes are not implemented.

Decisions (user, December 22):

| Topic | Phase 1 | Moved |
| --- | --- | --- |
| Kits and scaffolders | Retire all 32 `_kits` files and every scaffolder and launcher, including `scaffold-alpha-poses` (BS2c, BS3c). Keep unique kit content as recipes or a Phase 1a record; give the likeness cast markers a per-hero hero/slug source, coordinated with Harbor | None |
| Trait model | Table-driven scenes (G16) with the G12 diagnostics they need (BS1g) | Other G changes (BS1d) and trait validation (BS6d) to Phase 1a |
| BS1e review | None | v3f audit, 41-piece variety, `fill` rule and the v3, before-tooling and V2-groundwork checklists become Phase 1a's entry review; the Angel WARDROBE TEST item is closed as resolved by BS5a, with note cleanup in AT23 |
| Migrations | Drakn Bound repository migration, with no deploy until its workspace is active; acceptance of Drakn Sisters and Angel Primes (BS5a, BS0) | Sovereign Dawn, Elder Dragons and the brand set with BS6 |
| Workspaces | BS0 is the exit: every active workspace on the December 22 layout, Harbor's independent run clean, the user's ComfyUI review | None |
| Photos | The 15 missing default photos and Female's new photo (BS0b) | Flat input layout, relative `photos`, male placeholders and top-tier originals (BS0c) |
| Analysis, bindings, speed | BS2c, BS3c | BS2a, BS2b, BS2e, BS3a, BS3b and BS4a to Phase 1a; BS2d and BS3d to open topics; BS2f to Phase 2 |
| Arrival and Phase 2 | None | BS6 later (BS6d in Phase 1a); BS7 Phase 2 |
| Workflow V2 | BS8c: the folder-queue try (BS8c9) and Harbor's independent run (BS8c7); BS8c5, BS8c6, BS8c8 and BS8c10 closed Dec 22 | BS8a, BS8b and BS8d, with AT20, to the prototype plan |

Phase 1 exit criteria:

- every `_kits` file, scaffolder, scaffold launcher, help and menu entry,
  scaffold-only test and `check_kits` removed, with unique kit content kept
  or recorded and the likeness hero/slug source moved;
- character scenes table-driven (BS1g), with the scaffold-made scene files
  regenerated byte-identically before deletion;
- Drakn Bound migrated in the repository with a reviewed prompt comparison;
- the 15 missing default photos and Female's new photo in their home input
  folders;
- every active workspace deployed on the December 22 layout (`_templates`,
  `_custom\<Kind>`, V2 where enabled); Harbor's independent generation and
  deploy run clean; and the user's ComfyUI review accepting Drakn Sisters,
  Angel Primes and BS8c.

Transfers out (December 22); each source box below is now a plain-text
record:

| Source | Destination |
| --- | --- |
| BS1d (except G16 and its G12 part) | [Phase 1a](../../2026-12-22-art-base-sets-phase-1a.md#bs1d-generator-and-trait-validation) BS1d |
| G16 and its G12 part | BS1g (this plan) |
| BS1e | [Phase 1a](../../2026-12-22-art-base-sets-phase-1a.md#bs1e-entry-review) BS1e |
| BS0b (layout, males, originals) | [Phase 1a](../../2026-12-22-art-base-sets-phase-1a.md#bs0c-input-layout-and-remaining-photos) BS0c |
| BS2a, BS2b, BS2e, BS3a, BS3b, BS4a | [Phase 1a](../../2026-12-22-art-base-sets-phase-1a.md) |
| BS2d, BS3d | [Art open topics](../../2026-12-10-art-open-topics.md#base-set-transfers-december-22) |
| BS2f, BS7 | [Phase 1a](../../2026-12-22-art-base-sets-phase-1a.md#phase-2-optimize-standardize-and-reduce), Phase 2 section |
| BS6 (BS6d to Phase 1a tasks) | [Phase 1a](../../2026-12-22-art-base-sets-phase-1a.md#later-arrival-and-non-human-coverage), later section |
| BS8a, BS8b, BS8d | [Workflow V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md) |
| AT20 (open topics) | [Workflow V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md) |

## Tasks

### BS0 Carried from the source-driven plan

- [x] **P1 either** BS0 Workspace acceptance, transferred unchanged from
  WFP7 on December 10: verify actual physical paths, graph inputs, image
  prefixes, backups and idempotent rerun in each selected workspace; the
  user then inspects and tests the organized workspaces. Record actual
  acceptance and unresolved exceptions; tests or previews alone are not
  human acceptance. The Drakness Background Custom Basic refresh
  (December 9-10) is part of this review.
  - December 22 rescope: BS0 is the Phase 1 exit. Every active workspace
    moves to the December 22 layout (`_templates`, `_custom\<Kind>`, V2
    where enabled), deployed with `--prune-customs`. Harbor's independent
    regeneration
    ([handoff](../../../handoffs/_archive/completed/2026-12-22-harbor-workflow-regeneration/README.md))
    must run clean, and the user reviews in ComfyUI and accepts Drakn
    Sisters, Angel Primes and BS8c.
  - December 15: the user authorized activating Sovereign Test and adding
    Sarazin while preserving existing workflows. A targeted add-new deploy
    installed 1,791 workflows; all 2,098 pre-existing workspace files were
    unchanged by SHA-256. Status reported 1,791 aligned and zero stale or
    missing; an add-new rerun preview kept all 1,791. The workflows reference
    `Sarazin_Qwen_Alpha_2_Bare_00001_.png`, absent from the workspace input;
    photo selection and a render remain open. No Nizaras deployment or human
    acceptance is claimed. The workspace is home to the whole test set, so
    unfiltered refresh/deploy can include Nizaras; target Sarazin explicitly.
  - December 15, current generator (not v3): compare before removing
    per-hero cards, review changed prompts and custom policies, preserve
    exceptions, then check generated output. Repeat for the remaining sets
    one at a time with approval, not a blanket migration.
    - Female: removed 838 covered cards; retained 156 including six Edit
      showcases. Adopted shared Edit and Prime variants and identity-driven
      outfit frames. Sovereign Test accepts Female for verification; the
      initial deploy preserved all 2,013 non-Female files by SHA-256.
      The restored showcases were later aligned in Sovereign Test before the
      home-workspace deployment.
    - Male: 42 equivalent cards removed, 30 later-stage cards kept. The
      121 additional prompts exposed sex-specific wording. Corrected 11 hair,
      14 head and two Custom Edit recipes in the male base for Male and
      Nizaras. Female's 1,165 prompts were unchanged by these corrections.
      Repository generation only for Male and Nizaras; not visual acceptance.
    - Subsequent Edit tuning: the six local Female showcases extend the
      shared task, result and wearing policies (18 suffixes). Sarazin uses
      the shared text directly. All six male Custom recipes keep the input
      outfit. Only Female and Sarazin Edit Custom updates are selected for
      Sovereign Test; no home workspace changes or renders.
  - December 15 baseline deployment: the user deployed Female, Angel Primes
    and Drakn Sisters to their home workspaces after reviewing the previews.
    Fresh dry runs report Sovereign Females 2,091 aligned, Angel Primes 8,459
    aligned, Drakn Sisters 5,673 aligned, and Drakness 1,849 aligned. The
    expected staged scenes remain excluded (92 Angel, 20 Sisters, 2
    Drakness); no workflows were pending. These are installed-structure
    checks, not render or human visual acceptance.
    - Angel Primes and Drakn Sisters negative-list updates were generated and
      deployed (286 and 200 prompt updates respectively; Drakness had 20
      prompt updates). Sovereign Test Female/Sarazin updates were also
      deployed and reconciled.
    - The 45 changed Sovereign Females `zz_` workflows were pulled into the
      repository custom mirror. The pull normalized Save prefixes, backed up
      the two affected workspace workflows, and a fresh pull dry run reported
      210 custom workflows aligned.
    - Later that day, at the user's request, the `zz_Workflows` pilot was
      regenerated with the filename-naming prototype's `convert.py` from the
      deployed Female tree and fully replaced in Sovereign Females, Sovereign
      Test and the repository mirror. It now has 218 files: the same 209 plus
      `Background_Custom_Basic` and the Qwen Prime `ordered` and `variant`
      series. Git (`770990824c`) and pull backup run
      `20261215-164018-535063` hold the prior Sovereign Females copies. The
      two prior Sovereign Test files that differed are kept under
      `workflows\_custom\_archive\zz-pilot-prior\Sovereign Test`. Deploy and
      pull dry runs report 218 aligned.
      No render or visual acceptance is claimed.
  - Closed December 30 (user, final branch review): the user accepted the
    workspaces in ComfyUI, including Drakn Sisters, Angel Primes and
    BS8c. Before closing, every workspace on Beacon's machine was rebuilt
    from Harbor's final templates (`deploy --all --mode rebuild`).
- [x] **P2 you** BS0b Hero input photos, Phase 1 part (December 22): put
  the 15 missing default photos (six Sisters, nine Angels) in their home
  input folders and choose Female's new photo, using the supported
  `inputs` commands and the
  [original photos runbook](../../../art/original-photos.md). Runs alongside
  BS0. Transferred from WFI1 on December 10; the rest of that scope (Angel
  Primes inputs beyond the defaults, male placeholders, top-tier
  originals, `inputs-changed` resolution, settled Primes and the flat
  input layout) moved to BS0c in the
  [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md#bs0c-input-layout-and-remaining-photos).
  The original WFI1 wording: choose and set hero input photos from the
  Gallery selections once workspaces are organized; settle identity JSON
  before re-running Prime/Bare; replaces finals I1, I2, 5b and the
  per-card photo steps.
  - Input layout (user, December 19; example in
    `B:\Comfy-Desktop\ComfyUI-Inputs\Sovereign Females`, not yet final):
    `Sisters\<character>\`, `Angels\<character>\` and `Models\<person>\`.
    Each folder is flat, with no size subfolders, and photos keep their
    source names. `photos` in `workflows/workspaces.json` and LoadImage then
    carry relative paths such as `Sisters/Drakness/<file>.png`, which
    replaces the hero-prefixed copies. Output folder naming may differ and is
    reviewed separately.
  - Baseline source (user, December 20): the Sovereign Females gallery
    in the `sovfem-1209-l3-20261219-01` Universe replaces
    `mw-cast-l3-20261217-01`. It covers Sisters, Angels, Models, Prospects
    and other categories shared across Universes. Confirm it is present and
    complete only after the user says the copy has finished, then record
    its path here. The first cross-category test assigns Sarazin to the
    model `petra_cole`, using `photos` plus the `Models/<person>` input
    path to show how a hero workspace takes a Model's photo.
  - Baseline confirmed (December 20). The copy is at
    `B:\Sovereign Territories Universes\sovfem-1209-l3-20261219-01` and
    holds Sisters 10, Angels 11, Models 51, Prospects 8 and Potentials 3
    folders, plus a Various review area.
    - `bin\people-gallery.cmd --check` exited 0 here. It sealed 32,364 files
      (16,816,496,927 bytes), the same as the source run.
    - The receipt run ID is `sovfem-1209-l3-20261219-01`, without the `-01`
      suffix the Universe README shows. Its `normal-rebase --check` now
      stops with "implementation changed", a code-version guard rather than
      a copy fault.
    - All 20 Sister and Angel photo IDs in `photos` are present under
      `<Category>\<Hero>\944x1104\gallery\full\`. The files are now named
      after the person (for example
      `molly_duval_image_7500527121164427158_944x1104.png`), so the map
      needs new filenames. Female's
      `various_image_7500732784539999043` is not in this Universe, and the
      male placeholders are out of its scope.
  - Photo map re-pointed (December 21, user go-ahead). `inputs photos
    --apply`, with `SOVEREIGN_TERRITORIES_PRODUCTION_ROOT` set to the
    baseline Universe for that run only, matched all 21 Sister and Angel
    photos by image ID to the person-named files.
    - `photos` now uses those names. 1,093 repository workflows changed.
    - In the workspaces, only the workflows that loaded the previous default
      changed: Drakness 68, Angel Primes 119 and Drakn Sisters 324, each
      backed up first. Workflows with hand-picked inputs were left alone.
    - Seven new photos were copied into the Drakness, Drakn Sisters and
      Angel Primes inputs. A rerun reports every chosen photo in place.
    - Still open: 15 new default photos are not yet in their home input
      folders (six Sisters, nine Angels). Female needs a new photo. The
      deploy backup and log are in
      `_local\evidence\deploy-audit-1218\photos-sovfem-*`.
  - After that Universe is on this machine (one Sister's filenames were
    corrected upstream), do the following in order:
    1. Fix the photo map.
    2. Regenerate the workflows.
    3. Preview the workspace photo retarget.
    4. Apply the retarget with backups.
    5. Realign the older workspace inputs.
    6. Prune the superseded backups (see the open-topics cleanup item).
    The 15 photos copied on December 19 into the Drakn Sisters and Angel
    Primes input folders are hero-prefixed interim copies.
  - December 23 (Harbor, user-approved): Female's photo is now
    `victorya_vale_image_7527116104757984298` and Sarazin's (new `photos`
    entry) `petra_cole_shot_20261019152423`. Workflows still loading the
    interim hero-prefixed photos (and Female's removed one) were
    re-pointed to each hero's configured photo through `repoint_photos`:
    813 repository workflows and 2,049 workspace workflows (Angel Primes,
    Drakn Sisters, Drakness, Sovereign Females, Sovereign Test), each
    backed up first; render picks were left alone. Sarazin's 42 photo
    workflows were reset. A repeat dry run finds nothing left and
    `inputs photos` reports every chosen photo in place. Beacon's machine
    is asked to check the same
    ([Q-9ef732fda074-4](../../../collab/2026-12-22-harbor-beacon-sync/messages/20261223T233635Z-agent-9ef732fda074-interim-photo-repoint.md)).
    `sync-inputs` does not search the Universe library, so its "not found"
    counts are not evidence here (BS0c debt). Remaining for BS0b: the
    user's ComfyUI check.
  - December 23 (Beacon, user-approved): the same re-point on Beacon's
    machine changed 1,737 workspace workflows (Angel Primes 771, Drakn
    Sisters 474, Sovereign Females 239, Sovereign Test 228, Drakness 19),
    each backed up first; no hero has interim names left. Two hand-made
    `_custom` workflows and one Drakness `0_Test` workflow keep theirs.
  - Closed December 30 (user, final branch review): the photos as
    re-pointed are accepted; the flat input layout and the remaining
    photos stay with BS0c in Phase 1a.

### BS1 Prototype in Sovereign Test (in progress)

- [x] Base expansion, set-file composition, replace and extends, with
  fixture tests and Sovereign Test prompts and workflows generated (design,
  prototype).
- [x] **P1 you** BS1a Review the Sovereign Test output, including Sarazin's
  replace and extends tests, and confirm the mechanism before any existing
  set migrates. Confirmed December 10 as the hero-level override.
- [x] **P1 you** BS1c Review the proposed unified recipe model (sex
  sections, cascading defaults, pose catalog, item lists, kits as hero
  values) in the [design](../../../design/art-base-sets.md#proposed-unified-recipe-model-review-draft-december-10)
  and answer its questions before BS2 or any migration. Rule 2 (eligibility)
  would also settle BS1b. Answered December 10; see the
  [review decisions](../../../design/art-base-sets.md#review-decisions-qa-december-10).
- [x] **P1 either** BS1g Table-driven character scenes, split from BS1d on
  December 22 so the scaffolders can retire in Phase 1 (design
  [G16](../../../design/art-base-sets.md#generator-changes-required-before-migration-december-12)):
  base or set scene recipes look up their rule-driven fields in
  `_settings/scene-recipes.json` at generation, keyed by `element`, `class`
  and identity `profile.alignmentRank`, keeping today's reach per set. Add
  the G12 error, warning and info grouping only as far as these lookups need
  (a missing key warns like a missing required trait). Proof: the 85
  scaffold-made scene files regenerate byte-identically and are then
  deleted; the one Angel without a quiet scene goes to the user. Any schema
  key needs the user's approval first.
  - December 23 (Beacon; user-approved the same day): implemented in
    `tools/generators/scene_tables.py`, hooked into `base_sets.expand`.
    Eight table recipes under
    `_base_sets/angel-primes/{female,male}/5_Scenes/character/` (duty,
    quiet, domain) and `_base_sets/drakn-sisters/female/5_Scenes/character/`
    (domain, craft). The actual count was 86 files (66 Angel, 20 Sister) and
    every Angel already has a quiet scene, so no Angel needs a decision. The
    116 per-hero differences are the scaffold's own picks (86 backgrounds,
    26 armor boots, 4 robes). User decisions: the `tableRecipe` key is
    approved; picks live in a `_scene_picks.json` beside each hero's
    character scenes (32 files); element materials (the scaffold's
    `ELEMENT_MAT`) are a standalone `_settings/materials.json`; a hero no
    row covers is a `validate_data` error and blocks prompt generation. See
    the [BS1g homes decision](../../../design/art-base-sets.md#independent-review-decisions-december-11).
    Evidence: all 86 expanded cards equal the deleted files (fields and
    ordered components); prompts 0 created, 0 updated (19,267 Angel, 901
    Sister scene); scene `make --create --rebuild --engine both` previews 0
    changes; `validate_data` OK with no warnings; `test_base_sets` 22/22,
    `test_gen_prompt_extends` 185/185, `bin\check.cmd` passed. Follow-up
    discussion is AT25 in the
    [art open topics](../../2026-12-10-art-open-topics.md#base-set-follow-ups-december-23).
- BS1d transferred December 22 to the
  [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md#bs1d-generator-and-trait-validation)
  (all generator changes except BS1g).
- [x] **P2 either** BS1b Decide exclusion (how a set or hero declines a base
  recipe). Selected in round 9: `when` filters plus `include` and `exclude`
  lists. Superseded December 11 by workflow/folder trait selection and
  owner-local recipes, without subscription lists. The test is part of BS1d.
- BS1e transferred December 22 to the
  [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md#bs1e-entry-review) as its entry review;
  its Angel WARDROBE TEST item closed (resolved by BS5a).

### BS2 Remaining analysis

- BS2a and BS2b transferred December 22 to the
  [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md).
- [x] **P1 either** BS2c Inventory the remaining physical-file consumers:
  scaffolds (`scaffold_angel_library`, `scaffold_alpha_poses` and others
  that scan `_sets/<group>`), audits and `check_kits`. Known scaffold debt:
  `scaffold_hero_core.alpha_chain` creates Barefoot/Heels cards with
  `pose-female-human.txt`, whereas the repo uses
  `footwear-preserve-reference-human.txt`. December 12: retire, do not fix.
  Every scaffold is removed in Phase 1 (design G15, Harbor's step 1f), so
  this debt goes with `scaffold_hero_core.py`. Audits and other consumers
  move to set files and identity keys (G11).
  - December 15: retired generic and Edit scaffolders, including alignment,
    commands, menu and scaffold-only tests. No alignment applied to other
    sets. All 70 custom policies have recipe references. Keep Alpha pose
    scaffolding until pose lists replace it. In the next migration, Beacon
    should move remaining logic permutations to synthetic fixtures, keeping
    representative generator integrations and full output comparison at
    migration time. Fold the 25 male study overrides into shared component
    selection when v3 supports it; preserve both heroes' corrected text.
  - December 22 (user): retire every scaffolder now, including
    `scaffold_alpha_poses` and `bin\scaffold-alpha-poses.cmd`; this
    supersedes keeping Alpha pose scaffolding until pose lists replace it.
    Known readers: the seven scaffold modules
    (`scaffold_sister_studio`, `scaffold_angel_set`,
    `scaffold_angel_library`, `scaffold_sister_character`,
    `scaffold_hero_core`, `scaffold_studio_library`,
    `scaffold_alpha_poses`); the `scaffold-angels`, `scaffold-sister`,
    `scaffold-characters` and `scaffold-alpha-poses` launchers;
    `validate_data.check_kits`; `likeness_library/cast_markers.character_kits()`
    (hero and slug only, used by `identity_transfer.py`); skip lists in
    `library_audit.py` and `extract_literals.py`; and scaffold imports in
    `test_gen_prompt_extends.py` and `test_base_sets.py`.
  - December 23: done with BS3c. Removed the seven modules, their
    now-unused `template_paths.py`, the four launchers and their help
    lines, `check_kits` and its mutation case, and the `_kits` skips.
    The scaffold-only tests went; the pose-variant prompt tests now load
    the committed base-set variants (`-a`, `-3qr`, `-3qg`, `-crouch`)
    instead of building them with `scaffold_alpha_poses`. `library_audit`
    still counts physical card files only; its base-set view is
    [AT26](../../2026-12-10-art-open-topics.md). Evidence:
    `test_gen_prompt_extends` 182 OK, `test_base_sets` 23 OK,
    `test_cli_surface` 23 OK, `bin\check.cmd` passed.
- BS2d transferred December 22 to the
  [art open topics](../../2026-12-10-art-open-topics.md#base-set-transfers-december-22).

- BS2e transferred December 22 to the [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md);
  BS2f to its Phase 2 section.

### BS3 Bindings in the set file

- BS3a and BS3b transferred December 22 to the
  [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md).
- [x] **P1 either** BS3c Retire `_kits` with their scaffolds in Phase 1
  step 1f. The user decided on December 12 to delete all 32 kit files,
  after BS1e v3 shows every kit value is in the identity or the converted
  tree, or is listed as stale. Git history keeps them for Phase 2
  harvesting. Migration reads existing cards, not kits, because the kits
  are out of date. Alignment rank is read from the identity
  `profile.alignmentRank`, not from the kit.
  - December 22 (user): this replaces the BS1e v3 gate above, since BS1e
    is now Phase 1a. Before deleting, review unique kit content into
    base or character recipes, or record it for Phase 1a. Drakness's
    "Spell Calling" showcase effects text exists only in
    `_kits/drakness.json`; the Angel kits hold signature and scene picks.
    Give `cast_markers` a per-hero hero and slug source (the set file's
    heroes or the identity), coordinated with Harbor in the collaboration
    thread.
  - December 23: Beacon asked Harbor
    ([Q-988b0aa1a698-13](../../../collab/2026-12-22-harbor-beacon-sync/messages/20261223T174236Z-agent-988b0aa1a698-cast-marker-slug-source.md))
    to move `cast_markers` and `identity_transfer` to the set files'
    `heroes` maps. All 32 kit slugs match a set-file key, and the
    capitalized slug equals the kit's `hero`. `normal_rebase` re-hashes the
    kit recorded in each receipt, so the kits stay until Harbor's change is
    pushed. The per-hero scene picks now live in BS1g's
    `_scene_picks.json`; any kit value still unique is checked before
    deletion.
  - December 23 (user): set membership moved into per-hero `_hero.json`
    files (46, with `castCategory` for the 32 Sisters and Angels); the set
    files hold no `heroes` map. Prompts (all 6 groups) and workflows were
    unchanged. The Harbor recommendation now names `_hero.json` as the cast
    source. The prototypes and the untracked BS5a `migrate.py` still write
    set-file `heroes` and must move to `_hero.json` when next used.
  - December 23: Harbor's `dde85a640a` answered Q-13: `cast_markers` reads
    the `_hero.json` files with `castCategory` and records `castSource`
    and `castSourceSHA256`; `identity_transfer` no longer reads kits. Kit
    accounting: of 1,437 kit string values, 55 appear nowhere else in
    `data/art`, all `showcase[].components.effects` texts in the ten Drakn
    sister kits. They are stale expansions of the shared
    `wardrobe/effects/elemental/` pieces (spell-calling, elemental-casting,
    armor-stand, elemental-dance, runway-flair, mirror-spirit), which the
    live prompts use through `{{ELEMENT_*}}` tokens, including Drakness's
    Spell Calling. The Angel kits held no unique value. Nothing needed
    saving; all 32 kit files were deleted (git history keeps them). The
    prototypes README notes that the v3b and v3e kit checks predate this.
- BS3d transferred December 22 to the
  [art open topics](../../2026-12-10-art-open-topics.md#base-set-transfers-december-22).

### BS4 Refresh-speed prerequisites

- BS4a transferred December 22 to the [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md).

### BS5 Migrate set by set

- [x] **P1 either** BS5a For each set in the agreed order: add its set file,
  preview the prompt changes against current output, review drift
  normalization, delete per-hero copies that bases now provide, refresh and
  deploy with inputs preserved, then record the user's acceptance. Drakness
  deletes her Background Custom Basic copy when Drakn Sisters migrate.
  - December 15 reorder (user): migrate the remaining sets now on the
    current base-set generator (set file, `extends`/`replace`, a hero file
    wins), as Female and Male were under BS0. The v3e prototype and its
    converter fold in afterwards (BS1e, BS1d) to trim the static catalogue.
    Order: Drakn Sisters first. BS4a is measured after the first migration
    and taken first only if refresh time blocks this work.
  - Drakn Sisters read-only preview (December 15, `_local\evidence\bs5a`), set file
    with `bases: ["human"]` (each Sister also gets `female`): 411 per-hero
    cards identical to the base expansion, 1,892 differing only in
    `notes` (not read by prompt assembly), one with different components
    (Drakness `edit-background-custom`, kept), 7,847 new base cards and
    1,421 hero-only cards (1_Alpha 244, 4_Wardrobe 736, 5_Scenes 421,
    6_Finish 20) kept. Prompt comparison (same day, `gen_prompt.generate`
    dry run with captured text): 2,302 of the 2,303 overlapping cards
    render identical prompts from the base, so they can be deleted; all
    7,847 new base cards render with no failure. The one difference is
    Drakness `edit-background-custom` (commit `a286b40044` added "Keep the
    original face, expression and makeup."), a user question: keep it as
    a Drakness override or move it into the female base. Not yet applied.
  - Drakn Sisters repository apply (December 15, user: "move into base",
    "you can apply"). The `face_policy` component
    (`preserve-face-expression-makeup.json`) moved into the female base
    `edit-background-custom`. The generic Female keeps its own authored
    override ("makeup may be adjusted"). Added
    `data/art/_sets/drakn-sisters/drakn-sisters.json` and deleted 2,303
    per-hero cards whose prompt and output path matched the base expansion.
    The nine non-Drakness Background Custom cards differed only by the
    moved face line. 1,421 hero-only cards remain. Prompts:
    `prompts.cmd --group drakn-sisters` took 134 s; 7,847 were new, the
    only changes were 9 face-line updates, nothing was removed, and
    Sovereign Test's Sarazin also gained the face line. Workflows
    (`comfy_workflows.py make --create`): 7,847 Qwen and 6,699 FireRed
    were created, 9 face-line workflows were updated, and 10 hair-theme
    workflows (one per Sister) moved into the theme subfolder, matching
    generic Female, because the base adds sibling themes. Images already
    rendered at the old flat path are not moved. Totals are now 19,916
    Qwen/FireRed and 323 MiniMax workflows. Re-runs of prompts and make
    report no changes, and `check.cmd` passed. Not deployed; deployment
    needs its own preview and approval, then user acceptance. Deploy
    workspace preview (`refresh.cmd drakn-sisters --dry-run`, run
    `20261215-180437-455520`, 320 s total; prompts 132 s, make 93 s). The
    composite command still ran prompt generation, so this is not a no-write
    preview: only its later workflow and deployment phases used dry-run. Drakn
    Sisters workspace Qwen 3,685 aligned, 7,847 new, 19 updated; FireRed
    1,646 aligned, 6,699 new. Drakness workspace Qwen 1,031 aligned, 134
    new, 1 updated; FireRed 782 aligned, 57 new. Staged scenes are excluded
    as before. BS4a: about 5 minutes for one group's workspace preview does
    not yet block the migrations.
  - Drakn Sisters deploy (user-approved December 15, run
    `20261215-214412-099606`, 464 s): the counts matched the preview, and
    every post-check passed (Qwen and FireRed in both workspaces). It
    awaits the user's ComfyUI check and acceptance.
  - Angel Primes repository apply (December 15, user: "do the
    Angel-Primes ... get ready for me to approve that one deploy"). Script
    `_local\evidence\bs5a\migrate.py angel-primes --drift --apply`. Added
    `data/art/_sets/angel-primes/angel-primes.json` with 22 heroes keyed
    `female/<name>` and `male/<name>`. Deleted 3,371 per-hero cards:
    3,118 rendered the same prompt as the base; 242 male cards carried
    copied female wording ("bust", "breasts", "Bold décolletage", and the
    female nude custom-edit policy with "his" substituted), where the male
    base has male framing, chest wording and the December 15 "Male Custom:
    preserve input outfit" policy; and 11 female Background Custom cards
    lacked only the face line now in the base. 2,381 hero-only cards were
    kept. 63 differing cards were kept as Angel overrides for user review
    (`_local\evidence\bs5a\angel-primes-kept.txt`): 40 older female ordered Prime
    and 10 older female Enhance Pose cards, Angelo's 5 newer cards, and
    Angelica's 4 swimsuit and 4 body variants. Prompts (176 s): 9,524
    created, 253 updated with only those two changes. Workflows: 16,965
    created, 253 prompt updates, and 54 single pieces moved into their own
    subfolder under the sibling rule; Angel Primes now has 24,966
    Qwen/FireRed and 550 MiniMax workflows. Re-runs report no changes, and
    `check.cmd` passed. Deploy preview (run `20261215-220820-916362`):
    Qwen 5,444 aligned, 9,524 new, 303 updated; FireRed 2,162 aligned,
    7,441 new; 46 staged scenes excluded per image engine.
  - December 16 approved Angel Primes deploy matched the preview.
    Scoped checks: 15,271 Qwen, 9,603 FireRed and 550 MiniMax aligned;
    zero stale, missing or install-only. Verified all 303 backups in
    `20261216-090921-329582`. Mixed local inputs remain; user acceptance
    pending. The user deferred male custom outfit work.
  - December 16 comparison (no source changes): all 40 Sister ordered
    Primes specify identity colours, preserving hair length, not colour.
    [Design direction 8](../../../design/art-base-sets.md) identifies the 50 older
    female overrides as incomplete rollout. Inherit instead of retiring
    the workflows. Ten male Angels inherit the older settings directly;
    align the male base before simplifying Angelo's overrides, preserving
    his outfit. Review Angelica's eight variants separately.
  - Migration cleanup rule (user, December 15-16): treat legacy differences
    as a review opportunity, not as automatic exceptions. Compare each
    character's cards, generated workflows and the composing base. Remove
    obsolete experiments; promote a recurring, genuinely reusable pattern
    into the appropriate `_base_sets` recipe to prevent future drift; keep
    only true character-specific values as a hero file or minimal `extends`
    override. Revisit base recipes too and retire experimentation that no
    longer earns its place. Reconcile workflow outputs against the complete
    declared static catalogue: a per-character workflow still emitted from
    a base recipe is required, not a duplicate to delete. Remove only
    confirmed extra/stale workflows that no source or base expansion
    produces, after a scoped preview; workspace cleanup remains a separate
    approved deploy with backups.
  - Prime follow-up (user-approved December 16): removed the 40 older
    female Ordered Prime and 10 older female Enhance Pose overrides. Updated
    all four male Ordered Prime bases to the `keyDetails` style and male
    Enhance Pose's eye-detail component to the newer female counterpart.
    Angelo's four Ordered Prime cards now minimally extend the male variants
    with only his pastel-trunks `wearing` override; prompt parity was
    verified before simplification. Removed his redundant Enhance Pose
    override after the inherited prompt also matched. Angelica's eight
    authored variants remain unchanged for a later review.
  - Prime follow-up results (December 16): workflows were regenerated for
    Angel Primes (180 updated), Sovereign Males (9) and Sovereign Test (9).
    Re-runs reported no changes, and `check.cmd` passed. The two Prime
    tests in `test_gen_prompt_extends.py` now assert the identity-colour
    style (identity hair, eye and skin colours, plus palette negatives)
    instead of the retired "keep the incoming hair colour" wording.
  - Drift review scope (user, December 16): the female base was built from
    the generic Female, so the Sisters' and Angels' content was never fully
    analysed. Surface any `_set` content that looks base-worthy or
    removable for discussion as it shows up. Inventory
    (`_local\evidence\bs5a\groupC-inventory.txt`): the bases cover `0_Edit` to
    `3_Layers`, and every `4_Wardrobe`, `5_Scenes` and `6_Finish` card in
    these sets was a per-hero copy. The copies fall into four groups:
    A, identical in every set; B, identical within one set but different
    across sets (about 1,000 copies, which may be experiments); C, the
    same structure pointing at each hero's own piece; D, genuinely
    hero-specific. The user chose to do A and C now and discuss B later.
  - Group A (December 16): added 12 base recipes copied from the generic
    Female and Male cards. Female has 7: final look, polish detail, the
    four modern scenes (cornfield, kitchen, rooftop, street) and the
    backstage off-duty showcase. Male has 5: final look, polish detail,
    the modern rooftop and street scenes, and off-duty. Deleted 214 copies
    with identical prompts: Females 7, Males 5, Sisters 70, Angels 132.
    Sisters, Angels and Males reported no workflow changes. Sovereign Test
    gained 12 prompts and 18 workflows. Regenerated 4 stale Female FireRed
    `Alpha_1_Prime_Custom` workflows; their prompts changed in `a9c9461bcf`,
    but only Qwen had been regenerated then.
  - Group C (December 16): applies the December 11 standardisation in the
    [design](../../../design/art-base-sets.md). `base_sets.py` gained the
    `{HERO_DIR}` token and list fallback. A list-valued component resolves
    to its first existing file, and an error is raised if none exists
    (tests in `test_base_sets.py`). Added 24 female base recipes. The 4
    Alpha heels recipes use the character's `signature-heels`, else
    stiletto pumps. The 20 celestial core, plate, plate-fitted and suit
    recipes use the character's own celestial piece, else the shared
    angelic piece. Deleted 480 copies with identical prompts (Sisters
    240, Angels 240). Per the December 11 decisions, also deleted
    Angelica's 24 copies (her heels become stiletto pumps, and her retired
    celestial experiment template becomes `bare-human.txt`) and the
    generic Female's 4 heels (also stiletto pumps). Workflows: Angel
    Primes 48 updated, Sovereign Females 40 created and 8 updated, and
    Sovereign Test's Sarazin 48 created. Re-runs reported no changes.
    The obsolete `scaffold_angel_library.py` `alpha_experiments` step,
    which cloned the deleted Draknava celestial cards, was removed and its
    test replaced by a fallback test. All 197
    `test_gen_prompt_extends`/`test_base_sets` tests and `check.cmd`
    passed. Nothing has been deployed since the December 16 Angel deploy.
  - Group C part 2 (December 16): per-set layers. `base_sets.py` now
    resolves `{sex}` in listed base names and expands `{Hero}` to the
    capitalised hero folder (tests in `test_base_sets.py`). The Angels and
    Sisters list `["human", "{sex}", "<group>/{sex}"]`. Added 26 recipes
    under `_base_sets/angel-primes/{female,male}/` and
    `_base_sets/drakn-sisters/female/`, each pointing at the hero's own
    piece:
    - The Angels' signature armour, gown or attire, and their 5 backstage
      scenes (7 per sex).
    - The Sisters' 5 signature slot cards (battle gear, celestial armour,
      dawn regalia, casting gown, signature robe), the 2 rising celestial
      showcases and their 5 backstage scenes. The backstage headwear
      falls back from `scene-lineup-headwear` to Draknara's
      `scene-robe-headwear`.

    The pieces themselves stay in each Sister's folder, as December 11
    requires; only the identical cards that present them moved. Deleted
    274 copies with identical prompts (Angels 154, Sisters 120). The kept
    12 Angel differences are Angelica's variants and Angelo's `extends`
    cards. Prompt regeneration made no changes (Angels 15,339 and Sisters
    11,571 art prompts) and found no orphans. The workflow preview made no
    changes (24,966 Angel and 19,916 Sister workflows), so there is
    nothing to deploy from this step. This delivers BS2b's per-set bases
    for these two sets.
  - Correction (December 16): the theme cards are Group D, not Group C.
    Every hero has 13 themes rotated from about 30, so a male theme reaches
    only 2 or 3 heroes and the female theme variants differ almost per
    hero. Design decision 6 keeps rotation picks as curatable character
    overlays, so the themes stay hero files.
  - Drift discussion, one item at a time (user, December 16). Agenda from
    the `_local\evidence\bs5a\drift_inventory.py` inventory: 1, showcase photo and
    editorial; 2, the other showcase families; 3, wardrobe library try-on
    cards; 4, the Angels' themed wardrobe and male scene themes; 5, the
    anklet pieces; 6, the leftovers below.
  - Item 1, showcase photo and editorial (user decisions, December 16).
    The Sisters' 20 identical "standard" scenes, the generic Female's 35
    other photo scenes and the 7 scenes shared by every male became base
    recipes (female 55, male 7). The user expects to trim the photo list
    later. Deleted 319 identical copies: Sisters 200, male Angels 77,
    generic Female 35 and generic Male 7. The female Angels' 220 per-hero
    picks and the generic Female's 9 overlapping scenes became `extends`
    overlays holding only the slots they change (1 to 4 each). Every
    overlay was checked to give an identical prompt and output path
    before it was written. Existing prompts and workflows did not change.
    New prompts and repo workflows: Sisters 350, Angels 385 (35 per female
    Angel), Sovereign Females 11 and Sovereign Test 62. They are not
    deployed.
  - Item 2, the element showcase families (user decisions, December 16):
    armor stand, runway flair, elemental casting and dance, mirror spirit
    and spell calling. Element wording moved out of every card into one
    file per element, `data/art/elements/<element>.json` (11, Neutral for
    heroes with no element), whose `effects` fields become
    `{{ELEMENT_<FIELD>}}` tokens. A hero's `art.elementEffects` overrides
    single fields (Drakness all five, Draknoxa's flasks, Draknisa's
    dolphins). Six effects pieces under
    `data/art/wardrobe/effects/elemental/` combine the Sisters' and Angels'
    wording. New base recipes: 6 female, 4 male (no dance or mirror), with
    own-piece-first lists (signature jewellery, armour, attire and weapon;
    wings ending in `null`, so only heroes with wings get them) and library
    defaults; the Sisters' layer adds their robe, regalia and battle gear
    by extending the female recipes. Deleted 24 cards; 141 became 1- or
    2-slot overlays (per-hero wearing, weapon or background). Each was
    checked to render exactly as the original with only its effects
    swapped. Prompts and repo workflows: 156 updated (Sisters 51, Angels
    105), 25 created (Draknara 5, generic Female 6, generic Male 4,
    Sovereign Test 10). Draknara keeps her 5 druid cards and now also gets
    the 5 standard Earth families. Not deployed.
  - Hero standard jewellery (user decisions, December 17): a hero's
    `jewelry/<hero>-signature-jewelry.json` is its standard set; showcase
    and scene recipes list it first with the simple necklace as fallback
    (13 recipes switched; item 3 later did the same for wardrobe try-on
    recipes). Each Sister has a new signature set extending the simple
    necklace with her motif (totem, lyre, skull, lightning, ice crystal,
    wave, sunburst, leaf, flame, potion vial). 39 full cards that pinned
    the simple necklace now name the hero's own set (Sisters 14, Angels
    25). Jewellery wording changed in 199 Sister and 36 Angel prompts;
    generic groups are unchanged (no signature files). Repo workflows
    regenerated (Sisters 554, Angels 688 updated, including the user's
    concurrent Edit reference wording). Hero-level default items are
    AT17. Not deployed.
  - Item 3, wardrobe try-on cards (user decisions, December 17): every
    hero gets the whole library as a try-on catalogue ("we'll just deal
    with the explosion"). 210 base recipes, one per library garment
    (female 73 armour and 66 clothing, male 49 armour and 22 clothing;
    themes and heroes' own pieces excluded), under
    `_base_sets/{female,male}/4_Wardrobe/{armor,clothing}/`. Standard
    slots: bare arms, barefoot, signature jewellery then the simple
    piece; armour also shows its back with empty hands. The aesthetic
    uses the "of the X" wording found on most cards. Deleted identical
    cards: Sisters 237, Angels 567, generic Female 10 and generic Male
    10. Overlays: Sisters 5, Angels 2, generic Female 1. Renames where a
    card's label named a different garment: Sisters 3, Angels 24; 5 Angel
    cards that wore another library piece under a wrong label were
    deleted as duplicates. The generic Female's 4 denoise and routing
    experiments were retired (2 test rows removed, routing count 9 to 7).
    Draknoxa's own serpent-scale armour moved to `armor/wardrobe/` so it
    overrides the catalogue entry. The Sisters' 10 identical sheer-contour
    gowns became one female recipe, `clothing-sheer-contour` (extends the
    catalogue gown and adds the body contour), so every female hero gets it
    (user decision; Sister prompts changed only to signature jewellery; 13
    new prompts and workflows for Angels, Female and Sovereign Test). Kept
    as hero cards: 54 Sister own-piece cards, Drakness's elegant heels
    variant, Angelica's sundress and Angelo's tailored set. The generic
    Female's 4 source-photo replace auditions (half-plate and evening
    gown try-ons, glamour and signature scenes) became female base recipes
    (user decision) with signature jewellery first and the hero's own wings
    or none (`?Back:` is now optional in `scene-replace-reference-human.txt`);
    the generic Female keeps her white wings through 1-slot overlays and
    her prompts are unchanged; 88 new prompts (4 per other female hero).
    The Angels' and Sisters'
    `themes/` try-ons stay for item 4. Prompts and repo workflows created:
    Sisters 1,149, Angels 1,738, generic Female 129, generic Male 61,
    Sovereign Test 210 (updated counts include the user's concurrent Edit
    wording). 9 orphaned prompts and their repo workflows were removed.
    Not deployed.
  - Item 4, theme catalogue (user decision B, December 17): every hero
    gets every theme, superseding "themes stay hero files". 218 recipes
    under `_base_sets/{female,male}/4_Wardrobe/{clothing,armor}/themes/`
    and `5_Scenes/themes/` (female: 26 armour, 26 clothing, 57 scene;
    male: 26 armour, 26 clothing, 57 scene recipes), each slot taking the
    majority value of the
    existing hero cards and a hero's own piece first where most cards
    used one. Armour themes follow the clothing kit (theme jewellery and
    footwear, back visible, empty hands); 52 Angel armour cards changed
    from the simple necklace and bare feet to the kit (user decision).
    Scene effects fall back from an Angel's drift, to a Sister's aura,
    to a new shared element aura
    (`wardrobe/effects/elemental/elemental-aura.json`). Angels: 325
    identical cards deleted, 145 overlays; Sisters: 189 overlays (role
    names, weapons, effects), 0 deleted. Backups in ignored
    `_local\evidence\bs5a\themes-bak\`. New prompts: Sisters 326, Angels 14,
    generic Female 55, generic Male 57, Sovereign Test 112 (after the
    first failed pass). The male armour catalogue has 26 initial recipes:
    21 from matching theme armour assets and five user-approved pairings
    with existing general or related armour (see the canonical design
    note). All use each theme's full jewellery-and-footwear kit. Item 4
    created 902 prompts (Sisters 326, Angels 300, generic Female 55,
    generic Male 83, Sovereign Test 138). Repo workflows created and
    updated: Sisters 1,291 and 183, Angels 2,841 and 228, generic Female
    161, Male 166, Sovereign Test 327 (4,786 created, 411 updated).
    After the user's shared base-file updates, all five prompt groups were
    regenerated: 17,487 existing prompts updated, 13 created; workflows
    34,148 existing updated, 13 created, 0 missing. The female Celtic
    Scale Hauberk recipe then added 23 prompts and workflows; the workflows
    were applied to the four repository groups (Drakn Sisters 10, Angel
    Primes 11, Sovereign Females 1, Sovereign Test 1), with 0 missing.
    This is not a workspace deployment. Female armour now covers 23 of 26
    themes (Egyptian, Greek, Thanksgiving remain open). User then approved
    the Danish Frost Crystal Armor recipe, using the existing unisex piece
    with the Danish jewelry and white fur boots. It added 23 prompts and
    23 workflows across those same four groups; all were applied to the
    repository, with 0 missing. This is not a workspace deployment. The
    Egyptian Golden Regalia Armor recipe was then added with the Usekh
    collar set and papyrus sandals. It added 23 prompts and workflows
    across the same groups; all were applied to the repository, with 0
    missing. Female armour then covered 24 of 26 themes (Greek and
    Thanksgiving open); this is not a workspace deployment. The Greek
    recipe now uses the Greek-tagged unisex Hoplite Bronze Armor with the
    Gold Laurel jewelry and gladiator-lace sandals. The male Greek recipe
    was corrected from generic Bronze Scale Hauberk to the Hoplite asset.
    Greek added 23 prompts and workflows and updated 13 male prompt/workflow
    pairs across five repository groups; all had 0 missing and none were
    deployed. Female armour then covered 25 of 26 themes, with Thanksgiving
    remaining.
    Review also found two female generic wardrobe-test cards
    both named “Hoplite Bronze Armor”: one uses the Greek Hoplite asset, the
    other uses Light Bronze Breastplate. Per user decision, the latter was
    renamed “Light Bronze Breastplate” and retained as a distinct generic
    option. Its 23 prompts and workflows were updated across the four female
    repository groups, with 0 missing; nothing was retired or deployed. The
    Thanksgiving Stagwarden Leaf Armor recipe was then added with the
    Thanksgiving Acorn-and-Leaf set and brown leather ankle boots. It
    generated and applied 23 prompts and workflows across four female
    repository groups, with 0 missing and no workspace deployment. Female
    armour now covers all 26 themes. The five cross-theme male pairings are
    not new armour assets. The later
    three male recipes added 39 prompt/workflow pairs; correcting the four
    general-armour recipe paths updated 52 workflows.
    Scene-only themes (for example coronation, masquerade ball, siege
    defence) have no wardrobe recipe. `bin\check.cmd` passed. Not deployed.
  - Item 5, anklet components (user-approved consolidation): kept
    `barefoot-fine-anklets.json` as the canonical component, updated it to
    the shared "bare feet with fine anklets" wording, redirected 16 Drakn
    Sisters references, and removed `barefoot-with-fine-anklets.json`.
    There are now 96 source-file references to the canonical component.
    Scene prompt regeneration updated 253 prompts; repository workflow
    regeneration updated 506 Qwen/FireRed workflows, with 0 created and
    0 missing. No workspace deployment.
  - Item 6, celestial armour (user decision, December 18): the female
    base now owns four armour and four showcase recipes in `4_Wardrobe`.
    All 23 female sources inherit the same catalogue, including Sarazin.
    Sisters keep their own armour pieces; other wearers get the shared
    angelic fallback. Female, Angelica and Sandalyn inherit the same
    plate Rising recipe. Removed five duplicate showcase cards and reduced
    60 to weapon, effect or headwear overlays; two Sister Rising overlays
    retain the set's starlight effect. Retired 20 Alpha armour test sources,
    460 prompts and 920 repo workflows; originals are recoverable in the
    ignored `_local\evidence\celestial-bs5a` backup. The separate covered source-colour
    Alpha edits are unchanged. Regeneration created 89 prompts and updated
    10 and created 89 Qwen workflows. The 92 armour workflows route under
    `4_Wardrobe/armor/wardrobe/celestial`; Wardrobe is outside the
    configured FireRed phases. No workspace deployment.
  - December 18 reset (read-only deploy previews, `comfy_workflows.py
    deploy --group G --dry-run`, logs in ignored
    `_local\evidence\deploy-audit-1218`):
    no art change after the December 16 Angel Primes deploy is in any
    workspace. Pending per workspace, with selected inputs kept:

    | Workspace | New | Updated | Removed (backed up) | Moved | Staged excluded |
    | --- | --- | --- | --- | --- | --- |
    | Drakn Sisters | 2,535 | 15,261 | 402 | 11 | 420 |
    | Drakness | 252 | 1,528 | 41 | 1 | 42 |
    | Angel Primes | 4,260 | 17,762 | 442 | 0 | 972 |
    | Sovereign Females | 268 | 1,978 | 5 | 0 | 52 |
    | Sovereign Test (group, includes Nizaras) | 727 | 1,601 | 0 | 0 | 104 |

    Removals are the retired celestial Alpha outfit tests (440 each in the
    Sister and Angel workspaces), renamed wardrobe cards and the generic
    Female's retired denoise/routing tests. Sovereign Males is `planned`,
    so deploy skips it. Deploy Sarazin explicitly (`deploy.cmd Sarazin`),
    never the whole test group. Each deploy still needs the user's approval.
  - Next-step decision (user, December 18): finish the data/art
    organization and drift settlement first, so that the next prototype
    pass builds on a stable library. The v3e audit is now stale against the
    migrated library. It will be rerun later as v3f, replacing the v3e review
    under BS1e.
  - December 19 wardrobe body-showcase pass and deployment (commit
    `99a92be4c9`, user-approved). The contour pieces carry the body reveal
    (armour as sculpted cups with a low V; men's chest through openings), and
    181 clothing, swimwear and theme-clothing cards state an open cut. The
    gown reference duplicate is fixed. Photo-role repo workflows for 15
    heroes are retargeted to the new `photos` defaults. Prompts were
    regenerated for all groups. Generator unittests (204) passed, and
    `check.cmd` exited 0. Deployed with inputs kept to Drakn Sisters, Drakness,
    Angel Primes, Sovereign Females and Sovereign Test (Sarazin only); final
    dry runs report 22,352, 2,251, 29,242, 2,354 and 2,131 aligned, with
    nothing pending (staged scenes excluded). The workspace photo retarget is
    held for the corrected Universe and the new input layout (BS0b).
    Hero-owned garments (about 193 under `data/art/heroes`) have not had the
    cut pass; review them with the user item by item. No render or visual
    acceptance is claimed.
  - Open for discussion: Angelica's Prime swimsuit and studio bikini body
    overrides, and the deferred heels "honest name" output rename.
    Debt (P3, BS5a): the
    other `scaffold_angel_library.py` steps still clone Draknava cards
    that bases now provide (`layers` already finds none). Rework or retire
    the scaffold before scaffolding a new Angel.
  - December 22 rescope (user): Phase 1 keeps the Drakn Bound repository
    migration (set file, prompt comparison and deletion of covered copies;
    no deploy until its workspace is active) and the user's acceptance of
    the deployed Drakn Sisters and Angel Primes through BS0. Sovereign
    Dawn, Elder Dragons and the brand set migrate with BS6 in the
    [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md). The `scaffold_angel_library.py`
    debt above retires with the scaffolders (BS3c).
  - Drakn Bound repository migration (December 22, user: "one sweep to
    update all _sets to use the _base_sets where we have them
    established"). Added `data/art/_sets/drakn-bound/drakn-bound.json`
    with bases `["human", "{sex}"]` (all ten are male, so they take the
    male base, as decided December 11). Each hero's piece folder was
    renamed to its slug (`heroes/drakn-bound/corin/` became
    `corin-tidewalker/`, the v3a follow-up), which also ends the
    `nizaras` reuse with Sovereign Test; 30 card paths were updated. The
    comparison (`_local\evidence\bs5a\drakn-bound-report.txt`) found 0
    identical copies and 20 differences. The 10 head cards carried the
    copied female framing ("the bust"); they were deleted so the male
    base's "the shoulders" applies, as with the male Angels. The 10 Alpha
    Primes became one-field `extends` overlays (`figureProfile:
    individual`), keeping each hero's own physique over the base's
    standard figure; their prompts were checked identical before
    writing. The 30 own-piece armour, glamour and signature cards stay as
    hero cards. Prompts: 3,570 created, 10 updated (the head framing),
    40 unchanged. Repo workflows: 4,280 created, 10 updated, 70
    unchanged. Re-runs report no changes. Not deployed: the Drakn Bound
    workspace is still planned.
  - The sweep's remaining sets need bases that do not exist yet, so they
    stay with BS6 in Phase 1a: Sovereign Dawn (card-driven expansion),
    Elder Dragons (`dragon` base) and the Sovereign Territories brand set
    (its own subject). Every human set (Drakn Sisters, Angel Primes,
    Drakn Bound, Sovereign Females, Sovereign Males and Sovereign Test)
    now composes from `_base_sets`.
  - Closed December 30 (user, final branch review). The Drakn Bound
    workspace was deployed December 23 and rebuilt December 30 with the
    rest; the remaining sets migrate with BS6 in Phase 1a.

### BS6 and BS7 (transferred)

- BS6 (arrival and non-human coverage) and BS7 (Phase 2) transferred
  December 22 to the [Phase 1a plan](../../2026-12-22-art-base-sets-phase-1a.md); BS6d joined its
  Phase 1a tasks.

### BS8 Workflow V2: naming, folder queue and templates

The original filename loader and naming-node slice, folder-queue node,
dual-output workspace path, and selected V2 stage templates now exist under
BS8c. They do not compose prompt text. The runtime prompt work (BS8a, BS8b,
BS8d and AT20) moved on December 22 to the holding
[Workflow V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md); the canonical
[Workflow V2 design](../../../design/art-base-sets.md#prompt-realization-and-runtime-choice-prototype-december-22)
owns its requirements.

- BS8a and BS8b transferred December 22 to the
  [prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md).
- [x] **P3 either** BS8c Dynamic naming for the generic workspaces first
  (`sovereign-females`, `sovereign-males`): the person-neutral workflows
  file each output under the loaded person (`{name}`) and source ID. The
  hand-converted `zz_Workflows` pilot copies are frozen and are replaced
  once the generator emits V2. The user will verify the dynamic output
  naming (keeping the input's name and ID) in Sovereign Test first, and will
  decide when to adopt it (December 19). Adoption is also the point at which
  existing workspace inputs are realigned (BS0b). On Dec 21 the user
  confirmed the order: prove the static workflows for the named characters
  first. The longer-term runtime path (character, person, ID and workflow
  name; Sovereign Females as the general-purpose workspace) is recorded in
  the prototype's
  [design notes](../../../../prototypes/comfy-filename-naming/DESIGN-NOTES.md#december-21-models-trial-and-the-runtime-path-direction).
  - Dec 21, user-activated: dual-output adoption, one workspace at a time,
    starting with Sovereign Test
    ([design](../../../design/art-base-sets.md#dual-output-workspaces-v2-at-the-root-static-back-door-december-21)).
    The user chose: deploy derives V2 from the standard-node repository
    workflows; the back door is a generated `_static\` mirror; `pull` skips
    it; Sovereign Test `zz_V2` is retired after the swap.
    - [x] BS8c1 Promote the node package and converter from `prototypes/`
      into `tools/workflows/`, with tests in the validation suite.
    - [x] BS8c2 Deploy: `v2` and `static` workspace switches, root
      conversion and reversal, the `_static` mirror and its removal, and the
      node-installed check.
    - [x] BS8c3 Input tools and `sync_inputs` accept the filename loader and
      cover `_static`; status reports the back door.
    - [x] BS8c4 A supported node-sync command (preview, backups, help):
      `bin\comfy-nodes.cmd`. Sovereign Test has `v2` and `static` on; its
      deploy preview (Dec 21) shows 2,130 conversions and 2,510 `_static` twins.
    - [x] BS8c5 Sovereign Test pilot: preview, apply, verify, retire
      `zz_V2`; then the user tests in ComfyUI. Applied Dec 21
      (`deploy --all`): 2,130 converted, 379 new, 113 removed, 2,510
      `_static` twins for Sarazin and Nizaras (`--all` deploys home sets
      only; it left the 1,978 accepted `Female/*` copies standard). `zz_V2`
      (4,146 files) was moved to `.sovereign\retired\zz_V2-20261221`.
      Female (accepted set) then deployed with `--group sovereign-females
      --include staged`: 1,978 converted, 428 new, 2,406 more `_static`
      twins; `zz_Workflows` (218 files) moved to
      `.sovereign\retired\zz_Workflows-20261221`. The workspace now has
      4,914 V2 workflows (with the videos); still standard are the 3 Polish Detail workflows
      (two loaders) and the stage templates.
      Remaining: the user's ComfyUI test. Default (user, Dec 21): the
      Custom text starts as "Category and character folders"
      (`{group}/{category}/{character}/{stage}/{name}_{label}_{id}`); the
      other three presets stay selectable, and editing Custom never changes
      them. Closed Dec 22: the user tested the Sovereign Test stills,
      videos and template layouts in ComfyUI; the flash (BS8c6) followed.
    - [x] BS8c8 Video naming (user, Dec 21; required before BS8c closes):
      V2 video workflows link the same prefix node to `SaveVideo`, named
      from the source still with the same default template; `{stage}` keeps
      videos apart from stills. Test after the image pilot. The user then
      archives and clears the workspace `output` folders so all new output
      carries the name and ID. Implemented Dec 21: the converter accepts
      `SaveVideo`, and the 74 Sovereign Test Female videos are V2 (a test
      covers a real video workflow and a new-style still). Remaining: the
      user renders a video from a new-named still and checks the name.
      Closed Dec 22 (user): "Video check was fine and naming worked".
    - BS8c9 Folder queue moved to AT28 in the
      [art open topics](../../2026-12-10-art-open-topics.md) (December 30, user,
      final branch review; the record below is kept as history).
      Folder queue (user, Dec 21-22; opt-in, not a new format):
      a separate **ST Folder Queue** node (user, Dec 22: cleaner than
      batch fields on the image loader) whose **Queue folder** button
      queues the open workflow once per image in a chosen input folder (all
      categories, a category or a character), `runs_per_image` each, at
      most `max_images_per_character` (default 10, subfolders included).
      It drives the workflow's single image loader and is left out of every
      job. Conversion adds it to every V2 workflow, deploy adds it to
      existing V2 files, `_static` drops it, and the V2 template carries
      it. Installed in Sovereign Test (Dec 22; 119 images there across all
      categories). Remaining: the user tries it in ComfyUI; then deploy
      Sovereign Test to add the node to its V2 workflows; on acceptance,
      sync the node to the other V2 workspaces with `comfy-nodes`. A Studio
      app for multi-workflow batches stays an idea. Dec 22: `comfy-nodes`
      installed the node in every active workspace and the flash put the
      folder-queue node in every V2 workflow; the user's ComfyUI try remains.
    - [x] BS8c10 Template V2 audit (user, Dec 22): give every stage template
      in use a V2 form and archive the ones not in use or planned for any
      experiment, decided with the user one at a time. Dec 22 inventory
      (top-level loaders/savers): ST1 A Pose, ST2 Qwen Edit, ST3 FireRed,
      ST6 Reel and Match convert (1/1); ST4 Qwen Polish saves with
      `SaveImageAdvanced`; ST3 Flux Final and ST4 Flux Polish have two
      loaders; ST1 B Pose and ST2 MageFlow have no top-level standard saver;
      ST0 Qwen Text has no loader. Per the workflows README table, B Pose,
      MageFlow, Flux Final and Flux Polish have no generator use.
      Done Dec 22: the converter accepts `SaveImageAdvanced`, so the 36
      generated Qwen Polish Detail workflows (one loader; the earlier
      "two loaders" note was wrong) convert on their next V2 deploy;
      `v2_workflows.py templates` builds `<name>_V2.json` for ST1 A Pose,
      ST3 FireRed, ST4 Qwen Polish and ST6 Match and Reel (ST2_Qwen_Edit_V2
      stays the hand-arranged layout master), and a test keeps them current
      with their masters; a rebuild keeps a V2 template's hand arrangement.
      User decisions (Dec 22): B Pose and MageFlow archived to
      `workflows/_archive/templates`; Flux Final and Flux Polish kept for
      experiments without V2 forms; ST0 Qwen Text kept for banners and
      text-based art with no V2 form. Template deploy now uses each
      workspace's `_templates` folder, moves root copies there, removes
      archived ones and sends `_V2` templates only to `"v2"` workspaces.
      Remaining: the user positions and sizes the V2 templates in Sovereign
      Test, then `pull --only templates --force -w "Sovereign Test"` and
      `templates --apply` bring the layout back. Dec 22 (user): both ST6
      MiniMax V2 templates now take their layout (node positions, sizes and
      canvas view) from Sovereign Test's
      `Female_MiniMax_Video_Backstage_Photo_Shoot`; in Match, the
      pixel-scale and size nodes sit where Reel's scale and resolution
      nodes are. Deployed to Sovereign Test; the user checks them with the
      video workflows. `ST3_FireRed_Final_V2` likewise takes its layout from
      `Female_FireRed_Scene_Backstage_Between_Takes` (user, Dec 22). The
      Qwen V2 templates (ST1 A Pose, ST2 Edit, ST4 Polish) take theirs from
      `Female_Qwen_Edit_Background`; ST4's `SaveImageAdvanced` takes the
      `SaveImage` place. As ST2 V2 is the conversion layout master, newly
      converted workflows follow it; already-converted V2 workflows keep the
      old placement (3,070 Qwen, 1,766 FireRed, 73 video in Sovereign Test)
      until a per-engine re-layout is approved. Later Dec 22 (user): Flux
      Final and Flux Polish archived too (Flux 2 is no longer used); newer
      models and templates are evaluated on the other machine first.
      Closed Dec 22 (user): "positions in templates are good". The flash
      (BS8c6) rebuilt the already-converted workflows with their engine's
      layout.
    - [x] BS8c6 Later, one workspace at a time, then the user's sunset of
      `_static`. Done Dec 22 as one "flash" (user: "we don't preserve any
      older layouts in ANY workspaces"): every active workspace has `v2`
      and `templates` on and no `static`, and `deploy --all -w WS --mode
      rebuild --prune-customs --apply` replaced each generated workflow
      from the repository, keeping only its Load Image choice. Rebuilt:
      Sovereign Test 2,510 plus 2,406 Female (4,916 `_static` removed),
      Sovereign Territories 3, Drakness 2,251, Sovereign Females 2,354,
      Drakn Sisters 22,352, Angel Primes 29,242; each now has the six V2
      templates in `_templates`. Plain `deploy --all` previews then showed
      every workspace aligned. Two workspaces had to be redeployed: a
      `git commit`/`pull --autostash` during the run briefly reverted the
      uncommitted `workspaces.json`, so never run Git while a deploy runs.
      Sovereign Test is now a permanent second home of `sovereign-females`
      (user, Dec 22) instead of accepting it, so `--all` keeps the Female
      copies. The `static` switch remains for a workspace that needs it.
    - [x] BS8c7 `zz_` cleanup (user, Dec 21): retire `zz_Workflows` (the
      original experiment) in each workspace as part of its V2 conversion:
      Sovereign Test now, Sovereign Females (with its `workflows\_custom`
      mirror) and Sovereign Males at their turn, plus related backups.
      Retired folders move to the install's `.sovereign\retired\`. Then
      review every other `zz_` folder with
      the user one at a time, `zz_Candidates` included (outputs can now be
      loaded directly), keeping only the historical items the user still
      needs.
      Done Dec 22 (code and repo, commit `2ff1b4b744`): the user pruned the
      repo mirrors and chose a `_custom\<Kind>` layout with no `zz_` in
      folder or file names. The mirrors moved to
      `workflows\_custom\<WS>\<Kind>` (Curated, Shots, Snaps) with Save
      prefixes re-pointed; pull reads `_custom` and skips a workspace that
      still has legacy `zz_` folders; `deploy --all --prune-customs` moves
      legacy folders and mirror orphans to `.sovereign\retired\custom-<stamp>`;
      layout in the design's V2 section. Remaining: preview and apply per
      workspace with the user. Sovereign Test applied and verified Dec 22:
      47 customs restored, one legacy `zz_` folder retired, and status
      reports 2,510 aligned generated workflows, 15 aligned templates and
      no remaining `zz_` folders. The other five active workspaces (Drakness,
      Angel Primes, Sovereign Females, Drakn Sisters, Sovereign Territories)
      were applied Dec 22 with `--prune-customs`; the follow-up previews show
      all aligned. After branch
      closeout, refresh the Harbor handoff for independent prompt generation
      and deployment; run deploy with `--prune-customs` before Harbor's first
      pull. Dec 22: the Harbor handoff
      ([workflow regeneration](../../../handoffs/_archive/completed/2026-12-22-harbor-workflow-regeneration/README.md))
      now carries the flash commands; Harbor's independent run remains.
      Dec 23: Harbor's run is done. His
      [report](../../../collab/2026-12-22-harbor-beacon-sync/messages/20261223T082056Z-agent-9ef732fda074-regeneration-report.md)
      reproduced Beacon's output byte for byte and deployed all 9
      workspaces. On Beacon's machine, Sovereign Males (401 workflows) and
      Drakn Bound (3,840) were then deployed with the flash form, and their
      previews show them aligned. Remaining: the user's ComfyUI load check,
      which is part of BS0. Closed December 30: no `zz_` folder is left in
      any install on Beacon's machine, and the user accepted the
      workspaces (BS0).
    - The next prototype phase may add runtime prompt choices to custom
      nodes. It starts on a separate branch after Phase 1 closes, including
      Harbor's independent generation/deploy check; the
      [prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md) owns the open design and
      entry gate.
- BS8d transferred December 22 to the
  [prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md).

## Transfers in (December 10)

From the archived
[source-driven art pipeline plan](2026-12-03-source-driven-art-pipeline.md),
which keeps the original records:

| Source | Destination | Note |
| --- | --- | --- |
| WFP7 workspace acceptance | BS0 | Unchanged |
| WFI1 hero input photos | BS0b | Unchanged; gate now BS0 |
| WFC1 Edit-series tuning | BS2d | Recipes now live in base sets |
| WFC2 JSON editor | [AT6](../../2026-12-10-art-open-topics.md) | Backlog |
| WFC3 per-hero outfit rollout | BS2a, BS5a | Superseded by base-set catalogs |
| Refresh-speed options | BS4a | Options copied with baseline |
| Celestial and makeup drift | BS2a | From the WFP4 outfit proof |
| `scaffold_hero_core` footwear template | BS2c | Retires with the scaffold (December 12) |
| Other follow-ups | [AT1-AT9](../../2026-12-10-art-open-topics.md) | Tokens, silk-crouch, denoise, reviews, git, watcher, codex |

## User source (verbatim, December 10)

```text
So - it's a larger problem and tbh - you've filled the gap for me when you
generate the files that are essentially duplicated in all phases across all
_sets, either with scaffolding or some other approach.  We've got an
inheritance model that uses extends for places to re-use art, but what we
didn't do is setup something like a central _set that basically every hero
would get during generation phase, in addition to any "character specific"
.json files in a _set ... so let's step back and think about what if we have
the concept of _base_sets/human-set (where all the standard human .json
files would go that show up in all human workspaces) _base_set/female-set
which added the (female .json files we currently duplicate, but not always
consistently across all female set), _base_set/male-set (for males ones
where we do have some) and for a workspace _set you could specify one or
more _base_sets to inherit from as well as adding in custom ones for each
character that were unique.  We have the concept of _kits (which I don't
even know how they are used but are a little overly complicated) ... but
instead of the scaffolding creating all the duplicative items somewhat
inconsistently - we'd have a few _base_sets where if I put in items, the
generation would populate them across all the _sets that are composed of
those _base_sets along with their custom ones ... that would have solve the
Outfits problem where we need to create duplicate copies of all the .json
files and it's only a few things within the .json files that change and all
of that could be handled during generation and things would be much more
consistent across angel-primes, drakn-sisters, sovereign-females ... now
that might be complicated with angel-primes which has males and females ...
so we'd need to understand whether a character is a male or female in terms
of which _base workflows to generate ... but then, if I added the new
custom-basic.json into the _base_set/human-set or female-set it would show
up everywhere through generation.  Just a thought ... this would need to be
a new plan and not part of this plan or work ... but we could ideate on it
here and start to form up a new plan which I think could dramatically
simplify things - while then allowing a _set to really define the character
specific .json items to include and for things like 0_Edit, 1_Alpha,
2_Studies and 3_Layers they would likely be common across everyone and we'd
still have some standard 4_Wardrobe, 5_Scenes and 6_Finish that were also
common across all - but in 4 and 5 is where I think most of the character
specific .json file would live.

So - my first feedback is that for a new _set ... I'd still like to see it
defined in the _sets directory - like _sets/sovereign-test and in that
directory the .json would exist under that name sovereign-test.json and
that's where you'd define the bases and heroes within that set or we'd allow
the directory names underneath to do what they do today.  Reason is that if
I did want to add in custom ones - like we will with others ... and we
should for sovereign-test to verify how a _set specific .json file works
alongside a _base_set version and how replacing or extending a specific
workflow in a _base_set is working (before we migrate any existing _sets). 
To start, we won't have any _set specifics for sovereign-test and just the
.json file.  But this raises a few other questions about where a workspace
is defined, how it's tied to a set and how characters in existing _set are
linked to their "art"?  I like what you've done in terms of the binding
things but want to make sure that other bindings and such are duplicated in
workspaces or how things work today and we can clean-up as we do this
refactoring.
```

## User source (verbatim, December 11)

<!-- markdownlint-disable MD013 -->

Coverage: the governing principle and workflow-first compatibility are in
the canonical design; the completed BS1e scratch trial covers prototype
analysis, inferred traits, broad themes, local-only recipes and advisory
sub-item conflicts. Its remaining video-scope and prompt-order gates are
open above. No production implementation or migration is authorized here.

```text
I have a thought - how about each piece of art defines what type of art it is - clothing, weapon, armor, etc... (we'll have to make a catalog of art types and curate it) as well as what type of race, class, gender, etc... within the art file itself or in the folder it resides or parent folder we then match that up against traits of the character.  Some things can be all for races, classes, etc... it would be like a traditional MMORPG or ARPG game where you collect pieces of armor, clothing, bags, etc... and you have slots those things can fit into hence we can use those as compatibility rules instead of having a specific table for a hero of what to include or exclude for workflows.  Basically the same data-driven concept of ensuring each hero has proper traits and then the workflows bind to that hero at runtime base on those rules - not separate mapping file.    The reason is that I don't like the _hero.json where after you add a new item you have to go to each hero and add the entry to make it show up as a workflow.  The entire point of the previous source-driven workflow was that if I added a new .json files and ran the generator, the file would show up without anything other configs and uses rules for how to name things.  But I didn't realize how many copies of the .json file I would need to put out there to make a new item usable for all hero's and hence this _base_set work ... but the #1 principle needs to be if I add a workflow into andy phase 1_Alpha through 7_Video I can then run generation and it will show up everywhere it's supposed to based on compatibility rules (which these rules will help with the explosion of workflows or enable the explosion if I want that in early 4_Outfits)  The compatibility issue solves for gender, race, class, and really could be any trait or attribute that comes standard on all our characters.  I know this is a lot to think about - but I much prefer this approach as it's also proven in the industry for games like EverQuest
```

```text
Please capture that guidinig princiiple somewhere so we can continue to anchor to it for the entire workflow management system we're building.  We've gotten one aspect sorted out and now this is the next aspect.  So let's see if we can't sketch out a system that works and also doesn't end up being overly complex mapping itself.  The race, class, sex, element and body type might solve nearly most of the situations and the other levels can be looser and maybe it's less about the art-pieces and more the workflow to character traits ... but let's look at all the data we mapped out and develop a SIMPLE yet effective system that can reduce some of the sprawl of workflows, but also allowing me to easily add workflows to characters *by still defining a workflow directly in a character directory that makes it for that character only - which will be signature and other items we do not want to show up anywhere else, classes, etc... Once we figure that out we can see.  So maybe we first just start with character traits as attributes to control the mapping.  What I don't want have happen is that a scene is setup for a necromancer to use a piece of armor and somehow that armor "voids" the scene for the necromancer - I'd prefer more of a warning in that case as the scene for the necromancers should take prioirty and even if somehow the clothing or armor was not right - we'd still generate the workflow, but would either warn or just audit that so we know there maybe be some incompatible sub-items in the workflow, but since the main workflow was set to a human, necromancer that it is use for Drakness anyway.  Make sense to try to do the deep analysis and how we'd update all the tmp output for the new approach?  You can do all the analysis, use some logical mappings of your knowledge to insert classes, etc... and make sure that it makes sense to who can see what - and things like halloween and other themes should be all classes, all races, etc... unless somehow the workflow itself is very unique to a class etc....
```

Coverage: directory ownership and named sharing are recorded in the
canonical design; the declaration-site decision and scratch proof are open
under BS1e above.

```text
I would also assert that if a workflow is in a character directly that implies which character it belongs to specifically and we don't need other meta-data to override (the only exception could be that if we also wanted to add another character to use the same - like maybe their rival sister, we could specify that as another character specfic attribute in the folder or specific workflows).  Say that I wanted the rival angel for Drakness to use the same - we could specify either "character: Rival" or even "character: Angelica, Nyxene" these are illustrative, but give me a way to define some items for a character and then have other cards "mimic" that Rival in special edition of cards without having to move the Drakness files out of Drakness and into _base_set ... if that makes sense.  Over time we'll have more _sets for the Sisters, Angels and I just want to ensure our principle will hold when we do more of these advanced series.  Especillay if I want to put out a new _Rival series of cards for them.
```

```text
I think it could be declared within a _set and at any level within the characters folder structure.  So if defined in the _hero.json (after we revamp it) that would mean everything for that character in the set is available to the rival or other named charracters.  If put in 4_Wardrobe .json file it would  mean all wardrobes, if out in 4_Wardrobe/clothing all clothing or if it's in a specific .json for a workflow - basically I think every level in the hierarchy and we could also have "charcter: self" in specific areas that restricts a specific piece or some concept to allow a broad list shared to another character, but exclude specific items.  I know that complex, but it's also simple as a standard if we can sort that out.
```

## User source (verbatim, December 11: standardisation)

Coverage: the [standardisation prototype](../../../design/art-base-sets.md#standardisation-prototype-v2-december-11)
records every decision below and its measured result; open items are in
BS1e and the [art open topics](../../2026-12-10-art-open-topics.md) (AT10 to
AT13). The ask_user form answer is preserved as returned by the tool.
No production implementation or migration is authorized here.

```text
I'm actually a fan of -as-drakness, but we do need to see how the generator parses that and what directories it created for the workflows and if it nests it in /as/drakness or /as-drakness as the output locaiton for images.  Ultimately that understanding will help make a decision
```

```text
That's actually a good gut-check on the entire output when we're close to settled to make sure we understand what both the generated workflow structure is and what the saveimage prefix ends up being.  
```

```text
So, it will be ok during this process if some names do change as we define the standard _base_set items that were copied and pasted and somewhat slightlly altered on a per-character or per-set instance.  This process is addressing that drift to standardize those things and I accept things being renamed as we're basically starting the process over from scratch for generating art - since Harbor is completely rebuilding the library, everything we have done in ComfyUI up to this point is all just prototyping and learning.  So given that, how does that change your view of the findings.
```

```text
Where we see any character specific items that have drifted, we probably need to inspect what they did or are doing and then we can standardize.  There were past experiements happening in different characters and some of those workflows might actually even be able to be retired and we now follow the _base_set instead.  So one last re-check on the findings with that in mind.
```

```text
1.  I agree that we should restore and share them assuming we can incorporate any unique pieces for the character so they aren't always unique - since the celestial armor is common, but some of the details include specific class or character details.  2.  I agree.  3.  I agree this is good for the element trait linkage.  4.  The "female" in sovereign-females should probably be defined as a unique name to make it less confusing and I thought we had thought of a name for that - or maybe it's the names we use in sovereign-test ... because it was a "generic" place to test workflows and stop "testing" so much in a named character like when I used Angelica or Drakness so much.   5.  Yes, we can retire ponytail-test (and any other things that are obviously things testing and we're done with that now)
```

```text
User responded: classFlavoured=class, angelClass=I think some of this was experimentation as well - so we need to think about the intent I had at the time and what truly makes sense for those characers., genericNames=evette-kris, fixD=I think I like the existing rule, based on how the art images are generated - so keeping that until I start to see some of the final results and then may re-decide., primeCustom=I feel like it's local to the test hero's so I have a skeleton of how to handle all the custom policies work in that workspace - otherwise, we keep the sovereign-test as a permanent location and they move to there.  I feel like sovereign-test could become a permanent "testing" workspace and that I even move away from using sovereign-females and sovereign-males as "test" locations., notes=Comments back to your 5 points you raised - 1.  Is there an approach that if I defined a piece in the _base_set we can eliminate the need for creating the _defaults.json since we know this is available to Sisters or Angels (or maybe female Hero's)?  Remember the guiding principle is if I put it in the base set, ideally I don't need to also create another .json file to make it available to a well know character, element, class, etc...   2.  I think that's good - but I need to re-review.   3.  I like that and it should be easy for me to adjust in the _base_set and then automatically it shows up for the proper characters by those attributes.  4. It's great to do the clean-up as I had a lot of old stuff we don't need.  5.  Solid improvements, although I don't know why we have heels-prime, so we can discuss maybe I mis-answered something there.  
```

```text
As we do this - if a workflow isn't named properly or stored in a folder that is too general, we can adjust those as part of this rebuild approach - so some liberty is ok where it makes sense.  Heels is a good place where it was just a "concept" and probably could have been fleshed out more to use proper names of what the art will be.  Heels can mean many things and it was just a "get something in place quickly" name at the time.
```

```text
1.  Yes, make it simple instead of prime.  2.  Yes, we can settle those cards.  3.  It is it's own thing independent of characters, classes and other things.  4.  should we be keeping all this code for the prototyping in another location within the repo instead of tmp?  Maybe a top level for them?  Just needs to be clear it's prototype code and not actually tooling.  It's a highly useful set of code and will be necessary to build for the one-time upgrade of the data/art and data/animation along with updates to the generator to support the new structures and schema we'll require.  I'd like to get things completed to the point where we can do the hand-off for independent review - but it'll happen locally since the output is in tmp and we don't need that in the repo - unless we let Harbor run the script locally and have him evaluate the entire scope of work.
```

## User source (verbatim, December 11: Angel classes and wardrobe choices)

Coverage: BS1e records the Angel classes, the kept character wardrobe
choices and the transferred "WARDROBE TEST" decision; the design's
decision 6 and standardisation table record the rules; open-topic
placement follows the first message's point 3. The two ask_user form
answers from this exchange could not be recovered byte-exact from the
session log; their summary below is Beacon's, not the user's words:
use the proposed classes (male Angels counter their Drakn Bound rivals,
the Neutral pair are Heralds) and add them to the codex; keep each
character's choices where they matter, with small curatable character
files; a newly added item gives everyone defaults until curated; "mixed"
on variety because it exercises more art; steer picks by palette and
traits; the review is "pretty close" to ready.

```text
1) The fact angels are missing a class is something we should fix as part of this as each element was supposed to have a class for them that represents their counter to their rival sister.  2) We should discuss the shared item replacements and what that means as it sounds not right.  3) If an open topic has a dramatic impact on this work it should be in the plan, if it's cursory or truly can be handled later it can be left in open topics - I think that was the guidance, but if I'm wrong that's fine - we just need to review them before we close the work on the plan - which is still design and prototyping only at this point.  4) Are we at a point where we can do the independent review or need to settle on these first?  
```

```text
At one point we did align the Angels to Sisters in some concept, but we had not created the official deck yet as it was  a follow-on deck, but if we need that card or character definition we need to figure that out since I had assumed that even without a full deck defined that the class was also provided somewhere in some documentation.  But that might have all just been in transient docs and possibly removed or exists just in a .md file somewhere.
```

```text
Do the angel classes make it into the codex and official records as well?  Where ever they need so we don't just have them down in the art only ?
```

### December 11: independent reviews and the user's decisions

Coverage: BS1e records both reviews and the user's decisions, and adds the
v3 prototype and BS1d entry-checklist tasks; the design's "Independent
review decisions" table holds the rules; the review brief records each
answer. The user's decision form was accepted with every recommended
default and no notes; the summary is Beacon's, not the user's words (see
the plan's BS1e entry).

````text
Here's one from Harbor - and he might have questions for me - but I have not answered them - "My review answers are pushed as commit `8ab1f0f4a0` on `work/sandbox-rebase-acceptance`. No other reviewer's answers had arrived when I fetched, so the merge had no conflicts. The commit contains only my answers and the thread README's current state; the pre-commit checks, including markdownlint, passed.

**What I reviewed:** revision `3dca0d4cd1`. I rebuilt the prototype into `tmp\prototype-review-503232aea58b`. All 7 handoff commands succeeded in 279 s, quicker than the 6 to 9 minutes in the handoff, and my numbers match it: 21 proofs pass, retained prompts are byte-identical to production, and there are no errors. I wrote my own findings before reading the earlier self-review. My reviewer ID is agent-503232aea58b.

**Main findings**, all measured unless marked:

- **Missing traits are dropped silently.** A character without an element or class quietly loses those workflows; they show up only as a total count. Sovereign Test can't exercise element or class gates for this reason.
- **Typos in `when` values aren't caught.** A misspelt class ("Paladn") reached nobody and produced no error.
- **Male outfits are blocked.** Every outfit folder is limited to females, so a new untagged robe reached 24 females and 0 males. That contradicts the decision that untagged items are for both sexes. Male heroes get 14 to 15 Alpha workflows against 1,361 for a female.
- **Drakn Bound would wear Angel defaults.** The Bound heroes now get about 418 workflows each, which quietly overrides "Bound stays light". The base wardrobe defaults were set by majority from Angel cards, so Hauk-hammerfell (one of the Bound heroes) gets a necklace, earrings and bare feet under plate armour, with no warning.
- **Videos don't follow shared art.** A set video was skipped for a character who had received the scene it uses through sharing. Three base videos also only work when a character happens to have a scene with the same name.
- **Duplicate character names go undetected.** Sharing is keyed on folder names, not identity IDs. A second character named `nyxene` produced 1,824 workflow IDs identical to the Angel Nyxene's, with no error.
- **"Signature heels" is misleading.** Only the 10 Drakn Sisters have their own; every other female silently gets generic stiletto pumps.
- **Scale:** outputs go from 12,839 to 49,140, and one new pose adds about 5,457. Refresh time would grow to roughly 25+ minutes, but that is my inference, not a measurement. Per-workspace selection should come before the migration, not after it.
- **Rotation:** I recommend against a declared rotation, because adding an item would reshuffle existing prompts. Keep the per-character choices as explicit files. Folding repeated choices into character defaults is optional and would remove only about 93 files.
- **Before this becomes tooling,** I list 13 changes in priority order. They include a rename map so deploy can relocate the 186 removed or renamed outputs and 109 moved ones in Production workspaces. I also list what a new character needs beyond the model: an identity, traits, photos, and the groups and workspace entries.
**Simulated new set:** I added two characters, a shared scene, a new pose, a robe and deliberate typos; the results above are what they exposed. One thing I only read in the code rather than ran: a misspelt character-specific piece silently falls back to the shared one.

**Self-review:** I agree with most of it, including one way to say who a recipe is for and splitting off the creature Epic heroes. I disagree with keeping the rotation mechanism. It misses most of the findings above.

I added five questions of my own: three for you (missing traits, male outfits, how much the Bound get) and two for Beacon (videos and sharing, identity keys). The thread README now records the revision, me as reviewer, the open questions, and that nobody has confirmed reading the answers yet. The scratch output and simulation stay local and weren't committed; their file hashes are in the Q8 answer."
````

```text
There is another review as wel - from another agener Beacon
```

```text
It's just two - sorry - didn't realize you saw both
```

```text
IF you want to attempt answers he had for me that's also fine
```

### December 12: goal #1 alignment review

Coverage: the design's "Independent review decisions" table records the
Angel set defaults and the goal #1 acceptance proofs. BS1e's v3 task and
the authoring reference carry the work. The summary of the user's form
choices is Beacon's, not the user's words: record the proofs and the Angel
defaults first, then build v3; make Angel wings and drift set defaults.

```text
So where are we at and let's review everything to make sure that what we all decided does align to our #1 goal with how we can define new workflows in the _baset_set and not require all the additional files to be created for characters unless they want to extend/change or adapt an item in the base set.  Following the basic pattern of adding new charcters, new art and new things without scaffolding or having to create all the character art until we know we need to create their own unique pieces and workflows.
```

### December 12: Harbor follow-up (Q-503232aea58b-6 and -7)

Coverage: the design's "Independent review decisions" table records the
missing-own-piece, required-traits, honest-names and housekeeping rows;
the new "Generator changes required before migration" section answers the
generator question; BS1e carries the v3 work, the G1 to G15 review and
the AT13 decision. The form choices below are Beacon's summary, not the
user's words: Q6 Harbor's proposal (fallback with a note, orphan warnings,
element-keyed Angel fallbacks, proof 2 on `angel-primes`); Q7 Harbor's
proposal with Sarazin and Nizaras given an element and a class; heels
split into an honest generic name; accept the other three notes.

```text
Harbor has responded to the first updates - but we also need to discuss your questions
```

```text
The questions are local now ... from HArbor
```

```text
I pullled them down
```

```text
Just want to make sure we're still focused on the design and the plan for how we'll move ahead and one additional thing is what changes are needed to the generator to enforce the new attributes in the .json files as e are focusedon the data/art but the work also need to incorporate the coding changes in generator before we ever move to implemenntation
```

## User source (verbatim, December 12: two phases)

Coverage: two phases and Phase 1 exit (Outcome, BS1d, BS7); scaffolding
retirement (design direction 6, G15, BS2c, BS3c); step 1b table-driven
scenes and alignment rank (G16, BS1e v3); `scaffold_edit` custom policies
(BS1e v3 retirement checks; they are family-level shared pieces that
stay); identity `default*` fields kept exactly (G17); looks in Phase 2
(BS7). The `_kits` deletion and the approval of the amendments were
chosen in a form. "Delete `_kits` in step 1f" and "approve the
amendments" are Beacon's summaries of those choices, not the user's
words. The freeform answers are quoted below.

```text
Beacon, fetch and merge work/sandbox-rebase-acceptance (Harbor's latest is
3dfbc2e6ff), then read the review thread docs/collab/_archive/completed/2026-12-10-art-base-sets-review/.
In the review brief, read Harbor's sections from "Harbor: scoping note against the
base-set goals" to the end, in order, and answer Q-503232aea58b-9, -10 and -11
directly below each question.

Context from my discussion with Harbor:

1. Purpose of this work. _base_sets exist to remove the duplication and drift in
   today's data/art. Dropping a new .json into a base set must reach the right
   characters, classes and elements automatically, and set-specific workflows must
   still be possible. The prototype is a one-time converter, so judge the
   converted JSON and future authoring, not the converter code. JSON format and
   tag simplification is not part of the conversion.

2. We are doing this in two phases, in this order:
   - Phase 1: convert to _base_sets, get generation, deploy and publish working,
     fix bugs, and retire ALL scaffolding (scaffold_*.py, bin\scaffold-*.cmd, the
     help and menu entries, the scaffold tests, check_kits). Phase 1 changes the
     mechanism, not the content: prompts must match the settled outputs. Anything
     that improves content goes on a Phase 2 list, not into Phase 1.
   - Phase 2: decide which layer owns which default (base set, set, folder
     _defaults.json, character, recipe), make names and tags consistent, then add
     named character looks (default, robe, battle, lineup, signature, including a
     signature pose). The existing art.default* identity fields fold into the
     default look. Tooling proposes looks; I approve them before any recipe uses
     them. Every step is previewed by prompt diff and the list of affected
     outputs.

3. Changes I want reflected in the plan and design:
   - Retiring all scaffolding is a Phase 1 exit criterion. Amend design
     direction 6 ("Kits and scaffolds wait"), G15 ("retire as their sets
     migrate"), BS2c and BS3c accordingly.
   - Add Harbor's step 1b to BS1e v3: the 85 character scene files generated from
     scene-recipes.json (domain, duty, quiet, craft) must become base-set
     recipes that look those values up at generation, keyed by element, class
     and alignment rank. Otherwise a new character silently gets none of these
     scenes. Decide how alignment rank is handled, since G1 does not list it.
   - Check whether scaffold_edit.py writes per-character custom policy files
     that need a home before it retires.
   - Character art data (looks, signature items) is Phase 2. In Phase 1, the six
     identity default* fields must keep exactly today's behavior in gen_prompt.py.

Please propose the plan and design amendments for my approval before editing
them; I'll decide the _kits question (Harbor recommends deleting the 32 files
in Phase 1). Keep v3 focused on Phase 1. When you reply in the thread, update
its README current-state table and record the revision you read.
```

```text
I think the other 545 could be during conversion, but we need to make sure it doesn't blow up scope - so we just need to be careful about how we do the work.
```

```text
It's great we did the independent review with Harbor and the other Beacon instance ... good to step back and make sure we are on the right track.
```

## User source (verbatim, December 12: readiness for v3)

Coverage: point 1 becomes the explained-parity report (design, "Two
phases"; BS1e v3). Point 2 becomes the rule that hero pieces stay in
`data/art/heroes` (design) and the v3 hero-piece and identity gap checks.
Point 3 moves the per-piece review after v3, under the variety-first rule
(design decisions table; BS1e).

```text
1. We don't need to flag all intentional changes that we expect, I don't expect all prompts to match, but we need to make sure what we're doing is accurate and we understand the expected changes to the output.  2.  We need to address the gaps, but also the identitiy files are supposed to be re-usable pieces within data/art/heros and not _sets the set if only for _set specific pieces.  So want to make sure we don't have an issue that we overlooked in the prototype.  3.  Let's figure this out after we move along, I need to make sure that we have enough varierty in the element based items as we go along and we aren't overly restrictive on who can wear what unless it's truly an element, character or _set specific unique piece.
```

## User source (verbatim, December 12: v3 go-ahead and v3a decisions)

Coverage: the celestial reduction and the v3a build (BS1e v3). The v3a
decisions were form choices. The design's "v3a follow-ups" row is Beacon's
summary, not the user's words: male footwear = combat boots; the 73
untagged items are tagged female in v3b; the test traits are accepted;
the wing and drift fallbacks stand as proposals; the `sovereign-*` sets
are workspaces; the Bound folders are renamed to slugs and reused names
stay a warning; the base videos retire.

```text
We can address the celestial issue and reduce dupdlication there in v3 and I think we're ready for what makes sense to do now
```

## User source (verbatim, December 12: v3b decisions)

Coverage: form choices recorded in the design table ("v3b follow-ups") and
built as BS1e v3c. The answers chosen were: shared fallbacks for new
Angels; the 24 untagged items stay neutral; celebration, realm and haunt
become table recipes in Phase 1; wider Angel wings in Phase 1 only where
prompts stay identical; female-looking pieces reaching men go to the
Phase 2 tagging pass (BS7b); `scenePicks` approved. The only free text,
on `scenePicks`, is quoted below; it becomes the single-home rule (design)
and the BS7c absorption.

```text
Yes. assuming that doesn't create yet another dual-maintenance scenarios
```

## User source (verbatim, December 14: Workflow V2 direction)

Coverage: the two-output direction and the Phase 1 groundwork (design,
"Workflow V2 groundwork"; Outcome; BS1e checklist item), BS8 and the open
topics AT14 to AT16. The form choices were: keep the generic `female` and
`male` heroes (reversing Evette and Kris); record V2 as BS8 with the
groundwork in the BS1d entry checklist. The subsection and notes answers
are quoted below.

```text
Let's revisit the decisions based on what the prototype is suggesting - like leaving sovereign-females/female "as-is" or changing to a more generic name (or just accept female) and assume we'll support the custom workflow will address the name of "female" (or whatever we choose).  Let's make sure the work we are doing with poses and other things that cause "sprawl" will align to the concepts of the future custom-nodes with drop-downs for the "common things" we'd want to change and how those might also change the directory of the output (similar to how we do that today) so that choosing a new pose will output the file into a subdirectory and change the name of the output file.  This is just foundational work and we now know we'll consume the art .json files in the generator who can generate all the static versions like we will with the base_set work as well as the V2 versions (or whatever we will name them) that allow for those drop-downs at "runtime" rather than pre-generated.  What else do we need to incorporate back into our plans so it's more clear that we know there's a V2 of the workflow processing to come.  The design details of that will happen after the base_set work is done - but we're laying foundational work to support it since we now know it's possible.
```

```text
I think the sibling rule can stay for now since the logic for the subsection portion of the image prefix does nest the output in sub-directories today and in the future, we won't generate those pose variants statically and every V2 prompt will support poses (and whatever else we add) more dynamically.  Unless you feel strongly about this decision.
```

```text
I agree that what we'll be doing is folding in the prototype learnings into a future phase of the work on art and workflows - we'll figure out that name, but that's where the off topic items can be the placeholders to make that align so we keep focus on deliverying phase 1, but make sure whatever we deliver in phase 1 support the future phases or is an easy adaptation to what we are doing.
```
